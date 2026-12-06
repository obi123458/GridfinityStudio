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
out = open(S + "test_commands.log", "w")
def log(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    from PySide import QtWidgets
    QtWidgets.QMessageBox.information = staticmethod(lambda *a, **k: log("DIALOG:", a[-1].replace("\n", " | ")))
    pick = {"item": ""}
    QtWidgets.QInputDialog.getItem = staticmethod(lambda *a, **k: (pick["item"], True))
    QtWidgets.QInputDialog.getInt = staticmethod(lambda *a, **k: (2, True))
    QtWidgets.QInputDialog.getDouble = staticmethod(lambda *a, **k: (4.0, True))
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    wb = Gui.activeWorkbench()
    log("befehle:", sorted(c for c in Gui.listCommands() if c.startswith("GFS_")))
    from freecad.gridfinity_studio import panel, tools, features as f
    doc = App.newDocument("Cmd")
    Gui.runCommand("GFS_Baseplate"); panel.current.accept(); plate = doc.ActiveObject
    Gui.Selection.clearSelection()
    for key in ("SD cards", "AA batteries", "1/4 inch bits"):
        pick["item"] = f.holder_label(key)
        Gui.runCommand("GFS_Holder"); h = doc.ActiveObject
        log("GFS_Holder ->", h.Label, h.HoleShape, "Feld offen:", panel.current is not None, "auf Platte:", tools._inside_plate(h, plate), "icon:", h.ViewObject.Proxy.getIcon().split("/")[-1])
        panel.current.accept()
    Gui.runCommand("GFS_PartsBin"); pb = doc.ActiveObject; panel.current.accept()
    pb.LabelText = "M3;M4;M5"; doc.recompute()
    log("Etikettentext:", pb.Shape.isValid(), pb.State)
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(pb); Gui.Selection.addSelection(h)
    n = len(doc.Objects); Gui.runCommand("GFS_Duplicate")
    new = doc.Objects[n:]
    log("GFS_Duplicate ->", [(o.Label, getattr(o, "LabelText", "-")) for o in new], "Auswahl:", [o.Name for o in Gui.Selection.getSelection()])
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(plate)
    n = len(doc.Objects); log("frei vorher:", len(tools.free_cells(plate)))
    Gui.runCommand("GFS_Fill")
    log("GFS_Fill ->", [(o.UnitsX, o.UnitsY, o.HeightUnits) for o in doc.Objects[n:]], "frei danach:", len(tools.free_cells(plate)))
    bins = [o for o in doc.Objects if f.gfs_type(o) in tools.BIN_KINDS]
    worst = max(bins[i].Shape.common(bins[j].Shape).Volume for i in range(len(bins)) for j in range(i + 1, len(bins)))
    log("Bins:", len(bins), "größte Überschneidung:", round(worst, 3), "alle gültig:", all(o.Shape.isValid() for o in bins))
    assert worst < 0.01
    Gui.runCommand("GFS_Fill")
    log("FERTIG OHNE FEHLER")
except Exception:
    log("FEHLER\n" + traceback.format_exc())
finally:
    out.close()
    import os; os._exit(0)
