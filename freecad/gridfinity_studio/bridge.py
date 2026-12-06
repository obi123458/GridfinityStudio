# SPDX-License-Identifier: LGPL-2.1-or-later
"""KI-Zugang zu Gridfinity Studio.

Ein KI-Programm (über den MCP-Server im Ordner ``mcp``) kann damit Bins
anlegen und vor allem im Foto-Fenster mithelfen: Maßstab setzen, Konturen
vorschlagen, das Ergebnis ansehen und korrigieren.

Sicherheit:
- Der Zugang ist aus, bis man ihn in FreeCAD ausdrücklich einschaltet, und
  nach jedem Start von FreeCAD wieder aus.
- Er lauscht nur auf diesem Rechner (127.0.0.1) und verlangt ein Kennwort,
  das bei jedem Einschalten neu ausgewürfelt und in einer nur für den
  Benutzer lesbaren Datei abgelegt wird.
- Er führt keinen fremden Code aus. Erlaubt ist nur die feste Liste von
  Befehlen in ``OPS`` unten.
- Vor dem Einschalten fragt FreeCAD nach und nennt, was eine verbundene KI
  tun kann und welche Daten an sie gehen.
- Auf alles außerhalb des Protokolls (keine gültige Anfrage, falsches
  Kennwort, unbekannter Befehl) folgt eine Fehlermeldung, dann wird die
  Verbindung geschlossen.
"""

from __future__ import annotations

import base64
import json
import os
import secrets

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

from PySide import QtNetwork

from . import features as f
from . import tools
from .i18n import tr

BIN_KINDS = ("Bin", "HoleBin", "CutoutBin", "Lid", "Baseplate")
HIDDEN_PROPS = {"Proxy", "Shape", "ExpressionEngine", "ShapeMaterial",
                "Label2", "_ElementMapVersion", "Visibility", "GfsType"}
MAX_LINE = 32 * 1024 * 1024


def connection_file():
    """Datei mit Port und Kennwort für den MCP-Server."""
    return os.path.join(App.getUserAppDataDir(), "GridfinityStudio_mcp.json")


def _png_b64(pixmap_or_image):
    data = QtCore.QByteArray()
    buf = QtCore.QBuffer(data)
    buf.open(QtCore.QIODevice.WriteOnly)
    pixmap_or_image.save(buf, "PNG")
    buf.close()
    return base64.b64encode(bytes(data)).decode("ascii")


def _plain(value):
    """Eigenschaftswert als einfache, in JSON darstellbare Größe."""
    if hasattr(value, "Value"):
        return float(value.Value)
    if isinstance(value, (bool, int, float, str)) or value is None:
        return value
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if hasattr(value, "x") and hasattr(value, "y"):
        return [value.x, value.y, getattr(value, "z", 0.0)]
    if hasattr(value, "Name"):
        return value.Name
    return str(value)


class Bridge(QtCore.QObject):
    """Nimmt Befehle des MCP-Servers an und führt sie in FreeCAD aus."""

    changed = QtCore.Signal()

    def __init__(self):
        super().__init__()
        self.server = None
        self.token = ""  # nosec B105 - leert das Kennwort
        self.buffers = {}
        self.dialog = None          # offenes Foto-Fenster
        self.calls = 0

    # --- ein- und ausschalten ---------------------------------------------
    def running(self):
        return self.server is not None and self.server.isListening()

    def start(self):
        if self.running():
            return
        self.server = QtNetwork.QTcpServer(self)
        if not self.server.listen(QtNetwork.QHostAddress.LocalHost, 0):
            err = self.server.errorString()
            self.server = None
            raise RuntimeError(tr("Der KI-Zugang lässt sich nicht öffnen: %s")
                               % err)
        self.server.newConnection.connect(self._accept)
        self.token = secrets.token_urlsafe(32)
        path = connection_file()
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as fh:
            json.dump({"port": self.server.serverPort(), "token": self.token,
                       "pid": os.getpid()}, fh)
        os.chmod(path, 0o600)
        app = QtWidgets.QApplication.instance()
        if app is not None and not getattr(self, "_quit_hooked", False):
            app.aboutToQuit.connect(self._on_quit)   # Zugangsdatei entfernen
            self._quit_hooked = True
        App.Console.PrintMessage(
            tr("Gridfinity Studio: KI-Zugang eingeschaltet (nur dieser "
            "Rechner, Port %d)\n") % self.server.serverPort())
        self.changed.emit()

    def _on_quit(self):
        if self.running():
            self.stop()

    def stop(self):
        if self.server is not None:
            self.server.close()
            self.server = None
        self.token = ""  # nosec B105 - leert das Kennwort
        for sock in list(self.buffers):
            sock.disconnectFromHost()
        self.buffers = {}
        try:
            os.remove(connection_file())
        except OSError:
            pass
        App.Console.PrintMessage(tr("Gridfinity Studio: KI-Zugang "
                                 "ausgeschaltet\n"))
        self.changed.emit()

    # --- Verbindung ---------------------------------------------------------
    def _accept(self):
        while self.server is not None and self.server.hasPendingConnections():
            sock = self.server.nextPendingConnection()
            self.buffers[sock] = b""
            sock.readyRead.connect(lambda s=sock: self._read(s))
            sock.disconnected.connect(lambda s=sock: self._gone(s))

    def _gone(self, sock):
        self.buffers.pop(sock, None)
        sock.deleteLater()

    def _read(self, sock):
        if sock not in self.buffers:
            return
        self.buffers[sock] += bytes(sock.readAll())
        if len(self.buffers[sock]) > MAX_LINE:
            sock.disconnectFromHost()
            return
        while b"\n" in self.buffers.get(sock, b""):
            line, rest = self.buffers[sock].split(b"\n", 1)
            self.buffers[sock] = rest
            reply, close = self._handle(line)
            sock.write(json.dumps(reply).encode("utf-8") + b"\n")
            sock.flush()
            if close:       # außerhalb des Protokolls: Verbindung beenden
                self.buffers.pop(sock, None)
                sock.disconnectFromHost()
                return

    def _handle(self, line):
        """Antwort und ob die Verbindung danach geschlossen wird.

        Geschlossen wird bei allem, was nicht zum Protokoll gehört: keine
        gültige Anfrage oder kein gültiges Kennwort.
        """
        try:
            msg = json.loads(line.decode("utf-8"))
            if not isinstance(msg, dict):
                raise ValueError
        except Exception:  # noqa: BLE001
            return {"ok": False, "error": tr("Ungültige Anfrage")}, True
        given = str(msg.get("token", ""))
        if not self.token or not secrets.compare_digest(given, self.token):
            return {"ok": False,
                    "error": tr("Kennwort fehlt oder ist falsch")}, True
        op = OPS.get(msg.get("op"))
        if op is None:
            return {"ok": False,
                    "error": tr("Unbekannter Befehl: %s") % msg.get("op")}, True
        self.calls += 1
        try:
            return {"ok": True,
                    "result": op(self, **(msg.get("args") or {}))}, False
        except TypeError as err:
            return {"ok": False,
                    "error": tr("Falsche Angaben: %s") % err}, False
        except Exception as err:  # noqa: BLE001 - Meldung an die KI
            return {"ok": False, "error": str(err)}, False

    # --- Hilfen -------------------------------------------------------------
    def _doc(self):
        return App.ActiveDocument or App.newDocument("Gridfinity")

    def _object(self, name):
        doc = self._doc()
        obj = doc.getObject(name)
        if obj is None:
            found = [o for o in doc.Objects if o.Label == name]
            obj = found[0] if found else None
        if obj is None or not f.gfs_type(obj):
            raise ValueError(tr("Kein Gridfinity-Teil mit dem Namen %s") % name)
        return obj

    def _describe(self, obj):
        props = {n: _plain(getattr(obj, n)) for n in obj.PropertiesList
                 if n not in HIDDEN_PROPS and "Hidden"
                 not in obj.getEditorMode(n)}
        bb = obj.Shape.BoundBox if not obj.Shape.isNull() else None
        return {"name": obj.Name, "label": obj.Label,
                "kind": f.gfs_type(obj), "properties": props,
                "size_mm": [round(bb.XLength, 2), round(bb.YLength, 2),
                            round(bb.ZLength, 2)] if bb else None,
                "valid": bool(not obj.Shape.isNull()
                              and obj.Shape.isValid())}

    def _apply(self, obj, props):
        for name, value in (props or {}).items():
            if name in HIDDEN_PROPS or name not in obj.PropertiesList:
                raise ValueError(tr("%s hat keine Eigenschaft %s")
                                 % (obj.Label, name))
            if name == "Placement":
                value = App.Placement(App.Vector(*value[:3]), App.Rotation())
            setattr(obj, name, value)

    def _photo(self):
        if self.dialog is None or not self.dialog.isVisible():
            raise ValueError(tr("Es ist kein Foto-Fenster offen. Zuerst "
                             "photo_open aufrufen."))
        return self.dialog

    # --- Befehle: Teile -----------------------------------------------------
    def op_info(self):
        doc = App.ActiveDocument
        return {"addon": "Gridfinity Studio",
                "freecad": ".".join(App.Version()[:3]),
                "document": doc.Name if doc else None,
                "kinds": list(BIN_KINDS), "holders": list(f.HOLDERS),
                "photo_window_open": bool(self.dialog is not None
                                          and self.dialog.isVisible())}

    def op_list(self):
        doc = App.ActiveDocument
        if doc is None:
            return []
        return [self._describe(o) for o in tools.studio_objects(doc)]

    def op_create(self, kind="Bin", properties=None, holder=None,
                  place_on_free_cells=True):
        if kind not in BIN_KINDS:
            raise ValueError(tr("Art muss eine von %s sein") % list(BIN_KINDS))
        doc = self._doc()
        doc.openTransaction(tr("KI: %s anlegen") % kind)
        try:
            if holder and holder not in f.HOLDERS:
                by_de = {v: k for k, v in f.HOLDER_NAMES_DE.items()}
                if holder not in by_de:
                    raise ValueError(tr("Unbekannter Halter: %s") % holder)
                holder = by_de[holder]
            preset = dict(f.HOLDERS[holder]) if holder else {}
            if holder and kind != "HoleBin":
                raise ValueError(tr("Halter gibt es nur als HoleBin"))
            obj = f.create(kind, doc, **preset)
            self._apply(obj, properties)
            doc.recompute()
            if kind == "Baseplate":
                tools.place_plate_beside(obj)
            elif place_on_free_cells and kind in tools.BIN_KINDS:
                tools.place_free(obj)
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
        return self._describe(obj)

    def op_set(self, name, properties):
        obj = self._object(name)
        doc = obj.Document
        doc.openTransaction(tr("KI: %s ändern") % obj.Label)
        try:
            self._apply(obj, properties)
            doc.recompute()
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
        return self._describe(obj)

    def op_fill(self, baseplate, max_size=2, height_units=3.0):
        plate = self._object(baseplate)
        doc = plate.Document
        doc.openTransaction(tr("KI: Platte füllen"))
        try:
            made = tools.fill_plate(plate, int(max_size),
                                    HeightUnits=float(height_units))
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
        return [self._describe(o) for o in made]

    def op_arrange(self, baseplate=None):
        doc = self._doc()
        bins = [o for o in tools.studio_objects(doc, tools.BIN_KINDS)
                if not getattr(o, "Tools", None)]
        plate = self._object(baseplate) if baseplate else None
        doc.openTransaction(tr("KI: Bins anordnen"))
        try:
            left = tools.arrange(bins, plate)
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
        return {"arranged": len(bins) - len(left),
                "no_room": [o.Label for o in left]}

    def op_print_list(self):
        doc = self._doc()
        rows = []
        for obj in tools.studio_objects(doc):
            kind, grid, size, vol = tools.describe(obj)
            rows.append({"label": obj.Label, "kind": kind, "grid": grid,
                         "size_mm": size, "volume_cm3": round(vol, 1)})
        return rows

    def op_export(self, folder, fmt="stl", names=None):
        doc = self._doc()
        if names:
            targets = [self._object(n) for n in names]
        else:
            targets = tools.export_targets(doc)
        return tools.export(targets, os.path.expanduser(folder), fmt)

    def op_view(self, width=1200, height=900):
        """Bild der 3D-Ansicht, damit die KI das Ergebnis sieht."""
        view = Gui.ActiveDocument.ActiveView if Gui.ActiveDocument else None
        if view is None or not hasattr(view, "saveImage"):
            raise ValueError(tr("Es ist keine 3D-Ansicht offen"))
        import shutil
        import tempfile
        # eigener, nur für den Benutzer lesbarer Ordner, nie der gemeinsame
        # Temp-Ordner des Systems
        folder = tempfile.mkdtemp(prefix="gfs_view_",
                                  dir=App.getUserAppDataDir())
        try:
            path = os.path.join(folder, "view.png")
            Gui.SendMsgToActiveView("ViewFit")
            view.saveImage(path, int(width), int(height), "Current")
            with open(path, "rb") as fh:
                data = base64.b64encode(fh.read()).decode("ascii")
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        return {"png_base64": data}

    # --- Befehle: Foto-Fenster ---------------------------------------------
    def op_photo_open(self, path):
        from . import photo
        path = os.path.expanduser(path)
        if not os.path.isfile(path):
            raise ValueError(tr("Die Bilddatei gibt es nicht: %s") % path)
        if self.dialog is not None:
            self.dialog.close()
        self.dialog = photo.PhotoDialog(path, Gui.getMainWindow())
        self.dialog.setModal(False)
        self.dialog.accepted.connect(self._photo_accepted)
        self.dialog.show()
        return self.op_photo_state()

    def _photo_accepted(self):
        """Der Mensch hat im Fenster selbst auf „Bin erzeugen“ geklickt."""
        if self.dialog is not None and self.dialog.finished():
            try:
                self._build_from_dialog()
            except Exception as err:  # noqa: BLE001
                App.Console.PrintError(tr("Gridfinity Studio: %s\n") % err)

    def op_photo_state(self):
        d = self._photo()
        k = d.mm_per_pixel()
        a, b = d.handle_a.pos(), d.handle_b.pos()
        objects = []
        for n, c in enumerate(d.contours):
            objects.append({
                "index": n, "closed": c.closed, "depth_mm": c.depth,
                "points": [[round(h.pos().x(), 1), round(h.pos().y(), 1)]
                           for h in c.handles],
                "size_mm": ([round((c.box()[2] - c.box()[0]) * k, 1),
                             round((c.box()[3] - c.box()[1]) * k, 1)]
                            if c.handles else None)})
        return {"image": d.path, "image_size_px": list(d.image_size),
                "ruler": {"a": [a.x(), a.y()], "b": [b.x(), b.y()],
                          "length_mm": d.length.value()},
                "mm_per_pixel": round(k, 5), "objects": objects,
                "active_object": d.active,
                "clearance_mm": d.clearance.value(),
                "smooth": d.smooth.isChecked(),
                "layout": "one" if d.one_bin.isChecked() else "each",
                "gap_mm": d.gap.value() if d.use_gap.isChecked() else None,
                "finger_mm": (d.finger.value() if d.use_finger.isChecked()
                              else None),
                "ready": d.buttons.button(
                    QtWidgets.QDialogButtonBox.Ok).isEnabled()}

    def op_photo_set_scale(self, a, b, length_mm):
        d = self._photo()
        d.handle_a.setPos(float(a[0]), float(a[1]))
        d.handle_b.setPos(float(b[0]), float(b[1]))
        d.length.setValue(float(length_mm))
        d.refresh_overlays()
        return self.op_photo_state()

    def op_photo_add_object(self, points, depth_mm=10.0):
        d = self._photo()
        if len(points) < 3:
            raise ValueError(tr("Eine Kontur braucht mindestens drei Punkte"))
        if d.points and not d.closed:
            raise ValueError(tr("Das aktuelle Objekt ist noch offen. Erst "
                             "schließen oder mit photo_remove_object "
                             "entfernen."))
        if d.points:
            d.new_object()
        for x, y in points:
            d.add_point(float(x), float(y))
        d.close_contour()
        d.depth.setValue(float(depth_mm))
        d.current.depth = float(depth_mm)
        d.refresh_overlays()
        return self.op_photo_state()

    def op_photo_edit_object(self, index, points=None, depth_mm=None):
        d = self._photo()
        d.set_active(int(index))
        if d.active != int(index):
            raise ValueError(tr("Objekt %s gibt es nicht") % index)
        if points is not None:
            if len(points) < 3:
                raise ValueError(tr("Eine Kontur braucht mindestens drei "
                                 "Punkte"))
            d.clear_contour()
            for x, y in points:
                d.add_point(float(x), float(y))
            d.close_contour()
        if depth_mm is not None:
            d.depth.setValue(float(depth_mm))
            d.current.depth = float(depth_mm)
        d.refresh_overlays()
        return self.op_photo_state()

    def op_photo_remove_object(self, index):
        d = self._photo()
        d.set_active(int(index))
        if d.active != int(index):
            raise ValueError(tr("Objekt %s gibt es nicht") % index)
        d.delete_object()
        return self.op_photo_state()

    def op_photo_options(self, clearance_mm=None, smooth=None, layout=None,
                         gap_mm="keep", finger_mm="keep"):
        d = self._photo()
        if clearance_mm is not None:
            d.clearance.setValue(float(clearance_mm))
        if smooth is not None:
            d.smooth.setChecked(bool(smooth))
        if layout is not None:
            if layout not in ("one", "each"):
                raise ValueError(tr("layout muss one oder each sein"))
            (d.one_bin if layout == "one" else d.each_bin).setChecked(True)
        if finger_mm != "keep":
            d.use_finger.setChecked(finger_mm is not None)
            if finger_mm is not None:
                d.finger.setValue(float(finger_mm))
        if gap_mm != "keep":
            d.use_gap.setChecked(gap_mm is not None)
            if gap_mm is not None:
                d.gap.setValue(float(gap_mm))
        d.refresh_overlays()
        return self.op_photo_state()

    def op_photo_screenshot(self, region=None, whole_window=False):
        """Bild des Foto-Fensters mit Lineal und Konturen.

        region: [x0, y0, x1, y1] in Bildpunkten des Fotos, auf die gezoomt
        wird; ohne Angabe das ganze Foto.
        """
        d = self._photo()
        if region:
            x0, y0, x1, y1 = [float(v) for v in region]
            rect = QtCore.QRectF(x0, y0, x1 - x0, y1 - y0)
        else:
            rect = QtCore.QRectF(0, 0, *d.image_size)
        d.view.fitInView(rect, QtCore.Qt.KeepAspectRatio)
        d.refresh_overlays()
        QtWidgets.QApplication.processEvents()
        shot = d.grab() if whole_window else d.view.grab()
        return {"png_base64": _png_b64(shot)}

    def op_photo_crop(self, region, scale=3.0, grid=20):
        """Ausschnitt des reinen Fotos, vergrößert und mit Koordinatenraster.

        So kann die KI Kanten und Lineal-Striche auf wenige Bildpunkte genau
        ablesen. Die Beschriftung zeigt Bildpunkte des Originalfotos.
        """
        d = self._photo()
        x0, y0, x1, y1 = [int(round(float(v))) for v in region]
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, d.image_size[0]), min(y1, d.image_size[1])
        if x1 - x0 < 2 or y1 - y0 < 2:
            raise ValueError(tr("Der Ausschnitt ist leer"))
        scale = max(min(float(scale), 12.0), 0.2)
        while (x1 - x0) * scale > 2400 or (y1 - y0) * scale > 2400:
            scale *= 0.8
        grid = max(int(grid), 2)
        part = d.image.copy(x0, y0, x1 - x0, y1 - y0).scaled(
            int((x1 - x0) * scale), int((y1 - y0) * scale),
            QtCore.Qt.IgnoreAspectRatio, QtCore.Qt.SmoothTransformation)
        part = part.convertToFormat(QtGui.QImage.Format_RGB32)
        painter = QtGui.QPainter(part)
        pen = QtGui.QPen(QtGui.QColor(0, 255, 255))
        pen.setWidth(1)
        font = painter.font()
        font.setPixelSize(11)
        painter.setFont(font)
        gx = (x0 // grid + 1) * grid
        while gx < x1:
            px = int((gx - x0) * scale)
            painter.setPen(pen)
            painter.drawLine(px, 0, px, part.height())
            painter.setPen(QtGui.QColor(255, 255, 0))
            painter.drawText(px + 2, 12, str(gx))
            gx += grid
        gy = (y0 // grid + 1) * grid
        while gy < y1:
            py = int((gy - y0) * scale)
            painter.setPen(pen)
            painter.drawLine(0, py, part.width(), py)
            painter.setPen(QtGui.QColor(255, 255, 0))
            painter.drawText(2, py + 12, str(gy))
            gy += grid
        painter.end()
        return {"png_base64": _png_b64(part), "scale": scale,
                "region": [x0, y0, x1, y1]}

    def _build_from_dialog(self):
        from . import photo
        d = self.dialog
        doc = self._doc()
        data = d.result_data()
        doc.openTransaction(tr("Vertiefung nach Foto"))
        try:
            parts, helpers, _photo = photo.build_all(doc, data)
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
        try:
            Gui.SendMsgToActiveView("ViewFit")
        except Exception:  # noqa: BLE001  # nosec B110
            pass
        out = []
        for part in parts:
            bb = part.Shape.BoundBox
            out.append({"name": part.Name, "label": part.Label,
                        "size_mm": [round(bb.XLength, 2),
                                    round(bb.YLength, 2),
                                    round(bb.ZLength, 2)],
                        "valid": bool(part.Shape.isValid())})
        return {"parts": out,
                "sketches_or_bodies": [h.Label for h in helpers]}

    def op_photo_build(self, keep_window_open=False):
        d = self._photo()
        if not d.finished() or d.mm_per_pixel() <= 0:
            raise ValueError(tr("Es gibt noch kein fertig geschlossenes Objekt"))
        if any(c.handles and not c.closed for c in d.contours):
            raise ValueError(tr("Ein Objekt ist noch offen"))
        result = self._build_from_dialog()
        if not keep_window_open:
            d.blockSignals(True)        # kein zweites Erzeugen über accepted
            d.close()
            d.blockSignals(False)
            self.dialog = None
        return result

    def op_photo_close(self):
        if self.dialog is not None:
            self.dialog.reject()
            self.dialog = None
        return {"closed": True}


OPS = {
    "info": Bridge.op_info,
    "list": Bridge.op_list,
    "create": Bridge.op_create,
    "set": Bridge.op_set,
    "fill": Bridge.op_fill,
    "arrange": Bridge.op_arrange,
    "print_list": Bridge.op_print_list,
    "export": Bridge.op_export,
    "view": Bridge.op_view,
    "photo_open": Bridge.op_photo_open,
    "photo_state": Bridge.op_photo_state,
    "photo_set_scale": Bridge.op_photo_set_scale,
    "photo_add_object": Bridge.op_photo_add_object,
    "photo_edit_object": Bridge.op_photo_edit_object,
    "photo_remove_object": Bridge.op_photo_remove_object,
    "photo_options": Bridge.op_photo_options,
    "photo_screenshot": Bridge.op_photo_screenshot,
    "photo_crop": Bridge.op_photo_crop,
    "photo_build": Bridge.op_photo_build,
    "photo_close": Bridge.op_photo_close,
}

_bridge = None


def instance():
    global _bridge
    if _bridge is None:
        _bridge = Bridge()
    return _bridge
