# SPDX-License-Identifier: LGPL-2.1-or-later
"""Spielt ein KI-Programm: startet den MCP-Server und ruft seine Werkzeuge auf."""
import base64, json, os, subprocess, sys
S = os.environ["GFS_TEST_OUT"].rstrip("/") + "/"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PHOTO = os.path.join(ROOT, "docs", "images", "example_photo.jpg")
conn = sys.argv[1]
env = dict(os.environ, GFS_MCP_FILE=conn)
proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "mcp", "server.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
nid = [0]
def rpc(method, params=None):
    nid[0] += 1
    proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": nid[0], "method": method, "params": params or {}}) + "\n"); proc.stdin.flush()
    r = json.loads(proc.stdout.readline())
    if "error" in r: raise RuntimeError(r["error"])
    return r["result"]
def tool(_t, save=None, **args):
    r = rpc("tools/call", {"name": _t, "arguments": args})
    text = next((c["text"] for c in r["content"] if c["type"] == "text"), "")
    img = next((c["data"] for c in r["content"] if c["type"] == "image"), None)
    if img and save: open(S + save, "wb").write(base64.b64decode(img))
    if r.get("isError"): return {"FEHLER": text}
    try: data = json.loads(text)
    except ValueError: data = text
    return (data, len(base64.b64decode(img))) if img else data
print("Server:", rpc("initialize", {"protocolVersion": "2025-06-18"})["serverInfo"], "| Werkzeuge:", len(rpc("tools/list")["tools"]))
info = tool("gridfinity_info"); print("info:", info["freecad"], info["kinds"], "Halter:", len(info["holders"]))
# falsches Kennwort wird abgewiesen
bad = dict(json.load(open(conn))); import socket
s = socket.create_connection(("127.0.0.1", bad["port"])); s.sendall(json.dumps({"token": "falsch", "op": "info"}).encode() + b"\n"); print("falsches Kennwort ->", json.loads(s.recv(4096)))
s.settimeout(5)
try:
    s.sendall(json.dumps({"token": bad["token"], "op": "info"}).encode() + b"\n")
    rest = s.recv(4096)
except OSError:
    rest = b""
assert rest == b"", "Verbindung nach falschem Kennwort nicht geschlossen"
print("Verbindung danach geschlossen: True"); s.close()
s = socket.create_connection(("127.0.0.1", bad["port"])); s.sendall(json.dumps({"token": bad["token"], "op": "os_system", "args": {"cmd": "id"}}).encode() + b"\n"); print("fremder Befehl ->", json.loads(s.recv(4096))); s.close()
# Teile anlegen
p = tool("gridfinity_create", kind="Baseplate", properties={"UnitsX": 4, "UnitsY": 3, "Style": "Magnets"}); print("Baseplate:", p["name"], p["size_mm"], p["valid"])
b = tool("gridfinity_create", kind="Bin", properties={"UnitsX": 2, "UnitsY": 2, "HeightUnits": 4, "CompartmentsX": 2, "LabelTab": "Full width", "LabelText": "M3;M4"}); print("Bin:", b["name"], b["size_mm"], b["valid"], "Lage:", b["properties"]["Placement"][:40])
h = tool("gridfinity_create", kind="HoleBin", holder="Batterien AA"); print("Halter:", h["name"], h["properties"]["HoleShape"], h["properties"]["HoleSize"], h["valid"])
print("falsche Eigenschaft ->", tool("gridfinity_set", name=b["name"], properties={"GibtEsNicht": 1}))
c = tool("gridfinity_set", name=b["name"], properties={"HeightUnits": 6, "Magnets": True}); print("geändert:", c["size_mm"], c["properties"]["Magnets"])
n = tool("gridfinity_create", kind="Bin", properties={"UnitsX": 3, "UnitsY": 3, "SkipCells": "2-3,2-3", "Magnets": True, "MagnetStyle": "Side insert", "EfficientFloor": True, "LabelTab": "Full width", "LabelSocket": True}); print("L-Bin:", n["size_mm"], n["valid"], n["properties"]["SkipCells"])
assert n["valid"] and n["properties"]["MagnetStyle"] == "Side insert"
n = tool("gridfinity_create", kind="Bin", properties={"UnitsX": 2, "HalfX": True, "LipStyle": "Sliding lid", "FrontCutout": True, "CutoutWalls": "All"}); print("Bin 2,5 mit Schiebedeckel-Rand:", n["size_mm"], n["valid"])
assert n["valid"]
n = tool("gridfinity_create", kind="Lid", properties={"UnitsX": 2, "HalfX": True, "Sliding": True}); print("Schiebedeckel:", n["size_mm"], n["valid"])
assert n["valid"]
n = tool("gridfinity_create", kind="Baseplate", properties={"UnitsX": 2, "UnitsY": 2, "Style": "Weighted", "ScrewTogether": True, "SplitConnector": "Butterfly"}); print("Baseplate für Gewichte:", n["size_mm"], n["valid"])
assert n["valid"]
f = tool("gridfinity_fill_baseplate", baseplate=p["name"], max_size=2, height_units=2); print("gefüllt mit", len(f), "Bins:", [(x["properties"]["UnitsX"], x["properties"]["UnitsY"]) for x in f])
print("Druckliste:", [(r["label"], r["grid"]) for r in tool("gridfinity_print_list")][:4], "...")
ex = tool("gridfinity_export", folder=S + "mcp_export", fmt="stl", names=[b["name"]]); print("Export:", [os.path.basename(x) for x in ex], os.path.getsize(ex[0]), "Bytes")
if "--view" in sys.argv: print("3D-Bild ->", tool("gridfinity_view", save="mcp_view.png"))
# Foto-Ablauf
print("ohne Fenster ->", tool("photo_state"))
st = tool("photo_open", path=PHOTO); print("Foto offen:", st["image_size_px"], "bereit:", st["ready"])
cr = tool("photo_crop", save="mcp_crop.png", region=[330, 790, 730, 1080], scale=3, grid=20); print("Ausschnitt:", cr[0]["region"], cr[1], "Bytes PNG")
st = tool("photo_set_scale", a=[133, 1110], b=[840.4, 1107], length_mm=200); print("Maßstab:", st["mm_per_pixel"])
st = tool("photo_add_object", points=[[349, 985], [636, 985], [636, 807], [708, 807], [708, 1057], [349, 1057]], depth_mm=6); print("Objekt 0:", st["objects"][0]["size_mm"], "bereit:", st["ready"])
st = tool("photo_add_object", points=[[790, 1538], [895, 1538], [932, 1580], [932, 1830], [895, 1872], [790, 1872], [753, 1830], [753, 1580]], depth_mm=20); print("Objekt 1:", st["objects"][1]["size_mm"], st["objects"][1]["depth_mm"])
print("zu wenige Punkte ->", tool("photo_add_object", points=[[1, 1], [2, 2]]))
st = tool("photo_edit_object", index=1, depth_mm=22); print("Tiefe korrigiert:", st["objects"][1]["depth_mm"], "Punkte bleiben:", len(st["objects"][1]["points"]))
st = tool("photo_add_object", points=[[100, 100], [200, 100], [150, 200]], depth_mm=5); st = tool("photo_remove_object", index=2); print("drittes Objekt angelegt und entfernt:", len(st["objects"]), "Objekte")
st = tool("photo_options", clearance_mm=1.0, smooth=True, layout="one", gap_mm=4, finger_mm=18); print("Optionen:", st["clearance_mm"], st["smooth"], st["layout"], st["gap_mm"], st["finger_mm"])
assert st["finger_mm"] == 18
sh = tool("photo_screenshot", save="mcp_shot.png", whole_window=True); print("Bildschirmfoto Fenster:", sh[1] if isinstance(sh, tuple) else sh, "Bytes")
sh = tool("photo_screenshot", save="mcp_shot_zoom.png", region=[300, 760, 760, 1100]); print("Bildschirmfoto gezoomt:", sh[1] if isinstance(sh, tuple) else sh, "Bytes")
r = tool("photo_build"); print("gebaut:", r)
print("Fenster danach zu ->", tool("photo_state"))
allp = tool("gridfinity_list"); print("Teile im Dokument:", len(allp), "| alle gültig:", all(x["valid"] for x in allp))
proc.stdin.close(); proc.wait(timeout=5); print("MCP-ABLAUF FERTIG")
