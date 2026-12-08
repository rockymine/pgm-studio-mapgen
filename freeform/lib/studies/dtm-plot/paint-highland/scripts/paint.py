"""The four DTM plots painted as a cold, windswept highland of grey stone: a hill fort on its rock.

    python paint.py [<out-world-dir>]      # default ...\\BuildServer-1.8\\dtm-paint-highland

Reads ../../plans/{A,B,C,D}.json and writes one world, the plots 80 apart along x in order A B C D, as
scripts/world.py lays them (with the same bedrock walkway along their south side). The build is also kept in
../build/ so render.py can draw it without reading the region files back.

Three families, named before any block was chosen:
  ground  (grown)  stone, andesite, gravel on the exposed flat; turf (grass, coarse dirt, podzol) only in the
                   lee of walls and on the lowest ground; snow lying only in the shade north of a high wall
  built   (made)   dressed stone: a floor of stone bricks with polished andesite and stone, walls of stone brick
                   with cracked and a little mossy brick, chiseled brick as kerb stones; spruce for the paths
                   (planks laid in trodden earth, log kerbs) and for every stair
  accent           the monument's own block, and the spruce timber against the grey
Biome: Extreme Hills (grass #8ab689), the cool green that sits beside grey stone and podzol.
"""
import json
import os
import sys
import tempfile

import numpy as np

from pgmvox.core.world import World
from pgmvox.core.orient import stair as stair_data
from pgmvox.geom.noise import fbm

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(STUDY, "scripts"))
from world import write  # noqa: E402  the round-1 writer with this machine's studio path

PITCH = 80
SY = 48
GROUND = 20
WALK_Z = 66
BIOME = 3                                  # Extreme Hills
MADE = {"spawn", "plaza", "lane", "stair"}
GROWN = {"floor", "low", "hill"}
MON = {"obsidian": (49, 0), "emerald": (133, 0), "end stone": (121, 0), "gold": (41, 0)}

# blocks
STONE, ANDESITE, POL_ANDESITE = (1, 0), (1, 5), (1, 6)
GRAVEL, COBBLE, BEDROCK = (13, 0), (4, 0), (7, 0)
DIRT, COARSE, PODZOL, GRASS = (3, 0), (3, 1), (3, 2), (2, 0)
BRICK, MOSSY_BRICK, CRACKED, CHISELED = (98, 0), (98, 1), (98, 2), (98, 3)
SPRUCE_PLANKS, SPRUCE_STAIRS = (5, 1), 134
SNOW_LAYER, TALLGRASS = 78, 31


# ---------------------------------------------------------------------------------------------------------
def load(key):
    d = json.load(open(os.path.join(STUDY, "plans", f"{key}.json")))
    H = np.full((64, 64), -1, dtype=int)
    K = np.full((64, 64), "void", dtype=object)
    for x, z, kind, h in d["cells"]:
        if kind == "build":
            K[x, z] = "build"                 # stays air: a build zone has no ground
            continue
        H[x, z] = h
        K[x, z] = kind
    return d, H, K


def add_flight(H, K, cells, notes, what):
    for (x, z), h in cells.items():
        H[x, z] = h
        K[x, z] = "stair"
    notes.append(what)


def edits(key, H, K):
    """What each plot needs to be walked, beyond its own layout. Returns notes and cells carved under the top."""
    notes, carve = [], []
    if key == "A":
        # The monument's section and the spawn stand 5 over the floor on both sides. A 5-wide flight on each side,
        # mirrored about the plaza's axis (x 31), runs out of the plaza's wall onto the floor: steps at 21..24
        # and a landing level with the plaza at 25. Placed toward the back of the plaza (z 21..25), so an attacker
        # walks the foot of the wall to reach it.
        west = {(13 + i, z): 21 + i for i in range(5) for z in range(21, 26)}
        east = {(49 - i, z): 21 + i for i in range(5) for z in range(21, 26)}
        add_flight(H, K, west, notes, "A: flight 5 wide, x 13-17 z 21-25, floor 20 up to the plaza at 25 (west)")
        add_flight(H, K, east, notes, "A: flight 5 wide, x 45-49 z 21-25, floor 20 up to the plaza at 25 (east)")
    if key == "C":
        # The corner walkway inside the staircase's wall: read off the author's world (dtm-plot-r1), not in the
        # plan, which records only each column's top. Floor at 20, air 21-25, roof of the raised corner at 26-28.
        for x in range(40, 43):
            for z in range(10, 21):
                carve.append((x, z, 21, 25))
        notes.append("C: corner walkway x 40-42 z 10-20 kept open under the raised corner (floor 20, 5 of headroom)")
    return notes, carve


# ---------------------------------------------------------------------------------------------------------
def neighbours(A, fill):
    """The four orthogonal neighbours of every cell of A, padded with fill: (east, west, south, north)."""
    P = np.pad(A, 1, constant_values=fill)
    return P[2:, 1:-1], P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2]


def dist_to(mask, cap=12, edge=True):
    """Chessboard distance to the nearest True cell (0 on it), capped."""
    from scipy import ndimage
    if not mask.any():
        return np.full(mask.shape, cap, dtype=float)
    P = np.pad(mask, 1, constant_values=edge)                # beyond the plot's edge is the void
    return np.minimum(ndimage.distance_transform_edt(~P)[1:-1, 1:-1], cap)


def strata(seed):
    """Rock beds by height: a sequence of (block mix) for y 0..SY, each bed 1-4 thick."""
    r = np.random.default_rng(seed)
    beds = []
    kinds = [("stone", 5, 4), ("andesite", 3, 3), ("cobble", 1, 1), ("stone", 2, 2)]
    w = np.array([k[1] for k in kinds], float)
    while len(beds) < SY + 8:
        name, _, thick = kinds[r.choice(len(kinds), p=w / w.sum())]
        if beds and beds[-1] == name:
            continue
        beds += [name] * int(r.integers(1, thick + 1))
    return beds


def rock(bed, u):
    """One rock block from a bed and a uniform draw: each bed is mostly its own block, the cobble kept to 30%."""
    if bed == "stone":
        return STONE if u < 0.8 else (ANDESITE if u < 0.95 else COBBLE)
    if bed == "andesite":
        return ANDESITE if u < 0.85 else STONE
    return COBBLE if u < 0.3 else (ANDESITE if u < 0.65 else STONE)


def paint_plot(w, key, ox):
    d, H, K = load(key)
    notes, carve = edits(key, H, K)
    seed = sum(map(ord, "highland" + key))
    r = np.random.default_rng(seed)
    solid = H >= 0
    made = np.isin(K, list(MADE))
    grown = np.isin(K, list(GROWN))
    mon = [(x, y, z, m) for x, y, z, m in d["monument"]]
    mx = np.mean([m[0] for m in mon]); mz = np.mean([m[2] for m in mon])
    X, Z = np.meshgrid(np.arange(64), np.arange(64), indexing="ij")
    near_mon = np.hypot(X - mx, Z - mz) <= 5.5

    Hn = np.where(solid, H, -99)
    e, wv, s, n = neighbours(Hn, -99)
    low_nb = np.minimum.reduce([e, wv, s, n])
    drop = Hn - low_nb                                       # how far the ground falls off this cell's lowest side
    rim = solid & (drop >= 2)                                # a cliff edge or the edge of the void
    # distance from the brink: the void, and any edge at this ground's height or lower where the ground falls two
    # or more (the wall of a higher terrace beside a cell is shelter, not a brink)
    rim_dist = dist_to(~solid | rim)
    for hv in np.unique(H[solid]):
        at = solid & (H == hv)
        rim_dist[at] = dist_to(~solid | (rim & (H <= hv)))[at]

    # --- shelter: the lee of a wall at least three over this ground, within six ---
    shelter = np.zeros((64, 64))
    shade = np.zeros((64, 64), bool)
    wall = solid & (K != "stair")                            # a flight is no wall: nothing lies in its lee
    for x in range(64):
        for z in range(64):
            if not grown[x, z]:
                continue
            h = H[x, z]
            best = 99
            for dx in range(-6, 7):
                for dz in range(-6, 7):
                    xx, zz = x + dx, z + dz
                    if 0 <= xx < 64 and 0 <= zz < 64 and wall[xx, zz] and H[xx, zz] >= h + 3:
                        m = max(abs(dx), abs(dz))
                        # only a wall the ground runs up to: no void between, so a terrace across a gap is no lee
                        if all(solid[x + round(dx * t / m), z + round(dz * t / m)] for t in range(1, m)):
                            best = min(best, m)
            shelter[x, z] = max(0.0, 1 - (best - 1) / 6) if best < 99 else 0.0
            # snow lies in the shade: a wall four or more higher, one to three blocks south of this cell
            for dz in (1, 2, 3):
                zz = z + dz
                if zz < 64 and wall[x, zz] and H[x, zz] >= h + 4:
                    shade[x, z] = True
                    break
    gh = H[grown]
    lowest = gh.min() if gh.size else 0
    varied = gh.size and gh.max() > lowest
    low_bonus = np.where(grown & (H == lowest), 0.35 if varied else 0.15, 0.0)
    n6 = fbm((64, 64), 9, octaves=3, seed=seed + 1)
    n4 = fbm((64, 64), 5, octaves=2, seed=seed + 2)
    n3 = fbm((64, 64), 5, octaves=2, seed=seed + 3)
    nsnow = fbm((64, 64), 3, octaves=2, seed=seed + 4)
    sloped = grown & ((drop == 1) | (np.maximum.reduce([e, wv, s, n]) - Hn == 1))
    eligible = grown & (rim_dist >= 3) & ~sloped
    turf_score = 1.0 * shelter + low_bonus + 0.3 * n6 + 0.04 * np.minimum(rim_dist, 6)
    share = 0.6 if varied else 0.45                         # how much of the sheltered, low ground carries turf
    cut = np.quantile(turf_score[eligible], 1 - share) if eligible.any() else 9
    turf = eligible & (turf_score >= cut)
    from scipy import ndimage
    turf = ndimage.binary_opening(turf, structure=np.ones((3, 3)))   # no turf thinner than three: a patch, not a seam
    # within the turf, podzol at the heart, ringed with coarse dirt, in grass: the stop list [podzol, coarse, grass, grass]
    q = np.quantile(n4[turf], [0.12, 0.27]) if turf.any() else (0, 0)
    # the stony ground: the stop list [coarse dirt, gravel, STONY, STONY] - patches of coarse dirt ringed in gravel
    bare = grown & ~turf
    gq = np.quantile(n3[bare], [0.09, 0.24]) if bare.any() else (0, 0)
    coarse_patch = ndimage.binary_opening(bare & (n3 < gq[0]) & (rim_dist >= 2), structure=np.ones((2, 2)))
    snow = grown & shade & (nsnow > -0.2) & ~near_mon & (rim_dist >= 1)

    # --- made-meets-grown: on the grown side a ragged worn apron, a block or three wide ---
    made_dist = dist_to(made, edge=False)
    apron_w = 1 + np.clip(np.round((fbm((64, 64), 5, 2, seed + 5) + 1) * 1.1), 0, 2)
    apron = grown & (made_dist <= apron_w) & ~rim

    beds = strata(seed + 6)
    boff = np.round(1.3 * fbm((64, 64), 18, 2, seed + 7)).astype(int)
    U = r.random((64, SY, 64))

    # cell(3) floor: a quarter each of stone bricks (two entries), polished andesite and stone
    floor_pick = r.integers(0, 4, size=(22, 22))
    FLOOR = [BRICK, BRICK, POL_ANDESITE, (43, 5)]           # the double stone-brick slab: brick, laid as a flag
    lane_pick = r.integers(0, 3, size=(32, 32))

    def setb(x, y, z, b):
        w.set(ox + x, y, z, b[0], b[1])

    for x in range(64):
        for z in range(64):
            if not solid[x, z]:
                continue
            h = int(H[x, z])
            kind = K[x, z]
            setb(x, 0, z, BEDROCK)
            for y in range(1, h):
                setb(x, y, z, rock(beds[y + boff[x, z] + 4], U[x, y, z]))
            if kind in MADE:
                # masonry from the top down to the foot: to the lower ground beside it, or six (ragged) over the void
                lows = [Hn[x + dx, z + dz] if 0 <= x + dx < 64 and 0 <= z + dz < 64 else -99
                        for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
                lo = min(lows)
                if lo < 0:
                    foot = h - 6 - int(U[x, 0, z] * 3)
                elif lo < h:
                    foot = max(lo + 1, h - 9)
                else:
                    foot = h - 2
                for y in range(max(1, foot), h):
                    u = U[x, y, z]
                    b = BRICK if u < 0.8 else (CRACKED if u < 0.95 or y > foot + 1 else MOSSY_BRICK)
                    setb(x, y, z, b)
                if lo < 0 and foot - 1 >= 1:
                    setb(x, foot - 1, z, COBBLE)                     # the footing course where masonry meets the rock
            elif turf[x, z]:
                setb(x, h - 1, z, DIRT if U[x, h - 1, z] < 0.5 else COARSE)
                if h - 2 >= 1 and U[x, h - 2, z] < 0.6:
                    setb(x, h - 2, z, DIRT)

            # --- the top ---
            if kind in ("plaza", "spawn"):
                if rim[x, z] or any(0 <= x + dx < 64 and 0 <= z + dz < 64 and grown[x + dx, z + dz]
                                    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    top = CHISELED if (x + z) % 6 == 0 else BRICK    # the kerb: a line of brick, a chiseled stone in six
                else:
                    top = FLOOR[floor_pick[x // 3, z // 3]]
                setb(x, h, z, top)
            elif kind == "lane":
                edge_x = any(not (0 <= x + dx < 64) or (not made[x + dx, z] and H[x + dx, z] != h) or
                             grown[x + dx, z] for dx in (1, -1))
                edge_z = any(not (0 <= z + dz < 64) or (not made[x, z + dz] and H[x, z + dz] != h) or
                             grown[x, z + dz] for dz in (1, -1))
                if edge_x and not edge_z:
                    setb(x, h, z, (17, 1 | 8))                       # a spruce log kerb lying along z
                elif edge_z and not edge_x:
                    setb(x, h, z, (17, 1 | 4))                       # along x
                elif edge_x and edge_z:
                    setb(x, h, z, (17, 1 | 12))                      # a corner: the log's bark all round
                else:
                    c = lane_pick[x // 2, z // 2]                    # cell(2): a third each
                    setb(x, h, z, (SPRUCE_PLANKS, COARSE, DIRT)[c])
            elif kind == "stair":
                up = None
                for dx, dz, name in ((1, 0, "e"), (-1, 0, "w"), (0, 1, "s"), (0, -1, "n")):
                    xx, zz = x + dx, z + dz
                    if 0 <= xx < 64 and 0 <= zz < 64 and H[xx, zz] == h + 1 and K[xx, zz] in MADE | GROWN:
                        up = name
                        break
                if up:
                    setb(x, h, z, (SPRUCE_STAIRS, stair_data(up)))
                else:
                    setb(x, h, z, SPRUCE_PLANKS)                     # a landing
            else:                                                    # grown
                if turf[x, z]:
                    v = n4[x, z]
                    top = PODZOL if v < q[0] else (COARSE if v < q[1] else GRASS)
                elif apron[x, z]:
                    u = U[x, h, z]
                    top = GRAVEL if u < 0.4 else (ANDESITE if u < 0.7 else (COBBLE if u < 0.9 else BRICK))
                elif coarse_patch[x, z]:
                    top = COARSE
                elif n3[x, z] < gq[1] and not rim[x, z]:
                    top = GRAVEL
                else:
                    u = U[x, h, z]
                    top = STONE if u < 0.5 else (ANDESITE if u < 0.88 else COBBLE)
                setb(x, h, z, top)
                if snow[x, z]:
                    w.set(ox + x, h + 1, z, SNOW_LAYER, 1 if nsnow[x, z] > 0.25 else 0)
                elif top == GRASS and not near_mon[x, z] and rim_dist[x, z] >= 2:
                    u = U[x, h + 1, z]
                    if u < 0.07:
                        w.set(ox + x, h + 1, z, TALLGRASS, 1)
                    elif u < 0.10:
                        w.set(ox + x, h + 1, z, TALLGRASS, 2)
    for x, z, y0, y1 in carve:
        for y in range(y0, y1 + 1):
            w.set(ox + x, y, z, 0)
        setb(x, y0 - 1, z, FLOOR[floor_pick[x // 3, z // 3]])        # the walkway's floor is the fort's floor
    carved = {(x, z) for x, z, _, _ in carve}
    for x, z, y0, y1 in carve:                                       # and its walls are the fort's walls
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, zz = x + dx, z + dz
            if (xx, zz) in carved or not (0 <= xx < 64 and 0 <= zz < 64) or H[xx, zz] < y1:
                continue
            for y in range(y0, y1 + 1):
                setb(xx, y, zz, BRICK if U[xx, y, zz] < 0.82 else CRACKED)
    for x, y, z, m in mon:
        b = MON[m]
        w.set(ox + x, y, z, b[0], b[1])
    w.biome[ox - w.x0: ox - w.x0 + 64, 0 - w.z0: 64 - w.z0] = BIOME
    return d, H, K, notes, turf, snow


def walkway(w, key, ox, d, H, K):
    """The plain bedrock walkway along the plots' south side, as in round 1, joined to each spawn."""
    sx, sz = d["spawn"]
    sh = int(H[sx, sz])
    south = max(z for z in range(64) if K[sx, z] == "spawn")
    w.fill(ox + sx - 1, sh, south + 1, ox + sx + 1, sh, WALK_Z - 1, 7)
    w.fill(ox - 8, GROUND, WALK_Z, ox + PITCH - 9, GROUND, WALK_Z + 4, 7)
    if sh != GROUND:
        for i in range(abs(sh - GROUND)):
            y = GROUND + i if sh > GROUND else GROUND - 1 - i
            w.fill(ox + sx - 1, y, WALK_Z - 1 - i, ox + sx + 1, y, WALK_Z - 1 - i, 7)
    w.sign(ox + sx + 3, GROUND + 1, WALK_Z + 1, [f"plot {key}", "highland", "north = enemy", ""], rot=0)


def build():
    w = World(-8, -8, 4 * PITCH + 8, 88, SY)
    w.biome[:] = BIOME
    out = {}
    for k, key in enumerate("ABCD"):
        ox = k * PITCH
        d, H, K, notes, turf, snow = paint_plot(w, key, ox)
        walkway(w, key, ox, d, H, K)
        out[key] = dict(notes=notes, turf=int(turf.sum()), snow=int(snow.sum()),
                        grown=int(np.isin(K, list(GROWN)).sum()))
    return w, out


def main():
    world_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("BUILD_SERVER") or sys.exit("set BUILD_SERVER to the build server folder"), "dtm-paint-highland")
    w, out = build()
    build_dir = os.path.join(HERE, "..", "build")
    sx, sz = json.load(open(os.path.join(STUDY, "plans", "A.json")))["spawn"]
    w.save(build_dir, "DTM plots painted - highland", (sx, 26, sz))
    for key, o in out.items():
        print(key, o)
    print(write(build_dir, world_dir))


if __name__ == "__main__":
    main()
