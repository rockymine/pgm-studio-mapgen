"""What design 16 is dressed with after its paint: a hamlet on paths, a forest and its copses, ground cover, a biome
field and clouds. Every piece is pgmvox's; this file only decides where.

    hamlet(w, m)       six houses (`built.build.house` on `site`), joined by `routes.network` and `pave`
    woods(w, m, rng)   the corpus's spruces and pines (`scenery.trees`), planted by the studio's DR-CLAIM distance
    cover(w, m, rng)   `scenery.green.ground_cover` under an fbm density, and flower fields in clusters
    biomes(m)          a byte a column from height, the forest and the lake, its edges bent by fbm
    clouds(w)          `cumulus` from tools/sculpt, laid as white wool high over the board's flanks

`m` is the dict of maps `finish16.paint` returns, in the half's own (i, k) indices; world x is i + X0, z is k + Z0.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

from pgmvox.built import build as BB
from pgmvox.core.blocks import B
from pgmvox.geom import noise
from pgmvox.routes import route as RT
from pgmvox.scenery import green as GR
from pgmvox.scenery import trees as TR

# ---- the hamlet ------------------------------------------------------------------------------------------------
# One style, the author's pairing: spruce plank walls between dark oak posts, a laid dark oak course at each
# storey's head with its beam ends out, white plaster on the upper storey, spruce gables under a dark oak roof.
# Ground (grass, stone), built (spruce, dark oak, plaster) and accent (the cobble chimney) are three families.
HAMLET = dict(ground=[(B.PLANKS, 1)], upper=[(B.STAINED_CLAY, 0)], log=B.LOG2, post=1, gable=(B.PLANKS, 1),
              floor=(B.PLANKS, 1), roof=(B.PLANKS, 5), stair=B.DARK_OAK_STAIRS, slab=(B.WOOD_SLAB, 5),
              door=B.SPRUCE_DOOR, window=(B.PANE, 0), chimney=(B.COBBLE, 0), beam_ends=True,
              sill_in=(B.SPRUCE_STAIRS, B.SPRUCE_STAIRS))

# (name, centre x, z, heading, L, W, storeys, door side, why)
HOUSES = [
    ("longhouse", 26.5, 38, 0, 11, 6, 2, 1, "the hamlet's largest, its door south onto the green"),
    ("west", 20, 49.5, 90, 9, 6, 1, -1, "west of the green, door east to it"),
    ("south", 27.5, 55, 0, 7, 5, 1, -1, "the green's south side, door north"),
    ("lane", 18.5, 33, 0, 9, 5, 2, 1, "north of the lane where it leaves the road, door to the lane"),
    ("byre", 11.5, 51, 90, 9, 5, 1, 1, "a byre toward the road, door west to the track"),
    ("fisher", 22.5, 29, 0, 7, 5, 1, -1, "on the tarn's west shore, door north to the tarn path"),
]
PATH_SET = ((99, 14), (B.STONE, 1), (172, 0))        # the painted paths' set: mushroom cap, granite, hardened clay


def _ground(w):
    hm = w.heightmap()
    return lambda x, z: int(hm[x - w.x0, z - w.z0])


def hamlet(w, m):
    """Six houses of one style, sited level on their footprints, joined to the painted path's end by a network of
    paths three wide. Returns the houses, the path branches and the masks they claim."""
    ground = _ground(w)
    out, foot = [], np.zeros((w.sx, w.sz), bool)
    for name, cx, cz, hd, L, W, n, door, why in HOUSES:
        fr = BB.Frame(cx, cz, hd)
        cells = fr.cells(L, W)
        gs = [ground(x, z) for x, z in cells]
        floor = int(round(np.median(gs)))
        BB.site(w, fr.cells(L + 2, W + 2), floor, ground, margin=2)
        hm = w.heightmap()
        r = BB.house(w, BB.House(cx, cz, hd, L=L, W=W, floor=floor, storeys=n, style=HAMLET, door=door),
                     ground_at=lambda x, z, hm=hm: int(hm[x - w.x0, z - w.z0]))
        for x, z in r["footprint"]:
            foot[x - w.x0, z - w.z0] = True
        out.append(dict(name=name, at=(cx, cz), heading=hd, size=(L, W), storeys=n, floor=floor, door=r["door"],
                        why=why, rise=max(gs) - min(gs)))
    # the paths: from the painted path's end to a block in front of every door
    hm = w.heightmap()
    X, Z = w.grid()
    places = {"lane end": (21, 43)}
    for h in out:
        x, z, face = h["door"]
        dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[face]
        places[h["name"]] = (x + 2 * dx, z + 2 * dz)
    avoid = ndi.binary_dilation(foot, iterations=1) | m["cave_face"] | m["wet"]
    branches, roads = RT.network(hm.astype(float), X, Z, places, width=3, max_grade=0.2, avoid=avoid, water=None,
                                 cell=1, reach=3)                      # short paths: a node a block
    paved = np.zeros_like(foot)
    for name, cells in branches.items():
        if not cells:
            continue
        x, z, face = next(h["door"] for h in out if h["name"] == name)
        pts = RT.smooth(RT.simplify(cells)) + [(x, z)]
        RT.pave(w, hm, X, Z, pts, width=3, surface=PATH_SET, weights=(0.3, 0.4, 0.3), keep=foot, seed=41, clear=2)
        paved |= RT.footprint(X, Z, pts, 3) & ~foot
    return out, branches, foot, paved


# ---- the trees -------------------------------------------------------------------------------------------------
def _claim(placed, x, z, crown):
    """DR-CLAIM: a trunk stands outside every other tree's crown, so two trunks are the larger crown apart."""
    return all(math.hypot(x - px, z - pz) >= max(crown, pc) for px, pz, pc, _ in placed)


def woods(w, m, rng, forest_box=(-47, 56, -16, 120), clearing_r=(5, 4)):
    """One forest on the west slopes between the village side and the monument, a fringe of tiny spruces at its
    edge, two clearings with stumps and a log pile; copses on the flanks; pines on the tarn's shore; a lone pine on
    the highest knoll. Two species: spruce (the corpus's tall and tiny spruce) and pine (large-pine)."""
    os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")
    by = TR.kinds(TR.library())
    spruce = {"tall-spruce": by["tall-spruce"], "tiny-spruce": by["tiny-spruce"]}
    pine = [t for t in by["large-pine"] if t.crown <= 9]
    small_pine = [t for t in pine if t.crown <= 7]                  # the tarn is twelve across: a pine of nine hides it
    X, Z = w.grid()
    ok = m["tree_ok"]
    deg = m["deg"]
    placed, stats = [], {"forest": 0, "fringe": 0, "copse": 0, "shore": 0, "knoll": 0}

    def put(x, z, tree, where):
        i, k = x - w.x0, z - w.z0
        if not (0 <= i < w.sx and 0 <= k < w.sz) or not ok[i, k] or not _claim(placed, x, z, tree.crown):
            return False
        allowed = lambda X_, Z_: True                                                        # noqa: E731
        if TR.plant(w, x, z, tree, int(rng.integers(4)), allowed):
            placed.append((x, z, tree.crown, tree.name))
            stats[where] += 1
            return True
        return False

    # the forest: a box on the west slopes with a ragged edge drawn by noise, the clearings cut out of it
    x0, z0, x1, z1 = forest_box
    edge = noise.fbm((w.sx, w.sz), 14, 3, seed=1616)
    inside = (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)
    d_box = np.minimum.reduce([X - x0 + 8, x1 - X, Z - z0, z1 - Z]).astype(float)   # the board's edge is not an edge
    forest = inside & (d_box + 7 * edge > 3) & (deg < 38) & m["land"]
    forest = ndi.binary_opening(forest, iterations=2)
    lab, n = ndi.label(forest)
    if n:
        forest = lab == (1 + int(np.argmax(ndi.sum(forest, lab, range(1, n + 1)))))
    depth = ndi.distance_transform_edt(forest)
    heart = np.argwhere(forest & (depth >= 6) & (deg < 22) & ok)          # a clearing where the wood is deep
    rng.shuffle(heart)
    clearings = []
    for i, k in heart:
        x, z = int(X[i, k]), int(Z[i, k])
        if all(math.hypot(x - a, z - b) >= 22 for a, b, _r in clearings):
            clearings.append((x, z, clearing_r[len(clearings)]))
        if len(clearings) == len(clearing_r):
            break
    clear = np.zeros_like(forest)
    for cx, cz, r in clearings:
        clear |= np.hypot(X - cx, Z - cz) <= r
    wood = forest & ~clear
    cells = np.argwhere(wood)
    rng.shuffle(cells)
    order = sorted(cells.tolist(), key=lambda c: -depth[c[0], c[1]] + rng.normal(0, 4))   # fill from the heart
    for i, k in order:
        x, z = int(X[i, k]), int(Z[i, k])
        fringe = depth[i, k] < 4
        kind = "tiny-spruce" if (fringe or rng.random() < 0.45) else "tall-spruce"
        group = spruce[kind]
        put(x, z, group[int(rng.integers(len(group)))], "fringe" if fringe else "forest")
    props = []
    for cx, cz, r in clearings:                                     # stumps and one log pile in each clearing
        hm = w.heightmap()
        for _ in range(3):
            a, d = rng.uniform(0, 2 * math.pi), rng.uniform(1, r - 1)
            x, z = int(round(cx + d * math.cos(a))), int(round(cz + d * math.sin(a)))
            y = int(hm[x - w.x0, z - w.z0])
            w.set(x, y + 1, z, B.LOG2, 0)
            if rng.random() < 0.4:
                w.set(x, y + 2, z, B.LOG2, 0)
            props.append(("stump", x, z))
        x, z = cx - 1, cz + 1
        y = int(min(hm[x - w.x0 + a, z - w.z0] for a in range(3)))
        for a in range(3):
            for yy in range(int(hm[x - w.x0 + a, z - w.z0]) + 1, y + 2):
                w.set(x + a, yy, z, B.LOG2, 4)                       # logs lying along x, two high
            w.set(x + a, y + 1, z + 1, B.LOG2, 4)
        props.append(("log pile", x, z))

    # copses on the flanks: a centre each, a handful of spruces within six of it
    copses = [(40, 80), (39, 133), (-33, 136), (-38, 28), (-6, 150), (43, 104)]
    for cx, cz in copses:
        want = int(rng.integers(3, 6))
        for _ in range(60):
            if want == 0:
                break
            x, z = int(round(cx + rng.normal(0, 4))), int(round(cz + rng.normal(0, 4)))
            kind = "tiny-spruce" if rng.random() < 0.5 else "tall-spruce"
            group = spruce[kind]
            want -= put(x, z, group[int(rng.integers(len(group)))], "copse")

    # two pines on the tarn's north shore, three to six from the water, away from the hamlet on its south-west
    dw = ndi.distance_transform_edt(~m["wet"])
    wz = Z[m["wet"]].mean()
    shore = np.argwhere((dw >= 3) & (dw <= 6) & ok & (Z < wz))
    rng.shuffle(shore)
    for i, k in shore:
        if stats["shore"] >= 2:
            break
        put(int(X[i, k]), int(Z[i, k]), small_pine[int(rng.integers(len(small_pine)))], "shore")

    # one pine alone on the most prominent knoll that is open ground
    hm = m["top"].astype(float)
    prom = hm - ndi.uniform_filter(hm, 21)
    knoll = (hm == ndi.maximum_filter(hm, 9)) & ok & (deg < 22) & ~ndi.binary_dilation(forest, iterations=10)
    for i, k in sorted(np.argwhere(knoll).tolist(), key=lambda c: -prom[c[0], c[1]]):
        if put(int(X[i, k]), int(Z[i, k]), pine[0], "knoll"):
            break

    area = int(forest.sum())
    in_forest = sum(1 for x, z, _c, _n in placed if forest[x - w.x0, z - w.z0])
    return dict(placed=placed, stats=stats, forest=forest, clear=clear, area=area, in_forest=in_forest,
                clearing_area=int((forest & clear).sum()), props=props, copses=copses,
                clearings=clearings)


# ---- ground cover ----------------------------------------------------------------------------------------------
FLOWER_PAIRS = [((B.FLOWER, 3), (B.FLOWER, 8)), ((B.DANDELION, 0), (B.FLOWER, 8)), ((B.FLOWER, 2), (B.FLOWER, 3))]


def cover(w, m, rng, forest):
    """Grass and ferns under a density field, ferns in and by the forest, and flowers in a few clustered fields of
    two kinds each on the open meadow. Coverage and the share of two-block plants stay low."""
    X, Z = w.grid()
    hm = w.heightmap()
    sx, sz = hm.shape
    dens = noise.fbm((sx, sz), 18, 3, seed=1717)
    near_wood = ndi.distance_transform_edt(~forest) <= 4
    eligible = m["cover_ok"]
    p = np.clip(0.05 + 0.22 * (dens + 0.1), 0, 0.3)                     # the meadow: about 1 in 10, in drifts
    p = np.where(near_wood, np.clip(p + 0.25, 0, 0.5), p)               # the wood's floor is greener
    pick = eligible & (rng.random((sx, sz)) < p)
    mon = m["monument_ring"]
    low = lambda x, z: bool(mon[x - w.x0, z - w.z0])                                   # noqa: E731
    wood_cells = [(int(X[i, k]), int(hm[i, k]), int(Z[i, k])) for i, k in np.argwhere(pick & near_wood)]
    open_cells = [(int(X[i, k]), int(hm[i, k]), int(Z[i, k])) for i, k in np.argwhere(pick & ~near_wood)]
    a = GR.ground_cover(w, wood_cells, rng, {"fern": 5, "grass": 3, "large_fern": 1}, low=low)
    b = GR.ground_cover(w, open_cells, rng, {"grass": 12, "tall_grass": 1, "fern": 1, "bush": 0.15}, low=low)
    # flower fields: where a broad noise peaks on open meadow, two kinds a field, thick at the heart, thin at its rim
    field = noise.fbm((sx, sz), 22, 2, seed=1818)
    which = noise.fbm((sx, sz), 40, 1, seed=1919)
    meadow = eligible & ~near_wood & (m["deg"] < 20)
    pf = np.clip((field - 0.35) * 2.2, 0, 0.55)
    flowers = 0
    lab, nf = ndi.label(meadow & (pf > 0))
    for i, k in np.argwhere(meadow & (rng.random((sx, sz)) < pf)):
        x, y, z = int(X[i, k]), int(hm[i, k]), int(Z[i, k])
        if w.id(x, y, z) != B.GRASS or w.id(x, y + 1, z) != B.AIR:
            continue
        pair = FLOWER_PAIRS[int((which[i, k] + 1) * 1.5) % len(FLOWER_PAIRS)]
        w.set(x, y + 1, z, *pair[int(rng.random() < 0.35)])
        flowers += 1
    tall = int(((w.ids == B.DOUBLE_PLANT) & (w.dat < 8)).sum())
    return dict(wood=len(a), open=len(b), flowers=flowers, fields=nf, tall=tall, eligible=int(eligible.sum()))


# ---- biomes ----------------------------------------------------------------------------------------------------
BIOMES = {1: ("Plains", 0x91BD59), 4: ("Forest", 0x79C05A), 3: ("Extreme hills", 0x8AB689), 7: ("River", 0x8EB971)}


def biomes(w, m, forest, copse_mask):
    """A byte a column: River at the tarn and its shore, Forest under the forest and the copses, Extreme hills on
    the high and steep ground, Plains on the low meadows. Each edge is bent by noise so none is ruled."""
    sx, sz = w.sx, w.sz
    bend = noise.fbm((sx, sz), 16, 3, seed=2020)
    top = m["top"].astype(float)
    hi = (top + 7 * bend > 27) | ndi.binary_dilation(m["kind"] == "steep", iterations=2)
    bio = np.where(hi, 3, 1).astype(np.uint8)
    woodish = ndi.distance_transform_edt(~(forest | copse_mask)) + 3 * bend < 4
    bio[woodish] = 4
    bio[ndi.distance_transform_edt(~m["wet"]) + 2 * bend < 4] = 7
    w.biome[:] = bio
    return {name: int((bio == b).sum()) for b, (name, _c) in BIOMES.items()}


# ---- clouds ----------------------------------------------------------------------------------------------------
def clouds(w, spots=((-36, 44, 92, 0), (38, 96, 98, 1), (-34, 140, 95, 2)), scale=0.75):
    """Cumulus from tools/sculpt (`models.cumulus`), scaled to three quarters and laid in white wool where the sky
    is air, high over the flanks and never over the middle or the lane."""
    here = os.path.dirname(os.path.abspath(__file__))
    sculpt = os.path.normpath(os.path.join(here, "..", "..", "..", "..", "..", "tools", "sculpt"))
    if sculpt not in sys.path:
        sys.path.insert(0, sculpt)
    import models
    n = 0
    for cx, cz, cy, seed in spots:
        cells = {(int(round(x * scale)), int(round(y * scale)), int(round(z * scale))) for x, y, z in models.cumulus(seed)}
        for x, y, z in cells:
            if w.id(cx + x, cy + y, cz + z) == B.AIR:
                w.set(cx + x, cy + y, cz + z, B.WOOL, 0)
                n += 1
    return dict(spots=spots, blocks=n)
