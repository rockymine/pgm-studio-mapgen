#!/usr/bin/env bash
# Pillar Dash from nothing: templates and world, map.xml, region files through the studio's Anvil writer.
# A second argument copies the finished map into a local PGM server's maps folder.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BOARD="$HERE/.."
OUT="$BOARD/../../../../maps/arcade/pillar_dash"
mkdir -p "$OUT" "$BOARD/renders"
cd "$HERE"
python gen.py "$BOARD/build" "$OUT/map.xml" "$BOARD/renders/segments.txt"
rm -rf "$OUT/region"
win() { if command -v cygpath >/dev/null; then cygpath -w "$1"; else echo "$1"; fi; }
parts=(); for d in "$BOARD"/build/part-*; do parts+=("$(win "$d")"); done
dotnet run write_world.cs -- "$(win "$OUT")" "${parts[@]}"
true
