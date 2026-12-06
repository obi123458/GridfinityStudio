# SPDX-License-Identifier: LGPL-2.1-or-later
"""Reine Geometrie für Gridfinity Studio.

Alle Funktionen nehmen einfache Zahlen und geben Part-Shapes zurück. Hier
steht nichts, was ein FreeCAD-Dokument oder die Oberfläche braucht, damit
sich die Geometrie ohne GUI testen lässt.

Koordinaten: Der Rasterursprung liegt bei (0, 0), die Zelle (i, j) belegt
[i*pitch, (i+1)*pitch] x [j*pitch, (j+1)*pitch]. Unterkante eines Bins und
Rasterebene einer Baseplate liegen bei z = 0.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import FreeCAD as App
import Part
from .i18n import tr

V = App.Vector

# --- Maße der Gridfinity-Spezifikation -------------------------------------
PITCH = 42.0          # Rastermaß
HEIGHT_UNIT = 7.0     # Höheneinheit
CLEARANCE = 0.25      # Luft zwischen Bin und Rasterlinie, je Seite
BIN_RADIUS = 3.75     # Eckenradius Bin außen
FOOT_HEIGHT = 4.75    # Höhe des Fußprofils
LIP_HEIGHT = 4.4      # Höhe des Stapelrands
PLATE_HEIGHT = 4.65   # Höhe des Baseplate-Profils
PLATE_RADIUS = 4.0    # Eckenradius einer Rasterzelle
HOLE_OFFSET = 8.0     # Abstand Magnet-/Schraubenloch von der Rasterlinie

# Fußprofil eines Bins: (Einzug je Seite, Eckenradius, Höhe)
FOOT_PROFILE = (
    (2.95, 0.8, 0.0),
    (2.15, 1.6, 0.8),
    (2.15, 1.6, 2.6),
    (0.0, BIN_RADIUS, FOOT_HEIGHT),
)
# Negativprofil einer Baseplate-Zelle, bezogen auf die volle Rasterzelle
PLATE_PROFILE = (
    (2.85, 1.15, 0.0),
    (2.15, 1.85, 0.7),
    (2.15, 1.85, 2.5),
    (0.0, PLATE_RADIUS, PLATE_HEIGHT),
)


# --- Grundbausteine --------------------------------------------------------
def rounded_rect_wire(x0, y0, x1, y1, r, z=0.0):
    """Geschlossener Draht eines Rechtecks mit runden Ecken (immer 8 Kanten)."""
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        raise ValueError(tr("Rechteck ohne Fläche: %s x %s") % (w, h))
    r = max(min(r, w / 2 - 1e-3, h / 2 - 1e-3), 1e-3)
    k = r * (1 - math.sqrt(0.5))
    edges = [
        Part.LineSegment(V(x0 + r, y0, z), V(x1 - r, y0, z)),
        Part.Arc(V(x1 - r, y0, z), V(x1 - k, y0 + k, z), V(x1, y0 + r, z)),
        Part.LineSegment(V(x1, y0 + r, z), V(x1, y1 - r, z)),
        Part.Arc(V(x1, y1 - r, z), V(x1 - k, y1 - k, z), V(x1 - r, y1, z)),
        Part.LineSegment(V(x1 - r, y1, z), V(x0 + r, y1, z)),
        Part.Arc(V(x0 + r, y1, z), V(x0 + k, y1 - k, z), V(x0, y1 - r, z)),
        Part.LineSegment(V(x0, y1 - r, z), V(x0, y0 + r, z)),
        Part.Arc(V(x0, y0 + r, z), V(x0 + k, y0 + k, z), V(x0 + r, y0, z)),
    ]
    return Part.Wire([e.toShape() for e in edges])


def rounded_prism(x0, y0, x1, y1, r, z0, z1):
    """Senkrechtes Prisma mit rundem Rechteck als Grundfläche."""
    face = Part.Face(rounded_rect_wire(x0, y0, x1, y1, r, z0))
    return face.extrude(V(0, 0, z1 - z0))


def profile_solid(x0, y0, x1, y1, profile, z0=0.0, extra=0.0):
    """Körper aus gestapelten runden Rechtecken.

    profile: Folge von (Einzug, Radius, Höhe). ``extra`` vergrößert jeden
    Einzug, etwa für das Spiel eines Deckels.
    """
    wires = [
        rounded_rect_wire(x0 + i + extra, y0 + i + extra, x1 - i - extra,
                          y1 - i - extra, r, z0 + z)
        for i, r, z in profile
    ]
    return Part.makeLoft(wires, True, True)


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def fuse_all(shapes):
    shapes = [s for s in shapes if s is not None and not s.isNull()]
    if not shapes:
        return None
    if len(shapes) == 1:
        return shapes[0]
    return shapes[0].fuse(shapes[1:])


def refine(shape):
    try:
        return shape.removeSplitter()
    except Part.OCCError:
        return shape


def hole_positions(nx, ny, pitch, corners_only):
    """Mittelpunkte der Magnet-/Schraubenlöcher eines nx x ny großen Teils."""
    pts = []
    for i in range(nx):
        for j in range(ny):
            for dx in (HOLE_OFFSET, pitch - HOLE_OFFSET):
                for dy in (HOLE_OFFSET, pitch - HOLE_OFFSET):
                    if corners_only:
                        edge_x = (i == 0 and dx < pitch / 2) or (
                            i == nx - 1 and dx > pitch / 2)
                        edge_y = (j == 0 and dy < pitch / 2) or (
                            j == ny - 1 and dy > pitch / 2)
                        if not (edge_x and edge_y):
                            continue
                    pts.append((i * pitch + dx, j * pitch + dy))
    return pts


def cylinders(points, radius, z0, z1):
    return [Part.makeCylinder(radius, z1 - z0, V(x, y, z0)) for x, y in points]


def _magnet_cutter(style, d, h, screw_d=0.0, printable=False, toward=1):
    """Abzugskörper eines Magnetlochs um (0, 0), Öffnung bei z = 0 nach unten.

    style: plain, crush (Quetschrippen zum Einpressen), chamfer (Fase an der
    Öffnung) oder side (Magnet wird von der Seite eingeschoben und sitzt
    hinter einer 0,4 mm starken Haut; ``toward`` = Richtung des Schachts).
    printable: Brückenstufen zwischen Magnet- und Schraubenloch, damit der
    Übergang ohne Stützen druckbar ist.
    """
    r = d / 2
    if style == "side":
        sr, sh = max(r - 0.32, 1.0), max(h - 0.5, 1.0)
        z0 = 0.4
        cut = Part.makeCylinder(sr, sh, V(0, 0, z0))
        lo, hi = sorted((0.0, toward * 10.0))
        cut = cut.fuse([box(lo, -sr, z0, hi, sr, z0 + sh),
                        Part.makeCylinder(1.25, z0 + 0.1, V(0, 0, -0.01))])
        return cut
    cut = Part.makeCylinder(r, h + 0.01, V(0, 0, -0.01))
    if style == "crush":
        ribs = []
        for k in range(8):
            rib = box(r - 0.3, -0.4, -1, r + 0.5, 0.4, h + 1)
            rib.rotate(V(0, 0, 0), V(0, 0, 1), 45.0 * k)
            ribs.append(rib)
        cut = cut.cut(Part.makeCompound(ribs))
    elif style == "chamfer":
        cut = cut.fuse(Part.makeCone(r + 0.81, r, 0.81, V(0, 0, -0.01)))
    if printable and screw_d > 0 and screw_d < d:
        q = screw_d / 2
        step = box(-r, -q, h - 0.01, r, q, h + 0.2).common(
            Part.makeCylinder(r, h + 1, V(0, 0, 0)))
        cut = cut.fuse([step, box(-q, -q, h, q, q, h + 0.4)])
    return cut


def magnet_cutters(points, pitch, style, d, h, screw_d=0.0, printable=False,
                   flip=False):
    """Magnetlöcher an allen Punkten. flip: Öffnung nach oben (Baseplate)."""
    protos, out = {}, []
    for x, y in points:
        toward = -1 if (x % pitch) < pitch / 2 else 1
        key = toward if style == "side" else 0
        if key not in protos:
            c = _magnet_cutter(style, d, h, screw_d, printable, toward)
            if flip:
                c.rotate(V(0, 0, 0), V(1, 0, 0), 180.0)
            protos[key] = c
        c = protos[key].copy()
        c.translate(V(x, y, 0))
        out.append(c)
    return out


def stadium_prism(center, direction, length, width, z0, z1):
    """Langloch-Prisma: Länge von Rundung zu Rundung entlang ``direction``."""
    r = width / 2
    h = max(length / 2 - r, 0.05)
    solid = box(-h, -r, z0, h, r, z1).fuse(
        [Part.makeCylinder(r, z1 - z0, V(sx * h, 0, z0)) for sx in (-1, 1)])
    solid.rotate(V(0, 0, 0), V(0, 0, 1),
                 math.degrees(math.atan2(direction[1], direction[0])))
    solid.translate(V(center[0], center[1], 0))
    return solid


def hex_prism(cx, cy, z0, z1, flat):
    """Sechskantprisma, ``flat`` ist das Maß über die Flächen."""
    ro = flat / math.sqrt(3)
    pts = [V(cx + ro * math.cos(math.radians(60 * k)),
             cy + ro * math.sin(math.radians(60 * k)), z0) for k in range(6)]
    face = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return face.extrude(V(0, 0, z1 - z0))


def grow(shape, amount):
    """Körper rundum um ``amount`` aufdicken; ohne gültiges Ergebnis bleibt
    er unverändert."""
    if amount <= 0:
        return shape
    try:
        off = shape.makeOffsetShape(amount, 0.05, join=0)
        if (not off.isNull() and off.isValid() and len(off.Solids) >= 1
                and off.Volume > shape.Volume):
            return off
    except Exception:  # noqa: BLE001  # nosec B110
        pass
    return shape


# --- Bin -------------------------------------------------------------------
@dataclass
class BinParams:
    nx: int = 2
    ny: int = 1
    height_units: float = 3
    pitch: float = PITCH
    wall: float = 1.2
    floor: float = 2.25            # Bodenstärke über dem Fußprofil
    filled: bool = False           # massiver Bin ohne Innenraum
    lip: bool = True
    comp_x: int = 1
    comp_y: int = 1
    divider: float = 1.2
    scoop: float = 0.0             # Radius der Schöpfschräge, 0 = aus
    label: str = "none"            # none, full, left, center, right
    label_width: float = 20.0
    label_depth: float = 12.0
    magnets: bool = False
    magnet_d: float = 6.5
    magnet_h: float = 2.4
    screws: bool = False
    screw_d: float = 3.0
    screw_h: float = 6.0
    holes_corners_only: bool = False
    magnet_style: str = "plain"    # plain, crush, chamfer, side
    printable_holes: bool = False  # Brückenstufen Magnet -> Schraube
    efficient: bool = False        # Sparboden: Innenraum reicht in die Füße
    cutout: bool = False           # Griffausschnitt in der Wand
    cutout_sides: tuple = ("front",)
    cutout_width: float = 20.0
    cutout_depth: float = 12.0
    pattern: bool = False          # Wabenmuster in den Wänden
    pattern_size: float = 8.0
    pattern_gap: float = 2.0
    pattern_style: str = "hex"     # hex, grid, slots
    lip_slim: bool = False         # Stapelrand nur in Wandstärke
    split_x: list = field(default_factory=list)  # eigene Teilung, 0..1
    split_y: list = field(default_factory=list)
    slots: bool = False            # Steckschlitze statt fester Wände in X
    slot_play: float = 0.3
    text: str = ""                 # Gravur in der Vorderwand
    text_size: float = 8.0
    text_font: str = ""
    label_text: str = ""           # Gravur auf den Laschen, mit ; getrennt
    label_text_size: float = 6.0
    extra_cuts: list = field(default_factory=list)  # zusätzliche Abzugskörper
    label_socket: bool = False     # Aufnahme für Klick-Etiketten (Cullenect)
    lip_slide: bool = False        # Rand mit Führung für einen Schiebedeckel
    half_x: bool = False           # ein halbes Feld mehr in der Breite
    half_y: bool = False           # ein halbes Feld mehr in der Tiefe
    skip: tuple = ()               # ausgelassene Felder (Spalte, Reihe), ab 0

    @property
    def height(self):
        return self.height_units * HEIGHT_UNIT

    @property
    def extent(self):
        """Umschließendes Rechteck der Grundfläche."""
        c = CLEARANCE
        return (c, c, (self.nx + 0.5 * self.half_x) * self.pitch - c,
                (self.ny + 0.5 * self.half_y) * self.pitch - c)

    @property
    def columns(self):
        """(Anfang, Breite) je Spalte; die halbe Spalte steht am Ende."""
        out = [(i * self.pitch, self.pitch) for i in range(self.nx)]
        if self.half_x:
            out.append((self.nx * self.pitch, self.pitch / 2))
        return out

    @property
    def rows(self):
        out = [(j * self.pitch, self.pitch) for j in range(self.ny)]
        if self.half_y:
            out.append((self.ny * self.pitch, self.pitch / 2))
        return out

    def cells(self):
        """Belegte Felder als (x, y, Breite, Tiefe)."""
        gone = set(self.skip)
        return [(x, y, wx, wy)
                for i, (x, wx) in enumerate(self.columns)
                for j, (y, wy) in enumerate(self.rows) if (i, j) not in gone]

    def full_cells(self):
        """Ursprünge der belegten ganzen Felder."""
        return [(x, y) for x, y, wx, wy in self.cells()
                if wx > self.pitch - 1e-6 and wy > self.pitch - 1e-6]

    def hole_points(self):
        """Mittelpunkte der Magnet-/Schraubenlöcher (nur in ganzen Feldern)."""
        if not self.skip:
            return hole_positions(self.nx, self.ny, self.pitch,
                                  self.holes_corners_only)
        one = hole_positions(1, 1, self.pitch, False)
        return [(x + dx, y + dy) for x, y in self.full_cells()
                for dx, dy in one]

    def rects(self):
        """Grundfläche als Rechtecke (x0, y0, x1, y1), die sich überlappen
        dürfen: ohne ausgelassene Felder eines, sonst die größten Rechtecke,
        die ganz in der Grundfläche liegen."""
        if not self.skip:
            return [self.extent]
        cols, rows = self.columns, self.rows
        nc, nr = len(cols), len(rows)
        gone = set(self.skip)
        have = [[(i, j) not in gone for j in range(nr)] for i in range(nc)]
        if not any(any(col) for col in have):
            raise ValueError(tr("Es ist kein Feld übrig"))
        # zusammenhängend?
        start = next((i, j) for i in range(nc) for j in range(nr)
                     if have[i][j])
        seen, todo = {start}, [start]
        while todo:
            i, j = todo.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < nc and 0 <= b < nr and have[a][b] \
                        and (a, b) not in seen:
                    seen.add((a, b))
                    todo.append((a, b))
        if len(seen) != sum(sum(col) for col in have):
            raise ValueError(tr("Die Felder müssen zusammenhängen"))
        full = []
        for i0 in range(nc):
            for j0 in range(nr):
                for i1 in range(i0, nc):
                    if not have[i1][j0]:
                        break
                    for j1 in range(j0, nr):
                        if not all(have[i][j1] for i in range(i0, i1 + 1)):
                            break
                        full.append((i0, j0, i1, j1))
        best = [r for r in full if not any(
            o != r and o[0] <= r[0] and o[1] <= r[1] and o[2] >= r[2]
            and o[3] >= r[3] for o in full)]
        c = CLEARANCE
        return [(cols[i0][0] + c, rows[j0][0] + c,
                 cols[i1][0] + cols[i1][1] - c, rows[j1][0] + rows[j1][1] - c)
                for i0, j0, i1, j1 in best]

    @property
    def floor_z(self):
        return FOOT_HEIGHT + max(self.floor, 0.4)

    @property
    def top_z(self):
        return self.height + (LIP_HEIGHT if self.lip else 0.0)


def _lip_inset(p):
    """Wie weit der Stapelrand an der Bin-Oberkante nach innen ragt."""
    return FOOT_PROFILE[0][0]


def lip_taper(p):
    """Höhe der 45°-Stütze unter dem Stapelrand (0 = keine)."""
    if not p.lip or p.lip_slim:
        return 0.0
    return max(_lip_inset(p) - p.wall, 0.0)


def _floor_cup(p):
    """Mulde im Fuß einer Zelle für den Sparboden (Zellenkoordinaten)."""
    c, w, t, pit = CLEARANCE, p.wall, 1.0, p.pitch
    a = c + 2.15 + w
    b = c + 1.42 * w
    if pit - 2 * a < 4:
        return None
    ra, rb = max(1.6 - w, 0.4), max(BIN_RADIUS - w, 0.6)
    cup = rounded_prism(a, a, pit - a, pit - a, ra, t, 2.6).fuse([
        Part.makeLoft([rounded_rect_wire(a, a, pit - a, pit - a, ra, 2.6),
                       rounded_rect_wire(b, b, pit - b, pit - b, rb,
                                         FOOT_HEIGHT)], True, True),
        rounded_prism(b, b, pit - b, pit - b, rb, FOOT_HEIGHT,
                      p.floor_z + 0.1)])
    if p.magnets or p.screws:
        # Sockel um die Löcher stehen lassen
        r = max(p.magnet_d if p.magnets else 0,
                p.screw_d if p.screws else 0) / 2 + 1.6
        top = max(p.magnet_h + (0.4 if p.magnet_style == "side" else 0)
                  if p.magnets else 0,
                  p.screw_h if p.screws else 0) + 1.0
        pads = []
        for x, y in hole_positions(1, 1, pit, False):
            sx = -1 if x < pit / 2 else 1
            sy = -1 if y < pit / 2 else 1
            pads.append(Part.makeCylinder(r, top, V(x, y, 0)))
            # bis in die Ecke, damit kein dünner Spalt bleibt
            pads.append(box(min(x, x + sx * 9), min(y, y + sy * 9), 0,
                            max(x, x + sx * 9), max(y, y + sy * 9), top))
            if p.magnets and p.magnet_style == "side":
                pads.append(box(0 if x < pit / 2 else x, y - r, 0,
                                x if x < pit / 2 else pit, y + r, top))
        cup = cup.cut(Part.makeCompound(pads))
    return cup


def bin_cavity(p: BinParams):
    """Innenraum eines Bins oder None, wenn keiner hineinpasst."""
    room = _bin_room(p)
    if room is None or not p.efficient:
        return room
    cup = _floor_cup(p)
    if cup is None:
        return room
    cups = []
    for x, y in p.full_cells():
        c = cup.copy()
        c.translate(V(x, y, 0))
        cups.append(c)
    return room.fuse(cups) if cups else room


def _bin_room(p: BinParams):
    """Innenraum über dem Boden oder None, wenn keiner hineinpasst."""
    if p.filled or p.height - p.floor_z < 0.5:
        return None
    return fuse_all([_room_rect(p, *r) for r in p.rects()])


def _room_rect(p, x0, y0, x1, y1):
    fz, H, w = p.floor_z, p.height, p.wall
    ri = max(BIN_RADIUS - w, 0.6)
    inset = _lip_inset(p)
    taper = lip_taper(p)
    if taper <= 0:
        return rounded_prism(x0 + w, y0 + w, x1 - w, y1 - w, ri, fz, H)
    if H - taper - fz < 0.5:
        # Zu flach für die 45°-Stütze: gerader Schacht in Randbreite
        return rounded_prism(x0 + inset, y0 + inset, x1 - inset, y1 - inset,
                             0.8, fz, H)
    lower = rounded_prism(x0 + w, y0 + w, x1 - w, y1 - w, ri, fz, H - taper)
    upper = Part.makeLoft([
        rounded_rect_wire(x0 + w, y0 + w, x1 - w, y1 - w, ri, H - taper),
        rounded_rect_wire(x0 + inset, y0 + inset, x1 - inset, y1 - inset,
                          0.8, H),
    ], True, True)
    return lower.fuse(upper)


def _compartment_ranges(lo, hi, count, divider, fractions=None):
    """Liste der (von, bis) je Fach entlang einer Achse.

    fractions: eigene Lage der Trennwände als Anteil 0..1; leer = gleichmäßig.
    """
    cuts = sorted(f for f in (fractions or []) if 0.03 < f < 0.97)
    if not cuts:
        count = max(int(count), 1)
        cuts = [i / count for i in range(1, count)]
    marks = [lo] + [lo + f * (hi - lo) for f in cuts] + [hi]
    out = []
    for i in range(len(marks) - 1):
        a = marks[i] + (divider / 2 if i > 0 else 0)
        b = marks[i + 1] - (divider / 2 if i < len(marks) - 2 else 0)
        if b - a > 0.5:
            out.append((a, b))
    return out or [(lo, hi)]


def compartments(p):
    """Fachgrenzen in X und Y als Listen von (von, bis)."""
    x0, y0, x1, y1 = p.extent
    w = p.wall
    xs = _compartment_ranges(x0 + w, x1 - w, p.comp_x, p.divider, p.split_x)
    ys = _compartment_ranges(y0 + w, y1 - w, p.comp_y, p.divider, p.split_y)
    return xs, ys


def _slot_insets(p, ya, yb):
    """Wie weit eine lose Trennwand vorn und hinten vor der Wand endet.

    An den Außenwänden ragt der Stapelrand nach innen; die Trennwand muss
    durch die Öffnung passen.
    """
    y0, y1 = p.extent[1], p.extent[3]
    t = lip_taper(p)
    front = t if abs(ya - (y0 + p.wall)) < 1e-6 else 0.0
    back = t if abs(yb - (y1 - p.wall)) < 1e-6 else 0.0
    return front, back


def slot_positions(p):
    """Steckplätze für lose Trennwände: (x_mitte, y_von, y_bis)."""
    xs, ys = compartments(p)
    return [((a[1] + b[0]) / 2, ya, yb)
            for a, b in zip(xs, xs[1:]) for ya, yb in ys]


def _bin_inserts(p: BinParams, ribs=True):
    """Trennwände, Schöpfschrägen und Etikettenlaschen (noch unbeschnitten).

    ribs=False lässt die Rippen der Steckschlitze weg.
    """
    x0, y0, x1, y1 = p.extent
    w, fz, H = p.wall, p.floor_z, p.height
    ix0, iy0, ix1, iy1 = x0 + w, y0 + w, x1 - w, y1 - w
    xs, ys = compartments(p)
    parts = []
    zb = 0.0 if p.efficient else fz - 0.1     # Sparboden: bis in die Füße
    if p.slots:
        # je Steckplatz zwei Rippenpaare, vorn und hinten im Fach
        rib = 1.2
        half = (p.divider + p.slot_play) / 2
        for xc, ya, yb in (slot_positions(p) if ribs else []):
            da, db = _slot_insets(p, ya, yb)
            for sx in (-1, 1):
                xa = xc + sx * half
                xb = xc + sx * (half + rib)
                parts.append(box(min(xa, xb), ya - 1, zb,
                                 max(xa, xb), ya + da + 2.5, H))
                parts.append(box(min(xa, xb), yb - db - 2.5, zb,
                                 max(xa, xb), yb + 1, H))
    else:
        for a, b in zip(xs, xs[1:]):
            parts.append(box(a[1], iy0 - 1, zb, b[0], iy1 + 1, H))
    for a, b in zip(ys, ys[1:]):
        parts.append(box(ix0 - 1, a[1], zb, ix1 + 1, b[0], H))
    if p.scoop > 0:
        r = min(p.scoop, H - fz, min(b - a for a, b in ys) - 0.5)
        if r > 0.5:
            for ya, _ in ys:
                blk = box(ix0 - 1, ya - 1, zb, ix1 + 1, ya + r, fz + r)
                cyl = Part.makeCylinder(r, ix1 - ix0 + 4,
                                        V(ix0 - 2, ya + r, fz + r), V(1, 0, 0))
                parts.append(blk.cut(cyl))
    first_x, last_x = xs[0][0], xs[-1][1]
    for la, lb, yb, d in label_spans(p):
        if p.label == "full":
            # in Wände und feste Trennwände einbinden, Steckplätze frei lassen
            grow_l = 1.0 if (la <= first_x + 1e-6 or not p.slots) else -p.slot_play
            grow_r = 1.0 if (lb >= last_x - 1e-6 or not p.slots) else -p.slot_play
            la, lb = la - grow_l, lb + grow_r
        elif p.label == "left":
            la -= 1.0
        elif p.label == "right":
            lb += 1.0
        yw = yb + 1
        tf = SOCKET_DEPTH + 1.0 if p.label_socket else 0.8
        pts = [V(la, yw, H), V(la, yb - d, H),
               V(la, yb - d, H - tf), V(la, yw, H - tf - d - 1)]
        face = Part.Face(Part.makePolygon(pts + [pts[0]]))
        parts.append(face.extrude(V(lb - la, 0, 0)))
    return parts


def _wall_cutout(p: BinParams, side="front"):
    """Griffausschnitt in einer Wand: front, back, left oder right."""
    x0, y0, x1, y1 = p.extent
    along = (x1 - x0) if side in ("front", "back") else (y1 - y0)
    top = p.top_z + 1
    wdt = min(p.cutout_width, along - 2 * BIN_RADIUS - 2)
    dep = min(p.cutout_depth, p.height - p.floor_z - 1)
    if wdt < 4 or dep < 2:
        return None
    r = min(5.0, dep, wdt / 2 - 0.1)
    c = along / 2
    va = -1.0
    vb = max(p.wall, _lip_inset(p) if (p.lip and not p.lip_slim) else 0) + 1
    zb = p.height - dep

    def at(u, v, z):
        if side == "front":
            return V(x0 + u, y0 + v, z)
        if side == "back":
            return V(x0 + u, y1 - v, z)
        if side == "left":
            return V(x0 + v, y0 + u, z)
        return V(x1 - v, y0 + u, z)

    def bx(u0, u1, z0, z1):
        a, b = at(u0, va, z0), at(u1, vb, z1)
        return box(min(a.x, b.x), min(a.y, b.y), z0,
                   max(a.x, b.x), max(a.y, b.y), z1)

    parts = [bx(c - wdt / 2, c + wdt / 2, zb + r, top),
             bx(c - wdt / 2 + r, c + wdt / 2 - r, zb, zb + r + 0.1)]
    for sx in (-1, 1):
        a = at(c + sx * (wdt / 2 - r), va, zb + r)
        b = at(c + sx * (wdt / 2 - r), vb, zb + r)
        parts.append(Part.makeCylinder(r, (b - a).Length, a, b - a))
    return fuse_all(parts)


def _front_cutout(p: BinParams):
    return _wall_cutout(p, "front")


def _pattern_cell(style, size, height, depth):
    """Ein Musterloch, mittig um u = 0, z = 0, Tiefe entlang +y."""
    if style == "hex":
        ro = size / math.sqrt(3)
        pts = [V(ro * math.cos(math.radians(30 + 60 * k)), 0,
                 ro * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        face = Part.Face(Part.makePolygon(pts + [pts[0]]))
        return face.extrude(V(0, depth, 0))
    return box(-size / 2, 0, -height / 2, size / 2, depth, height / 2)


def _wall_pattern(p: BinParams):
    """Löcher durch die Außenwände: Waben, Gitter oder Schlitze."""
    x0, y0, x1, y1 = p.extent
    s, gap = max(p.pattern_size, 3.0), max(p.pattern_gap, 1.0)
    style = p.pattern_style if p.pattern_style in ("hex", "grid", "slots") \
        else "hex"
    z_lo, z_hi = p.floor_z + 2.5, p.height - lip_taper(p) - 2.5
    if z_hi - z_lo < 3:
        return None
    margin = BIN_RADIUS + 2.5
    du = s + gap
    if style == "hex":
        cell_h = s * 2 / math.sqrt(3)
        dz = du * math.sqrt(3) / 2
    elif style == "grid":
        cell_h, dz = s, du
    else:
        cell_h, dz = z_hi - z_lo, z_hi - z_lo + 1
    rows = int((z_hi - z_lo - cell_h) // dz) + 1
    if rows < 1:
        return None
    depth = p.wall + 2
    cell = _pattern_cell(style, s, cell_h, depth)
    z_start = (z_lo + z_hi - (rows - 1) * dz) / 2
    walls = []
    if p.scoop <= 0 and not p.cutout and not p.text:
        walls.append(("y", y0 - 1, x0, x1))
    if p.label == "none":
        walls.append(("y", y1 - p.wall - 1, x0, x1))
    walls.append(("x", x0 - 1, y0, y1))
    walls.append(("x", x1 - p.wall - 1, y0, y1))
    out = []
    for axis, at, lo, hi in walls:
        span = hi - lo - 2 * margin - s
        if span < 0:
            continue
        for r in range(rows):
            shift = du / 2 if (style == "hex" and r % 2) else 0.0
            n = int((span - shift) // du) + 1
            if n < 1:
                continue
            start = (lo + hi - (n - 1) * du) / 2
            for c in range(n):
                one = cell.copy()
                u, z = start + c * du, z_start + r * dz
                if axis == "y":
                    one.translate(V(u, at, z))
                else:
                    one.rotate(V(0, 0, 0), V(0, 0, 1), 90)
                    one.translate(V(at + depth, u, z))
                out.append(one)
    return Part.makeCompound(out) if out else None


def text_solid(text, font, size, depth, flat_xy=False):
    """Schriftzug als Körper, bei x = 0 beginnend.

    Stehend in der XZ-Ebene mit Tiefe entlang +y, oder mit flat_xy liegend
    in der XY-Ebene mit Tiefe entlang +z. None, wenn die Schrift fehlt.
    """
    import os
    if not text or not font or not os.path.isfile(font):
        return None
    try:
        chars = Part.makeWireString(text, os.path.dirname(font) + "/",
                                    os.path.basename(font), size, 0)
    except Exception:  # noqa: BLE001
        return None
    faces = []
    for wires in chars:
        if not wires:
            continue
        try:
            faces += Part.makeFace(wires, "Part::FaceMakerBullseye").Faces
        except Exception:  # noqa: BLE001 - dieses Zeichen auslassen  # nosec B112
            continue
    if not faces:
        return None
    flat = Part.makeCompound(faces)
    bb = flat.BoundBox
    flat.translate(V(-bb.XMin, -bb.YMin, 0))
    if flat_xy:
        return flat.extrude(V(0, 0, depth))
    flat.rotate(V(0, 0, 0), V(1, 0, 0), 90)     # y -> z
    return flat.extrude(V(0, depth, 0))


# Klick-Etiketten nach Cullenect: Etikett 36 x 11 x 1,2 mm je Feld
SOCKET_W, SOCKET_D, SOCKET_DEPTH = 36.3, 11.3, 1.2
SOCKET_BACK = 2.2      # Abstand zur Rückwand, frei vom Stapelrand
SOCKET_TAB = SOCKET_BACK + SOCKET_D + 1.2      # nötige Laschentiefe


def label_sockets(p):
    """Abzugskörper der Etikettenaufnahmen: Tasche mit zwei Halterippen."""
    out = []
    H = p.height
    for la, lb, yb, d in label_spans(p):
        if lb - la < SOCKET_W + 1.6 or d < SOCKET_TAB - 0.01:
            continue                       # Lasche zu klein
        cx = (la + lb) / 2
        xa, xb = cx - SOCKET_W / 2, cx + SOCKET_W / 2
        ya, yb2 = yb - SOCKET_BACK - SOCKET_D, yb - SOCKET_BACK
        zb = H - SOCKET_DEPTH
        cut = box(xa, ya, zb, xb, yb2, H + 0.01)
        ribs = [box(xa + 3, ya - 0.1, zb + 0.2, xb - 3, ya + 0.2, zb + 0.6),
                box(xa + 3, yb2 - 0.2, zb + 0.2, xb - 3, yb2 + 0.1, zb + 0.6)]
        out.append(cut.cut(Part.makeCompound(ribs)))
    return out


def label_spans(p):
    """Lage jeder Etikettenlasche: (x_von, x_bis, y_rückwand, tiefe).

    x-Werte sind die sichtbare Breite im Fach, ohne Überstand in die Wände.
    Reihenfolge: Reihe für Reihe von vorn, darin von links.
    """
    if p.label == "none":
        return []
    xs, ys = compartments(p)
    want = max(p.label_depth, SOCKET_TAB) if p.label_socket else p.label_depth
    d = min(want, min(b - a for a, b in ys) - 1.0)
    if d <= 1.0:
        return []
    out = []
    for _, yb in ys:
        for xa, xb in xs:
            if p.label == "full":
                la, lb = xa, xb
            else:
                lw = min(p.label_width, xb - xa)
                if p.label == "left":
                    la, lb = xa, xa + lw
                elif p.label == "right":
                    la, lb = xb - lw, xb
                else:
                    la = (xa + xb - lw) / 2
                    lb = la + lw
            out.append((la, lb, yb, d))
    return out


def _label_text(p: BinParams):
    """Gravur auf der Oberseite der Etikettenlaschen."""
    texts = [t.strip() for t in p.label_text.split(";")]
    if not any(texts):
        return []
    xs, _ = compartments(p)
    cols = len(xs)
    depth = 0.4
    back = lip_taper(p) + 0.6          # hinten verdeckt der Stapelrand
    out = []
    for k, (la, lb, yb, d) in enumerate(label_spans(p)):
        text = texts[(k % cols) % len(texts)] if len(texts) > 1 else texts[0]
        room_x, room_y = lb - la - 2.0, d - back - 1.0
        if not text or room_x < 3 or room_y < 2:
            continue
        size = min(p.label_text_size, room_y)
        solid = text_solid(text, p.text_font, size, depth + 0.5, True)
        if solid is None:
            continue
        bb = solid.BoundBox
        k_fit = min(room_x / bb.XLength, room_y / bb.YLength, 1.0)
        if k_fit < 1.0:
            solid = text_solid(text, p.text_font, size * k_fit, depth + 0.5,
                               True)
            if solid is None:
                continue
            bb = solid.BoundBox
        solid.translate(V((la + lb - bb.XLength) / 2,
                          yb - back - (room_y + bb.YLength) / 2,
                          p.height - depth))
        out.append(solid)
    return out


def _front_text(p: BinParams):
    """Gravur mittig in der Vorderwand."""
    x0, y0, x1, y1 = p.extent
    depth = min(0.5, p.wall - 0.5) if not p.filled else 0.6
    if depth < 0.2:
        return None
    room_x = x1 - x0 - 2 * BIN_RADIUS - 2
    room_z = p.height - FOOT_HEIGHT - 2
    size = min(p.text_size, room_z)
    if size < 2 or room_x < 4:
        return None
    solid = text_solid(p.text, p.text_font, size, depth + 0.5)
    if solid is None:
        return None
    bb = solid.BoundBox
    if bb.XLength > room_x:                # zu lang: passend verkleinern
        k = room_x / bb.XLength
        solid = text_solid(p.text, p.text_font, size * k, depth + 0.5)
        if solid is None:
            return None
        bb = solid.BoundBox
    solid.translate(V((x0 + x1 - bb.XLength) / 2, y0 - 0.5,
                      FOOT_HEIGHT + (p.height - FOOT_HEIGHT - bb.ZLength) / 2))
    return solid


def make_bin(p: BinParams):
    """Kompletter Bin als Volumenkörper."""
    c, H = CLEARANCE, p.height
    if H < FOOT_HEIGHT + 0.5:
        raise ValueError(tr("Bin ist niedriger als das Fußprofil"))
    rects = p.rects()
    protos, feet = {}, []
    for x, y, wx, wy in p.cells():
        key = (round(wx, 3), round(wy, 3))
        if key not in protos:
            protos[key] = profile_solid(c, c, wx - c, wy - c, FOOT_PROFILE)
        f = protos[key].copy()
        f.translate(V(x, y, 0))
        feet.append(f)
    body = fuse_all([rounded_prism(*r, BIN_RADIUS, FOOT_HEIGHT, H)
                     for r in rects])
    shape = body.fuse(feet)

    cavity = bin_cavity(p)
    if cavity is not None:
        shape = shape.cut(cavity)
        inserts = fuse_all(_bin_inserts(p))
        if inserts is not None:
            shape = shape.fuse(inserts.common(cavity))

    if p.lip:
        ring = fuse_all([rounded_prism(*r, BIN_RADIUS, H, H + LIP_HEIGHT)
                         for r in rects])
        negs = [profile_solid(*r, FOOT_PROFILE, z0=H) for r in rects]
        if p.lip_slide:
            if p.skip:
                raise ValueError(tr("Den Schiebedeckel gibt es nur bei "
                                    "rechteckigen Bins"))
            x0, y0, x1, y1 = rects[0]
            i, k = _lip_inset(p), SLIDE_WALL
            negs = [
                rounded_prism(x0 + i, y0 + i, x1 - i, y1 - i, 0.8,
                              H - 1, H + LIP_HEIGHT + 1),
                # Führung links, rechts und hinten, vorn offen
                rounded_prism(x0 + k, y0 - 5, x1 - k, y1 - k,
                              BIN_RADIUS - k, H + SLIDE_Z,
                              H + SLIDE_Z + SLIDE_GAP),
                box(x0 + k, y0 - 1, H + SLIDE_Z, x1 - k, y0 + i + 0.5,
                    H + LIP_HEIGHT + 1)]
        elif p.lip_slim and not p.filled:
            w = p.wall
            negs += [rounded_prism(
                x0 + w, y0 + w, x1 - w, y1 - w, max(BIN_RADIUS - w, 0.6),
                H - 1, H + LIP_HEIGHT + 1) for x0, y0, x1, y1 in rects]
        ring = ring.cut(Part.makeCompound(negs))
        shape = shape.fuse(ring)

    cuts = []
    pts = p.hole_points()
    if p.magnets:
        cuts += magnet_cutters(pts, p.pitch, p.magnet_style, p.magnet_d,
                               p.magnet_h, p.screw_d if p.screws else 0.0,
                               p.printable_holes)
    if p.screws:
        cuts += cylinders(pts, p.screw_d / 2, -0.01, p.screw_h)
    if p.cutout and cavity is not None:
        for side in p.cutout_sides:
            fc = _wall_cutout(p, side)
            if fc is not None:
                cuts.append(fc)
    if p.text:
        tx = _front_text(p)
        if tx is not None:
            cuts.append(tx)
    if p.label_socket and cavity is not None:
        cuts += label_sockets(p)
    elif p.label_text and cavity is not None:
        cuts += _label_text(p)
    if p.pattern and cavity is not None:
        wp = _wall_pattern(p)
        if wp is not None:
            cuts.append(wp)
    cuts += [s for s in p.extra_cuts if s is not None and not s.isNull()]
    if cuts:
        shape = shape.cut(Part.makeCompound(cuts))
    return refine(shape)


def make_divider(p: BinParams, index=0, play=0.15):
    """Lose Trennwand für den Steckplatz ``index``, in Bin-Koordinaten.

    Sie folgt dem Innenraum, spart also Stützschräge, Schöpfschräge und
    Etikettenlasche aus.
    """
    spots = slot_positions(p)
    cavity = bin_cavity(p)
    if not spots or cavity is None:
        raise ValueError(tr("Der Bin hat keine Steckplätze"))
    xc, ya, yb = spots[max(min(int(index), len(spots) - 1), 0)]
    t = p.divider
    da, db = _slot_insets(p, ya, yb)
    plate = box(xc - t / 2, ya + da + play, p.floor_z, xc + t / 2,
                yb - db - play, p.height - 0.2)
    plate = plate.common(cavity)
    others = fuse_all(_bin_inserts(p, ribs=False))
    if others is not None:
        plate = plate.cut(others)
    solids = sorted(plate.Solids, key=lambda sd: -sd.Volume)
    if not solids:
        raise ValueError(tr("Für die Trennwand bleibt kein Platz"))
    return refine(solids[0])


def hole_grid(p: BinParams, shape, size, depth, count_x, count_y, spacing,
              size_y=0.0):
    """Raster aus Aufnahmelöchern für einen massiven Bin.

    shape: round, square, hex oder rect (size x size_y).
    count 0 = so viele wie hineinpassen.
    """
    x0, y0, x1, y1 = p.extent
    edge = (_lip_inset(p) if p.lip else p.wall) + 1.0
    ax0, ay0, ax1, ay1 = x0 + edge, y0 + edge, x1 - edge, y1 - edge
    size = max(size, 1.0)
    sy_len = max(size_y, 0.8) if shape == "rect" else size
    gap = max(spacing, 0.8)

    def fit(lo, hi, n, length):
        most = max(int((hi - lo - length) // (length + gap)) + 1, 0)
        return most if n <= 0 else min(int(n), most)

    nx = fit(ax0, ax1, count_x, size)
    ny = fit(ay0, ay1, count_y, sy_len)
    if nx < 1 or ny < 1:
        return None
    top = p.height
    z0 = max(top - depth, 1.0)
    step_x, step_y = size + gap, sy_len + gap
    sx = (ax0 + ax1 - (nx - 1) * step_x) / 2
    sy = (ay0 + ay1 - (ny - 1) * step_y) / 2
    out = []
    for i in range(nx):
        for j in range(ny):
            cx, cy = sx + i * step_x, sy + j * step_y
            if shape in ("square", "rect"):
                out.append(box(cx - size / 2, cy - sy_len / 2, z0,
                               cx + size / 2, cy + sy_len / 2, top + 1))
            elif shape == "hex":
                out.append(hex_prism(cx, cy, z0, top + 1, size))
            else:
                out.append(Part.makeCylinder(size / 2, top + 1 - z0,
                                             V(cx, cy, z0)))
    return Part.makeCompound(out)


# Schiebedeckel: Führung im Rand
SLIDE_WALL = 1.35      # Wand außen neben der Führung
SLIDE_Z = 1.2          # Unterkante der Führung über der Bin-Oberkante
SLIDE_GAP = 2.2        # Höhe der Führung
SLIDE_THICK = 2.0      # Stärke des Deckels


def make_slide_lid(nx, ny, pitch=PITCH, play=0.2, grip=True):
    """Schiebedeckel für einen Bin mit Führungsrand, in Bin-Koordinaten
    (Unterkante bei z = 0). Er wird von vorn eingeschoben."""
    c = CLEARANCE
    x0, y0, x1, y1 = c, c, nx * pitch - c, ny * pitch - c
    k = SLIDE_WALL + play
    lid = rounded_prism(x0 + k, y0 - 5, x1 - k, y1 - k,
                        max(BIN_RADIUS - k, 0.6), 0, SLIDE_THICK)
    lid = lid.common(box(x0, y0, -1, x1, y1, SLIDE_THICK + 1))
    if grip:
        # Griffleiste vorn, innerhalb der Öffnung des Rands
        w = min(24.0, x1 - x0 - 12)
        if w > 6:
            cx = (x0 + x1) / 2
            ya = y0 + FOOT_PROFILE[0][0] + 1.5
            lid = lid.fuse(box(cx - w / 2, ya, SLIDE_THICK - 0.1,
                               cx + w / 2, ya + 2.0, SLIDE_THICK + 1.0))
    return refine(lid)


def make_lid(nx, ny, pitch=PITCH, play=0.25, grip_hole=False, grip_d=20.0,
             rects=None):
    """Flacher Deckel, der in den Stapelrand passt (Unterkante bei z = 0).

    nx, ny dürfen halbe Felder enthalten (2.5). rects: Grundfläche eines
    Bins mit ausgelassenen Feldern, siehe BinParams.rects().
    """
    c = CLEARANCE
    x0, y0, x1, y1 = c, c, nx * pitch - c, ny * pitch - c
    full = fuse_all([profile_solid(*r, FOOT_PROFILE, extra=play)
                     for r in (rects or [(x0, y0, x1, y1)])])
    if rects and grip_hole:
        raise ValueError(tr("Ein Griffloch gibt es nur bei rechteckigen "
                            "Deckeln"))
    lid = full.common(box(x0 - 1, y0 - 1, 0, x1 + 1, y1 + 1, LIP_HEIGHT))
    if grip_hole:
        d = min(grip_d, x1 - x0 - 12, y1 - y0 - 12)
        if d > 4:
            lid = lid.cut(Part.makeCylinder(
                d / 2, LIP_HEIGHT + 2, V((x0 + x1) / 2, (y0 + y1) / 2, -1)))
    return refine(lid)


# --- Baseplate -------------------------------------------------------------
@dataclass
class PlateParams:
    nx: int = 4
    ny: int = 4
    pitch: float = PITCH
    slab: float = 0.0              # Bodenplatte unter dem Raster, 0 = offen
    solid_slab: bool = False       # Bodenplatte ohne Materialaussparung
    magnets: bool = False
    magnet_d: float = 6.5
    magnet_h: float = 2.4
    screws: bool = False
    screw_d: float = 3.2
    pad_left: float = 0.0          # massiver Rand zum Auffüllen der Schublade
    pad_right: float = 0.0
    pad_front: float = 0.0
    pad_back: float = 0.0
    magnet_style: str = "plain"    # plain, crush, chamfer
    weighted: bool = False         # Taschen für Gewichte in der Unterseite
    screw_together: bool = False   # waagerechte Löcher zum Verschrauben
    partial_cells: bool = False    # Rand mit angeschnittenen Zellen füllen
    rim_height: float = 0.0        # umlaufender Rand über der Platte
    rim_thickness: float = 2.0

    @property
    def rim(self):
        """Breite des Rands außen um die Platte (0 = kein Rand)."""
        return self.rim_thickness if self.rim_height > 0 else 0.0

    @property
    def outline(self):
        return (-self.pad_left, -self.pad_front,
                self.nx * self.pitch + self.pad_right,
                self.ny * self.pitch + self.pad_back)


def fit_drawer(length, pitch=PITCH, clearance=0.5, align="center"):
    """Rasterzahl und Randbreiten für ein Schubladenmaß.

    Gibt (Einheiten, Rand vorn/links, Rand hinten/rechts) zurück.
    align: center, start (Raster am Anfang) oder end.
    """
    usable = max(length - 2 * clearance, 0.0)
    n = int(usable // pitch)
    rest = usable - n * pitch
    if align == "start":
        return n, 0.0, rest
    if align == "end":
        return n, rest, 0.0
    return n, rest / 2, rest / 2


def make_baseplate(p: PlateParams):
    x0, y0, x1, y1 = p.outline
    slab = max(p.slab, 0.0)
    plate = rounded_prism(x0, y0, x1, y1, PLATE_RADIUS, -slab, PLATE_HEIGHT)
    if p.rim > 0:
        t, top = p.rim, PLATE_HEIGHT + p.rim_height
        ring = rounded_prism(x0 - t, y0 - t, x1 + t, y1 + t, PLATE_RADIUS + t,
                             -slab, top)
        ring = ring.cut(rounded_prism(x0, y0, x1, y1, PLATE_RADIUS,
                                      PLATE_HEIGHT, top + 1))
        plate = ring.fuse(plate)

    cell = profile_solid(0, 0, p.pitch, p.pitch, PLATE_PROFILE)
    # nach oben verlängern, damit der Schnitt die Oberseite sicher öffnet
    cell = cell.fuse(rounded_prism(0, 0, p.pitch, p.pitch, PLATE_RADIUS,
                                   PLATE_HEIGHT, PLATE_HEIGHT + 1))
    if slab <= 0:
        i, r, _ = PLATE_PROFILE[0]
        cell = cell.fuse(rounded_prism(i, i, p.pitch - i, p.pitch - i, r,
                                       -1, 0))
    elif p.weighted:
        m, q = p.pitch / 2, 10.7
        if m - q > 4:
            pocket = [box(m - q, m - q, -slab - 1, m + q, m + q, -slab + 4)]
            for k in range(4):           # Schlitze zum Heraushebeln
                slot = box(m - 4.25, m + q - 0.1, -slab - 1,
                           m + 4.25, m + q + 4.25, -slab + 2)
                slot.rotate(V(m, m, 0), V(0, 0, 1), 90.0 * k)
                pocket.append(slot)
            cell = cell.fuse(pocket)
    elif not p.solid_slab:
        half = p.pitch / 2 - HOLE_OFFSET - max(p.magnet_d, p.screw_d) / 2 - 2
        if half > 2:
            m = p.pitch / 2
            cell = cell.fuse(rounded_prism(m - half, m - half, m + half,
                                           m + half, 2.0, -slab - 1, 0.01))
    cuts = []
    more = [0, 0, 0, 0]
    if p.partial_cells:
        # das Raster läuft in den Rand weiter; die Platte schneidet es ab
        more = [int(math.ceil(v / p.pitch)) if v > 1.0 else 0
                for v in (p.pad_left, p.pad_right, p.pad_front, p.pad_back)]
    for i in range(-more[0], p.nx + more[1]):
        for j in range(-more[2], p.ny + more[3]):
            cpy = cell.copy()
            cpy.translate(V(i * p.pitch, j * p.pitch, 0))
            cuts.append(cpy)
    if slab > 0:
        pts = hole_positions(p.nx, p.ny, p.pitch, False)
        if p.magnets:
            cuts += magnet_cutters(pts, p.pitch, p.magnet_style, p.magnet_d,
                                   min(p.magnet_h, slab - 0.4), flip=True)
        if p.screws:
            cuts += cylinders(pts, p.screw_d / 2, -slab - 1, 0.01)
    if p.screw_together and slab >= 5.0:
        rr, zc, t = 1.675, -slab / 2, p.rim
        for i in range(p.nx):
            x = (i + 0.5) * p.pitch
            cuts.append(Part.makeCylinder(rr, 15 + t, V(x, y0 - t - 1, zc),
                                          V(0, 1, 0)))
            cuts.append(Part.makeCylinder(rr, 15 + t, V(x, y1 + t + 1, zc),
                                          V(0, -1, 0)))
        for j in range(p.ny):
            y = (j + 0.5) * p.pitch
            cuts.append(Part.makeCylinder(rr, 15 + t, V(x0 - t - 1, y, zc),
                                          V(1, 0, 0)))
            cuts.append(Part.makeCylinder(rr, 15 + t, V(x1 + t + 1, y, zc),
                                          V(-1, 0, 0)))
    return refine(plate.cut(Part.makeCompound(cuts)))


def split_counts(n, pitch, bed, pad_lo=0.0, pad_hi=0.0):
    """Teilt n Rasterzellen so auf, dass jedes Stück aufs Druckbett passt.

    Gibt die Zellenzahl je Stück zurück, möglichst gleichmäßig verteilt.
    """
    most = int((bed - max(pad_lo, pad_hi)) // pitch)
    if most < 1:
        raise ValueError(tr("Druckbett ist kleiner als eine Rasterzelle"))
    pieces = max(math.ceil(n / most), 1)
    while True:
        base, extra = divmod(n, pieces)
        counts = [base + (1 if k < extra else 0) for k in range(pieces)]
        ok = all(c <= most for c in counts)
        if ok and (counts[0] * pitch + pad_lo <= bed
                   and counts[-1] * pitch + pad_hi <= bed):
            return counts
        pieces += 1
        if pieces > n:
            return [1] * n


def _dovetail(cx, cy, axis, z0, z1, grow=0.0, neck=5.0, head=8.0,
              length=4.5):
    """Schwalbenschwanz, der von (cx, cy) in +Achsrichtung zeigt."""
    neck, head, length = neck + 2 * grow, head + 2 * grow, length + grow
    pts2 = [(-neck / 2, -grow - 0.01), (neck / 2, -grow - 0.01),
            (head / 2, length), (-head / 2, length)]
    if axis == "x":
        pts = [V(cx + v, cy + u, z0) for u, v in pts2]
    else:
        pts = [V(cx + u, cy + v, z0) for u, v in pts2]
    face = Part.Face(Part.makePolygon(pts + [pts[0]]))
    if face.normalAt(0, 0).z < 0:
        face.reverse()
    return face.extrude(V(0, 0, z1 - z0))


def split_baseplate(p: PlateParams, bed_x, bed_y, gap=0.15,
                    connector="dovetail"):
    """Zerlegt eine Baseplate in druckbare Stücke.

    Gibt eine Liste von (Name, Shape) zurück. Mit Bodenplatte sitzen große
    Schwalbenschwanz-Verbinder im Boden, bei offenen Platten kleine in den
    Stegen an den Rasterkreuzungen.

    connector: dovetail (angeformte Schwalbenschwänze), butterfly (Taschen
    in beiden Stücken und lose Doppelschwalbenschwänze, die von unten
    eingedrückt werden; das letzte Listenelement ist dann ein solcher
    Verbinder, sein Name nennt die Stückzahl) oder none (glatte Kanten).
    Mit ``p.screw_together`` bekommen die Schnittkanten Schraubenlöcher
    statt Verbinder.
    """
    if p.screw_together and max(p.slab, 0.0) >= 5.0:
        connector = "screws"
    whole = make_baseplate(p)
    r = p.rim
    cx = split_counts(p.nx, p.pitch, bed_x, p.pad_left + r, p.pad_right + r)
    cy = split_counts(p.ny, p.pitch, bed_y, p.pad_front + r, p.pad_back + r)
    ox0, oy0, ox1, oy1 = p.outline
    xb = [0]
    for c in cx:
        xb.append(xb[-1] + c)
    yb = [0]
    for c in cy:
        yb.append(yb[-1] + c)
    slab = max(p.slab, 0.0)
    edge = p.rim + 1
    if slab >= 1.5:
        # große Verbinder in der Bodenplatte, mittig an jeder Zellenkante
        zj0, zj1 = -slab, (-0.2 if slab > 2.5 else 0.0)
        dims = {}
        offset = 0.5

        def spots(lo, hi):
            return [k + offset for k in range(lo, hi)]
    else:
        # offene Platte: kleine Verbinder in den Stegen an den Kreuzungen
        zj0, zj1 = 0.0, 2.4
        dims = {"neck": 1.8, "head": 3.0, "length": 3.6}
        gap = min(gap, 0.12)

        def spots(lo, hi):
            return [float(k) for k in range(lo + 1, hi)]
    def key(x, y, axis, grow=0.0, low=None, high=None):
        """Doppelschwalbenschwanz quer über eine Schnittkante."""
        half = _dovetail(x, y, axis, zj0 if low is None else low,
                         zj1 if high is None else high, grow, **dims)
        other = half.mirror(V(x, y, 0), V(1, 0, 0) if axis == "x"
                            else V(0, 1, 0))
        return half.fuse(other)

    out, keys = [], 0
    for a in range(len(cx)):
        for b in range(len(cy)):
            bx0 = ox0 - edge if a == 0 else xb[a] * p.pitch
            bx1 = ox1 + edge if a == len(cx) - 1 else xb[a + 1] * p.pitch
            by0 = oy0 - edge if b == 0 else yb[b] * p.pitch
            by1 = oy1 + edge if b == len(cy) - 1 else yb[b + 1] * p.pitch
            piece = whole.common(box(bx0, by0, -slab - 1, bx1, by1,
                                     PLATE_HEIGHT + p.rim_height + 1))
            tabs, pockets = [], []
            rows = spots(yb[b], yb[b + 1])
            cols = spots(xb[a], xb[a + 1])
            if connector == "butterfly":
                if a < len(cx) - 1:
                    keys += len(rows)
                if b < len(cy) - 1:
                    keys += len(cols)
                for at_x in ([bx0] if a > 0 else []) + (
                        [bx1] if a < len(cx) - 1 else []):
                    pockets += [key(at_x, j * p.pitch, "x", gap, zj0 - 1,
                                    zj1 + 0.2) for j in rows]
                for at_y in ([by0] if b > 0 else []) + (
                        [by1] if b < len(cy) - 1 else []):
                    pockets += [key(i * p.pitch, at_y, "y", gap, zj0 - 1,
                                    zj1 + 0.2) for i in cols]
            elif connector == "screws":
                rr, zc = 1.675, -slab / 2
                for at_x in ([bx0] if a > 0 else []) + (
                        [bx1] if a < len(cx) - 1 else []):
                    pockets += [Part.makeCylinder(
                        rr, 30, V(at_x - 15, (j + 0.5) * p.pitch, zc),
                        V(1, 0, 0)) for j in range(yb[b], yb[b + 1])]
                for at_y in ([by0] if b > 0 else []) + (
                        [by1] if b < len(cy) - 1 else []):
                    pockets += [Part.makeCylinder(
                        rr, 30, V((i + 0.5) * p.pitch, at_y - 15, zc),
                        V(0, 1, 0)) for i in range(xb[a], xb[a + 1])]
            if connector == "dovetail":
                if a < len(cx) - 1:
                    tabs += [_dovetail(bx1, j * p.pitch, "x", zj0, zj1,
                                       **dims) for j in rows]
                if a > 0:
                    pockets += [_dovetail(bx0, j * p.pitch, "x", zj0 - 1,
                                          zj1 + 0.2, gap, **dims)
                                for j in rows]
                if b < len(cy) - 1:
                    tabs += [_dovetail(i * p.pitch, by1, "y", zj0, zj1,
                                       **dims) for i in cols]
                if b > 0:
                    pockets += [_dovetail(i * p.pitch, by0, "y", zj0 - 1,
                                          zj1 + 0.2, gap, **dims)
                                for i in cols]
            if pockets:
                piece = piece.cut(Part.makeCompound(pockets))
            if tabs:
                piece = piece.fuse(tabs)
            name = "%s%d" % (chr(ord("A") + a), b + 1)
            out.append((name, refine(piece)))
    if connector == "butterfly" and keys:
        one = refine(key(0.0, 0.0, "x"))
        one.translate(V(0, 0, -zj0))
        out.append(("Clip_%dx" % keys, one))
    return out
