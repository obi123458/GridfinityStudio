# SPDX-License-Identifier: LGPL-2.1-or-later
"""Befehle für Menü und Werkzeugleiste."""

from __future__ import annotations

import os

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtWidgets

from . import features as f
from . import panel
from . import tools
from .i18n import tr

TITLE = "Gridfinity Studio"


def _icon(name):
    return os.path.join(f.ICONS, name)


def _info(text):
    QtWidgets.QMessageBox.information(Gui.getMainWindow(), TITLE, text)


def _confirm(text):
    """Rückfrage mit Ja/Nein; ohne ausdrückliches Ja gilt Nein."""
    box = QtWidgets.QMessageBox
    return box.warning(Gui.getMainWindow(), TITLE, text, box.Yes | box.No,
                       box.No) == box.Yes


def _doc():
    return App.ActiveDocument or App.newDocument("Gridfinity")


def _select(obj):
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(obj)
    try:
        Gui.SendMsgToActiveView("ViewFit")
    except Exception:  # noqa: BLE001 - keine 3D-Ansicht offen  # nosec B110
        pass


class _Command:
    name = ""
    text = ""
    tip = ""
    icon = "bin.svg"
    needs_doc = False

    def GetResources(self):
        return {"Pixmap": _icon(self.icon), "MenuText": tr(self.text),
                "ToolTip": tr(self.tip)}

    def IsActive(self):
        return (not self.needs_doc) or App.ActiveDocument is not None

    def Activated(self):
        doc = _doc()
        doc.openTransaction(tr(self.text))
        self.edit = None
        try:
            self.run(doc)
            doc.commitTransaction()
        except Exception as err:  # noqa: BLE001 - dem Nutzer zeigen
            doc.abortTransaction()
            App.Console.PrintError("%s: %s\n" % (TITLE, err))
            _info(str(err))
            return
        if self.edit is not None:
            # erst nach dem Abschluss: das Feld führt eine eigene Transaktion
            panel.show(self.edit, created=True)

    def run(self, doc):
        raise NotImplementedError


class _Create(_Command):
    kind = "Bin"
    props = {}

    def run(self, doc):
        plates = [o for o in Gui.Selection.getSelection()
                  if f.gfs_type(o) == "Baseplate"]
        self.edit = f.create(self.kind, doc, **self.props)
        if self.kind == "Baseplate":
            tools.place_plate_beside(self.edit)
        elif self.kind in tools.BIN_KINDS:
            # freie Felder nehmen, bevorzugt auf der ausgewählten Baseplate
            tools.place_free(self.edit, plates[0] if plates else None)
        _select(self.edit)


class NewBin(_Create):
    name, text, icon = "GFS_Bin", "Bin", "bin.svg"
    tip = "Bin mit Fächern, Stapelrand, Magnetlöchern, Schöpfschräge, Etikett und Wabenmuster"


class NewPartsBin(_Create):
    name, text, icon = "GFS_PartsBin", "Kleinteile-Bin", "partsbin.svg"
    tip = "Bin mit drei Fächern, Schöpfschräge und Etikettenlasche"
    props = {"UnitsX": 3, "CompartmentsX": 3, "ScoopRadius": 12.0,
             "LabelTab": "Full width", "HeightUnits": 4.0}


class NewHoleBin(_Create):
    name, text, icon, kind = "GFS_HoleBin", "Lochbin", "holebin.svg", "HoleBin"
    tip = "Massiver Bin mit Lochraster, etwa für Bits, Stifte oder Bohrer"


class NewHolder(_Command):
    name, text, icon = "GFS_Holder", "Halter", "holder.svg"
    tip = ("Fertiger Halter für Batterien, Akkus, Bits, SD-Karten, "
           "USB-Sticks oder Stifte")

    def run(self, doc):
        plates = [o for o in Gui.Selection.getSelection()
                  if f.gfs_type(o) == "Baseplate"]
        keys = list(f.HOLDERS)
        shown = [f.holder_label(k) for k in keys]
        what, ok = QtWidgets.QInputDialog.getItem(
            Gui.getMainWindow(), TITLE, tr("Halter für:"), shown, 0, False)
        if not ok:
            return
        key = keys[shown.index(what)]
        obj = f.create("HoleBin", doc, **f.HOLDERS[key])
        obj.Label = tr("Halter") + " " + what
        tools.place_free(obj, plates[0] if plates else None)
        self.edit = obj
        _select(obj)


class Duplicate(_Command):
    name, text, icon = "GFS_Duplicate", "Duplizieren", "duplicate.svg"
    tip = ("Legt die ausgewählten Bins mit denselben Einstellungen noch "
           "einmal an, jeweils auf dem nächsten freien Feld")
    needs_doc = True

    def run(self, doc):
        sel = [o for o in Gui.Selection.getSelection()
               if f.gfs_type(o) in tools.BIN_KINDS]
        if not sel:
            raise ValueError(tr("Bitte zuerst einen oder mehrere Bins auswählen."))
        made = [tools.duplicate(o) for o in sel]
        Gui.Selection.clearSelection()
        for o in made:
            Gui.Selection.addSelection(o)


class Fill(_Command):
    name, text, icon = "GFS_Fill", "Freie Felder füllen", "fill.svg"
    tip = ("Füllt alle freien Felder der ausgewählten Baseplate mit Bins. "
           "Du gibst die größte Kantenlänge und die Höhe vor.")
    needs_doc = True

    def run(self, doc):
        sel = [o for o in Gui.Selection.getSelection()
               if f.gfs_type(o) == "Baseplate"] or \
            tools.studio_objects(doc, ("Baseplate",))
        if len(sel) != 1:
            raise ValueError(tr("Bitte genau eine Baseplate auswählen."))
        plate = sel[0]
        count = len(tools.free_cells(plate))
        if not count:
            _info(tr("Auf dieser Baseplate ist kein Feld mehr frei."))
            return
        win = Gui.getMainWindow()
        size, ok = QtWidgets.QInputDialog.getInt(
            win, TITLE, tr("%d Felder sind frei.\nGrößte Kantenlänge eines "
            "Bins in Feldern:") % count, 2, 1, 10)
        if not ok:
            return
        height, ok = QtWidgets.QInputDialog.getDouble(
            win, TITLE, tr("Höhe der Bins in Einheiten (x 7 mm):"), 3.0, 1.0,
            60.0, 1)
        if not ok:
            return
        made = tools.fill_plate(plate, size, HeightUnits=height)
        _info(tr("1 Bin angelegt.") if len(made) == 1
              else tr("%d Bins angelegt.") % len(made))


class FromPhoto(_Command):
    name, text, icon = "GFS_Photo", "Vertiefung nach Foto", "photo.svg"
    tip = ("Foto eines Teils neben einem Lineal laden, Maßstab am Lineal "
           "einstellen, Kontur nachfahren. Mehrere Teile in einem Foto gehen "
           "auch: in ein gemeinsames Bin oder jedes in ein eigenes. Mit "
           "einem zweiten Foto von der Seite folgt die Vertiefung auch der "
           "Unterseite.")

    def run(self, doc):
        from . import photo
        win = Gui.getMainWindow()
        plates = [o for o in Gui.Selection.getSelection()
                  if f.gfs_type(o) == "Baseplate"]
        path = photo.pick_image(win)
        if not path:
            return
        dialog = photo.PhotoDialog(path, win)
        if not dialog.exec():
            return
        data = dialog.result_data()
        if dialog.want_side.isChecked():
            side_path = photo.pick_image(win, tr("Seitenfoto wählen"))
            if side_path:
                side = photo.PhotoDialog(side_path, win, mode="side")
                if side.exec():
                    data.update(side.result_side())
        parts, _helpers, _photo = photo.build_all(
            doc, data, plates[0] if plates else None)
        _select(parts[0])
        for extra in parts[1:]:
            Gui.Selection.addSelection(extra)


class NewLid(_Create):
    name, text, icon, kind = "GFS_Lid", "Deckel", "lid.svg", "Lid"
    tip = "Flacher Deckel, der in den Stapelrand eines Bins passt"

    def run(self, doc):
        props = {}
        sel = [o for o in Gui.Selection.getSelection() if f.gfs_type(o)]
        if sel and f.gfs_type(sel[0]) != "Lid":
            src = sel[0]
            props = {"UnitsX": int(src.UnitsX), "UnitsY": int(src.UnitsY),
                     "GridSize": src.GridSize}
            for name in ("HalfX", "HalfY", "SkipCells"):
                if name in src.PropertiesList:
                    props[name] = getattr(src, name)
            if getattr(src, "LipStyle", "") == "Sliding lid" \
                    and getattr(src, "StackingLip", False):
                props["Sliding"] = True
                props["Play"] = 0.2
        lid = f.create("Lid", doc, **props)
        if props and hasattr(sel[0], "HeightUnits"):
            lift = (f.g.SLIDE_Z + 0.1) if props.get("Sliding") else 0.0
            lid.Placement = App.Placement(
                sel[0].Placement.Base
                + App.Vector(0, 0, sel[0].HeightUnits * 7.0 + lift),
                App.Rotation())
            doc.recompute()
        self.edit = lid
        _select(lid)


class NewCutoutBin(_Command):
    name, text, icon = "GFS_CutoutBin", "Ausschnitt-Bin", "cutoutbin.svg"
    tip = ("Massiver Bin, aus dem die ausgewählten Körper ausgeschnitten "
           "werden. Vorher die Körper auswählen, etwa ein importiertes STEP "
           "oder STL eines Werkzeugs.")

    def run(self, doc):
        picked = [o for o in Gui.Selection.getSelection()
                  if hasattr(o, "Shape") and not f.gfs_type(o)]
        obj = f.create("CutoutBin", doc)
        if picked:
            # Bin so groß wählen, dass alle Körper hineinpassen
            box = picked[0].Shape.BoundBox
            for o in picked[1:]:
                box.add(o.Shape.BoundBox)
            pitch = f._val(obj.GridSize)
            obj.UnitsX = max(int(-(-(box.XLength + 8) // pitch)), 1)
            obj.UnitsY = max(int(-(-(box.YLength + 8) // pitch)), 1)
            obj.HeightUnits = max(int(-(-(box.ZLength + 8) // 7.0)), 2)
            cx = box.Center.x - obj.UnitsX * pitch / 2
            cy = box.Center.y - obj.UnitsY * pitch / 2
            top = obj.HeightUnits * 7.0
            obj.Placement = App.Placement(
                App.Vector(cx, cy, box.ZMax - top),
                App.Rotation())
            obj.Tools = picked
            doc.recompute()
            for o in picked:
                o.ViewObject.Transparency = 60
        else:
            tools.place_free(obj)
            _info(tr("Es war kein Körper ausgewählt. Der Bin ist angelegt; "
                  "trage die Körper in der Eigenschaft „Tools“ ein."))
        self.edit = obj
        _select(obj)


class Dividers(_Command):
    name, text, icon = "GFS_Dividers", "Trennwände", "divider.svg"
    tip = ("Macht aus den festen Trennwänden des ausgewählten Bins "
           "Steckschlitze und legt die losen Trennwände dazu an")
    needs_doc = True

    def run(self, doc):
        sel = [o for o in Gui.Selection.getSelection()
               if f.gfs_type(o) == "Bin"]
        if not sel:
            raise ValueError(tr("Bitte zuerst einen Bin auswählen."))
        made = tools.make_dividers(sel[0])
        if not made:
            _info(tr("Alle Trennwände dieses Bins gibt es schon."))


class NewBaseplate(_Create):
    name, text, icon, kind = "GFS_Baseplate", "Baseplate", "baseplate.svg", "Baseplate"
    tip = "Baseplate, offen oder mit Boden für Magnete und Schrauben"


class DrawerPlate(_Command):
    name, text, icon = "GFS_DrawerPlate", "Baseplate für Schublade", "drawer.svg"
    tip = ("Fragt das Innenmaß der Schublade ab, berechnet die Rasterzahl "
           "und füllt den Restplatz mit einem Rand")

    def run(self, doc):
        win = Gui.getMainWindow()
        w, ok = QtWidgets.QInputDialog.getDouble(
            win, TITLE, tr("Innenbreite der Schublade (mm):"), 300.0, 43.0, 5000.0, 1)
        if not ok:
            return
        d, ok = QtWidgets.QInputDialog.getDouble(
            win, TITLE, tr("Innentiefe der Schublade (mm):"), 400.0, 43.0, 5000.0, 1)
        if not ok:
            return
        obj = f.create("Baseplate", doc, DrawerWidth=w, DrawerDepth=d)
        tools.place_plate_beside(obj)
        p = f.plate_params(obj)
        _select(obj)
        _info(tr("Es passen %d x %d Rastereinheiten.\nRand links/rechts: "
              "%.1f / %.1f mm\nRand vorn/hinten: %.1f / %.1f mm")
              % (p.nx, p.ny, p.pad_left, p.pad_right, p.pad_front, p.pad_back))


class Split(_Command):
    name, text, icon = "GFS_Split", "Baseplate zerlegen", "split.svg"
    tip = ("Teilt die ausgewählte Baseplate an Rasterlinien in Stücke, die "
           "aufs Druckbett passen (BedX/BedY). Die Stücke bekommen "
           "Schwalbenschwanz-Verbinder: große im Boden, bei offenen Platten "
           "kleine an den Rasterkreuzungen.")
    needs_doc = True

    def run(self, doc):
        sel = [o for o in Gui.Selection.getSelection()
               if f.gfs_type(o) == "Baseplate"]
        if not sel:
            raise ValueError(tr("Bitte zuerst eine Baseplate auswählen."))
        made = tools.split_plate(sel[0])
        if not made:
            _info(tr("Die Baseplate passt schon in einem Stück aufs Druckbett "
                  "(%.0f x %.0f mm).") % (f._val(sel[0].BedX), f._val(sel[0].BedY)))
        else:
            _info(tr("%d Stücke angelegt, benannt von A1 an.") % len(made))


class Arrange(_Command):
    name, text, icon = "GFS_Arrange", "Bins anordnen", "arrange.svg"
    tip = ("Stellt die ausgewählten Bins (oder alle) lückenlos ins Raster. "
           "Ist eine Baseplate mit ausgewählt oder genau eine vorhanden, "
           "landen sie darauf.")
    needs_doc = True

    def run(self, doc):
        sel = Gui.Selection.getSelection()
        kinds = ("Bin", "HoleBin", "CutoutBin")
        # Ausschnitt-Bins mit Werkzeug bleiben stehen, sonst passt die
        # Tasche nicht mehr zum Werkzeug. Ausdrücklich ausgewählte wandern mit.
        bins = [o for o in sel if f.gfs_type(o) in kinds] or [
            o for o in tools.studio_objects(doc, kinds)
            if not getattr(o, "Tools", None)]
        plates = [o for o in sel if f.gfs_type(o) == "Baseplate"] or \
            tools.studio_objects(doc, ("Baseplate",))
        plate = plates[0] if len(plates) == 1 else None
        if not bins:
            raise ValueError(tr("Im Dokument sind keine Bins."))
        left = tools.arrange(bins, plate)
        if left:
            _info(tr("%d Bins hatten keinen Platz mehr auf der Baseplate: %s")
                  % (len(left), ", ".join(o.Label for o in left)))


class PrintList(_Command):
    name, text, icon = "GFS_PrintList", "Druckliste", "list.svg"
    tip = "Tabelle aller Gridfinity-Teile mit Raster, Maßen und Volumen"
    needs_doc = True

    def run(self, doc):
        sheet, count = tools.print_list(doc)
        if not count:
            _info(tr("Im Dokument sind keine Gridfinity-Teile."))
        else:
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(sheet)
            sheet.ViewObject.doubleClicked()


class Export(_Command):
    name, text, icon = "GFS_Export", "Teile exportieren", "export.svg"
    tip = ("Speichert jedes Teil als eigene Datei (STL, 3MF oder STEP). "
           "Ohne Auswahl werden alle Gridfinity-Teile exportiert.")
    needs_doc = True

    def run(self, doc):
        win = Gui.getMainWindow()
        targets = tools.export_targets(doc, Gui.Selection.getSelection())
        if not targets:
            raise ValueError(tr("Es gibt nichts zu exportieren."))
        fmt, ok = QtWidgets.QInputDialog.getItem(
            win, TITLE, tr("Format für %d Teile:") % len(targets),
            ["STL", "3MF", "STEP"], 0, False)
        if not ok:
            return
        folder = QtWidgets.QFileDialog.getExistingDirectory(
            win, tr("Zielordner wählen"), os.path.expanduser("~/Desktop"))
        if not folder:
            return
        written = tools.export(targets, folder, fmt)
        _info(tr("%d Dateien gespeichert in\n%s") % (len(written), folder))


class McpAccess(_Command):
    name, text, icon = "GFS_MCP", "KI-Zugang (MCP)", "mcp.svg"
    tip = ("Schaltet den Zugang für KI-Programme ein oder aus. Eine KI "
           "kann dann über den MCP-Server Bins anlegen und im Foto-Fenster "
           "mithelfen. Der Zugang gilt nur auf diesem Rechner, ist mit "
           "einem Kennwort gesichert und nach jedem Start von FreeCAD aus.")

    def GetResources(self):
        res = super().GetResources()
        res["Checkable"] = False
        return res

    def Activated(self, checked=None):
        from . import bridge
        root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        server = os.path.join(root, "mcp", "server.py")
        b = bridge.instance()
        try:
            if b.running():
                b.stop()
                _info(tr("Der KI-Zugang ist jetzt aus."))
                return
            if not _confirm(tr(
                    "KI-Zugang einschalten?\n\nEin verbundenes KI-Programm "
                    "kann dann mit deinen Rechten Gridfinity-Teile im "
                    "Dokument anlegen und ändern, Bilddateien öffnen, deren "
                    "Pfad es selbst nennt, und Teile in einen Ordner "
                    "exportieren, den es selbst nennt. Eigenen Code kann es "
                    "nicht ausführen.\n\nAn das KI-Programm und damit an "
                    "dessen KI-Dienst gehen dabei: Namen, Eigenschaften und "
                    "Maße der Teile, Dateipfade, Bilder der 3D-Ansicht und "
                    "des Foto-Fensters samt dem geöffneten Foto sowie "
                    "Fehlermeldungen.\n\nDer Zugang gilt nur auf diesem "
                    "Rechner und bleibt an, bis du ihn ausschaltest oder "
                    "FreeCAD beendest.")):
                return
            b.start()
        except Exception as err:  # noqa: BLE001
            _info(str(err))
            return
        _info(tr("Der KI-Zugang ist jetzt an, bis du ihn ausschaltest oder "
              "FreeCAD beendest.\n\nSo bindest du ihn einmalig in Claude "
              "Code ein:\n\nclaude mcp add gridfinity-studio -- python3 "
              "\"%s\"\n\nDie KI kann nur die Befehle von Gridfinity "
              "Studio nutzen, keinen eigenen Code ausführen.") % server)


COMMANDS = [McpAccess, NewBin, NewPartsBin, NewHoleBin, NewHolder, NewCutoutBin,
            FromPhoto, NewLid,
            Dividers, Duplicate, Fill, NewBaseplate, DrawerPlate, Split, Arrange, PrintList, Export]
# Drei Gruppen für Werkzeugleisten und Menü
BINS = ["GFS_Bin", "GFS_PartsBin", "GFS_HoleBin", "GFS_Holder",
        "GFS_CutoutBin", "GFS_Photo", "GFS_Lid", "GFS_Dividers",
        "GFS_Duplicate"]
PLATES = ["GFS_Baseplate", "GFS_DrawerPlate", "GFS_Fill", "GFS_Split"]
OTHER = ["GFS_PartDesign", "GFS_Arrange", "GFS_PrintList", "GFS_Export",
         "GFS_MCP"]
GROUPS = [("Bins", BINS), ("Baseplate", PLATES), ("Sonstiges", OTHER)]


def group_title(title):
    """Titel einer Befehlsgruppe in der Sprache der Oberfläche."""
    return tr(title)


def register():
    from . import switch
    switch.register()
    for cls in COMMANDS:
        Gui.addCommand(cls.name, cls())
