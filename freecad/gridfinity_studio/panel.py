# SPDX-License-Identifier: LGPL-2.1-or-later
"""Einstellfeld für die wichtigsten Maße eines Teils.

Es öffnet sich direkt nach dem Erzeugen und per Doppelklick auf das Teil.
Jede Änderung baut den Körper sofort neu.
"""

from __future__ import annotations

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets

from . import geometry as g
from .i18n import tr

current = None      # das gerade offene Feld (auch für Tests)

TITLES = {"Bin": "Bin", "HoleBin": "Lochbin", "CutoutBin": "Ausschnitt-Bin",
          "Lid": "Deckel", "Baseplate": "Baseplate"}


class QuickPanel:
    def __init__(self, obj, created=False):
        self.obj = obj
        self.created = created
        self.doc = obj.Document
        self.widgets = {}
        # Stand beim Öffnen, damit Abbrechen sicher dorthin zurückführt
        self.backup = {
            name: getattr(obj, name)
            for name in ("UnitsX", "UnitsY", "HeightUnits", "StackingLip",
                         "CompartmentsX", "CompartmentsY", "Magnets",
                         "Screws", "HalfX", "HalfY", "SkipCells")
            if name in obj.PropertiesList}
        self.form = QtWidgets.QWidget()
        self.form.setWindowTitle(
            tr("%s einstellen") % tr(TITLES.get(
                getattr(obj, "GfsType", ""), "Teil")))
        lay = QtWidgets.QFormLayout(self.form)
        props = obj.PropertiesList

        self._int(lay, "UnitsX", "Felder breit", 1, 40)
        self._int(lay, "UnitsY", "Felder tief", 1, 40)
        if "HalfX" in props:
            row = QtWidgets.QHBoxLayout()
            for prop, text in (("HalfX", "+ ½ breit"), ("HalfY", "+ ½ tief")):
                cb = QtWidgets.QCheckBox(tr(text))
                cb.setChecked(bool(getattr(obj, prop)))
                cb.setToolTip(tr("Ein halbes Feld mehr, etwa 2,5 statt 2"))
                cb.toggled.connect(lambda on, p=prop: self._set(p, bool(on)))
                row.addWidget(cb)
                self.widgets[prop] = cb
            lay.addRow(tr("Halbe Felder"), row)
        if "SkipCells" in props:
            edit = QtWidgets.QLineEdit(str(obj.SkipCells))
            edit.setPlaceholderText(tr("z. B. 3,2; 3,3"))
            edit.setToolTip(
                tr("Felder, die der Bin auslässt, für L-, T- oder U-Formen. "
                   "Schreibweise Spalte,Reihe ab 1 von vorn links; mehrere "
                   "mit Semikolon trennen, Bereiche wie 2-3,2."))
            edit.editingFinished.connect(
                lambda e=edit: self._set("SkipCells", e.text().strip()))
            lay.addRow(tr("Felder auslassen"), edit)
            self.widgets["SkipCells"] = edit
        self.size = QtWidgets.QLabel()
        lay.addRow(tr("Außenmaß"), self.size)

        self.height_units = self.height_mm = None
        if "HeightUnits" in props:
            hu = QtWidgets.QDoubleSpinBox()
            hu.setRange(1, 60)
            hu.setDecimals(2)
            hu.setSingleStep(1)
            hu.setSuffix(tr(" x 7 mm"))
            hu.setValue(float(obj.HeightUnits))
            hu.valueChanged.connect(self._units_changed)
            lay.addRow(tr("Höhe in Einheiten"), hu)
            mm = QtWidgets.QDoubleSpinBox()
            mm.setRange(7, 500)
            mm.setDecimals(1)
            mm.setSingleStep(7)
            mm.setSuffix(tr(" mm"))
            mm.setToolTip(tr("Gesamthöhe von der Unterkante bis zur Oberkante, "
                          "mit Stapelrand"))
            mm.valueChanged.connect(self._mm_changed)
            lay.addRow(tr("Gesamthöhe"), mm)
            self.height_units, self.height_mm = hu, mm
        if "StackingLip" in props:
            cb = QtWidgets.QCheckBox(tr("Stapelrand (+%.1f mm)") % g.LIP_HEIGHT)
            cb.setChecked(bool(obj.StackingLip))
            cb.toggled.connect(self._lip_changed)
            lay.addRow("", cb)
            self.widgets["StackingLip"] = cb
        if "CompartmentsX" in props:
            self._int(lay, "CompartmentsX", "Fächer nebeneinander", 1, 30)
            self._int(lay, "CompartmentsY", "Fächer hintereinander", 1, 30)
        if "Magnets" in props and "HeightUnits" in props:
            for prop, text in (("Magnets", "Magnetlöcher im Boden"),
                               ("Screws", "Schraubenlöcher im Boden")):
                cb = QtWidgets.QCheckBox(tr(text))
                cb.setChecked(bool(getattr(obj, prop)))
                cb.setToolTip(tr("Größe und Form der Löcher stehen im "
                                 "Daten-Reiter unter Magnete und Schrauben."))
                cb.toggled.connect(lambda on, p=prop: self._set(p, bool(on)))
                lay.addRow("", cb)
                self.widgets[prop] = cb
        hint = QtWidgets.QLabel(
            tr("Alle weiteren Optionen stehen im Daten-Reiter des Teils."))
        hint.setWordWrap(True)
        lay.addRow(hint)

        self.timer = QtCore.QTimer(self.form)
        self.timer.setSingleShot(True)
        self.timer.setInterval(120)
        self.timer.timeout.connect(self._recompute)
        self.doc.openTransaction(tr("Gridfinity einstellen"))
        self._show_derived()

    # --- Aufbau ------------------------------------------------------------
    def _int(self, lay, prop, label, lo, hi):
        if prop not in self.obj.PropertiesList:
            return
        box = QtWidgets.QSpinBox()
        box.setRange(lo, hi)
        box.setValue(int(getattr(self.obj, prop)))
        box.valueChanged.connect(lambda v, p=prop: self._set(p, int(v)))
        lay.addRow(tr(label), box)
        self.widgets[prop] = box

    # --- Reaktionen --------------------------------------------------------
    def _lip(self):
        has = "StackingLip" in self.obj.PropertiesList
        return g.LIP_HEIGHT if (has and self.obj.StackingLip) else 0.0

    def _set(self, prop, value):
        setattr(self.obj, prop, value)
        self._show_derived()
        self.timer.start()

    def _units_changed(self, value):
        self._set("HeightUnits", float(value))

    def _mm_changed(self, value):
        units = max((float(value) - self._lip()) / g.HEIGHT_UNIT, 1.0)
        self._set("HeightUnits", round(units, 4))

    def _lip_changed(self, on):
        self._set("StackingLip", bool(on))

    def _show_derived(self):
        """Abhängige Anzeigen nachführen, ohne neue Signale auszulösen."""
        obj = self.obj
        pitch = float(getattr(obj.GridSize, "Value", obj.GridSize))
        ux = obj.UnitsX + 0.5 * bool(getattr(obj, "HalfX", False))
        uy = obj.UnitsY + 0.5 * bool(getattr(obj, "HalfY", False))
        self.size.setText(tr("%.1f x %.1f mm") % (
            ux * pitch - 2 * g.CLEARANCE
            if "HeightUnits" in obj.PropertiesList else ux * pitch,
            uy * pitch - 2 * g.CLEARANCE
            if "HeightUnits" in obj.PropertiesList else uy * pitch))
        if self.height_units is None:
            return
        for box, val in ((self.height_units, float(obj.HeightUnits)),
                         (self.height_mm,
                          float(obj.HeightUnits) * g.HEIGHT_UNIT + self._lip())):
            if abs(box.value() - val) > 1e-3:
                box.blockSignals(True)
                box.setValue(val)
                box.blockSignals(False)

    def _recompute(self):
        try:
            self.doc.recompute()
            if self.created and getattr(self.obj, "GfsType", "") in (
                    "Bin", "HoleBin") or (
                    self.created
                    and getattr(self.obj, "GfsType", "") == "CutoutBin"
                    and not self.obj.Tools):
                # ein neues Teil weicht aus, wenn es beim Wachsen anstößt
                from . import tools
                tools.place_free(self.obj, keep_if_free=True)
        except Exception as err:  # noqa: BLE001 - Feld soll offen bleiben
            App.Console.PrintError(tr("Gridfinity Studio: %s\n") % err)

    # --- Schnittstelle des Aufgabenbereichs --------------------------------
    def getStandardButtons(self):
        return QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel

    def accept(self):
        self.timer.stop()
        self.doc.recompute()
        self.doc.commitTransaction()
        self._close()
        return True

    def reject(self):
        self.timer.stop()
        self.doc.abortTransaction()
        if self.created:
            # ein eben erzeugtes Teil verschwindet beim Abbrechen wieder
            try:
                self.doc.removeObject(self.obj.Name)
            except Exception:  # noqa: BLE001 - schon weg  # nosec B110
                pass
        else:
            for name, value in self.backup.items():
                if getattr(self.obj, name) != value:
                    setattr(self.obj, name, value)
        self.doc.recompute()
        self._close()
        return True

    def _close(self):
        global current
        current = None
        Gui.Control.closeDialog()


def show(obj, created=False):
    """Öffnet das Einstellfeld; gibt es zurück oder None, wenn schon ein
    anderes Aufgabenfeld offen ist."""
    global current
    if Gui.Control.activeDialog():
        return None
    current = QuickPanel(obj, created)
    Gui.Control.showDialog(current)
    return current
