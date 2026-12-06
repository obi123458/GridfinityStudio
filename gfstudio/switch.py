# SPDX-License-Identifier: LGPL-2.1-or-later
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
                    "anbringen kannst. Der Body folgt dem Teil weiter. "
                    "Zurück kommst du über die Auswahl des "
                    "Arbeitsbereichs.")}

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


def register():
    """Befehl anmelden; geschieht erst, wenn der Arbeitsbereich geladen wird."""
    Gui.addCommand("GFS_PartDesign", ToPartDesign())
