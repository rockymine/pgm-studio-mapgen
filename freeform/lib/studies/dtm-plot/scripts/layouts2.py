"""Round 2's new layouts, E and F: drawn with what the author ruled in round 1, and checked against it before
anything is built.

    python layouts2.py                    # renders/round2/new-<id>.png, new-readings.txt, plans/<id>.json

What round 1 taught, as this script applies and checks it (round1-feedback.md):
  - lanes and arms at least 10 wide, 12 the usual; narrower only where a plan says why
  - no dead ends: every piece is a route, a place to fight, or a place to hold
  - a monument's platform is odd-width and the monument stands on its axis; obsidian only as a 1x3;
    a bigger, softer monument where it is harder to reach
  - a spawn is not one straight lane: two ways out, and it sees its approaches
  - height comes in steps of 5-6; stairs are 5 wide and land on ground at both ends
  - a gap is a feature (a build zone, a drop) or it is not there
  - everything is solid to a bedrock floor at y 0
  - the middle is part of the layout, so the board is walked whole: the plot turns 180 degrees about the
    middle mark, and the walk ratio (GO1, 3-4x) is measured across it
"""
import json
import math
import os

from pgmvox.plan.raster import Raster
from pgmvox.read.sketch import TEAM, Sheet

from board import COLOURS, WALKABLE, coarse, describe, dijkstra, neighbours, routes_from, trace

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "round2")
PLANS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plans")
KINDS = ["void", "floor", "lane", "plaza", "spawn", "stair", "hill", "low", "build"]
MID, HIGH, LOW = 20, 26, 14
TURN = (32.0, -12.0)              # the middle mark: x -> 63 - x, z -> -25 - z


def plot():
    return Raster((0, 63), (-12, 63), KINDS, base_h=0, base_kind="void")


def stair(R, x0, x1, z0, z1, h_from, h_to, axis):
    """A flight between two levels over the rectangle, one block of rise per block of run, along `axis`
    ('z+': rising toward +z, 'z-', 'x+', 'x-'). Returns the cells it occupies."""
    run = abs(h_to - h_from)
    cells = []
    if axis[0] == "z":
        span = range(z0, z1 + 1)
        for i, z in enumerate(span if axis[1] == "+" else reversed(span)):
            h = h_from + (i + 1) * (1 if h_to > h_from else -1)
            if i >= run:
                break
            for x in range(x0, x1 + 1):
                R.cell(x, z, h, "stair", both=False)
                cells.append((x, z))
    else:
        span = range(x0, x1 + 1)
        for i, x in enumerate(span if axis[1] == "+" else reversed(span)):
            h = h_from + (i + 1) * (1 if h_to > h_from else -1)
            if i >= run:
                break
            for z in range(z0, z1 + 1):
                R.cell(x, z, h, "stair", both=False)
                cells.append((x, z))
    return cells


def split_level():
    R = plot()
    R.rect(6, 57, -12, -1, MID, "floor")                     # the middle field, its own image across the mark
    R.rect(6, 17, 0, 27, MID, "lane")                        # west lane, 12 wide, down to the monument
    R.rect(4, 18, 28, 42, MID, "plaza")                      # the monument's platform, 15 wide
    R.rect(12, 21, 43, 47, MID, "lane")                      # its back door to the spawn's west stair
    R.rect(24, 35, 0, 7, MID, "floor")                       # a step off the middle before the channel
    stair(R, 24, 35, 8, 13, MID, LOW, "z+")                  # down six into the channel
    R.rect(24, 35, 14, 29, LOW, "low")                       # the low channel, 12 wide
    R.rect(19, 35, 30, 40, LOW, "low")                       # ...widening into a sunken court beside the platform
    stair(R, 19, 23, 30, 34, LOW, MID, "x-")                 # 5-wide stair up from the court onto the platform
    R.rect(22, 41, 48, 61, HIGH, "spawn")                    # the spawn terrace, six above
    stair(R, 12, 16, 48, 53, MID, HIGH, "z+")                # west exit: down six to the platform's back door
    R.rect(12, 21, 54, 58, HIGH, "plaza")                    #  (its landing on the terrace)
    R.rect(42, 57, 16, 61, HIGH, "hill")                     # east exit: the high ledge, 16 wide, overlooking all
    stair(R, 46, 50, 10, 15, MID, HIGH, "z+")                # its north end steps down to the middle
    R.rect(44, 55, 0, 9, MID, "floor")                       # ...and on to the middle field
    for x in range(36, 42):                                  # between the ledge and the sunken court: a build zone,
        for z in range(18, 41):                              # six wide, to bridge across from above
            R.cell(x, z, LOW, "build", both=False)
    return dict(R=R, name="E  Split level", spawn=(31, 55), monument=(11, 35), monument_kind="obsidian 1x3",
                idea="raised spawn with two exits: west stairs down to the monument's platform, east onto a high "
                     "ledge that overlooks it all; attackers come down the west lane, up out of a sunken channel "
                     "beside the platform (below), or bridge off the ledge (above)")


def bowl():
    R = plot()
    R.rect(10, 53, -12, -1, MID, "floor")                    # the middle
    R.rect(6, 18, 0, 41, MID, "floor")                       # west rim, 13 wide, its edge a six-block drop into the bowl
    R.rect(45, 57, 0, 41, MID, "floor")                      # east rim, the same
    R.rect(19, 44, 14, 36, LOW, "low")                       # the bowl, six down, 26 across ...
    R.rect(19, 43, 14, 36, LOW, "plaza")                     # ... its floor 25 wide so the monument has an axis
    stair(R, 14, 18, 22, 28, MID, LOW, "x+")                 # 5-wide stairs down into the bowl from either rim
    stair(R, 44, 49, 22, 26, MID, LOW, "x-")
    for x in range(19, 44):                                  # north of the bowl, over the drop from the middle:
        for z in range(0, 14):                               # a build zone to bridge straight across
            R.cell(x, z, LOW, "build", both=False)
    R.rect(18, 45, 44, 61, HIGH, "spawn")                    # the spawn terrace, looking down into the bowl
    R.rect(6, 17, 42, 47, MID, "floor")                      # west rim's end, joined to ...
    stair(R, 12, 16, 48, 53, MID, HIGH, "z+")                # ... the spawn by a west stair
    R.rect(12, 17, 54, 58, HIGH, "plaza")
    R.rect(46, 57, 42, 47, MID, "floor")                     # east rim's end, joined the same way
    stair(R, 47, 51, 48, 53, MID, HIGH, "z+")
    R.rect(46, 51, 54, 58, HIGH, "plaza")
    stair(R, 29, 33, 32, 43, LOW, HIGH, "z+")                # the defenders' way down: a 5-wide stair, twelve
                                                             # steps from the terrace to the bowl floor
    return dict(R=R, name="F  Bowl", spawn=(31, 53), monument=(31, 19), monument_kind="obsidian 1x3",
                idea="the monument low in a bowl, overlooked from the raised spawn; attackers come along either "
                     "rim and drop in, take the stairs, or bridge across from the middle")


LAYOUTS2 = {"E": split_level, "F": bowl}


# ---------- the whole board and its checks ----------

def image(x, z):
    return int(round(2 * TURN[0] - x - 1)), int(round(2 * TURN[1] - z - 1))


def board(R):
    cells = {}
    for x in range(64):
        for z in range(-12, 64):
            k = R.kind(x, z)
            if k != "void":
                cells[(x, z)] = (k, int(R.h(x, z)), 0)
    for (x, z), (k, h, _) in list(cells.items()):
        q = image(x, z)
        if q not in cells:
            cells[q] = (k, h, 1)
    return cells


def widths(R):
    """The narrowest run of ground across each walkable cell, along x and along z: a piece is as wide as
    its narrower span. Returns cells narrower than 10 that are not stairs."""
    narrow = []
    for x in range(64):
        for z in range(-12, 64):
            k = R.kind(x, z)
            if k not in WALKABLE or k == "stair":
                continue
            def run(dx, dz):
                n, i = 1, 1
                while R.inside(x + dx * i, z + dz * i) and R.kind(x + dx * i, z + dz * i) in WALKABLE:
                    n += 1; i += 1
                i = 1
                while R.inside(x - dx * i, z - dz * i) and R.kind(x - dx * i, z - dz * i) in WALKABLE:
                    n += 1; i += 1
                return n
            landing = any(R.inside(x + i, z + j) and R.kind(x + i, z + j) == "stair"
                          for i in range(-5, 6) for j in range(-5, 6))
            if min(run(1, 0), run(0, 1)) < 10 and not landing:
                narrow.append((x, z))
    return narrow


def stairs_land(R):
    """Stair cells that do not join two levels: along one axis the ground must go up a step (or stay level) on
    one side and down a step (or stay level) on the other, and not stay level on both."""
    bad = []
    for x in range(64):
        for z in range(-12, 64):
            if R.kind(x, z) != "stair":
                continue
            h = R.h(x, z)
            ok = False
            for dx, dz in ((1, 0), (0, 1)):
                a, b = (x + dx, z + dz), (x - dx, z - dz)
                if not (R.inside(*a) and R.inside(*b)):
                    continue
                if R.kind(*a) not in WALKABLE or R.kind(*b) not in WALKABLE:
                    continue
                da, db = R.h(*a) - h, R.h(*b) - h
                if {da, db} in ({1, -1}, {0, -1}, {1, 0}):
                    ok = True
            if not ok:
                bad.append((x, z))
    return bad


def dead_ends(cells):
    """Coarse 6-block squares of our half that join the rest through only one neighbour and hold no spawn,
    monument or middle: a spur that goes nowhere."""
    sq = {}
    for (x, z), (k, h, half) in cells.items():
        if half == 0 and k in WALKABLE:
            sq.setdefault((x // 6, z // 6), set()).add(k)
    out = []
    for s, kinds in sq.items():
        n = sum(1 for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (s[0] + d[0], s[1] + d[1]) in sq)
        if n <= 1 and "spawn" not in kinds and s[1] * 6 > 0:
            out.append(s)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PLANS, exist_ok=True)
    lines = []
    for key, make in LAYOUTS2.items():
        L = make()
        R = L["R"]
        cells = board(R)
        E = neighbours(cells)
        mx, mz = L["monument"]
        own_mon = [p for p in cells if cells[p][2] == 0 and cells[p][0] in WALKABLE
                   and abs(p[0] - mx) <= 3 and abs(p[1] - mz) <= 3]
        sp = L["spawn"]
        enemy = image(*sp)
        Dd, _ = dijkstra(E, [sp])
        Da, _ = dijkstra(E, [enemy])
        own = min(Dd[p] for p in own_mon if p in Dd)
        att = min(Da[p] for p in own_mon if p in Da)
        inbound = routes_from(E, [enemy], own_mon, keep=6, slack=1.6)
        outbound = routes_from(E, [sp], [p for p in cells if cells[p][2] == 0 and p[1] < 0], keep=4, slack=1.6)
        narrow = widths(R)
        loose = stairs_land(R)
        dead = dead_ends(cells)
        # the platform under the monument: its width along x through the monument
        row = [x for x in range(64) if R.kind(x, mz) in ("plaza",) and R.h(x, mz) == R.h(mx, mz)]
        plat_w = (max(row) - min(row) + 1) if row else 0
        centred = row and (min(row) + max(row)) / 2 == mx
        xs = [p[0] for p in cells]
        zs = [p[1] for p in cells]
        B = Raster((min(xs) - 2, max(xs) + 2), (min(zs) - 2, max(zs) + 2), KINDS, base_h=0, base_kind="void")
        for (x, z), (k, h, half) in cells.items():
            B.cell(x, z, h, k, both=False)
        S = Sheet(f"DTM plot, round 2 - {L['name']} (new)")
        m = S.map(B.x_min, B.z_min, B.x_max, B.z_max, scale=5, title="THE WHOLE BOARD",
                  legend="our half at the bottom, turned 180 degrees about the middle mark G; S spawns, M monuments; "
                         "blue lines: the enemy's ways to our monument; red: ours out of spawn to the middle; "
                         "pale blue: build zones")
        m.raster(B, COLOURS)
        m.heights(B, min_cells=15)
        blues = [(20, 60, 200), (70, 130, 240), (10, 30, 120), (110, 180, 250), (50, 100, 190), (140, 200, 255)]
        reds = [(190, 30, 30), (235, 110, 60), (140, 20, 60), (240, 150, 150)]
        for n, (path, hows, cost) in enumerate(inbound):
            m.route(path, blues[n % 6], width=3 if n == 0 else 2)
        for n, (path, hows, cost) in enumerate(outbound):
            m.route(path, reds[n % 4], width=2)
        m.marker(*sp, "S", TEAM["red"])
        m.marker(*enemy, "S", TEAM["blue"])
        m.marker(mx + 0.5, mz + 0.5, "M", TEAM["red"])
        m.marker(*image(mx, mz), "M", TEAM["blue"])
        m.marker(*TURN, "G", (200, 160, 20))
        rows = [
            (f"{own:.0f}", "defenders: spawn to their monument", "", None),
            (f"{att:.0f}", "attackers: their spawn to our monument, cheapest way", "", None),
            (f"{att / own:.1f}x", "attackers' / defenders'", "3 to 4 (GO1)", 3 <= att / own <= 4),
            (f"{plat_w}", f"the monument's platform, wide ({L['monument_kind']})", "odd, monument on its axis",
             plat_w % 2 == 1 and bool(centred)),
            (f"{len(narrow)}", "cells of ground narrower than 10 (stairs aside)", "none, unless the plan says why",
             len(narrow) == 0),
            (f"{len(loose)}", "stair cells that do not land at both ends", "none", len(loose) == 0),
            (f"{len(dead)}", "dead-end squares", "none", len(dead) == 0),
        ]
        for n, (path, hows, cost) in enumerate(inbound):
            rows.append((f"{cost:.0f}", f"enemy way {n + 1}: {describe(path, hows, cells)}", "", None))
        for n, (path, hows, cost) in enumerate(outbound):
            rows.append((f"{cost:.0f}", f"our way out {n + 1}: {describe(path, hows, cells)}", "", None))
        S.table(rows, width=max(m.img.width, 1100))
        S.save(os.path.join(OUT, f"new-{key}.png"))
        lines.append(f"{L['name']}: own {own:.0f}, enemy {att:.0f}, ratio {att / own:.1f}, platform {plat_w} "
                     f"centred {bool(centred)}, narrow {len(narrow)}, loose stairs {len(loose)}, dead {len(dead)}")
        for n, (path, hows, cost) in enumerate(inbound):
            lines.append(f"   enemy way {n + 1}: {cost:.0f}, {describe(path, hows, cells)}")
        for n, (path, hows, cost) in enumerate(outbound):
            lines.append(f"   our way out {n + 1}: {cost:.0f}, {describe(path, hows, cells)}")
        with open(os.path.join(PLANS, f"{key}.json"), "w") as f:
            json.dump({"plot": key, "name": L["name"], "turn_about": TURN, "spawn": sp,
                       "monument": [[mx, R.h(mx, mz) + 3 + i, mz, "obsidian"] for i in range(3)],
                       "cells": [[x, z, k, h] for (x, z), (k, h, half) in sorted(cells.items()) if half == 0],
                       "idea": L["idea"]}, f)
    with open(os.path.join(OUT, "new-readings.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
