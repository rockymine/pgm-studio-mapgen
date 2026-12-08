"""G, the first landscape layout: a natural DTM board, made in the order Alpine Mining II was made.

    python landscape.py                 # checks and renders only: renders/round3/G-*.png, G-readings.txt
    python landscape.py <out-world>     # and the world, e.g. ...\\BuildServer-1.8\\dtm-plot-landscape

The board is 64 across (x -32..31) and 140 long (z -70..69), one half (z < 0, red) turned 180 degrees about the
2x2 centre at (-1..0, -1..0). The order of work, as the author made Alpine Mining II:

1. places: the spawn, a cave in the back peak's east face; the monument in a hollow off the board's axis, so the
   two monuments stand diagonally and players rotate through the middle
2. the main road, spawn -> monument -> middle, and two branches that each lead somewhere: a high road along the
   west shoulder, and a shelf road over the hollow's east cliff
3. the river, from a spring under the spawn down the valley to the middle, where it falls off the side
4. the terrain round them: a trough (the middle lower than the edges), a real peak at the back, a lower one
   opposite, the shoulder, the cliffed shelf, the hollow levelled for the fight round the monument
5. the cave: from the river by the monument, under the shoulder, out at its far foot, iron inside
6. paint by slope, roads, water, trees (the author's own, from the tree showcase), the markers

Every number here is this board's.
"""
import gzip
import json
import math
import os
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

from pgmvox import B, World
from pgmvox.geom import noise
from pgmvox.geom.shapes import ellipse_distance, island, polyline
from pgmvox.ground import landform as L
from pgmvox.plan import graph as G
from pgmvox.plan.graph import PlanRules
from pgmvox.plan.raster import Raster, Symmetry
from pgmvox.routes import route as R
from pgmvox.surface import terrain as T
from pgmvox.scenery.trees import Tree, plant
from pgmvox.volume import under

import importlib.util  # noqa: E402
_ANVIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", "tools", "anvil.py")
_spec = importlib.util.spec_from_file_location("anvil_tools", _ANVIL)
_anvil = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_anvil)
parse_nbt = _anvil.parse_nbt                 # the repository's reader, not the pip package of the same name

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "renders", "round3")
SHOWCASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6, "pgm-buildlog", "assets", "tree-showcase")  # beside this repository

X0, Z0, NX, NZ = -32, -70, 64, 140
SYM = Symmetry("half")
X, Z = np.meshgrid(np.arange(X0, X0 + NX), np.arange(Z0, Z0 + NZ), indexing="ij")
RED = Z < 0

# 1. places
SPAWN = (-15, -59)            # inside the cave in the peak's east face
MOUTH = (-9, -56)             # where the cave opens onto its terrace
MONUMENT = (9, -41)
MIDDLE = (-0.5, -0.5)
MAX_TREES = 14             # pairs: a few stands on the slopes, not a forest over the fight

# 2. roads (red half), each ending where it meets something
MAIN = [MOUTH, (-4, -53), (1, -49), (5, -45), MONUMENT, (12, -34), (13, -26), (10, -18), (5, -11), (1, -5), (0, -2)]
SHOULDER = [(-11, -53), (-15, -46), (-18, -38), (-19, -30), (-18, -22), (-16, -17)]
DESCENT = [(-16, -17), (-18, -13), (-19, -9), (-16, -5), (-10, -3)]      # a footpath with steps off the shoulder's end
SHELF = [(1, -49), (9, -55), (18, -55), (24, -48), (25, -38), (24, -28), (20, -19), (13, -11), (6, -6)]

# 3. the river
RIVER = [(-1, -60), (-3, -52), (-4, -45), (-6, -38), (-7, -30), (-9, -22), (-14, -13), (-21, -7), (-28, -4),
         (-34, -3)]

# 5. the cave: (x, floor y, z)
CAVE = [(-9, 0, -40), (-14, 0, -36), (-19, 0, -31), (-23, 0, -25), (-25, 0, -19)]


def base():
    ax = np.abs(X + 0.5) / 32
    az = np.abs(Z + 0.5) / 70
    return (14 + 15 * ax ** 1.6 + 8 * az ** 1.4
            + 2.2 * noise.fbm(X.shape, 22, 4, seed=7) + 1.0 * noise.fbm(X.shape, 8, 3, seed=8))


def land():
    """The board's outline: ragged sides drawn in toward the middle, so the middle is a neck."""
    neck = 9 * np.exp(-((np.arange(Z0, Z0 + NZ) + 0.5) / 15.0) ** 2)
    west = 1 + neck + 2.5 * np.abs(noise.fbm((NX, NZ), 10, 2, seed=3)[0])
    east = 1 + neck + 2.5 * np.abs(noise.fbm((NX, NZ), 10, 2, seed=4)[0])
    west = np.broadcast_to(np.round(west)[None, :], (NX, NZ))
    east = np.broadcast_to(np.round(east)[None, :], (NX, NZ))
    m = island(X, Z, (X0, Z0, X0 + NX - 1, Z0 + NZ - 1), west=west, east=east, north=1, south=1)
    return m & SYM.image(m)


def ground():
    H = base()
    # 4. the forms, red half
    H = L.spire(H, X, Z, (-21, -61), r=15, top=48, taper=1.25, jag=0.18, seed=1, rz=12)       # the back peak
    H = L.spire(H, X, Z, (23, -64), r=10, top=39, taper=1.1, jag=0.2, seed=2, rz=8)           # the lesser one
    # the shoulder: a ridge lifted along its own road, so the road runs on the crest rather than cutting it
    d, s = polyline(X, Z, SHOULDER)
    crest = np.interp(s, [0, 9, 32, 41], [28, 31, 31, 29])
    rough = 1.5 * noise.fbm(X.shape, 7, 3, seed=11)
    ridge = crest - np.maximum(0, d - 2.5) * (1.15 + 0.25 * rough) + 0.6 * rough
    H = np.where(d < 16, np.maximum(H, ridge), H)
    H = L.scarp(H, X, Z, [(19, -66), (20, -52), (21, -38), (19, -26), (14, -15)], 9, side=1, cliff=2,
                talus=3, reach=16)                                                              # the shelf
    H = L.level(H, ellipse_distance(X, Z, MONUMENT, 8, 7, angle=10), top=20, inner=1.0, outer=1.8)
    H = L.level(H, np.hypot(X - MOUTH[0], Z - MOUTH[1]), top=28, inner=4.5, outer=8)          # the terrace
    H = L.level(H, ellipse_distance(X, Z, MIDDLE, 11, 8), top=16, inner=1.0, outer=1.7)
    # 3. the river, cut before the roads are graded over it
    H, river = L.watercourse(H, X, Z, RIVER, width=4, depth=2, bank=2, fall_min=2, reach_min=8, lowest=8)
    wet = river.mask
    roads, laid = [], np.zeros(H.shape, bool)
    for name, pts, width, grade in (("main", MAIN, 4, 1 / 8), ("shoulder", SHOULDER, 3, 1 / 6),
                                     ("shelf", SHELF, 3, 1 / 6), ("descent", DESCENT, 2, 0.9)):
        p = R.smooth([(float(a), float(b)) for a, b in pts], 2)
        H, level = L.grade(H, X, Z, p, width=width, max_grade=grade, shoulder=3, water=wet, keep=laid)
        roads.append((name, p, width, level))
        laid |= R.footprint(X, Z, p, width)
    H = L.hold(H, river)
    # the whole board: the red half and its image
    H = SYM.field(H, keep=RED)
    river_mask = SYM.field(river.mask, keep=RED).astype(bool)
    surface = SYM.field(np.where(river.mask, river.surface, 0), keep=RED)
    laid = SYM.field(laid, keep=RED).astype(bool)
    return np.round(H).astype(int), river_mask, surface.astype(int), roads, laid


def image_pts(pts):
    return [SYM.point(x, z) for x, z in pts]


# ---------- checks ----------

def checks(H, river, land_mask):
    lines = []
    Hc = np.where(land_mask, H, 0)
    plan = Raster.from_heights(Hc, X0, Z0, water=river)
    plan.K[~land_mask] = plan.kinds.get("void", plan.kinds["steep"]) if "void" in plan.kinds else plan.K[~land_mask]
    plan.H[~land_mask] = -64
    E = G.graph(plan, {"ground", "water"}, rules=PlanRules(jumps=True, max_drop=None, max_gap=3.0))
    them_spawn = SYM.point(*SPAWN)
    them_mon = SYM.point(*MONUMENT)

    def near(D, at, r=2):
        c = [(x, z) for x in range(int(at[0]) - r, int(at[0]) + r + 1)
             for z in range(int(at[1]) - r, int(at[1]) + r + 1) if (x, z) in D]
        return min(D[k] for k in c) if c else None
    D_us, _ = G.dijkstra(E, [MOUTH])
    D_them, _ = G.dijkstra(E, [SYM.point(*MOUTH)])
    defend = near(D_us, MONUMENT)
    attack = near(D_them, MONUMENT)
    lines.append(f"walk, our spawn to our monument: {defend}; their spawn to our monument: {attack}; "
                 f"ratio {attack / defend:.1f}x (3-4 wanted)" if defend and attack else
                 f"walk: defend {defend}, attack {attack} (one not reached)")
    lines.append(f"their spawn reached from ours: {near(D_us, SYM.point(*MOUTH))}; "
                 f"their monument from ours: {near(D_us, them_mon)}")
    dry = land_mask & ~river
    lines.append(f"ground reached from our spawn: {sum(1 for c in D_us if dry[c[0] - X0, c[1] - Z0])} of "
                 f"{int(dry.sum())} dry columns")
    deg = T.slope_deg(Hc)
    for name, at, r in (("monument", MONUMENT, 12), ("middle", (0, 0), 12)):
        m = dry & (np.hypot(X - at[0], Z - at[1]) <= r)
        lines.append(f"fightable (slope <= 14 deg) within {r} of the {name}: {100 * (deg[m] <= 14).mean():.0f}%")
    m = dry & RED
    lines.append(f"fightable over the red half: {100 * (deg[m] <= 14).mean():.0f}%; "
                 f"cliff (> 55 deg): {100 * (deg[m] > 55).mean():.0f}%")
    ax = np.abs(X + 0.5)
    mid = dry & (np.abs(Z + 0.5) < 20)
    edge = mid & (ax > 12)
    centre = mid & (ax < 6)
    if edge.any() and centre.any():
        lines.append(f"trough: the middle's centre {np.median(H[centre]):.0f}, its edges {np.median(H[edge]):.0f}")
    return lines


def road_rise(roads, H):
    out = []
    for name, pts, width, (s, level) in roads:
        s, level = np.asarray(s), np.asarray(level)
        rises = [abs(np.interp(a + 40, s, level) - np.interp(a, s, level)) for a in np.arange(0, s[-1] - 40, 4)]
        turns = []
        for a in np.arange(0, s[-1] - 10, 5):
            p0 = [np.interp(a, s, [q[0] for q in pts[:len(s)]]) if len(pts) == len(s) else 0]
        out.append(f"{name}: {s[-1]:.0f} long, rise per 40 blocks median {np.median(rises) if rises else 0:.1f}, "
                   f"max {max(rises) if rises else 0:.1f}")
    return out


# ---------- trees: the author's own, from the tree showcase ----------

def showcase_trees(kinds=("tall-spruce", "tiny-spruce", "large-pine")):
    cat = json.load(open(os.path.join(SHOWCASE, "catalog.json")))["trees"]
    out = {}
    for t in cat:
        if t["kind"] not in kinds:
            continue
        nbt = parse_nbt(gzip.open(os.path.join(SHOWCASE, "schematics", t["name"] + ".schematic")).read())
        nbt = nbt[1] if isinstance(nbt, tuple) else nbt
        w, h, ln = nbt["Width"], nbt["Height"], nbt["Length"]
        ids, data = nbt["Blocks"], nbt["Data"]
        blocks = []
        for y in range(h):
            for z in range(ln):
                for x in range(w):
                    i = (y * ln + z) * w + x
                    b = ids[i] & 0xFF
                    if b:
                        blocks.append((x, y, z, b, data[i] & 0x0F))
        logs = [b for b in blocks if b[3] in (17, 162)]
        if not logs:
            continue
        y0 = min(b[1] for b in logs)
        foot = min((b for b in logs if b[1] == y0), key=lambda b: (b[0], b[2]))
        rel = tuple((x - foot[0], y - y0, z - foot[2], b, d) for x, y, z, b, d in blocks if y >= y0)
        crown = max(max(abs(b[0]), abs(b[2])) for b in rel)
        out.setdefault(t["kind"], []).append(Tree(t["name"], t["kind"], rel, crown, max(b[1] for b in rel) + 1))
    return out


# ---------- world ----------

def build(out):
    H, river, surface, roads, laid = ground()
    land_mask = land()
    H = np.where(land_mask, H, 0)
    w = World(X0, Z0, NX, NZ, sy=80)
    top = T.by_angle([(28, (B.GRASS, 0)), (40, (B.DIRT, 1)), (55, (B.STONE, 5)), (90, (B.STONE, 0))])
    T.lay(w, H, mask=land_mask, top=top)
    for x in range(X0, X0 + NX):
        for z in range(Z0, Z0 + NZ):
            i, k = x - X0, z - Z0
            if land_mask[i, k]:
                w.set(x, 0, z, B.BEDROCK)
            elif abs(z + 0.5) < 24:
                w.set(x, 0, z, 20)                                    # glass at y 0: a build zone, while building
    T.fill_water(w, H, np.where(river, surface, 0), bed=[T.Paint((B.GRAVEL, 0))], mask=river & land_mask)
    for name, pts, width, (s, level) in roads:
        for p in (pts, image_pts(pts)):
            R.pave(w, H, X, Z, p, width=width, water=river, surface=((B.GRAVEL, 0), (B.DIRT, 1), (B.COBBLE, 0)),
                   weights=(0.5, 0.35, 0.15), level=lambda v, s=s, level=level: np.interp(v, s, level),
                   seed=len(name))
    for name, pts, width, (s_, level) in roads:
        if name == "descent":
            for p in (pts, image_pts(pts)):
                R.steps(w, H, X, Z, p, width=2)
    # the cave, red and its image
    floor_at = {}
    for x, _, z in CAVE:
        floor_at[(x, z)] = int(min(H[x - X0, z - Z0] for x, _, z in CAVE[:1] + CAVE[-1:])) if False else None
    y_a = int(H[CAVE[0][0] - X0, CAVE[0][2] - Z0]) + 1
    y_b = int(H[CAVE[-1][0] - X0, CAVE[-1][2] - Z0]) + 1
    dip = [0, 2.5, 4, 2.5, 0]                                 # deeper under the crest than at its mouths
    pts = [(x, y_a + (y_b - y_a) * j / (len(CAVE) - 1) - dip[j], z) for j, (x, _, z) in enumerate(CAVE)]
    way = under.wander(pts, r=(1.8, 2.6), swing=1.6, seed=5, mouth=3.2)
    for p in (way, [[*SYM.point(q[0], q[2])[:1], q[1], SYM.point(q[0], q[2])[1], q[3]] for q in way]):
        under.tunnel(w, [tuple(q) for q in p], cover=2)
    rng = np.random.default_rng(9)
    for (x, z) in ((-19, -31), SYM.point(-19, -31)):
        y = int(round(y_a + (y_b - y_a) * 0.5)) - 4
        for dx, dz in ((0, 0), (1, 0), (0, 1)):
            w.set(int(x) + dx, y, int(z) + dz, B.IRON_ORE if hasattr(B, "IRON_ORE") else 15)
    # the spawn: a cave in the peak's east face, its floor the terrace's
    for (sx, sz), wool, (mx, mz) in ((SPAWN, 14, MOUTH), (SYM.point(*SPAWN), 11, SYM.point(*MOUTH))):
        fy = int(H[int(mx) - X0, int(mz) - Z0]) + 1
        under.tunnel(w, [(mx, fy, mz, 3.0), ((mx + sx) / 2, fy, (mz + sz) / 2, 3.6), (sx, fy, sz, 4.2)], cover=2)
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                w.set(int(sx) + dx, fy - 1, int(sz) + dz, 159, wool)
    # monuments: two of obsidian standing on the hollow's floor
    for mx, mz in (MONUMENT, SYM.point(*MONUMENT)):
        y = int(H[int(mx) - X0, int(mz) - Z0])
        w.fill(int(mx), y + 1, int(mz), int(mx), y + 2, int(mz), B.OBSIDIAN)
    # the 2x2 centre in gold
    for x in (-1, 0):
        for z in (-1, 0):
            w.set(x, int(H[x - X0, z - Z0]), z, 41)
    # trees, the author's own, on slopes clear of roads, water, monument, middle, spawn terrace
    lib = showcase_trees()
    deg = T.slope_deg(H)
    keep_clear = (laid | river | (ellipse_distance(X, Z, MONUMENT, 13, 12) < 1)
                  | (np.hypot(X + 0.5, Z + 0.5) < 13) | (np.hypot(X - MOUTH[0], Z - MOUTH[1]) < 7))
    from scipy.ndimage import distance_transform_edt
    clear = distance_transform_edt(~keep_clear)              # blocks to the nearest road, water or fight ground
    zone = land_mask & RED & ~keep_clear & (deg > 8) & (deg < 45) & (Z > -68)
    cells = np.argwhere(zone)
    rng.shuffle(cells)
    planted, n = [], 0
    kinds = [k for k in ("tall-spruce", "tiny-spruce") if k in lib and lib[k]]
    small = {k: [t for t in lib[k] if t.crown <= 4] or lib[k] for k in kinds}
    for i, k in cells[:3000]:
        if n >= MAX_TREES:
            break
        x, z = int(X[i, k]), int(Z[i, k])
        kind = kinds[int(rng.integers(len(kinds)))]
        tree = small[kind][int(rng.integers(len(small[kind])))]
        if clear[i, k] <= tree.crown + 1:                     # the whole crown clear of roads and fight ground
            continue
        if any(math.hypot(x - a, z - b) < 1.2 * (tree.crown + r) for a, b, r in planted):
            continue
        turn = int(rng.integers(4))
        if plant(w, x, z, tree, turn):
            ix, iz = SYM.point(x, z)
            plant(w, int(ix), int(iz), tree, (turn + 2) % 4)
            planted.append((x, z, tree.crown))
            n += 1
    tmp = tempfile.mkdtemp(prefix="dtm-g-")
    mx, mz = MOUTH
    w.save(tmp, "DTM landscape G", (mx, int(H[mx - X0, mz - Z0]) + 1, mz))
    sys.path.insert(0, HERE)
    from world import write
    print(write(tmp, out))
    return n


# ---------- renders ----------

def render(H, river, laid, land_mask, name):
    deg = T.slope_deg(H)
    S = 6
    img = Image.new("RGB", (NX * S, NZ * S), (16, 16, 22))
    d = ImageDraw.Draw(img)
    light = np.zeros(H.shape)
    light[1:, 1:] = (H[1:, 1:] - H[:-1, :-1])
    for i in range(NX):
        for k in range(NZ):
            if not land_mask[i, k]:
                continue
            if river[i, k]:
                c = (60, 100, 210)
            elif laid[i, k]:
                c = (196, 170, 120)
            elif deg[i, k] > 55:
                c = (120, 120, 120)
            elif deg[i, k] > 40:
                c = (140, 130, 110)
            else:
                c = (90, 150, 60)
            f = 0.6 + 0.4 * min(1, max(0, (H[i, k] - 10) / 36)) + 0.05 * max(-3, min(3, light[i, k]))
            d.rectangle([i * S, k * S, i * S + S - 1, k * S + S - 1], fill=tuple(int(max(0, min(255, v * f))) for v in c))
    for i in range(NX):                                        # contours every 4 blocks
        for k in range(NZ - 1):
            if land_mask[i, k] and land_mask[i, k + 1] and H[i, k] // 4 != H[i, k + 1] // 4:
                d.line([i * S, k * S + S, i * S + S, k * S + S], fill=(40, 40, 40))
    for pts in ([(x, y, z) for x, y, z in CAVE], [(*SYM.point(x, z)[:1], y, SYM.point(x, z)[1]) for x, y, z in CAVE]):
        d.line([((p[0] - X0) * S + S / 2, (p[2] - Z0) * S + S / 2) for p in pts], fill=(240, 240, 240), width=2)
    for at, col in ((MONUMENT, (20, 20, 20)), (SYM.point(*MONUMENT), (20, 20, 20)), (SPAWN, (220, 40, 40)),
                    (SYM.point(*SPAWN), (40, 80, 230)), ((-0.5, -0.5), (240, 200, 40))):
        x, z = (at[0] - X0) * S + S / 2, (at[1] - Z0) * S + S / 2
        d.ellipse([x - 7, z - 7, x + 7, z + 7], fill=col, outline=(255, 255, 255))
    img.save(os.path.join(OUT, f"{name}.png"))


def section(H, land_mask, pts, name):
    """A height profile along a polyline of the red half, 4 px a block."""
    s, ys = [0.0], []
    for (a, b), (c, e) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(c - a, e - b)))
        for j in range(n):
            x, z = a + (c - a) * j / n, b + (e - b) * j / n
            i, k = int(round(x)) - X0, int(round(z)) - Z0
            ys.append(H[i, k] if 0 <= i < NX and 0 <= k < NZ and land_mask[i, k] else 0)
    img = Image.new("RGB", (len(ys) * 4, 60 * 4), (230, 236, 245))
    d = ImageDraw.Draw(img)
    for j, y in enumerate(ys):
        d.rectangle([j * 4, (60 - y) * 4, j * 4 + 3, 60 * 4], fill=(110, 140, 80) if y else (230, 236, 245))
    for y in range(0, 60, 10):
        d.line([0, (60 - y) * 4, len(ys) * 4, (60 - y) * 4], fill=(180, 180, 200))
    img.save(os.path.join(OUT, f"{name}.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    H, river, surface, roads, laid = ground()
    land_mask = land()
    H = np.where(land_mask, H, 0)
    lines = checks(H, river, land_mask) + road_rise(roads, H)
    render(H, river, laid, land_mask, "G-top")
    section(H, land_mask, MAIN, "G-section-main")
    section(H, land_mask, SHOULDER, "G-section-shoulder")
    section(H, land_mask, [(x, MONUMENT[1]) for x in range(-31, 32)], "G-section-across-monument")
    open(os.path.join(OUT, "G-readings.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    if len(sys.argv) > 1:
        print(f"trees planted: {build(sys.argv[1])} pairs")


if __name__ == "__main__":
    main()
