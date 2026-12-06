# SPDX-License-Identifier: LGPL-2.1-or-later
"""Vertiefung nach Foto.

Ein Foto des Teils neben einem Lineal wird geladen. Das eingeblendete Lineal
zieht man an zwei Griffen auf das Lineal im Bild, bis die Zentimeter-Striche
übereinstimmen; daraus ergibt sich der Maßstab. Dann fährt man die Kontur
per Klick nach. Ergebnis ist ein Bin mit passender Vertiefung.
"""

from __future__ import annotations

import math
import os

import FreeCAD as App
import Part
from PySide import QtCore, QtGui, QtWidgets

from . import contour
from . import features as f
from . import geometry as g
from . import tools
from .contour import contour_solid  # noqa: F401 - bisheriger Name
from .i18n import tr

V = App.Vector
RULER_COLOR = QtGui.QColor(0, 230, 255)
CONTOUR_COLOR = QtGui.QColor(255, 220, 0)
START_COLOR = QtGui.QColor(60, 255, 90)
OTHER_COLOR = QtGui.QColor(255, 150, 40)     # Konturen, die gerade ruhen
SNAP_PIXELS = 14        # so nah am Startpunkt schließt die Kontur von selbst


# --- Bausteine der Zeichenfläche -------------------------------------------
class Handle(QtWidgets.QGraphicsEllipseItem):
    """Runder Griff, der beim Zoomen gleich groß bleibt."""

    def __init__(self, color, moved, radius=7):
        super().__init__(-radius, -radius, 2 * radius, 2 * radius)
        self.moved = moved
        self.setBrush(QtGui.QBrush(color))
        pen = QtGui.QPen(QtGui.QColor(0, 0, 0))
        pen.setWidth(2)
        self.setPen(pen)
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsMovable, True)
        self.setFlag(QtWidgets.QGraphicsItem.ItemIgnoresTransformations, True)
        self.setFlag(QtWidgets.QGraphicsItem.ItemSendsGeometryChanges, True)
        self.setCursor(QtCore.Qt.SizeAllCursor)
        self.setZValue(10)

    def itemChange(self, change, value):
        if change == QtWidgets.QGraphicsItem.ItemPositionHasChanged:
            self.moved()
        return super().itemChange(change, value)


class View(QtWidgets.QGraphicsView):
    """Bildansicht: Rad zoomt, rechte Taste verschiebt, Linksklick setzt."""

    clicked = QtCore.Signal(QtCore.QPointF)

    def __init__(self, scene):
        super().__init__(scene)
        self.setRenderHint(QtGui.QPainter.Antialiasing, True)
        self.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setBackgroundBrush(QtGui.QColor(40, 40, 40))
        self._pan = None
        self._pressed = None

    def wheelEvent(self, event):
        step = 1.2 if event.angleDelta().y() > 0 else 1 / 1.2
        self.scale(step, step)
        self.window().refresh_overlays()

    def mousePressEvent(self, event):
        if event.button() in (QtCore.Qt.RightButton, QtCore.Qt.MiddleButton):
            self._pan = event.pos()
            self.setCursor(QtCore.Qt.ClosedHandCursor)
            return
        if event.button() == QtCore.Qt.LeftButton:
            item = self.itemAt(event.pos())
            if not isinstance(item, Handle):
                self.clicked.emit(self.mapToScene(event.pos()))
                return
            # Griff getroffen: merken, ob es ein Klick oder ein Ziehen wird
            self._pressed = (item, event.pos())
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._pan is not None:
            d = event.pos() - self._pan
            self._pan = event.pos()
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - d.x())
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - d.y())
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._pan is not None:
            self._pan = None
            self.unsetCursor()
            return
        super().mouseReleaseEvent(event)
        if event.button() == QtCore.Qt.LeftButton:
            item, where = self._pressed or (None, None)
            self._pressed = None
            still = where is not None and (
                event.pos() - where).manhattanLength() <= 3
            if still:
                self.window().handle_clicked(item)
            else:
                self.window().snap_last_to_start()


class Contour:
    """Eine nachgezeichnete Kontur: ihre Griffe und ihre Linie im Bild."""

    def __init__(self, scene, depth):
        self.handles = []
        self.closed = False
        self.depth = depth
        self.item = scene.addPath(QtGui.QPainterPath())
        self.item.setZValue(6)

    def box(self):
        xs = [h.pos().x() for h in self.handles]
        ys = [h.pos().y() for h in self.handles]
        return min(xs), min(ys), max(xs), max(ys)


# --- Fenster ---------------------------------------------------------------
class PhotoDialog(QtWidgets.QDialog):
    """mode "top": Lineal und Umriss von oben. mode "side": nur das Profil
    von der Seite; der Maßstab ergibt sich dort aus der Länge des Teils."""

    def __init__(self, path, parent=None, mode="top"):
        super().__init__(parent)
        self.mode = mode
        self.setWindowTitle(tr("Vertiefung nach Foto") if mode == "top"
                            else tr("Seitenfoto: Profil nachfahren"))
        self.resize(1150, 800)
        self.path = path
        self.ready = False          # Griffe melden sich schon beim Aufbau
        reader = QtGui.QImageReader(path)
        reader.setAutoTransform(True)       # Hochkant-Fotos richtig drehen
        image = reader.read()
        if image.isNull():
            raise ValueError(tr("Das Bild lässt sich nicht lesen: %s")
                             % reader.errorString())
        self.image_size = (image.width(), image.height())
        self.image = image          # Originalbild, etwa für Ausschnitte
        self.scene = QtWidgets.QGraphicsScene(self)
        self.scene.addPixmap(QtGui.QPixmap.fromImage(image))
        self.view = View(self.scene)
        self.view.clicked.connect(self._clicked)

        w, h = self.image_size
        self.ruler_path = self.scene.addPath(QtGui.QPainterPath())
        self.ruler_path.setZValue(5)
        self.ruler_labels = []
        self.handle_a = Handle(RULER_COLOR, self.refresh_overlays)
        self.handle_b = Handle(RULER_COLOR, self.refresh_overlays)
        self.scene.addItem(self.handle_a)
        self.scene.addItem(self.handle_b)
        self.handle_a.setPos(w * 0.2, h * 0.25)
        self.handle_b.setPos(w * 0.2, h * 0.75)

        self.contours = [Contour(self.scene, 10.0)]   # ein Eintrag je Objekt
        self.active = 0

        self._build_side()
        lay = QtWidgets.QHBoxLayout(self)
        lay.addWidget(self.view, 1)
        lay.addWidget(self.side)
        if self.mode == "side":
            for item in (self.handle_a, self.handle_b, self.ruler_path):
                item.setVisible(False)
        self.ready = True
        self.refresh_overlays()

    # --- Seitenleiste ------------------------------------------------------
    @staticmethod
    def _text(text, width=262):
        """Erklärtext, der umbricht und dabei nicht abgeschnitten wird."""
        label = QtWidgets.QLabel(text)
        label.setWordWrap(True)
        label.setFixedWidth(width)
        label.setMinimumHeight(label.heightForWidth(width))
        return label

    def _build_side(self):
        self.side = QtWidgets.QWidget()
        self.side.setFixedWidth(300)
        lay = QtWidgets.QVBoxLayout(self.side)
        top = self.mode == "top"

        self.length = QtWidgets.QDoubleSpinBox()
        self.length.setRange(5, 5000)
        self.length.setDecimals(1)
        self.length.setSuffix(tr(" mm"))
        self.length.setValue(100)
        self.length.valueChanged.connect(self.refresh_overlays)
        self.scale_label = QtWidgets.QLabel()
        if top:
            box1 = QtWidgets.QGroupBox(tr("1  Maßstab einstellen"))
            l1 = QtWidgets.QFormLayout(box1)
            l1.addRow(self._text(
                tr("Ziehe die beiden blauen Griffe auf zwei Striche des Lineals "
                "im Foto und trage ein, wie viele Millimeter dazwischen "
                "liegen. Die Striche des eingeblendeten Lineals müssen dann "
                "auf denen im Foto liegen.")))
            l1.addRow(tr("Abstand der Griffe"), self.length)
            l1.addRow(tr("Maßstab"), self.scale_label)
            lay.addWidget(box1)

        box2 = QtWidgets.QGroupBox(tr("2  Kontur nachfahren") if top
                                   else tr("Profil nachfahren"))
        l2 = QtWidgets.QVBoxLayout(box2)
        l2.addWidget(self._text(
            tr("Klicke rund um das Teil Punkt für Punkt. Punkte lassen sich "
            "nachträglich verschieben. Ein Klick nahe am grünen Startpunkt "
            "oder „Kontur schließen“ macht die Form fertig.") if top else
            tr("Fahre den Umriss des Teils von der Seite nach, Ober- und "
            "Unterseite, einmal rundherum. Ein Lineal ist hier nicht nötig: "
            "Die Länge des Teils ist aus dem ersten Foto bekannt.")))
        row = QtWidgets.QHBoxLayout()
        self.close_btn = QtWidgets.QPushButton(tr("Kontur schließen"))
        self.close_btn.clicked.connect(self.close_contour)
        undo = QtWidgets.QPushButton(tr("Punkt zurück"))
        undo.clicked.connect(self.remove_last)
        row.addWidget(self.close_btn)
        row.addWidget(undo)
        l2.addLayout(row)
        clear = QtWidgets.QPushButton(tr("Kontur neu beginnen"))
        clear.clicked.connect(self.clear_contour)
        l2.addWidget(clear)
        self.auto_close = QtWidgets.QCheckBox(
            tr("Automatisch schließen am Startpunkt"))
        self.auto_close.setChecked(True)
        self.auto_close.setToolTip(
            tr("Liegt ein neuer Punkt dicht am grünen Startpunkt, wird die "
            "Kontur dort geschlossen statt einen weiteren Punkt zu setzen."))
        l2.addWidget(self.auto_close)
        self.smooth = QtWidgets.QCheckBox(tr("Rundungen weich nachziehen"))
        self.smooth.setToolTip(
            tr("Zieht eine weiche Kurve durch die Punkte. Scharfe Ecken bleiben "
            "Ecken, und eine Kante zwischen zwei Ecken bleibt gerade."))
        l2.addWidget(self.smooth)
        self.size_label = self._text(tr("Noch keine Kontur\n "))
        l2.addWidget(self.size_label)
        self.obj_list = QtWidgets.QListWidget()
        self.obj_list.setFixedHeight(84)
        self.obj_list.setToolTip(
            tr("Alle Objekte dieses Fotos. Ein Klick wählt das Objekt aus, "
            "dessen Punkte und Tiefe du bearbeitest."))
        self.obj_list.currentRowChanged.connect(self._row_picked)
        row2 = QtWidgets.QHBoxLayout()
        self.more_btn = QtWidgets.QPushButton(tr("Weiteres Objekt"))
        self.more_btn.setToolTip(
            tr("Beginnt die Kontur für ein weiteres Teil im selben Foto."))
        self.more_btn.clicked.connect(self.new_object)
        self.drop_btn = QtWidgets.QPushButton(tr("Objekt löschen"))
        self.drop_btn.clicked.connect(self.delete_object)
        row2.addWidget(self.more_btn)
        row2.addWidget(self.drop_btn)
        if top:
            l2.addWidget(self.obj_list)
            l2.addLayout(row2)
        lay.addWidget(box2)

        self.depth = QtWidgets.QDoubleSpinBox()
        self.depth.setRange(1, 300)
        self.depth.setDecimals(1)
        self.depth.setSuffix(tr(" mm"))
        self.depth.setValue(10)
        self.depth.setToolTip(tr("Wie tief das ausgewählte Objekt im Bin "
                              "liegen soll. Jedes Objekt hat seine eigene "
                              "Tiefe."))
        self.depth.valueChanged.connect(self._depth_changed)
        self.one_bin = QtWidgets.QRadioButton(tr("Ein gemeinsames Bin"))
        self.one_bin.setToolTip(
            tr("Alle Objekte kommen in ein Bin und liegen dort so zueinander "
            "wie im Foto."))
        self.each_bin = QtWidgets.QRadioButton(tr("Je Objekt ein eigenes Bin"))
        self.one_bin.setChecked(True)
        self.use_gap = QtWidgets.QCheckBox(tr("Objekte zusammenrücken"))
        self.use_gap.setToolTip(
            tr("Ohne Häkchen liegen die Objekte im gemeinsamen Bin so "
            "zueinander wie im Foto. Mit Häkchen werden sie dicht "
            "zusammengerückt, mit dem eingestellten Abstand dazwischen."))
        self.gap = QtWidgets.QDoubleSpinBox()
        self.gap.setRange(0.8, 100)
        self.gap.setDecimals(1)
        self.gap.setSuffix(tr(" mm"))
        self.gap.setValue(4.0)
        self.gap.setToolTip(tr("Steg zwischen zwei Vertiefungen"))
        self.use_gap.toggled.connect(self.refresh_overlays)
        self.one_bin.toggled.connect(self.refresh_overlays)
        self.clearance = QtWidgets.QDoubleSpinBox()
        self.clearance.setRange(0, 5)
        self.clearance.setDecimals(2)
        self.clearance.setSingleStep(0.1)
        self.clearance.setSuffix(tr(" mm"))
        self.clearance.setValue(0.5)
        self.clearance.setToolTip(tr("Luft rund um das Teil"))
        self.use_finger = QtWidgets.QCheckBox(tr("Fingermulden"))
        self.use_finger.setToolTip(
            tr("Schneidet quer durch jede Vertiefung eine Mulde, damit du "
               "das Teil mit zwei Fingern greifen kannst. Sie entsteht als "
               "eigene Skizze und Tasche und lässt sich später verschieben."))
        self.finger = QtWidgets.QDoubleSpinBox()
        self.finger.setRange(8, 60)
        self.finger.setDecimals(1)
        self.finger.setSuffix(tr(" mm"))
        self.finger.setValue(20.0)
        self.finger.setToolTip(tr("Breite der Fingermulde"))
        self.want_side = QtWidgets.QCheckBox(
            tr("Danach Seitenfoto für die Unterseite"))
        self.want_side.setToolTip(
            tr("Nach diesem Fenster lädst du ein zweites Foto von der Seite "
            "und fährst dort das Profil nach. Die Vertiefung folgt dann "
            "auch der Form in der Höhe."))
        self.along_long = QtWidgets.QRadioButton(tr("die lange Seite des Teils"))
        self.along_short = QtWidgets.QRadioButton(tr("die kurze Seite des Teils"))
        self.along_long.setChecked(True)
        self.mirror = QtWidgets.QCheckBox(tr("Links und rechts tauschen"))
        self.mirror.setToolTip(
            tr("Ankreuzen, wenn das Teil im Seitenfoto andersherum liegt als "
            "im Foto von oben. Lässt sich später am Körper „Kontur aus "
            "Foto“ mit MirrorProfile noch umstellen."))
        if top:
            box3 = QtWidgets.QGroupBox(tr("3  Vertiefung"))
            l3 = QtWidgets.QFormLayout(box3)
            l3.addRow(tr("Tiefe"), self.depth)
            l3.addRow(tr("Luft ringsum"), self.clearance)
            l3.addRow(self.use_finger)
            l3.addRow(tr("    Breite"), self.finger)
            l3.addRow(self.one_bin)
            l3.addRow(self.use_gap)
            l3.addRow(tr("    Abstand"), self.gap)
            l3.addRow(self.each_bin)
            l3.addRow(self.want_side)
            lay.addWidget(box3)
        else:
            box3 = QtWidgets.QGroupBox(tr("Das Seitenfoto zeigt"))
            l3 = QtWidgets.QVBoxLayout(box3)
            l3.addWidget(self.along_long)
            l3.addWidget(self.along_short)
            l3.addWidget(self.mirror)
            lay.addWidget(box3)

        lay.addWidget(self._text(tr("Mausrad: zoomen.  Rechte Maustaste "
                                 "gedrückt: Bild verschieben."), 280))
        lay.addStretch(1)
        self.buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        self.ok_text = tr("Bin erzeugen")
        self.buttons.button(QtWidgets.QDialogButtonBox.Ok).setText(
            self.ok_text if top else tr("Profil übernehmen"))
        self.buttons.button(QtWidgets.QDialogButtonBox.Cancel).setText(
            tr("Abbrechen") if top else tr("Ohne Seitenprofil"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.want_side.toggled.connect(self._side_toggled)
        lay.addWidget(self.buttons)

    def _side_toggled(self, on):
        self.buttons.button(QtWidgets.QDialogButtonBox.Ok).setText(
            tr("Weiter zum Seitenfoto") if on else self.ok_text)

    # --- Maßstab -----------------------------------------------------------
    def mm_per_pixel(self):
        a, b = self.handle_a.pos(), self.handle_b.pos()
        dist = math.hypot(b.x() - a.x(), b.y() - a.y())
        return self.length.value() / dist if dist > 1e-6 else 0.0

    def showEvent(self, event):
        super().showEvent(event)
        self.view.fitInView(self.scene.itemsBoundingRect(),
                            QtCore.Qt.KeepAspectRatio)
        self.refresh_overlays()

    def _zoom(self):
        return max(self.view.transform().m11(), 1e-6)

    def refresh_overlays(self, *_):
        if not self.ready:
            return
        self._draw_ruler()
        self._draw_contour()

    def _draw_ruler(self):
        a, b = self.handle_a.pos(), self.handle_b.pos()
        dx, dy = b.x() - a.x(), b.y() - a.y()
        dist = math.hypot(dx, dy)
        for label in self.ruler_labels:
            self.scene.removeItem(label)
        self.ruler_labels = []
        if self.mode == "side":
            return                  # im Seitenfoto gibt es kein Lineal
        path = QtGui.QPainterPath()
        k = self.mm_per_pixel()
        self.scale_label.setText(tr("%.4f mm je Bildpunkt") % k if k else "–")
        if dist > 1e-6 and k > 0:
            ux, uy = dx / dist, dy / dist
            nx, ny = -uy, ux
            zoom = self._zoom()
            px_per_mm = 1.0 / k
            path.moveTo(a)
            path.lineTo(b)
            long_t, mid_t, short_t = 22 / zoom, 14 / zoom, 8 / zoom
            show_mm = px_per_mm * zoom >= 5      # Millimeter nur, wenn Platz
            total = self.length.value()
            mm = 0
            while mm <= total + 1e-6:
                if mm % 10 == 0:
                    tick = long_t
                elif mm % 5 == 0:
                    tick = mid_t
                elif show_mm:
                    tick = short_t
                else:
                    mm += 1
                    continue
                x = a.x() + ux * mm * px_per_mm
                y = a.y() + uy * mm * px_per_mm
                path.moveTo(x - nx * tick, y - ny * tick)
                path.lineTo(x + nx * tick, y + ny * tick)
                if mm % 10 == 0 and px_per_mm * zoom * 10 >= 22:
                    text = self.scene.addSimpleText("%d" % (mm // 10))
                    text.setBrush(QtGui.QBrush(RULER_COLOR))
                    font = text.font()
                    font.setBold(True)
                    font.setPointSize(font.pointSize() + 2)
                    text.setFont(font)
                    outline = QtGui.QPen(QtGui.QColor(0, 0, 0))
                    outline.setWidthF(0.6)
                    text.setPen(outline)
                    text.setFlag(
                        QtWidgets.QGraphicsItem.ItemIgnoresTransformations)
                    text.setPos(x + nx * (long_t + 6 / zoom),
                                y + ny * (long_t + 6 / zoom))
                    text.setZValue(7)
                    self.ruler_labels.append(text)
                mm += 1
        pen = QtGui.QPen(RULER_COLOR)
        pen.setCosmetic(True)
        pen.setWidth(2)
        self.ruler_path.setPen(pen)
        self.ruler_path.setPath(path)

    # --- Kontur ------------------------------------------------------------
    # Die meisten Funktionen arbeiten auf dem ausgewählten Objekt.
    @property
    def current(self):
        return self.contours[self.active]

    @property
    def points(self):
        return self.current.handles

    @property
    def closed(self):
        return self.current.closed

    @closed.setter
    def closed(self, value):
        self.current.closed = value

    def _clicked(self, pos):
        if self.closed:
            return
        if self._near_start(pos.x(), pos.y()):
            self.close_contour()
            return
        self.add_point(pos.x(), pos.y())

    def _near_start(self, x, y, least=3):
        """Liegt die Stelle so dicht am Startpunkt, dass geschlossen wird?"""
        if not self.auto_close.isChecked() or len(self.points) < least:
            return False
        start = self.points[0].pos()
        on_screen = math.hypot(x - start.x(), y - start.y()) * self._zoom()
        return on_screen <= SNAP_PIXELS

    def handle_clicked(self, handle):
        """Klick auf einen Griff, ohne ihn zu ziehen."""
        for index, contour in enumerate(self.contours):
            if handle in contour.handles and index != self.active:
                self.set_active(index)      # anderes Objekt angeklickt
                return
        if (not self.closed and self.points and handle is self.points[0]
                and self.auto_close.isChecked() and len(self.points) >= 3):
            self.close_contour()

    def snap_last_to_start(self):
        """Wurde der letzte Punkt auf den Startpunkt gezogen: verbinden."""
        if self.closed or len(self.points) < 4:
            return
        last = self.points[-1].pos()
        if self._near_start(last.x(), last.y(), least=4):
            self.scene.removeItem(self.points.pop())
            self.close_contour()

    def add_point(self, x, y):
        first = not self.points
        handle = Handle(START_COLOR if first else CONTOUR_COLOR,
                        self.refresh_overlays, radius=7 if first else 5)
        if first:
            handle.setToolTip(tr("Startpunkt: hier schließt die Kontur"))
        self.scene.addItem(handle)
        handle.setPos(x, y)
        self.points.append(handle)
        self.refresh_overlays()

    def remove_last(self):
        if self.closed:
            self.closed = False
        elif self.points:
            self.scene.removeItem(self.points.pop())
        self.refresh_overlays()

    def clear_contour(self):
        for handle in self.points:
            self.scene.removeItem(handle)
        del self.points[:]
        self.closed = False
        self.refresh_overlays()

    def close_contour(self):
        if len(self.points) >= 3:
            self.closed = True
        self.refresh_overlays()

    # --- mehrere Objekte ---------------------------------------------------
    def finished(self):
        """Alle fertig nachgezeichneten Objekte."""
        return [c for c in self.contours if c.closed and len(c.handles) >= 3]

    def new_object(self):
        """Kontur für ein weiteres Teil beginnen."""
        if not self.closed:
            return
        self.contours.append(Contour(self.scene, self.depth.value()))
        self.active = len(self.contours) - 1
        self.refresh_overlays()

    def delete_object(self):
        gone = self.contours.pop(self.active)
        for handle in gone.handles:
            self.scene.removeItem(handle)
        self.scene.removeItem(gone.item)
        if not self.contours:
            self.contours.append(Contour(self.scene, self.depth.value()))
        self.active = min(self.active, len(self.contours) - 1)
        self._show_depth()
        self.refresh_overlays()

    def set_active(self, index):
        if 0 <= index < len(self.contours) and index != self.active:
            self.active = index
            self._show_depth()
            self.refresh_overlays()

    def _row_picked(self, row):
        if self.ready and row >= 0:
            self.set_active(row)

    def _show_depth(self):
        self.depth.blockSignals(True)
        self.depth.setValue(self.current.depth)
        self.depth.blockSignals(False)

    def _depth_changed(self, value):
        self.current.depth = float(value)
        if self.ready:
            self._fill_list()

    def _fill_list(self):
        k = self.mm_per_pixel()
        self.obj_list.blockSignals(True)
        self.obj_list.clear()
        for n, c in enumerate(self.contours):
            if c.closed and k > 0:
                x0, y0, x1, y1 = c.box()
                text = tr("Objekt %d: %.0f x %.0f mm, Tiefe %.1f mm") % (
                    n + 1, (x1 - x0) * k, (y1 - y0) * k, c.depth)
            else:
                text = tr("Objekt %d: noch offen (%d Punkte)") % (
                    n + 1, len(c.handles))
            self.obj_list.addItem(text)
        self.obj_list.setCurrentRow(self.active)
        self.obj_list.blockSignals(False)

    def _draw_contour(self):
        for index, c in enumerate(self.contours):
            mine = index == self.active
            color = CONTOUR_COLOR if mine else OTHER_COLOR
            path = QtGui.QPainterPath()
            if c.handles:
                path.moveTo(c.handles[0].pos())
                for handle in c.handles[1:]:
                    path.lineTo(handle.pos())
                if c.closed:
                    path.closeSubpath()
            pen = QtGui.QPen(color)
            pen.setCosmetic(True)
            pen.setWidth(2)
            c.item.setPen(pen)
            fill = QtGui.QColor(color)
            fill.setAlpha(60 if c.closed else 0)
            c.item.setBrush(QtGui.QBrush(fill))
            c.item.setPath(path)
            for n, handle in enumerate(c.handles):
                handle.setBrush(QtGui.QBrush(
                    START_COLOR if (n == 0 and mine and not c.closed)
                    else color))
        self.close_btn.setEnabled(len(self.points) >= 3 and not self.closed)
        k = self.mm_per_pixel()
        ok = self.buttons.button(QtWidgets.QDialogButtonBox.Ok)
        if self.mode == "side":
            if len(self.points) >= 2:
                x0, y0, x1, y1 = self.current.box()
                self.size_label.setText(
                    tr("Höhe zu Länge: 1 : %.1f\n%d Punkte")
                    % (max(x1 - x0, 1e-9) / max(y1 - y0, 1e-9),
                       len(self.points)))
            else:
                self.size_label.setText(tr("Noch kein Profil\n "))
            ok.setEnabled(self.closed)
            return
        if len(self.points) >= 2 and k > 0:
            x0, y0, x1, y1 = self.current.box()
            self.size_label.setText(
                tr("Größe der Kontur: %.1f x %.1f mm\n%d Punkte")
                % ((x1 - x0) * k, (y1 - y0) * k, len(self.points)))
        else:
            self.size_label.setText(tr("Noch keine Kontur\n "))
        self._fill_list()
        done = self.finished()
        # ein angefangenes, noch offenes Objekt blockiert; ein leeres nicht
        pending = [c for c in self.contours if c.handles and not c.closed]
        ok.setEnabled(bool(done) and not pending and k > 0)
        self.more_btn.setEnabled(self.closed)
        self.drop_btn.setEnabled(len(self.contours) > 1 or bool(self.points))
        several = len(done) > 1
        self.one_bin.setEnabled(several)
        self.each_bin.setEnabled(several)
        self.use_gap.setEnabled(several and self.one_bin.isChecked())
        self.gap.setEnabled(self.use_gap.isEnabled()
                            and self.use_gap.isChecked())
        self.want_side.setEnabled(not several)
        if several and self.want_side.isChecked():
            self.want_side.setChecked(False)
        self.want_side.setToolTip(
            tr("Das Seitenfoto gibt es nur für ein einzelnes Objekt.") if several
            else tr("Nach diesem Fenster lädst du ein zweites Foto von der "
                 "Seite und fährst dort das Profil nach. Die Vertiefung "
                 "folgt dann auch der Form in der Höhe."))

    # --- Ergebnis ----------------------------------------------------------
    def result_data(self):
        """Konturen in Millimetern, y nach oben, gemeinsamer Ursprung links
        unten über alle Objekte: Ihre Lage zueinander bleibt wie im Foto."""
        k = self.mm_per_pixel()
        done = self.finished()
        boxes = [c.box() for c in done]
        x0 = min(b[0] for b in boxes)
        y1 = max(b[3] for b in boxes)
        objects = [{
            "points": [((h.pos().x() - x0) * k, (y1 - h.pos().y()) * k)
                       for h in c.handles],
            "depth": c.depth,
        } for c in done]
        return {
            "objects": objects,
            "layout": "one" if self.one_bin.isChecked() else "each",
            "gap": self.gap.value() if (self.use_gap.isChecked()
                                        and len(objects) > 1) else None,
            "points": objects[0]["points"],      # erstes Objekt, wie bisher
            "depth": objects[0]["depth"],
            "clearance": self.clearance.value(),
            "finger": (self.finger.value() if self.use_finger.isChecked()
                       else None),
            "smooth": self.smooth.isChecked(),
            "image": self.path,
            "image_mm": (self.image_size[0] * k, self.image_size[1] * k),
            # Bildmitte relativ zum gemeinsamen Ursprung, in mm
            "image_center": ((self.image_size[0] / 2 - x0) * k,
                             (y1 - self.image_size[1] / 2) * k),
        }

    def result_side(self):
        """Seitenprofil in Bildpunkten, v nach oben, plus die Angaben dazu."""
        pts = [(h.pos().x(), h.pos().y()) for h in self.points]
        y1 = max(p[1] for p in pts)
        return {
            "profile": [(x, y1 - y) for x, y in pts],
            "along": "long" if self.along_long.isChecked() else "short",
            "mirror": self.mirror.isChecked(),
            "smooth_profile": self.smooth.isChecked(),
        }


# --- Körper aus der Kontur -------------------------------------------------
def _bin_height_units(depth, clear):
    return max(int(math.ceil((depth + clear + 8.0) / g.HEIGHT_UNIT)), 2)


def _add_photo(doc, data, origin, z):
    """Maßstäbliches Kontrollfoto; ``origin`` ist der Ursprung der Konturen."""
    photo = None
    try:
        photo = doc.addObject("Image::ImagePlane", "Foto")
        photo.ImageFile = data["image"]
        photo.XSize, photo.YSize = data["image_mm"]
        cx, cy = data["image_center"]
        photo.Placement = App.Placement(
            V(origin.x + cx, origin.y + cy, z), App.Rotation())
        photo.Label = tr("Foto zur Kontrolle")
        if App.GuiUp:
            photo.ViewObject.Visibility = False
    except Exception as err:  # noqa: BLE001 - das Foto ist nur Beigabe
        App.Console.PrintWarning(
            tr("Gridfinity Studio: Kontrollfoto nicht eingefügt: %s\n") % err)
        if photo is not None:
            try:
                doc.removeObject(photo.Name)
            except Exception:  # noqa: BLE001  # nosec B110
                pass
        photo = None
    return photo


def _make_bin(doc, data, objects, prefer, profile=None):
    """Ein Bin für die übergebenen Objekte; sie behalten ihre Lage
    zueinander. Gibt (Bin, Körper, Ursprung der Konturen) zurück."""
    clear = data["clearance"]
    along = data.get("along", "long")
    solids = [contour.body(o["points"], o["depth"], profile or None, along,
                           data.get("mirror", False), data["smooth"],
                           data.get("smooth_profile", False))
              for o in objects]
    bb = solids[0].BoundBox
    for sd in solids[1:]:
        bb.add(sd.BoundBox)
    pitch = g.PITCH
    rim = g.FOOT_PROFILE[0][0] + 1.5 + clear     # Stapelrand plus Wand
    nx = max(int(math.ceil((bb.XLength + 2 * rim) / pitch)), 1)
    ny = max(int(math.ceil((bb.YLength + 2 * rim) / pitch)), 1)
    units = _bin_height_units(max(o["depth"] for o in objects), clear)
    top = units * g.HEIGHT_UNIT

    cut = f.create("CutoutBin", doc, UnitsX=nx, UnitsY=ny,
                   HeightUnits=float(units), Clearance=clear,
                   FingerScoops=bool(data.get("finger")),
                   FingerWidth=float(data.get("finger") or 20.0))
    cut.Label = tr("Bin nach Foto")
    tools.place_free(cut, prefer)
    base = cut.Placement.Base
    # alle Körper zusammen mittig in den Bin; die Unterkante jedes Körpers
    # liegt seine ``depth`` unter der Bin-Oberkante
    origin = V(base.x + (nx * pitch - bb.XLength) / 2 - bb.XMin,
               base.y + (ny * pitch - bb.YLength) / 2 - bb.YMin, base.z)
    bodies = []
    for o in objects:
        body = f.create(
            "PhotoBody", doc,
            Outline=[V(x, y, 0) for x, y in o["points"]],
            Smooth=bool(data["smooth"]), Height=float(o["depth"]),
            Profile=[V(u, v, 0) for u, v in (profile or [])],
            ProfileAlong="Long side" if along == "long" else "Short side",
            MirrorProfile=bool(data.get("mirror", False)),
            SmoothProfile=bool(data.get("smooth_profile", False)))
        body.Label = tr("Kontur aus Foto")
        body.Placement = App.Placement(
            V(origin.x, origin.y, base.z + top - o["depth"]), App.Rotation())
        if App.GuiUp:
            body.ViewObject.Visibility = False
        bodies.append(body)
    cut.Tools = bodies
    doc.recompute()
    return cut, bodies, V(origin.x, origin.y, base.z + top + g.LIP_HEIGHT + 0.5)


def arrange_objects(objects, gap, frames=None):
    """Objekte dicht zusammenrücken, mit ``gap`` mm zwischen ihren Rahmen.

    frames: je Objekt (x_min, y_min, breite, höhe) des Rahmens, um den es
      geht, etwa der Umriss samt Luftzugabe; ohne Angabe der Rahmen der
      Punkte selbst.
    Die Objekte werden nicht gedreht. Sie kommen der Höhe nach sortiert in
    Reihen; niedrige Objekte werden neben einem hohen übereinander gestapelt,
    sodass insgesamt ein möglichst gedrungenes Rechteck entsteht.
    Gibt neue Objekte mit verschobenen Punkten zurück.
    """
    if frames is None:
        frames = []
        for o in objects:
            xs = [p[0] for p in o["points"]]
            ys = [p[1] for p in o["points"]]
            frames.append((min(xs), min(ys), max(xs) - min(xs),
                           max(ys) - min(ys)))
    area = sum((w + gap) * (h + gap) for _, _, w, h in frames)
    limit = max(max(w for _, _, w, _ in frames), math.sqrt(area) * 1.15)
    order = sorted(range(len(objects)), key=lambda i: -frames[i][3])
    spot = {}
    row_y = row_h = 0.0          # aktuelle Reihe
    col_x = col_w = col_y = 0.0  # aktuelle Spalte darin, col_y = Füllhöhe
    started = False
    for i in order:
        _, _, w, h = frames[i]
        if not started:
            row_h, col_w, started = h, w, True
        elif col_y + h <= row_h + 1e-6 and w <= max(col_w, w) \
                and col_x + max(col_w, w) <= limit + 1e-6:
            col_w = max(col_w, w)             # passt auf die Spalte obendrauf
        elif col_x + col_w + gap + w <= limit + 1e-6:
            col_x, col_w, col_y = col_x + col_w + gap, w, 0.0   # neue Spalte
        else:                                                   # neue Reihe
            row_y, row_h = row_y + row_h + gap, h
            col_x, col_w, col_y = 0.0, w, 0.0
        spot[i] = (col_x, row_y + col_y)
        col_y += h + gap
    out = []
    for i, o in enumerate(objects):
        x0, y0 = frames[i][0], frames[i][1]
        tx, ty = spot[i]
        new = dict(o)
        new["points"] = [(px - x0 + tx, py - y0 + ty) for px, py in o["points"]]
        out.append(new)
    return out


def _outline_points(points, smooth, clear):
    """Eckpunkte des Umrisses samt Luftzugabe, der Reihe nach."""
    face = contour.contour_face(points, smooth)
    if clear > 0:
        try:
            grown = face.makeOffset2D(clear, join=2)     # spitze Ecken
            if (not grown.isNull() and grown.isValid()
                    and grown.Area > face.Area and len(grown.Faces) == 1):
                face = grown.Faces[0]
        except Exception:  # noqa: BLE001 - dann ohne Zugabe  # nosec B110
            pass
    return [(v.X, v.Y) for v in face.OuterWire.OrderedVertexes]


def finger_slot(points, width, reach=9.0, limits=None):
    """Lage einer Fingermulde quer durch einen Umriss.

    Sie liegt im Schwerpunkt quer zur längsten Ausdehnung und ragt auf
    beiden Seiten ``reach`` mm über das Teil hinaus. limits = (x0, y0, x1,
    y1) hält sie innerhalb des Bins. Gibt (Mitte, Richtung, Länge) zurück
    oder None, wenn kein Platz ist; die Länge misst von Rundung zu Rundung.
    """
    n = len(points)
    cx = sum(p[0] for p in points) / n
    cy = sum(p[1] for p in points) / n
    sxx = sum((p[0] - cx) ** 2 for p in points)
    syy = sum((p[1] - cy) ** 2 for p in points)
    sxy = sum((p[0] - cx) * (p[1] - cy) for p in points)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)       # Hauptachse
    ax, ay = math.cos(ang), math.sin(ang)
    dx, dy = -ay, ax                                 # quer dazu
    # die Mulde sitzt dort, wo das Teil entlang der Hauptachse mittig ist
    along = [(p[0] - cx) * ax + (p[1] - cy) * ay for p in points]
    mid = (min(along) + max(along)) / 2
    cx, cy = cx + ax * mid, cy + ay * mid
    hits = []
    for i in range(n):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % n]
        a1 = (x1 - cx) * ax + (y1 - cy) * ay
        a2 = (x2 - cx) * ax + (y2 - cy) * ay
        if (a1 > 0) != (a2 > 0):
            t = a1 / (a1 - a2)
            hits.append((x1 + t * (x2 - x1) - cx) * dx
                        + (y1 + t * (y2 - y1) - cy) * dy)
    if len(hits) < 2:
        return None
    lo, hi = min(hits) - reach, max(hits) + reach
    r = width / 2
    if limits is not None:
        x0, y0, x1, y1 = limits

        def inside(t):
            px, py = cx + dx * t, cy + dy * t
            return (x0 + r <= px <= x1 - r) and (y0 + r <= py <= y1 - r)
        if not inside((min(hits) + max(hits)) / 2):
            return None
        while lo < min(hits) and not inside(lo):
            lo += 0.5
        while hi > max(hits) and not inside(hi):
            hi -= 0.5
    c = (cx + dx * (lo + hi) / 2, cy + dy * (lo + hi) / 2)
    return c, (dx, dy), max(hi - lo, width + 0.5)


def _slot_sketch(sketch, center, direction, length, width, offset):
    """Langloch (zwei Geraden, zwei Halbkreise) in eine Skizze zeichnen."""
    import Sketcher
    r = width / 2
    h = max(length / 2 - r, 0.25)
    dx, dy = direction
    nx_, ny_ = -dy, dx
    cx, cy = center[0] + offset.x, center[1] + offset.y
    e1 = V(cx + dx * h, cy + dy * h, 0)
    e2 = V(cx - dx * h, cy - dy * h, 0)
    side = V(nx_ * r, ny_ * r, 0)
    th = math.atan2(dy, dx)
    up = V(0, 0, 1)
    sketch.addGeometry([
        Part.ArcOfCircle(Part.Circle(e1, up, r), th - math.pi / 2,
                         th + math.pi / 2),
        Part.LineSegment(e1 + side, e2 + side),
        Part.ArcOfCircle(Part.Circle(e2, up, r), th + math.pi / 2,
                         th + 3 * math.pi / 2),
        Part.LineSegment(e2 - side, e1 - side)], False)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):       # Ende an Anfang,
        sketch.addConstraint(Sketcher.Constraint("Tangent", a, 2, b, 1))


def _xy_plane(body):
    for feature in body.Origin.OriginFeatures:
        if getattr(feature, "Role", "") == "XY_Plane":
            return feature
    raise ValueError(tr("Der Body hat keine XY-Ebene"))


def _make_sketch_bin(doc, data, objects, prefer):
    """Bin als Part-Design-Body: je Objekt eine Skizze mit dem Umriss und
    eine Tasche mit der Tiefe. Gibt (Body, Bin, Skizzen, Taschen, Ursprung)
    zurück."""
    import Sketcher
    from . import switch
    clear = data["clearance"]
    outlines = [_outline_points(o["points"], data["smooth"], clear)
                for o in objects]
    xs = [p[0] for pts in outlines for p in pts]
    ys = [p[1] for pts in outlines for p in pts]
    x_min, y_min = min(xs), min(ys)
    wide, deep = max(xs) - x_min, max(ys) - y_min
    pitch = g.PITCH
    rim = g.FOOT_PROFILE[0][0] + 1.5          # Stapelrand plus Wand
    nx = max(int(math.ceil((wide + 2 * rim) / pitch)), 1)
    ny = max(int(math.ceil((deep + 2 * rim) / pitch)), 1)
    units = _bin_height_units(max(o["depth"] for o in objects), 0.0)
    top = units * g.HEIGHT_UNIT

    base_bin = f.create("Bin", doc, UnitsX=nx, UnitsY=ny,
                        HeightUnits=float(units), Filled=True)
    base_bin.Label = tr("Bin nach Foto")
    tools.place_free(base_bin, prefer)
    base = base_bin.Placement.Base
    origin = V(base.x + (nx * pitch - wide) / 2 - x_min,
               base.y + (ny * pitch - deep) / 2 - y_min, base.z)
    body = switch.make_body(base_bin)
    plane = _xy_plane(body)
    sketches, pockets = [], []
    for n, (o, pts) in enumerate(zip(objects, outlines), 1):
        sketch = body.newObject("Sketcher::SketchObject", "Umriss")
        sketch.Label = tr("Umriss Objekt %d") % n
        sketch.AttachmentSupport = [(plane, "")]
        sketch.MapMode = "FlatFace"
        sketch.AttachmentOffset = App.Placement(V(0, 0, base.z + top),
                                                App.Rotation())
        count = len(pts)
        for i in range(count):
            a, b_ = pts[i], pts[(i + 1) % count]
            sketch.addGeometry(Part.LineSegment(
                V(origin.x + a[0], origin.y + a[1], 0),
                V(origin.x + b_[0], origin.y + b_[1], 0)), False)
        for i in range(count):      # Ecken verbinden: Umriss bleibt zu
            sketch.addConstraint(Sketcher.Constraint(
                "Coincident", i, 2, (i + 1) % count, 1))
        doc.recompute()
        before = body.Shape.Volume
        pocket = body.newObject("PartDesign::Pocket", "Vertiefung")
        pocket.Label = tr("Vertiefung Objekt %d") % n
        pocket.Profile = sketch
        pocket.Length = float(o["depth"])
        doc.recompute()
        if body.Shape.Volume > before - 1e-3:      # schnitt ins Leere
            pocket.Reversed = not pocket.Reversed
            doc.recompute()
        if App.GuiUp:
            sketch.ViewObject.Visibility = False
        sketches.append(sketch)
        pockets.append(pocket)
        finger = data.get("finger")
        if finger:
            edge = rim + 0.3
            spot = finger_slot(
                pts, float(finger),
                limits=(base.x + edge - origin.x, base.y + edge - origin.y,
                        base.x + nx * pitch - edge - origin.x,
                        base.y + ny * pitch - edge - origin.y))
            if spot is not None:
                fs = body.newObject("Sketcher::SketchObject", "Fingermulde")
                fs.Label = tr("Fingermulde Objekt %d") % n
                fs.AttachmentSupport = [(plane, "")]
                fs.MapMode = "FlatFace"
                fs.AttachmentOffset = sketch.AttachmentOffset
                _slot_sketch(fs, spot[0], spot[1], spot[2], float(finger),
                             origin)
                doc.recompute()
                before = body.Shape.Volume
                fp = body.newObject("PartDesign::Pocket", "Mulde")
                fp.Label = tr("Mulde Objekt %d") % n
                fp.Profile = fs
                fp.Length = float(o["depth"])
                fp.Reversed = pocket.Reversed
                doc.recompute()
                if body.Shape.Volume > before - 1e-3 or not body.Shape.isValid():
                    App.Console.PrintWarning(
                        tr("Gridfinity Studio: Fingermulde für Objekt %d "
                           "ausgelassen\n") % n)
                    body.removeObject(fp)
                    doc.removeObject(fp.Name)
                    body.removeObject(fs)
                    doc.removeObject(fs.Name)
                    doc.recompute()
                elif App.GuiUp:
                    fs.ViewObject.Visibility = False
    doc.recompute()
    return body, base_bin, sketches, pockets, \
        V(origin.x, origin.y, base.z + top + g.LIP_HEIGHT + 0.5)


def build_all(doc, data, prefer=None):
    """Legt Bins samt Vertiefungen und das Kontrollfoto an.

    Ohne Seitenprofil entsteht je Bin ein Part-Design-Body: der Umriss als
    Skizze, die Tiefe als Tasche, beides in FreeCAD weiter änderbar. Mit
    Seitenprofil entsteht ein Ausschnitt-Bin mit einem Konturkörper, weil
    eine Tasche keine Form in der Höhe abbilden kann.

    Mehrere Objekte kommen je nach ``layout`` in ein gemeinsames Bin ("one")
    oder jedes in ein eigenes ("each"). Im gemeinsamen Bin liegen sie wie im
    Foto oder, mit ``gap``, im festgelegten Abstand zusammengerückt.
    Gibt (fertige Teile, Skizzen bzw. Konturkörper, Foto oder None) zurück.
    """
    objects = data.get("objects") or [
        {"points": data["points"], "depth": data["depth"]}]
    profile = data.get("profile") if len(objects) == 1 else None
    together = len(objects) == 1 or data.get("layout", "one") == "one"
    gap = data.get("gap")
    moved = together and len(objects) > 1 and gap is not None
    if moved:
        # der Abstand meint den Steg zwischen den Vertiefungen: gerechnet
        # wird mit den Umrissen samt Luftzugabe
        frames = []
        for o in objects:
            pts = _outline_points(o["points"], data["smooth"],
                                  data["clearance"])
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            frames.append((min(xs), min(ys), max(xs) - min(xs),
                           max(ys) - min(ys)))
        objects = arrange_objects(objects, float(gap), frames)
    parts, helpers, photo = [], [], None
    if profile:
        cut, made, at = _make_bin(doc, data, objects, prefer, profile)
        parts.append(cut)
        helpers += made
        photo = _add_photo(doc, data, at, at.z)
    else:
        groups = [objects] if together else [[o] for o in objects]
        for group in groups:
            body, _bin, sketches, _pockets, at = _make_sketch_bin(
                doc, data, group, prefer)
            parts.append(body)
            helpers += sketches
            if together and not moved:
                # nur dann liegt das Foto deckungsgleich über den Umrissen
                photo = _add_photo(doc, data, at, at.z)
    doc.recompute()
    return parts, helpers, photo


def build(doc, data, prefer=None):
    """Wie build_all, gibt aber nur das erste Teil und den ersten Helfer."""
    parts, helpers, photo = build_all(doc, data, prefer)
    return parts[0], helpers[0], photo


def pick_image(parent=None, title=None):
    path, _ = QtWidgets.QFileDialog.getOpenFileName(
        parent, title or tr("Foto wählen"), os.path.expanduser("~/Pictures"),
        tr("Bilder") + " (*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff)")
    return path
