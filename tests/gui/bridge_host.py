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
out = open(S + "bridge_host.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    import os
    from PySide import QtCore, QtWidgets
    QtWidgets.QMessageBox.information = staticmethod(lambda *a, **k: log("DIALOG:", a[-1].replace("\n", " | ")[:160]))
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    from freecad.gridfinity_studio import bridge
    log("Zugang beim Start aus:", not bridge.instance().running(), "| Datei fehlt:", not os.path.exists(bridge.connection_file()))
    asked = []
    box = QtWidgets.QMessageBox
    box.warning = staticmethod(lambda *a, **k: (asked.append(a[2]), box.No)[1])
    Gui.runCommand("GFS_MCP")
    assert asked and not bridge.instance().running(), "Zugang trotz Nein an"
    log("Rückfrage:", asked[0].split("\n")[0], "| nach Nein aus:", not bridge.instance().running())
    box.warning = staticmethod(lambda *a, **k: box.Yes)
    Gui.runCommand("GFS_MCP")
    b = bridge.instance()
    mode = oct(os.stat(bridge.connection_file()).st_mode & 0o777)
    log("FILE", bridge.connection_file())
    log("an:", b.running(), "| Dateirechte:", mode)
    def watch():
        if os.path.exists(S + "bridge_stop"):
            log("Aufrufe insgesamt:", b.calls)
            Gui.runCommand("GFS_MCP")
            log("aus:", not b.running(), "| Datei weg:", not os.path.exists(bridge.connection_file()))
            log("ENDE"); out.close(); os._exit(0)
    t = QtCore.QTimer(Gui.getMainWindow()); t.timeout.connect(watch); t.start(300)
    Gui.getMainWindow()._gfs_timer = t
    log("READY")
except Exception:
    log("FEHLER\n" + traceback.format_exc()); out.close()
    import os; os._exit(1)
