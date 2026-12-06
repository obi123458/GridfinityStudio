# Gridfinity Studio

A workbench for [FreeCAD](https://www.freecad.org) that creates parts for the
[Gridfinity](https://gridfinity.xyz) storage system: bins, hole bins,
ready-made holders, lids, baseplates, and bins with pockets traced from a
photo of your tools. All parts stay adjustable.

*Deutsche Fassung: [README.de.md](README.de.md)*

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/en/dark/photo_result_iso.png"><img src="docs/images/en/light/photo_result_iso.png" alt="Bin with four pockets, created from a photo" width="640"></picture>

> **Programmed by an AI.** This addon was written entirely by Claude, an AI
> model by Anthropic (Claude Fable 5.2, through Claude Code). A human set the
> requirements and tried the functions in FreeCAD; no human reviewed the code
> line by line. See [How it was made](#how-it-was-made).

## What it does

| Area | Functions |
|---|---|
| **Bins** | size and height, half cells (2.5 × 1.5), L, T and U shapes, compartments in both directions, custom compartment split, normal or slim stacking lip, scoop, label tabs with engraved text or a socket for click-in labels (Cullenect), sliding lid, finger cutout in any wall, text engraving, three wall patterns, efficient floor, magnet holes (plain, press-fit, chamfered, side insert) and screw holes, loose dividers in slots |
| **Hole bins and holders** | hole grid with round, square or hexagonal holes or slots; ready-made holders for batteries, cells, bits, SD cards, USB sticks and pens |
| **Pocket from photo** | load a photo, set the scale on a ruler, trace outlines; several parts in one bin or in separate ones; finger scoops; outline as a sketch and depth as a pocket in Part Design; optionally a side photo for the shape of the underside |
| **Cutout bin** | pocket for arbitrary bodies, for example imported STEP or STL models |
| **Baseplates** | open, with magnets, screws, a solid base or pockets for weights; screw-together holes; fitted to drawer sizes with a solid border or cut-off cells; rim; split for the print bed with dovetails, loose butterfly keys or screw holes |
| **Tools** | fill free cells, arrange bins, duplicate, print list, export as STL, 3MF or STEP, hand-over to Part Design |
| **AI access** | MCP server through which an AI program can create parts and help in the photo window |

Every function is described with pictures in the
**[manual](docs/Manual.md)**.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/en/dark/photo_several.jpg"><img src="docs/images/en/light/photo_several.jpg" alt="Photo window with four traced tools" width="640"></picture>

## Language

The interface is available in English and German. It follows FreeCAD's
language setting: German if FreeCAD is set to German, English otherwise.
Property names and the choices of selection properties are English in both
languages. Code comments are in German.

## Requirements

- FreeCAD 1.0 or newer. Developed with FreeCAD 26.3 on macOS; on Windows 10
  with FreeCAD 26.3 all automatic tests pass as well. The addon has not been
  tried on Linux.
- For “Pocket from photo” with a side profile and for the cutout bin: numpy,
  scipy, matplotlib and contourpy. The official FreeCAD packages include
  them.

## Installation

The addon is not in FreeCAD's Addon Manager. Install it by hand into the Mod
folder of your FreeCAD user directory:

```bash
cd "PATH/TO/YOUR/FreeCAD/Mod"
git clone https://github.com/obi123458/GridfinityStudio.git
```

You find the folder in FreeCAD's Python console with
`FreeCAD.getUserAppDataDir()`; `Mod` is inside it. On macOS this is for
example `~/Library/Application Support/FreeCAD/v1-1/Mod`, on Windows
`%APPDATA%\FreeCAD\v26-3\Mod` (create `Mod` if it does not exist yet). Then
restart FreeCAD and choose the **Gridfinity Studio** workbench.

## First steps

1. Choose the **Gridfinity Studio** workbench.
2. Click **Baseplate** and set the number of cells in the quick panel.
3. Click **Bin**: it lands on the first free cell of the baseplate.
4. Set further options in the Data tab of the part.
5. **Export parts** saves everything as STL, 3MF or STEP.

## AI access (MCP)

Switch on **AI access (MCP)** in FreeCAD, then register the server in the AI
program, for example in Claude Code:

```bash
claude mcp add gridfinity-studio -- python3 /PATH/TO/GridfinityStudio/mcp/server.py
```

The server needs only a plain Python 3 without extra packages. On Windows the
command is `python3`, `python` or `py`, depending on the installation.

The access is off by default, works on your own computer only, is protected
by a password and runs no foreign code. More in the
[manual](docs/Manual.md#6-ai-access-mcp).

## Status and limits

- **Checked:** Automatic tests check that the bodies are valid and true to
  size and that bin, baseplate and lid fit together in the computer without
  overlap. The operation was tried in FreeCAD.
- **Printed:** A test set was printed on a Bambu Lab H2D and fits and works:
  bin, lid and open baseplate with its small connectors; magnet holes with crush ribs, side insert and printable magnet-plus-screw holes; sliding lid; click-in label socket; L-shaped bin with efficient floor; bin with a half cell; baseplate with a base and loose butterfly connectors.
- **Not checked:** The hole sizes of the holders, pockets from photos, wall
  patterns, the weighted and the screw-together baseplate have not been
  printed. Other printers and materials may need different clearances.
- **Changes outside its own workbench:** The addon adds a back button to the
  Part Design toolbar and, on macOS, saves the FreeCAD settings on exit
  itself (can be switched off, see the manual). Because of these two points
  it does not currently meet the rules of the official addon index.

More quirks are listed in the
[manual](docs/Manual.md#7-limits-and-known-quirks).

## Tests

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/python tests/test_geometry.py
/Applications/FreeCAD.app/Contents/Resources/bin/python tests/test_document.py
python3 docs/tools/check_translations.py
bash tests/run_gui_tests.sh
```

The last one starts FreeCAD without a visible window and triggers every
command, the quick panel, the photo window and the AI access, in German and
English, with a fresh profile (about three minutes).

The first two run without a user interface, with the Python that ships with
FreeCAD; set `GFS_LANG=en` or `GFS_LANG=de` for the second one. The third
lists interface texts that still lack an English translation. Pictures and
manuals can be regenerated with the scripts in `docs/tools`.

On Windows the same tests run in Git Bash; the GUI script finds FreeCAD under
`C:\Program Files\FreeCAD …` by itself:

```bash
"/c/Program Files/FreeCAD 26.3/bin/python.exe" tests/test_geometry.py
"/c/Program Files/FreeCAD 26.3/bin/python.exe" tests/test_document.py
bash tests/run_gui_tests.sh
```

## How it was made

All code, tests, icons and documentation in this repository were produced by
Claude (Claude Fable 5.2, an AI model by Anthropic) in a session with Claude
Code in December 2026. The owner of this repository described what the addon
should do, supplied photos to try it with, and used the functions in
FreeCAD. It was checked through automatic tests and by trying it in FreeCAD,
not through a human review of the code.

If you take code from this repository into other projects, mind their rules
on AI-generated contributions. FreeCAD itself requires disclosure of AI
assistance for contributions to the main project and does not accept clearly
AI-generated code.

Gridfinity is an open system by Zack Freedman. This addon is an independent
project and is not affiliated with him or with the FreeCAD project.

## License

[LGPL-2.1-or-later](LICENSE), like FreeCAD itself.
