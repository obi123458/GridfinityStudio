# Gridfinity Studio – Manual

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/toolbar_bins.png"><img src="images/en/light/toolbar_bins.png" alt="Toolbar “Gridfinity Bins”" width="420"></picture>

*Toolbar “Gridfinity Bins”* ([light](images/en/light/toolbar_bins.png) · [dark](images/en/dark/toolbar_bins.png))

From the left: Bin, Parts bin, Hole bin, Holder, Cutout bin, Pocket from
photo, Lid, Dividers, Duplicate.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/toolbar_baseplate.png"><img src="images/en/light/toolbar_baseplate.png" alt="Toolbar “Gridfinity Baseplate”" width="200"></picture>

*Toolbar “Gridfinity Baseplate”* ([light](images/en/light/toolbar_baseplate.png) · [dark](images/en/dark/toolbar_baseplate.png))

From the left: Baseplate, Baseplate for drawer, Fill free cells, Split
baseplate.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/toolbar_other.png"><img src="images/en/light/toolbar_other.png" alt="Toolbar “Gridfinity Other”" width="700"></picture>

*Toolbar “Gridfinity Other”* ([light](images/en/light/toolbar_other.png) · [dark](images/en/dark/toolbar_other.png))

From the left: Edit in Part Design, Arrange bins, Print list, Export parts,
AI access (MCP).

### The quick panel

After a part is created, a panel for the most important sizes opens at once.
Every change rebuilds the part.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/quick_panel.png"><img src="images/en/light/quick_panel.png" alt="Quick panel of a bin" width="420"></picture>

*Quick panel of a bin* ([light](images/en/light/quick_panel.png) · [dark](images/en/dark/quick_panel.png))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/window_quick_panel.png"><img src="images/en/light/window_quick_panel.png" alt="FreeCAD with the quick panel open" width="760"></picture>

*FreeCAD with the quick panel open* ([light](images/en/light/window_quick_panel.png) · [dark](images/en/dark/window_quick_panel.png))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin.png"><img src="images/en/light/bin.png" alt="Bin of 2 × 1 cells and 3 units height" width="640"></picture>

*Bin of 2 × 1 cells and 3 units height* ([light](images/en/light/bin.png) · [dark](images/en/dark/bin.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_compartments.png"><img src="images/en/light/bin_compartments.png" alt="Bin with 3 × 2 compartments, scoop, label tabs and engraved label text" width="640"></picture>

*Bin with 3 × 2 compartments, scoop, label tabs and engraved label text* ([light](images/en/light/bin_compartments.png) · [dark](images/en/dark/bin_compartments.png))

**Size**

| Property | Meaning | Default |
|---|---|---|
| `Filled` | Fill solid instead of hollowing out | no |
| `GridSize` | Grid size, standard 42 mm (21 mm for half grid) | 42 mm |
| `HalfX` | Half a cell more in width, for example 2.5 instead of 2 | no |
| `HalfY` | Half a cell more in depth | no |
| `HeightUnits` | Height in 7 mm units, without stacking lip | 3 |
| `LipStyle` | Normal: full lip with a support chamfer. Slim: only as thick as the wall, wider opening, slightly less hold when stacking. Sliding lid: rim with a guide for a sliding lid, not stackable<br>Choices: `Normal`, `Slim`, `Sliding lid` | Normal |
| `SkipCells` | Cells the bin leaves out, for L, T or U shapes. Written as column,row counted from 1 at the front left, for example "3,2; 3,3" or as a range "2-3,2" | empty |
| `StackingLip` | Stacking lip on top | yes |
| `UnitsX` | Width in grid units | 2 |
| `UnitsY` | Depth in grid units | 1 |

**Compartments and extras**

| Property | Meaning | Default |
|---|---|---|
| `CompartmentsX` | Compartments side by side | 1 |
| `CompartmentsY` | Compartments front to back | 1 |
| `CustomSplitX` | Custom positions of the side-by-side dividers in percent of the inner width, for example 25 and 60. Empty = even | empty |
| `CustomSplitY` | Custom positions of the front-to-back dividers in percent of the inner depth. Empty = even | empty |
| `CutoutDepth` | Depth of the finger cutout | 12 mm |
| `CutoutWalls` | Which walls get the finger cutout<br>Choices: `Front`, `Back`, `Left`, `Right`, `Front and back`, `Left and right`, `All` | Front |
| `CutoutWidth` | Width of the finger cutout | 20 mm |
| `DividerSlots` | Slots instead of fixed side-by-side dividers. The command Dividers creates the loose dividers | no |
| `DividerThickness` | Thickness of the dividers | 1.2 mm |
| `FrontCutout` | Finger cutout in the wall, see CutoutWalls | no |
| `LabelDepth` | Depth of the tab | 12 mm |
| `LabelSocket` | Socket for click-in labels (Cullenect, 36 x 11 x 1.2 mm) in every tab that is wide enough. The tab becomes at least 14.7 mm deep for this; LabelText is dropped | no |
| `LabelTab` | Label tab at the back wall of each compartment<br>Choices: `None`, `Full width`, `Left`, `Center`, `Right` | None |
| `LabelText` | Engraving on the tab. Separate several compartments with ; for example M3;M4;M5. For the font see TextFont | empty |
| `LabelTextSize` | Font height on the tab; reduced if necessary | 6 mm |
| `LabelWidth` | Width of the tab (not for Full width) | 20 mm |
| `ScoopRadius` | Radius of the scoop at the front wall, 0 = off | 0 mm |

**Magnets and screws**

| Property | Meaning | Default |
|---|---|---|
| `HolesCornersOnly` | Holes only at the four outer corners | no |
| `MagnetDepth` | Magnet hole depth | 2.4 mm |
| `MagnetDiameter` | Magnet hole diameter | 6.5 mm |
| `MagnetStyle` | Plain: smooth hole for gluing. Crush ribs: the magnet is pressed in. Chamfered: chamfer at the opening. Side insert: the magnet is pushed into the foot from the side and cannot fall out<br>Choices: `Plain`, `Crush ribs`, `Chamfered`, `Side insert` | Plain |
| `Magnets` | Magnet holes in the base | no |
| `PrintableHoles` | Bridging steps between magnet and screw hole so the transition prints without supports | no |
| `ScrewDepth` | Screw hole depth | 6 mm |
| `ScrewDiameter` | Screw hole diameter | 3 mm |
| `Screws` | Screw holes in the base | no |

**Walls**

| Property | Meaning | Default |
|---|---|---|
| `EfficientFloor` | Efficient floor: the interior reaches down into the feet. Saves material and print time; the floor is no longer flat | no |
| `FloorThickness` | Floor thickness above the foot profile | 2.25 mm |
| `PatternGap` | Web between the pattern holes | 2 mm |
| `PatternSize` | Size of a pattern hole across flats | 8 mm |
| `PatternStyle` | Shape of the holes in the wall pattern<br>Choices: `Honeycomb`, `Grid`, `Slots` | Honeycomb |
| `WallPattern` | Pattern of holes in the walls (saves material) | no |
| `WallThickness` | Thickness of the outer wall | 1.2 mm |

**Text**

| Property | Meaning | Default |
|---|---|---|
| `Text` | Engraving in the front wall, empty = none | empty |
| `TextFont` | Font file (.ttf or .otf) | Arial.ttf |
| `TextSize` | Font height | 8 mm |

#### Half cells and L shapes

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_shapes.png"><img src="images/en/light/bin_shapes.png" alt="From the left: L-shaped bin with a 2 × 2 bin in its corner, U-shaped bin, bin of 2.5 × 1.5 cells" width="640"></picture>

*From the left: L-shaped bin with a 2 × 2 bin in its corner, U-shaped bin, bin of 2.5 × 1.5 cells* ([light](images/en/light/bin_shapes.png) · [dark](images/en/dark/bin_shapes.png))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_lip.png"><img src="images/en/light/bin_lip.png" alt="From the left: stacking lip Normal, Slim, none" width="640"></picture>

*From the left: stacking lip Normal, Slim, none* ([light](images/en/light/bin_lip.png) · [dark](images/en/dark/bin_lip.png))

`Normal` is the full lip with a support chamfer below it. `Slim` keeps only
the wall thickness; this gives a wider opening but slightly less hold when
stacking. `Sliding lid` makes a rim with a guide on the left, right and back
for a lid that is pushed in from the front (see **Lid**); such a bin cannot
be stacked and must be rectangular.

#### Custom compartment split

With `CustomSplitX` and `CustomSplitY` you place the dividers yourself, in
percent of the inner width or depth. The values 20 and 70 give three
compartments of 20 %, 50 % and 30 % of the width.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_custom_split.png"><img src="images/en/light/bin_custom_split.png" alt="Custom split: dividers at 20 % and 70 % of the width, 35 % of the depth" width="520"></picture>

*Custom split: dividers at 20 % and 70 % of the width, 35 % of the depth* ([light](images/en/light/bin_custom_split.png) · [dark](images/en/dark/bin_custom_split.png))

#### Wall pattern

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_patterns.png"><img src="images/en/light/bin_patterns.png" alt="Wall patterns: Honeycomb, Grid, Slots" width="640"></picture>

*Wall patterns: Honeycomb, Grid, Slots* ([light](images/en/light/bin_patterns.png) · [dark](images/en/dark/bin_patterns.png))

The pattern saves material. It is left out on the front wall if there is a
scoop, a finger cutout or a text there, and on the back wall if there are
label tabs.

#### Finger cutout and text

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_cutout.png"><img src="images/en/light/bin_cutout.png" alt="Finger cutout in the front wall" width="640"></picture>

*Finger cutout in the front wall* ([light](images/en/light/bin_cutout.png) · [dark](images/en/dark/bin_cutout.png))

`FrontCutout` switches the finger cutout on, `CutoutWalls` chooses the walls:
front, back, left, right, both of a pair, or all four.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_cutout_all.png"><img src="images/en/light/bin_cutout_all.png" alt="Finger cutouts in all four walls" width="520"></picture>

*Finger cutouts in all four walls* ([light](images/en/light/bin_cutout_all.png) · [dark](images/en/dark/bin_cutout_all.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_text.png"><img src="images/en/light/bin_text.png" alt="Engraving in the front wall" width="520"></picture>

*Engraving in the front wall* ([light](images/en/light/bin_text.png) · [dark](images/en/dark/bin_text.png))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_label_socket.png"><img src="images/en/light/bin_label_socket.png" alt="Label tabs with sockets for click-in labels" width="520"></picture>

*Label tabs with sockets for click-in labels* ([light](images/en/light/bin_label_socket.png) · [dark](images/en/dark/bin_label_socket.png))

#### Magnets and screws

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_magnets.png"><img src="images/en/light/bin_magnets.png" alt="Underside with magnet and screw holes" width="640"></picture>

*Underside with magnet and screw holes* ([light](images/en/light/bin_magnets.png) · [dark](images/en/dark/bin_magnets.png))

`Magnets` and `Screws` can also be ticked in the quick panel. `MagnetStyle`
chooses the shape of the magnet holes:

| Value | Meaning |
|---|---|
| Plain | smooth hole, the magnet is glued in |
| Crush ribs | eight small ribs narrow the hole by 0.6 mm; the magnet is pressed in and holds without glue |
| Chamfered | a 0.8 mm chamfer at the opening makes inserting easier |
| Side insert | the magnet is pushed into the foot from the side and sits behind a 0.4 mm skin, so it cannot be pulled out; a small hole underneath lets you push it out again |

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_magnet_styles.png"><img src="images/en/light/bin_magnet_styles.png" alt="Magnet holes from the left: Plain, Crush ribs, Chamfered, Side insert" width="640"></picture>

*Magnet holes from the left: Plain, Crush ribs, Chamfered, Side insert* ([light](images/en/light/bin_magnet_styles.png) · [dark](images/en/dark/bin_magnet_styles.png))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/bin_efficient.png"><img src="images/en/light/bin_efficient.png" alt="Bin with efficient floor" width="520"></picture>

*Bin with efficient floor* ([light](images/en/light/bin_efficient.png) · [dark](images/en/dark/bin_efficient.png))

### Parts bin

A bin with three compartments, scoop and label tab as a ready-made template.
It has the same properties as the bin.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/parts_bin.png"><img src="images/en/light/parts_bin.png" alt="Parts bin" width="640"></picture>

*Parts bin* ([light](images/en/light/parts_bin.png) · [dark](images/en/dark/parts_bin.png))

### Hole bin

A solid bin with a grid of holes, for bits, pens or drill bits.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/hole_bin.png"><img src="images/en/light/hole_bin.png" alt="Hole bins: Round, Hexagon, Square and Rectangle (slots)" width="640"></picture>

*Hole bins: Round, Hexagon, Square and Rectangle (slots)* ([light](images/en/light/hole_bin.png) · [dark](images/en/dark/hole_bin.png))

**Size**

| Property | Meaning | Default |
|---|---|---|
| `GridSize` | Grid size, standard 42 mm (21 mm for half grid) | 42 mm |
| `HalfX` | Half a cell more in width, for example 2.5 instead of 2 | no |
| `HalfY` | Half a cell more in depth | no |
| `HeightUnits` | Height in 7 mm units, without stacking lip | 3 |
| `LipStyle` | Normal: full lip with a support chamfer. Slim: only as thick as the wall, wider opening, slightly less hold when stacking. Sliding lid: rim with a guide for a sliding lid, not stackable<br>Choices: `Normal`, `Slim`, `Sliding lid` | Normal |
| `StackingLip` | Stacking lip on top | yes |
| `UnitsX` | Width in grid units | 2 |
| `UnitsY` | Depth in grid units | 1 |

**Holes**

| Property | Meaning | Default |
|---|---|---|
| `HoleDepth` | Depth of the holes from the top | 12 mm |
| `HoleShape` | Shape of the holes<br>Choices: `Round`, `Square`, `Hexagon`, `Rectangle` | Round |
| `HoleSize` | Diameter or size across flats; for Rectangle the width | 10 mm |
| `HoleSizeY` | Depth of the hole in y, only for Rectangle | 5 mm |
| `HoleSpacing` | Web between the holes | 2 mm |
| `HolesX` | Number side by side, 0 = as many as fit | 0 |
| `HolesY` | Number front to back, 0 = as many as fit | 0 |

**Magnets and screws**

| Property | Meaning | Default |
|---|---|---|
| `HolesCornersOnly` | Holes only at the four outer corners | no |
| `MagnetDepth` | Magnet hole depth | 2.4 mm |
| `MagnetDiameter` | Magnet hole diameter | 6.5 mm |
| `MagnetStyle` | Plain: smooth hole for gluing. Crush ribs: the magnet is pressed in. Chamfered: chamfer at the opening. Side insert: the magnet is pushed into the foot from the side and cannot fall out<br>Choices: `Plain`, `Crush ribs`, `Chamfered`, `Side insert` | Plain |
| `Magnets` | Magnet holes in the base | no |
| `PrintableHoles` | Bridging steps between magnet and screw hole so the transition prints without supports | no |
| `ScrewDepth` | Screw hole depth | 6 mm |
| `ScrewDiameter` | Screw hole diameter | 3 mm |
| `Screws` | Screw holes in the base | no |

**Walls**

| Property | Meaning | Default |
|---|---|---|
| `FloorThickness` | Floor thickness above the foot profile | 2.25 mm |
| `WallThickness` | Thickness of the outer wall | 1.2 mm |

### Holder

The command asks what the holder is for and creates a matching hole bin. The
hole sizes are the nominal size plus about 0.4 to 0.5 mm clearance; they
have not been tried on real parts. Print a test piece before a large print.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/holders.png"><img src="images/en/light/holders.png" alt="Holders for AA batteries, bits, SD cards and pens" width="640"></picture>

*Holders for AA batteries, bits, SD cards and pens* ([light](images/en/light/holders.png) · [dark](images/en/dark/holders.png))

| Holder | Hole shape | Hole size | Hole depth | Bin height |
|---|---|---|---|---|
| AA batteries | `Round` | 14.9 mm | 20 mm | 28 mm |
| AAA batteries | `Round` | 10.9 mm | 18 mm | 28 mm |
| 18650 cells | `Round` | 18.8 mm | 25 mm | 35 mm |
| 9 V batteries | `Rectangle` | 26.9 × 17.9 mm | 20 mm | 28 mm |
| 1/4 inch bits | `Hexagon` | 6.7 mm | 10 mm | 21 mm |
| SD cards | `Rectangle` | 24.6 × 2.6 mm | 16 mm | 28 mm |
| microSD cards | `Rectangle` | 11.5 × 1.3 mm | 8 mm | 21 mm |
| USB sticks | `Rectangle` | 12.6 × 5 mm | 11 mm | 21 mm |
| Pens | `Round` | 11 mm | 30 mm | 42 mm |

Every holder is an ordinary hole bin: hole size, count and bin size can be
changed afterwards.

### Cutout bin

A solid bin from which other bodies are cut out, for example an imported
STEP or STL model of a tool.

1. Select the body in the document.
2. Click **Cutout bin**.

The bin is sized so that the body fits and is placed around it. It is linked
to the body: move the body and the bin is rebuilt.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/cutout_bin.png"><img src="images/en/light/cutout_bin.png" alt="Cutout bin with the tool shown half transparent" width="640"></picture>

*Cutout bin with the tool shown half transparent* ([light](images/en/light/cutout_bin.png) · [dark](images/en/dark/cutout_bin.png))

**Size**

| Property | Meaning | Default |
|---|---|---|
| `GridSize` | Grid size, standard 42 mm (21 mm for half grid) | 42 mm |
| `HalfX` | Half a cell more in width, for example 2.5 instead of 2 | no |
| `HalfY` | Half a cell more in depth | no |
| `HeightUnits` | Height in 7 mm units, without stacking lip | 4 |
| `LipStyle` | Normal: full lip with a support chamfer. Slim: only as thick as the wall, wider opening, slightly less hold when stacking. Sliding lid: rim with a guide for a sliding lid, not stackable<br>Choices: `Normal`, `Slim`, `Sliding lid` | Normal |
| `StackingLip` | Stacking lip on top | yes |
| `UnitsX` | Width in grid units | 2 |
| `UnitsY` | Depth in grid units | 1 |

**Cutout**

| Property | Meaning | Default |
|---|---|---|
| `Clearance` | Clearance around the tool | 0.4 mm |
| `FingerScoops` | Finger scoop across every cutout so the part can be gripped | no |
| `FingerWidth` | Width of the finger scoop | 20 mm |
| `OpenToTop` | Open the cutout to the top so the part can be laid in | yes |
| `Tools` | Bodies whose shape is cut out of the bin. They stay where they are in the document. | empty |

**Magnets and screws**

| Property | Meaning | Default |
|---|---|---|
| `HolesCornersOnly` | Holes only at the four outer corners | no |
| `MagnetDepth` | Magnet hole depth | 2.4 mm |
| `MagnetDiameter` | Magnet hole diameter | 6.5 mm |
| `MagnetStyle` | Plain: smooth hole for gluing. Crush ribs: the magnet is pressed in. Chamfered: chamfer at the opening. Side insert: the magnet is pushed into the foot from the side and cannot fall out<br>Choices: `Plain`, `Crush ribs`, `Chamfered`, `Side insert` | Plain |
| `Magnets` | Magnet holes in the base | no |
| `PrintableHoles` | Bridging steps between magnet and screw hole so the transition prints without supports | no |
| `ScrewDepth` | Screw hole depth | 6 mm |
| `ScrewDiameter` | Screw hole diameter | 3 mm |
| `Screws` | Screw holes in the base | no |

**Walls**

| Property | Meaning | Default |
|---|---|---|
| `FloorThickness` | Floor thickness above the foot profile | 2.25 mm |
| `WallThickness` | Thickness of the outer wall | 1.2 mm |

With `OpenToTop` the result is a pocket the part can be laid into: at every
height it includes everything the body occupies there and below, so the part
can be inserted from above. The pocket is approximated in up to eight steps.

`FingerScoops` cuts a slot of `FingerWidth` across every body, at the middle
of its longer side, down to the bottom of the pocket, so the part can be
gripped with two fingers.

### Lid

A flat lid that fits into the stacking lip. If a bin is selected, the lid
takes its size and is placed above it.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/lid.png"><img src="images/en/light/lid.png" alt="Lid with grip hole above a bin" width="640"></picture>

*Lid with grip hole above a bin* ([light](images/en/light/lid.png) · [dark](images/en/dark/lid.png))

**Size**

| Property | Meaning | Default |
|---|---|---|
| `GridSize` | Grid size | 42 mm |
| `GripDiameter` | Grip hole diameter | 20 mm |
| `GripHole` | Grip hole in the middle | no |
| `HalfX` | Half a cell more in width, for example 2.5 instead of 2 | no |
| `HalfY` | Half a cell more in depth | no |
| `Play` | Play to the stacking lip per side | 0.25 mm |
| `SkipCells` | Cells left out as for the bin, for lids on L, T or U shaped bins | empty |
| `Sliding` | Sliding lid for a bin with LipStyle Sliding lid. It is pushed into the guide from the front | no |
| `UnitsX` | Width in grid units | 2 |
| `UnitsY` | Depth in grid units | 1 |

For a bin with `LipStyle` = `Sliding lid` the command makes a sliding lid
(`Sliding`): a plate 2 mm thick that runs in the guide of the rim and has a
grip bar at the front. The guide is 2.2 mm high, and the lid is 0.2 mm
narrower on each side (`Play`).

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/lid_sliding.png"><img src="images/en/light/lid_sliding.png" alt="Bin with sliding lid, pulled out halfway" width="640"></picture>

*Bin with sliding lid, pulled out halfway* ([light](images/en/light/lid_sliding.png) · [dark](images/en/dark/lid_sliding.png))

### Dividers

Turns the fixed dividers of a bin into slots and creates the loose dividers
for them.

1. Select a bin with several compartments side by side.
2. Click **Dividers**.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/dividers.png"><img src="images/en/light/dividers.png" alt="Bin with slots; one divider is pulled out" width="640"></picture>

*Bin with slots; one divider is pulled out* ([light](images/en/light/dividers.png) · [dark](images/en/dark/dividers.png))

The dividers follow the position and height of the bin and leave out the
scoop and the label tab. They are short enough to pass through the opening
of the stacking lip.

**Divider**

| Property | Meaning | Default |
|---|---|---|
| `Bin` | Bin the divider belongs to | – |
| `Play` | Clearance to the front and back wall | 0.15 mm |
| `Slot` | Number of the slot, starting at 0 | 0 |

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_scale.jpg"><img src="images/en/light/photo_scale.jpg" alt="Photo window with the scale set" width="760"></picture>

*Photo window with the scale set* ([light](images/en/light/photo_scale.jpg) · [dark](images/en/dark/photo_scale.jpg))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_ruler_close.jpg"><img src="images/en/light/photo_ruler_close.jpg" alt="Zoomed in: the blue marks match the ruler" width="760"></picture>

*Zoomed in: the blue marks match the ruler* ([light](images/en/light/photo_ruler_close.jpg) · [dark](images/en/dark/photo_ruler_close.jpg))

Zoom with the mouse wheel; move the image with the right mouse button held.

### Step 2: Trace the outline

Click around the part point by point. The start point is green; a click near
it closes the outline. Points can be moved afterwards.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_outline.jpg"><img src="images/en/light/photo_outline.jpg" alt="A closed outline" width="760"></picture>

*A closed outline* ([light](images/en/light/photo_outline.jpg) · [dark](images/en/dark/photo_outline.jpg))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_several.jpg"><img src="images/en/light/photo_several.jpg" alt="Four objects in one photo" width="760"></picture>

*Four objects in one photo* ([light](images/en/light/photo_several.jpg) · [dark](images/en/dark/photo_several.jpg))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_result.png"><img src="images/en/light/photo_result.png" alt="Top view: four pockets in one bin" width="560"></picture>

*Top view: four pockets in one bin* ([light](images/en/light/photo_result.png) · [dark](images/en/dark/photo_result.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_result_iso.png"><img src="images/en/light/photo_result_iso.png" alt="The same bin seen from above at an angle" width="640"></picture>

*The same bin seen from above at an angle* ([light](images/en/light/photo_result_iso.png) · [dark](images/en/dark/photo_result_iso.png))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_side.jpg"><img src="images/en/light/photo_side.jpg" alt="Window for the side profile (the photo from above serves as a placeholder here)" width="760"></picture>

*Window for the side profile (the photo from above serves as a placeholder here)* ([light](images/en/light/photo_side.jpg) · [dark](images/en/dark/photo_side.jpg))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/photo_side_result.png"><img src="images/en/light/photo_side_result.png" alt="Outline and side profile give a body (shown lifted here) that is cut out of the bin" width="640"></picture>

*Outline and side profile give a body (shown lifted here) that is cut out of the bin* ([light](images/en/light/photo_side_result.png) · [dark](images/en/dark/photo_side_result.png))

In this case the result is a cutout bin with an outline body, because a
pocket cannot follow a shape in height. The outline body stays adjustable:

**Outline**

| Property | Meaning | Default |
|---|---|---|
| `Height` | Height of the body if there is no side profile | 10 mm |
| `Outline` | Points of the outline seen from above, in mm | empty |
| `Smooth` | Draw the outline softly; sharp corners stay corners | no |

**Side profile**

| Property | Meaning | Default |
|---|---|---|
| `MirrorProfile` | Swap left and right of the profile if the part lies the other way round | no |
| `Profile` | Points of the profile seen from the side; empty = straight prism | empty |
| `ProfileAlong` | Which side of the part the side photo shows<br>Choices: `Long side`, `Short side` | Long side |
| `SmoothProfile` | Draw the profile softly; sharp corners stay corners | no |

---

## 4 Baseplates

### Baseplate

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate.png"><img src="images/en/light/baseplate.png" alt="Baseplates: Open, Magnets, Solid base" width="640"></picture>

*Baseplates: Open, Magnets, Solid base* ([light](images/en/light/baseplate.png) · [dark](images/en/dark/baseplate.png))

**Size**

| Property | Meaning | Default |
|---|---|---|
| `GridSize` | Grid size | 42 mm |
| `RimHeight` | Height of a rim around the plate above its top, 0 = none | 0 mm |
| `RimThickness` | Thickness of the rim | 2 mm |
| `UnitsX` | Width in grid units | 4 |
| `UnitsY` | Depth in grid units | 4 |

**Drawer**

| Property | Meaning | Default |
|---|---|---|
| `AlignX` | Where the grid moves to across the width<br>Choices: `Center`, `Left`, `Right` | Center |
| `AlignY` | Where the grid moves to across the depth<br>Choices: `Center`, `Front`, `Back` | Center |
| `DrawerClearance` | Clearance to the drawer wall per side | 0.5 mm |
| `DrawerDepth` | Inner depth of the drawer. Above 0 the number of cells is worked out | 0 mm |
| `DrawerWidth` | Inner width of the drawer. Above 0 the number of cells is worked out | 0 mm |
| `FillPadding` | Fill the remaining space with a solid border | yes |
| `PartialCells` | Fill the remaining space with cut-off grid cells instead of a solid border (needs FillPadding) | no |

**Base**

| Property | Meaning | Default |
|---|---|---|
| `BaseThickness` | Thickness of the base slab under the grid | 4 mm |
| `MagnetDepth` | Magnet hole depth | 2.4 mm |
| `MagnetDiameter` | Magnet hole diameter | 6.5 mm |
| `MagnetStyle` | Plain: smooth hole for gluing. Crush ribs: the magnet is pressed in. Chamfered: chamfer at the opening<br>Choices: `Plain`, `Crush ribs`, `Chamfered` | Plain |
| `ScrewDiameter` | Screw hole diameter | 3.2 mm |
| `ScrewTogether` | Horizontal 3.35 mm holes in the outer edges to join several plates with M3 screws. The base becomes at least 6.75 mm thick for this | no |
| `Style` | Type of base<br>Choices: `Open`, `Magnets`, `Screws`, `Magnets and screws`, `Solid base`, `Weighted` | Open |

**Print bed**

| Property | Meaning | Default |
|---|---|---|
| `BedX` | Usable print bed width for splitting | 256 mm |
| `BedY` | Usable print bed depth for splitting | 256 mm |
| `SplitConnector` | How the pieces are joined when splitting. Dovetail: moulded dovetails. Butterfly: pockets in both pieces and loose double dovetails pressed in from below. None: plain edges. With ScrewTogether there are screw holes instead<br>Choices: `Dovetail`, `Butterfly`, `None` | Dovetail |

A rim around the plate is made with `RimHeight`:

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate_rim.png"><img src="images/en/light/baseplate_rim.png" alt="Baseplate with a rim" width="640"></picture>

*Baseplate with a rim* ([light](images/en/light/baseplate_rim.png) · [dark](images/en/dark/baseplate_rim.png))

The style `Weighted` makes a base of at least 6.4 mm with a pocket of
21.4 × 21.4 × 4 mm under every cell, for weights that keep the plate in
place. `ScrewTogether` adds horizontal 3.35 mm holes in the middle of every
cell along the outer edges, so that plates lying side by side can be joined
with M3 screws; the base becomes at least 6.75 mm thick. `MagnetStyle`
works as for bins (without the side insert).

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate_weighted.png"><img src="images/en/light/baseplate_weighted.png" alt="Underside of a weighted baseplate with screw-together holes" width="640"></picture>

*Underside of a weighted baseplate with screw-together holes* ([light](images/en/light/baseplate_weighted.png) · [dark](images/en/dark/baseplate_weighted.png))

### Baseplate for drawer

Asks for the inner width and depth of the drawer, works out the number of
cells and fills the remaining space with a solid border. With `AlignX` and
`AlignY` you move the grid to one side.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate_drawer.png"><img src="images/en/light/baseplate_drawer.png" alt="Baseplate for a drawer of 300 × 200 mm" width="560"></picture>

*Baseplate for a drawer of 300 × 200 mm* ([light](images/en/light/baseplate_drawer.png) · [dark](images/en/dark/baseplate_drawer.png))

With `PartialCells` the remaining space is filled with cut-off grid cells
instead of a solid border. That saves material; whole bins still only fit
on the whole cells.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate_partial.png"><img src="images/en/light/baseplate_partial.png" alt="The same drawer with cut-off cells in the border" width="560"></picture>

*The same drawer with cut-off cells in the border* ([light](images/en/light/baseplate_partial.png) · [dark](images/en/dark/baseplate_partial.png))

### Fill free cells

Fills all free cells of the selected baseplate with bins. You set the
largest edge length and the height; the rectangles are made as large as
possible.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/fill_cells.png"><img src="images/en/light/fill_cells.png" alt="Baseplate whose gaps were filled with bins" width="640"></picture>

*Baseplate whose gaps were filled with bins* ([light](images/en/light/fill_cells.png) · [dark](images/en/dark/fill_cells.png))

### Split baseplate

Splits the selected baseplate along grid lines into pieces that fit the
print bed (`BedX` and `BedY`). The pieces are named A1, A2, B1 and so on and
are placed in a group of their own; the original is hidden.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate_split.png"><img src="images/en/light/baseplate_split.png" alt="Baseplate with a base, split into four pieces (shown moved apart): large dovetail connectors in the base" width="620"></picture>

*Baseplate with a base, split into four pieces (shown moved apart): large dovetail connectors in the base* ([light](images/en/light/baseplate_split.png) · [dark](images/en/dark/baseplate_split.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate_split_open.png"><img src="images/en/light/baseplate_split_open.png" alt="Open baseplate: small connectors in the webs at the grid crossings" width="620"></picture>

*Open baseplate: small connectors in the webs at the grid crossings* ([light](images/en/light/baseplate_split_open.png) · [dark](images/en/dark/baseplate_split_open.png))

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

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/baseplate_split_butterfly.png"><img src="images/en/light/baseplate_split_butterfly.png" alt="Underside of two pieces with pockets for butterfly connectors; the loose connector lies in front" width="620"></picture>

*Underside of two pieces with pockets for butterfly connectors; the loose connector lies in front* ([light](images/en/light/baseplate_split_butterfly.png) · [dark](images/en/dark/baseplate_split_butterfly.png))

---

## 5 Other functions

### Edit in Part Design

Part Design only works on bodies. The command puts a body around the
selected Gridfinity part, activates it and switches to Part Design. There
you add your own sketches, pockets and pads.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/en/dark/part_design.png"><img src="images/en/light/part_design.png" alt="Bin with two custom pockets from Part Design" width="640"></picture>

*Bin with two custom pockets from Part Design* ([light](images/en/light/part_design.png) · [dark](images/en/dark/part_design.png))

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

```json
{"mcpServers": {"gridfinity-studio": {
  "command": "python3",
  "args": ["/PATH/TO/GridfinityStudio/mcp/server.py"]}}}
```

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
| `gridfinity_info` | status: document, kinds of parts, holders, photo window open? |
| `gridfinity_list` | all Gridfinity parts with properties and sizes |
| `gridfinity_create` | create a part: Bin, HoleBin, CutoutBin, Lid, Baseplate; optionally a ready-made holder |
| `gridfinity_set` | change properties of a part |
| `gridfinity_fill_baseplate` | fill the free cells of a baseplate |
| `gridfinity_arrange` | arrange bins without gaps |
| `gridfinity_print_list` | print list as data |
| `gridfinity_export` | save parts as STL, 3MF or STEP |
| `gridfinity_view` | picture of the 3D view |
| `photo_open` | open the photo window with an image |
| `photo_state` | scale, objects, options |
| `photo_crop` | enlarged crop of the photo with a pixel grid, for precise reading |
| `photo_set_scale` | set ruler handles and distance |
| `photo_add_object` | add the outline and depth of a part |
| `photo_edit_object` | replace an outline or depth |
| `photo_remove_object` | remove an object |
| `photo_options` | clearance, soft curves, shared bin or one bin each, gap |
| `photo_screenshot` | picture of the photo window with ruler and outlines, for checking |
| `photo_build` | create the bin |
| `photo_close` | close the window without building |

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
