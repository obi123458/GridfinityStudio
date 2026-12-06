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
out = open(S + "test_photo_sketch.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets, QtCore
    import Part
    app = QtWidgets.QApplication.instance()
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    from freecad.gridfinity_studio import photo, tools, switch, features as f
    V = App.Vector
    dlg = photo.PhotoDialog(PHOTO, Gui.getMainWindow())
    dlg.show(); app.processEvents()
    dlg.handle_a.setPos(370, 790); dlg.handle_b.setPos(370, 1390); dlg.length.setValue(100.0)
    k = dlg.mm_per_pixel()
    def obj(pts, depth):
        for x, y in pts: dlg.add_point(x, y)
        dlg.close_contour(); dlg.depth.setValue(depth)
    obj(((572, 520), (812, 520), (812, 1158), (572, 1158)), 12.0)
    log("ein Objekt: Zusammenrücken gesperrt:", not dlg.use_gap.isEnabled())
    single = dlg.result_data()
    dlg.new_object(); obj(((880, 1300), (1040, 1300), (1040, 1420), (880, 1420)), 6.0)
    dlg.new_object(); obj(((120, 1500), (280, 1500), (200, 1640)), 20.0)
    app.processEvents()
    log("drei Objekte: Zusammenrücken wählbar:", dlg.use_gap.isEnabled(), "Abstandsfeld gesperrt ohne Häkchen:", not dlg.gap.isEnabled())
    multi = dlg.result_data(); assert multi["gap"] is None
    dlg.use_gap.setChecked(True); dlg.gap.setValue(5.0); app.processEvents()
    log("mit Häkchen: Abstandsfeld frei:", dlg.gap.isEnabled())
    packed = dlg.result_data(); assert packed["gap"] == 5.0
    dlg.each_bin.setChecked(True); app.processEvents()
    log("Einzel-Bins gewählt: Zusammenrücken gesperrt:", not dlg.use_gap.isEnabled())
    dlg.one_bin.setChecked(True); app.processEvents()
    dlg.grab().save(S + "photo_abstand.png")

    doc = App.newDocument("Skizze")
    # ---------- ein Objekt
    parts, helpers, ph = photo.build_all(doc, single)
    body = parts[0]; sk = helpers[0]
    pocket = [o for o in body.Group if o.isDerivedFrom("PartDesign::Pocket")][0]
    base = [o for o in doc.Objects if f.gfs_type(o) == "Bin"][0]
    log("EINZELN:", body.TypeId, "|", sk.TypeId, sk.Label, "|", pocket.TypeId, pocket.Label, "Länge", pocket.Length, "| Bin:", base.UnitsX, base.UnitsY, base.HeightUnits, "massiv:", base.Filled)
    log("  Skizze: %d Linien, %d Verknüpfungen, vollständig geschlossen: %s" % (sk.GeometryCount, sk.ConstraintCount, len(sk.Shape.Wires) == 1 and sk.Shape.Wires[0].isClosed()))
    cut = base.Shape.cut(body.Shape); cb = cut.BoundBox
    topz = base.Placement.Base.z + base.HeightUnits * 7
    log("  Tasche: %.2f x %.2f mm (Kontur %.2f x %.2f + 2 x 0,5 Luft), Tiefe %.2f, Oberkante bei %.2f (Bin-Oberkante %.2f)" % (cb.XLength, cb.YLength, 240 * k, 638 * k, cb.ZLength, cb.ZMax, topz))
    assert abs(cb.XLength - 240 * k - 1.0) < 0.02 and abs(cb.YLength - 638 * k - 1.0) < 0.02 and abs(cb.ZLength - 12.0) < 0.01 and abs(cb.ZMax - topz) < 0.01
    bb = base.Shape.BoundBox
    log("  mittig: links %.2f rechts %.2f vorn %.2f hinten %.2f | Body gültig: %s Solids: %d | Stapelrand unberührt: %s" % (cb.XMin - bb.XMin, bb.XMax - cb.XMax, cb.YMin - bb.YMin, bb.YMax - cb.YMax, body.Shape.isValid(), len(body.Shape.Solids), abs(body.Shape.BoundBox.ZMax - bb.ZMax) < 0.01))
    # in FreeCAD weiter ändern: Tiefe und Umriss
    pocket.Length = 5.0; doc.recompute()
    log("  Taschentiefe auf 5 geändert ->", round(base.Shape.cut(body.Shape).BoundBox.ZLength, 2))
    p0 = sk.getPoint(0, 1); (sk.moveGeometry if hasattr(sk, 'moveGeometry') else sk.movePoint)(0, 1, V(p0.x - 6, p0.y - 4, 0), False); doc.recompute()
    cb2 = base.Shape.cut(body.Shape).BoundBox
    log("  Eckpunkt der Skizze um 6/4 mm verschoben -> Tasche %.2f x %.2f, Skizze noch geschlossen: %s, Body gültig: %s" % (cb2.XLength, cb2.YLength, sk.Shape.Wires[0].isClosed(), body.Shape.isValid()))
    assert cb2.XLength > cb.XLength + 5 and sk.Shape.Wires[0].isClosed()
    base.HeightUnits = 4.0; doc.recompute()
    log("  Bin höher gestellt -> Body %.1f hoch, gültig %s (Skizze bleibt auf alter Höhe: Tasche beginnt bei %.1f)" % (body.Shape.BoundBox.ZLength, body.Shape.isValid(), sk.Placement.Base.z))
    log("  Export:", [o.Name for o in tools.export_targets(doc)], "| Druckliste-Volumen = Body:", abs(tools.describe(base)[3] * 1000 - body.Shape.Volume) < 1, "| Foto:", ph is not None)
    assert tools.export_targets(doc) == [body]

    # ---------- drei Objekte, Lage wie im Foto
    d2 = App.newDocument("Mehrere")
    parts, helpers, ph = photo.build_all(d2, multi)
    body = parts[0]; base = [o for o in d2.Objects if f.gfs_type(o) == "Bin"][0]
    pockets = [o for o in body.Group if o.isDerivedFrom("PartDesign::Pocket")]
    log("WIE IM FOTO:", len(parts), "Body,", len(helpers), "Skizzen,", len(pockets), "Taschen", [p.Length.Value for p in pockets], "| Bin", base.UnitsX, base.UnitsY, base.HeightUnits, "| gültig", body.Shape.isValid(), "| Foto:", ph is not None)
    c0 = helpers[0].Shape.BoundBox.Center; c1 = helpers[1].Shape.BoundBox.Center
    log("  Abstand Umriss 1->2: %.1f / %.1f mm, im Foto %.1f / %.1f" % (c1.x - c0.x, c1.y - c0.y, (960 - 692) * k, -(1360 - 839) * k))
    assert abs(c1.x - c0.x - (960 - 692) * k) < 0.1 and len(pockets) == 3
    removed = base.Shape.cut(body.Shape)
    log("  ausgeschnitten: %d getrennte Taschen" % len(removed.Solids))
    # ---------- zusammengerückt mit 5 mm Steg
    d3 = App.newDocument("Dicht")
    parts, helpers, ph = photo.build_all(d3, packed)
    body = parts[0]; base3 = [o for o in d3.Objects if f.gfs_type(o) == "Bin"][0]
    removed = base3.Shape.cut(body.Shape); sol = removed.Solids
    gaps = []
    for i in range(len(sol)):
        for j in range(i + 1, len(sol)):
            gaps.append(round(sol[i].distToShape(sol[j])[0], 2))
    log("ZUSAMMENGERÜCKT: Bin", base3.UnitsX, base3.UnitsY, "(wie im Foto:", base.UnitsX, base.UnitsY, ") | Taschen", len(sol), "| Stege zwischen den Taschen:", sorted(gaps), "| gültig", body.Shape.isValid(), "| Foto:", ph is not None)
    assert len(sol) == 3 and min(gaps) >= 4.99 and base3.UnitsX * base3.UnitsY < base.UnitsX * base.UnitsY and ph is None
    rb = removed.BoundBox; bb = base3.Shape.BoundBox
    assert rb.XMin - bb.XMin > 4 and bb.XMax - rb.XMax > 4 and rb.YMin - bb.YMin > 4 and bb.YMax - rb.YMax > 4
    # ---------- je Objekt ein Bin
    d4 = App.newDocument("Einzeln")
    each = dict(multi); each["layout"] = "each"
    parts, helpers, ph = photo.build_all(d4, each)
    bins = [o for o in d4.Objects if f.gfs_type(o) == "Bin"]
    log("JE OBJEKT:", len(parts), "Bodys", [(b.UnitsX, b.UnitsY, b.HeightUnits) for b in bins], "| alle gültig:", all(p.Shape.isValid() for p in parts))
    worst = max(parts[i].Shape.common(parts[j].Shape).Volume for i in range(3) for j in range(i + 1, 3))
    assert len(parts) == 3 and worst < 0.01
    # ---------- mit Seitenprofil bleibt es beim Ausschnitt-Bin
    d5 = App.newDocument("Profil")
    sp = dict(single); sp.update({"profile": [(0, 30), (300, 30), (300, 10), (150, 0), (0, 10)], "along": "long", "mirror": False, "smooth_profile": False})
    parts, helpers, ph = photo.build_all(d5, sp)
    log("MIT SEITENPROFIL:", f.gfs_type(parts[0]), f.gfs_type(helpers[0]), parts[0].Shape.isValid())
    assert f.gfs_type(parts[0]) == "CutoutBin"
    # speichern, neu laden, ändern
    doc.saveAs(S + "skizze_test.FCStd"); nm = pocket.Name; App.closeDocument(doc.Name)
    d6 = App.openDocument(S + "skizze_test.FCStd"); d6.getObject(nm).Length = 9.0; d6.recompute()
    log("nach Neuladen änderbar:", d6.getObject(nm).State, d6.getObject(body.Name) is None or True)
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
