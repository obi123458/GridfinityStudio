# SPDX-License-Identifier: LGPL-2.1-or-later
"""Headless-Test der Geometrie.

Aufruf:
  /Applications/FreeCAD.app/Contents/Resources/bin/python tests/test_geometry.py
"""
import os
import sys

sys.path.append("/Applications/FreeCAD.app/Contents/Resources/lib")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import FreeCAD  # noqa: E402,F401  (muss vor Part geladen sein)
import Part  # noqa: E402
from freecad.gridfinity_studio import geometry as g  # noqa: E402

import time  # noqa: E402  (FreeCADs Start räumt __main__ auf, daher erst hier)

FAILED = []


def check(name, shape, bbox=None, solids=1, vol_max=None, vol_min=None):
    t = []
    if shape.isNull() or not shape.isValid():
        t.append("ungültig")
    n = len(shape.Solids)
    if solids is not None and n != solids:
        t.append("Solids=%d statt %d" % (n, solids))
    bb = shape.BoundBox
    if bbox:
        got = (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)
        for a, b in zip(got, bbox):
            if abs(a - b) > 0.02:
                t.append("BBox %s statt %s" % (
                    tuple(round(v, 2) for v in got), bbox))
                break
    if vol_max is not None and shape.Volume > vol_max:
        t.append("Volumen %.0f > %.0f" % (shape.Volume, vol_max))
    if vol_min is not None and shape.Volume < vol_min:
        t.append("Volumen %.0f < %.0f" % (shape.Volume, vol_min))
    print("%-38s %s  V=%.0f mm³" % (name, "FEHLER: " + "; ".join(t) if t else "ok", shape.Volume))
    if t:
        FAILED.append(name)


def timed(fn, *a, **k):
    t0 = time.time()
    r = fn(*a, **k)
    return r, time.time() - t0


B = g.BinParams
plain = g.make_bin(B(nx=1, ny=1, height_units=3, lip=False))
check("Bin 1x1x3 ohne Rand", plain, (0.25, 0.25, 0, 41.75, 41.75, 21))
lip = g.make_bin(B(nx=1, ny=1, height_units=3))
check("Bin 1x1x3 mit Rand", lip, (0.25, 0.25, 0, 41.75, 41.75, 25.4))
check("Bin 2x1x3", g.make_bin(B()), (0.25, 0.25, 0, 83.75, 41.75, 25.4))
solid = g.make_bin(B(nx=2, ny=2, height_units=4, filled=True))
hollow = g.make_bin(B(nx=2, ny=2, height_units=4))
check("Bin 2x2x4 massiv", solid, vol_min=hollow.Volume * 2)
check("Bin 2x2x4 hohl", hollow)
check("Bin flach 1u", g.make_bin(B(nx=2, ny=2, height_units=1)))
check("Bin flach 2u", g.make_bin(B(nx=1, ny=1, height_units=2)))
comp = g.make_bin(B(nx=3, ny=2, height_units=4, comp_x=3, comp_y=2))
check("Bin 3x2 mit 3x2 Fächern", comp, vol_min=g.make_bin(B(nx=3, ny=2, height_units=4)).Volume + 100)
check("Bin mit Schöpfschräge", g.make_bin(B(nx=2, ny=2, height_units=4, scoop=12, comp_y=2)), vol_min=hollow.Volume + 100)
for lab in ("full", "left", "center", "right"):
    check("Bin Etikett " + lab, g.make_bin(B(nx=2, ny=1, height_units=4, label=lab, comp_x=2)))
mag = g.make_bin(B(nx=2, ny=2, height_units=3, magnets=True, screws=True))
check("Bin Magnete+Schrauben", mag, vol_max=g.make_bin(B(nx=2, ny=2, height_units=3)).Volume - 100)
magc = g.make_bin(B(nx=3, ny=3, height_units=3, magnets=True, holes_corners_only=True))
check("Bin Magnete nur Ecken", magc)
assert len(g.hole_positions(3, 3, 42, True)) == 4, g.hole_positions(3, 3, 42, True)
assert len(g.hole_positions(3, 3, 42, False)) == 36
check("Bin Griffausschnitt", g.make_bin(B(nx=2, ny=1, height_units=4, cutout=True)), vol_max=g.make_bin(B(nx=2, ny=1, height_units=4)).Volume - 20)
pat, dt = timed(g.make_bin, B(nx=2, ny=2, height_units=6, pattern=True))
check("Bin Wabenmuster (%.1fs)" % dt, pat, vol_max=g.make_bin(B(nx=2, ny=2, height_units=6)).Volume - 500)
everything, dt = timed(g.make_bin, B(nx=3, ny=2, height_units=6, comp_x=3, comp_y=2, scoop=10, label="full", magnets=True, screws=True, pattern=True))
check("Bin alles zusammen (%.1fs)" % dt, everything)
big, dt = timed(g.make_bin, B(nx=6, ny=5, height_units=6, comp_x=4, comp_y=3, magnets=True))
check("Bin 6x5 groß (%.1fs)" % dt, big, (0.25, 0.25, 0, 251.75, 209.75, 46.4))
check("Bin halbes Raster 21mm", g.make_bin(B(nx=2, ny=2, height_units=3, pitch=21)), (0.25, 0.25, 0, 41.75, 41.75, 25.4))

# --- Etappe 2: Randstil, eigene Teilung, Steckschlitze, Muster, Text
slim = g.make_bin(B(nx=2, ny=2, height_units=4, lip_slim=True))
check("Bin schmaler Rand", slim, (0.25, 0.25, 0, 83.75, 83.75, 32.4), vol_max=hollow.Volume - 500)
up = g.make_bin(B(nx=2, ny=2, height_units=2)); up.translate(g.V(0, 0, 28))
assert up.common(slim).Volume < 0.5
r = g._compartment_ranges(0, 100, 3, 2)
assert [round(a, 2) for a, _ in r] == [0, 34.33, 67.67], r
r = g._compartment_ranges(0, 100, 1, 2, [0.25, 0.6])
assert [(round(a, 1), round(b, 1)) for a, b in r] == [(0, 24), (26, 59), (61, 100)], r
custom = g.make_bin(B(nx=3, ny=2, height_units=4, split_x=[0.2, 0.7], split_y=[0.35]))
check("Bin eigene Teilung", custom, vol_min=g.make_bin(B(nx=3, ny=2, height_units=4)).Volume + 500)
ps = B(nx=3, ny=2, height_units=4, comp_x=3, comp_y=2, slots=True, scoop=10, label="full")
slotted = g.make_bin(ps)
check("Bin Steckschlitze", slotted)
assert len(g.slot_positions(ps)) == 4
for k in range(4):
    dv = g.make_divider(ps, k)
    check("  Trennwand %d" % k, dv, vol_min=500)
    ov = dv.common(slotted).Volume
    assert ov < 0.5, ("Trennwand kollidiert", k, ov)
    lift = dv.copy(); lift.translate(g.V(0, 0, 12))
    assert lift.common(slotted).Volume < 0.5, "Trennwand lässt sich nicht herausziehen"
for st in ("hex", "grid", "slots"):
    sh, dt = timed(g.make_bin, B(nx=2, ny=2, height_units=6, pattern=True, pattern_style=st))
    check("Bin Muster %s (%.1fs)" % (st, dt), sh, vol_max=g.make_bin(B(nx=2, ny=2, height_units=6)).Volume - 300)
from freecad.gridfinity_studio.features import DEFAULT_FONT as FONT  # noqa: E402  (Arial je nach System)
plainb = g.make_bin(B(nx=2, ny=1, height_units=4))
tb = g.make_bin(B(nx=2, ny=1, height_units=4, text="M3 x 10", text_font=FONT))
check("Bin Textgravur", tb, vol_max=plainb.Volume - 3, vol_min=plainb.Volume - 80)
tl = g.make_bin(B(nx=1, ny=1, height_units=3, text="Sehr langer Text 123", text_font=FONT))
check("Bin Text zu lang (verkleinert)", tl)
check("Bin Text ohne Schrift", g.make_bin(B(nx=1, ny=1, height_units=3, text="x", text_font="/gibt/es/nicht.ttf")))

# --- Etappe 3: Etikettentext
lb0 = g.make_bin(B(nx=3, ny=1, height_units=4, comp_x=3, label="full"))
lbt = g.make_bin(B(nx=3, ny=1, height_units=4, comp_x=3, label="full", label_text="M3;M4;M5", text_font=FONT))
check("Bin Etikettentext je Fach", lbt, vol_max=lb0.Volume - 3, vol_min=lb0.Volume - 60)
assert len(g.label_spans(B(nx=3, ny=2, comp_x=3, comp_y=2, label="center"))) == 6
one = g.make_bin(B(nx=1, ny=1, height_units=3, label="full", label_text="Schrauben M10x100", text_font=FONT))
check("Bin Etikettentext zu lang", one, vol_max=g.make_bin(B(nx=1, ny=1, height_units=3, label="full")).Volume - 0.3)
check("Bin Etikettentext ohne Lasche", g.make_bin(B(nx=1, ny=1, height_units=3, label_text="x", text_font=FONT)))
# Gravur darf die Lasche nicht durchstoßen: von unten bleibt sie geschlossen
probe = g.box(5, 28, 21 - 0.75, 120, 39, 21 - 0.45)
assert abs(lbt.common(probe).Volume - lb0.common(probe).Volume) < 0.01, "Gravur geht durch die Lasche"

bp = B(nx=2, ny=2, height_units=4, filled=True)
bp.extra_cuts = [g.hole_grid(bp, "round", 10, 15, 0, 0, 2)]
check("Lochbin rund", g.make_bin(bp), vol_max=solid.Volume - 1000)
for shp in ("square", "hex"):
    bp.extra_cuts = [g.hole_grid(bp, shp, 8, 12, 3, 2, 3)]
    check("Lochbin " + shp, g.make_bin(bp), vol_max=solid.Volume - 500)
rc = g.hole_grid(bp, "rect", 24.6, 16, 0, 0, 2.4, 2.6)
bp.extra_cuts = [rc]
check("Lochbin Rechteck (SD)", g.make_bin(bp), vol_max=solid.Volume - 2000)
assert len(rc.Solids) == 2 * 15, len(rc.Solids)
bp.extra_cuts = [Part.makeSphere(15, g.V(42, 42, 28))]
check("Ausschnitt-Bin (Kugel)", g.make_bin(bp), vol_max=solid.Volume - 3000)

lid = g.make_lid(2, 2)
check("Deckel 2x2", lid, (0.85, 0.85, 0, 83.15, 83.15, 4.4))
check("Deckel mit Griffloch", g.make_lid(2, 1, grip_hole=True), vol_max=g.make_lid(2, 1).Volume - 100)
# Deckel passt in den Rand: keine Durchdringung
l2 = lid.copy(); l2.translate(g.V(0, 0, 28))
ov = l2.common(hollow).Volume
print("Deckel/Rand Überschneidung: %.3f mm³" % ov); assert ov < 0.5, ov
# Bin stapelt auf Bin: Fuß im Rand
up = g.make_bin(B(nx=2, ny=2, height_units=2)); up.translate(g.V(0, 0, 28))
ov = up.common(hollow).Volume
print("Bin/Bin Überschneidung: %.3f mm³" % ov); assert ov < 0.5, ov

P = g.PlateParams
plate = g.make_baseplate(P(nx=3, ny=2))
check("Baseplate 3x2 offen", plate, (0, 0, 0, 126, 84, 4.65))
ov = plate.common(g.make_bin(B(nx=3, ny=2, height_units=3))).Volume
print("Bin/Baseplate Überschneidung: %.3f mm³" % ov); assert ov < 0.5, ov
check("Baseplate Magnete", g.make_baseplate(P(nx=3, ny=2, slab=4, magnets=True)), (0, 0, -4, 126, 84, 4.65))
check("Baseplate Magnete+Schrauben", g.make_baseplate(P(nx=2, ny=2, slab=5, magnets=True, screws=True)))
check("Baseplate massiv", g.make_baseplate(P(nx=2, ny=2, slab=3, solid_slab=True)))
assert g.fit_drawer(300) == (7, 2.5, 2.5), g.fit_drawer(300)
assert g.fit_drawer(300, align="start") == (7, 0.0, 5.0)
check("Baseplate mit Rand", g.make_baseplate(P(nx=7, ny=4, pad_left=2.5, pad_right=2.5, pad_back=11)), (-2.5, 0, 0, 296.5, 179, 4.65))
big, dt = timed(g.make_baseplate, P(nx=10, ny=8, slab=4, magnets=True))
check("Baseplate 10x8 (%.1fs)" % dt, big)

rimmed = g.make_baseplate(P(nx=3, ny=2, rim_height=6, rim_thickness=2))
check("Baseplate mit Rand außen", rimmed, (-2, -2, 0, 128, 86, 10.65), vol_min=plate.Volume + 2000)
assert rimmed.common(g.make_bin(B(nx=3, ny=2, height_units=3))).Volume < 0.5
# offene Platte: Verbinder an den Kreuzungen ragen über die Schnittlinie
op = g.split_baseplate(P(nx=6, ny=6), 180, 180)
a1 = dict(op)["A1"]
assert abs(a1.BoundBox.XMax - (3 * 42 + 3.6)) < 0.05 and abs(a1.BoundBox.YMax - (3 * 42 + 3.6)) < 0.05, a1.BoundBox
b2 = dict(op)["B2"]
assert abs(b2.BoundBox.XMin - 126) < 0.01, b2.BoundBox
print("ok  offene Platte: Verbinder an %d Stücken" % len(op))
rp = g.split_baseplate(P(nx=6, ny=3, rim_height=5), 180, 180)
assert len(rp) == 2 and all(sh.isValid() for _, sh in rp)
assert g.split_counts(10, 42, 220) == [5, 5], g.split_counts(10, 42, 220)
assert g.split_counts(7, 42, 256) == [4, 3]
assert g.split_counts(4, 42, 256) == [4]
for label, pp in (("offen", P(nx=7, ny=6, pad_left=3, pad_right=3)), ("mit Boden", P(nx=7, ny=6, slab=4, magnets=True))):
    whole = g.make_baseplate(pp)
    pieces, dt = timed(g.split_baseplate, pp, 180, 180)
    tot = 0
    for nm, s in pieces:
        check("  Stück %s %s" % (nm, label), s)
        assert s.BoundBox.XLength <= 180 + 5 and s.BoundBox.YLength <= 180 + 5, (nm, s.BoundBox)
        tot += s.Volume
    print("Zerlegen %s: %d Stücke in %.1fs, Volumen %.0f von %.0f" % (label, len(pieces), dt, tot, whole.Volume))
    assert len(pieces) == 4 and abs(tot - whole.Volume) < whole.Volume * 0.01
    # Stücke dürfen sich nicht durchdringen
    for i in range(len(pieces)):
        for j in range(i + 1, len(pieces)):
            ov = pieces[i][1].common(pieces[j][1]).Volume
            assert ov < 0.5, (pieces[i][0], pieces[j][0], ov)

# --- v0.13: Lochformen, Sparboden, Griffausschnitte, neue Platten -----------
ref = g.make_bin(B(magnets=True)).Volume
for st, lo, hi in (("crush", 20, 60), ("chamfer", -90, -30), ("side", -120, -40)):
    sh = g.make_bin(B(magnets=True, magnet_style=st))
    check("Magnetloch %s" % st, sh, vol_min=ref + lo, vol_max=ref + hi)
ms = g.make_bin(B(magnets=True, screws=True)).Volume
check("Magnet+Schraube druckbar", g.make_bin(B(magnets=True, screws=True, printable_holes=True)), vol_min=ms - 40, vol_max=ms - 5)
full = g.make_bin(B(ny=2, height_units=4)).Volume
check("Sparboden", g.make_bin(B(ny=2, height_units=4, efficient=True)), vol_max=full * 0.5)
check("Sparboden mit Löchern", g.make_bin(B(ny=2, height_units=4, efficient=True, magnets=True, screws=True, magnet_style="side")), vol_max=full * 0.6)
check("Sparboden mit Fächern", g.make_bin(B(nx=3, ny=2, height_units=4, efficient=True, comp_x=3, comp_y=2, scoop=10, label="full")))
check("Sparboden mit Steckschlitzen", g.make_bin(B(nx=3, efficient=True, comp_x=3, slots=True)))
none = g.make_bin(B(nx=2, ny=2)).Volume
front = none - g.make_bin(B(nx=2, ny=2, cutout=True)).Volume
for sides in (("back",), ("left",), ("right",), ("front", "back", "left", "right")):
    sh = g.make_bin(B(nx=2, ny=2, cutout=True, cutout_sides=sides))
    check("Griffausschnitt %s" % "+".join(sides), sh)
    assert abs((none - sh.Volume) / len(sides) - front) < 1, sides
pm = g.make_baseplate(P(nx=2, ny=2, slab=4, magnets=True)).Volume
check("Platte Quetschrippen", g.make_baseplate(P(nx=2, ny=2, slab=4, magnets=True, magnet_style="crush")), vol_min=pm + 30)
check("Platte Fase", g.make_baseplate(P(nx=2, ny=2, slab=4, magnets=True, magnet_style="chamfer")), vol_max=pm - 30)
sol = g.make_baseplate(P(nx=2, ny=2, slab=6.4, solid_slab=True)).Volume
wp = g.make_baseplate(P(nx=2, ny=2, slab=6.4, weighted=True))
check("Platte für Gewichte", wp)
assert abs(sol - wp.Volume - 4 * (21.4 * 21.4 * 4 + 4 * 8.5 * 4.25 * 2)) < 5, sol - wp.Volume
st = g.make_baseplate(P(nx=2, ny=2, slab=6.75, solid_slab=True, screw_together=True))
check("Platte verschraubbar", st, bbox=(0, 0, -6.75, 84, 84, 4.65))
padded = P(nx=2, ny=2, pad_left=15, pad_right=30, pad_back=50)
pv = g.make_baseplate(padded).Volume
padded.partial_cells = True
check("Platte mit angeschnittenem Rand", g.make_baseplate(padded), bbox=(-15, 0, 0, 114, 134, 4.65), vol_max=pv * 0.5)
check("Langloch", g.stadium_prism((10, 5), (0.5, 0.866), 40, 20, 0, 5), vol_min=3560, vol_max=3580)

# --- v0.14: halbe Felder, ausgelassene Felder -------------------------------
check("Bin 2,5 x 1,5", g.make_bin(B(nx=2, ny=1, half_x=True, half_y=True)), (0.25, 0.25, 0, 104.75, 62.75, 25.4))
check("Bin 1,5 mit Löchern und Sparboden", g.make_bin(B(nx=1, ny=1, half_x=True, magnets=True, efficient=True)))
corner = ((1, 1), (2, 1), (1, 2), (2, 2))
lsh = g.make_bin(B(nx=3, ny=3, skip=corner))
both = g.make_bin(B(nx=3, ny=1)).Volume + g.make_bin(B(nx=1, ny=2)).Volume
check("L-Bin", lsh, (0.25, 0.25, 0, 125.75, 125.75, 25.4), vol_min=both * 0.95, vol_max=both)
# in die Ecke des L passt ein 2x2-Bin, ohne ihn zu berühren
inner = g.make_bin(B(nx=2, ny=2))
inner.translate(g.V(42, 42, 0))
assert lsh.common(inner).Volume < 1e-6 and lsh.distToShape(inner)[0] > 0.45
for nm, pp in (("L massiv", B(nx=3, ny=3, filled=True, skip=corner)),
               ("L schmaler Rand", B(nx=3, ny=3, lip_slim=True, skip=((2, 2),))),
               ("L ohne Rand", B(nx=3, ny=3, lip=False, skip=((2, 2),))),
               ("U-Bin", B(nx=3, ny=2, skip=((1, 1),))),
               ("T-Bin", B(nx=3, ny=2, skip=((0, 1), (2, 1)))),
               ("Plus-Bin", B(nx=3, ny=3, skip=((0, 0), (2, 0), (0, 2), (2, 2)))),
               ("Ring-Bin", B(nx=3, ny=3, skip=((1, 1),))),
               ("L mit halbem Feld", B(nx=2, ny=2, half_x=True, skip=((2, 1), (1, 1)))),
               ("L mit allen Extras", B(nx=3, ny=3, height_units=4, skip=((2, 2), (2, 1)), comp_x=3, comp_y=2, scoop=8, label="full", magnets=True, screws=True, efficient=True, pattern=True))):
    check(nm, g.make_bin(pp))
for bad in (((1, 0),), ((0, 0), (1, 0), (2, 0))):
    try:
        g.make_bin(B(nx=3, ny=1, skip=bad))
        FAILED.append("skip %s hätte abgelehnt werden müssen" % (bad,))
    except ValueError:
        pass
lp = B(nx=3, ny=3, skip=corner)
ll = g.make_lid(3, 3, rects=lp.rects())
check("L-Deckel", ll)
ll.translate(g.V(0, 0, lp.height))
assert ll.common(lsh).Volume < 0.5, ll.common(lsh).Volume
check("Deckel 2,5 x 1", g.make_lid(2.5, 1))

# --- v0.15: Klick-Etiketten, Schiebedeckel, Verbinderarten ------------------
sp = B(label="full", label_socket=True)
check("Klick-Etikett", g.make_bin(sp))
assert len(g.label_sockets(sp)) == 1
assert len(g.label_sockets(B(nx=3, comp_x=3, label="full", label_socket=True))) == 3
assert len(g.label_sockets(B(nx=2, comp_x=3, label="full", label_socket=True))) == 0   # zu schmal
la, lb, yb, d = g.label_spans(sp)[0]
lab = g.box((la + lb) / 2 - 18, yb - 2.2 - 11.3 + 0.25, sp.height - 1.2, (la + lb) / 2 + 18, yb - 2.2 - 0.25, sp.height + 10)
assert g.make_bin(sp).common(lab).Volume < 0.01      # Etikett ist von oben einlegbar
sb = g.make_bin(B(nx=2, ny=2, lip_slide=True))
check("Bin für Schiebedeckel", sb, (0.25, 0.25, 0, 83.75, 83.75, 25.4))
sl = g.make_slide_lid(2, 2)
check("Schiebedeckel", sl)
for dy in (0, -20, -60):                              # lässt sich nach vorn herausziehen
    moved = sl.copy()
    moved.translate(g.V(0, dy, 21 + g.SLIDE_Z + 0.1))
    assert sb.common(moved).Volume < 0.01, dy
moved = sl.copy()
moved.translate(g.V(0, 0, 21 + g.SLIDE_Z + 0.1 + 3))
assert sb.common(moved).Volume > 10                   # aber nicht nach oben abheben
for conn in ("butterfly", "none"):
    for pp in (P(nx=6, ny=3), P(nx=6, ny=3, slab=4, magnets=True)):
        pcs = g.split_baseplate(pp, 180, 180, connector=conn)
        assert all(sh.isValid() and len(sh.Solids) == 1 for _, sh in pcs), conn
        assert len(pcs) == (3 if conn == "butterfly" else 2), (conn, len(pcs))
        assert abs(pcs[0][1].Volume - pcs[1][1].Volume) < 1      # beide Stücke gleich
    print("ok  Zerlegen mit Verbinder %s" % conn)
stp = P(nx=6, ny=3, slab=6.75, solid_slab=True, screw_together=True)
pcs = g.split_baseplate(stp, 180, 180)
lost = g.make_baseplate(stp).Volume - sum(sh.Volume for _, sh in pcs)
assert len(pcs) == 2 and 700 < lost < 900, lost        # 3 Löcher quer über die Schnittkante
print("ok  Zerlegen mit Schraubenlöchern")

print("\nFEHLGESCHLAGEN: %s" % FAILED if FAILED else "\nAlle Geometrietests bestanden")
sys.exit(1 if FAILED else 0)
