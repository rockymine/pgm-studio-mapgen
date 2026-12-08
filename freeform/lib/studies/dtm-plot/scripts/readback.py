"""The author's edits to the round-1 plots, read back from the world into plans and drawn as the round-2 sheet.

    python readback.py <world-dir>        # renders/round2/<id>.png, overview.png, readback.json

Every column of each 64x64 plot is read for its top block: red clay is the spawn, stone brick structure,
sandstone a lane or stair, grass and dirt terrain, glass a build zone the author marked; bedrock is the
walkway and is left out. Floating emerald, end stone, gold or obsidian is a monument; a blue wool post is
where attackers enter. The plans then go through the same measuring as round 1.
"""
import json
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5, "tools"))
from anvil import World as Anvil  # noqa: E402

from pgmvox.plan.raster import Raster
from layouts import COLOURS, GROUND, LAYOUTS, measure, sheet, overview, WALK
import layouts

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "round2")
PITCH = 80
KINDS = ["void", "floor", "lane", "plaza", "spawn", "stair", "hill", "low", "build"]
COLOURS2 = dict(COLOURS, build=(150, 200, 230))
MONUMENT = {133: "emerald", 121: "end stone", 49: "obsidian"}
MIDDLE = 41                      # gold: the author's //center mark for where the map's middle would be
TOP = {159: "spawn", 98: "plaza", 24: "lane", 2: "floor", 3: "floor", 1: "floor", 20: "build"}


def read_plot(w, ox):
    R = Raster((0, 63), (0, 63), KINDS, base_h=0, base_kind="void")
    monument, posts, middle = [], [], []
    for x in range(64):
        for z in range(64):
            col = [(y, *w.get(ox + x, y, z)) for y in range(0, 48)]
            solid = [(y, i, d) for y, i, d in col if i not in (0, 7, 63, 68)]
            for y, i, d in solid:
                if i in MONUMENT:
                    monument.append((x, y, z, MONUMENT[i]))
                if i == MIDDLE:
                    middle.append((x, z))
                if i == 35 and d == 11:
                    posts.append((x, y, z))
            ground = [(y, i, d) for y, i, d in solid if i in TOP]
            if not ground:
                continue
            y, i, d = ground[-1]
            kind = TOP[i]
            if i == 20:                       # glass marks a build zone; the ground under it, if any, still counts
                under = [g for g in ground if g[1] != 20]
                R.cell(x, z, (under[-1][0] if under else y), "build", both=False)
                continue
            R.cell(x, z, y, kind, both=False)
    # sandstone on a slope is a stair: a lane cell whose neighbour differs by exactly one
    for x in range(64):
        for z in range(64):
            if R.kind(x, z) != "lane":
                continue
            h = R.h(x, z)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if R.inside(x + dx, z + dz) and R.kind(x + dx, z + dz) in ("lane", "stair") \
                        and abs(R.h(x + dx, z + dz) - h) == 1:
                    R.cell(x, z, h, "stair", both=False)
                    break
    # the middle marks may stand north of the plot, where the rest of the board would be
    for x in range(-16, 80):
        for z in range(-40, 0):
            for y in range(0, 48):
                if w.get(ox + x, y, z)[0] == MIDDLE:
                    middle.append((x, z))
    return R, monument, posts, middle


def main():
    world = sys.argv[1]
    w = Anvil(os.path.join(world, "region"))
    os.makedirs(OUT, exist_ok=True)
    layouts.OUT = OUT
    layouts.COLOURS.update(COLOURS2)
    layouts.WALK = WALK | {"build"}
    report, paths = {}, []
    for k, (key, make) in enumerate(LAYOUTS.items()):
        before = make()
        R, monument, posts, middle = read_plot(w, k * PITCH)
        sx = [(x, z) for x in range(64) for z in range(64) if R.kind(x, z) == "spawn"]
        spawn = (round(sum(c[0] for c in sx) / len(sx)), round(sum(c[1] for c in sx) / len(sx))) if sx else before["spawn"]
        mxz = Counter((x, z) for x, y, z, _ in monument)
        mx = min(x for x, z in mxz) if mxz else before["monument"][0]
        mz = min(z for x, z in mxz) if mxz else before["monument"][1]
        cols = sorted({(p[0], p[2]) for p in posts})
        entries = {f"post at {x} {z}": (x, z) for x, z in cols} or before["entries"]
        L = dict(R=R, name=before["name"].replace("  ", "  ") + " - the author's edit", spawn=spawn,
                 door=before["door"], monument=(mx, mz), entries=entries, idea=before["idea"],
                 section=("z", mz), low=min(int(R.H[R.mask('void') == 0].min()) if (R.mask('void') == 0).any() else GROUND, GROUND),
                 hill=int(R.H.max()))
        M = measure(L)
        paths.append(sheet(key, L, M))
        kinds = Counter(R.kind(x, z) for x in range(64) for z in range(64))
        heights = Counter(int(R.h(x, z)) for x in range(64) for z in range(64) if R.kind(x, z) != "void")
        report[key] = {
            "monument": {"blocks": len(monument), "materials": dict(Counter(m[3] for m in monument)),
                         "min": [mx, min(y for _, y, _, _ in monument) if monument else None, mz]},
            "middle": ([sum(c[0] for c in middle) / len(middle), sum(c[1] for c in middle) / len(middle)]
                       if middle else None),
            "spawn": spawn, "entries": entries, "cells": dict(kinds), "floor_heights": dict(sorted(heights.items())),
            "own_walk": M["own"], "attackers": {n: c for n, (c, _) in M["enemy"].items()},
        }
        print(key, json.dumps(report[key]))
    with open(os.path.join(OUT, "readback.json"), "w") as f:
        json.dump(report, f, indent=1)
    print(overview(paths))


if __name__ == "__main__":
    main()
