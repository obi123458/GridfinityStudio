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
out = open(S + "test_photo_snap.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets, QtCore, QtGui
    from PySide6 import QtTest
    app = QtWidgets.QApplication.instance()
    from freecad.gridfinity_studio import photo
    dlg = photo.PhotoDialog(PHOTO, Gui.getMainWindow())
    dlg.show(); app.processEvents()
    vp = dlg.view.viewport()
    def at(x, y): return dlg.view.mapFromScene(QtCore.QPointF(x, y))
    def click(x, y):
        QtTest.QTest.mouseClick(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, at(x, y)); app.processEvents()
    def drag(h, x, y):
        q0 = at(h.pos().x(), h.pos().y()); q1 = at(x, y)
        QtTest.QTest.mousePress(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, q0)
        ev = QtGui.QMouseEvent(QtCore.QEvent.MouseMove, QtCore.QPointF(q1), QtCore.QPointF(vp.mapToGlobal(q1)), QtCore.Qt.NoButton, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier)
        app.sendEvent(vp, ev); QtTest.QTest.mouseRelease(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, q1); app.processEvents()
    z = dlg._zoom(); log("Zoom %.3f, Fangradius im Bild: %.0f Bildpunkte" % (z, photo.SNAP_PIXELS / z))
    click(572, 520); click(574, 522); click(640, 560)
    log("Klick auf den Start bei nur einem Punkt tut nichts:", len(dlg.points) == 2 and not dlg.closed)
    assert len(dlg.points) == 2 and not dlg.closed
    dlg.clear_contour()
    for x, y in ((572, 520), (812, 520), (812, 1158), (572, 1158)): click(x, y)
    log("vier Punkte:", len(dlg.points), "Start grün:", dlg.points[0].brush().color().name(), "andere:", dlg.points[1].brush().color().name())
    click(584, 530)
    log("Klick auf den Startgriff -> geschlossen:", dlg.closed); dlg.remove_last()
    click(594, 538)
    log("Klick nahe Start -> geschlossen:", dlg.closed, "Punkte bleiben 4:", len(dlg.points) == 4, "OK frei:", dlg.buttons.button(QtWidgets.QDialogButtonBox.Ok).isEnabled())
    assert dlg.closed and len(dlg.points) == 4
    dlg.grab().save(S + "photo_snap.png")
    # weit weg: normaler Punkt
    dlg.clear_contour()
    for x, y in ((572, 520), (812, 520), (812, 1158)): click(x, y)
    click(572, 700)
    log("Klick weit vom Start setzt Punkt:", len(dlg.points) == 4 and not dlg.closed)
    assert len(dlg.points) == 4 and not dlg.closed
    # letzten Punkt auf den Start ziehen
    click(600, 900); n = len(dlg.points)
    drag(dlg.points[-1], 576, 524)
    log("letzten Punkt auf Start gezogen -> geschlossen:", dlg.closed, "Punkte:", n, "->", len(dlg.points))
    assert dlg.closed and len(dlg.points) == n - 1
    # mittleren Punkt in Startnähe ziehen schließt nicht
    dlg.remove_last(); mid = dlg.points[1]; drag(mid, 580, 528)
    log("mittleren Punkt zum Start gezogen schließt nicht:", not dlg.closed)
    assert not dlg.closed
    # abgeschaltet
    dlg.clear_contour(); dlg.auto_close.setChecked(False)
    for x, y in ((572, 520), (812, 520), (812, 1158), (572, 1158)): click(x, y)
    click(594, 538)
    log("ohne Häkchen: Punkt statt Schließen:", len(dlg.points) == 5 and not dlg.closed)
    assert len(dlg.points) == 5 and not dlg.closed
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
