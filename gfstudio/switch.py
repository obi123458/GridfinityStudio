"""Wechsel zwischen Gridfinity Studio und Part Design.

Part Design arbeitet nur an Bodys. „In Part Design bearbeiten" legt deshalb
um ein Gridfinity-Teil einen Body, dessen Grundkörper das Teil ist. Der Body
folgt dem Teil weiter: Ändert man später Felder oder Höhe, rechnen die
eigenen Taschen und Aufsätze neu.
"""

from __future__ import annotations

import os

import FreeCAD as App
import FreeCADGui as Gui
from .i18n import tr

ICONS = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                     "Resources", "icons")
STUDIO = "GridfinityStudioWorkbench"
PART_DESIGN = "PartDesignWorkbench"


def body_of(obj):
    """Body, der ``obj`` als Grundkörper hat, oder None."""
    for parent in obj.InList:
        if parent.isDerivedFrom("PartDesign::Body") and \
                getattr(parent, "BaseFeature", None) is obj:
            return parent
        if parent.isDerivedFrom("PartDesign::FeatureBase"):
            for body in parent.InList:
                if body.isDerivedFrom("PartDesign::Body"):
                    return body
    return None


def make_body(obj):
    """Body um ein Teil legen (oder den vorhandenen liefern)."""
    body = body_of(obj)
    if body is not None:
        return body
    doc = obj.Document
    body = doc.addObject("PartDesign::Body", obj.Name + "_Body")
    body.Label = obj.Label + " (Part Design)"
    body.BaseFeature = obj
    doc.recompute()
    if App.GuiUp:
        obj.ViewObject.Visibility = False
        body.ViewObject.Visibility = True
    return body


class ToPartDesign:
    def GetResources(self):
        return {"Pixmap": os.path.join(ICONS, "to_partdesign.svg"),
                "MenuText": tr("In Part Design bearbeiten"),
                "ToolTip": tr(
                    "Wechselt zu Part Design. Ist ein Gridfinity-Teil "
                    "ausgewählt, wird es als Body bereitgestellt, an "
                    "dem du eigene Skizzen, Taschen und Aufsätze "
                    "anbringen kannst. Der Body folgt dem Teil weiter.")}

    def IsActive(self):
        return True

    def Activated(self):
        from . import features as f
        picked = [o for o in Gui.Selection.getSelection() if f.gfs_type(o)]
        body = None
        if picked:
            doc = picked[0].Document
            doc.openTransaction(tr("In Part Design bearbeiten"))
            try:
                body = make_body(picked[0])
                doc.commitTransaction()
            except Exception as err:  # noqa: BLE001
                doc.abortTransaction()
                App.Console.PrintError(tr("Gridfinity Studio: %s\n") % err)
                body = None
        Gui.activateWorkbench(PART_DESIGN)
        if body is not None:
            try:
                view = Gui.ActiveDocument.ActiveView
                view.setActiveObject("pdbody", body)
            except Exception:  # noqa: BLE001 - keine 3D-Ansicht
                pass
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(body)


class BackToStudio:
    def GetResources(self):
        return {"Pixmap": os.path.join(ICONS, "workbench.svg"),
                "MenuText": tr("Zurück zu Gridfinity Studio"),
                "ToolTip": tr("Wechselt zurück in den Arbeitsbereich "
                              "Gridfinity Studio")}

    def IsActive(self):
        return True

    def Activated(self):
        Gui.activateWorkbench(STUDIO)


class Manipulator:
    """Setzt den Rückweg in die Leisten von Part Design."""

    def modifyToolBars(self):
        return [{"append": "GFS_Back",
                 "toolBar": "Part Design Helper Features"}]

    def modifyMenuBar(self):
        return [{"append": "GFS_Back", "menuItem": "PartDesign_Body"}]


_EXIT_HOOK = None        # muss am Leben bleiben, solange FreeCAD läuft


def _save_settings_at_exit():
    """Einstellungen sichern, wenn FreeCAD sich beendet.

    Diese FreeCAD-Version verlässt unter macOS beim Beenden nicht ihre
    Hauptschleife, sondern wird vom System direkt beendet. Dadurch schreibt
    sie ihre Einstellungen nie auf die Platte (Fenster- und Leistenanordnung
    gingen bei jedem Beenden verloren) und stürzt zuletzt beim Aufräumen ab.
    Das Hauptfenster hat seine Anordnung zu diesem Zeitpunkt schon in die
    Einstellungen eingetragen; hier werden sie geschrieben. Danach endet der
    Prozess sofort, was den Absturz beim Aufräumen erspart.
    """
    import os
    try:
        App.saveParameter()
    except Exception:  # noqa: BLE001 - beim Beenden nichts aufhalten
        pass
    try:        # Zugangsdatei des KI-Zugangs nicht liegen lassen
        os.remove(os.path.join(App.getUserAppDataDir(),
                               "GridfinityStudio_mcp.json"))
    except OSError:
        pass
    os._exit(0)


def _install_exit_hook():
    """Sicherung als Beenden-Routine des Prozesses anmelden (nur macOS)."""
    global _EXIT_HOOK
    import sys
    if sys.platform != "darwin" or _EXIT_HOOK is not None:
        return
    # abschaltbar: Parameter SaveSettingsOnExit im Zweig
    # BaseApp/Preferences/Mod/GridfinityStudio auf false setzen
    prefs = App.ParamGet(
        "User parameter:BaseApp/Preferences/Mod/GridfinityStudio")
    if not prefs.GetBool("SaveSettingsOnExit", True):
        return
    import ctypes
    _EXIT_HOOK = ctypes.CFUNCTYPE(None)(_save_settings_at_exit)
    ctypes.CDLL(None).atexit(_EXIT_HOOK)


def register():
    """Schon beim Start nötig, damit Part Design den Rückweg kennt."""
    Gui.addCommand("GFS_PartDesign", ToPartDesign())
    Gui.addCommand("GFS_Back", BackToStudio())
    Gui.addWorkbenchManipulator(Manipulator())
    try:
        _install_exit_hook()
    except Exception as err:  # noqa: BLE001 - ohne Sicherung weiterlaufen
        App.Console.PrintWarning(
            tr("Gridfinity Studio: Sicherung der Einstellungen beim Beenden "
            "nicht eingerichtet: %s\n") % err)
