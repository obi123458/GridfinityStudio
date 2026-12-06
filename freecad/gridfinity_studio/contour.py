# SPDX-License-Identifier: LGPL-2.1-or-later
"""Körper aus nachgezeichneten Konturen (ohne Oberfläche nutzbar).

Aus dem Umriss von oben entsteht ein Prisma. Kommt ein Seitenprofil dazu,
wird das Prisma mit dem quer durchgezogenen Profil verschnitten: So bekommt
der Körper auch seine Form in der Höhe, etwa eine gewölbte Unterseite.
"""

from __future__ import annotations

import math

import FreeCAD as App
import Part
from .i18n import tr

V = App.Vector


def _clean(points):
    pts = [V(float(p[0]), float(p[1]), 0) for p in points]
    out = [pts[0]]
    for p in pts[1:]:
        if p.distanceToPoint(out[-1]) > 0.05:
            out.append(p)
    if len(out) > 2 and out[0].distanceToPoint(out[-1]) < 0.05:
        out.pop()
    if len(out) < 3:
        raise ValueError(tr("Die Kontur braucht mindestens drei Punkte"))
    return out


SHARP_ANGLE = 50.0      # ab dieser Richtungsänderung bleibt eine Ecke eckig


def _span(p0, p1, p2, p3, steps):
    """Punkte von p1 bis kurz vor p2 (zentripetaler Catmull-Rom)."""
    t0 = 0.0
    t1 = t0 + max(p0.distanceToPoint(p1), 1e-9) ** 0.5
    t2 = t1 + max(p1.distanceToPoint(p2), 1e-9) ** 0.5
    t3 = t2 + max(p2.distanceToPoint(p3), 1e-9) ** 0.5
    out = []
    for k in range(steps):
        t = t1 + (t2 - t1) * k / steps
        a1 = p0 * ((t1 - t) / (t1 - t0)) + p1 * ((t - t0) / (t1 - t0))
        a2 = p1 * ((t2 - t) / (t2 - t1)) + p2 * ((t - t1) / (t2 - t1))
        a3 = p2 * ((t3 - t) / (t3 - t2)) + p3 * ((t - t2) / (t3 - t2))
        b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0))
        b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1))
        out.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    return out


def _turn(a, b, c):
    """Richtungsänderung am Punkt b in Grad."""
    u, w = b - a, c - b
    if u.Length < 1e-9 or w.Length < 1e-9:
        return 0.0
    return math.degrees(u.getAngle(w))


LONG_RATIO = 1.6        # so viel länger als ein Nachbar: Kante bleibt gerade
LONG_MIN = 10.0         # ... aber nur ab dieser Länge in mm


def _unit(v):
    return v * (1.0 / v.Length) if v.Length > 1e-9 else v


def _blend(p1, d1, p2, d2, steps):
    """Bogen von p1 nach p2, der bei p1 in Richtung d1 startet und bei p2
    in Richtung d2 ankommt: der Übergang zwischen zwei geraden Kanten."""
    chord = p1.distanceToPoint(p2)
    theta = d1.getAngle(d2)
    if chord < 1e-9 or theta < 1e-3 or theta > math.radians(150):
        return [p1]
    # Tangentenlänge eines Kreisbogens mit diesem Öffnungswinkel
    length = chord * 4 * math.tan(theta / 4) / (2 * math.sin(theta / 2))
    t1, t2 = d1 * length, d2 * length
    out = []
    for k in range(steps):
        t = k / steps
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1
        h10 = t ** 3 - 2 * t ** 2 + t
        h01 = -2 * t ** 3 + 3 * t ** 2
        h11 = t ** 3 - t ** 2
        out.append(p1 * h00 + t1 * h10 + p2 * h01 + t2 * h11)
    return out


def _rounded(points, steps=6):
    """Geschlossene Punktfolge weich nachziehen.

    Die Kurve geht durch jeden Punkt und bleibt dicht am Linienzug:
    - Scharfe Ecken (ab SHARP_ANGLE) bleiben Ecken.
    - Lange Kanten (deutlich länger als eine Nachbarkante) bleiben gerade.
    - Eine kurze Kante zwischen zwei langen wird zum Bogen, der beide lange
      Kanten glatt verbindet: So wird aus acht Punkten ein Rechteck mit
      runden Ecken statt einer ausgebeulten Form.
    - Mehrere Punkte hintereinander ohne Ecke werden als Kurve verbunden.
    """
    n = len(points)
    length = [points[i].distanceToPoint(points[(i + 1) % n])
              for i in range(n)]
    sharp = set(i for i in range(n)
                if _turn(points[i - 1], points[i], points[(i + 1) % n])
                >= SHARP_ANGLE)
    is_long = [False] * n
    for i in range(n):
        near = min(length[i - 1], length[(i + 1) % n])
        is_long[i] = length[i] >= LONG_MIN and length[i] > LONG_RATIO * near
    stops = set(sharp)
    for i in range(n):
        if is_long[i]:
            stops.add(i)
            stops.add((i + 1) % n)
    if not stops:
        out = []
        for i in range(n):
            out += _span(points[i - 1], points[i], points[(i + 1) % n],
                         points[(i + 2) % n], steps)
        return out

    def lead_in(i):
        """Richtung, mit der die Kontur am Punkt i ankommt, wenn dort eine
        lange Kante endet und keine scharfe Ecke sitzt; sonst None."""
        if i in sharp or not is_long[(i - 1) % n]:
            return None
        return _unit(points[i] - points[i - 1])

    def lead_out(i):
        if i in sharp or not is_long[i]:
            return None
        return _unit(points[(i + 1) % n] - points[i])

    order = sorted(stops)
    out = []
    for k, start in enumerate(order):
        end = order[(k + 1) % len(order)]
        count = (end - start) % n or n
        run = [points[(start + j) % n] for j in range(count + 1)]
        d_in, d_out = lead_in(start), lead_out(end)
        if len(run) == 2:
            if is_long[start] or d_in is None or d_out is None:
                out.append(run[0])                  # gerade Kante
            else:
                out += _blend(run[0], d_in, run[1], d_out, steps)
            continue
        # offene Kurve: an langen Kanten tangential anschließen, sonst
        # gerade auslaufen
        first = run[0] - d_in * run[0].distanceToPoint(run[1]) \
            if d_in is not None else run[0] * 2 - run[1]
        last = run[-1] + d_out * run[-1].distanceToPoint(run[-2]) \
            if d_out is not None else run[-1] * 2 - run[-2]
        ext = [first] + run + [last]
        for j in range(1, len(ext) - 2):
            out += _span(ext[j - 1], ext[j], ext[j + 1], ext[j + 2], steps)
    return out


def contour_face(points, smooth=False):
    """Fläche in der XY-Ebene aus einer geschlossenen Punktfolge."""
    clean = _clean(points)
    if smooth and len(clean) >= 4:
        clean = _clean([(p.x, p.y) for p in _rounded(clean)])
    wire = Part.makePolygon(clean + [clean[0]])
    face = Part.Face(wire)
    if face.isNull() or not face.isValid() or face.Area < 1.0:
        raise ValueError(tr("Die Kontur überkreuzt sich oder ist zu klein. "
                         "Bitte die Punkte der Reihe nach rundherum setzen."))
    return face


def contour_solid(points, depth, smooth=False):
    """Prisma über der Kontur, Unterkante bei z = 0."""
    solid = contour_face(points, smooth).extrude(V(0, 0, depth))
    if solid.Volume < 0:
        solid.reverse()
    return solid


def profile_body(outline, profile, along="long", mirror=False,
                 smooth=False, smooth_profile=False):
    """Körper aus Umriss (von oben) und Profil (von der Seite).

    outline: Punkte (x, y) in mm.
    profile: Punkte (u, v) in beliebiger Einheit, v nach oben. Das Profil
      wird so skaliert, dass seine Breite genau zur Ausdehnung des Umrisses
      passt: Ein Lineal braucht das Seitenfoto deshalb nicht.
    along: "long" = das Seitenfoto zeigt die lange Seite des Teils,
      "short" = die kurze.
    mirror: links und rechts des Profils tauschen.
    """
    top = contour_face(outline, smooth)
    bb = top.BoundBox
    x_is_long = bb.XLength >= bb.YLength
    use_x = x_is_long if along == "long" else not x_is_long
    lo, extent = (bb.XMin, bb.XLength) if use_x else (bb.YMin, bb.YLength)

    us = [float(p[0]) for p in profile]
    vs = [float(p[1]) for p in profile]
    width = max(us) - min(us)
    if len(profile) < 3 or width < 1e-6 or max(vs) - min(vs) < 1e-6:
        raise ValueError(tr("Das Seitenprofil braucht mindestens drei Punkte "
                         "mit Breite und Höhe"))
    k = extent / width
    scaled = []
    for u, v in zip(us, vs):
        if mirror:
            u = max(us) + min(us) - u
        scaled.append(((u - min(us)) * k, (v - min(vs)) * k))
    height = max(p[1] for p in scaled)
    side = contour_face(scaled, smooth_profile)     # in XY, wird aufgestellt
    side.rotate(V(0, 0, 0), V(1, 0, 0), 90)         # y -> z, liegt in XZ
    if use_x:
        side.translate(V(lo, bb.YMin - 1, 0))
        slab = side.extrude(V(0, bb.YLength + 2, 0))
    else:
        side.rotate(V(0, 0, 0), V(0, 0, 1), 90)     # x -> y, liegt in YZ
        side.translate(V(bb.XMax + 1, lo, 0))
        slab = side.extrude(V(-(bb.XLength + 2), 0, 0))
    if slab.Volume < 0:
        slab.reverse()
    prism = top.extrude(V(0, 0, height + 1))
    if prism.Volume < 0:
        prism.reverse()
    body = prism.common(slab)
    solids = [s for s in body.Solids if s.Volume > 1e-3]
    if not solids:
        raise ValueError(tr("Umriss und Seitenprofil ergeben keinen Körper"))
    solids.sort(key=lambda s: -s.Volume)
    return solids[0] if len(solids) == 1 else Part.makeCompound(solids)


def body(outline, height, profile=None, along="long", mirror=False,
         smooth=False, smooth_profile=False):
    """Prisma der Höhe ``height`` oder, mit Profil, der Profilkörper."""
    if profile:
        return profile_body(outline, profile, along, mirror, smooth,
                            smooth_profile)
    return contour_solid(outline, height, smooth)
