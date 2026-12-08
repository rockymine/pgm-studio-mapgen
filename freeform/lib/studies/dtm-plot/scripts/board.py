"""Each round-1 plot as the author left it, made into its whole board and walked the way the kit moves.

    python board.py <world-dir>       # renders/round2/board-<id>.png, routes-<id>.txt, plans/<id>.json

The author's gold mark is the point the board turns around by 180 degrees, so the enemy half is the plot
rotated about it. On that board a player:
  - walks, stepping up at most one block;
  - drops any height for nothing, because the standard kit carries a water bucket;
  - jumps a gap of up to four blocks (a sprint jump), landing no more than one higher;
  - bridges, only across the build zones the author marked in glass, at three times a walked block.
Every distinct route a team has to the enemy monument and to its own is found by searching, making the
ground the routes found so far use expensive, and searching again; a route is kept while it costs at most
1.6 times the best and shares under half its ground with the ones before it. Where both teams arrive at the
same moment is the front line.
"""
import heapq
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5, "tools"))
from anvil import World as Anvil  # noqa: E402

from pgmvox.plan.raster import Raster
from pgmvox.read.sketch import TEAM, Sheet
from layouts import LAYOUTS
from readback import read_plot

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "round2")
PLANS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plans")
PITCH = 80
WALKABLE = {"floor", "lane", "plaza", "spawn", "stair", "hill", "low"}
JUMP = 4                          # a sprint jump clears a four-block gap on the flat
BRIDGE_COST = 3.0                 # across a build zone the author marked
AIR_COST = 4.0                    # across any other void: DTM lets a player build anywhere under the height limit
DROP_COST = 1.5                   # a drop is a block walked plus the moment the bucket takes
KINDS = ["void", "floor", "lane", "plaza", "spawn", "stair", "hill", "low", "build"]
COLOURS = {"void": (34, 38, 52), "floor": (150, 175, 110), "lane": (190, 180, 140), "plaza": (205, 200, 185),
           "spawn": (200, 120, 120), "stair": (170, 160, 130), "hill": (225, 205, 120), "low": (120, 150, 100),
           "build": (150, 200, 230)}


def centre(middle_blocks):
    """The point the board turns about: the middle of the gold block(s)."""
    xs = [x + 0.5 for x, z in middle_blocks]
    zs = [z + 0.5 for x, z in middle_blocks]
    return sum(xs) / len(xs), sum(zs) / len(zs)


def image(x, z, c):
    return int(round(2 * c[0] - x - 1)), int(round(2 * c[1] - z - 1))


def whole_board(R, c):
    """The plot and its half turn as one raster: {(x, z): (kind, h, half)} with half 0 ours, 1 theirs."""
    cells = {}
    for x in range(64):
        for z in range(64):
            k = R.kind(x, z)
            if k == "void":
                continue
            h = int(R.h(x, z))
            cells[(x, z)] = (k, h, 0)
    for (x, z), (k, h, _) in list(cells.items()):
        ix, iz = image(x, z, c)
        if (ix, iz) not in cells:
            cells[(ix, iz)] = (k, h, 1)
    return cells


def neighbours(cells):
    """Edges {cell: [(cell, cost, how)]} for walking, dropping, jumping and bridging."""
    E = {}
    walk = {p for p, (k, h, _) in cells.items() if k in WALKABLE}
    build = {p for p, (k, h, _) in cells.items() if k == "build"}

    def add(a, b, cost, how):
        E.setdefault(a, []).append((b, cost, how))

    for (x, z) in walk:
        h = cells[(x, z)][1]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in walk:
                dh = cells[q][1] - h
                if dh <= 1:
                    add((x, z), q, 1.0 if dh >= -1 else DROP_COST, "walk" if dh >= -1 else "drop")
            # a jump straight across up to JUMP cells of not-ground, landing at most one higher
            for n in range(2, JUMP + 2):
                q = (x + dx * n, z + dz * n)
                between = [(x + dx * i, z + dz * i) for i in range(1, n)]
                if any(b in walk for b in between):
                    break
                if q in walk:
                    if cells[q][1] - h <= 1:
                        add((x, z), q, n + 0.5, "jump")
                    break
        # bridging: from ground onto a build-zone cell next to it, and along the zone
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in build:
                add((x, z), q, BRIDGE_COST, "bridge")
    for (x, z) in build:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in build:
                add((x, z), q, BRIDGE_COST, "bridge")
            elif q in walk:
                add((x, z), q, 1.0, "bridge")       # stepping off the bridge onto ground (towering is cheap)
    # every other cell of the board's box is open air a player can bridge across, a little dearer
    xs = [p[0] for p in cells]
    zs = [p[1] for p in cells]
    air = {(x, z) for x in range(min(xs) - 1, max(xs) + 2) for z in range(min(zs) - 1, max(zs) + 2)} - set(cells)
    for (x, z) in air:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in air or q in build:
                add((x, z), q, AIR_COST, "air")
            elif q in walk:
                add((x, z), q, 1.0, "air")
    for (x, z) in walk | build:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in air:
                add((x, z), q, AIR_COST, "air")
    return E


def dijkstra(E, starts, penalty=None):
    D = {s: 0.0 for s in starts}
    prev = {}
    pq = [(0.0, s) for s in starts]
    while pq:
        d, u = heapq.heappop(pq)
        if d > D.get(u, math.inf):
            continue
        for v, c, how in E.get(u, ()):
            if penalty and v in penalty:
                c *= penalty[v]
            nd = d + c
            if nd < D.get(v, math.inf):
                D[v] = nd
                prev[v] = (u, how)
                heapq.heappush(pq, (nd, v))
    return D, prev


def trace(prev, cell):
    path, hows = [cell], []
    while cell in prev:
        cell, how = prev[cell]
        path.append(cell)
        hows.append(how)
    return path[::-1], hows[::-1]


def true_cost(E, path):
    cost = 0.0
    for a, b in zip(path, path[1:]):
        cost += min(c for v, c, _ in E[a] if v == b)
    return cost


def routes(E, start, target, keep=5, slack=1.6):
    """Distinct routes, cheapest first: each search makes ground already used three times as dear."""
    found, penalty = [], {}
    best = None
    for _ in range(keep * 3):
        D, prev = dijkstra(E, [start], penalty)
        reach = [t for t in target if t in D]
        if not reach:
            break
        end = min(reach, key=D.get)
        path, hows = trace(prev, end)
        cost = true_cost(E, path)
        best = best or cost
        if cost > best * slack:
            break
        cells = set(path)
        if all(len(cells & set(p)) / len(cells) < 0.5 for p, _, _ in found):
            found.append((path, hows, cost))
            if len(found) >= keep:
                break
        for p in path:
            penalty[p] = penalty.get(p, 1.0) * 3.0
    return found


def E_half(cells):
    """The edges of our half alone: its ground and build zones, no bridging over open void."""
    half = {p: v for p, v in cells.items() if v[2] == 0}
    E = neighbours(half)
    return {a: [(b, c, h) for b, c, h in out if h != "air"] for a, out in E.items() if a in half}


def coarse(path, n=5):
    """The 5-block squares a route passes through, ignoring its first and last few steps: two routes that
    only start or end on different blocks of the same edge are the same route."""
    core = path[4:-4] if len(path) > 12 else path
    return {(x // n, z // n) for x, z in core}


def routes_from(E, starts, target, keep=5, slack=1.6):
    """Distinct routes from any of several starts (the front edge) to a target."""
    found, penalty, best = [], {}, None
    for _ in range(keep * 3):
        D, prev = dijkstra(E, starts, penalty)
        reach = [t for t in target if t in D]
        if not reach:
            break
        end = min(reach, key=D.get)
        path, hows = trace(prev, end)
        cost = true_cost(E, path)
        best = best or cost
        if cost > best * slack:
            break
        sq = coarse(path)
        if all(len(sq & coarse(p)) / max(1, len(sq)) < 0.6 for p, _, _ in found):
            found.append((path, hows, cost))
            if len(found) >= keep:
                break
        for q in path:
            penalty[q] = penalty.get(q, 1.0) * 6.0
    return found


def describe(path, hows, cells):
    hs = [cells[p][1] for p in path if p in cells]
    parts = []
    for kind, word in (("drop", "drops"), ("jump", "jumps"), ("bridge", "blocks bridged in a build zone"),
                       ("air", "blocks bridged over open void")):
        n = hows.count(kind)
        if n:
            parts.append(f"{n} {word}")
    halves = {cells[p][2] for p in path if p in cells}
    return f"{', '.join(parts) or 'walked all the way'}; heights {min(hs)}-{max(hs)}"


def ring(cells, mon):
    xs = [m[0] for m in mon]
    zs = [m[2] for m in mon]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    return [p for p in cells if cells[p][0] in WALKABLE and x0 - 3 <= p[0] <= x1 + 3 and z0 - 3 <= p[1] <= z1 + 3]


def main():
    world = sys.argv[1]
    w = Anvil(os.path.join(world, "region"))
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PLANS, exist_ok=True)
    for k, key in enumerate(LAYOUTS):
        R, monument, posts, middle = read_plot(w, k * PITCH)
        c = centre(middle)
        cells = whole_board(R, c)
        E = neighbours(cells)
        spawn_cells = [p for p, v in cells.items() if v[0] == "spawn" and v[2] == 0]
        sx = round(sum(p[0] for p in spawn_cells) / len(spawn_cells))
        sz = round(sum(p[1] for p in spawn_cells) / len(spawn_cells))
        own_spawn = min(spawn_cells, key=lambda p: (p[0] - sx) ** 2 + (p[1] - sz) ** 2)
        enemy_spawn = image(*own_spawn, c)
        own_mon = ring(cells, monument)
        enemy_mon = [image(*p, c) for p in own_mon]
        enemy_mon = [p for p in enemy_mon if p in cells and cells[p][0] in WALKABLE]
        attack = routes(E, enemy_spawn, own_mon)           # the enemy coming for our monument
        defend = routes(E, own_spawn, own_mon, keep=3)
        # within our half: the front edge is our ground nearest the turning point
        ours = [p for p, v in cells.items() if v[2] == 0 and v[0] in WALKABLE]
        dist = {p: math.dist(p, c) for p in ours}
        near = min(dist.values())
        front_edge = [p for p in ours if dist[p] <= near + 4]
        outbound = routes_from(E_half(cells), [own_spawn], front_edge, keep=6, slack=2.0)
        inbound = routes_from(E_half(cells), front_edge, own_mon, keep=6, slack=2.0)
        # the front line: every cell either team reaches, and who gets there first
        Da, _ = dijkstra(E, [enemy_spawn])
        Dd, _ = dijkstra(E, [own_spawn])
        own_walk = min(Dd[p] for p in own_mon if p in Dd)
        enemy_walk = min(Da[p] for p in own_mon if p in Da) if attack else math.inf
        front = [p for p in cells if p in Da and p in Dd and abs(Da[p] - Dd[p]) <= 1.0
                 and cells[p][0] in WALKABLE]

        # ---- the sheet ----
        xs = [p[0] for p in cells]
        zs = [p[1] for p in cells]
        B = Raster((min(xs) - 2, max(xs) + 2), (min(zs) - 2, max(zs) + 2), KINDS, base_h=0, base_kind="void")
        for (x, z), (kind, h, half) in cells.items():
            B.cell(x, z, h, kind, both=False)
        name = LAYOUTS[key]()["name"]
        S = Sheet(f"DTM plot {name} - the whole board, as the author left it")
        m = S.map(B.x_min, B.z_min, B.x_max, B.z_max, scale=5, title="THE BOARD AND ITS ROUTES",
                  legend="the plot turned 180 degrees about the gold mark (G); S spawns, M monuments (red ours, blue "
                         "theirs); red lines: our ways out of spawn to our front edge (white dots); blue lines: "
                         "the ways from that edge to our monument; pale blue: build zones")
        m.raster(B, COLOURS)
        m.heights(B, min_cells=20)
        m.zone(front, colour=(240, 200, 40), style="dots", step=2)
        blues = [(20, 60, 200), (70, 130, 240), (10, 30, 120), (110, 180, 250), (50, 100, 190), (140, 200, 255)]
        reds = [(190, 30, 30), (235, 110, 60), (140, 20, 60), (240, 150, 150), (200, 80, 20), (250, 190, 120)]
        for n, (path, hows, cost) in enumerate(inbound):
            m.route(path, blues[n % 6], width=3 if n == 0 else 2)
        for n, (path, hows, cost) in enumerate(outbound):
            m.route(path, reds[n % 6], width=3 if n == 0 else 2)
        m.zone(front_edge, colour=(255, 255, 255), style="dots", step=2)
        m.marker(*own_spawn, "S", TEAM["red"])
        m.marker(*enemy_spawn, "S", TEAM["blue"])
        mx = sum(mm[0] for mm in monument) / len(monument)
        mz = sum(mm[2] for mm in monument) / len(monument)
        m.marker(mx, mz, "M", TEAM["red"])
        emx, emz = 2 * c[0] - mx, 2 * c[1] - mz
        m.marker(emx, emz, "M", TEAM["blue"])
        m.marker(c[0], c[1], "G", (200, 160, 20))
        rows = [(f"{own_walk:.0f}", "defenders: spawn to their monument", "", None),
                (f"{enemy_walk:.0f}", "attackers: their spawn to our monument, cheapest way", "", None),
                (f"{enemy_walk / own_walk:.1f}x", "attackers' cheapest / defenders'", "3 to 4 (GO1)",
                 3 <= enemy_walk / own_walk <= 4 if own_walk else None)]
        lines = [f"{name}: board turned about {c}; defenders {own_walk:.0f}, attackers {enemy_walk:.0f}"]
        for label, group in (("out of spawn to the front", outbound), ("from the front to our monument", inbound)):
            for n, (path, hows, cost) in enumerate(group):
                d = describe(path, hows, cells)
                ends = f"ends {path[-1]}" if label.startswith("out") else f"starts {path[0]}"
                rows.append((f"{cost:.0f}", f"{label}, way {n + 1}: {d}; {ends}", "", None))
                lines.append(f"  {label}, way {n + 1}: cost {cost:.0f}, {len(path)} steps, {d}, {ends}")
        rows.append((f"{len(front)}", "front-line cells (both teams arrive within a block of each other)", "", None))
        S.table(rows, width=max(m.img.width, 1100))
        S.save(os.path.join(OUT, f"board-{key}.png"))
        with open(os.path.join(OUT, f"routes-{key}.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print("\n".join(lines))
        # ---- the clean plan, for the painters and round 2 ----
        plan = {
            "plot": key, "name": name, "turn_about": c, "spawn": own_spawn, "enemy_spawn": enemy_spawn,
            "monument": [list(mm[:3]) + [mm[3]] for mm in monument],
            "cells": [[x, z, kind, h] for (x, z), (kind, h, half) in sorted(cells.items()) if half == 0],
            "notes": "kind: spawn/plaza (built structure: red clay, stone brick), lane/stair (sandstone), "
                     "floor/low/hill (grown terrain: grass), build (a build zone: no ground). h is the top "
                     "block's y. Ground is solid to a bedrock floor at y 0. The other half of the board is "
                     "this plot turned 180 degrees about turn_about.",
        }
        with open(os.path.join(PLANS, f"{key}.json"), "w") as f:
            json.dump(plan, f)


if __name__ == "__main__":
    main()
