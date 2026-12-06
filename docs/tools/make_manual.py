"""Writes docs/Manual.md (English) and docs/Handbuch.md (German).

The property tables are read from the addon itself, so they are complete.
Run with the Python that ships with FreeCAD:

  /Applications/FreeCAD.app/Contents/Resources/bin/python docs/tools/make_manual.py
"""
import os
import sys

sys.path.append("/Applications/FreeCAD.app/Contents/Resources/lib")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

import FreeCAD as App  # noqa: E402
from gfstudio import features as f  # noqa: E402
from gfstudio import i18n  # noqa: E402

SKIP = {"Label", "Label2", "Placement", "Shape", "Proxy", "ExpressionEngine",
        "ShapeMaterial", "Visibility", "GfsType", "_ElementMapVersion"}
WORDS = {
    "en": dict(prop="Property", meaning="Meaning", default="Default",
               choices="Choices", yes="yes", no="no", empty="empty",
               light="light", dark="dark"),
    "de": dict(prop="Eigenschaft", meaning="Bedeutung", default="Standard",
               choices="Auswahl", yes="ja", no="nein", empty="leer",
               light="hell", dark="dunkel"),
}


def build(lang):
    i18n.set_language(lang)
    W = WORDS[lang]
    doc = App.newDocument("Manual_" + lang)

    def value(v):
        if hasattr(v, "Value"):
            return "%g mm" % v.Value
        if isinstance(v, bool):
            return W["yes"] if v else W["no"]
        if isinstance(v, float):
            return "%g" % v
        if isinstance(v, (list, tuple)):
            return W["empty"] if not v else ", ".join(str(x) for x in v)
        if v is None:
            return "–"
        s = str(v)
        if s == f.DEFAULT_FONT:        # gleiches Handbuch auf jedem System
            s = f.FONT_CANDIDATES[0]
        return os.path.basename(s) if s.startswith("/") else (s or W["empty"])

    def table(kind):
        if kind in ("PhotoBody", "Divider"):
            obj = doc.addObject("Part::FeaturePython", "T")
            getattr(f, kind)(obj)
        else:
            obj = f.create(kind, doc)
        rows = {}
        for name in obj.PropertiesList:
            if name in SKIP or "Hidden" in obj.getEditorMode(name):
                continue
            group = obj.getGroupOfProperty(name)
            choices = ""
            try:
                en = obj.getEnumerationsOfProperty(name)
                if en:
                    choices = "<br>%s: %s" % (W["choices"], ", ".join(
                        "`%s`" % e for e in en))
            except Exception:  # noqa: BLE001
                pass
            rows.setdefault(group, []).append("| `%s` | %s%s | %s |" % (
                name, obj.getDocumentationOfProperty(name), choices,
                value(getattr(obj, name))))
        out = []
        for group in sorted(rows):
            out.append("\n**%s**\n" % group.lstrip("0123456789 "))
            out.append("| %s | %s | %s |" % (W["prop"], W["meaning"],
                                             W["default"]))
            out.append("|---|---|---|")
            out += rows[group]
        return "\n".join(out)

    def img(name, text, width=640, ext="png"):
        base = "images/%s" % lang
        return ('<picture><source media="(prefers-color-scheme: dark)" '
                'srcset="%s/dark/%s.%s"><img src="%s/light/%s.%s" alt="%s" '
                'width="%d"></picture>\n\n*%s* ([%s](%s/light/%s.%s) · '
                '[%s](%s/dark/%s.%s))' % (
                    base, name, ext, base, name, ext, text, width, text,
                    W["light"], base, name, ext, W["dark"], base, name, ext))

    holders = "\n".join("| %s | `%s` | %s | %g mm | %g mm |" % (
        f.holder_label(k), p["HoleShape"],
        ("%g × %g mm" % (p["HoleSize"], p["HoleSizeY"]))
        if "HoleSizeY" in p else "%g mm" % p["HoleSize"], p["HoleDepth"],
        p["HeightUnits"] * 7) for k, p in f.HOLDERS.items())

    text = (EN if lang == "en" else DE)(img, table, holders)
    App.closeDocument(doc.Name)
    return text


TOOLS_TABLE = """| `gridfinity_info` | {info} |
| `gridfinity_list` | {list} |
| `gridfinity_create` | {create} |
| `gridfinity_set` | {set} |
| `gridfinity_fill_baseplate` | {fill} |
| `gridfinity_arrange` | {arrange} |
| `gridfinity_print_list` | {plist} |
| `gridfinity_export` | {export} |
| `gridfinity_view` | {view} |
| `photo_open` | {popen} |
| `photo_state` | {pstate} |
| `photo_crop` | {pcrop} |
| `photo_set_scale` | {pscale} |
| `photo_add_object` | {padd} |
| `photo_edit_object` | {pedit} |
| `photo_remove_object` | {premove} |
| `photo_options` | {popt} |
| `photo_screenshot` | {pshot} |
| `photo_build` | {pbuild} |
| `photo_close` | {pclose} |"""

MCP_JSON = """```json
{"mcpServers": {"gridfinity-studio": {
  "command": "python3",
  "args": ["/PATH/TO/GridfinityStudio/mcp/server.py"]}}}
```"""


def EN(img, table, holders):
    tools = TOOLS_TABLE.format(
        info="status: document, kinds of parts, holders, photo window open?",
        list="all Gridfinity parts with properties and sizes",
        create="create a part: Bin, HoleBin, CutoutBin, Lid, Baseplate; optionally a ready-made holder",
        set="change properties of a part",
        fill="fill the free cells of a baseplate",
        arrange="arrange bins without gaps",
        plist="print list as data", export="save parts as STL, 3MF or STEP",
        view="picture of the 3D view",
        popen="open the photo window with an image",
        pstate="scale, objects, options",
        pcrop="enlarged crop of the photo with a pixel grid, for precise reading",
        pscale="set ruler handles and distance",
        padd="add the outline and depth of a part",
        pedit="replace an outline or depth", premove="remove an object",
        popt="clearance, soft curves, shared bin or one bin each, gap",
        pshot="picture of the photo window with ruler and outlines, for checking",
        pbuild="create the bin", pclose="close the window without building")
    return f"""# Gridfinity Studio – Manual

Gridfinity Studio is a workbench for [FreeCAD](https://www.freecad.org) that
creates parts for the [Gridfinity](https://gridfinity.xyz) storage system:
bins, hole bins, holders, lids, baseplates and bins with pockets that fit
your tools exactly. All parts stay adjustable: change a value and the part is
rebuilt.

The pictures in this manual show FreeCAD in its original look. On GitHub they
follow your light or dark mode; below each picture are links to both
versions. A German version of this manual is in [Handbuch.md](Handbuch.md).

**Language.** The addon shows German texts when FreeCAD is set to German and
English texts otherwise. Property names and the choices of selection
properties (for example `LabelTab = Full width`) are English in every
language, so files and the AI access work the same everywhere.

## Contents

1. [Basics](#1-basics)
2. [Bins](#2-bins)
3. [Pocket from photo](#3-pocket-from-photo)
4. [Baseplates](#4-baseplates)
5. [Other functions](#5-other-functions)
6. [AI access (MCP)](#6-ai-access-mcp)
7. [Limits and known quirks](#7-limits-and-known-quirks)

---

## 1 Basics

### The grid

Gridfinity uses a grid of 42 mm and height units of 7 mm. A bin of 2 × 1
cells and 3 units is 83.5 × 41.5 mm outside (0.25 mm clearance to the grid on
each side) and 21 mm high, 25.4 mm with the stacking lip.

### The three toolbars

The **Gridfinity Studio** workbench has three toolbars; the same commands are
in the **Gridfinity Studio** menu in three submenus.

{img("toolbar_bins", "Toolbar “Gridfinity Bins”", 420)}

From the left: Bin, Parts bin, Hole bin, Holder, Cutout bin, Pocket from
photo, Lid, Dividers, Duplicate.

{img("toolbar_baseplate", "Toolbar “Gridfinity Baseplate”", 200)}

From the left: Baseplate, Baseplate for drawer, Fill free cells, Split
baseplate.

{img("toolbar_other", "Toolbar “Gridfinity Other”", 700)}

From the left: Edit in Part Design, Arrange bins, Print list, Export parts,
AI access (MCP).

### The quick panel

After a part is created, a panel for the most important sizes opens at once.
Every change rebuilds the part.

{img("quick_panel", "Quick panel of a bin", 420)}

| Field | Meaning |
|---|---|
| Cells wide / deep | size in grid cells of 42 mm |
| Outer size | the resulting size in millimetres |
| Height in units | height in 7 mm units, without the stacking lip |
| Total height | height in millimetres from the bottom edge to the top edge, including the stacking lip. The two height fields are linked. |
| Stacking lip | lip on or off |
| Compartments side by side / front to back | division of the interior |

**OK** accepts. **Cancel** removes a part that was just created; for an
existing part it restores the old values. A double click on a part in the
tree opens the panel again.

{img("window_quick_panel", "FreeCAD with the quick panel open", 760)}

All further options are in the **Data tab** of the part. The tables in this
manual list every property by the name it has there.

### New parts take free cells

A new bin never lands on another one:

- If there is a baseplate, it goes onto its first free cell, row by row from
  the front left. A selected baseplate is preferred.
- If there is none or everything is full, it goes onto free grid cells
  beside it.
- If a bin that was just created grows in the quick panel and bumps into
  something, it moves to the next free place.
- A new baseplate lands to the right of everything that exists.

Existing parts are never moved by this.

---

## 2 Bins

### Bin

The general container with all options.

{img("bin", "Bin of 2 × 1 cells and 3 units height")}

{img("bin_compartments", "Bin with 3 × 2 compartments, scoop, label tabs and engraved label text")}
{table("Bin")}

#### Half cells and L shapes

{img("bin_shapes", "From the left: L-shaped bin with a 2 × 2 bin in its corner, U-shaped bin, bin of 2.5 × 1.5 cells")}

`HalfX` and `HalfY` make the bin half a cell wider or deeper, for example
2.5 × 1.5. The half cell is always at the right or at the back and gets a
foot of half the size, so the bin also stands on a normal baseplate. Magnet
and screw holes are only made in whole cells.

`SkipCells` leaves out cells and so gives L, T, U or ring shapes. Write
column,row counted from 1 at the front left, several separated by
semicolons, ranges with a hyphen: `3,2; 3,3` or `2-3,2-3`. The remaining
cells must be connected. Both settings are also in the quick panel.

- Compartments, scoop, label tabs, finger cutouts, text and wall pattern
  refer to the enclosing rectangle; what lies in a cell left out is dropped.
- New bins and **Fill free cells** use the cells left out.
- For a lid, select the bin and click **Lid**: it takes over the shape.
  A grip hole is only available for rectangular lids.

#### Stacking lip

{img("bin_lip", "From the left: stacking lip Normal, Slim, none")}

`Normal` is the full lip with a support chamfer below it. `Slim` keeps only
the wall thickness; this gives a wider opening but slightly less hold when
stacking. `Sliding lid` makes a rim with a guide on the left, right and back
for a lid that is pushed in from the front (see **Lid**); such a bin cannot
be stacked and must be rectangular.

#### Custom compartment split

With `CustomSplitX` and `CustomSplitY` you place the dividers yourself, in
percent of the inner width or depth. The values 20 and 70 give three
compartments of 20 %, 50 % and 30 % of the width.

{img("bin_custom_split", "Custom split: dividers at 20 % and 70 % of the width, 35 % of the depth", 520)}

#### Wall pattern

{img("bin_patterns", "Wall patterns: Honeycomb, Grid, Slots")}

The pattern saves material. It is left out on the front wall if there is a
scoop, a finger cutout or a text there, and on the back wall if there are
label tabs.

#### Finger cutout and text

{img("bin_cutout", "Finger cutout in the front wall")}

`FrontCutout` switches the finger cutout on, `CutoutWalls` chooses the walls:
front, back, left, right, both of a pair, or all four.

{img("bin_cutout_all", "Finger cutouts in all four walls", 520)}

{img("bin_text", "Engraving in the front wall", 520)}

`Text` engraves lettering into the front wall, `LabelText` onto the label
tabs. For `LabelText` separate the compartments with a semicolon:
`M3;M4;M5`. Text that is too long is scaled down. Choose the font with
`TextFont` (a .ttf or .otf file).

#### Click-in labels

`LabelSocket` cuts a socket for click-in labels of the Cullenect system
(36 × 11 × 1.2 mm) into every label tab that is at least 38 mm wide. The
socket is 36.3 × 11.3 mm and 1.2 mm deep, with a thin holding rib on each
long side. The tab becomes at least 14.7 mm deep and 2.2 mm thick for this,
and `LabelText` is dropped.

{img("bin_label_socket", "Label tabs with sockets for click-in labels", 520)}

#### Magnets and screws

{img("bin_magnets", "Underside with magnet and screw holes")}

`Magnets` and `Screws` can also be ticked in the quick panel. `MagnetStyle`
chooses the shape of the magnet holes:

| Value | Meaning |
|---|---|
| Plain | smooth hole, the magnet is glued in |
| Crush ribs | eight small ribs narrow the hole by 0.6 mm; the magnet is pressed in and holds without glue |
| Chamfered | a 0.8 mm chamfer at the opening makes inserting easier |
| Side insert | the magnet is pushed into the foot from the side and sits behind a 0.4 mm skin, so it cannot be pulled out; a small hole underneath lets you push it out again |

{img("bin_magnet_styles", "Magnet holes from the left: Plain, Crush ribs, Chamfered, Side insert")}

`MagnetDiameter` and `MagnetDepth` are meant for 6 × 2 mm magnets; for
`Side insert` the slot is made 0.64 mm narrower and 0.5 mm lower than these
values. With `PrintableHoles` and both magnets and screws switched on, two
thin bridging steps are added between magnet and screw hole so the
transition prints without supports.

#### Efficient floor

`EfficientFloor` lets the interior reach down into the feet. That saves
material and print time; the floor is then no longer flat, so it suits
larger items better than small parts. Magnet and screw holes keep a solid
socket around them.

{img("bin_efficient", "Bin with efficient floor", 520)}

### Parts bin

A bin with three compartments, scoop and label tab as a ready-made template.
It has the same properties as the bin.

{img("parts_bin", "Parts bin")}

### Hole bin

A solid bin with a grid of holes, for bits, pens or drill bits.

{img("hole_bin", "Hole bins: Round, Hexagon, Square and Rectangle (slots)")}
{table("HoleBin")}

### Holder

The command asks what the holder is for and creates a matching hole bin. The
hole sizes are the nominal size plus about 0.4 to 0.5 mm clearance; they
have not been tried on real parts. Print a test piece before a large print.

{img("holders", "Holders for AA batteries, bits, SD cards and pens")}

| Holder | Hole shape | Hole size | Hole depth | Bin height |
|---|---|---|---|---|
{holders}

Every holder is an ordinary hole bin: hole size, count and bin size can be
changed afterwards.

### Cutout bin

A solid bin from which other bodies are cut out, for example an imported
STEP or STL model of a tool.

1. Select the body in the document.
2. Click **Cutout bin**.

The bin is sized so that the body fits and is placed around it. It is linked
to the body: move the body and the bin is rebuilt.

{img("cutout_bin", "Cutout bin with the tool shown half transparent")}
{table("CutoutBin")}

With `OpenToTop` the result is a pocket the part can be laid into: at every
height it includes everything the body occupies there and below, so the part
can be inserted from above. The pocket is approximated in up to eight steps.

`FingerScoops` cuts a slot of `FingerWidth` across every body, at the middle
of its longer side, down to the bottom of the pocket, so the part can be
gripped with two fingers.

### Lid

A flat lid that fits into the stacking lip. If a bin is selected, the lid
takes its size and is placed above it.

{img("lid", "Lid with grip hole above a bin")}
{table("Lid")}

For a bin with `LipStyle` = `Sliding lid` the command makes a sliding lid
(`Sliding`): a plate 2 mm thick that runs in the guide of the rim and has a
grip bar at the front. The guide is 2.2 mm high, and the lid is 0.2 mm
narrower on each side (`Play`).

{img("lid_sliding", "Bin with sliding lid, pulled out halfway")}

### Dividers

Turns the fixed dividers of a bin into slots and creates the loose dividers
for them.

1. Select a bin with several compartments side by side.
2. Click **Dividers**.

{img("dividers", "Bin with slots; one divider is pulled out")}

The dividers follow the position and height of the bin and leave out the
scoop and the label tab. They are short enough to pass through the opening
of the stacking lip.
{table("Divider")}

### Duplicate

Creates the selected bins again with all settings, each on the next free
cell. A cutout bin with a tool cannot be duplicated because it belongs to
its tool.

---

## 3 Pocket from photo

A photo becomes a bin with pockets that fit your parts.

### The photo

- Lay the parts on a flat surface with a ruler next to them.
- Photograph straight from above, otherwise perspective distorts the shapes.
- The ruler and the top of the parts should be at about the same height.

### Step 1: Set the scale

A blue ruler with two handles lies over the photo. Drag the handles onto two
marks of the ruler in the photo and enter how many millimetres lie between
them. The overlaid marks must then lie on those in the photo. The further
apart the handles are, the more precise the scale.

{img("photo_scale", "Photo window with the scale set", 760, "jpg")}

{img("photo_ruler_close", "Zoomed in: the blue marks match the ruler", 760, "jpg")}

Zoom with the mouse wheel; move the image with the right mouse button held.

### Step 2: Trace the outline

Click around the part point by point. The start point is green; a click near
it closes the outline. Points can be moved afterwards.

{img("photo_outline", "A closed outline", 760, "jpg")}

| Control | Effect |
|---|---|
| Close outline | closes the shape if it has at least three points |
| Undo point | removes the last point, or reopens a closed outline |
| Restart outline | deletes the points of the selected object |
| Close automatically at the start point | a click near the green start point closes instead of adding a point |
| Draw curves softly | draws curves through the points. Sharp corners stay corners, long edges stay straight, and a short edge between two long ones becomes an arc. |
| Another object | starts the outline for another part in the same photo |
| Delete object | removes the selected object |

Zoom in for points that lie close together: in the overall view a click
easily hits the neighbouring point instead.

### Several parts in one photo

The list shows all objects with size and depth. A click on a row or on a
point in the image selects the object; the selected one is yellow, the
others orange. The depth applies per object.

{img("photo_several", "Four objects in one photo", 760, "jpg")}

### Step 3: Pocket

| Field | Meaning |
|---|---|
| Depth | how deep the selected object sits in the bin |
| Clearance | allowance around every part |
| Finger scoops, Width | cuts a slot across every pocket, at the middle of the part and as deep as the pocket, so the part can be gripped |
| One shared bin | all objects go into one bin |
| Pull objects together, Gap | unchecked, the objects lie as in the photo; checked, they are pulled close together, and the gap is the wall between two pockets |
| One bin per object | every object gets a bin of matching size |
| Then a side photo for the underside | only for a single object, see below |

### The result

{img("photo_result", "Top view: four pockets in one bin", 560)}

{img("photo_result_iso", "The same bin seen from above at an angle")}

The bin is a Part Design body. In the tree it contains, per object:

- **Outline object n**: a sketch with the outline including the clearance,
  as a closed polyline with connected corners.
- **Pocket object n**: a pocket whose length is the depth.
- **Finger scoop object n** and **Scoop object n**, if finger scoops are
  switched on: a sketch with a slot and its pocket. The slot reaches 9 mm
  beyond the part on both sides, but never into the rim of the bin.

Both can be changed with the usual FreeCAD tools. The sketches are fixed in
space: if you later make the bin taller or move it, they do not follow.

### Side photo for the underside

A photo from above only shows the outline. With a second photo from the side
the pocket also follows the shape in height, for example a curved underside.

1. In the first window check **Then a side photo for the underside**.
2. Choose the side photo and trace the profile once all the way round.
3. State whether the photo shows the long or the short side of the part.

The side photo needs no ruler: the length of the part is known from the
first photo.

{img("photo_side", "Window for the side profile (the photo from above serves as a placeholder here)", 760, "jpg")}

{img("photo_side_result", "Outline and side profile give a body (shown lifted here) that is cut out of the bin")}

In this case the result is a cutout bin with an outline body, because a
pocket cannot follow a shape in height. The outline body stays adjustable:
{table("PhotoBody")}

---

## 4 Baseplates

### Baseplate

{img("baseplate", "Baseplates: Open, Magnets, Solid base")}
{table("Baseplate")}

A rim around the plate is made with `RimHeight`:

{img("baseplate_rim", "Baseplate with a rim")}

The style `Weighted` makes a base of at least 6.4 mm with a pocket of
21.4 × 21.4 × 4 mm under every cell, for weights that keep the plate in
place. `ScrewTogether` adds horizontal 3.35 mm holes in the middle of every
cell along the outer edges, so that plates lying side by side can be joined
with M3 screws; the base becomes at least 6.75 mm thick. `MagnetStyle`
works as for bins (without the side insert).

{img("baseplate_weighted", "Underside of a weighted baseplate with screw-together holes")}

### Baseplate for drawer

Asks for the inner width and depth of the drawer, works out the number of
cells and fills the remaining space with a solid border. With `AlignX` and
`AlignY` you move the grid to one side.

{img("baseplate_drawer", "Baseplate for a drawer of 300 × 200 mm", 560)}

With `PartialCells` the remaining space is filled with cut-off grid cells
instead of a solid border. That saves material; whole bins still only fit
on the whole cells.

{img("baseplate_partial", "The same drawer with cut-off cells in the border", 560)}

### Fill free cells

Fills all free cells of the selected baseplate with bins. You set the
largest edge length and the height; the rectangles are made as large as
possible.

{img("fill_cells", "Baseplate whose gaps were filled with bins")}

### Split baseplate

Splits the selected baseplate along grid lines into pieces that fit the
print bed (`BedX` and `BedY`). The pieces are named A1, A2, B1 and so on and
are placed in a group of their own; the original is hidden.

{img("baseplate_split", "Baseplate with a base, split into four pieces (shown moved apart): large dovetail connectors in the base", 620)}

{img("baseplate_split_open", "Open baseplate: small connectors in the webs at the grid crossings", 620)}

The small connectors of open plates have a neck of only 1.8 mm; in a test
print on a Bambu Lab H2D they held. Pieces that are only one cell wide
get no connector on that edge.

`SplitConnector` chooses how the pieces are joined:

| Value | Meaning |
|---|---|
| Dovetail | dovetails moulded onto the pieces, as shown above |
| Butterfly | pockets in both pieces and loose double dovetails that are pressed in from below. The connector is added once as a part of its own; its name says how many to print |
| None | plain edges |

With `ScrewTogether` the cut edges get horizontal screw holes instead of
connectors, one in the middle of every cell.

{img("baseplate_split_butterfly", "Underside of two pieces with pockets for butterfly connectors; the loose connector lies in front", 620)}

---

## 5 Other functions

### Edit in Part Design

Part Design only works on bodies. The command puts a body around the
selected Gridfinity part, activates it and switches to Part Design. There
you add your own sketches, pockets and pads.

{img("part_design", "Bin with two custom pockets from Part Design")}

- The body is linked to the part: if you later change cells or height, your
  own shapes are rebuilt.
- The original part is hidden but stays adjustable.
- **Back to Gridfinity Studio** in the Part Design toolbar “Helper Features”
  takes you back.
- Place first, then edit: if the part is moved afterwards, your sketches do
  not follow.

### Arrange bins

Places the selected bins (or all of them) on the grid without gaps. If a
baseplate is selected too, or there is exactly one, they go onto it. Cutout
bins with a tool stay where they are.

### Print list

Creates a spreadsheet “Print list”: for each part its name, type, grid size,
dimensions, volume and the weight when printed solid in PLA. Parts edited in
Part Design are measured with their own pockets.

### Export parts

Saves each part as its own file in STL, 3MF or STEP format. Without a
selection all Gridfinity parts are exported; for split baseplates the pieces
instead of the original, for edited parts the body.

---

## 6 AI access (MCP)

Through the [Model Context Protocol](https://modelcontextprotocol.io) an AI
program such as Claude Code can operate Gridfinity Studio: create parts and
above all help in the photo window, that is propose scale and outlines, look
at the result and correct it.

### Setup

1. In FreeCAD click **AI access (MCP)** in the toolbar “Gridfinity Other”.
   FreeCAD asks first and lists what a connected AI program can do and which
   data goes to it. After your yes the access is on until you switch it off
   or quit FreeCAD.
2. Register the server once in the AI program. For Claude Code:

```bash
claude mcp add gridfinity-studio -- python3 /PATH/TO/GridfinityStudio/mcp/server.py
```

For other programs the entry is along these lines:

{MCP_JSON}

The server needs only the Python standard library.

### Security

- The access is off until you switch it on, and off again after every start
  of FreeCAD.
- It listens only on your own computer (127.0.0.1).
- It requires a password that is generated anew every time it is switched on
  and stored in a file only you can read.
- It runs no foreign code. Only the commands in the table below are
  possible.
- Two of these commands use a path the AI names: opening a photo and
  exporting parts into a folder. Your AI program asks you before it calls a
  tool; do not set it to approve these tools automatically.
- Anything outside the protocol (no valid request, wrong password, unknown
  command) gets an error and the connection is closed.
- Pictures of the 3D view are written to a private folder in FreeCAD's user
  data and deleted right away, never to the shared temporary folder.
- The addon itself sends nothing to the internet. Whether the AI program
  transmits pictures to a service depends on that program.

### Tools

| Tool | Effect |
|---|---|
{tools}

Coordinates in the photo are pixels, origin at the top left. You see the
photo window the whole time and can step in by hand at any moment.

An AI cannot tell the depth of a part from a photo taken from above; it has
to ask, or you state it.

---

## 7 Limits and known quirks

- **Testing:** The geometry is checked by automatic tests (valid bodies,
  dimensions, fit of bin, baseplate and lid in the computer). A test set
  was printed on a Bambu Lab H2D and fits and works: bin, lid and open baseplate with its small connectors; magnet holes with crush ribs, side insert and printable magnet-plus-screw holes; sliding lid; click-in label socket; L-shaped bin with efficient floor; bin with a half cell; baseplate with a base and loose butterfly connectors. The hole sizes of
  the holders, pockets from photos, wall patterns, the weighted and the
  screw-together baseplate have not been printed.
- **No undercuts:** Pockets must be open to the top.
- **Stepped curves:** Pockets for arbitrary bodies and for side profiles are
  made in up to eight steps and widen by 0.08 mm per step towards the top.
- **Fixed position of sketches:** Sketches from the photo and your own
  sketches from Part Design do not follow when the bin is moved.
- **Photos:** Accuracy depends on how straight the photo was taken from
  above and how carefully the points were clicked. In a test picture the
  scale differed by just under 1 % between two rulers.
- **macOS, settings on exit:** Some FreeCAD versions do not write their
  settings when quitting on macOS and crash at the very end; window and
  toolbar layout are then lost. The addon therefore saves the settings on
  exit itself and ends the process immediately afterwards. To switch this
  off, set `SaveSettingsOnExit` to `false` in the FreeCAD parameters under
  `BaseApp/Preferences/Mod/GridfinityStudio`.
- **Back button in Part Design:** The addon adds a button to the Part Design
  toolbar “Helper Features”.
- **Older files:** Files from versions up to 0.11 have German selection
  values. They are converted to the English ones when opened.

---

*This addon was programmed with Claude. See the
[README](../README.md) for details.*
"""


def DE(img, table, holders):
    tools = TOOLS_TABLE.format(
        info="Stand: Dokument, mögliche Teile, Halter, Foto-Fenster offen?",
        list="alle Gridfinity-Teile mit Eigenschaften und Maßen",
        create="Teil anlegen: Bin, HoleBin, CutoutBin, Lid, Baseplate; wahlweise ein fertiger Halter",
        set="Eigenschaften eines Teils ändern",
        fill="freie Felder einer Baseplate füllen",
        arrange="Bins lückenlos anordnen", plist="Druckliste als Daten",
        export="Teile als STL, 3MF oder STEP speichern",
        view="Bild der 3D-Ansicht",
        popen="Foto-Fenster mit einem Bild öffnen",
        pstate="Maßstab, Objekte, Optionen",
        pcrop="vergrößerter Ausschnitt des Fotos mit Koordinatenraster, zum genauen Ablesen",
        pscale="Lineal-Griffe und Abstand setzen",
        padd="Kontur und Tiefe eines Teils hinzufügen",
        pedit="Kontur oder Tiefe ersetzen", premove="Objekt entfernen",
        popt="Luft, Glätten, gemeinsames Bin oder Einzel-Bins, Abstand",
        pshot="Bild des Foto-Fensters mit Lineal und Konturen, zur Kontrolle",
        pbuild="Bin erzeugen", pclose="Fenster schließen, ohne zu bauen")
    return f"""# Gridfinity Studio – Handbuch

Gridfinity Studio ist ein Arbeitsbereich für [FreeCAD](https://www.freecad.org),
mit dem du Teile für das Ordnungssystem [Gridfinity](https://gridfinity.xyz)
erzeugst: Bins, Lochbins, Halter, Deckel, Baseplates und Bins mit
Vertiefungen, die genau zu deinen Werkzeugen passen. Alle Teile bleiben
einstellbar: Du änderst einen Wert, und das Teil baut sich neu.

Die Bilder in diesem Handbuch zeigen FreeCAD im Original-Aussehen. Auf GitHub
erscheinen sie passend zu deinem hellen oder dunklen Modus; unter jedem Bild
stehen Links zu beiden Fassungen. Die englische Fassung dieses Handbuchs
steht in [Manual.md](Manual.md).

**Sprache.** Das Addon zeigt deutsche Texte, wenn FreeCAD auf Deutsch steht,
und sonst englische. Eigenschaftsnamen und die Werte von
Auswahl-Eigenschaften (etwa `LabelTab = Full width`) sind in jeder Sprache
englisch, damit Dateien und der KI-Zugang überall gleich funktionieren.

## Inhalt

1. [Grundlagen](#1-grundlagen)
2. [Bins](#2-bins)
3. [Vertiefung nach Foto](#3-vertiefung-nach-foto)
4. [Baseplates](#4-baseplates)
5. [Sonstige Funktionen](#5-sonstige-funktionen)
6. [KI-Zugang (MCP)](#6-ki-zugang-mcp)
7. [Grenzen und bekannte Eigenheiten](#7-grenzen-und-bekannte-eigenheiten)

---

## 1 Grundlagen

### Das Raster

Gridfinity arbeitet mit einem Raster von 42 mm und Höheneinheiten von 7 mm.
Ein Bin mit 2 × 1 Feldern und 3 Einheiten ist außen 83,5 × 41,5 mm groß
(je Seite 0,25 mm Luft zum Raster) und 21 mm hoch, mit Stapelrand 25,4 mm.

### Die drei Werkzeugleisten

Im Arbeitsbereich **Gridfinity Studio** gibt es drei Leisten; dieselben
Befehle stehen im Menü **Gridfinity Studio** in drei Untermenüs.

{img("toolbar_bins", "Leiste „Gridfinity Bins“", 420)}

Von links: Bin, Kleinteile-Bin, Lochbin, Halter, Ausschnitt-Bin, Vertiefung
nach Foto, Deckel, Trennwände, Duplizieren.

{img("toolbar_baseplate", "Leiste „Gridfinity Baseplate“", 200)}

Von links: Baseplate, Baseplate für Schublade, Freie Felder füllen,
Baseplate zerlegen.

{img("toolbar_other", "Leiste „Gridfinity Sonstiges“", 700)}

Von links: In Part Design bearbeiten, Bins anordnen, Druckliste, Teile
exportieren, KI-Zugang (MCP).

### Das Einstellfeld

Nach dem Erzeugen eines Teils öffnet sich sofort ein Feld für die wichtigsten
Maße. Jede Änderung baut das Teil neu.

{img("quick_panel", "Einstellfeld eines Bins", 420)}

| Feld | Bedeutung |
|---|---|
| Felder breit / tief | Größe in Rasterfeldern zu je 42 mm |
| Außenmaß | das daraus folgende Maß in Millimetern |
| Höhe in Einheiten | Höhe in 7-mm-Einheiten, ohne Stapelrand |
| Gesamthöhe | Höhe in Millimetern von Unterkante bis Oberkante, mit Stapelrand. Beide Höhenfelder sind gekoppelt. |
| Stapelrand | Rand an oder aus |
| Fächer nebeneinander / hintereinander | Aufteilung des Innenraums |

**OK** übernimmt. **Abbrechen** entfernt ein eben erzeugtes Teil wieder; bei
einem vorhandenen Teil stellt es die alten Werte her. Ein Doppelklick auf ein
Teil im Baum öffnet das Feld erneut.

{img("window_quick_panel", "FreeCAD mit offenem Einstellfeld", 760)}

Alle weiteren Optionen stehen im **Daten-Reiter** des Teils. Die Tabellen in
diesem Handbuch nennen jede Eigenschaft mit ihrem Namen dort.

### Neue Teile nehmen freie Felder

Ein neuer Bin landet nie auf einem anderen:

- Gibt es eine Baseplate, kommt er auf ihr erstes freies Feld, reihenweise
  von vorn links. Ist eine Baseplate ausgewählt, wird diese bevorzugt.
- Ist keine da oder alles voll, kommt er auf freie Rasterfelder daneben.
- Wird ein eben erzeugter Bin im Einstellfeld größer und stößt an, rückt er
  auf den nächsten freien Platz.
- Eine neue Baseplate landet rechts neben allem Vorhandenen.

Vorhandene Teile werden dabei nie verschoben.

---

## 2 Bins

### Bin

Der allgemeine Behälter mit allen Optionen.

{img("bin", "Bin mit 2 × 1 Feldern und 3 Einheiten Höhe")}

{img("bin_compartments", "Bin mit 3 × 2 Fächern, Schöpfschräge, Etikettenlaschen und graviertem Etikettentext")}
{table("Bin")}

#### Halbe Felder und L-Formen

{img("bin_shapes", "Von links: L-förmiger Bin mit einem 2 × 2-Bin in der Ecke, U-förmiger Bin, Bin mit 2,5 × 1,5 Feldern")}

`HalfX` und `HalfY` machen den Bin ein halbes Feld breiter oder tiefer, etwa
2,5 × 1,5. Das halbe Feld sitzt immer rechts bzw. hinten und bekommt einen
halb so großen Fuß, der Bin steht also auch auf einer normalen Baseplate.
Magnet- und Schraubenlöcher gibt es nur in ganzen Feldern.

`SkipCells` lässt Felder aus und ergibt so L-, T-, U- oder Ringformen.
Schreibweise: Spalte,Reihe ab 1 von vorn links, mehrere mit Semikolon
getrennt, Bereiche mit Bindestrich: `3,2; 3,3` oder `2-3,2-3`. Die übrigen
Felder müssen zusammenhängen. Beides steht auch im Einstellfeld.

- Fächer, Schöpfschräge, Etikettenlaschen, Griffausschnitte, Text und
  Wandmuster beziehen sich auf das umschließende Rechteck; was in einem
  ausgelassenen Feld läge, entfällt.
- Neue Bins und **Freie Felder füllen** nutzen die ausgelassenen Felder.
- Für einen Deckel den Bin auswählen und **Deckel** klicken: Er übernimmt
  die Form. Ein Griffloch gibt es nur bei rechteckigen Deckeln.

#### Stapelrand

{img("bin_lip", "Von links: Stapelrand Normal, Slim, ohne")}

`Normal` ist der volle Rand mit Stützschräge darunter. `Slim` lässt nur die
Wandstärke stehen; das gibt mehr Öffnung, aber etwas weniger Halt beim
Stapeln. `Sliding lid` ergibt einen Rand mit Führung links, rechts und hinten
für einen Deckel, der von vorn eingeschoben wird (siehe **Deckel**); so ein
Bin ist nicht stapelbar und muss rechteckig sein.

#### Eigene Fachteilung

Mit `CustomSplitX` und `CustomSplitY` legst du die Trennwände selbst, in
Prozent der Innenbreite bzw. -tiefe. Die Werte 20 und 70 ergeben drei Fächer
mit 20 %, 50 % und 30 % der Breite.

{img("bin_custom_split", "Eigene Teilung: Trennwände bei 20 % und 70 % der Breite, 35 % der Tiefe", 520)}

#### Wandmuster

{img("bin_patterns", "Wandmuster: Honeycomb (Waben), Grid (Gitter), Slots (Schlitze)")}

Das Muster spart Material. Es entfällt an der Vorderwand, wenn dort eine
Schöpfschräge, ein Griffausschnitt oder ein Text sitzt, und an der Rückwand,
wenn es Etikettenlaschen gibt.

#### Griffausschnitt und Text

{img("bin_cutout", "Griffausschnitt in der Vorderwand")}

`FrontCutout` schaltet den Griffausschnitt ein, `CutoutWalls` wählt die
Wände: vorn, hinten, links, rechts, ein Paar oder alle vier.

{img("bin_cutout_all", "Griffausschnitte in allen vier Wänden", 520)}

{img("bin_text", "Gravur in der Vorderwand", 520)}

`Text` graviert einen Schriftzug in die Vorderwand, `LabelText` auf die
Etikettenlaschen. Bei `LabelText` trennst du die Fächer mit Semikolon:
`M3;M4;M5`. Zu langer Text wird passend verkleinert. Die Schrift wählst du
mit `TextFont` (eine .ttf- oder .otf-Datei).

#### Klick-Etiketten

`LabelSocket` schneidet in jede Etikettenlasche, die mindestens 38 mm breit
ist, eine Aufnahme für Klick-Etiketten des Cullenect-Systems
(36 × 11 × 1,2 mm). Die Aufnahme misst 36,3 × 11,3 mm und ist 1,2 mm tief,
mit einer dünnen Halterippe an jeder langen Seite. Die Lasche wird dafür
mindestens 14,7 mm tief und 2,2 mm stark, `LabelText` entfällt.

{img("bin_label_socket", "Etikettenlaschen mit Aufnahmen für Klick-Etiketten", 520)}

#### Magnete und Schrauben

{img("bin_magnets", "Unterseite mit Magnet- und Schraubenlöchern")}

`Magnets` und `Screws` lassen sich auch im Einstellfeld ankreuzen.
`MagnetStyle` wählt die Form der Magnetlöcher:

| Wert | Bedeutung |
|---|---|
| Plain | glattes Loch, der Magnet wird eingeklebt |
| Crush ribs | acht kleine Rippen verengen das Loch um 0,6 mm; der Magnet wird eingepresst und hält ohne Kleber |
| Chamfered | eine Fase von 0,8 mm an der Öffnung erleichtert das Einsetzen |
| Side insert | der Magnet wird seitlich in den Fuß geschoben und sitzt hinter einer 0,4 mm starken Haut, kann also nicht herausgezogen werden; durch ein kleines Loch darunter drückst du ihn wieder heraus |

{img("bin_magnet_styles", "Magnetlöcher von links: Plain, Crush ribs, Chamfered, Side insert")}

`MagnetDiameter` und `MagnetDepth` sind für Magnete 6 × 2 mm gedacht; bei
`Side insert` wird der Schacht 0,64 mm schmaler und 0,5 mm niedriger als
diese Werte. Mit `PrintableHoles` und eingeschalteten Magneten und Schrauben
kommen zwei dünne Brückenstufen zwischen Magnet- und Schraubenloch dazu,
damit der Übergang ohne Stützen druckbar ist.

#### Sparboden

Mit `EfficientFloor` reicht der Innenraum bis in die Füße. Das spart
Material und Druckzeit; der Boden ist dann nicht mehr eben und eignet sich
eher für größere Dinge als für Kleinteile. Um Magnet- und Schraubenlöcher
bleibt ein massiver Sockel stehen.

{img("bin_efficient", "Bin mit Sparboden", 520)}

### Kleinteile-Bin

Ein Bin mit drei Fächern, Schöpfschräge und Etikettenlasche als fertige
Vorlage. Er hat dieselben Eigenschaften wie der Bin.

{img("parts_bin", "Kleinteile-Bin")}

### Lochbin

Ein massiver Bin mit einem Raster aus Löchern, etwa für Bits, Stifte oder
Bohrer.

{img("hole_bin", "Lochbins: Round, Hexagon, Square und Rectangle (Schlitze)")}
{table("HoleBin")}

### Halter

Der Befehl fragt, wofür der Halter sein soll, und legt einen passenden
Lochbin an. Die Lochmaße sind Nennmaß plus etwa 0,4 bis 0,5 mm Luft; sie sind
nicht an echten Teilen erprobt. Vor einem großen Druck lohnt ein Probestück.

{img("holders", "Halter für Batterien AA, Bits, SD-Karten und Stifte")}

| Halter | Lochform | Lochmaß | Lochtiefe | Bin-Höhe |
|---|---|---|---|---|
{holders}

Jeder Halter ist ein gewöhnlicher Lochbin: Lochmaß, Anzahl und Größe lassen
sich nachträglich ändern.

### Ausschnitt-Bin

Ein massiver Bin, aus dem andere Körper ausgeschnitten werden, etwa ein
importiertes STEP- oder STL-Modell eines Werkzeugs.

1. Den Körper im Dokument auswählen.
2. **Ausschnitt-Bin** klicken.

Der Bin wird so groß gewählt, dass der Körper hineinpasst, und um ihn herum
gelegt. Er hängt am Körper: Bewegst du den Körper, rechnet der Bin neu.

{img("cutout_bin", "Ausschnitt-Bin mit halb durchsichtig eingeblendetem Werkzeug")}
{table("CutoutBin")}

Mit `OpenToTop` entsteht eine Einlegetasche: An jeder Höhe gehört alles dazu,
was der Körper dort und darunter belegt, sodass er sich von oben einlegen
lässt. Die Tasche ist in bis zu acht Stufen angenähert.

`FingerScoops` schneidet ein Langloch der Breite `FingerWidth` quer durch
jeden Körper, in der Mitte seiner längeren Seite und bis zum Grund der
Tasche, damit sich das Teil mit zwei Fingern greifen lässt.

### Deckel

Ein flacher Deckel, der in den Stapelrand passt. Ist ein Bin ausgewählt,
übernimmt der Deckel dessen Größe und wird darüber platziert.

{img("lid", "Deckel mit Griffloch über einem Bin")}
{table("Lid")}

Für einen Bin mit `LipStyle` = `Sliding lid` erzeugt der Befehl einen
Schiebedeckel (`Sliding`): eine 2 mm starke Platte, die in der Führung des
Rands läuft und vorn eine Griffleiste hat. Die Führung ist 2,2 mm hoch, der
Deckel je Seite 0,2 mm schmaler (`Play`).

{img("lid_sliding", "Bin mit Schiebedeckel, halb herausgezogen")}

### Trennwände

Macht aus den festen Trennwänden eines Bins Steckschlitze und legt die losen
Trennwände dazu an.

1. Einen Bin mit mehreren Fächern nebeneinander auswählen.
2. **Trennwände** klicken.

{img("dividers", "Bin mit Steckschlitzen; eine Trennwand ist herausgezogen")}

Die Trennwände folgen Lage und Höhe des Bins und sparen Schöpfschräge und
Etikettenlasche aus. Sie sind so kurz, dass sie durch die Öffnung des
Stapelrands passen.
{table("Divider")}

### Duplizieren

Legt die ausgewählten Bins mit allen Einstellungen noch einmal an, jeweils
auf dem nächsten freien Feld. Ein Ausschnitt-Bin mit Werkzeug lässt sich
nicht duplizieren, weil er zu seinem Werkzeug gehört.

---

## 3 Vertiefung nach Foto

Aus einem Foto entsteht ein Bin mit Vertiefungen, die zu deinen Teilen passen.

### Das Foto

- Teile auf eine ebene Fläche legen, ein Lineal oder einen Meterstab daneben.
- Senkrecht von oben fotografieren, sonst verzerrt die Perspektive.
- Lineal und Oberkante der Teile sollten etwa auf gleicher Höhe liegen.

### Schritt 1: Maßstab einstellen

Über dem Foto liegt ein blaues Lineal mit zwei Griffen. Ziehe die Griffe auf
zwei Striche des Lineals im Foto und trage ein, wie viele Millimeter
dazwischen liegen. Die eingeblendeten Striche müssen dann auf denen im Foto
liegen. Je weiter die Griffe auseinander sind, desto genauer wird es.

{img("photo_scale", "Foto-Fenster mit eingestelltem Maßstab", 760, "jpg")}

{img("photo_ruler_close", "Hineingezoomt: die blauen Striche decken sich mit dem Lineal", 760, "jpg")}

Mit dem Mausrad zoomst du, mit gedrückter rechter Maustaste verschiebst du
das Bild.

### Schritt 2: Kontur nachfahren

Klicke rund um das Teil Punkt für Punkt. Der Startpunkt ist grün; ein Klick
in seiner Nähe schließt die Kontur. Punkte lassen sich nachträglich
verschieben.

{img("photo_outline", "Eine geschlossene Kontur", 760, "jpg")}

| Bedienelement | Wirkung |
|---|---|
| Kontur schließen | schließt die Form, wenn sie mindestens drei Punkte hat |
| Punkt zurück | entfernt den letzten Punkt bzw. öffnet eine geschlossene Kontur wieder |
| Kontur neu beginnen | löscht die Punkte des ausgewählten Objekts |
| Automatisch schließen am Startpunkt | Klick nahe am grünen Startpunkt schließt, statt einen Punkt zu setzen |
| Rundungen weich nachziehen | zieht Kurven durch die Punkte. Scharfe Ecken bleiben Ecken, lange Kanten bleiben gerade, und eine kurze Kante zwischen zwei langen wird zum Bogen. |
| Weiteres Objekt | beginnt die Kontur für ein weiteres Teil im selben Foto |
| Objekt löschen | entfernt das ausgewählte Objekt |

Für eng beieinander liegende Punkte hineinzoomen: In der Gesamtansicht trifft
ein Klick sonst leicht den Nachbarpunkt.

### Mehrere Teile in einem Foto

Die Liste zeigt alle Objekte mit Größe und Tiefe. Ein Klick auf eine Zeile
oder auf einen Punkt im Bild wählt das Objekt aus; das ausgewählte ist gelb,
die anderen orange. Die Tiefe gilt je Objekt.

{img("photo_several", "Vier Objekte in einem Foto", 760, "jpg")}

### Schritt 3: Vertiefung

| Feld | Bedeutung |
|---|---|
| Tiefe | wie tief das ausgewählte Objekt im Bin liegt |
| Luft ringsum | Zugabe um jedes Teil |
| Fingermulden, Breite | schneidet quer durch jede Vertiefung ein Langloch, in der Mitte des Teils und so tief wie die Vertiefung, damit sich das Teil greifen lässt |
| Ein gemeinsames Bin | alle Objekte kommen in ein Bin |
| Objekte zusammenrücken, Abstand | ohne Häkchen liegen die Objekte wie im Foto; mit Häkchen werden sie dicht zusammengerückt, der Abstand ist der Steg zwischen zwei Vertiefungen |
| Je Objekt ein eigenes Bin | jedes Objekt bekommt ein passend großes Bin |
| Danach Seitenfoto für die Unterseite | nur bei einem einzelnen Objekt, siehe unten |

### Das Ergebnis

{img("photo_result", "Draufsicht: vier Vertiefungen in einem Bin", 560)}

{img("photo_result_iso", "Dasselbe Bin schräg von oben")}

Das Bin ist ein Part-Design-Body. Im Baum stehen darunter je Objekt:

- **Umriss Objekt n**: eine Skizze mit dem Umriss samt Luftzugabe, als
  geschlossener Linienzug mit verknüpften Ecken.
- **Vertiefung Objekt n**: eine Tasche; ihre Länge ist die Tiefe.
- **Fingermulde Objekt n** und **Mulde Objekt n**, wenn Fingermulden
  eingeschaltet sind: eine Skizze mit einem Langloch und die Tasche dazu.
  Das Langloch ragt auf beiden Seiten 9 mm über das Teil hinaus, aber nie in
  den Rand des Bins.

Beides änderst du mit den gewohnten FreeCAD-Werkzeugen. Die Skizzen stehen
fest im Raum: Stellst du den Bin später höher oder verschiebst ihn, wandern
sie nicht mit.

### Seitenfoto für die Unterseite

Ein Foto von oben zeigt nur den Umriss. Mit einem zweiten Foto von der Seite
folgt die Vertiefung auch der Form in der Höhe, etwa einer gewölbten
Unterseite.

1. Im ersten Fenster **Danach Seitenfoto für die Unterseite** ankreuzen.
2. Das Seitenfoto wählen und das Profil einmal rundherum nachfahren.
3. Angeben, ob das Foto die lange oder die kurze Seite des Teils zeigt.

Ein Lineal braucht das Seitenfoto nicht: Die Länge des Teils ist aus dem
ersten Foto bekannt.

{img("photo_side", "Fenster für das Seitenprofil (als Platzhalter dient hier das Foto von oben)", 760, "jpg")}

{img("photo_side_result", "Aus Umriss und Seitenprofil entsteht ein Körper (hier angehoben gezeigt), der aus dem Bin ausgeschnitten wird")}

In diesem Fall entsteht ein Ausschnitt-Bin mit einem Konturkörper, weil eine
Tasche keine Form in der Höhe abbilden kann. Der Konturkörper bleibt
einstellbar:
{table("PhotoBody")}

---

## 4 Baseplates

### Baseplate

{img("baseplate", "Baseplates: Open (offen), Magnets (Magnete), Solid base (massiver Boden)")}
{table("Baseplate")}

Ein umlaufender Rand entsteht mit `RimHeight`:

{img("baseplate_rim", "Baseplate mit umlaufendem Rand")}

Die Ausführung `Weighted` ergibt einen mindestens 6,4 mm starken Boden mit
einer Tasche von 21,4 × 21,4 × 4 mm unter jeder Zelle, für Gewichte, die die
Platte an ihrem Platz halten. `ScrewTogether` setzt waagerechte
3,35-mm-Löcher in die Mitte jeder Zelle an den Außenkanten, sodass sich
nebeneinanderliegende Platten mit M3-Schrauben verbinden lassen; der Boden
wird dafür mindestens 6,75 mm stark. `MagnetStyle` wirkt wie bei den Bins
(ohne den seitlichen Einschub).

{img("baseplate_weighted", "Unterseite einer Baseplate für Gewichte mit Löchern zum Verschrauben")}

### Baseplate für Schublade

Fragt Innenbreite und Innentiefe der Schublade ab, berechnet die Rasterzahl
und füllt den Restplatz mit einem massiven Rand. Mit `AlignX` und `AlignY`
rückst du das Raster an eine Seite.

{img("baseplate_drawer", "Baseplate für eine Schublade von 300 × 200 mm", 560)}

Mit `PartialCells` wird der Restplatz mit angeschnittenen Rasterzellen statt
mit massivem Rand gefüllt. Das spart Material; ganze Bins passen weiterhin
nur auf die ganzen Felder.

{img("baseplate_partial", "Dieselbe Schublade mit angeschnittenen Zellen im Rand", 560)}

### Freie Felder füllen

Füllt alle freien Felder der ausgewählten Baseplate mit Bins. Du gibst die
größte Kantenlänge und die Höhe vor; es entstehen möglichst große Rechtecke.

{img("fill_cells", "Baseplate, auf der die Lücken mit Bins gefüllt wurden")}

### Baseplate zerlegen

Teilt die ausgewählte Baseplate an Rasterlinien in Stücke, die aufs Druckbett
passen (`BedX` und `BedY`). Die Stücke heißen A1, A2, B1 und so weiter und
liegen in einer eigenen Gruppe; das Original wird ausgeblendet.

{img("baseplate_split", "Baseplate mit Boden, in vier Stücke zerlegt (auseinandergerückt gezeigt): große Schwalbenschwanz-Verbinder im Boden", 620)}

{img("baseplate_split_open", "Offene Baseplate: kleine Verbinder in den Stegen an den Rasterkreuzungen", 620)}

Die kleinen Verbinder offener Platten haben nur 1,8 mm Halsbreite; in einem
Probedruck auf einem Bambu Lab H2D haben sie gehalten. Stücke, die nur ein Feld breit sind,
bekommen an dieser Kante keinen Verbinder.

`SplitConnector` wählt die Verbindung der Stücke:

| Wert | Bedeutung |
|---|---|
| Dovetail | angeformte Schwalbenschwänze wie oben gezeigt |
| Butterfly | Taschen in beiden Stücken und lose Doppelschwalbenschwänze, die von unten eingedrückt werden. Der Verbinder kommt einmal als eigenes Teil dazu; sein Name nennt die Stückzahl zum Drucken |
| None | glatte Kanten |

Mit `ScrewTogether` bekommen die Schnittkanten statt der Verbinder
waagerechte Schraubenlöcher, eines in der Mitte jedes Felds.

{img("baseplate_split_butterfly", "Unterseite zweier Stücke mit Taschen für Doppelschwalbenschwänze; davor liegt der lose Verbinder", 620)}

---

## 5 Sonstige Funktionen

### In Part Design bearbeiten

Part Design arbeitet nur an Bodys. Der Befehl legt um das ausgewählte
Gridfinity-Teil einen Body, aktiviert ihn und wechselt zu Part Design. Dort
bringst du eigene Skizzen, Taschen und Aufsätze an.

{img("part_design", "Bin mit zwei eigenen Taschen aus Part Design")}

- Der Body hängt am Teil: Änderst du später Felder oder Höhe, rechnen deine
  eigenen Formen neu.
- Das ursprüngliche Teil wird ausgeblendet, bleibt aber einstellbar.
- Über **Zurück zu Gridfinity Studio** in der Part-Design-Leiste „Helper
  Features“ kommst du zurück.
- Erst platzieren, dann bearbeiten: Wird das Teil nachträglich verschoben,
  wandern deine Skizzen nicht mit.

### Bins anordnen

Stellt die ausgewählten Bins (oder alle) lückenlos ins Raster. Ist eine
Baseplate mit ausgewählt oder genau eine vorhanden, landen sie darauf.
Ausschnitt-Bins mit Werkzeug bleiben stehen.

### Druckliste

Legt eine Tabelle „Druckliste“ an: je Teil Name, Typ, Raster, Maße, Volumen
und das Gewicht bei massivem Druck in PLA. In Part Design bearbeitete Teile
werden mit ihren eigenen Taschen gemessen.

### Teile exportieren

Speichert jedes Teil als eigene Datei im Format STL, 3MF oder STEP. Ohne
Auswahl werden alle Gridfinity-Teile exportiert; bei zerlegten Baseplates die
Stücke statt des Originals, bei bearbeiteten Teilen der Body.

---

## 6 KI-Zugang (MCP)

Über das [Model Context Protocol](https://modelcontextprotocol.io) kann ein
KI-Programm wie Claude Code Gridfinity Studio bedienen: Teile anlegen und vor
allem im Foto-Fenster mithelfen, also Maßstab und Konturen vorschlagen, das
Ergebnis ansehen und korrigieren.

### Einrichten

1. In FreeCAD in der Leiste „Gridfinity Sonstiges“ auf **KI-Zugang (MCP)**
   klicken. FreeCAD fragt erst nach und nennt, was ein verbundenes
   KI-Programm tun kann und welche Daten an es gehen. Nach deinem Ja ist der
   Zugang an, bis du ihn ausschaltest oder FreeCAD beendest.
2. Den Server einmalig im KI-Programm eintragen. Für Claude Code:

```bash
claude mcp add gridfinity-studio -- python3 /PFAD/ZU/GridfinityStudio/mcp/server.py
```

Für andere Programme lautet der Eintrag sinngemäß:

{MCP_JSON}

Der Server braucht nur die Python-Standardbibliothek.

### Sicherheit

- Der Zugang ist aus, bis du ihn einschaltest, und nach jedem Start von
  FreeCAD wieder aus.
- Er lauscht nur auf dem eigenen Rechner (127.0.0.1).
- Er verlangt ein Kennwort, das bei jedem Einschalten neu ausgewürfelt und in
  einer nur für dich lesbaren Datei abgelegt wird.
- Er führt keinen fremden Code aus. Möglich sind nur die Befehle der Tabelle
  unten.
- Zwei dieser Befehle arbeiten mit einem Pfad, den die KI nennt: ein Foto
  öffnen und Teile in einen Ordner exportieren. Dein KI-Programm fragt dich,
  bevor es ein Werkzeug aufruft; stelle es nicht so ein, dass es diese
  Werkzeuge von selbst erlaubt.
- Auf alles außerhalb des Protokolls (keine gültige Anfrage, falsches
  Kennwort, unbekannter Befehl) folgt eine Fehlermeldung, dann wird die
  Verbindung geschlossen.
- Bilder der 3D-Ansicht landen in einem privaten Ordner in den Benutzerdaten
  von FreeCAD und werden sofort gelöscht, nie im gemeinsamen Temp-Ordner.
- Das Addon selbst schickt nichts ins Internet. Ob das KI-Programm Bilder an
  einen Dienst überträgt, hängt von diesem Programm ab.

### Werkzeuge

| Werkzeug | Wirkung |
|---|---|
{tools}

Koordinaten im Foto sind Bildpunkte, Ursprung oben links. Du siehst das
Foto-Fenster die ganze Zeit und kannst jederzeit von Hand eingreifen.

Die Tiefe eines Teils erkennt eine KI aus einem Foto von oben nicht; sie muss
danach fragen oder du gibst sie vor.

---

## 7 Grenzen und bekannte Eigenheiten

- **Erprobung:** Die Geometrie ist durch automatische Tests geprüft (gültige
  Körper, Maße, Passung von Bin, Baseplate und Deckel im Rechner). Ein
  Testsatz wurde auf einem Bambu Lab H2D gedruckt, passt und funktioniert:
  Bin, Deckel und offene Baseplate mit ihren kleinen Verbindern; Magnetlöcher mit Quetschrippen, seitlichem Einschub und stützenfrei druckbare Magnet-Schrauben-Löcher; Schiebedeckel; Aufnahme für Klick-Etiketten; L-förmiger Bin mit Sparboden; Bin mit halbem Feld; Baseplate mit Boden und losen Doppelschwalbenschwänzen. Die Lochmaße der Halter, Vertiefungen nach Foto, Wandmuster sowie die
  Baseplate für Gewichte und die verschraubbare Baseplate sind nicht
  gedruckt.
- **Keine Hinterschnitte:** Vertiefungen müssen nach oben offen sein.
- **Gestufte Rundungen:** Einlegetaschen für beliebige Körper und für
  Seitenprofile entstehen in bis zu acht Stufen und werden nach oben je Stufe
  0,08 mm weiter.
- **Feste Lage von Skizzen:** Skizzen aus dem Foto und eigene Skizzen aus Part
  Design wandern nicht mit, wenn der Bin verschoben wird.
- **Fotos:** Die Genauigkeit hängt davon ab, wie senkrecht fotografiert und
  wie sorgfältig geklickt wurde. In einem Testbild wich der Maßstab zwischen
  zwei Linealen um knapp 1 % ab.
- **macOS, Einstellungen beim Beenden:** Manche FreeCAD-Versionen schreiben
  unter macOS beim Beenden ihre Einstellungen nicht und stürzen zuletzt ab;
  Fenster- und Leistenanordnung gehen dann verloren. Das Addon sichert die
  Einstellungen deshalb beim Beenden selbst und beendet den Prozess danach
  sofort. Abschalten: in den FreeCAD-Parametern unter
  `BaseApp/Preferences/Mod/GridfinityStudio` den Wert `SaveSettingsOnExit`
  auf `false` setzen.
- **Zurück-Knopf in Part Design:** Das Addon fügt der Part-Design-Leiste
  „Helper Features“ einen Knopf hinzu.
- **Ältere Dateien:** Dateien aus Versionen bis 0.11 haben deutsche
  Auswahlwerte. Sie werden beim Öffnen in die englischen umgesetzt.

---

*Dieses Addon wurde mit Claude programmiert.
Näheres steht in der [README](../README.de.md).*
"""


for lang, name in (("en", "Manual.md"), ("de", "Handbuch.md")):
    text = build(lang)
    path = os.path.join(ROOT, "docs", name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("written:", name, len(text), "chars,", text.count("<picture>"),
          "pictures")
