"""Gridfinity Studio: Arbeitsbereich für FreeCAD."""

import FreeCADGui as Gui


class GridfinityStudioWorkbench(Gui.Workbench):
    MenuText = "Gridfinity Studio"
    ToolTip = "Gridfinity Studio"

    def __init__(self):
        import os
        import gfstudio
        from gfstudio.i18n import tr
        self.__class__.ToolTip = tr(
            "Gridfinity-Bins, Baseplates und Deckel parametrisch erzeugen")
        self.__class__.Icon = os.path.join(
            os.path.dirname(os.path.dirname(gfstudio.__file__)),
            "Resources", "icons", "workbench.svg")

    def Initialize(self):
        from gfstudio import commands
        commands.register()
        for title, names in commands.GROUPS:
            title = commands.group_title(title)
            self.appendToolbar("Gridfinity " + title, names)
            self.appendMenu(["Gridfinity Studio", title], names)

    def GetClassName(self):
        return "Gui::PythonWorkbench"


def _register_switch():
    # eigener Namensraum: InitGui.py wird ohne Modul ausgeführt
    from gfstudio import switch
    switch.register()


_register_switch()
Gui.addWorkbench(GridfinityStudioWorkbench())
