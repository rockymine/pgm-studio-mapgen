"""The round-1 layouts built side by side as one world to walk, with plain materials so nothing reads as a
detail decision: grass ground, sandstone lanes and stairs, a stone-brick plaza, a red clay spawn, the
monument as 2x2x2 obsidian floating three above the plaza, a blue wool post where attackers enter.

    python world.py <out-world-dir>          # e.g. ...\\BuildServer-1.8\\dtm-plot-r1

Plots stand 80 apart along x (64 of plot, 16 of void), north toward the enemy. A bedrock walkway at the
plots' floor height runs along their south side, joined to every spawn, with each plot's signs on it.
"""
import os
import sys
import tempfile

import numpy as np

from pgmvox import B
from pgmvox.core.world import HERE, World, studio_root
from layouts import GROUND, LAYOUTS

PITCH = 80
WALK_Z = 66                       # the walkway's north edge, two south of every plot
MAT = {  # kind: (top id, top data, under id)
    "floor": (2, 0, 3), "low": (2, 0, 3), "hill": (2, 0, 3),
    "lane": (24, 0, 24), "stair": (24, 0, 24),
    "plaza": (98, 0, 1), "spawn": (159, 14, 1),
}
SIGNS = {
    "A": ["A Forecourt", "straight lane", "monument front,", "void in front"],
    "B": ["B Corner L", "lane turns once", "monument in a", "corner (2.3x!)"],
    "C": ["C Terrace", "monument 10 up", "stair west,", "hill east"],
    "D": ["D Side pocket", "lane straight", "monument in a", "pocket beside"],
}


def build():
    n = len(LAYOUTS)
    w = World(-8, -4, n * PITCH + 8, 80, 64)
    for k, (key, make) in enumerate(LAYOUTS.items()):
        L = make()
        R = L["R"]
        ox = k * PITCH
        for x in range(64):
            for z in range(64):
                kind = R.kind(x, z)
                if kind == "void":
                    continue
                h = int(R.h(x, z))
                top, dat, under = MAT[kind]
                for y in range(max(1, h - 6), h):
                    w.set(ox + x, y, z, 1 if y < h - 3 else under)
                w.set(ox + x, h, z, top, dat)
        mx, mz = L["monument"]
        hy = int(R.h(mx, mz)) + 3
        w.fill(ox + mx, hy, mz, ox + mx + 1, hy + 1, mz + 1, B.OBSIDIAN)
        for name, (ex, ez) in L["entries"].items():
            eh = int(R.h(ex, ez))
            w.fill(ox + ex, eh + 1, ez, ox + ex, eh + 3, ez, 35, 11)          # blue wool post
            w.sign(ox + ex, eh + 4, ez, ["attackers", "come from", "here:", name[:15]], rot=0)
        # the walkway, and a path from it up to the spawn's south edge
        sx, sz = L["spawn"]
        sh = int(R.h(sx, sz))
        south = max(z for z in range(64) if R.kind(sx, z) == "spawn")
        w.fill(ox + sx - 1, sh, south + 1, ox + sx + 1, sh, WALK_Z - 1, B.BEDROCK)
        w.fill(ox - 8, GROUND, WALK_Z, ox + PITCH - 9, GROUND, WALK_Z + 4, B.BEDROCK)
        if sh != GROUND:                                                    # a ramp where the spawn is higher
            for i in range(sh - GROUND):
                w.fill(ox + sx - 1, GROUND + i, WALK_Z - 1 - i, ox + sx + 1, GROUND + i, WALK_Z - 1 - i, B.BEDROCK)
        for j, line_set in enumerate([SIGNS[key]]):
            w.sign(ox + sx + 3, GROUND + 1, WALK_Z + 1, line_set, rot=0)
        w.sign(ox + sx - 3, GROUND + 1, WALK_Z + 1, ["north = enemy", "M = obsidian", "blue = attack", f"plot {key}"],
               rot=0)
    return w


def write(build_dir, world_dir):
    """pgmvox's own writer, with its script's project path pointed at this machine's pgm-studio. The script
    in pgmvox/data names /home/user/pgm-studio, the cloud checkout, so a copy with the local path runs here."""
    import subprocess
    src = open(os.path.join(HERE, "data", "write_world.cs"), encoding="utf-8").read()
    src = src.replace("/home/user/pgm-studio", studio_root().replace("\\", "/"))
    tmp = tempfile.mkdtemp(prefix="pgmvox-write-")
    script = os.path.join(tmp, "write_world.cs")
    open(script, "w", encoding="utf-8").write(src)
    r = subprocess.run(["dotnet", "run", script, "--", os.path.abspath(build_dir), os.path.abspath(world_dir)],
                       cwd=tmp, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:] or r.stdout[-2000:])
    return r.stdout.strip()


def main():
    out = sys.argv[1]
    w = build()
    tmp = tempfile.mkdtemp(prefix="dtm-plot-")
    w.save(tmp, "DTM plot round 1", (LAYOUTS["A"]()["spawn"][0], GROUND + 1, WALK_Z + 2))
    print(write(tmp, out))


if __name__ == "__main__":
    main()
