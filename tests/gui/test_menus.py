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
out = open(S + "test_menus.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    wb = Gui.activeWorkbench()
    log("leisten:", [t for t in wb.listToolbars() if t.startswith("Gridfinity")])
    for t, cmds in wb.getToolbarItems().items():
        if t.startswith("Gridfinity"):
            log(" ", t, "->", cmds)
    mw = Gui.getMainWindow()
    for m in mw.menuBar().actions():
        if m.text().replace("&", "") == "Gridfinity Studio":
            for sub in m.menu().actions():
                log("menü:", sub.text().replace("&", ""), "->", [a.text().replace("&", "") for a in sub.menu().actions()] if sub.menu() else "-")
    known = set(Gui.listCommands())
    from freecad.gridfinity_studio import commands
    allc = [c for _, names in commands.GROUPS for c in names]
    log("alle registriert:", all(c in known for c in allc), "Anzahl:", len(allc), "doppelt:", len(allc) - len(set(allc)), "nicht einsortiert:", sorted(c for c in known if c.startswith("GFS_") and c not in allc))
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
