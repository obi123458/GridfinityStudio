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
out = open(S + "test_photo_side.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets, QtCore
    import Part
    app = QtWidgets.QApplication.instance()
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    from freecad.gridfinity_studio import photo, tools, features as f
    V = App.Vector
    top = photo.PhotoDialog(PHOTO, Gui.getMainWindow())
    top.show(); app.processEvents()
    top.handle_a.setPos(370, 790); top.handle_b.setPos(370, 1390); top.length.setValue(100.0)
    for x, y in ((572, 520), (812, 520), (812, 1158), (572, 1158)): top.add_point(x, y)
    top.close_contour(); top.depth.setValue(14.0)
    ok = top.buttons.button(QtWidgets.QDialogButtonBox.Ok)
    log("Knopf vorher:", ok.text()); top.want_side.setChecked(True); log("mit Häkchen:", ok.text())
    data = top.result_data()
    side = photo.PhotoDialog(PHOTO, Gui.getMainWindow(), mode="side")
    side.show(); app.processEvents()
    sok = side.buttons.button(QtWidgets.QDialogButtonBox.Ok)
    log("Seitenfenster:", side.windowTitle(), "| Lineal sichtbar:", side.handle_a.isVisible(), "| OK gesperrt:", not sok.isEnabled(), "|", sok.text(), "/", side.buttons.button(QtWidgets.QDialogButtonBox.Cancel).text())
    # Profil: 640 lang, 72 hoch (= 12 mm), Unterseite an beiden Enden über 120 px schräg hochgezogen um 42 px (= 7 mm)
    prof = [(240, 900), (880, 900), (880, 930), (760, 972), (360, 972), (240, 930)]
    for x, y in prof: side.add_point(x, y)
    side.close_contour(); app.processEvents()
    log("Anzeige:", side.size_label.text().replace("\n", " | "), "OK frei:", sok.isEnabled())
    side.grab().save(S + "photo_seite_fenster.png")
    data.update(side.result_side())
    log("Profil-Daten:", data["along"], data["mirror"], len(data["profile"]), "Punkte")
    doc = App.newDocument("Seite")
    cut, tool, ph = photo.build(doc, data)
    tb = tool.Shape.BoundBox
    log("Körper:", tool.TypeId, f.gfs_type(tool), "BBox %.2f x %.2f x %.2f" % (tb.XLength, tb.YLength, tb.ZLength), "gültig:", tool.Shape.isValid())
    log("Bin:", cut.UnitsX, "x", cut.UnitsY, "x", cut.HeightUnits, "gültig:", cut.Shape.isValid(), "Solids:", len(cut.Shape.Solids), "Kollision mit Körper: %.3f" % cut.Shape.common(tool.Shape).Volume)
    topz = cut.Placement.Base.z + cut.HeightUnits * 7
    cx = (tb.XMin + tb.XMax) / 2
    def floor_at(y):
        probe = Part.makeBox(4, 1.5, 60, V(cx - 2, y, cut.Placement.Base.z + 5))
        inside = probe.common(cut.Shape)
        return topz - inside.BoundBox.ZMax          # so tief ist die Tasche dort
    mid = floor_at((tb.YMin + tb.YMax) / 2); e1 = floor_at(tb.YMin + 2); e2 = floor_at(tb.YMax - 3.5); q = floor_at(tb.YMin + 10)
    log("Taschentiefe unter Oberkante: Mitte %.2f mm, 10 mm vom Ende %.2f mm, an den Enden %.2f / %.2f mm" % (mid, q, e1, e2))
    assert abs(mid - 14.5) < 0.3 and e1 < mid - 5 and e2 < mid - 5 and e1 < q < mid, (mid, q, e1, e2)
    lift = tool.Shape.copy(); lift.translate(V(0, 0, 20))
    log("Teil lässt sich senkrecht herausheben: Kollision %.3f" % cut.Shape.common(lift).Volume)
    # nachträglich umstellen
    v0 = cut.Shape.Volume
    tool.ProfileAlong = "Short side"; doc.recompute()
    log("auf kurze Seite umgestellt: Körperhöhe %.2f, Bin gültig %s, Volumen geändert %s" % (tool.Shape.BoundBox.ZLength, cut.Shape.isValid(), abs(cut.Shape.Volume - v0) > 10))
    tool.ProfileAlong = "Long side"; tool.SmoothProfile = True; doc.recompute()
    log("Profil weich: Bin gültig", cut.Shape.isValid(), "Kollision %.3f" % cut.Shape.common(tool.Shape).Volume)
    log("Druckliste zählt den Hilfskörper nicht mit:", [o.Name for o in tools.studio_objects(doc)], "Export:", [o.Name for o in tools.export_targets(doc)])
    # ohne Seitenfoto bleibt es das exakte Prisma
    d2 = top.result_data(); c2, t2, _ = photo.build(doc, d2)
    log("ohne Seitenfoto entsteht ein Part-Design-Body:", c2.TypeId, t2.TypeId)
    assert c2.TypeId == "PartDesign::Body" and t2.TypeId == "Sketcher::SketchObject"
    doc.saveAs(S + "seite_test.FCStd"); App.closeDocument(doc.Name)
    d3 = App.openDocument(S + "seite_test.FCStd"); t3 = d3.getObject(tool.Name) if False else [o for o in d3.Objects if f.gfs_type(o) == "PhotoBody"][0]
    t3.MirrorProfile = True; d3.recompute()
    log("nach Neuladen änderbar:", t3.Shape.isValid(), t3.State)
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
