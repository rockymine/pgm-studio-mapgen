#!/usr/bin/env bash
# Strata Run from nothing: the course and map.xml, then region files through the studio's Anvil writer.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BOARD="$HERE/.."
OUT="$BOARD/../../../../maps/arcade/strata_run"
mkdir -p "$OUT" "$BOARD/renders"
cd "$HERE"
rm -rf "$BOARD/build"
python gen.py "$BOARD/build" "$OUT/map.xml" "$BOARD/renders/course.txt"
rm -rf "$OUT/region"
win() { if command -v cygpath >/dev/null; then cygpath -w "$1"; else echo "$1"; fi; }
dotnet run write_world.cs -- "$(win "$OUT")" "$(win "$BOARD/build")"
