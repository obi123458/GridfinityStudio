# SPDX-License-Identifier: LGPL-2.1-or-later
# GUI-Test für Gridfinity Studio; gestartet von tests/run_gui_tests.sh.
# Schreibt sein Protokoll nach $GFS_TEST_OUT; die letzte Zeile sagt, ob
# alles gelaufen ist.
import os
S = os.environ["GFS_TEST_OUT"].rstrip("/") + "/"
PHOTO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "docs", "images", "example_photo.jpg")
import traceback
import FreeCAD as App, FreeCADGui as Gui
out = open(S + "test_panel.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets, QtCore
    app = QtWidgets.QApplication.instance()
    QtWidgets.QMessageBox.information = staticmethod(lambda *a, **k: log("DIALOG:", a[-1]))
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    from freecad.gridfinity_studio import panel
    doc = App.newDocument("PanelTest")
    Gui.runCommand("GFS_Bin")
    pn = panel.current
    log("Feld offen:", pn is not None, bool(Gui.Control.activeDialog()), "Titel:", pn.form.windowTitle())
    b = doc.ActiveObject
    log("Start:", b.UnitsX, b.UnitsY, b.HeightUnits, "mm-Feld:", pn.height_mm.value(), "Außenmaß:", pn.size.text())
    pn.widgets["UnitsX"].setValue(3); pn.widgets["UnitsY"].setValue(2)
    pn.height_mm.setValue(60.0)
    pn.widgets["CompartmentsX"].setValue(3)
    app.processEvents(); QtCore.QThread.msleep(300); app.processEvents()
    bb = b.Shape.BoundBox
    log("Nach Eingabe:", b.UnitsX, b.UnitsY, round(b.HeightUnits, 3), b.CompartmentsX, "Körper:", round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2), "Einheiten-Feld:", round(pn.height_units.value(), 2), "Außenmaß:", pn.size.text())
    assert abs(bb.ZLength - 60.0) < 0.01 and abs(bb.XLength - 125.5) < 0.01, bb
    pn.widgets["StackingLip"].setChecked(False)
    app.processEvents(); QtCore.QThread.msleep(300); app.processEvents()
    log("Ohne Rand:", round(b.Shape.BoundBox.ZLength, 2), "mm-Feld:", round(pn.height_mm.value(), 2))
    assert abs(pn.height_mm.value() - b.Shape.BoundBox.ZLength) < 0.01
    pn.height_units.setValue(4)
    pn.accept()
    log("Nach OK:", round(b.Shape.BoundBox.ZLength, 2), "Feld zu:", not Gui.Control.activeDialog(), panel.current is None, "Objekte:", len(doc.Objects))
    assert abs(b.Shape.BoundBox.ZLength - 28.0) < 0.01
    doc.undo(); doc.recompute()
    log("Rückgängig stellt den Stand vor dem Feld her:", b.UnitsX, b.UnitsY, b.HeightUnits)
    doc.redo(); doc.recompute()
    # Abbrechen bei neu erzeugtem Teil entfernt es
    Gui.runCommand("GFS_HoleBin"); n = len(doc.Objects)
    panel.current.widgets["UnitsX"].setValue(4); panel.current.reject()
    log("Abbrechen neu:", n, "->", len(doc.Objects), "Feld zu:", not Gui.Control.activeDialog())
    assert len(doc.Objects) == n - 1
    # Doppelklick auf vorhandenes Teil, Abbrechen stellt Werte zurück
    b.ViewObject.Proxy.doubleClicked(b.ViewObject)
    pn = panel.current
    pn.widgets["UnitsX"].setValue(5); app.processEvents(); QtCore.QThread.msleep(300); app.processEvents()
    mid = b.UnitsX; pn.reject()
    log("Doppelklick + Abbrechen:", mid, "->", b.UnitsX, "Körper:", round(b.Shape.BoundBox.XLength, 2), "Objekte:", len(doc.Objects))
    assert b.UnitsX == 3 and abs(b.Shape.BoundBox.XLength - 125.5) < 0.01
    # halbe Felder, Felder auslassen, Magnete und Schrauben
    b.ViewObject.Proxy.doubleClicked(b.ViewObject); pn = panel.current
    v0 = b.Shape.Volume
    pn.widgets["HalfX"].setChecked(True); pn.widgets["Magnets"].setChecked(True); pn.widgets["Screws"].setChecked(True)
    pn.widgets["SkipCells"].setText("3-4,2"); pn.widgets["SkipCells"].editingFinished.emit()
    app.processEvents(); QtCore.QThread.msleep(400); app.processEvents()
    bb = b.Shape.BoundBox
    log("Neue Felder:", b.HalfX, b.Magnets, b.Screws, repr(b.SkipCells), "Breite:", round(bb.XLength, 2), "Außenmaß:", pn.size.text(), "gültig:", b.Shape.isValid(), len(b.Shape.Solids))
    assert b.HalfX and b.Magnets and b.Screws and b.SkipCells == "3-4,2"
    assert abs(bb.XLength - 146.5) < 0.01 and b.Shape.isValid() and len(b.Shape.Solids) == 1 and b.Shape.Volume < v0
    assert pn.size.text().startswith("146.5")
    pn.widgets["SkipCells"].setText("9,9"); pn.widgets["SkipCells"].editingFinished.emit()
    app.processEvents(); QtCore.QThread.msleep(400); app.processEvents()
    log("Ungültige Eingabe lässt das Feld offen:", panel.current is pn)
    assert panel.current is pn
    pn.reject()
    log("Abbrechen stellt zurück:", b.HalfX, b.Magnets, repr(b.SkipCells), round(b.Shape.BoundBox.XLength, 2))
    assert not b.HalfX and not b.Magnets and b.SkipCells == "" and abs(b.Shape.BoundBox.XLength - 125.5) < 0.01 and b.Shape.isValid()
    for cmd in ("GFS_Baseplate", "GFS_Lid"):
        Gui.runCommand(cmd); pn = panel.current
        log(cmd, "Feld:", sorted(pn.widgets), "Höhe:", pn.height_mm is not None, pn.size.text()); pn.accept()
    # freie Felder: drei Bins nacheinander, dann auf Baseplate
    d2 = App.newDocument("Frei")
    names = []
    for cmd in ("GFS_Bin", "GFS_PartsBin", "GFS_HoleBin"):
        Gui.runCommand(cmd); panel.current.accept(); names.append(d2.ActiveObject)
    log("ohne Platte:", [(o.Label, round(o.Placement.Base.x / 42, 2), round(o.Placement.Base.y / 42, 2)) for o in names])
    Gui.runCommand("GFS_Baseplate"); panel.current.accept(); pl = d2.ActiveObject
    log("Baseplate bei x =", round(pl.Placement.Base.x, 1))
    Gui.Selection.clearSelection()
    Gui.runCommand("GFS_Bin"); nb = d2.ActiveObject; pn = panel.current
    log("neuer Bin auf Platte:", round((nb.Placement.Base.x - pl.Placement.Base.x) / 42, 2), round(nb.Placement.Base.y / 42, 2))
    pn.accept()
    Gui.runCommand("GFS_Bin"); nb2 = d2.ActiveObject; pn = panel.current
    p0 = (round((nb2.Placement.Base.x - pl.Placement.Base.x) / 42, 2), round(nb2.Placement.Base.y / 42, 2))
    pn.widgets["UnitsY"].setValue(3); app.processEvents(); QtCore.QThread.msleep(300); app.processEvents()
    p1 = (round((nb2.Placement.Base.x - pl.Placement.Base.x) / 42, 2), round(nb2.Placement.Base.y / 42, 2))
    log("zweiter Bin:", p0, "nach Vergrößern auf 2x3:", p1, "Überschneidung:", round(nb2.Shape.common(nb.Shape).Volume, 2))
    pn.accept()
    objs = [o for o in d2.Objects if getattr(o, "GfsType", "") in ("Bin", "HoleBin")]
    worst = max(objs[i].Shape.common(objs[j].Shape).Volume for i in range(len(objs)) for j in range(i + 1, len(objs)))
    log("größte Überschneidung aller Bins:", round(worst, 3)); assert worst < 0.01
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
