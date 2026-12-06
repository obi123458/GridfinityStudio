#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""MCP server for Gridfinity Studio.

Connects an AI program (Claude Code, Claude Desktop or any other program
that speaks the Model Context Protocol) to the Gridfinity Studio addon
running in FreeCAD.

Requirement: in FreeCAD, in the Gridfinity Studio workbench, the switch
"AI access (MCP)" is on. A file with port and password then lies in the
FreeCAD user folder, which this server reads.

Start (done by the AI program):
    python3 server.py

Needs only the Python standard library.
"""

import glob
import json
import os
import socket
import sys

NAME = "gridfinity-studio"
VERSION = "0.16.0"
FILE_NAME = "GridfinityStudio_mcp.json"


def connection_files():
    env = os.environ.get("GFS_MCP_FILE")
    if env:
        return [env]
    home = os.path.expanduser("~")
    roots = [
        os.path.join(home, "Library", "Application Support", "FreeCAD"),
        os.path.join(home, ".local", "share", "FreeCAD"),
        os.path.join(os.environ.get("APPDATA", ""), "FreeCAD"),
    ]
    found = []
    for root in roots:
        if root and os.path.isdir(root):
            found += glob.glob(os.path.join(root, FILE_NAME))
            found += glob.glob(os.path.join(root, "*", FILE_NAME))
    return sorted(found, key=os.path.getmtime, reverse=True)


def call(op, args=None):
    """Einen Befehl an FreeCAD schicken und die Antwort zurückgeben."""
    files = connection_files()
    if not files:
        raise RuntimeError(
            "The AI access is not switched on in FreeCAD. In FreeCAD open "
            "the Gridfinity Studio workbench and click 'AI access (MCP)' "
            "in the toolbar 'Gridfinity Other' (German: 'KI-Zugang (MCP)' "
            "in 'Gridfinity Sonstiges').")
    last = None
    for path in files:
        try:
            with open(path) as fh:
                info = json.load(fh)
            with socket.create_connection(("127.0.0.1", int(info["port"])),
                                          timeout=5) as sock:
                sock.settimeout(180)
                msg = {"token": info["token"], "op": op, "args": args or {}}
                sock.sendall(json.dumps(msg).encode("utf-8") + b"\n")
                data = b""
                while not data.endswith(b"\n"):
                    chunk = sock.recv(1 << 16)
                    if not chunk:
                        break
                    data += chunk
            reply = json.loads(data.decode("utf-8"))
        except (OSError, ValueError, KeyError) as err:
            last = err
            continue
        if not reply.get("ok"):
            raise RuntimeError(reply.get("error", "Unknown error"))
        return reply.get("result")
    raise RuntimeError(
        "FreeCAD does not answer (%s). Is FreeCAD running, and is the AI "
        "access switched on?" % last)


def obj(properties=None, required=None):
    return {"type": "object", "properties": properties or {},
            "required": required or []}


POINTS = {"type": "array", "minItems": 3,
          "items": {"type": "array", "minItems": 2, "maxItems": 2,
                    "items": {"type": "number"}},
          "description": "Outline as [[x, y], ...] in pixels of the photo "
                         "(origin top left, y down), in order around the "
                         "part. Do not repeat the first point."}
REGION = {"type": "array", "minItems": 4, "maxItems": 4,
          "items": {"type": "number"},
          "description": "[x0, y0, x1, y1] in pixels of the photo"}
PROPS = {"type": "object",
         "description": "Property names and values, e.g. {\"UnitsX\": 3, "
                        "\"HeightUnits\": 4, \"CompartmentsX\": 3, "
                        "\"Magnets\": true}. Call gridfinity_list or the "
                        "result of gridfinity_create to see the names."}

TOOLS = [
    ("gridfinity_info", "info",
     "Status of Gridfinity Studio in the running FreeCAD: active document, "
     "the kinds of parts it can create, the ready-made holders, and whether "
     "the photo window is open. Call this first.", obj()),
    ("gridfinity_list", "list",
     "All Gridfinity parts in the active document with their properties, "
     "size in mm and validity.", obj()),
    ("gridfinity_create", "create",
     "Create a part. kind: Bin, HoleBin (solid bin with a grid of holes), "
     "CutoutBin, Lid or Baseplate. Bins are placed on free grid cells, on a "
     "baseplate if there is one. Sizes are in grid units of 42 mm; "
     "HeightUnits are 7 mm each.",
     obj({"kind": {"type": "string",
                   "enum": ["Bin", "HoleBin", "CutoutBin", "Lid",
                            "Baseplate"]},
          "properties": PROPS,
          "holder": {"type": "string",
                     "description": "Only for HoleBin: name of a ready-made "
                                    "holder from gridfinity_info, e.g. "
                                    "'AA batteries'."}}, ["kind"])),
    ("gridfinity_set", "set",
     "Change properties of an existing part; the part is rebuilt.",
     obj({"name": {"type": "string"}, "properties": PROPS},
         ["name", "properties"])),
    ("gridfinity_fill_baseplate", "fill",
     "Fill all free cells of a baseplate with bins, as large as possible up "
     "to max_size cells per edge.",
     obj({"baseplate": {"type": "string"},
          "max_size": {"type": "integer", "minimum": 1, "maximum": 10},
          "height_units": {"type": "number"}}, ["baseplate"])),
    ("gridfinity_arrange", "arrange",
     "Arrange all bins without gaps on the grid, on the given baseplate if "
     "one is named.", obj({"baseplate": {"type": "string"}})),
    ("gridfinity_print_list", "print_list",
     "Table of all printable parts: grid size, dimensions and volume.",
     obj()),
    ("gridfinity_export", "export",
     "Export parts, one file each, as stl, 3mf or step into a folder. "
     "Without names all printable parts are exported.",
     obj({"folder": {"type": "string"},
          "fmt": {"type": "string", "enum": ["stl", "3mf", "step"]},
          "names": {"type": "array", "items": {"type": "string"}}},
         ["folder"])),
    ("gridfinity_view", "view",
     "Picture of the FreeCAD 3D view, to check the result.",
     obj({"width": {"type": "integer"}, "height": {"type": "integer"}})),
    ("photo_open", "photo_open",
     "Open the photo window with a top-down photo of parts lying next to a "
     "ruler. Workflow: 1) photo_crop to read the ruler and the outlines "
     "precisely, 2) photo_set_scale, 3) photo_add_object per part, "
     "4) photo_screenshot to check ruler ticks and outlines against the "
     "photo and correct with photo_edit_object, 5) photo_options, "
     "6) photo_build. The user sees the window and can adjust everything "
     "by hand at any time.",
     obj({"path": {"type": "string",
                   "description": "Absolute path of a jpg or png"}},
         ["path"])),
    ("photo_state", "photo_state",
     "Current state of the photo window: scale, all objects with points, "
     "sizes in mm and depths, options, and whether it is ready to build.",
     obj()),
    ("photo_crop", "photo_crop",
     "Enlarged crop of the raw photo with a labelled pixel grid. Use it to "
     "read ruler ticks and part edges to within a few pixels before "
     "setting scale and outlines.",
     obj({"region": REGION,
          "scale": {"type": "number", "description": "Enlargement, 0.2-12"},
          "grid": {"type": "integer",
                   "description": "Grid spacing in photo pixels"}},
         ["region"])),
    ("photo_set_scale", "photo_set_scale",
     "Set the scale: a and b are two points on the ruler in photo pixels, "
     "length_mm the real distance between them. Put them far apart. Check "
     "with photo_screenshot that the overlaid ticks match the ruler.",
     obj({"a": {"type": "array", "items": {"type": "number"}},
          "b": {"type": "array", "items": {"type": "number"}},
          "length_mm": {"type": "number"}}, ["a", "b", "length_mm"])),
    ("photo_add_object", "photo_add_object",
     "Add one part: its outline and how deep it should sit in the bin. "
     "Ask the user for the depth if the thickness of the part is unknown; "
     "a photo from above does not show it.",
     obj({"points": POINTS, "depth_mm": {"type": "number"}}, ["points"])),
    ("photo_edit_object", "photo_edit_object",
     "Replace the outline and/or the depth of the object with this index.",
     obj({"index": {"type": "integer"}, "points": POINTS,
          "depth_mm": {"type": "number"}}, ["index"])),
    ("photo_remove_object", "photo_remove_object",
     "Remove the object with this index.",
     obj({"index": {"type": "integer"}}, ["index"])),
    ("photo_options", "photo_options",
     "Options for building: clearance_mm around each part; smooth = draw "
     "curves softly (sharp corners and long edges stay straight); layout "
     "'one' = one shared bin, 'each' = one bin per part; gap_mm = pull the "
     "parts together with this wall between pockets, null = keep them as "
     "in the photo; finger_mm = width of a finger scoop across every "
     "pocket, null = none.",
     obj({"clearance_mm": {"type": "number"}, "smooth": {"type": "boolean"},
          "layout": {"type": "string", "enum": ["one", "each"]},
          "gap_mm": {"type": ["number", "null"]},
          "finger_mm": {"type": ["number", "null"]}})),
    ("photo_screenshot", "photo_screenshot",
     "Picture of the photo window with ruler overlay and outlines, zoomed "
     "to a region if given. Use it to verify your work.",
     obj({"region": REGION, "whole_window": {"type": "boolean"}})),
    ("photo_build", "photo_build",
     "Create the bin(s) with pockets from the photo window: a Part Design "
     "body with one sketch and one pocket per part. Returns the created "
     "parts with their size.",
     obj({"keep_window_open": {"type": "boolean"}})),
    ("photo_close", "photo_close",
     "Close the photo window without building.", obj()),
]
BY_NAME = {name: op for name, op, _d, _s in TOOLS}
IMAGE_OPS = {"view", "photo_screenshot", "photo_crop"}


def tool_result(op, result):
    content = []
    if op in IMAGE_OPS and isinstance(result, dict) \
            and "png_base64" in result:
        content.append({"type": "image", "mimeType": "image/png",
                        "data": result.pop("png_base64")})
    if result not in (None, {}):
        content.append({"type": "text",
                        "text": json.dumps(result, ensure_ascii=False,
                                           indent=1)})
    return {"content": content or [{"type": "text", "text": "ok"}],
            "isError": False}


def handle(msg):
    method = msg.get("method")
    if method == "initialize":
        version = (msg.get("params") or {}).get("protocolVersion",
                                                "2024-11-05")
        return {"protocolVersion": version,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": NAME, "version": VERSION},
                "instructions":
                    "Tools for the FreeCAD addon Gridfinity Studio. The "
                    "user must switch on 'AI access (MCP)' in FreeCAD "
                    "first. Coordinates in the photo tools are pixels of "
                    "the photo. Always verify with photo_screenshot before "
                    "photo_build, and ask the user for part thicknesses."}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": n, "description": d, "inputSchema": s}
                          for n, _op, d, s in TOOLS]}
    if method == "tools/call":
        params = msg.get("params") or {}
        op = BY_NAME.get(params.get("name"))
        if op is None:
            raise KeyError("Unknown tool: %s" % params.get("name"))
        try:
            return tool_result(op, call(op, params.get("arguments") or {}))
        except RuntimeError as err:
            return {"content": [{"type": "text", "text": str(err)}],
                    "isError": True}
    raise KeyError("Method not supported: %s" % method)


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if "id" not in msg:                 # Mitteilung, keine Antwort nötig
            continue
        try:
            reply = {"jsonrpc": "2.0", "id": msg["id"],
                     "result": handle(msg)}
        except KeyError as err:
            reply = {"jsonrpc": "2.0", "id": msg["id"],
                     "error": {"code": -32601, "message": str(err)}}
        except Exception as err:  # noqa: BLE001
            reply = {"jsonrpc": "2.0", "id": msg["id"],
                     "error": {"code": -32603, "message": str(err)}}
        sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
