#!/bin/bash
# Oberflächentests von Gridfinity Studio: lösen jeden Befehl, das
# Einstellfeld, das Foto-Fenster und den MCP-Zugang in einem FreeCAD ohne
# sichtbares Fenster aus, in Deutsch und Englisch, mit frischem Profil.
#
# Aufruf:  bash tests/run_gui_tests.sh          (alle Tests)
#          bash tests/run_gui_tests.sh test_panel   (nur dieser)
#          GFS_SHOW=1 bash tests/run_gui_tests.sh test_panel   (mit Fenster)
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FREECAD="${FREECAD:-/Applications/FreeCAD.app/Contents/Resources/bin/freecad}"
case "$(uname -s)" in        # Windows (Git Bash): neuestes installiertes FreeCAD
  MINGW*|MSYS*|CYGWIN*)
    if [ ! -x "$FREECAD" ]; then
      for f in "/c/Program Files"/FreeCAD*/bin/freecad.exe; do
        [ -x "$f" ] && FREECAD="$f"
      done
    fi ;;
esac
PYTHON="${PYTHON:-python3}"
OUT="$(mktemp -d)"
TESTS="${*:-test_commands test_panel test_part_design test_photo_sketch test_photo_side test_photo_snap test_photo_mouse test_photo_tools test_menus mcp}"
[ -n "${GFS_SHOW:-}" ] || export QT_QPA_PLATFORM=offscreen
fail=0

run_freecad() {   # Skript, Sprache, Protokollname; bricht nach 240 s ab
  mkdir -p "$OUT/home_$3"
  GFS_LANG="$2" GFS_TEST_OUT="$OUT" FREECAD_USER_HOME="$OUT/home_$3" \
    perl -e 'alarm 240; exec @ARGV' "$FREECAD" -M "$ROOT" "$ROOT/tests/gui/$1.py" \
    > "$OUT/$3.out" 2>&1
}

for lang in de en; do
  for t in $TESTS; do
    if [ "$t" = mcp ]; then
      rm -f "$OUT/bridge_stop" "$OUT/bridge_host.log"
      run_freecad bridge_host "$lang" "bridge_$lang" &
      for _ in $(seq 1 60); do
        grep -q "^READY\|^FEHLER" "$OUT/bridge_host.log" 2>/dev/null && break
        sleep 1
      done
      conn="$(sed -n 's/^FILE //p' "$OUT/bridge_host.log")"
      GFS_TEST_OUT="$OUT" "$PYTHON" "$ROOT/tests/gui/mcp_client.py" "$conn" \
        > "$OUT/mcp_client.out" 2>&1
      last="$(tail -1 "$OUT/mcp_client.out")"
      touch "$OUT/bridge_stop"; wait
      grep -q "^ENDE" "$OUT/bridge_host.log" || last="Brücke nicht sauber beendet"
      [ "$last" = "MCP-ABLAUF FERTIG" ] && last="FERTIG OHNE FEHLER"
      log="$OUT/mcp_client.out"
    else
      run_freecad "$t" "$lang" "$t"
      log="$OUT/$t.log"
      last="$(tail -1 "$log" 2>/dev/null)"
    fi
    if [ "$last" = "FERTIG OHNE FEHLER" ]; then
      echo "ok      $t ($lang)"
    else
      echo "FEHLER  $t ($lang)   Protokoll: $log"
      tail -12 "$log" 2>/dev/null | sed 's/^/        /'
      fail=1
    fi
  done
done
[ "$fail" = 0 ] && echo "Alle Oberflächentests bestanden" && rm -rf "$OUT"
exit "$fail"
