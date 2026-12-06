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
out = open(S + "test_part_design.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets
    import Part, Sketcher
    QtWidgets.QMessageBox.information = staticmethod(lambda *a, **k: log("DIALOG:", a[-1]))
    log("vor dem Laden nichts angemeldet:", "GFS_PartDesign" not in Gui.listCommands())
    assert "GFS_PartDesign" not in Gui.listCommands() and "GFS_Back" not in Gui.listCommands()
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    from freecad.gridfinity_studio import panel, tools, switch, features as f
    log("Leiste Sonstiges:", Gui.activeWorkbench().getToolbarItems().get("Gridfinity Sonstiges"))
    doc = App.newDocument("PD")
    Gui.runCommand("GFS_Bin"); panel.current.accept(); b = doc.ActiveObject
    b.HeightUnits = 4.0; doc.recompute()
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(b)
    Gui.runCommand("GFS_PartDesign")
    body = switch.body_of(b)
    log("Arbeitsbereich:", Gui.activeWorkbench().name(), "Body:", body.Label if body else None, "Grundkörper:", body.BaseFeature.Name, "Bin sichtbar:", b.ViewObject.Visibility, "Body sichtbar:", body.ViewObject.Visibility)
    log("aktiver Body:", getattr(Gui.ActiveDocument.ActiveView.getActiveObject("pdbody"), "Name", None), "gleiches Volumen:", abs(body.Shape.Volume - b.Shape.Volume) < 0.01)
    mw = Gui.getMainWindow()
    bars = [tb.windowTitle() for tb in mw.findChildren(QtWidgets.QToolBar) for a in tb.actions() if a.objectName() == "GFS_Back" or "Zurück zu Gridfinity" in a.text()]
    log("Part Design unverändert:", bars == [])
    assert bars == [], bars
    # eigener Ausschnitt: Skizze oben auf die Vorderwand-Ebene, Tasche durch
    sk = body.newObject("Sketcher::SketchObject", "Skizze")
    sk.AttachmentSupport = [(doc.getObject("XY_Plane") or body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(42, 21, 0), App.Vector(0, 0, 1), 6), False)
    doc.recompute()
    pocket = body.newObject("PartDesign::Pocket", "Tasche")
    pocket.Profile = sk; pocket.Type = 1; pocket.Midplane = True
    doc.recompute()
    v_cut = body.Shape.Volume
    log("Tasche:", pocket.State, "Body gültig:", body.Shape.isValid(), "Volumen Bin %.0f -> Body %.0f" % (b.Shape.Volume, v_cut))
    assert v_cut < b.Shape.Volume - 50
    b.UnitsX = 3; b.HeightUnits = 6.0; doc.recompute()
    log("Bin geändert -> Body folgt:", round(body.Shape.BoundBox.XLength, 1), round(body.Shape.BoundBox.ZLength, 1), "Tasche bleibt:", body.Shape.Volume < b.Shape.Volume - 50, pocket.State)
    assert abs(body.Shape.BoundBox.XLength - 125.5) < 0.01
    tg = tools.export_targets(doc)
    log("Export nimmt:", [o.Name for o in tg])
    assert body in tg and b not in tg
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(b); n = len(doc.Objects)
    Gui.runCommand("GFS_PartDesign")
    log("zweiter Aufruf legt keinen neuen Body an:", len(doc.Objects) == n)
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    log("zurück:", Gui.activeWorkbench().name())
    Gui.Selection.clearSelection(); Gui.runCommand("GFS_PartDesign")
    log("ohne Auswahl nur Wechsel:", Gui.activeWorkbench().name(), len(doc.Objects) == n)
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
