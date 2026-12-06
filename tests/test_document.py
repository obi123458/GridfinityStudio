# SPDX-License-Identifier: LGPL-2.1-or-later
"""Headless-Test der Dokumentobjekte und Werkzeuge.

Aufruf:
  /Applications/FreeCAD.app/Contents/Resources/bin/python tests/test_document.py
"""
import os
import sys

sys.path.append("/Applications/FreeCAD.app/Contents/Resources/lib")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import FreeCAD as App  # noqa: E402
import Part  # noqa: E402
from freecad.gridfinity_studio import features as f, tools  # noqa: E402
from freecad.gridfinity_studio import i18n  # noqa: E402

i18n.set_language(os.environ.get("GFS_LANG", "de"))

import tempfile  # noqa: E402

doc = App.newDocument("Test")


def ok(obj, what=""):
    assert not obj.Shape.isNull() and obj.Shape.isValid(), obj.Label
    assert len(obj.Shape.Solids) == 1, (obj.Label, len(obj.Shape.Solids))
    assert "Invalid" not in obj.State and "Error" not in str(obj.State), obj.State
    print("ok  %-16s %s V=%.0f" % (obj.Label, what, obj.Shape.Volume))


b = f.create("Bin", doc)
ok(b, "Standard")
v0 = b.Shape.Volume
for key, val in [("UnitsX", 3), ("UnitsY", 2), ("HeightUnits", 5.0),
                 ("CompartmentsX", 3), ("CompartmentsY", 2),
                 ("ScoopRadius", 10.0), ("LabelTab", "Full width"),
                 ("LabelTab", "Center"), ("Magnets", True), ("Screws", True),
                 ("HolesCornersOnly", True), ("FrontCutout", True),
                 ("WallPattern", True), ("StackingLip", False),
                 ("WallThickness", 2.0), ("Filled", True), ("Filled", False),
                 ("GridSize", 21.0), ("GridSize", 42.0)]:
    setattr(b, key, val)
    doc.recompute()
    ok(b, "%s=%s" % (key, val))
assert b.Shape.Volume != v0

# --- Etappe 2
for key, val in [("LipStyle", "Slim"), ("StackingLip", True), ("PatternStyle", "Grid"),
                 ("PatternStyle", "Slots"), ("WallPattern", False),
                 ("CustomSplitX", [20.0, 70.0]), ("CustomSplitY", [40.0]),
                 ("Text", "M4"), ("TextSize", 6.0), ("Text", ""), ("LipStyle", "Normal")]:
    setattr(b, key, val)
    doc.recompute()
    ok(b, "%s=%s" % (key, val))
sb = f.create("Bin", doc, UnitsX=3, UnitsY=2, HeightUnits=4.0, CompartmentsX=3,
              CompartmentsY=2, ScoopRadius=8.0, LabelTab="Full width")
fixed_v = sb.Shape.Volume
divs = tools.make_dividers(sb)
doc.recompute()
assert sb.DividerSlots and len(divs) == 4, len(divs)
assert tools.make_dividers(sb) == [], "Trennwände dürfen nicht doppelt entstehen"
for d in divs:
    ok(d, "Steckplatz %d" % d.Slot)
    assert d.Shape.common(sb.Shape).Volume < 0.5
sb.Placement.Base = App.Vector(-200, 50, 0)
doc.recompute()
for d in divs:
    assert d.Placement.Base.isEqual(sb.Placement.Base, 1e-6), "Trennwand wandert nicht mit"
    assert d.Shape.common(sb.Shape).Volume < 0.5
sb.HeightUnits = 6.0
doc.recompute()
assert all(abs(d.Shape.BoundBox.ZMax - (42 - 0.2)) < 0.01 for d in divs), [d.Shape.BoundBox.ZMax for d in divs]
print("ok  Trennwände folgen Lage und Höhe des Bins")

h = f.create("HoleBin", doc)
ok(h)
for key, val in [("HoleShape", "Hexagon"), ("HoleShape", "Square"),
                 ("HoleSize", 6.0), ("HolesX", 2), ("HoleDepth", 30.0)]:
    setattr(h, key, val)
    doc.recompute()
    ok(h, "%s=%s" % (key, val))

# Ausschnitt-Bin: ein "Werkzeug" aus Zylinder + Quader, schräg im Raum
tool = doc.addObject("Part::Feature", "Werkzeug")
tool.Shape = Part.makeCylinder(8, 60, App.Vector(12, 21, 20), App.Vector(1, 0, 0)).fuse(
    Part.makeBox(20, 14, 10, App.Vector(30, 14, 15)))
c = f.create("CutoutBin", doc, UnitsX=2, UnitsY=1, HeightUnits=5.0)
solid_v = c.Shape.Volume
c.Tools = [tool]
doc.recompute()
ok(c, "mit Werkzeug")
assert c.Shape.Volume < solid_v - tool.Shape.Volume * 0.9, (c.Shape.Volume, solid_v, tool.Shape.Volume)
# nach oben offen: über dem Werkzeug darf kein Material stehen
probe = Part.makeBox(4, 4, 30, App.Vector(40, 19, 26))
assert c.Shape.common(probe).Volume < 0.01, c.Shape.common(probe).Volume
c.OpenToTop = False
doc.recompute()
ok(c, "geschlossen")
assert c.Shape.common(probe).Volume > 1
# Werkzeug bewegen -> Bin rechnet neu
v1 = c.Shape.Volume
tool.Placement.Base = App.Vector(0, 0, 4)
doc.recompute()
ok(c, "Werkzeug verschoben")
c.Placement.Base = App.Vector(100, 0, 0)
doc.recompute()
assert abs(c.Shape.Volume - solid_v) < 1, "Werkzeug außerhalb: Bin muss wieder voll sein"
c.Placement.Base = App.Vector(0, 0, 0)
doc.recompute()

lid = f.create("Lid", doc, GripHole=True)
ok(lid)

p = f.create("Baseplate", doc)
ok(p, "4x4 offen")
for style in f.PLATE_STYLES:
    p.Style = style
    doc.recompute()
    ok(p, style)
p.DrawerWidth = 300.0
p.DrawerDepth = 410.0
doc.recompute()
ok(p, "Schublade 300x410")
assert (p.UnitsX, p.UnitsY) == (7, 9), (p.UnitsX, p.UnitsY)
bb = p.Shape.BoundBox
assert abs(bb.XLength - 299) < 0.05 and abs(bb.YLength - 409) < 0.05, (bb.XLength, bb.YLength)
p.AlignX = "Left"
p.FillPadding = False
doc.recompute()
assert abs(p.Shape.BoundBox.XLength - 294) < 0.05
p.FillPadding = True
p.Style = "Magnets"
doc.recompute()

p.RimHeight = 5.0
doc.recompute()
ok(p, "mit Rand außen")
assert abs(p.Shape.BoundBox.ZMax - 9.65) < 0.01 and abs(p.Shape.BoundBox.XLength - 303) < 0.05
p.RimHeight = 0.0
doc.recompute()
pieces = tools.split_plate(p)
print("Zerlegt in", len(pieces), "Stücke:", [o.Label for o in pieces])
assert len(pieces) == 4, len(pieces)
for o in pieces:
    assert o.Shape.isValid() and o.Shape.BoundBox.XLength <= 256 and o.Shape.BoundBox.YLength <= 256
small = f.create("Baseplate", doc, UnitsX=3, UnitsY=3)
assert tools.split_plate(small) == []

# Anordnen auf einer Platte
plate = f.create("Baseplate", doc, UnitsX=4, UnitsY=3)
plate.Placement.Base = App.Vector(500, 0, 0)
bins = [f.create("Bin", doc, UnitsX=x, UnitsY=y) for x, y in ((2, 2), (2, 1), (1, 1), (1, 1), (2, 1), (1, 2))]
left = tools.arrange(bins, plate)
assert not left, left
total = None
for o in bins:
    assert o.Placement.Base.x >= 500 - 1e-6
    sh = o.Shape  # Shape enthält die Platzierung
    assert sh.BoundBox.XMax <= 500 + 4 * 42 + 0.01 and sh.BoundBox.YMax <= 3 * 42 + 0.01, o.Label
for i in range(len(bins)):
    for j in range(i + 1, len(bins)):
        assert bins[i].Shape.common(bins[j].Shape).Volume < 0.01
    assert bins[i].Shape.common(plate.Shape).Volume < 0.5
print("ok  Anordnen: 6 Bins auf 4x3 ohne Überschneidung")
extra = f.create("Bin", doc, UnitsX=4, UnitsY=3)
assert tools.arrange(bins + [extra], plate) != []
doc.removeObject(extra.Name)

# --- freie Felder beim Erzeugen
fd = App.newDocument("Frei")


def spot(o):
    b = o.Placement.Base
    return (round(b.x / 42, 3), round(b.y / 42, 3))


def no_clash(objs):
    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            assert objs[i].Shape.common(objs[j].Shape).Volume < 0.01, (objs[i].Label, objs[j].Label)


made = []
for x, y in ((2, 1), (1, 1), (2, 2), (1, 1)):
    o = f.create("Bin", fd, UnitsX=x, UnitsY=y)
    assert tools.place_free(o) is None
    made.append(o)
print("ok  ohne Baseplate:", [spot(o) for o in made])
assert len({spot(o) for o in made}) == 4
no_clash(made)
pl = f.create("Baseplate", fd, UnitsX=3, UnitsY=2)
tools.place_plate_beside(pl)
assert pl.Shape.BoundBox.XMin > max(o.Shape.BoundBox.XMax for o in made), "Baseplate liegt auf den Bins"
on = []
for x, y in ((2, 1), (1, 1), (1, 1), (2, 1)):
    o = f.create("HoleBin", fd, UnitsX=x, UnitsY=y)
    assert tools.place_free(o) is pl, "erwartet auf der Baseplate"
    on.append(o)
ox = pl.Placement.Base.x
print("ok  auf Baseplate:", [(round((o.Placement.Base.x - ox) / 42, 2), round(o.Placement.Base.y / 42, 2)) for o in on])
no_clash(on + made)
for o in on:
    assert tools._inside_plate(o, pl), o.Label
    assert o.Shape.common(pl.Shape).Volume < 0.5
over = f.create("Bin", fd)
assert tools.place_free(over) is None, "Platte ist voll, Bin muss daneben landen"
no_clash(on + made + [over])
assert not tools._plate_under(over)
# zweite Platte bevorzugt, wenn ausgewählt
pl2 = f.create("Baseplate", fd, UnitsX=2, UnitsY=2)
tools.place_plate_beside(pl2)
assert pl2.Shape.common(pl.Shape).Volume < 0.01
want = f.create("Bin", fd, UnitsX=1, UnitsY=1)
assert tools.place_free(want, prefer=pl2) is pl2 and tools._inside_plate(want, pl2)
# wachsendes Teil weicht aus, ein freies bleibt stehen
before = spot(want)
tools.place_free(want, keep_if_free=True)
assert spot(want) == before
want.UnitsX = 2
fd.recompute()
nb = f.create("Bin", fd, UnitsX=1, UnitsY=1)
tools.place_free(nb, prefer=pl2)
nb.UnitsX = 2
nb.UnitsY = 2
fd.recompute()
tools.place_free(nb, keep_if_free=True)
no_clash([want, nb] + on + made + [over])
print("ok  freie Felder: bevorzugte Platte, Ausweichen beim Wachsen")
App.closeDocument(fd.Name)

# --- Halter, Duplizieren, Füllen
hd = App.newDocument("Halter")
for name, props in f.HOLDERS.items():
    o = f.create("HoleBin", hd, **props)
    full = o.Shape.Volume
    o.HolesX = 1
    o.HolesY = 1
    hd.recompute()
    one_hole = o.Shape.Volume
    o.HoleDepth = 0.0001
    hd.recompute()
    solid_v = o.Shape.Volume
    places = round((solid_v - full) / (solid_v - one_hole))
    assert o.Shape.isValid() and len(o.Shape.Solids) == 1 and places >= 2, (name, places)
    print("ok  Halter %-16s %2d Plätze auf 2x1" % (name, places))
App.closeDocument(hd.Name)

dd = App.newDocument("Dup")
plate = f.create("Baseplate", dd, UnitsX=4, UnitsY=3)
src = f.create("Bin", dd, UnitsX=2, UnitsY=1, HeightUnits=5.0, CompartmentsX=2,
               ScoopRadius=9.0, LabelTab="Full width", LabelText="A;B",
               Magnets=True, PatternStyle="Grid")
tools.place_free(src)
cp = tools.duplicate(src)
assert cp is not src and abs(cp.Shape.Volume - src.Shape.Volume) < 0.5, (cp.Shape.Volume, src.Shape.Volume)
assert (cp.LabelText, cp.PatternStyle, cp.HeightUnits, cp.Magnets) == ("A;B", "Grid", 5.0, True)
assert cp.Shape.common(src.Shape).Volume < 0.01 and tools._inside_plate(cp, plate)
hb = f.create("HoleBin", dd, **f.HOLDERS["SD cards"])
tools.place_free(hb)
hb2 = tools.duplicate(hb)
assert hb2.HoleShape == "Rectangle" and abs(hb2.Shape.Volume - hb.Shape.Volume) < 0.5
free = tools.free_cells(plate)
assert len(free) == 12 - 2 - 2 - 2 - 2, len(free)
made = tools.fill_plate(plate, 2, HeightUnits=2.0)
assert tools.free_cells(plate) == set(), tools.free_cells(plate)
assert sum(o.UnitsX * o.UnitsY for o in made) == 4 and all(o.HeightUnits == 2.0 for o in made)
everything = [src, cp, hb, hb2] + made
for i in range(len(everything)):
    assert tools._inside_plate(everything[i], plate)
    for j in range(i + 1, len(everything)):
        assert everything[i].Shape.common(everything[j].Shape).Volume < 0.01
assert tools.fill_plate(plate, 2) == []
big = f.create("Baseplate", dd, UnitsX=5, UnitsY=3)
tools.place_plate_beside(big)
m3 = tools.fill_plate(big, 3)
assert sorted((o.UnitsX, o.UnitsY) for o in m3) == [(2, 3), (3, 3)], [(o.UnitsX, o.UnitsY) for o in m3]
print("ok  Duplizieren und Füllen: %d + %d Bins, keine Überschneidung" % (len(made), len(m3)))
App.closeDocument(dd.Name)

sheet, n = tools.print_list(doc)
doc.recompute()
print("ok  Druckliste: %d Teile, A2=%s C2=%s" % (n, sheet.get("A2"), sheet.get("C2")))
assert n == len(tools.studio_objects(doc)) and sheet.get("B2") == "Bin"

out = tempfile.mkdtemp(prefix="gfs_export_")
targets = tools.export_targets(doc)
assert p not in targets and pieces[0] in targets and b in targets
for fmt in ("stl", "3mf", "step"):
    files = tools.export([b, lid, pieces[0]], os.path.join(out, fmt), fmt)
    sizes = [os.path.getsize(x) for x in files]
    assert len(files) == 3 and min(sizes) > 1000, (fmt, sizes)
    print("ok  Export %s: %s Bytes" % (fmt, sizes))
import Mesh  # noqa: E402
m = Mesh.Mesh(os.path.join(out, "stl", "Bin.stl"))
assert m.isSolid() and abs(m.Volume - b.Shape.Volume) < b.Shape.Volume * 0.01, (m.isSolid(), m.Volume, b.Shape.Volume)
print("ok  STL ist geschlossen, Volumen %.0f (CAD %.0f)" % (m.Volume, b.Shape.Volume))

# Speichern und neu laden
path = os.path.join(out, "test.FCStd")
doc.saveAs(path)
bin_name = b.Name
App.closeDocument(doc.Name)
doc2 = App.openDocument(path)
b2 = doc2.getObject(bin_name)
assert f.gfs_type(b2) == "Bin" and b2.Proxy.__class__.__name__ == "Bin"
b2.UnitsX = 1
doc2.recompute()
ok(b2, "nach Neuladen geändert")
assert abs(b2.Shape.BoundBox.XLength - 41.5) < 0.01
# Datei aus Version 0.1 öffnen: fehlende Eigenschaften werden nachgerüstet
old = os.path.join(ROOT, "tests", "v0_1_Beispiel.FCStd")
import zipfile
assert b'gfstudio.features' in zipfile.ZipFile(old).read("Document.xml"), "Testdatei nennt den alten Modulnamen nicht"
assert b'gfstudio.' not in zipfile.ZipFile(path).read("Document.xml"), "neue Datei nennt noch den alten Modulnamen"
assert b'freecad.gridfinity_studio.features' in zipfile.ZipFile(path).read("Document.xml")
doc3 = App.openDocument(old)
doc3.recompute()
assert sys.modules["gfstudio.features"] is f, "alter Modulname wird nicht umgeleitet"
print("ok  alter Modulname gfstudio wird umgeleitet")
for o in tools.studio_objects(doc3):
    for name in ("LipStyle",) if hasattr(o, "StackingLip") else ():
        assert name in o.PropertiesList, (o.Label, name)
    o.touch()
doc3.recompute()
for o in tools.studio_objects(doc3):
    ok(o, "aus v0.1")
h3 = doc3.getObject("Lochbin")
assert "Rectangle" in h3.getEnumerationsOfProperty("HoleShape") and h3.HoleShape == "Hexagon", h3.getEnumerationsOfProperty("HoleShape")
h3.HoleShape = "Rectangle"
doc3.recompute()
ok(h3, "v0.1-Lochbin mit Rechteck")
b3 = doc3.getObject("Bin001")
b3.DividerSlots = True
b3.Text = "alt"
doc3.recompute()
ok(b3, "v0.1-Bin mit neuen Optionen")
App.closeDocument(doc3.Name)
print("\nAlle Dokumenttests bestanden")
