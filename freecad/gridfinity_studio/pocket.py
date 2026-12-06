# SPDX-License-Identifier: LGPL-2.1-or-later
"""Einlegetasche für beliebige Körper.

Aus einem Körper wird die Tasche berechnet, in die er sich von oben einlegen
lässt: An jeder Höhe gehört alles dazu, was der Körper dort und darunter
belegt. Die Vereinigung der Querschnitte läuft als Rasterbild in numpy,
weil die Flächenverschmelzung des CAD-Kerns bei fast deckungsgleichen
Umrissen sehr langsam wird. Ergebnis ist ein Stapel weniger Prismen, deren
Umrisse nach oben hin jeweils eine Spur weiter werden.
"""

from __future__ import annotations

import math

import FreeCAD as App
import Part

V = App.Vector

MAX_SLABS = 8        # Stufen der Tasche
DRAFT = 0.08         # so viel wird jede Stufe weiter als die darunter (mm)
MAX_CELLS = 420      # Rasterzellen je Achse
SMOOTH_CELLS = 0.75  # so weit darf der geglättete Umriss vom Raster abweichen


def _section_polygons(shape, z):
    """Querschnitt auf Höhe z als Liste von (Außenring, [Lochringe])."""
    try:
        wires = [w for w in shape.slice(V(0, 0, 1), z) if w.isClosed()]
        if not wires:
            return []
        made = Part.makeFace(wires, "Part::FaceMakerBullseye")
    except Exception:  # noqa: BLE001 - dann zählt diese Höhe nicht
        return []
    out = []
    for face in made.Faces:
        if face.Area < 1e-4:
            continue
        outer = [(p.x, p.y) for p in face.OuterWire.discretize(Deflection=0.04)]
        holes = []
        for w in face.Wires:
            if w.isSame(face.OuterWire):
                continue
            holes.append([(p.x, p.y) for p in w.discretize(Deflection=0.04)])
        if len(outer) >= 3:
            out.append((outer, holes))
    return out


def _simplify(points, tol):
    """Douglas-Peucker auf einem geschlossenen Ring."""
    import numpy as np

    pts = np.asarray(points, dtype=float)
    if len(pts) > 1 and np.allclose(pts[0], pts[-1]):
        pts = pts[:-1]
    n = len(pts)
    if n < 4:
        return pts
    # an den beiden entferntesten Punkten auftrennen
    a = 0
    b = int(np.argmax(((pts - pts[0]) ** 2).sum(axis=1)))
    keep = np.zeros(n, dtype=bool)
    keep[[a, b]] = True
    stack = [(a, b), (b, a + n)]
    while stack:
        i, j = stack.pop()
        if j - i < 2:
            continue
        idx = np.arange(i + 1, j) % n
        p0, p1 = pts[i % n], pts[j % n]
        d = p1 - p0
        length = math.hypot(d[0], d[1])
        rel = pts[idx] - p0
        if length < 1e-12:
            dist = np.hypot(rel[:, 0], rel[:, 1])
        else:
            dist = np.abs(rel[:, 0] * d[1] - rel[:, 1] * d[0]) / length
        k = int(np.argmax(dist))
        if dist[k] > tol:
            m = i + 1 + k
            keep[m % n] = True
            stack += [(i, m), (m, j)]
    return pts[keep]


def _faces_from_mask(mask, x0, y0, h, z):
    """Flächen (mit Löchern) aus einem Rasterbild, in der Ebene z."""
    import contourpy
    import numpy as np

    pad = np.pad(mask.astype(float), 1)
    gen = contourpy.contour_generator(z=pad, fill_type="OuterOffset")
    rings_list, offsets_list = gen.filled(0.5, 2.0)
    faces = []
    for rings, offsets in zip(rings_list, offsets_list):
        wires = []
        for k in range(len(offsets) - 1):
            # 0,75 Zellen: glättet die Treppen, die das Raster aus schrägen
            # Kanten macht; die Zugabe unten gleicht das wieder aus
            ring = _simplify(rings[offsets[k]:offsets[k + 1]], SMOOTH_CELLS)
            if len(ring) < 3:
                continue
            pts = [V(x0 + (px - 1) * h, y0 + (py - 1) * h, z)
                   for px, py in ring]
            wires.append(Part.makePolygon(pts + [pts[0]]))
        if not wires:
            continue
        try:
            made = Part.makeFace(wires, "Part::FaceMakerBullseye")
        except Exception:  # noqa: BLE001 - Löcher weglassen, Außenring bleibt
            made = Part.Face(wires[0])
        faces += [f for f in made.Faces if f.Area > 1e-3]
    return faces


def _disk(radius_cells):
    import numpy as np

    r = int(math.ceil(radius_cells))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx * xx + yy * yy) <= radius_cells * radius_cells + 1e-9


def _section_face(shape, z):
    """Querschnitt auf Höhe z als eine Fläche, sonst None."""
    try:
        wires = [w for w in shape.slice(V(0, 0, 1), z) if w.isClosed()]
        if not wires:
            return None
        faces = Part.makeFace(wires, "Part::FaceMakerBullseye").Faces
    except Exception:  # noqa: BLE001
        return None
    return faces[0] if len(faces) == 1 else None


def prism_pocket(shape, z_top, clearance=0.0):
    """Tasche für einen senkrechten Körper mit überall gleichem Querschnitt.

    Solche Körper, etwa eine nachgezeichnete Kontur, brauchen kein Raster:
    Der Querschnitt wird in der Ebene um die Luft vergrößert und hochgezogen.
    Kanten bleiben dabei exakt gerade. Gibt None zurück, wenn der Körper
    kein solches Prisma ist.
    """
    bb = shape.BoundBox
    height = bb.ZLength
    if height < 1e-3 or len(shape.Solids) != 1:
        return None
    faces = [_section_face(shape, bb.ZMin + height * t)
             for t in (0.1, 0.5, 0.9)]
    if any(fc is None for fc in faces):
        return None
    area = faces[1].Area
    if area < 1e-3:
        return None
    for fc in (faces[0], faces[2]):
        if abs(fc.Area - area) > area * 1e-4:
            return None
        d = fc.CenterOfMass - faces[1].CenterOfMass
        if math.hypot(d.x, d.y) > 0.005:
            return None
    if abs(shape.Volume - area * height) > area * height * 2e-3:
        return None
    face = faces[1].copy()
    if clearance > 0:
        try:
            grown = face.makeOffset2D(clearance)
            if (not grown.isNull() and grown.isValid()
                    and grown.Area > face.Area and len(grown.Faces) == 1):
                face = grown.Faces[0]
        except Exception:  # noqa: BLE001 - dann ohne Zugabe  # nosec B110
            pass
    z0 = bb.ZMin - clearance
    if z_top - z0 < 1e-6:
        return []
    face.translate(V(0, 0, z0 - face.BoundBox.ZMin))
    return [face.extrude(V(0, 0, z_top - z0))]


def pocket_from_shape(shape, z_top, clearance=0.0, step=0.5):
    """Prismenstapel der Einlegetasche; leere Liste, wenn nichts zu tun ist."""
    exact = prism_pocket(shape, z_top, clearance)
    if exact is not None:
        return exact
    import numpy as np
    from matplotlib.path import Path
    from scipy import ndimage

    bb = shape.BoundBox
    z_lo, z_hi = bb.ZMin, min(bb.ZMax, z_top)
    if z_hi - z_lo < 1e-3 or bb.XLength < 1e-3 or bb.YLength < 1e-3:
        return []
    margin = clearance + MAX_SLABS * DRAFT + 2.0
    x0, y0 = bb.XMin - margin, bb.YMin - margin
    span = max(bb.XLength, bb.YLength) + 2 * margin
    h = max(0.2, span / MAX_CELLS)
    nx = int(math.ceil((bb.XLength + 2 * margin) / h)) + 1
    ny = int(math.ceil((bb.YLength + 2 * margin) / h)) + 1
    gx = x0 + np.arange(nx) * h
    gy = y0 + np.arange(ny) * h

    def raster(ring, into, value):
        ring = np.asarray(ring)
        i0 = max(int((ring[:, 0].min() - x0) / h) - 1, 0)
        i1 = min(int((ring[:, 0].max() - x0) / h) + 2, nx)
        j0 = max(int((ring[:, 1].min() - y0) / h) - 1, 0)
        j1 = min(int((ring[:, 1].max() - y0) / h) + 2, ny)
        if i1 <= i0 or j1 <= j0:
            return
        xx, yy = np.meshgrid(gx[i0:i1], gy[j0:j1])
        inside = Path(ring).contains_points(
            np.column_stack([xx.ravel(), yy.ravel()])).reshape(xx.shape)
        if value:
            into[j0:j1, i0:i1] |= inside
        else:
            into[j0:j1, i0:i1] &= ~inside

    n = max(int(math.ceil((z_hi - z_lo) / step)), 1)
    dz = (z_hi - z_lo) / n
    total = np.zeros((ny, nx), dtype=bool)
    levels = []          # (Unterkante, Fläche in Zellen, Rasterbild)
    for i in range(n):
        # Querschnitt an der Oberkante der Schicht, ganz oben knapp darunter
        z = z_lo + (i + 1) * dz - (dz * 0.02 if i == n - 1 else 0.0)
        for outer, holes in _section_polygons(shape, z):
            layer = np.zeros((ny, nx), dtype=bool)
            raster(outer, layer, True)
            for hole in holes:
                raster(hole, layer, False)
            total |= layer
        levels.append((z_lo + i * dz, int(total.sum()), total.copy()))
    levels = [lv for lv in levels if lv[1] > 0]
    if not levels:
        return []

    # Stufen dort setzen, wo die belegte Fläche merklich gewachsen ist
    final = levels[-1][1]
    grow_step = max((final - levels[0][1]) / MAX_SLABS, final * 0.004)
    chosen = [0]
    for k in range(1, len(levels)):
        if levels[k][1] - levels[chosen[-1]][1] >= grow_step:
            chosen.append(k)
    chosen = chosen[:MAX_SLABS]

    out = []
    for c, k in enumerate(chosen):
        z0 = levels[k][0] - (clearance if c == 0 else 0.0)
        z1 = levels[chosen[c + 1]][0] if c + 1 < len(chosen) else z_top
        if z1 - z0 < 1e-6:
            continue
        # Die Stufe reicht bis zur nächsten: Sie braucht deren Vorgänger-Bild
        last = (chosen[c + 1] - 1) if c + 1 < len(chosen) else len(levels) - 1
        mask = levels[last][2]
        # Sicherheit gegen Raster und Glättung, Luftzugabe, Zuschlag je Stufe
        mask = ndimage.binary_dilation(
            mask, structure=_disk((clearance + c * DRAFT) / h + 1.0
                                  + SMOOTH_CELLS))
        for face in _faces_from_mask(mask, x0, y0, h, z0):
            out.append(face.extrude(V(0, 0, z1 - z0)))
    return out
