"""Design 16 finished: painted by angle, then a hamlet on paths, a forest of the corpus's spruces, pines, ground
cover, a biome field and clouds, all from pgmvox; no world is written.

    python finish16.py              # design 16 as it stands
    python finish16.py mesh         # design 16 with the studio's landforms fed to its mesh (combine16.py)

Writes `renders/design16-finished/<variant>/`: isometric views of the whole board (both halves) with the biome
tint, the ground cover and the clouds from the south-east and the south-west (`iso-se.png`, `iso-sw.png`; the
north-west view of a board turned about its middle is the south-east view block for block), the south-east one
again without cover or clouds (`iso-se-bare.png`), close views of the forest and the hamlet (`forest.png`,
`hamlet.png`, `hamlet-sw.png`), the biome field as a plan (`biomes.png`), and `paint.txt` with every count. The
pictures are pgmvox's flat colours, not the game's textures; `finish16_view.py` says what its tint approximates.

**The paint follows the angle, not the stage, and the angle is smoothed before it is cut.** A column's slope is read
as the studio reads it (Horn's gradient over a window of 2, `pgmvox.surface.terrain.slope_deg`), then blurred with
a gaussian of sigma 1, so a terrace whose risers read 31° and treads 29° by turns no longer paints stripes. Dirt
under 12 columns is opened away and given back to grass. Under a grass or dirt top lie `SOIL` blocks of dirt, then
stone; the steep band is stone to the top. The stage only decides what is not ground: the road, the painted paths,
the rocks, the lake's bed and the markers.

**The blocks are Alpine Mining II's where the author's own recipes are known** (`AMII-MAKING-OF.md`): the road in
granite, polished granite and hardened clay in cells of 4 (#24); the small paths, and the hamlet's, in mushroom cap,
granite and hardened clay (#41); the riverbed in gravel, cobblestone, andesite, dirt and coarse dirt in cells of 3.

**What is dressed on, and with what** (`finish16_dress.py`): six houses of one style on `built.build.site` and
`house`, joined by `routes.network` and `pave`; spruces and pines from the corpus by `scenery.trees.plant` at the
studio's DR-CLAIM distance; `scenery.green.ground_cover` under an fbm field; a biome byte a column; cumulus from
`tools/sculpt/models.py`. The volume is raised from 64 to 112 so the tall spruces and the clouds fit.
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
os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")   # the corpus's trees load offline

import design11 as D11  # noqa: E402
import design16 as D16  # noqa: E402
from pgmvox.surface.terrain import slope_deg  # noqa: E402

A = D11.A
X0, Z0 = D11.X0, D11.Z0
OUT = os.path.join(HERE, "..", "renders", "design16-finished")
GRASS_TO, DIRT_TO = 30, 45          # degrees: grass under GRASS_TO, dirt and coarse dirt to DIRT_TO, stone above
SIGMA, MIN_DIRT = 1.0, 12           # the slope's blur before the cut; dirt patches smaller than this go back to grass
SOIL = 3                            # dirt under a grass or dirt top, then stone
SY = 112                            # the volume's height once dressed: tall spruces stand 27, clouds sit at 90-105

GRASS, DIRT, STONE_ = 2, 3, 1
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




def dirt_pieces(mask):
    """How a dirt mask reads: its pieces (4-connected, as the lead counted them) and its one-wide columns, a column whose neighbours either
    side along x, or along z, are both not dirt."""
    _lab, n = ndi.label(mask)
    p = np.pad(mask, 1)
    c = p[1:-1, 1:-1]
    thin_x = c & ~p[:-2, 1:-1] & ~p[2:, 1:-1]
    thin_z = c & ~p[1:-1, :-2] & ~p[1:-1, 2:]
    return dict(pieces=int(n), one_wide=int((thin_x | thin_z).sum()), columns=int(mask.sum()))


def paint(a, st):
    """Block ids and data for the finished half, and the slope and paint maps for the report."""
    ny = a.shape[1]
    sid = D11.STAGE_ID
    ground = (a != A.AIR) & (a != A.WATER) & (a != A.MONUMENT) & (a != A.SPAWN) & (a != A.MARK)
    is_rock = st == sid["rocks"]
    land = ground & ~is_rock
    has = land.any(axis=1)
    top = np.where(has, ny - 1 - np.argmax(land[:, ::-1, :], axis=1), 0)
    raw = slope_deg(top)
    deg = ndi.gaussian_filter(raw, SIGMA)
    I, K = np.meshgrid(np.arange(a.shape[0]), np.arange(a.shape[2]), indexing="ij")
    top_stage = st[I, top, K]
    wet = (a == A.WATER).any(axis=1)
    road = top_stage == sid["path"]
    small = top_stage == sid["painted path"]
    other = wet | road | small
    before = dirt_pieces((raw >= GRASS_TO) & (raw < DIRT_TO) & has & ~other)
    dirt = (deg >= GRASS_TO) & (deg < DIRT_TO) & has & ~other
    dirt = ndi.binary_opening(dirt, structure=np.ones((3, 3)))          # nothing under 3 wide survives
    lab, n = ndi.label(dirt)
    size = ndi.sum(dirt, lab, range(1, n + 1))
    dirt = np.isin(lab, 1 + np.nonzero(size >= MIN_DIRT)[0])
    after = dirt_pieces(dirt)
    ids = np.zeros(a.shape, np.uint8)
    dat = np.zeros(a.shape, np.uint8)
    ids[ground] = STONE_                                               # the fill is stone
    kind = np.full(top.shape, "grass", object)
    kind[dirt] = "dirt"
    kind[deg >= DIRT_TO] = "steep"
    kind[wet] = "bed"
    kind[road] = "road"
    kind[small] = "small path"
    sets = {n_: cells(n_, top.shape, 160 + j) for j, n_ in enumerate(SETS)}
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
    return ids, dat, dict(top=top, deg=deg, raw=raw, kind=kind, top_stage=top_stage, has=has, road=road, small=small,
                          wet=wet, rocky=is_rock.any(axis=1), stripes=(before, after),
                          cave_face=top_stage == sid["cave"])


def keep_off(m, w, foot, paved):
    """Where a trunk may stand and where cover may grow, from the stages, the paving and the houses."""
    sid = D11.STAGE_ID
    ts = m["top_stage"]
    X, Z = w.grid()
    walked = m["road"] | m["small"] | paved
    m["land"] = m["has"] & ~m["wet"]
    m["cave_face"] = ts == sid["cave"]
    mon = D16.PLACES["monument"]
    spawn = D16.PLACES["spawn"]
    m["monument_ring"] = np.hypot(X - mon[0], Z - mon[1]) <= 9
    flats = np.isin(ts, [sid["flat"], sid["middle"]])
    no = (flats | m["cave_face"] | m["rocky"] | walked | foot)
    m["tree_ok"] = ((m["kind"] == "grass") | (m["kind"] == "dirt")) & m["land"] \
        & (ndi.distance_transform_edt(~walked) >= 4) & (ndi.distance_transform_edt(~no) >= 3) \
        & (ndi.distance_transform_edt(~foot) >= 4) \
        & (np.hypot(X - mon[0], Z - mon[1]) > 14) & (np.hypot(X - spawn[0], Z - spawn[1]) > 16) \
        & (Z >= 14) & (m["deg"] <= 40)
    m["cover_ok"] = (m["kind"] == "grass") & ~walked & ~ndi.binary_dilation(foot, iterations=1) & m["land"] \
        & (ndi.distance_transform_edt(~walked) >= 2)
    return m


def whole(w):
    """Both halves: the other turned 180 degrees about the middle, its blocks' data turned with it."""
    from pgmvox.core.orient import data_table
    t = data_table("half")
    ids, dat = w.ids, w.dat
    tid, tdat = ids[::-1, :, ::-1], dat[::-1, :, ::-1]
    tdat = t[np.minimum(tid, 255), tdat & 15]
    return np.concatenate([tid, ids], axis=2), np.concatenate([tdat, dat], axis=2), \
        np.concatenate([w.biome[::-1, ::-1], w.biome], axis=1)


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "none"
    out = os.path.join(OUT, variant)
    os.makedirs(out, exist_ok=True)
    (a, st), checks = capture(variant)
    ids, dat, m = paint(a, st)
    import finish16_dress as DR
    import finish16_view as VW
    from pgmvox.core.world import World
    from pgmvox.read import render as RR
    w = World(X0, Z0, ids.shape[0], ids.shape[2], sy=SY)
    w.ids[:, :ids.shape[1], :] = ids
    w.dat[:, :ids.shape[1], :] = dat
    x, z, _ = D16.PLACES["monument"]                                   # the monument's marker, as before
    y = int(m["top"][x - X0, z - Z0])
    w.ids[x - X0, y + 4:y + 7, z - Z0] = 49
    rng = np.random.default_rng(1616)

    houses, branches, foot, paved = DR.hamlet(w, m)
    keep_off(m, w, foot, paved)
    wd = DR.woods(w, m, rng)
    copse_mask = np.zeros(foot.shape, bool)
    X, Z = w.grid()
    for px, pz, crown, name in wd["placed"]:
        if not wd["forest"][px - X0, pz - Z0]:
            copse_mask |= np.hypot(X - px, Z - pz) <= crown
    cv = DR.cover(w, m, rng, wd["forest"])
    bio = DR.biomes(w, m, wd["forest"], copse_mask)
    wi, wdt, wb = whole(w)                                             # both halves, then the sky over them
    PAD = 24
    sky = World(X0 - PAD, Z0 - w.sz, w.sx + 2 * PAD, 2 * w.sz, sy=SY)
    sky.ids[PAD:PAD + w.sx], sky.dat[PAD:PAD + w.sx] = wi, wdt
    cl = DR.clouds(sky)

    # ---- the report ----
    lines = [f"design 16 finished ({variant}); no world written"]
    deg, has = m["deg"], m["has"]
    land = has & ~m["wet"] & ~m["road"] & ~m["small"]
    for nm, d in (("raw", m["raw"]), (f"smoothed (sigma {SIGMA})", deg)):
        hist = np.histogram(d[land], bins=range(0, 100, 10))[0]
        lines.append(f"slope {nm}, share of the land in each ten degrees: "
                     + ", ".join(f"{b}-{b + 9}: {100 * n / land.sum():.0f}%" for b, n in zip(range(0, 90, 10), hist)))
    b, af = m["stripes"]
    lines.append(f"cuts: grass under {GRASS_TO}, dirt and coarse dirt to {DIRT_TO}, stone above; soil {SOIL} deep")
    lines.append(f"stripes: dirt cut on the raw slope {b['pieces']} pieces, {b['one_wide']} one-wide columns, "
                 f"{b['columns']} columns; smoothed, opened and patches under {MIN_DIRT} dropped: {af['pieces']} pieces, "
                 f"{af['one_wide']} one-wide columns, {af['columns']} columns")
    kind = m["kind"]
    names = {v: k for k, v in D11.STAGE_ID.items()}
    lines.append("each stage's top columns by paint:")
    for s in np.unique(m["top_stage"][has]):
        msk = has & (m["top_stage"] == s)
        parts = {kd: int((kind[msk] == kd).sum()) for kd in ("grass", "dirt", "steep", "bed", "road", "small path")}
        tot = max(1, int(msk.sum()))
        lines.append(f"  {names.get(int(s), s):13s} {tot:5d} columns: "
                     + ", ".join(f"{kd} {100 * n / tot:.0f}%" for kd, n in parts.items() if n))
    lines.append("the hamlet (one half; the board has it twice, turned): a herders' hamlet of six houses, "
                 "four round a green at the end of the lane, a byre toward the pasture and a fisher's cottage on the tarn")
    for h in houses:
        lines.append(f"  {h['name']:9s} {h['size'][0]}x{h['size'][1]}, {h['storeys']} storey(s), heading {h['heading']}, "
                     f"centre {h['at']}, floor y {h['floor']} (ground rose {h['rise']} under it), door {h['door']}; "
                     f"{h['to_road']} from the road, {h['to_face']} from a cave face, {h['to_water']} from water: {h['why']}")
    pv = int(paved.sum())
    lines.append(f"  paths: {sum(1 for c in branches.values() if c)} of {len(branches)} branches found "
                 f"(routes.network, width 3), {pv} columns paved in mushroom cap, granite and hardened clay"
                 + ("" if all(branches.values()) else f"; not reached: {[k for k, c in branches.items() if not c]}"))
    by = {}
    for _x, _z, _c, nm in wd["placed"]:
        k = nm.rsplit("-", 1)[0]
        by[k] = by.get(k, 0) + 1
    lines.append(f"trees (one half): {len(wd['placed'])}; by kind {by}; by place {wd['stats']}")
    fa = wd["area"]
    lines.append(f"  the forest: {fa} columns on the west slopes (x -47..-16, z 56..120), {wd['in_forest']} trees in it, "
                 f"one per {fa / max(1, wd['in_forest']):.0f} columns ({1000 * wd['in_forest'] / max(1, fa):.0f} a thousand); "
                 f"clearings at {[(c[0], c[1]) for c in wd['clearings']]}, {wd['clearing_area']} columns; props {wd['props']}")
    lines.append(f"  copse centres {wd['copses']}; spacing by DR-CLAIM: trunks at least the larger crown apart")
    lines.append(f"ground cover (one half): {cv['eligible']} eligible grass columns; {cv['wood']} in and by the forest "
                 f"(fern 5, grass 3, large fern 1), {cv['open']} on the open ground (grass 12, tall grass 1, fern 1, bush "
                 f"0.15): {100 * (cv['wood'] + cv['open']) / max(1, cv['eligible']):.1f}% covered; two-block plants "
                 f"{cv['tall']}; flowers {cv['flowers']} in {cv['fields']} fields of two kinds each")
    lines.append("biomes (columns, one half): " + ", ".join(f"{k} {v}" for k, v in bio.items())
                 + "; the iso tint scales grass, ferns and oak leaves by each biome's grass colour over Forest's")
    lines.append(f"clouds: {len(cl['spots'])} cumulus over the whole board at {[(c[0], c[1], c[2]) for c in cl['spots']]} "
                 f"(x, z, y of the base), {cl['blocks']} wool blocks, three quarters of models.cumulus")
    lines.append("design 16's own checks, unchanged by the finish:")
    lines += [ln for ln in checks if ln.startswith(("steps of", "the seam", "noise"))]
    open(os.path.join(out, "paint.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    print("\n".join(lines))

    # ---- the pictures ----
    # The board is a half turn of one half, so its north-west view is its south-east view block for block; the
    # second whole view is from the south-west instead, which shows the other faces.
    tint_of = {b_: c for b_, (_n, c) in DR.BIOMES.items()}
    tint = VW.biome_tint(wb, tint_of)
    tint_sky = np.ones((sky.sx, sky.sz, 3), np.float32)
    tint_sky[PAD:PAD + w.sx] = tint
    zw = Z0 - a.shape[2]
    for corner in ("se", "sw"):
        p = os.path.join(out, f"iso-{corner}.png")
        VW.iso(sky.ids, sky.dat, sky.x0, zw, p, scale=3, corner=corner, ymin=8, tint=tint_sky)
        RR.trim(p)
    p = os.path.join(out, "iso-se-bare.png")
    VW.iso(wi, wdt, X0, zw, p, scale=3, corner="se", ymin=8, tint=tint, plants=False)
    RR.trim(p)
    f = wd["forest"]
    fx, fz = np.nonzero(f)
    box = (int(fx.min()) + X0, int(fz.min()) + Z0 - 4, int(fx.max()) + X0 + 6, int(fz.max()) + Z0 + 4)
    for nm, bx, corner, sc in (("forest", box, "se", 6), ("hamlet", (4, 20, 40, 66), "se", 9),
                                ("hamlet-sw", (4, 20, 40, 66), "sw", 9)):
        p = os.path.join(out, f"{nm}.png")
        VW.iso(w.ids, w.dat, X0, Z0, p, scale=sc, corner=corner, box=bx, ymin=8,
               tint=VW.biome_tint(w.biome, tint_of))
        RR.trim(p)
    from PIL import Image
    strong = {1: (220, 200, 90), 4: (40, 120, 40), 3: (120, 140, 170), 7: (60, 110, 220)}
    img = np.zeros(wb.T.shape + (3,), np.uint8)
    for b_, c in strong.items():
        img[wb.T == b_] = c
    Image.fromarray(img).resize((wb.shape[0] * 3, wb.shape[1] * 3), Image.NEAREST).save(os.path.join(out, "biomes.png"))


if __name__ == "__main__":
    main()
