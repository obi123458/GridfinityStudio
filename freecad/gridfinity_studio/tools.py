# SPDX-License-Identifier: LGPL-2.1-or-later
"""Werkzeuge, die auf fertigen Objekten arbeiten.

Alles hier kommt ohne Oberfläche aus und lässt sich headless testen.
"""

from __future__ import annotations

import math
import os

import FreeCAD as App

from . import features as f
from . import geometry as g
from .i18n import tr

PLA_DENSITY = 1.24  # g/cm³


def studio_objects(doc, kinds=None):
    out = []
    for obj in doc.Objects:
        kind = f.gfs_type(obj)
        if not kind or (kinds is None and kind in f.HELPERS):
            continue                 # Hilfskörper sind keine Druckteile
        if kinds is None or kind in kinds:
            out.append(obj)
    return out


def split_plate(obj):
    """Zerlegt eine Baseplate in Stücke fürs Druckbett.

    Legt die Stücke als feste Körper in einer Gruppe ab und blendet das
    Original aus. Gibt die Liste der neuen Objekte zurück; eine Platte, die
    schon aufs Bett passt, ergibt eine leere Liste.
    """
    if f.gfs_type(obj) != "Baseplate":
        raise ValueError(tr("Bitte eine Baseplate auswählen"))
    doc = obj.Document
    p = f.plate_params(obj)
    pieces = g.split_baseplate(
        p, f._val(obj.BedX), f._val(obj.BedY),
        connector=str(getattr(obj, "SplitConnector", "Dovetail")).lower())
    if len(pieces) < 2:
        return []
    group = doc.addObject("App::DocumentObjectGroup", obj.Name + "_Teile")
    group.Label = obj.Label + " " + tr("Teile")
    made = []
    for name, shape in pieces:
        part = doc.addObject("Part::Feature", "%s_%s" % (obj.Name, name))
        part.Label = "%s %s" % (obj.Label, name)
        part.Shape = shape
        part.Placement = obj.Placement
        if name.startswith("Clip_"):
            # loser Verbinder: neben die Platte legen, Stückzahl im Namen
            part.Label = tr("%s Verbinder (%s Stück drucken)") % (
                obj.Label, name[5:-1])
            bb = obj.Shape.BoundBox
            part.Placement = App.Placement(
                App.Vector(bb.XMin - 20, bb.YMin + 10, bb.ZMin),
                App.Rotation())
        group.addObject(part)
        made.append(part)
    if App.GuiUp:
        obj.ViewObject.Visibility = False
    doc.recompute()
    return made


def make_dividers(bin_obj):
    """Legt für jeden Steckplatz eines Bins eine lose Trennwand an."""
    if f.gfs_type(bin_obj) != "Bin":
        raise ValueError(tr("Bitte einen Bin auswählen"))
    if not bin_obj.DividerSlots:
        bin_obj.DividerSlots = True
        bin_obj.Document.recompute()
    spots = g.slot_positions(f.bin_params(bin_obj))
    if not spots:
        raise ValueError(tr("Der Bin hat nur ein Fach nebeneinander. Erhöhe "
                         "CompartmentsX oder trage CustomSplitX ein."))
    have = {o.Slot for o in bin_obj.InList if f.gfs_type(o) == "Divider"}
    made = []
    for k in range(len(spots)):
        if k not in have:
            made.append(f.create("Divider", bin_obj.Document, Bin=bin_obj,
                                 Slot=k))
    return made


def _units(obj):
    """Belegte Felder in Breite und Tiefe; ein halbes Feld zählt als ganzes."""
    return (max(int(obj.UnitsX), 1) + bool(getattr(obj, "HalfX", False)),
            max(int(obj.UnitsY), 1) + bool(getattr(obj, "HalfY", False)))


def arrange(bins, plate=None, width_units=None):
    """Stellt Bins lückenlos nebeneinander ins Raster.

    Mit Baseplate landen sie auf deren Raster. Gibt die Bins zurück, die
    keinen Platz mehr gefunden haben.
    """
    bins = [b for b in bins if f.gfs_type(b) in ("Bin", "HoleBin", "CutoutBin")]
    if not bins:
        return []
    pitch = f._val(bins[0].GridSize)
    origin = App.Vector(0, 0, 0)
    limit_y = None
    if plate is not None:
        pp = f.plate_params(plate)
        pitch = pp.pitch
        width_units, limit_y = pp.nx, pp.ny
        origin = plate.Placement.Base
    if not width_units:
        area = sum(a * b for a, b in map(_units, bins))
        width_units = max(max(a for a, _ in map(_units, bins)),
                          int(area ** 0.5 + 0.999))
    rows = limit_y or 10 ** 6
    used = set()
    left = []
    for b in sorted(bins, key=lambda o: (-_units(o)[1], -_units(o)[0])):
        nx, ny = _units(b)
        spot = None
        j = 0
        while spot is None and j + ny <= rows:
            for i in range(0, width_units - nx + 1):
                cells = {(i + a, j + c) for a in range(nx) for c in range(ny)}
                if not cells & used:
                    spot = (i, j)
                    used |= cells
                    break
            j += 1
            if limit_y is None and j > 10 ** 4:
                break
        if spot is None:
            left.append(b)
            continue
        b.Placement = App.Placement(
            origin + App.Vector(spot[0] * pitch, spot[1] * pitch, 0),
            App.Rotation())
    bins[0].Document.recompute()
    return left


BIN_KINDS = ("Bin", "HoleBin", "CutoutBin")


def _cells(obj, origin, pitch):
    """Rasterzellen, die ein Teil relativ zu ``origin`` belegt."""
    bb = obj.Shape.BoundBox
    eps = 0.6           # Bins sind je Seite 0,25 mm kleiner als ihr Raster
    i0 = int(math.floor((bb.XMin - origin.x + eps) / pitch))
    i1 = int(math.ceil((bb.XMax - origin.x - eps) / pitch))
    j0 = int(math.floor((bb.YMin - origin.y + eps) / pitch))
    j1 = int(math.ceil((bb.YMax - origin.y - eps) / pitch))
    cells = {(i, j) for i in range(i0, max(i1, i0 + 1))
             for j in range(j0, max(j1, j0 + 1))}
    skip = str(getattr(obj, "SkipCells", "") or "").strip()
    if skip and obj.Placement.Rotation.Angle < 1e-6 \
            and abs(f._val(obj.GridSize) - pitch) < 1e-6:
        # ausgelassene Felder eines L-förmigen Bins bleiben frei
        try:
            p = f.bin_params(obj)
        except Exception:  # noqa: BLE001 - dann zählt der ganze Rahmen
            return cells
        base = obj.Placement.Base
        ib = int(round((base.x - origin.x) / pitch))
        jb = int(round((base.y - origin.y) / pitch))
        cells -= {(ib + i, jb + j) for i, j in p.skip
                  if i < p.nx and j < p.ny}
    return cells


def _first_fit(nx, ny, cols, rows, blocked):
    for j in range(rows - ny + 1):
        for i in range(cols - nx + 1):
            if not any((i + a, j + c) in blocked
                       for a in range(nx) for c in range(ny)):
                return i, j
    return None


def find_free_spot(obj, prefer=None):
    """Freier Platz für einen Bin: (Position, Baseplate oder None).

    Zuerst auf ``prefer``, dann auf jeder anderen Baseplate, zuletzt auf
    freien Rasterfeldern neben allem Vorhandenen.
    """
    doc = obj.Document
    nx, ny = _units(obj)
    others = [o for o in studio_objects(doc, BIN_KINDS)
              if o is not obj and not o.Shape.isNull()]
    plates = [o for o in studio_objects(doc, ("Baseplate",))
              if not o.Shape.isNull()]
    if prefer is not None and prefer in plates:
        plates.remove(prefer)
        plates.insert(0, prefer)
    for plate in plates:
        pp = f.plate_params(plate)
        origin = plate.Placement.Base
        if plate.Placement.Rotation.Angle > 1e-6:
            continue                    # gedrehte Platten nicht belegen
        blocked = set()
        for o in others:
            blocked |= _cells(o, origin, pp.pitch)
        spot = _first_fit(nx, ny, pp.nx, pp.ny, blocked)
        if spot is not None:
            return origin + App.Vector(spot[0] * pp.pitch,
                                       spot[1] * pp.pitch, 0), plate
    # kein Platz auf einer Platte: freies Raster, Platten zählen als belegt
    pitch = f._val(obj.GridSize)
    origin = App.Vector(0, 0, 0)
    blocked = set()
    for o in others + plates:
        blocked |= _cells(o, origin, pitch)
    cols = max(8, nx)
    if blocked:
        cols = max(cols, max(i for i, _ in blocked) + 2 + nx)
    spot = _first_fit(nx, ny, cols, 10 ** 4, {c for c in blocked})
    if spot is None:
        spot = (0, 0)
    return origin + App.Vector(spot[0] * pitch, spot[1] * pitch, 0), None


def place_free(obj, prefer=None, keep_if_free=False):
    """Stellt einen Bin auf den nächsten freien Platz.

    keep_if_free: bleibt stehen, wenn er an seinem Platz nichts berührt.
    Gibt die Baseplate zurück, auf der er steht, oder None.
    """
    doc = obj.Document
    if keep_if_free:
        mine = obj.Shape.BoundBox
        mine.enlarge(-0.3)
        clash = any(o is not obj and not o.Shape.isNull()
                    and mine.intersect(o.Shape.BoundBox)
                    for o in studio_objects(doc, BIN_KINDS))
        if not clash:
            plate = _plate_under(obj)
            if plate is None or _inside_plate(obj, plate):
                return plate
    pos, plate = find_free_spot(obj, prefer)
    obj.Placement = App.Placement(pos, App.Rotation())
    doc.recompute()
    return plate


def _plate_under(obj):
    c = obj.Shape.BoundBox.Center
    for plate in studio_objects(obj.Document, ("Baseplate",)):
        bb = plate.Shape.BoundBox
        if bb.XMin <= c.x <= bb.XMax and bb.YMin <= c.y <= bb.YMax:
            return plate
    return None


def _inside_plate(obj, plate):
    pp = f.plate_params(plate)
    o = plate.Placement.Base
    bb = obj.Shape.BoundBox
    return (bb.XMin >= o.x - 0.01 and bb.YMin >= o.y - 0.01
            and bb.XMax <= o.x + pp.nx * pp.pitch + 0.01
            and bb.YMax <= o.y + pp.ny * pp.pitch + 0.01)


def place_plate_beside(obj, gap=20.0):
    """Stellt eine neue Baseplate rechts neben alles Vorhandene."""
    doc = obj.Document
    others = [o for o in studio_objects(doc) if o is not obj
              and hasattr(o, "Shape") and not o.Shape.isNull()]
    if not others:
        return
    right = max(o.Shape.BoundBox.XMax for o in others)
    mine = obj.Shape.BoundBox
    if mine.XMin > right:
        return
    obj.Placement = App.Placement(
        App.Vector(right + gap - (mine.XMin - obj.Placement.Base.x), 0, 0),
        App.Rotation())
    doc.recompute()


SKIP_COPY = {"Label", "Label2", "Placement", "Shape", "Proxy", "GfsType",
             "ExpressionEngine", "Visibility", "ShapeMaterial", "Tools",
             "_ElementMapVersion"}


def duplicate(obj, prefer=None):
    """Gleicher Bin noch einmal, auf dem nächsten freien Platz."""
    kind = f.gfs_type(obj)
    if kind not in BIN_KINDS:
        raise ValueError(tr("Duplizieren geht nur mit Bins"))
    if kind == "CutoutBin" and obj.Tools:
        raise ValueError(tr("Ein Ausschnitt-Bin gehört zu seinem Werkzeug und "
                         "lässt sich nicht duplizieren"))
    new = f.create(kind, obj.Document)
    for name in obj.PropertiesList:
        if name in SKIP_COPY or name not in new.PropertiesList:
            continue
        if "ReadOnly" in obj.getEditorMode(name):
            continue
        try:
            setattr(new, name, getattr(obj, name))
        except Exception:  # noqa: BLE001 - nicht kopierbare Eigenschaft  # nosec B110
            pass
    new.Label = obj.Label      # FreeCAD hängt selbst eine Nummer an
    obj.Document.recompute()
    place_free(new, prefer if prefer is not None else _plate_under(obj))
    return new


def free_cells(plate):
    """Freie Rasterzellen einer Baseplate als Menge von (i, j)."""
    pp = f.plate_params(plate)
    origin = plate.Placement.Base
    blocked = set()
    for o in studio_objects(plate.Document, BIN_KINDS):
        if not o.Shape.isNull():
            blocked |= _cells(o, origin, pp.pitch)
    return {(i, j) for i in range(pp.nx) for j in range(pp.ny)} - blocked


def fill_plate(plate, max_size=2, kind="Bin", **props):
    """Füllt die freien Felder einer Baseplate mit Bins.

    Es entstehen möglichst große Rechtecke bis max_size Felder Kantenlänge.
    """
    if f.gfs_type(plate) != "Baseplate":
        raise ValueError(tr("Bitte eine Baseplate auswählen"))
    pp = f.plate_params(plate)
    origin = plate.Placement.Base
    free = free_cells(plate)
    made = []
    for j in range(pp.ny):
        for i in range(pp.nx):
            if (i, j) not in free:
                continue
            w = 1
            while w < max_size and (i + w, j) in free:
                w += 1
            h = 1
            while h < max_size and all((i + a, j + h) in free
                                       for a in range(w)):
                h += 1
            free -= {(i + a, j + c) for a in range(w) for c in range(h)}
            obj = f.create(kind, plate.Document, UnitsX=w, UnitsY=h,
                           GridSize=pp.pitch, **props)
            obj.Placement = App.Placement(
                origin + App.Vector(i * pp.pitch, j * pp.pitch, 0),
                App.Rotation())
            made.append(obj)
    plate.Document.recompute()
    return made


def describe(obj):
    kind = f.gfs_type(obj)
    names = {"Bin": "Bin", "HoleBin": "Lochbin", "CutoutBin": "Ausschnitt-Bin",
             "Lid": "Deckel", "Baseplate": "Baseplate", "Divider": "Trennwand"}
    if kind == "Divider":
        grid = tr("Steckplatz %d") % obj.Slot
    elif kind == "Baseplate":
        p = f.plate_params(obj)
        grid = "%d x %d" % (p.nx, p.ny)
    else:
        grid = "%g x %g" % (
            int(obj.UnitsX) + 0.5 * bool(getattr(obj, "HalfX", False)),
            int(obj.UnitsY) + 0.5 * bool(getattr(obj, "HalfY", False)))
        if hasattr(obj, "HeightUnits"):
            grid += " x %g" % obj.HeightUnits
    from . import switch
    shape = (switch.body_of(obj) or obj).Shape   # mit eigenen Taschen
    bb = shape.BoundBox
    size = "%.1f x %.1f x %.1f" % (bb.XLength, bb.YLength, bb.ZLength)
    vol = shape.Volume / 1000.0
    return tr(names.get(kind, kind)), grid, size, vol


def print_list(doc):
    """Schreibt alle Gridfinity-Objekte in eine Tabelle „Druckliste“."""
    objs = studio_objects(doc)
    sheet = doc.getObject("PrintList") or doc.getObject("Druckliste")
    if sheet is None:
        sheet = doc.addObject("Spreadsheet::Sheet", "PrintList")
        sheet.Label = tr("Druckliste")
    sheet.clearAll()
    head = ["Name", "Typ", "Raster", "Maße (mm)", "Volumen (cm³)",
            "Gewicht massiv PLA (g)"]
    for c, text in enumerate(head):
        sheet.set("%s1" % "ABCDEF"[c], tr(text))
    sheet.setStyle("A1:F1", "bold")
    row = 2
    total = 0.0
    for obj in objs:
        kind, grid, size, vol = describe(obj)
        total += vol
        vals = [obj.Label, kind, grid, size, "%.1f" % vol,
                "%.0f" % (vol * PLA_DENSITY)]
        for c, text in enumerate(vals):
            sheet.set("%s%d" % ("ABCDEF"[c], row), "'" + text if c < 4 else text)
        row += 1
    sheet.set("A%d" % (row + 1), tr("Summe"))
    sheet.set("E%d" % (row + 1), "%.1f" % total)
    sheet.set("F%d" % (row + 1), "%.0f" % (total * PLA_DENSITY))
    doc.recompute()
    return sheet, len(objs)


def _safe(name):
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name)


def export(objs, folder, fmt="stl"):
    """Exportiert jedes Objekt als eigene Datei. fmt: stl, 3mf oder step."""
    fmt = fmt.lower()
    os.makedirs(folder, exist_ok=True)
    written = []
    for obj in objs:
        shape = getattr(obj, "Shape", None)
        if shape is None or shape.isNull():
            continue
        path = os.path.join(folder, "%s.%s" % (_safe(obj.Label), fmt))
        if fmt == "step":
            shape.exportStep(path)
        elif fmt in ("stl", "3mf"):
            import MeshPart
            mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05,
                                          AngularDeflection=0.35,
                                          Relative=False)
            mesh.write(path)
        else:
            raise ValueError(tr("Unbekanntes Format: %s") % fmt)
        written.append(path)
    return written


def export_targets(doc, selection=None):
    """Was exportiert wird: die Auswahl, sonst alle sichtbaren Druckteile."""
    if selection:
        return [o for o in selection if hasattr(o, "Shape")]
    out = []
    split_sources = {o.Name[:-len("_Teile")] for o in doc.Objects
                     if o.Name.endswith("_Teile")}
    from . import switch
    for obj in doc.Objects:
        if f.gfs_type(obj) and f.gfs_type(obj) not in f.HELPERS \
                and obj.Name not in split_sources:
            # in Part Design bearbeitete Teile: den Body mit allen Zusätzen
            out.append(switch.body_of(obj) or obj)
        elif any(p.Name.endswith("_Teile") for p in obj.InList) and \
                obj.isDerivedFrom("Part::Feature"):
            out.append(obj)
    return out
