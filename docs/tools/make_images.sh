#!/bin/bash
# Erzeugt alle Bilder des Handbuchs neu, im Original-Aussehen von FreeCAD:
# englisch und deutsch, jeweils hell und dunkel. Öffnet dafür viermal kurz
# ein eigenes FreeCAD-Fenster mit frischem Profil; das eigene Profil bleibt
# unberührt.
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FREECAD="${FREECAD:-/Applications/FreeCAD.app/Contents/Resources/bin/freecad}"
PACKS="$(dirname "$(dirname "$FREECAD")")/share/Gui/PreferencePacks"
WORK="$(mktemp -d)"
for lang in "en:English" "de:German"; do
  code="${lang%%:*}"; language="${lang#*:}"
  for pair in "light:FreeCAD Light" "dark:FreeCAD Dark"; do
    name="${pair%%:*}"; pack="${pair#*:}"
    profile="$WORK/profile_${code}_$name"; out="$ROOT/docs/images/$code/$name"
    mkdir -p "$profile" "$out"
    # Thema aus FreeCADs eigenem Paket, dazu die Sprache der Oberfläche
    python3 - "$PACKS/$pack/$pack.cfg" "$profile/user.cfg" "$language" <<'PY'
import sys
import xml.etree.ElementTree as ET
src, dst, language = sys.argv[1:4]
tree = ET.parse(src)
prefs = tree.getroot().find("./FCParamGroup[@Name='Root']/FCParamGroup[@Name='BaseApp']/FCParamGroup[@Name='Preferences']")
general = prefs.find("./FCParamGroup[@Name='General']")
if general is None:
    general = ET.SubElement(prefs, "FCParamGroup", Name="General")
for old in general.findall("./FCText[@Name='Language']"):
    general.remove(old)
ET.SubElement(general, "FCText", Name="Language").text = language
tree.write(dst, encoding="UTF-8", xml_declaration=True)
PY
    : > "$out/_log.txt"
    FREECAD_USER_HOME="$profile" GFS_IMAGES="$out" "$FREECAD" -M "$ROOT" \
        "$ROOT/docs/tools/make_images.py" > "$WORK/${code}_$name.log" 2>&1 &
    pid=$!
    for _ in $(seq 1 300); do
      grep -q "^FERTIG\|FEHLER gesamt" "$out/_log.txt" 2>/dev/null && break
      kill -0 "$pid" 2>/dev/null || break
      sleep 1
    done
    sleep 1
    kill "$pid" 2>/dev/null || true
    echo "== $code/$name: $(grep -c '^ok' "$out/_log.txt") ok, $(grep -c '^FEHLER' "$out/_log.txt") errors"
    grep "^FEHLER" "$out/_log.txt" || true
  done
done
