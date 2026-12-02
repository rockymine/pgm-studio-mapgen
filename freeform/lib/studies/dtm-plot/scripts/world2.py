"""Round 2's new layouts, E and F, built as whole boards (both halves and the middle) to walk.

    python world2.py <out-world-dir>          # e.g. ...\\BuildServer-1.8\\dtm-plot-r2-new

Plain materials, as in round 1, so nothing reads as a paint decision: grass on dirt for grown ground,
sandstone for lanes and stairs, stone brick for platforms, red clay for our spawn and blue for theirs,
standing 1x3 obsidian monuments, glass marking a build zone, a 2x2 of gold at the turning point. Every
column is solid down to a bedrock floor at y 0. E stands at x 0, F at x 100.
"""
import os
import sys
import tempfile

from pgmvox import B
from pgmvox.core.world import World
from layouts2 import LAYOUTS2, TURN, board, image
from world import write

PITCH = 100
TOP = {"floor": (2, 0), "low": (2, 0), "hill": (2, 0), "lane": (24, 0), "stair": (24, 0), "plaza": (98, 0)}


def build():
    w = World(-8, -96, len(LAYOUTS2) * PITCH + 8, 168, 64)
    for k, (key, make) in enumerate(LAYOUTS2.items()):
        L = make()
        cells = board(L["R"])
        ox = k * PITCH
        for (x, z), (kind, h, half) in cells.items():
            if kind == "build":
                w.set(ox + x, h, z, 20)                       # glass: a build zone, nothing under it
                continue
            w.set(ox + x, 0, z, B.BEDROCK)
            for y in range(1, h):
                w.set(ox + x, y, z, 1 if y < h - 3 else 3)
            if kind == "spawn":
                w.set(ox + x, h, z, 159, 14 if half == 0 else 11)
            else:
                i, d = TOP[kind]
                w.set(ox + x, h, z, i, d)
        mx, mz = L["monument"]
        for (x, z) in ((mx, mz), image(mx, mz)):
            h = cells[(x, z)][1]
            w.fill(ox + x, h + 3, z, ox + x, h + 5, z, B.OBSIDIAN)
        gx, gz = int(TURN[0]) - 1, int(TURN[1]) - 1           # the four blocks round the turning point
        gh = cells.get((gx, gz), ("", 20, 0))[1]
        w.fill(ox + gx, gh, gz, ox + gx + 1, gh, gz + 1, 41)
        sx, sz = L["spawn"]
        sh = cells[(sx, sz)][1]
        w.sign(ox + sx, sh + 1, sz + 3, [L["name"][:15], "round 2 (new)", "gold = middle", "glass = build"], rot=8)
    return w


def main():
    out = sys.argv[1]
    w = build()
    tmp = tempfile.mkdtemp(prefix="dtm-r2-")
    L = LAYOUTS2["E"]()
    sx, sz = L["spawn"]
    w.save(tmp, "DTM plot round 2 - new layouts", (sx, board(L["R"])[(sx, sz)][1] + 1, sz))
    print(write(tmp, out))


if __name__ == "__main__":
    main()
