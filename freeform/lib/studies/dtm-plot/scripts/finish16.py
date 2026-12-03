"""Design 16 finished: the surface painted by angle, depth and material, trees, and one house; no world is written.

    python finish16.py              # design 16 as it stands
    python finish16.py mesh         # design 16 with the studio's landforms fed to its mesh (combine16.py)

Writes `renders/design16-finished/<variant>/`: isometric views of the whole board in the blocks' own colours
(pgmvox's renderer, not the game's textures, which live on the author's machine), a close view of the village, and
`paint.txt` with the slope distribution, the share of every paint on each stage, and the trees and the house.

**The paint follows the angle, not the stage.** A column's slope is read as the studio reads it (Horn's gradient over
a window of 2, `pgmvox.surface.terrain.slope_deg`), and the cuts come from that distribution (`GRASS_TO`, `DIRT_TO`).
Under a grass or dirt top lie `SOIL` blocks of dirt, then stone; the steep band is stone to the top. The stage only
decides what is not ground: the road, the painted paths, the rocks, the lake's bed and the markers.

**The blocks are Alpine Mining II's where the author's own recipes are known** (`AMII-MAKING-OF.md`): the road in
granite, polished granite and hardened clay in cells of 4 (#24); the small paths in mushroom cap, granite and hardened
clay (#41); the riverbed in gravel, cobblestone, andesite, dirt and coarse dirt in cells of 3 (#23, #29). The steep
band is stone with andesite and at most 30% cobblestone (`WHAT-A-BOARD-IS-MADE-OF.md`, *A ground is a set*).

**Trees: two species, spruce with a few oaks, placed by rules rather than scattered.** Pines first by the lake's shore,
as the author planted Alpine Mining II; then small groups on the open slopes the mesh made, never within 4 of a path,
on a flat area, a cave mouth or the middle, never where a crown would touch another's. One house stands on the
village's flat area, its door toward the painted path that reaches it.
"""
from __future__ import annotations

import contextlib
import io
import os
import sys
import types

import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if "textured" not in sys.modules:                   # the textured renderer is on the author's machine only
    _tx = types.ModuleType("textured")
    _tx.shoot_blocks = _tx.shoot = lambda *a, **k: None
    sys.modules["textured"] = _tx

import design11 as D11  # noqa: E402
import design16 as D16  # noqa: E402
from pgmvox.surface.terrain import slope_deg  # noqa: E402

A = D11.A
X0, Z0 = D11.X0, D11.Z0
OUT = os.path.join(HERE, "..", "renders", "design16-finished")
GRASS_TO, DIRT_TO = 30, 45          # degrees: grass under GRASS_TO, dirt and coarse dirt to DIRT_TO, stone above
SOIL = 3                            # dirt under a grass or dirt top, then stone

GRASS, DIRT, STONE_, LOG, LEAVES = 2, 3, 1, 17, 18
SETS = {                            # (id, data, share) in cells of `cell` blocks
    "road": (4, [(1, 1, 35), (1, 2, 35), (172, 0, 30)]),
    "small path": (4, [(99, 14, 30), (1, 1, 40), (172, 0, 30)]),
    "bed": (3, [(13, 0, 40), (4, 0, 5), (1, 5, 10), (3, 0, 15), (3, 1, 30)]),
    "rock": (3, [(1, 0, 45), (1, 5, 35), (4, 0, 20)]),
    "steep": (3, [(1, 0, 50), (1, 5, 30), (4, 0, 20)]),
    "dirt": (2, [(3, 0, 50), (3, 1, 50)]),
}


def cells(name, shape, seed):
    """A `#cell[n][...]` pattern as WorldEdit lays it: one draw per cell of n by n columns."""
    n, pal = SETS[name]
    rng = np.random.default_rng(seed)
    sx, sz = shape
    w = np.array([p for _i, _d, p in pal], float)
    pick = rng.choice(len(pal), size=(sx // n + 1, sz // n + 1), p=w / w.sum())
    full = np.kron(pick, np.ones((n, n), int))[:sx, :sz]
    ids = np.array([i for i, _d, _p in pal])[full]
    dat = np.array([d for _i, d, _p in pal])[full]
    return ids, dat


def capture(variant):
    """Run design 16 (with the landforms fed to its mesh when asked) and keep its finished arrays and its checks."""
    seen = []
    D11.top_map = lambda *a, **k: None
    _bo = D11.blocks_of

    def blocks_of(a, stage):
        seen.append((a, stage))
        return _bo(a, stage)
    D11.blocks_of = blocks_of
    report = []
    if variant == "mesh":
        import combine16 as CB
        CB.mesh_hook(report)
    sys.argv = sys.argv[:1]
    D16.OUTDIR = os.path.join(OUT, variant)                       # design 16's own files land beside the finish
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        D16.main()
    D11.blocks_of = _bo
    halves = [s for s in seen if s[0].shape[2] == seen[0][0].shape[2]]
    return halves[-2], report + buf.getvalue().splitlines()        # 8b, the paths painted on, before the markers


def paint(a, st):
    """Block ids and data for the finished half, and the slope and paint maps for the report."""
    ny = a.shape[1]
    sid = D11.STAGE_ID
    ground = (a != A.AIR) & (a != A.WATER) & (a != A.MONUMENT) & (a != A.SPAWN) & (a != A.MARK)
    is_rock = st == sid["rocks"]
    land = ground & ~is_rock
    has = land.any(axis=1)
    top = np.where(has, ny - 1 - np.argmax(land[:, ::-1, :], axis=1), 0)
    deg = slope_deg(top)
    I, K = np.meshgrid(np.arange(a.shape[0]), np.arange(a.shape[2]), indexing="ij")
    top_stage = st[I, top, K]
    wet = (a == A.WATER).any(axis=1)
    road = top_stage == sid["path"]
    small = top_stage == sid["painted path"]
    ids = np.zeros(a.shape, np.uint8)
    dat = np.zeros(a.shape, np.uint8)
    ids[ground] = STONE_                                               # the fill is stone
    kind = np.full(top.shape, "grass", object)
    kind[deg >= GRASS_TO] = "dirt"
    kind[deg >= DIRT_TO] = "steep"
    kind[wet] = "bed"
    kind[road] = "road"
    kind[small] = "small path"
    sets = {n: cells(n, top.shape, 160 + j) for j, n in enumerate(SETS)}
    for i, k in zip(*np.nonzero(has)):
        y = top[i, k]
        kd = kind[i, k]
        if kd in ("grass", "dirt"):
            lo = max(1, y - SOIL)
            ids[i, lo:y, k], dat[i, lo:y, k] = DIRT, 0
            if kd == "grass":
                ids[i, y, k], dat[i, y, k] = GRASS, 0
            else:
                ids[i, y, k], dat[i, y, k] = sets["dirt"][0][i, k], sets["dirt"][1][i, k]
        elif kd == "road":                                             # the road's blocks stay one deep over dirt
            ids[i, y, k], dat[i, y, k] = sets["road"][0][i, k], sets["road"][1][i, k]
            ids[i, max(1, y - 2):y, k] = DIRT
        else:
            ids[i, y, k], dat[i, y, k] = sets[kd][0][i, k], sets[kd][1][i, k]
    rk = np.nonzero(is_rock)
    ids[rk], dat[rk] = sets["rock"][0][rk[0], rk[2]], sets["rock"][1][rk[0], rk[2]]
    ids[a == A.WATER] = 9
    ids[:, 0, :] = 7
    return ids, dat, dict(top=top, deg=deg, kind=kind, top_stage=top_stage, has=has, road=road, small=small,
                          wet=wet)


def spruce(ids, dat, i, y, k, h):
    """A spruce h blocks tall: trunk, and a cone of leaves in layers, every second one wider."""
    out = []
    for dy in range(h):
        out.append((i, y + dy, k, LOG, 1))
    r_of = []
    for j, yy in enumerate(range(y + 2, y + h + 1)):
        r = 0 if yy >= y + h else (1 if (h - (yy - y)) % 2 == 0 or yy > y + h - 3 else 2)
        r_of.append((yy, r))
    out.append((i, y + h, k, LEAVES, 1))
    for yy, r in r_of:
        for di in range(-r, r + 1):
            for dk in range(-r, r + 1):
                if (di or dk) and abs(di) + abs(dk) <= r + (r > 1):
                    out.append((i + di, yy, k + dk, LEAVES, 1))
    return out, 2


def oak(ids, dat, i, y, k, h):
    out = [(i, y + dy, k, LOG, 0) for dy in range(h)]
    for yy, r in ((y + h - 2, 2), (y + h - 1, 2), (y + h, 1), (y + h + 1, 1)):
        for di in range(-r, r + 1):
            for dk in range(-r, r + 1):
                if (di or dk or yy > y + h - 1) and not (abs(di) == r and abs(dk) == r and r > 1):
                    out.append((i + di, yy, k + dk, LEAVES, 0))
    return out, 2


def plant(ids, dat, maps, st):
    """Trees by rules: the shore first, then small groups on open slopes; returns the list placed."""
    sid = D11.STAGE_ID
    top, deg, top_stage = maps["top"], maps["deg"], maps["top_stage"]
    walked = maps["road"] | maps["small"]
    far_path = ndi.distance_transform_edt(~walked) >= 4
    keep_off = np.isin(top_stage, [sid["flat"], sid["middle"], sid["cave"], sid["path"], sid["painted path"]])
    rocky = (st == sid["rocks"]).any(axis=1)
    far_off = ndi.distance_transform_edt(~(keep_off | rocky)) >= 3
    I, K = np.meshgrid(np.arange(top.shape[0]) + X0, np.arange(top.shape[1]) + Z0, indexing="ij")
    open_ = (maps["kind"] == "grass") & far_path & far_off & (K >= 14) & (deg <= 26)
    wet = maps["wet"]
    shore = (ndi.distance_transform_edt(~wet) <= 4) & (ndi.distance_transform_edt(~wet) >= 2) & open_
    rng = np.random.default_rng(1617)
    placed = []
    crowns = np.zeros(top.shape, bool)

    def try_at(i, k, kind):
        if not open_[i, k] or crowns[max(0, i - 3):i + 4, max(0, k - 3):k + 4].any():
            return False
        y = int(top[i, k]) + 1
        h = int(rng.integers(6, 9)) if kind == "spruce" else int(rng.integers(4, 6))
        blocks, r = (spruce if kind == "spruce" else oak)(ids, dat, i, y, k, h)
        if any(not (0 <= bi < ids.shape[0] and 0 <= bk < ids.shape[2] and by < ids.shape[1]) for bi, by, bk, *_ in blocks):
            return False
        for bi, by, bk, bid, bd in blocks:
            if ids[bi, by, bk] == 0:
                ids[bi, by, bk], dat[bi, by, bk] = bid, bd
        crowns[max(0, i - r):i + r + 1, max(0, k - r):k + r + 1] = True
        placed.append((kind, i + X0, k + Z0, h))
        return True
    for i, k in zip(*np.nonzero(shore)):                                 # pines by the shore first
        if rng.random() < 0.08 and sum(1 for p in placed if p[0] == "spruce") < 5:
            try_at(i, k, "spruce")
    # groups on the open slopes: a few seeds where the land is open and rising, two to five trees round each
    groups = [(-36, 66), (-30, 120), (40, 134), (42, 80), (-40, 150), (-14, 60), (36, 120)]
    for gx, gz in groups:
        n = int(rng.integers(2, 6))
        for _ in range(40):
            if n == 0:
                break
            i = int(gx - X0 + rng.normal(0, 3.5))
            k = int(gz - Z0 + rng.normal(0, 3.5))
            if 0 <= i < top.shape[0] and 0 <= k < top.shape[1]:
                kind = "oak" if rng.random() < 0.2 else "spruce"
                n -= try_at(i, k, kind)
    return placed


def house(ids, dat, maps):
    """One small house on the village's flat area: a cobblestone footing down to the ground, spruce planks between
    spruce log corners, a door toward the painted path, a gable roof of spruce planks; 7 by 5."""
    x0, z0 = 23, 41                     # west wall at x 23, toward the path that ends at (21, 43)
    w, d = 7, 5
    i0, k0 = x0 - X0, z0 - Z0
    foot = maps["top"][i0:i0 + w, k0:k0 + d]
    base = int(np.max(foot)) + 1
    for di in range(w):
        for dk in range(d):
            i, k = i0 + di, k0 + dk
            g = int(maps["top"][i, k])
            ids[i, g + 1:base, k] = 4                                # the footing fills down to the ground
            ids[i, base, k], dat[i, base, k] = 5, 1                  # the floor
            edge = di in (0, w - 1) or dk in (0, d - 1)
            corner = di in (0, w - 1) and dk in (0, d - 1)
            for y in range(base + 1, base + 4):
                if corner:
                    ids[i, y, k], dat[i, y, k] = LOG, 1
                elif edge:
                    ids[i, y, k], dat[i, y, k] = 5, 1
    ids[i0, base + 1:base + 3, k0 + 2] = 0                           # the door, west
    for di, dk in ((3, 0), (3, d - 1), (w - 1, 2)):
        ids[i0 + di, base + 2, k0 + dk] = 102                        # windows
    for step in range(3):                                            # the gable, ridge along x
        y = base + 4 + step
        for di in range(-1, w + 1):
            for dk in (step - 1, d - step):
                if 0 <= k0 + dk < ids.shape[2]:
                    ids[i0 + di, y, k0 + dk], dat[i0 + di, y, k0 + dk] = 5, 1
        if step < 2:
            for dk in range(step, d - step):
                for di in (0, w - 1):
                    ids[i0 + di, y, k0 + dk], dat[i0 + di, y, k0 + dk] = 5, 1
    return dict(at=(x0, z0), size=(w, d), floor=base, footing_rows=int(base - 1 - foot.min()))


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "none"
    out = os.path.join(OUT, variant)
    os.makedirs(out, exist_ok=True)
    (a, st), checks = capture(variant)
    ids, dat, maps = paint(a, st)
    trees = plant(ids, dat, maps, st)
    hs = house(ids, dat, maps)
    for nm in ("monument",):
        x, z, _ = D16.PLACES[nm]
        i, k = x - X0, z - Z0
        y = int(maps["top"][i, k])
        ids[i, y + 4:y + 7, k] = 49
    lines = [f"design 16 finished ({variant}); no world written"]
    deg, has = maps["deg"], maps["has"]
    land = has & ~maps["wet"] & ~maps["road"] & ~maps["small"]
    hist = np.histogram(deg[land], bins=range(0, 100, 10))[0]
    lines.append("slope, share of the land in each ten degrees (the incline reading): "
                 + ", ".join(f"{b}-{b + 9}: {100 * n / land.sum():.0f}%" for b, n in zip(range(0, 90, 10), hist)))
    kind = maps["kind"]
    lines.append(f"cuts: grass under {GRASS_TO}, dirt and coarse dirt to {DIRT_TO}, stone above; soil {SOIL} deep")
    names = {v: k for k, v in D11.STAGE_ID.items()}
    lines.append("each stage's top columns by paint (the stage colour against what the angle painted):")
    for s in np.unique(maps["top_stage"][has]):
        m = has & (maps["top_stage"] == s)
        parts = {kd: int((kind[m] == kd).sum()) for kd in ("grass", "dirt", "steep", "bed", "road", "small path")}
        tot = max(1, int(m.sum()))
        lines.append(f"  {names.get(int(s), s):13s} {tot:5d} columns: "
                     + ", ".join(f"{kd} {100 * n / tot:.0f}%" for kd, n in parts.items() if n))
    lines.append(f"trees: {len(trees)} ({sum(t[0] == 'spruce' for t in trees)} spruce, "
                 f"{sum(t[0] == 'oak' for t in trees)} oak): " + "; ".join(f"{t[0]} at ({t[1]}, {t[2]}) {t[3]} high" for t in trees))
    lines.append(f"house: 7 by 5 at {hs['at']}, floor at y {hs['floor']}, footing {hs['footing_rows']} rows at most; "
                 "door west toward the painted path's end at (21, 43)")
    lines.append("design 16's own checks, unchanged by the finish (it only paints and adds trees and a house):")
    lines += [ln for ln in checks if ln.startswith(("steps of", "the seam", "noise"))]
    open(os.path.join(out, "paint.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    from pgmvox.read import render as RR
    whole_ids = np.concatenate([ids[::-1, :, ::-1], ids], axis=2)
    whole_dat = np.concatenate([dat[::-1, :, ::-1], dat], axis=2)
    whole_ids[:, 0, :] = 0
    for corner in ("se", "nw"):
        p = os.path.join(out, f"iso-{corner}.png")
        RR.iso(whole_ids, whole_dat, X0, Z0 - a.shape[2], p, scale=3, corner=corner, ymin=8)
        RR.trim(p)
    p = os.path.join(out, "village.png")
    RR.iso(ids, dat, X0, Z0, p, scale=8, corner="sw", box=(5, 25, 46, 62), ymin=8)
    RR.trim(p)


if __name__ == "__main__":
    main()
