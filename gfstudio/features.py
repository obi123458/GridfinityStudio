# SPDX-License-Identifier: LGPL-2.1-or-later
"""Parametrische Dokumentobjekte von Gridfinity Studio.

Jedes Objekt ist ein Part::FeaturePython. Die Eigenschaften stehen im
Daten-Reiter; jede Änderung baut den Körper neu.
"""

from __future__ import annotations

import os

import FreeCAD as App

from . import geometry as g
from . import pocket
from .i18n import tr

ICONS = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                     "Resources", "icons")

# Auswahlwerte sind in jeder Sprache englisch (siehe i18n.py)
LABELS = ["None", "Full width", "Left", "Center", "Right"]
LABEL_KEYS = dict(zip(LABELS, ["none", "full", "left", "center", "right"]))
HOLE_SHAPES = ["Round", "Square", "Hexagon", "Rectangle"]
HOLE_KEYS = dict(zip(HOLE_SHAPES, ["round", "square", "hex", "rect"]))

# Fertige Halter: Name -> Eigenschaften eines Lochbins
HOLDERS = {
    "AA batteries": dict(HoleShape="Round", HoleSize=14.9, HoleDepth=20.0,
                         HoleSpacing=1.6, HeightUnits=4.0),
    "AAA batteries": dict(HoleShape="Round", HoleSize=10.9, HoleDepth=18.0,
                          HoleSpacing=1.6, HeightUnits=4.0),
    "18650 cells": dict(HoleShape="Round", HoleSize=18.8, HoleDepth=25.0,
                        HoleSpacing=1.6, HeightUnits=5.0),
    "9 V batteries": dict(HoleShape="Rectangle", HoleSize=26.9,
                          HoleSizeY=17.9, HoleDepth=20.0, HoleSpacing=2.0,
                          HeightUnits=4.0),
    "1/4 inch bits": dict(HoleShape="Hexagon", HoleSize=6.7, HoleDepth=10.0,
                          HoleSpacing=2.4, HeightUnits=3.0),
    "SD cards": dict(HoleShape="Rectangle", HoleSize=24.6, HoleSizeY=2.6,
                     HoleDepth=16.0, HoleSpacing=2.4, HeightUnits=4.0),
    "microSD cards": dict(HoleShape="Rectangle", HoleSize=11.5,
                          HoleSizeY=1.3, HoleDepth=8.0, HoleSpacing=2.4,
                          HeightUnits=3.0),
    "USB sticks": dict(HoleShape="Rectangle", HoleSize=12.6, HoleSizeY=5.0,
                       HoleDepth=11.0, HoleSpacing=3.0, HeightUnits=3.0),
    "Pens": dict(HoleShape="Round", HoleSize=11.0, HoleDepth=30.0,
                 HoleSpacing=2.0, HeightUnits=6.0),
}
HOLDER_NAMES_DE = {
    "AA batteries": "Batterien AA", "AAA batteries": "Batterien AAA",
    "18650 cells": "Akkus 18650", "9 V batteries": "9-V-Blöcke",
    "1/4 inch bits": "Bits 1/4 Zoll", "SD cards": "SD-Karten",
    "microSD cards": "microSD-Karten", "USB sticks": "USB-Sticks",
    "Pens": "Stifte"}


def holder_label(key):
    """Anzeigename eines Halters in der Sprache der Oberfläche."""
    from .i18n import language
    return HOLDER_NAMES_DE[key] if language() == "de" else key
LIP_STYLES = ["Normal", "Slim", "Sliding lid"]
SPLIT_CONNECTORS = ["Dovetail", "Butterfly", "None"]
PATTERNS = ["Honeycomb", "Grid", "Slots"]
PATTERN_KEYS = dict(zip(PATTERNS, ["hex", "grid", "slots"]))
FONT_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Arial.ttf",              # macOS
    "C:/Windows/Fonts/arial.ttf",                                # Windows
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",           # Debian
    "/usr/share/fonts/TTF/DejaVuSans.ttf",                       # Arch
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",         # Fedora
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
)
DEFAULT_FONT = next((p for p in FONT_CANDIDATES if os.path.exists(p)),
                    FONT_CANDIDATES[0])
PLATE_STYLES = ["Open", "Magnets", "Screws", "Magnets and screws",
                "Solid base", "Weighted"]
MAGNET_STYLES = ["Plain", "Crush ribs", "Chamfered", "Side insert"]
MAGNET_KEYS = dict(zip(MAGNET_STYLES, ["plain", "crush", "chamfer", "side"]))
CUTOUT_WALLS = ["Front", "Back", "Left", "Right", "Front and back",
                "Left and right", "All"]
CUTOUT_KEYS = {
    "Front": ("front",), "Back": ("back",), "Left": ("left",),
    "Right": ("right",), "Front and back": ("front", "back"),
    "Left and right": ("left", "right"),
    "All": ("front", "back", "left", "right")}
ALIGN_X = ["Center", "Left", "Right"]
ALIGN_Y = ["Center", "Front", "Back"]
ALIGN_KEYS = {"Center": "center", "Left": "start", "Front": "start",
              "Right": "end", "Back": "end"}
# Dateien aus Versionen bis 0.11 haben deutsche Auswahlwerte
OLD_VALUES = {
    "Keine": "None", "Volle Breite": "Full width", "Links": "Left",
    "Mitte": "Center", "Rechts": "Right", "Rund": "Round",
    "Quadratisch": "Square", "Sechskant": "Hexagon", "Rechteck": "Rectangle",
    "Schmal": "Slim", "Waben": "Honeycomb", "Gitter": "Grid",
    "Schlitze": "Slots", "Offen": "Open", "Magnete": "Magnets",
    "Schrauben": "Screws", "Magnete und Schrauben": "Magnets and screws",
    "Massiver Boden": "Solid base", "Vorn": "Front", "Hinten": "Back",
    "Lange Seite": "Long side", "Kurze Seite": "Short side"}


def _val(x):
    """Zahl aus einer Eigenschaft, egal ob Quantity oder float."""
    return float(getattr(x, "Value", x))


def _add(obj, kind, name, group, tip, default, mode=0):
    if name not in obj.PropertiesList:
        obj.addProperty(kind, name, tr(group), tr(tip))
        setattr(obj, name, default)
        if mode:
            obj.setEditorMode(name, mode)


def _enum(obj, name, group, tip, choices, first=None):
    if name not in obj.PropertiesList:
        obj.addProperty("App::PropertyEnumeration", name, tr(group),
                        tr(tip))
        setattr(obj, name, choices)
        setattr(obj, name, first or choices[0])
    elif list(obj.getEnumerationsOfProperty(name)) != list(choices):
        # ältere Datei: neue Auswahlmöglichkeiten nachtragen, Wert behalten
        # (deutsche Werte aus alten Versionen werden übersetzt)
        value = getattr(obj, name)
        value = OLD_VALUES.get(value, value)
        setattr(obj, name, choices)
        setattr(obj, name, value if value in choices else choices[0])


def parse_cells(text, columns, rows):
    """Liest ausgelassene Felder wie "3,2; 3,3" oder "2-3,3".

    Gezählt wird ab 1, erst die Spalte von links, dann die Reihe von vorn;
    ein halbes Feld ist die letzte Spalte bzw. Reihe. Gibt (Spalte, Reihe)
    ab 0 zurück.
    """
    out = set()
    for token in str(text).replace(";", " ").split():
        try:
            a, b = token.split(",")
            spans = []
            for part, most in ((a, columns), (b, rows)):
                lo, _, hi = part.partition("-")
                lo, hi = int(lo), int(hi or lo)
                if not (1 <= lo <= hi <= most):
                    raise ValueError
                spans.append(range(lo - 1, hi))
        except ValueError:
            raise ValueError(
                tr("SkipCells: „%s“ ist kein Feld des Bins. Schreibweise: "
                   "Spalte,Reihe, etwa 3,2; mehrere mit Leerzeichen oder "
                   "Semikolon trennen") % token) from None
        out |= {(i, j) for i in spans[0] for j in spans[1]}
    return tuple(sorted(out))


def gfs_type(obj):
    """Typ eines Gridfinity-Studio-Objekts oder None."""
    return getattr(obj, "GfsType", None) or None


class _Base:
    """Gemeinsames Verhalten aller Objekte."""

    TYPE = ""

    def __init__(self, obj):
        obj.Proxy = self
        self.setup(obj)

    def setup(self, obj):
        _add(obj, "App::PropertyString", "GfsType", "Gridfinity",
             "Objekttyp (intern)", self.TYPE, mode=2)
        self.add_properties(obj)

    def add_properties(self, obj):
        raise NotImplementedError

    def onDocumentRestored(self, obj):
        # neue Eigenschaften nachrüsten, wenn das Addon gewachsen ist
        self.add_properties(obj)

    def execute(self, obj):
        try:
            obj.Shape = self.build(obj)
        except Exception as err:  # noqa: BLE001 - Meldung statt Abbruch
            App.Console.PrintError(
                tr("Gridfinity Studio: %s konnte nicht gebaut werden: %s\n")
                % (obj.Label, err))
            raise

    def dumps(self):
        return None

    def loads(self, state):
        return None

    __getstate__ = dumps
    __setstate__ = loads


# --- Bin -------------------------------------------------------------------
def _bin_properties(obj, height=3.0, filled=False):
    G, F, H, X = "1 Größe", "2 Fächer und Extras", "3 Magnete und Schrauben", "4 Wände"
    _add(obj, "App::PropertyInteger", "UnitsX", G, "Breite in Rastereinheiten", 2)
    _add(obj, "App::PropertyInteger", "UnitsY", G, "Tiefe in Rastereinheiten", 1)
    _add(obj, "App::PropertyFloat", "HeightUnits", G,
         "Höhe in 7-mm-Einheiten, ohne Stapelrand", height)
    _add(obj, "App::PropertyLength", "GridSize", G,
         "Rastermaß, Standard 42 mm (21 mm für halbes Raster)", g.PITCH)
    _add(obj, "App::PropertyBool", "HalfX", G,
         "Ein halbes Feld mehr in der Breite, etwa 2,5 statt 2", False)
    _add(obj, "App::PropertyBool", "HalfY", G,
         "Ein halbes Feld mehr in der Tiefe", False)
    _add(obj, "App::PropertyBool", "StackingLip", G, "Stapelrand oben", True)
    _enum(obj, "LipStyle", G,
          "Normal: voller Rand mit Stützschräge. Slim: nur in Wandstärke, "
          "mehr Öffnung, etwas weniger Halt beim Stapeln. Sliding lid: "
          "Rand mit Führung für einen Schiebedeckel, nicht stapelbar",
          LIP_STYLES)
    _add(obj, "App::PropertyBool", "Filled", G,
         "Massiv füllen statt aushöhlen", filled)
    _add(obj, "App::PropertyLength", "WallThickness", X, "Stärke der Außenwand", 1.2)
    _add(obj, "App::PropertyLength", "FloorThickness", X,
         "Bodenstärke über dem Fußprofil", 2.25)
    _add(obj, "App::PropertyBool", "Magnets", H, "Magnetlöcher im Boden", False)
    _add(obj, "App::PropertyLength", "MagnetDiameter", H, "Durchmesser Magnetloch", 6.5)
    _add(obj, "App::PropertyLength", "MagnetDepth", H, "Tiefe Magnetloch", 2.4)
    _add(obj, "App::PropertyBool", "Screws", H, "Schraubenlöcher im Boden", False)
    _add(obj, "App::PropertyLength", "ScrewDiameter", H, "Durchmesser Schraubenloch", 3.0)
    _add(obj, "App::PropertyLength", "ScrewDepth", H, "Tiefe Schraubenloch", 6.0)
    _add(obj, "App::PropertyBool", "HolesCornersOnly", H,
         "Löcher nur an den vier Außenecken", False)
    _enum(obj, "MagnetStyle", H,
          "Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, "
          "der Magnet wird eingepresst. Chamfered: Fase an der Öffnung. "
          "Side insert: der Magnet wird seitlich in den Fuß geschoben und "
          "kann nicht herausfallen", MAGNET_STYLES)
    _add(obj, "App::PropertyBool", "PrintableHoles", H,
         "Brückenstufen zwischen Magnet- und Schraubenloch, damit der "
         "Übergang ohne Stützen druckbar ist", False)
    return F, X


def _bin_params(obj):
    p = g.BinParams(
        nx=max(int(obj.UnitsX), 1), ny=max(int(obj.UnitsY), 1),
        height_units=max(float(obj.HeightUnits), 1.0),
        pitch=max(_val(obj.GridSize), 15.0),
        wall=max(_val(obj.WallThickness), 0.4),
        floor=_val(obj.FloorThickness),
        filled=bool(obj.Filled), lip=bool(obj.StackingLip),
        lip_slim=obj.LipStyle == "Slim",
        lip_slide=obj.LipStyle == "Sliding lid",
        magnets=bool(obj.Magnets), magnet_d=_val(obj.MagnetDiameter),
        magnet_h=_val(obj.MagnetDepth), screws=bool(obj.Screws),
        screw_d=_val(obj.ScrewDiameter), screw_h=_val(obj.ScrewDepth),
        holes_corners_only=bool(obj.HolesCornersOnly),
        half_x=bool(obj.HalfX), half_y=bool(obj.HalfY),
        magnet_style=MAGNET_KEYS.get(obj.MagnetStyle, "plain"),
        printable_holes=bool(obj.PrintableHoles))
    return p


class Bin(_Base):
    TYPE = "Bin"

    def add_properties(self, obj):
        F, X = _bin_properties(obj)
        _add(obj, "App::PropertyString", "SkipCells", "1 Größe",
             "Felder, die der Bin auslässt, für L-, T- oder U-Formen. "
             "Schreibweise Spalte,Reihe ab 1 von vorn links, etwa "
             "\"3,2; 3,3\" oder als Bereich \"2-3,2\"", "")
        _add(obj, "App::PropertyInteger", "CompartmentsX", F, "Fächer nebeneinander", 1)
        _add(obj, "App::PropertyInteger", "CompartmentsY", F, "Fächer hintereinander", 1)
        _add(obj, "App::PropertyLength", "DividerThickness", F, "Stärke der Trennwände", 1.2)
        _add(obj, "App::PropertyLength", "ScoopRadius", F,
             "Radius der Schöpfschräge an der Vorderwand, 0 = aus", 0.0)
        _enum(obj, "LabelTab", F, "Etikettenlasche an der Rückwand jedes Fachs", LABELS)
        _add(obj, "App::PropertyLength", "LabelWidth", F,
             "Breite der Lasche (nicht bei Full width)", 20.0)
        _add(obj, "App::PropertyLength", "LabelDepth", F, "Tiefe der Lasche", 12.0)
        _add(obj, "App::PropertyString", "LabelText", F,
             "Gravur auf der Lasche. Mehrere Fächer mit ; trennen, "
             "etwa M3;M4;M5. Schrift siehe TextFont", "")
        _add(obj, "App::PropertyLength", "LabelTextSize", F,
             "Schrifthöhe auf der Lasche; wird bei Bedarf verkleinert", 6.0)
        _add(obj, "App::PropertyBool", "LabelSocket", F,
             "Aufnahme für Klick-Etiketten (Cullenect, 36 x 11 x 1,2 mm) in "
             "jeder Lasche, die breit genug ist. Die Lasche wird dafür "
             "mindestens 14,7 mm tief; LabelText entfällt", False)
        _add(obj, "App::PropertyBool", "FrontCutout", F,
             "Griffausschnitt in der Wand, siehe CutoutWalls", False)
        _add(obj, "App::PropertyLength", "CutoutWidth", F, "Breite des Griffausschnitts", 20.0)
        _add(obj, "App::PropertyLength", "CutoutDepth", F, "Tiefe des Griffausschnitts", 12.0)
        _enum(obj, "CutoutWalls", F,
              "In welchen Wänden der Griffausschnitt sitzt", CUTOUT_WALLS)
        _add(obj, "App::PropertyBool", "EfficientFloor", X,
             "Sparboden: der Innenraum reicht bis in die Füße. Spart "
             "Material und Druckzeit, der Boden ist dann nicht mehr eben",
             False)
        _add(obj, "App::PropertyBool", "WallPattern", X,
             "Wabenmuster in den Wänden (spart Material)", False)
        _add(obj, "App::PropertyLength", "PatternSize", X, "Wabengröße über die Flächen", 8.0)
        _add(obj, "App::PropertyLength", "PatternGap", X, "Steg zwischen den Waben", 2.0)
        _enum(obj, "PatternStyle", X, "Form der Löcher im Wandmuster", PATTERNS)
        _add(obj, "App::PropertyFloatList", "CustomSplitX", F,
             "Eigene Lage der Trennwände nebeneinander in Prozent der "
             "Innenbreite, etwa 25 und 60. Leer = gleichmäßig", [])
        _add(obj, "App::PropertyFloatList", "CustomSplitY", F,
             "Eigene Lage der Trennwände hintereinander in Prozent der "
             "Innentiefe. Leer = gleichmäßig", [])
        _add(obj, "App::PropertyBool", "DividerSlots", F,
             "Steckschlitze statt fester Trennwände nebeneinander. Die losen "
             "Trennwände erzeugt der Befehl Trennwände", False)
        T = "5 Text"
        _add(obj, "App::PropertyString", "Text", T,
             "Gravur in der Vorderwand, leer = keine", "")
        _add(obj, "App::PropertyLength", "TextSize", T, "Schrifthöhe", 8.0)
        _add(obj, "App::PropertyFile", "TextFont", T,
             "Schriftdatei (.ttf oder .otf)", DEFAULT_FONT)

    def build(self, obj):
        return g.make_bin(bin_params(obj))


def bin_params(obj):
    """Alle Parameter eines Bin-Objekts."""
    p = _bin_params(obj)
    p.comp_x = max(int(obj.CompartmentsX), 1)
    p.comp_y = max(int(obj.CompartmentsY), 1)
    p.divider = max(_val(obj.DividerThickness), 0.4)
    p.scoop = _val(obj.ScoopRadius)
    p.label = LABEL_KEYS.get(obj.LabelTab, "none")
    p.label_width = _val(obj.LabelWidth)
    p.label_depth = _val(obj.LabelDepth)
    p.cutout = bool(obj.FrontCutout)
    p.cutout_width = _val(obj.CutoutWidth)
    p.cutout_depth = _val(obj.CutoutDepth)
    p.cutout_sides = CUTOUT_KEYS.get(obj.CutoutWalls, ("front",))
    p.efficient = bool(obj.EfficientFloor)
    p.pattern = bool(obj.WallPattern)
    p.pattern_size = _val(obj.PatternSize)
    p.pattern_gap = _val(obj.PatternGap)
    p.pattern_style = PATTERN_KEYS.get(obj.PatternStyle, "hex")
    p.split_x = [v / 100.0 for v in obj.CustomSplitX]
    p.split_y = [v / 100.0 for v in obj.CustomSplitY]
    p.slots = bool(obj.DividerSlots)
    p.text = str(obj.Text).strip()
    p.text_size = _val(obj.TextSize)
    p.text_font = str(obj.TextFont)
    p.label_text = str(obj.LabelText)
    p.label_text_size = _val(obj.LabelTextSize)
    p.label_socket = bool(obj.LabelSocket)
    p.skip = parse_cells(obj.SkipCells, len(p.columns), len(p.rows))
    return p


class Divider(_Base):
    """Lose Trennwand für einen Steckplatz eines Bins."""

    TYPE = "Divider"

    def add_properties(self, obj):
        G = "1 Trennwand"
        _add(obj, "App::PropertyLink", "Bin", G,
             "Bin, zu dem die Trennwand gehört", None)
        _add(obj, "App::PropertyInteger", "Slot", G,
             "Nummer des Steckplatzes, ab 0", 0)
        _add(obj, "App::PropertyLength", "Play", G,
             "Luft zu Vorder- und Rückwand", 0.15)

    def build(self, obj):
        host = obj.Bin
        if host is None or gfs_type(host) != "Bin":
            raise ValueError(tr("Die Trennwand braucht einen Bin"))
        p = bin_params(host)
        if not p.slots:
            raise ValueError(tr("Am Bin ist DividerSlots nicht eingeschaltet"))
        if obj.Placement != host.Placement:
            obj.Placement = host.Placement
        return g.make_divider(p, int(obj.Slot), _val(obj.Play))


class HoleBin(_Base):
    """Massiver Bin mit einem Raster aus Aufnahmelöchern."""

    TYPE = "HoleBin"

    def add_properties(self, obj):
        _bin_properties(obj, height=3.0, filled=True)
        obj.setEditorMode("Filled", 2)
        L = "2 Löcher"
        _enum(obj, "HoleShape", L, "Form der Löcher", HOLE_SHAPES)
        _add(obj, "App::PropertyLength", "HoleSize", L,
             "Durchmesser bzw. Maß über die Flächen; bei Rectangle die Breite", 10.0)
        _add(obj, "App::PropertyLength", "HoleSizeY", L,
             "Tiefe des Lochs, nur bei Rectangle", 5.0)
        _add(obj, "App::PropertyLength", "HoleDepth", L, "Tiefe der Löcher von oben", 12.0)
        _add(obj, "App::PropertyLength", "HoleSpacing", L, "Steg zwischen den Löchern", 2.0)
        _add(obj, "App::PropertyInteger", "HolesX", L,
             "Anzahl nebeneinander, 0 = so viele wie passen", 0)
        _add(obj, "App::PropertyInteger", "HolesY", L,
             "Anzahl hintereinander, 0 = so viele wie passen", 0)

    def build(self, obj):
        p = _bin_params(obj)
        p.filled = True
        holes = g.hole_grid(p, HOLE_KEYS.get(obj.HoleShape, "round"),
                            _val(obj.HoleSize), _val(obj.HoleDepth),
                            int(obj.HolesX), int(obj.HolesY),
                            _val(obj.HoleSpacing), _val(obj.HoleSizeY))
        p.extra_cuts = [holes]
        return g.make_bin(p)


class CutoutBin(_Base):
    """Massiver Bin, aus dem andere Körper als Ausschnitt abgezogen werden."""

    TYPE = "CutoutBin"

    def add_properties(self, obj):
        _bin_properties(obj, height=4.0, filled=True)
        obj.setEditorMode("Filled", 2)
        A = "2 Ausschnitt"
        _add(obj, "App::PropertyLinkList", "Tools", A,
             "Körper, deren Form aus dem Bin ausgeschnitten wird. "
             "Sie bleiben dort liegen, wo sie im Dokument stehen.", [])
        _add(obj, "App::PropertyLength", "Clearance", A,
             "Luft rund um das Werkzeug", 0.4)
        _add(obj, "App::PropertyBool", "OpenToTop", A,
             "Ausschnitt nach oben öffnen, damit das Teil einlegbar ist", True)
        _add(obj, "App::PropertyBool", "FingerScoops", A,
             "Fingermulde quer durch jeden Ausschnitt, damit sich das Teil "
             "greifen lässt", False)
        _add(obj, "App::PropertyLength", "FingerWidth", A,
             "Breite der Fingermulde", 20.0)

    def build(self, obj):
        p = _bin_params(obj)
        p.filled = True
        inv = obj.Placement.inverse().toMatrix()
        clear = _val(obj.Clearance)
        cuts = []
        for tool in obj.Tools:
            shape = getattr(tool, "Shape", None)
            if shape is None or shape.isNull():
                continue
            shape = shape.copy()
            shape.transformShape(inv)
            if obj.OpenToTop:
                cuts += pocket.pocket_from_shape(shape, p.top_z + 1, clear)
            else:
                cuts.append(g.grow(shape, clear))
            if obj.FingerScoops:
                scoop = self._finger_scoop(p, shape, _val(obj.FingerWidth))
                if scoop is not None:
                    cuts.append(scoop)
        p.extra_cuts = cuts
        return g.make_bin(p)


    @staticmethod
    def _finger_scoop(p, shape, width, reach=9.0):
        """Langloch quer zur längeren Seite des Werkzeugs, mittig darüber."""
        bb = shape.BoundBox
        x0, y0, x1, y1 = p.extent
        edge = g.FOOT_PROFILE[0][0] + 1.5
        r = max(width, 6.0) / 2
        cx, cy = (bb.XMin + bb.XMax) / 2, (bb.YMin + bb.YMax) / 2
        if bb.XLength >= bb.YLength:
            lo = max(bb.YMin - reach, y0 + edge)
            hi = min(bb.YMax + reach, y1 - edge)
            center, direction = (cx, (lo + hi) / 2), (0.0, 1.0)
        else:
            lo = max(bb.XMin - reach, x0 + edge)
            hi = min(bb.XMax + reach, x1 - edge)
            center, direction = ((lo + hi) / 2, cy), (1.0, 0.0)
        if hi - lo < 2 * r + 0.5:
            return None
        z0 = max(bb.ZMin, 1.0)
        if p.top_z + 1 - z0 < 1:
            return None
        return g.stadium_prism(center, direction, hi - lo, 2 * r, z0,
                               p.top_z + 1)


# --- Körper aus Fotos ------------------------------------------------------
PROFILE_SIDES = ["Long side", "Short side"]
HELPERS = ("PhotoBody",)        # Hilfskörper, keine Druckteile


class PhotoBody(_Base):
    """Nachgezeichnetes Teil: Umriss von oben, wahlweise Profil von der Seite."""

    TYPE = "PhotoBody"

    def add_properties(self, obj):
        G, S = "1 Umriss", "2 Seitenprofil"
        _add(obj, "App::PropertyVectorList", "Outline", G,
             "Punkte des Umrisses von oben, in mm", [])
        _add(obj, "App::PropertyBool", "Smooth", G,
             "Umriss weich nachziehen; scharfe Ecken bleiben Ecken", False)
        _add(obj, "App::PropertyLength", "Height", G,
             "Höhe des Körpers, wenn es kein Seitenprofil gibt", 10.0)
        _add(obj, "App::PropertyVectorList", "Profile", S,
             "Punkte des Profils von der Seite; leer = gerades Prisma", [])
        _enum(obj, "ProfileAlong", S,
              "Welche Seite des Teils das Seitenfoto zeigt", PROFILE_SIDES)
        _add(obj, "App::PropertyBool", "MirrorProfile", S,
             "Links und rechts des Profils tauschen, falls das Teil "
             "verkehrt herum liegt", False)
        _add(obj, "App::PropertyBool", "SmoothProfile", S,
             "Profil weich nachziehen; scharfe Ecken bleiben Ecken", False)

    def build(self, obj):
        from . import contour
        outline = [(v.x, v.y) for v in obj.Outline]
        profile = [(v.x, v.y) for v in obj.Profile]
        return contour.body(
            outline, max(_val(obj.Height), 0.5), profile or None,
            "long" if obj.ProfileAlong == "Long side" else "short",
            bool(obj.MirrorProfile), bool(obj.Smooth),
            bool(obj.SmoothProfile))


# --- Deckel ----------------------------------------------------------------
class Lid(_Base):
    TYPE = "Lid"

    def add_properties(self, obj):
        G = "1 Größe"
        _add(obj, "App::PropertyInteger", "UnitsX", G, "Breite in Rastereinheiten", 2)
        _add(obj, "App::PropertyInteger", "UnitsY", G, "Tiefe in Rastereinheiten", 1)
        _add(obj, "App::PropertyLength", "GridSize", G, "Rastermaß", g.PITCH)
        _add(obj, "App::PropertyBool", "HalfX", G,
             "Ein halbes Feld mehr in der Breite, etwa 2,5 statt 2", False)
        _add(obj, "App::PropertyBool", "HalfY", G,
             "Ein halbes Feld mehr in der Tiefe", False)
        _add(obj, "App::PropertyString", "SkipCells", G,
             "Ausgelassene Felder wie beim Bin, für Deckel auf L-, T- oder "
             "U-förmigen Bins", "")
        _add(obj, "App::PropertyLength", "Play", G,
             "Spiel zum Stapelrand je Seite", 0.25)
        _add(obj, "App::PropertyBool", "Sliding", G,
             "Schiebedeckel für einen Bin mit LipStyle Sliding lid. Er wird "
             "von vorn in die Führung geschoben", False)
        _add(obj, "App::PropertyBool", "GripHole", G, "Griffloch in der Mitte", False)
        _add(obj, "App::PropertyLength", "GripDiameter", G, "Durchmesser Griffloch", 20.0)

    def build(self, obj):
        p = g.BinParams(nx=max(int(obj.UnitsX), 1), ny=max(int(obj.UnitsY), 1),
                        pitch=max(_val(obj.GridSize), 15.0),
                        half_x=bool(obj.HalfX), half_y=bool(obj.HalfY))
        p.skip = parse_cells(obj.SkipCells, len(p.columns), len(p.rows))
        if obj.Sliding:
            if p.skip:
                raise ValueError(tr("Den Schiebedeckel gibt es nur bei "
                                    "rechteckigen Bins"))
            return g.make_slide_lid(p.nx + 0.5 * p.half_x,
                                    p.ny + 0.5 * p.half_y, p.pitch,
                                    _val(obj.Play))
        return g.make_lid(p.nx + 0.5 * p.half_x, p.ny + 0.5 * p.half_y,
                          p.pitch, _val(obj.Play), bool(obj.GripHole),
                          _val(obj.GripDiameter),
                          p.rects() if p.skip else None)


# --- Baseplate -------------------------------------------------------------
def plate_params(obj):
    """PlateParams aus einem Baseplate-Objekt, Schubladenmaß eingerechnet."""
    pitch = max(_val(obj.GridSize), 15.0)
    nx, ny = max(int(obj.UnitsX), 1), max(int(obj.UnitsY), 1)
    pads = [0.0, 0.0, 0.0, 0.0]
    clear = _val(obj.DrawerClearance)
    dw, dd = _val(obj.DrawerWidth), _val(obj.DrawerDepth)
    if dw > 0:
        n, a, b = g.fit_drawer(dw, pitch, clear, ALIGN_KEYS[obj.AlignX])
        nx = max(n, 1)
        pads[0], pads[1] = a, b
    if dd > 0:
        n, a, b = g.fit_drawer(dd, pitch, clear, ALIGN_KEYS[obj.AlignY])
        ny = max(n, 1)
        pads[2], pads[3] = a, b
    if not obj.FillPadding:
        pads = [0.0, 0.0, 0.0, 0.0]
    style = obj.Style
    slab = _val(obj.BaseThickness) if style != "Open" else 0.0
    if style == "Weighted":
        slab = max(slab, 6.4)
    if obj.ScrewTogether:
        slab = max(slab, 6.75)
    return g.PlateParams(
        nx=nx, ny=ny, pitch=pitch, slab=slab,
        solid_slab=style == "Solid base" or (obj.ScrewTogether
                                              and style == "Open"),
        weighted=style == "Weighted",
        magnet_style=MAGNET_KEYS.get(obj.MagnetStyle, "plain"),
        screw_together=bool(obj.ScrewTogether),
        partial_cells=bool(obj.PartialCells),
        magnets=style in ("Magnets", "Magnets and screws"),
        magnet_d=_val(obj.MagnetDiameter), magnet_h=_val(obj.MagnetDepth),
        screws=style in ("Screws", "Magnets and screws"),
        screw_d=_val(obj.ScrewDiameter),
        pad_left=pads[0], pad_right=pads[1], pad_front=pads[2],
        pad_back=pads[3],
        rim_height=_val(obj.RimHeight),
        rim_thickness=max(_val(obj.RimThickness), 0.8))


class Baseplate(_Base):
    TYPE = "Baseplate"

    def add_properties(self, obj):
        G, S, B, D = "1 Größe", "2 Schublade", "3 Boden", "4 Druckbett"
        _add(obj, "App::PropertyInteger", "UnitsX", G, "Breite in Rastereinheiten", 4)
        _add(obj, "App::PropertyInteger", "UnitsY", G, "Tiefe in Rastereinheiten", 4)
        _add(obj, "App::PropertyLength", "GridSize", G, "Rastermaß", g.PITCH)
        _add(obj, "App::PropertyLength", "DrawerWidth", S,
             "Innenbreite der Schublade. Größer 0: Rasterzahl wird berechnet", 0.0)
        _add(obj, "App::PropertyLength", "DrawerDepth", S,
             "Innentiefe der Schublade. Größer 0: Rasterzahl wird berechnet", 0.0)
        _add(obj, "App::PropertyLength", "DrawerClearance", S,
             "Luft zur Schubladenwand je Seite", 0.5)
        _enum(obj, "AlignX", S, "Wohin das Raster in der Breite rückt", ALIGN_X)
        _enum(obj, "AlignY", S, "Wohin das Raster in der Tiefe rückt", ALIGN_Y)
        _add(obj, "App::PropertyBool", "FillPadding", S,
             "Restplatz mit massivem Rand auffüllen", True)
        _enum(obj, "Style", B, "Ausführung des Bodens", PLATE_STYLES)
        _add(obj, "App::PropertyLength", "BaseThickness", B,
             "Stärke der Bodenplatte unter dem Raster", 4.0)
        _add(obj, "App::PropertyLength", "MagnetDiameter", B, "Durchmesser Magnetloch", 6.5)
        _add(obj, "App::PropertyLength", "MagnetDepth", B, "Tiefe Magnetloch", 2.4)
        _add(obj, "App::PropertyLength", "ScrewDiameter", B, "Durchmesser Schraubenloch", 3.2)
        _enum(obj, "MagnetStyle", B,
              "Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, "
              "der Magnet wird eingepresst. Chamfered: Fase an der Öffnung",
              MAGNET_STYLES[:3])
        _add(obj, "App::PropertyBool", "ScrewTogether", B,
             "Waagerechte 3,35-mm-Löcher in den Außenkanten, um mehrere "
             "Platten mit M3-Schrauben zu verbinden. Der Boden wird dafür "
             "mindestens 6,75 mm stark", False)
        _add(obj, "App::PropertyBool", "PartialCells", S,
             "Den Restplatz mit angeschnittenen Rasterzellen statt mit "
             "massivem Rand füllen (braucht FillPadding)", False)
        _add(obj, "App::PropertyLength", "RimHeight", G,
             "Höhe eines umlaufenden Rands über der Platte, 0 = keiner", 0.0)
        _add(obj, "App::PropertyLength", "RimThickness", G,
             "Stärke des umlaufenden Rands", 2.0)
        _add(obj, "App::PropertyLength", "BedX", D,
             "Nutzbare Druckbettbreite für das Zerlegen", 256.0)
        _add(obj, "App::PropertyLength", "BedY", D,
             "Nutzbare Druckbetttiefe für das Zerlegen", 256.0)
        _enum(obj, "SplitConnector", D,
              "Verbindung der Stücke beim Zerlegen. Dovetail: angeformte "
              "Schwalbenschwänze. Butterfly: Taschen in beiden Stücken und "
              "lose Doppelschwalbenschwänze zum Eindrücken von unten. None: "
              "glatte Kanten. Mit ScrewTogether gibt es stattdessen "
              "Schraubenlöcher", SPLIT_CONNECTORS)

    def onChanged(self, obj, prop):
        # Rasterzahl mitführen, damit der Daten-Reiter das Ergebnis zeigt
        if prop in ("DrawerWidth", "DrawerDepth", "DrawerClearance", "GridSize"):
            need = ("UnitsX", "UnitsY", "DrawerWidth", "DrawerDepth",
                    "DrawerClearance", "GridSize", "AlignX", "AlignY",
                    "FillPadding", "Style", "BaseThickness", "MagnetDiameter",
                    "MagnetDepth", "ScrewDiameter", "RimHeight",
                    "RimThickness", "MagnetStyle", "ScrewTogether",
                    "PartialCells")
            if any(n not in obj.PropertiesList for n in need):
                return
            p = plate_params(obj)
            if _val(obj.DrawerWidth) > 0 and obj.UnitsX != p.nx:
                obj.UnitsX = p.nx
            if _val(obj.DrawerDepth) > 0 and obj.UnitsY != p.ny:
                obj.UnitsY = p.ny

    def build(self, obj):
        return g.make_baseplate(plate_params(obj))


# --- Ansicht ---------------------------------------------------------------
class ViewProvider:
    def __init__(self, vobj, icon):
        self.icon = icon
        vobj.Proxy = self

    def attach(self, vobj):
        self.Object = vobj.Object

    def getIcon(self):
        return os.path.join(ICONS, getattr(self, "icon", "bin.svg"))

    def doubleClicked(self, vobj):
        """Doppelklick öffnet das Einstellfeld für Felder und Höhe."""
        obj = vobj.Object
        if gfs_type(obj) in ("Bin", "HoleBin", "CutoutBin", "Lid", "Baseplate"):
            from . import panel
            panel.show(obj)
            return True
        return False

    def dumps(self):
        return {"icon": getattr(self, "icon", "bin.svg")}

    def loads(self, state):
        self.icon = (state or {}).get("icon", "bin.svg")

    __getstate__ = dumps
    __setstate__ = loads


# Art -> (Klasse, interner Name, Bezeichnung, Symbol)
KINDS = {
    "Bin": (Bin, "Bin", "Bin", "bin.svg"),
    "HoleBin": (HoleBin, "HoleBin", "Lochbin", "holebin.svg"),
    "CutoutBin": (CutoutBin, "CutoutBin", "Ausschnitt-Bin", "cutoutbin.svg"),
    "Lid": (Lid, "Lid", "Deckel", "lid.svg"),
    "Divider": (Divider, "Divider", "Trennwand", "divider.svg"),
    "PhotoBody": (PhotoBody, "Outline", "Kontur", "photo.svg"),
    "Baseplate": (Baseplate, "Baseplate", "Baseplate", "baseplate.svg"),
}


def create(kind, doc=None, **props):
    """Legt ein Objekt an, setzt Eigenschaften und berechnet es."""
    doc = doc or App.ActiveDocument or App.newDocument("Gridfinity")
    cls, name, label, icon = KINDS[kind]
    obj = doc.addObject("Part::FeaturePython", name)
    if tr(label) != name:
        obj.Label = tr(label)       # FreeCAD hängt bei Bedarf eine Nummer an
    cls(obj)
    for key, value in props.items():
        setattr(obj, key, value)
    if App.GuiUp:
        ViewProvider(obj.ViewObject, icon)
    doc.recompute()
    return obj
