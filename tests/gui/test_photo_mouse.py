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
out = open(S + "test_photo_mouse.log", "w")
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
    def at(x, y):
        return dlg.view.mapFromScene(QtCore.QPointF(x, y))
    # Klicks setzen Konturpunkte an der richtigen Bildstelle
    for x, y in ((580, 520), (812, 528), (812, 1150), (572, 1150)):
        QtTest.QTest.mouseClick(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, at(x, y)); app.processEvents()
    got = [(round(h.pos().x()), round(h.pos().y())) for h in dlg.points]
    log("Klicks ->", got)
    assert len(got) == 4 and all(abs(a - b) <= 3 for g_, w in zip(got, ((580, 520), (812, 528), (812, 1150), (572, 1150))) for a, b in zip(g_, w)), got
    # Griff des Lineals ziehen
    a0 = dlg.handle_a.pos(); p0 = at(a0.x(), a0.y()); p1 = at(370, 790)
    QtTest.QTest.mousePress(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, p0); app.processEvents()
    for t in (0.3, 0.6, 1.0):
        pm = QtCore.QPoint(int(p0.x() + (p1.x() - p0.x()) * t), int(p0.y() + (p1.y() - p0.y()) * t))
        ev = QtGui.QMouseEvent(QtCore.QEvent.MouseMove, QtCore.QPointF(pm), QtCore.QPointF(vp.mapToGlobal(pm)), QtCore.Qt.NoButton, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier)
        app.sendEvent(vp, ev); app.processEvents()
    QtTest.QTest.mouseRelease(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, p1); app.processEvents()
    log("Lineal-Griff gezogen:", (round(a0.x()), round(a0.y())), "->", (round(dlg.handle_a.pos().x()), round(dlg.handle_a.pos().y())), "Konturpunkte unverändert:", len(dlg.points))
    assert abs(dlg.handle_a.pos().x() - 370) <= 4 and abs(dlg.handle_a.pos().y() - 790) <= 4 and len(dlg.points) == 4
    # Konturpunkt nachträglich ziehen
    h = dlg.points[0]; q0 = at(h.pos().x(), h.pos().y()); q1 = at(572, 528)
    QtTest.QTest.mousePress(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, q0)
    ev = QtGui.QMouseEvent(QtCore.QEvent.MouseMove, QtCore.QPointF(q1), QtCore.QPointF(vp.mapToGlobal(q1)), QtCore.Qt.NoButton, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier)
    app.sendEvent(vp, ev); QtTest.QTest.mouseRelease(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, q1); app.processEvents()
    log("Konturpunkt verschoben ->", (round(h.pos().x()), round(h.pos().y())), "Punkte:", len(dlg.points))
    assert len(dlg.points) == 4
    # Mausrad zoomt
    z0 = dlg.view.transform().m11()
    c = vp.rect().center()
    wheel = QtGui.QWheelEvent(QtCore.QPointF(c), QtCore.QPointF(vp.mapToGlobal(c)), QtCore.QPoint(0, 0), QtCore.QPoint(0, 120), QtCore.Qt.NoButton, QtCore.Qt.NoModifier, QtCore.Qt.NoScrollPhase, False)
    app.sendEvent(vp, wheel); app.processEvents()
    log("Zoom:", round(z0, 3), "->", round(dlg.view.transform().m11(), 3))
    assert dlg.view.transform().m11() > z0
    # Knöpfe
    QtTest.QTest.mouseClick(dlg.close_btn, QtCore.Qt.LeftButton); app.processEvents()
    ok = dlg.buttons.button(QtWidgets.QDialogButtonBox.Ok)
    log("geschlossen:", dlg.closed, "OK frei:", ok.isEnabled())
    QtTest.QTest.mouseClick(vp, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, at(900, 900)); app.processEvents()
    log("Klick nach dem Schließen setzt keinen Punkt:", len(dlg.points) == 4)
    dlg.remove_last(); log("Punkt zurück öffnet wieder:", not dlg.closed, len(dlg.points))
    dlg.remove_last(); dlg.clear_contour(); log("neu beginnen:", len(dlg.points), "OK gesperrt:", not ok.isEnabled())
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
