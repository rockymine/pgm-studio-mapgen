"""The four round-2 DTM plots painted as one temperate river valley in late summer.

    python gen.py [<world-dir>] [--no-write] [--render]

Reads ../../plans/{A,B,C,D}.json, builds one world with the plots 80 apart along x (A B C D, as
studies/dtm-plot/scripts/world.py lays them), writes it through pgmvox's writer with this machine's studio path,
and with --render draws the plots into ../renders/ through render.py.

The layout is the author's and is not changed: every column keeps its footprint and top height, the monuments
stand where and as they were, build zones stay air. What is added: every column solid to a bedrock floor at y 0,
the paint, two flights on plot A (the only plot with a rise of more than a block between two walked levels that
no flight bridged), and oak treads on every flight the plans already hold.

Palette (three families, named before painting):
  ground   grass (River biome, #91bd59) carrying small inset patches of dirt + coarse dirt, half and half,
           with podzol only at the centre of those patches and at the foot of walls, never touching grass;
           rock where the ground breaks (slope over 40 degrees): stone, andesite, cobblestone <= 30%,
           mossy cobblestone as specks; under the turf two ragged courses of dirt and coarse dirt, then rock in
           two alternating beds.
  built    weathered stone-brick work: the monument courts paved a quarter each of stone bricks, andesite,
           stone and cobblestone in setts about three across; the spawns laid in courses of stone brick and
           polished andesite; retaining walls of stone brick patched with cobblestone, a little mossy and
           cracked brick, seated on rock.
  accent   oak: the lanes are a packed-earth track (dirt, coarse dirt, oak planks a third each) kerbed with
           laid oak logs where they stand over a drop; every flight has oak treads and landings.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import zlib

import numpy as np

from pgmvox.core.world import HERE, World, studio_root
from pgmvox.geom.noise import fbm
from pgmvox.surface.terrain import slope_deg

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", "..", "tools", "world"))
from anvil import World as Anvil  # noqa: E402

# the author's world: the plans store only each column's top, so a passage under a top (C's corner walkway under
# the staircase wall) is read from here
BUILD_SERVER = os.environ.get("BUILD_SERVER") or sys.exit("set BUILD_SERVER to the build server folder")
AUTHOR_WORLD = os.path.join(BUILD_SERVER, "dtm-plot-r1")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))           # paint-temperate/
PLANS = os.path.join(ROOT, "..", "plans")
RENDERS = os.path.join(ROOT, "renders")
WORLD = os.path.join(BUILD_SERVER, "dtm-paint-temperate")
PITCH = 80
GROUND = 20
WALK_Z = 66
RIVER = 7                                       # biome: grass #91bd59, the warmest green short of savanna

# ---- blocks (1.8 ids) ------------------------------------------------------------------------------------
AIR, STONE, GRASS, DIRT, COBBLE, PLANKS, BEDROCK = 0, 1, 2, 3, 4, 5, 7
LOG, MOSSY_COBBLE, SBRICK, OAK_STAIRS, TALLGRASS, DANDELION, FLOWER = 17, 48, 98, 53, 31, 37, 38
ANDESITE, POLISHED_ANDESITE = (STONE, 5), (STONE, 6)
COARSE, PODZOL = (DIRT, 1), (DIRT, 2)
MONUMENT = {"obsidian": (49, 0), "emerald": (133, 0), "end stone": (121, 0), "gold": (41, 0)}

MADE = {"spawn", "plaza", "lane", "stair"}
GROWN = {"floor", "low", "hill"}
STAIR_DATA = {"e": 0, "w": 1, "s": 2, "n": 3}
DIRS = {"e": (1, 0), "w": (-1, 0), "s": (0, 1), "n": (0, -1)}

# what each plot needs added to be walkable: flights as (x0, x1, z0, z1, rises, base, top), each run one rise
# per two blocks (a tread, then a landing), the last row a landing level with the higher ground
ADDED = {
    "A": [  # the raised court (25) over the meadow (20) on both sides: a flight against each retaining wall,
            # foot on the meadow at z 12, head landing beside the court at z 22, 5 wide
        dict(x=(13, 17), z=(13, 22), rises="s", base=20, top=25),
        dict(x=(45, 49), z=(13, 22), rises="s", base=20, top=25),
    ],
}

# worn ground: where the routes cross the meadow, as polylines with a width (plot coordinates)
WORN = {
    "A": [([(8, 0), (9, 6), (12, 10), (15, 12)], 2.4), ([(55, 0), (54, 6), (50, 10), (47, 12)], 2.4)],
    "B": [([(28, 38), (27, 33), (24, 29), (21, 26)], 2.8), ([(56, 1), (49, 4), (40, 6), (31, 10)], 2.4)],
    "C": [([(42, 0), (45, 5), (49, 10), (49, 14)], 2.8), ([(20, 0), (14, 4), (10, 10), (10, 18), (12, 24)], 2.4),
          ([(8, 34), (12, 38), (20, 38), (26, 38)], 2.4)],
    "D": [([(12, 7), (8, 12), (5, 18), (4, 26)], 2.4), ([(21, 41), (24, 37), (26, 33)], 2.2),
          ([(16, 11), (22, 12), (27, 12)], 2.2)],
}


def load(key):
    with open(os.path.join(PLANS, f"{key}.json")) as f:
        return json.load(f)


def hashf(key, name, x, z, y=0):
    """A stable per-block number in [0, 1) for one named choice: picks that must not move when code moves."""
    h = (x * 73856093) ^ (z * 19349663) ^ (y * 83492791) ^ zlib.crc32(f"{key}/{name}".encode())
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(1 << 24)


def pick(r, table):
    acc = 0.0
    for share, blk in table:
        acc += share
        if r < acc:
            return blk
    return table[-1][1]


def blk(b):
    return b if isinstance(b, tuple) else (b, 0)


def setts(key, shape, spacing=3.0, n_kinds=4, name="setts"):
    """Each block's sett: the nearest of points jittered on a grid `spacing` apart, each point one of n kinds,
    so every kind takes an equal share in patches about `spacing` across."""
    rs = np.random.default_rng(zlib.crc32(f"{key}/{name}".encode()))
    gx, gz = int(shape[0] / spacing) + 3, int(shape[1] / spacing) + 3
    px = (np.arange(gx)[:, None] - 1 + rs.uniform(0.15, 0.85, (gx, gz))) * spacing
    pz = (np.arange(gz)[None, :] - 1 + rs.uniform(0.15, 0.85, (gx, gz))) * spacing
    kinds = rs.integers(0, n_kinds, (gx, gz))
    pts = np.stack([px.ravel(), pz.ravel()], 1)
    X, Z = np.meshgrid(np.arange(shape[0]) + 0.5, np.arange(shape[1]) + 0.5, indexing="ij")
    d = (X.ravel()[:, None] - pts[:, 0]) ** 2 + (Z.ravel()[:, None] - pts[:, 1]) ** 2
    return kinds.ravel()[np.argmin(d, 1)].reshape(shape)


def seg_dist(X, Z, pts):
    best = np.full(X.shape, 1e9)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        dx, dz = bx - ax, bz - az
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / max(1e-9, dx * dx + dz * dz), 0, 1)
        best = np.minimum(best, np.hypot(X - (ax + t * dx), Z - (az + t * dz)))
    return best


# ---- the plan as arrays -----------------------------------------------------------------------------------
def grid(plan, key):
    H = np.full((64, 64), -1, int)
    K = np.full((64, 64), "void", object)
    for x, z, kind, h in plan["cells"]:
        H[x, z], K[x, z] = h, kind
    face = {}                                   # (x, z): stair data, or "land" for a landing
    base = {}                                   # (x, z): the grown ground under an added flight
    added = []
    for fl in ADDED.get(key, []):
        (xa, xb), (za, zb) = fl["x"], fl["z"]
        assert fl["rises"] == "s"
        n = 0
        for z in range(za, zb + 1):
            step = z - za
            h = min(fl["top"], fl["base"] + 1 + step // 2)
            tread = step % 2 == 0 and h <= fl["top"]
            for x in range(xa, xb + 1):
                assert K[x, z] in GROWN and H[x, z] == fl["base"], (key, x, z, K[x, z], H[x, z])
                base[(x, z)] = H[x, z]
                H[x, z], K[x, z] = h, "stair"
                face[(x, z)] = STAIR_DATA["s"] if tread and z < zb else "land"
                n += 1
        added.append(f"{key}: flight x {xa}-{xb}, z {za}-{zb}, {fl['base']} to {fl['top']}, rising south, "
                     f"{xb - xa + 1} wide, {zb - za + 1} long ({n} columns)")
    # the plans' own flights: a tread faces the neighbour one higher, the top step is a landing
    walk = lambda x, z: 0 <= x < 64 and 0 <= z < 64 and K[x, z] not in ("void", "build")
    for x in range(64):
        for z in range(64):
            if K[x, z] != "stair" or (x, z) in face:
                continue
            face[(x, z)] = "land"
            for d, (dx, dz) in DIRS.items():
                if walk(x + dx, z + dz) and H[x + dx, z + dz] == H[x, z] + 1:
                    face[(x, z)] = STAIR_DATA[d]
                    break
    return H, K, face, base, added


def steps_report(key, H, K):
    """Every pair of walked neighbours more than a block apart, by the two heights: where a player cannot climb."""
    walk = (K != "void") & (K != "build")
    out = {}
    for x in range(64):
        for z in range(64):
            if not walk[x, z]:
                continue
            for dx, dz in ((1, 0), (0, 1)):
                a, b = x + dx, z + dz
                if a < 64 and b < 64 and walk[a, b] and abs(H[a, b] - H[x, z]) > 1:
                    lo, hi = sorted((H[x, z], H[a, b]))
                    kk = tuple(sorted((K[x, z], K[a, b])))
                    out[(lo, hi, kk)] = out.get((lo, hi, kk), 0) + 1
    return out


# ---- painting one plot -------------------------------------------------------------------------------------
def paint(w, ox, key, plan):
    H, K, face, base, added = grid(plan, key)
    sk = zlib.crc32(key.encode()) % 1000
    X, Z = np.meshgrid(np.arange(64), np.arange(64), indexing="ij")
    void = (K == "void") | (K == "build")
    made = np.isin(K, list(MADE))
    grown = np.isin(K, list(GROWN))

    deg = slope_deg(np.where(grown, H, 0), mask=grown)
    n_patch = fbm((64, 64), 5, seed=sk + 1)                       # earth patches about five across
    n_soil = fbm((64, 64), 7, seed=sk + 2)                        # how deep the soil runs under the turf
    n_bed = fbm((64, 64), 16, seed=sk + 3)                        # the rock beds' gentle wave
    n_wall = fbm((64, 64), 4, seed=sk + 4)                        # how deep a wall's masonry goes
    n_cover = fbm((64, 64), 9, seed=sk + 5)                       # where the ground cover is thick
    n_flower = fbm((64, 64), 6, seed=sk + 6)                      # where flowers cluster
    n_fern = fbm((64, 64), 5, seed=sk + 7)
    n_rag = fbm((64, 64), 3, seed=sk + 8)                         # ragged edges
    sett = setts(key, (64, 64))

    g = n_patch[grown] if grown.any() else np.zeros(1)
    t_earth = np.quantile(g, 0.90)                                # a tenth of the meadow in small earth patches
    t_podzol = np.quantile(g, 0.975)                              # their cores podzol

    # worn ground along the routes
    worn = np.zeros((64, 64), bool)
    fray = np.vectorize(lambda x, z: hashf(key, "fray", x, z))(X, Z)
    for pts, width in WORN.get(key, []):
        d = seg_dist(X + 0.5, Z + 0.5, pts) - 0.6 * n_rag            # the track's edge wanders
        worn |= d < width / 2 - 0.5                                   # a trodden core
        worn |= (d < width / 2 + 0.8) & (fray < 0.4)                  # frayed into the grass either side
    worn &= grown

    # the foot of a wall: grown cells beside made ground at least two higher
    foot = np.zeros((64, 64), int)                                # 1 touching the wall, 2 one further
    for x in range(64):
        for z in range(64):
            if not grown[x, z]:
                continue
            for r in (1, 2):
                hit = False
                for dx in range(-r, r + 1):
                    for dz in range(-r, r + 1):
                        if max(abs(dx), abs(dz)) != r:
                            continue
                        a, b = x + dx, z + dz
                        if 0 <= a < 64 and 0 <= b < 64 and made[a, b] and H[a, b] >= H[x, z] + 2:
                            hit = True
                if hit:
                    foot[x, z] = r
                    break

    # made cells near grown ground of the same height dissolve into it; lanes bleed earth into the grass beside
    def dist_to(mask, within):
        from scipy import ndimage
        if not mask.any():
            return np.full(mask.shape, 99.0)
        d = ndimage.distance_transform_cdt(~mask, metric="chessboard").astype(float)
        return np.where(within, d, 99)

    same_h_grown = np.zeros((64, 64), bool)
    for x in range(64):
        for z in range(64):
            if grown[x, z]:
                for dx, dz in DIRS.values():
                    a, b = x + dx, z + dz
                    if 0 <= a < 64 and 0 <= b < 64 and made[a, b] and K[a, b] != "stair" and H[a, b] == H[x, z]:
                        same_h_grown[x, z] = True
    d_made = dist_to(same_h_grown, made)
    # a lane wider than a road wants is a grassy causeway with the track worn down its middle: depth into the
    # lane from its edge, and how wide the lane is round each cell
    from scipy import ndimage
    lane = K == "lane"
    lane_depth = ndimage.distance_transform_cdt(np.pad(lane, 1), metric="chessboard")[1:-1, 1:-1]
    lane_wide = ndimage.maximum_filter(lane_depth, size=11) >= 6
    lane_edge = np.zeros((64, 64), bool)
    for x in range(64):
        for z in range(64):
            if grown[x, z]:
                for dx, dz in DIRS.values():
                    a, b = x + dx, z + dz
                    if 0 <= a < 64 and 0 <= b < 64 and K[a, b] == "lane" and H[a, b] == H[x, z]:
                        lane_edge[x, z] = True

    mon = plan["monument"]
    mcx = np.mean([m[0] for m in mon]) + 0.5
    mcz = np.mean([m[2] for m in mon]) + 0.5

    def rock(x, z, y):
        """The valley's rock in two beds that wave gently: stone-led and andesite-led, cobble and moss in both."""
        bed = int(math.floor((y + 2.5 * n_bed[x, z]) / 4)) % 2
        r = hashf(key, "rock", x, z, y)
        if bed == 0:
            return pick(r, [(0.52, STONE), (0.25, ANDESITE), (0.17, COBBLE), (0.06, MOSSY_COBBLE)])
        return pick(r, [(0.30, STONE), (0.48, ANDESITE), (0.17, COBBLE), (0.05, MOSSY_COBBLE)])

    def earth(x, z, y=0):
        return pick(hashf(key, "earth", x, z, y), [(0.5, DIRT), (0.5, COARSE)])

    def masonry(x, z, y):
        r = hashf(key, "wall", x, z, y)
        return pick(r, [(0.70, SBRICK), (0.14, COBBLE), (0.08, (SBRICK, 1)), (0.05, (SBRICK, 2)), (0.03, ANDESITE)])

    def lower_or_void(x, z, by=1):
        for d, (dx, dz) in DIRS.items():
            a, b = x + dx, z + dz
            if not (0 <= a < 64 and 0 <= b < 64) or void[a, b]:
                yield d
            elif K[a, b] != "stair" and H[a, b] <= H[x, z] - by:
                yield d

    stats = {}
    flora = 0
    for x in range(64):
        for z in range(64):
            if void[x, z]:
                continue
            h = int(H[x, z])
            wx = ox + x
            w.set(wx, 0, z, BEDROCK)
            kind = K[x, z]
            if kind in GROWN:
                soil = 2 + (1 if n_soil[x, z] > 0.28 else 0) - (1 if n_soil[x, z] < -0.28 else 0)
                # rock breaks through where the ground is steepest: on the slope, and on the brink of a drop
                brink = any(True for _ in lower_or_void(x, z, by=3))
                steep = deg[x, z] >= 34 or (brink and n_rag[x, z] > 0.38)
                if steep:
                    soil = 0
                for y in range(1, h):
                    w.set(wx, y, z, *blk(rock(x, z, y) if y < h - soil else earth(x, z, y)))
                # the top: rock where it breaks, worn ground on the routes, earth at walls and in patches
                if steep:
                    top = pick(hashf(key, "crag", x, z), [(0.42, STONE), (0.30, ANDESITE), (0.18, COBBLE),
                                                           (0.10, MOSSY_COBBLE)])
                elif deg[x, z] >= 26:
                    top = pick(hashf(key, "shoulder", x, z), [(0.5, GRASS), (0.3, COARSE), (0.2, DIRT)])
                elif foot[x, z] == 1:
                    top = PODZOL if n_rag[x, z] > -0.05 else COARSE
                elif foot[x, z] == 2 and n_rag[x, z] > -0.25:
                    top = earth(x, z)
                elif worn[x, z]:
                    top = earth(x, z)
                elif n_patch[x, z] > t_podzol:
                    top = PODZOL
                elif n_patch[x, z] > t_earth:
                    top = earth(x, z)
                elif lane_edge[x, z] and hashf(key, "bleed", x, z) < 0.35:
                    top = earth(x, z)
                else:
                    top = GRASS
                w.set(wx, h, z, *blk(top))
                stats[blk(top)] = stats.get(blk(top), 0) + 1
                # ground cover: on meadow grass only, never within ten of the monument
                if blk(top) == (GRASS, 0) and deg[x, z] < 26 and not steep and math.hypot(x + 0.5 - mcx, z + 0.5 - mcz) > 10:
                    dens = 0.05 + 0.22 * max(0.0, n_cover[x, z] + 0.2)
                    r = hashf(key, "cover", x, z)
                    if r < dens:
                        if n_flower[x, z] > 0.32 and hashf(key, "fl", x, z) < 0.55:
                            f = pick(hashf(key, "flk", x, z), [(0.45, (FLOWER, 8)), (0.35, (DANDELION, 0)),
                                                                (0.20, (FLOWER, 3))])
                        elif n_fern[x, z] > 0.3:
                            f = (TALLGRASS, 2)
                        else:
                            f = (TALLGRASS, 1)
                        w.set(wx, h + 1, z, *f)
                        flora += 1
                continue

            # ---- made ground ----
            if (x, z) in base:                                     # an added flight standing on the meadow
                b = base[(x, z)]
                for y in range(1, b + 1):
                    w.set(wx, y, z, *blk(rock(x, z, y) if y < b - 2 else earth(x, z, y)))
                for y in range(b + 1, h):
                    w.set(wx, y, z, *blk(masonry(x, z, y)))
            else:
                depth = 5 + (1 if n_wall[x, z] > 0.1 else 0) + (1 if n_wall[x, z] > 0.35 else 0)
                for y in range(1, h):
                    w.set(wx, y, z, *blk(masonry(x, z, y) if y >= h - depth else rock(x, z, y)))
            edges = list(lower_or_void(x, z))
            if kind == "stair":
                f = face[(x, z)]
                top = (PLANKS, 0) if f == "land" else (OAK_STAIRS, f)
            elif kind == "lane":
                if edges:
                    ax = 8 if edges[0] in ("e", "w") else 4               # a log lies along the edge it kerbs
                    top = (LOG, ax)
                else:
                    top = pick(hashf(key, "path", x, z), [(1 / 3, DIRT), (1 / 3, COARSE), (1 / 3, (PLANKS, 0))])
                    if d_made[x, z] <= 1 and hashf(key, "dis", x, z) < 0.3:
                        top = GRASS
                    if lane_wide[x, z]:
                        verge = lane_depth[x, z] + 1.2 * n_rag[x, z]
                        if verge < 3.2:
                            top = GRASS
                        elif verge < 4.2 and hashf(key, "verge", x, z) < 0.5:
                            top = GRASS if hashf(key, "verge2", x, z) < 0.6 else COARSE
            else:
                if edges:
                    top = SBRICK
                elif kind == "plaza":
                    top = [SBRICK, ANDESITE, STONE, COBBLE][sett[x, z]]
                else:                                                   # spawn: laid in courses
                    top = POLISHED_ANDESITE if z % 4 == 0 else ((SBRICK, 0) if (x + (z // 4)) % 7 else (STONE, 0))
                d = d_made[x, z]
                p = {1: 0.55, 2: 0.25, 3: 0.08}.get(int(d), 0.0)
                if p and not edges and hashf(key, "dis", x, z) < p:
                    top = GRASS if hashf(key, "dis2", x, z) < 0.65 else COARSE
            w.set(wx, h, z, *blk(top))
            stats[blk(top)] = stats.get(blk(top), 0) + 1

    passages = carve(w, ox, key, H, K, sett)
    for x, y, z, m in mon:
        w.set(ox + x, y, z, *MONUMENT[m])
    return dict(H=H, K=K, stats=stats, flora=flora, added=added, steps=steps_report(key, H, K),
                passages=passages)


_AUTHOR = None


def carve(w, ox, key, H, K, sett):
    """Air the author left inside a column's mass, kept as air where a player can walk into it.

    A gap in a column of the author's world is kept when it is at least two high and either its floor is level,
    within a block, with the top of a walked neighbour, or it joins side by side a gap that is: a passage
    entered on foot. Gaps under a whole raised section
    with nothing level beside them (A's court lifted five off its old floor, a three-block pocket on D) are the
    shells the brief asks to fill, and stay solid. A kept gap gets a floor of the court's setts and a masonry
    lining on every solid face round it, the ceiling included."""
    global _AUTHOR
    if _AUTHOR is None:
        _AUTHOR = Anvil(os.path.join(AUTHOR_WORLD, "region"))
    a = _AUTHOR
    k = "ABCD".index(key)
    aox = k * PITCH
    walked = (K != "void") & (K != "build")
    air, cand = set(), {}
    for x in range(64):
        for z in range(64):
            if not walked[x, z]:
                continue
            h = int(H[x, z])
            col = [a.get(aox + x, y, z)[0] for y in range(h + 1)]
            if col[h] == 0:
                continue
            y = 1
            while y < h:
                if col[y] != 0 or col[y - 1] == 0:
                    y += 1
                    continue
                y1 = y
                while y1 < h and col[y1] == 0:
                    y1 += 1
                gap = range(y, y1)                                       # air from y to y1 - 1, floor at y - 1
                floor = y - 1
                level = any(walked[x + dx, z + dz] and abs(int(H[x + dx, z + dz]) - floor) <= 1
                            for dx, dz in DIRS.values() if 0 <= x + dx < 64 and 0 <= z + dz < 64)
                if len(gap) >= 2:
                    cand[(x, z, y)] = (gap, level)
                y = y1
    # a passage is every gap joined, side by side, to one entered level from a walked neighbour
    todo = [c for c, (_, level) in cand.items() if level]
    seen = set(todo)
    while todo:
        x, z, y = todo.pop()
        gap = cand[(x, z, y)][0]
        air |= {(x, g, z) for g in gap}
        for (cx, cz, cy), (cg, _) in cand.items():
            if (cx, cz, cy) not in seen and abs(cx - x) + abs(cz - z) == 1 and set(cg) & set(gap):
                seen.add((cx, cz, cy))
                todo.append((cx, cz, cy))
    if not air:
        return []

    def lining(x, y, z):
        r = hashf(key, "lining", x, z, y)
        return pick(r, [(0.74, (SBRICK, 0)), (0.12, (COBBLE, 0)), (0.08, (SBRICK, 1)), (0.06, (SBRICK, 2))])

    floors = [(SBRICK, 0), ANDESITE, (STONE, 0), (COBBLE, 0)]
    for x, y, z in air:
        w.set(ox + x, y, z, AIR)
    for x, y, z in air:
        if (x, y - 1, z) not in air:
            w.set(ox + x, y - 1, z, *floors[sett[x, z]])
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
            p = (x + dx, y + dy, z + dz)
            if p in air or not (0 <= p[0] < 64 and 0 <= p[2] < 64):
                continue
            if w.get(ox + p[0], p[1], p[2])[0] != 0 and K[p[0], p[2]] in MADE:
                w.set(ox + p[0], p[1], p[2], *lining(*p))
    cols = sorted({(x, z) for x, y, z in air})
    return [f"{key}: kept {len(air)} air blocks in {len(cols)} columns, x {min(c[0] for c in cols)}-"
            f"{max(c[0] for c in cols)}, z {min(c[1] for c in cols)}-{max(c[1] for c in cols)}, "
            f"y {min(b[1] for b in air)}-{max(b[1] for b in air)}"]


def walkway(w, ox, key, plan, H):
    """Out of play: the bedrock walkway world.py lays south of the plots, a bedrock path down to each spawn and a
    sign naming the plot, so the author can walk from one plot to the next."""
    sx, sz = plan["spawn"]
    sh = int(H[sx, sz])
    south = max(z for z in range(64) if H[sx, z] >= 0 and z >= sz)
    w.fill(ox - 8, GROUND, WALK_Z, ox + PITCH - 9, GROUND, WALK_Z + 4, BEDROCK)
    h = sh
    for z in range(south + 1, WALK_Z):
        if h > GROUND and z > south + 1:
            h -= 1
        elif h < GROUND and z > south + 1:
            h += 1
        w.fill(ox + sx - 1, h, z, ox + sx + 1, h, z, BEDROCK)
    w.sign(ox + sx + 3, GROUND + 1, WALK_Z + 1, [plan["name"].replace("  ", " ")[:15], "painted:", "temperate",
                                                   "late summer"], rot=0)


def write(build_dir, world_dir):
    """pgmvox's writer with the script's project path pointed at this machine's pgm-studio (as world.py does)."""
    src = open(os.path.join(HERE, "data", "write_world.cs"), encoding="utf-8").read()
    src = src.replace("/home/user/pgm-studio", studio_root().replace("\\", "/"))
    tmp = tempfile.mkdtemp(prefix="pgmvox-write-")
    script = os.path.join(tmp, "write_world.cs")
    open(script, "w", encoding="utf-8").write(src)
    r = subprocess.run(["dotnet", "run", script, "--", os.path.abspath(build_dir), os.path.abspath(world_dir)],
                       cwd=tmp, capture_output=True, text=True)
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:] or r.stdout[-2000:])
    return r.stdout.strip()


def build():
    w = World(-8, -4, 4 * PITCH + 8, 80, 64)
    w.biome[:, :] = RIVER
    report = {}
    for k, key in enumerate("ABCD"):
        plan = load(key)
        r = paint(w, k * PITCH, key, plan)
        walkway(w, k * PITCH, key, plan, r["H"])
        report[key] = r
    return w, report


def main():
    args = sys.argv[1:]
    world_dir = next((a for a in args if not a.startswith("--")), WORLD)
    w, report = build()
    lines = []
    for key, r in report.items():
        lines.append(f"plot {key}: {sum(r['stats'].values())} columns, {r['flora']} plants of ground cover")
        for a in r["added"]:
            lines.append("  added " + a)
        for a in r["passages"]:
            lines.append("  passage " + a)
        tops = sorted(r["stats"].items(), key=lambda t: -t[1])
        lines.append("  tops: " + ", ".join(f"{i}:{d} {n}" for (i, d), n in tops))
        for (lo, hi, kk), n in sorted(r["steps"].items()):
            lines.append(f"  rise {lo}->{hi} between {kk[0]}/{kk[1]}: {n} cell edges")
    text = "\n".join(lines)
    print(text)
    os.makedirs(RENDERS, exist_ok=True)
    with open(os.path.join(RENDERS, "build-report.txt"), "w") as f:
        f.write(text + "\n")
    build_dir = os.path.join(ROOT, "build")
    os.makedirs(build_dir, exist_ok=True)
    plan_a = load("A")
    w.save(build_dir, "DTM plots painted - temperate", (plan_a["spawn"][0], GROUND + 1, WALK_Z + 2))
    if "--no-write" not in args:
        print(write(build_dir, world_dir))
    if "--render" in args:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.py")],
                       check=True)


if __name__ == "__main__":
    main()
