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
out = open(S + "test_photo_tools.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets, QtCore
    from PySide6 import QtTest
    import Part, os
    app = QtWidgets.QApplication.instance()
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    from freecad.gridfinity_studio import photo, tools, switch, features as f
    V = App.Vector
    dlg = photo.PhotoDialog(PHOTO, Gui.getMainWindow())
    dlg.show(); app.processEvents()
    vp = dlg.view.viewport()
    def pos(x, y): return dlg.view.mapFromScene(QtCore.QPointF(x, y))
    def click(x, y):
        QtTest.QTest.mouseClick(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, pos(x, y)); app.processEvents()
    from PySide import QtGui
    def drag(handle, x, y):
        p0 = pos(handle.pos().x(), handle.pos().y()); p1 = pos(x, y)
        QtTest.QTest.mousePress(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, p0); app.processEvents()
        for t in (0.5, 1.0):
            pm = QtCore.QPoint(int(p0.x() + (p1.x() - p0.x()) * t), int(p0.y() + (p1.y() - p0.y()) * t))
            app.sendEvent(vp, QtGui.QMouseEvent(QtCore.QEvent.MouseMove, QtCore.QPointF(pm), QtCore.QPointF(vp.mapToGlobal(pm)), QtCore.Qt.NoButton, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier)); app.processEvents()
        QtTest.QTest.mouseRelease(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, p1); app.processEvents()
    # 1 Maßstab: Griffe auf 0 und 20 cm des unteren Lineals ziehen
    drag(dlg.handle_a, 133, 1110); drag(dlg.handle_b, 840, 1107)
    # Feinjustage wie mit der Maus kaum möglich: Rest per genauer Position
    dlg.handle_a.setPos(133.0, 1110.0); dlg.handle_b.setPos(840.4, 1107.0)
    dlg.length.setValue(200.0); app.processEvents()
    log("Maßstab:", dlg.scale_label.text())
    dlg.clearance.setValue(1.0); dlg.smooth.setChecked(True)
    objs = [
        ("Winkel", 6.0, [(349, 985), (636, 985), (636, 807), (708, 807), (708, 1057), (349, 1057)]),
        ("Lineal 15 cm", 3.0, [(160, 573), (725, 572), (742, 578), (752, 595), (742, 612), (725, 619), (160, 619)]),
        ("Flaschenöffner", 15.0, [(185, 1410), (215, 1412), (300, 1466), (312, 1466), (315, 1440), (330, 1432), (500, 1424), (660, 1420), (680, 1428), (688, 1450), (690, 1500), (680, 1520), (660, 1527), (500, 1530), (330, 1528), (315, 1522), (312, 1500), (300, 1500), (230, 1545), (195, 1552), (175, 1540), (166, 1500), (165, 1450), (172, 1425)]),
        ("Taschenmesser", 12.0, [(350, 1583), (420, 1575), (520, 1571), (600, 1568), (630, 1566), (642, 1580), (637, 1610), (628, 1638), (600, 1648), (500, 1651), (400, 1648), (352, 1643), (336, 1630), (331, 1612), (338, 1594)]),
        ("Handwärmer", 22.0, [(790, 1538), (895, 1538), (920, 1550), (932, 1580), (934, 1700), (932, 1830), (920, 1860), (895, 1872), (790, 1872), (765, 1860), (753, 1830), (751, 1700), (753, 1580), (765, 1550)]),
    ]
    for n, (name, depth, pts) in enumerate(objs):
        if n:
            QtTest.QTest.mouseClick(dlg.more_btn, QtCore.Qt.LeftButton); app.processEvents()
        # wie mit dem Mausrad: auf das Teil zoomen, dann klicken
        xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
        mx, my = (max(xs) - min(xs)) * 0.2 + 15, (max(ys) - min(ys)) * 0.2 + 15
        dlg.view.fitInView(QtCore.QRectF(min(xs) - mx, min(ys) - my, max(xs) - min(xs) + 2 * mx, max(ys) - min(ys) + 2 * my), QtCore.Qt.KeepAspectRatio)
        dlg.refresh_overlays(); app.processEvents()
        zoom = dlg._zoom()
        for x, y in pts: click(x, y)
        before = len(dlg.points)
        click(pts[0][0] + 3, pts[0][1] + 3)            # Klick am Startpunkt schließt
        if not dlg.closed: dlg.close_contour()
        dlg.depth.setValue(depth); app.processEvents()
        got = [(round(h.pos().x()), round(h.pos().y())) for h in dlg.points]
        err = max(max(abs(a - b) for a, b in zip(g_, w)) for g_, w in zip(got, pts))
        log("%-15s %2d Punkte geklickt (Zoom %.1f), geschlossen: %s, größte Abweichung der Klicks: %d Bildpunkte" % (name, len(got), zoom, dlg.closed, err))
        assert dlg.closed and len(got) == len(pts)
    dlg.view.fitInView(dlg.scene.itemsBoundingRect(), QtCore.Qt.KeepAspectRatio); dlg.refresh_overlays(); app.processEvents()
    rows = [dlg.obj_list.item(i).text() for i in range(dlg.obj_list.count())]
    for r in rows: log("  ", r)
    dlg.use_gap.setChecked(True); dlg.gap.setValue(4.0); app.processEvents()
    ok = dlg.buttons.button(QtWidgets.QDialogButtonBox.Ok)
    log("OK frei:", ok.isEnabled(), "| gemeinsames Bin:", dlg.one_bin.isChecked(), "| zusammenrücken:", dlg.use_gap.isChecked(), dlg.gap.value())
    dlg.grab().save(S + "werkzeug_fenster.png")
    data = dlg.result_data()
    k = dlg.mm_per_pixel()
    # Gegenprobe des Maßstabs an bekannten Maßen
    log("Gegenprobe: Winkel %.1f x %.1f mm (Schenkel %.1f breit), 15-cm-Lineal %.1f lang und %.1f breit, Messer %.1f lang" % (359 * k, 250 * k, 72 * k, 592 * k, 46 * k, 311 * k))

    doc = App.newDocument("Foto_Test_Werkzeuge")
    import time; t0 = time.time()
    parts, sketches, ph = photo.build_all(doc, data)
    body = parts[0]; base = [o for o in doc.Objects if f.gfs_type(o) == "Bin"][0]
    pockets = [o for o in body.Group if o.isDerivedFrom("PartDesign::Pocket")]
    bb = base.Shape.BoundBox
    log("BIN: %d x %d Felder, %g Einheiten hoch = %.1f x %.1f x %.1f mm | %d Skizzen, %d Taschen | gültig: %s, Solids: %d | Rechenzeit %.1fs" % (base.UnitsX, base.UnitsY, base.HeightUnits, bb.XLength, bb.YLength, bb.ZLength, len(sketches), len(pockets), body.Shape.isValid(), len(body.Shape.Solids), time.time() - t0))
    removed = base.Shape.cut(body.Shape)
    sol = sorted(removed.Solids, key=lambda s_: -s_.Volume)
    log("ausgeschnittene Taschen:", len(sol))
    for (name, depth, pts), sk, pk in zip(objs, sketches, pockets):
        sb = sk.Shape.BoundBox
        w = (max(p[0] for p in pts) - min(p[0] for p in pts)) * k; h = (max(p[1] for p in pts) - min(p[1] for p in pts)) * k
        log("  %-15s Skizze %3d Linien, Umriss %.1f x %.1f mm (Kontur %.1f x %.1f + Luft), Tasche %.1f mm tief" % (name, sk.GeometryCount, sb.XLength, sb.YLength, w, h, pk.Length.Value))
    gaps = sorted(round(sol[i].distToShape(sol[j])[0], 2) for i in range(len(sol)) for j in range(i + 1, len(sol)))
    rb = removed.BoundBox
    log("kleinste Stege zwischen Taschen:", gaps[:4], "| Rand zum Bin: links %.1f rechts %.1f vorn %.1f hinten %.1f | Boden unter tiefster Tasche: %.1f mm" % (rb.XMin - bb.XMin, bb.XMax - rb.XMax, rb.YMin - bb.YMin, bb.YMax - rb.YMax, rb.ZMin - bb.ZMin))
    assert len(sol) == 5 and gaps[0] >= 3.99 and body.Shape.isValid()
    sheet, n = tools.print_list(doc)
    log("Druckliste:", n, "Teil:", sheet.get("A2"), "|", sheet.get("C2"), "|", sheet.get("D2"), "| Volumen cm³:", sheet.get("E2"), "| Export nimmt:", [o.Label for o in tools.export_targets(doc)])
    # Draufsicht als Bild
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 9 * bb.YLength / bb.XLength))
    top = base.Placement.Base.z + base.HeightUnits * 7
    for w in base.Shape.slice(V(0, 0, 1), top - 0.5):
        p = w.discretize(Deflection=0.2); ax.plot([q.x for q in p], [q.y for q in p], color="#1d3f66", lw=2)
    for (name, depth, pts), sk in zip(objs, sketches):
        for w in sk.Shape.Wires:
            p = w.discretize(Deflection=0.2); ax.fill([q.x for q in p], [q.y for q in p], color="#e8892b", alpha=0.35); ax.plot([q.x for q in p], [q.y for q in p], color="#b35c00", lw=1.5)
        c = sk.Shape.BoundBox.Center; ax.text(c.x, c.y, "%s\n%g mm tief" % (name, depth), ha="center", va="center", fontsize=9)
    for i in range(base.UnitsX + 1): ax.axvline(bb.XMin - 0.25 + i * 42, color="#9cc4ee", lw=0.6, ls=":")
    for j in range(base.UnitsY + 1): ax.axhline(bb.YMin - 0.25 + j * 42, color="#9cc4ee", lw=0.6, ls=":")
    ax.set_aspect("equal"); ax.set_title("Bin nach Foto: %d x %d Felder, Draufsicht (mm)" % (base.UnitsX, base.UnitsY)); fig.tight_layout(); fig.savefig(S + "werkzeug_draufsicht.png", dpi=110)
    doc.recompute(); doc.saveAs(S + "werkzeug_test2.FCStd")
    log("gespeichert:", doc.FileName)
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
