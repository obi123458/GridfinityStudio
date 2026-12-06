# Changelog

## 0.16.0 – 2026-12-06

- New folder layout recommended by FreeCAD: the code now lives in
  `freecad/gridfinity_studio/` instead of `gfstudio/` with `Init.py` and
  `InitGui.py` at the top
- Documents saved with earlier versions still open: the old module name
  `gfstudio` is redirected to the new package
- Icons moved to `freecad/gridfinity_studio/resources/icons`
- Checked with Bandit: no findings; deliberate fallbacks are marked

## 0.15.4 – 2026-12-06

- Follows the rules of the FreeCAD addon index: the addon no longer adds a
  button to the Part Design toolbar and no longer saves the FreeCAD settings
  on exit itself; nothing is registered before the workbench is loaded
- Get back from Part Design through the workbench selector
- Only FreeCAD's own Qt wrapper is used
- SPDX license header in every Python file
- README shows correctly in the Addon Manager and describes installing
  through it
- AI access: the access file is removed when FreeCAD quits

## 0.15.3 – 2026-12-06

- AI access: FreeCAD asks before it is switched on and lists what a
  connected AI program can do and which data goes to it
- AI access: the connection is closed after anything outside the protocol
  (invalid request, wrong password, unknown command)
- AI access: pictures of the 3D view go through a private folder instead of
  the shared temporary folder
- AI access: filling a plate and arranging bins are one undo step each

## 0.15.2 – 2026-12-06

- `package.xml` lists numpy, scipy and matplotlib as optional Python
  packages, so the Addon Manager can check them (needed only for the photo
  functions; contourpy comes with matplotlib)

## 0.15.1 – 2026-12-06

- Tested on Windows 10 with FreeCAD 26.3: all headless, GUI and MCP tests
  pass; the MCP server also runs with a plain Windows Python
- Geometry test uses the system's default font instead of a fixed macOS path
- `tests/run_gui_tests.sh` finds FreeCAD on Windows by itself (Git Bash)
- `docs/tools/make_manual.py` writes the same manuals on every system
- README: Mod folder, MCP server and tests on Windows

## 0.15.0 – 2026-12-06

- Click-in labels: `LabelSocket` puts a socket for Cullenect labels
  (36 × 11 × 1.2 mm) into the label tabs
- Sliding lid: lip style `Sliding lid` for bins and a matching lid
- Split baseplate: connector `Dovetail`, `Butterfly` (loose keys) or `None`;
  with `ScrewTogether` the cut edges get screw holes instead
- Default font for engravings is found on Windows and Linux as well
- GUI and MCP tests are part of the repository (`tests/run_gui_tests.sh`)

## 0.14.0 – 2026-12-06

- Bins in L, T, U or other shapes: `SkipCells` leaves out cells of the grid;
  a matching lid is made the same way, and other bins are placed into the
  cells left out
- Half cells: `HalfX` and `HalfY` make a bin or lid half a cell larger,
  for example 2.5 × 1.5
- Quick panel: fields for half cells and for the cells to leave out

## 0.13.0 – 2026-12-06

- Magnet holes in bins and baseplates: plain, crush ribs (press fit) or
  chamfered; bins also with side-insert magnets and printable (supportless)
  magnet-plus-screw holes
- Efficient floor for bins: the interior reaches into the feet
- Finger cutout in any wall (`CutoutWalls`)
- Finger scoops across pockets: in “Pocket from photo” as their own sketch
  and pocket, in the cutout bin with `FingerScoops`
- Baseplates: style `Weighted` with pockets for weights, `ScrewTogether`
  for joining plates with M3 screws, `PartialCells` to fill the remaining
  drawer space with cut-off cells
- Quick panel: check boxes for magnet and screw holes

## 0.12.0 – 2026-12-05

- Interface in English and German, following FreeCAD's language setting
- Choices of selection properties and internal object names are now English;
  files from older versions are converted when opened
- English manual and README; pictures in both languages, light and dark
- New example photo

## 0.11.0

- AI access through MCP: switch in FreeCAD and server in `mcp/server.py`
- Manual with pictures
- Saving the settings on exit can be switched off

## 0.10

- Pocket from photo creates a Part Design body with sketch and pocket
- Gap between the objects in a shared bin is adjustable
- Soft curves: long edges stay straight, short edges between long ones
  become arcs, nothing overshoots the points

## 0.9

- Several objects in one photo, in a shared bin or one bin each

## 0.8

- Side photo for the shape of the underside
- Settings are saved on exit on macOS

## 0.7

- Pocket from photo with ruler and outline tracing
- Outlines close automatically at the start point
- Pockets without steps along slanted edges

## 0.6

- Edit in Part Design, with a back button

## 0.5

- Ready-made holders, rectangular holes, label text, duplicate, fill free
  cells
- Toolbars and menu split into Bins, Baseplate and Other

## 0.4

- New bins take free cells, preferably on a baseplate

## 0.3

- Quick panel for cells, height and compartments right after creation

## 0.2

- Lip style, custom compartment split, slots with loose dividers, wall
  patterns, text engraving
- Baseplate with rim, connectors for open plates

## 0.1

- Bin, parts bin, hole bin, cutout bin, lid, baseplate, baseplate for
  drawer, split, arrange, print list, export
