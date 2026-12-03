"""Finishing a board: its ground painted by angle from a theme, then dressed with a hamlet on paths, a forest and
its copses, ground cover, flower fields, a biome field, snow and clouds. The theme says what (`surface.theme`); the
board's finish file says where. No world is written here.

    th = theme.load("temperate")
    plan = load_plan("boards/finish/design16.json")
    cols = columns(a, stage, STAGE_ID)                # a staged block array (the stepwise package's) read as columns
    ids, dat, m = paint(cols, th)                     # tops by slope band and part, soil, fill, rocks, water
    w = world(ids, dat, x0, z0, sy=112)
    done = dress(w, m, th, plan, places)              # houses, paths, trees, cover, flowers, biomes, snow
    lines = report(m, th, plan, done, stage_names)

**A board reaches the finish as columns.** `columns` reads a block array carrying a stage a block (the stepwise
package's `shots`, or design 16's own scripts): the ground, its rocks and its water as 3D masks, and as column
masks the road, the painted paths, the flat areas and the cave faces. A board from a layer document reaches it the
same way through `columns_of_world`, which has no stages: its road and paths come as masks of its own.

**The finish works on the part of the board that is drawn.** A half-turned board is finished on its half and
made whole by `half_turn`, so both teams have the same hamlet and the same forest, turned.

**Each piece is a pgmvox module's, and each answers a studio concept** (`surface/FINISH.md`): the slope bands
are the theme's `slope` band axis, the sets its slots' patterns, the trees and their DR-CLAIM the decorator's
flora and canopy pass, the cover and the flowers the `flora` prop, the houses the house stamper, the biome field
the map's biome layer.

The plan's keys, each optional unless the piece is wanted:

| key | what it says |
|---|---|
| `title` | the report's first words |
| `marker` | `[x, z, height, block]`: a column of the block over a place, as the monument's marker |
| `seed` | the dressing's random seed |
| `hamlet` | `{start: [x, z], houses: [[name, x, z, heading, L, W, storeys, door side, why], ...], says, box}` |
| `forest` | `{box: [x0, z0, x1, z1], slack: [w, e, n, s], seed, clearings: [r, ...], says}` |
| `copses` | `[[x, z], ...]`: a copse's centre each |
| `shore` | `{side, n}`: the shore trees, on the side of the lake named |
| `knoll` | `{margin}`: the lone tree's knoll kept that far inside the volume's sides |
| `keep` | `{monument, spawn, seam}`: no trunk within that many blocks of the place, or nearer the seam |
| `biomes` | `{high_above, seed}`: the height over which the high biome lies |
| `clouds` | `{spots: [[x, z, y, puff], ...], pad, clear}`: `clear` holds every base that far over the highest ground |
| `paths` | `{places, branches, width, max_grade, max_step, wander, plaza, ...}`: the painted path network (`lay_paths`) |
| `views` | `{ymin, close: [[name, [x0, z0, x1, z1], corner, scale], ...]}` |
"""
from __future__ import annotations

import json

import numpy as np
from scipy import ndimage as ndi

from pgmvox.built import build as BB
from pgmvox.core import provenance as PV
from pgmvox.core.blocks import B
from pgmvox.geom import noise
from pgmvox.scenery import green as GR
from pgmvox.scenery import trees as TR
from pgmvox.surface import terrain as T
from pgmvox.surface import theme as TH

KINDS = ("grass", "dirt", "steep", "bed", "road", "small path")     # the parts a stage's report counts


def load_plan(path):
    """A board's finish file: where its pieces stand."""
    with open(path) as f:
        return json.load(f)


# ---- the columns -----------------------------------------------------------------------------------------------
def columns(a, st, stage_id, codes=None, origin=(0, 0)):
    """A staged block array read as the finish needs it. `a` holds the arceon codes (`ground.arceon`'s AIR,
    WATER, MONUMENT, SPAWN, MARK) and `st` the stage of every block, numbered by `stage_id`. The top is the highest
    ground that is not a rock, and a column's part is read from the stage of its top: the road (`path`), the
    painted paths, the flat areas and the middle (no trees there), the cave mouths' faces. `prov` is the columns'
    provenance as the stages record it (`core.provenance.Provenance.of_stages`), its corner at `origin`."""
    if codes is None:
        from pgmvox.ground import arceon as codes
    A = codes
    ny = a.shape[1]
    sid = stage_id
    ground = (a != A.AIR) & (a != A.WATER) & (a != A.MONUMENT) & (a != A.SPAWN) & (a != A.MARK)
    is_rock = st == sid["rocks"]
    land = ground & ~is_rock
    has = land.any(axis=1)
    top = np.where(has, ny - 1 - np.argmax(land[:, ::-1, :], axis=1), 0)
    I, K = np.meshgrid(np.arange(a.shape[0]), np.arange(a.shape[2]), indexing="ij")
    top_stage = st[I, top, K]
    water = a == A.WATER
    c = dict(ground=ground, rock=is_rock, water=water, top=top, has=has, top_stage=top_stage,
             wet=water.any(axis=1), road=top_stage == sid["path"], small=top_stage == sid["painted path"],
             rocky=is_rock.any(axis=1), flats=np.isin(top_stage, [sid["flat"], sid["middle"]]),
             cave_face=top_stage == sid["cave"])
    c["prov"] = PV.Provenance.of_stages(c, sid, *origin)
    return c


def columns_of_world(w, road=None, small=None, flats=None, ignore=(B.WATER, B.WATER_FLOW)):
    """A built world (a layer document's, say) read as columns, for a board with no stages: every solid block is
    ground, the water is water, and the road, paths and flats are the masks given (none if left out)."""
    ids = w.ids
    water = np.isin(ids, [B.WATER, B.WATER_FLOW])
    ground = (ids != B.AIR) & ~np.isin(ids, list(ignore))
    has = ground.any(axis=1)
    top = np.where(has, ids.shape[1] - 1 - np.argmax(ground[:, ::-1, :], axis=1), 0)
    z = np.zeros(has.shape, bool)
    prov = PV.Provenance(*has.shape, x0=w.x0, z0=w.z0)
    prov.claim(has, PV.GROUND)
    return dict(ground=ground, rock=np.zeros_like(ground), water=water, top=top, has=has,
                top_stage=np.zeros(has.shape, int), wet=water.any(axis=1), road=z if road is None else road,
                small=z if small is None else small, rocky=z, flats=z if flats is None else flats, cave_face=z,
                prov=prov)


# ---- the paint -------------------------------------------------------------------------------------------------
def paint(c, th, seed=160):
    """Block ids and data for the columns `c` in theme `th`, and the maps the dressing and the report read (`c`
    with the slope, the band and each column's part added). Bands by smoothed slope with the stripes opened away
    (`terrain.slope_bands`); the stage decides only what is not ground: the road, the paths, the bed, the rocks."""
    sl = th["slope"]
    top, has = c["top"], c["has"]
    owned = c["prov"].ground() if "prov" in c else has          # painting targets only the terrain's columns
    c = dict(c, small=c["small"] & owned)
    worn = c.get("worn")
    if worn is not None:
        c["worn"] = worn = worn & owned & ~c["small"] & ~c["road"] & ~c["wet"]
    other = c["wet"] | c["road"] | c["small"] | (worn if worn is not None else False)
    band, raw, deg, counts = T.slope_bands(top, has, sl["cuts"], sl["sigma"], sl.get("opening", 3),
                                           sl.get("min_patch", 12), keep=other)
    kind = np.array(sl["bands"], object)[band]
    kind[c["wet"]] = "bed"
    kind[c["road"]] = "road"
    kind[c["small"]] = "small path"
    if worn is not None:
        kind[worn] = "worn" if "worn" in th["sets"] else "dirt"
    shape = c["ground"].shape
    ids = np.zeros(shape, np.uint8)
    dat = np.zeros(shape, np.uint8)
    fill = T.Strata(th["strata"], seed=seed) if th.get("strata") else th["fill"]
    drawn = T.paint_tops(ids, dat, top, has, kind, th["sets"], seed=seed, fill=fill, ground=c["ground"])
    rk = np.nonzero(c["rock"])
    ids[rk], dat[rk] = drawn["rock"][0][rk[0], rk[2]], drawn["rock"][1][rk[0], rk[2]]
    ids[c["water"]] = 9
    if th.get("water_surface"):                      # a frozen lake: the top of every water column
        wet = c["water"]
        ny = wet.shape[1]
        wtop = ny - 1 - np.argmax(wet[:, ::-1, :], axis=1)
        wi, wk = np.nonzero(c["wet"])
        ids[wi, wtop[wi, wk], wk], dat[wi, wtop[wi, wk], wk] = TH.block(th["water_surface"])
    ids[:, 0, :] = 7
    m = dict(c, raw=raw, deg=deg, band=band, kind=kind, stripes=counts)
    m["paint"] = paint_record(m, sl["bands"], worn)
    return ids, dat, m


def paint_record(m, bands, worn=None):
    """The paint record of the painted columns (`core.provenance.PaintRecord`): the finish by its band, the lake's
    bed as a brush, the road and every painted path as a path by its route's name, the plaza as a brush."""
    prov = m.get("prov")
    x0, z0 = (prov.x0, prov.z0) if prov is not None else (0, 0)
    pr = PV.PaintRecord(*m["has"].shape, x0=x0, z0=z0)
    for j, b in enumerate(bands):
        pr.paint(m["has"] & (m["band"] == j), "finish", b)
    pr.paint(m["wet"], "brush", "bed")
    pr.paint(m["road"], "path", "road")
    pr.paint(m["small"], "path", "painted path")
    for name, mask in m.get("path_marks", []):
        pr.paint(mask & m["small"], "path", name)
    if worn is not None:
        pr.paint(worn, "brush", "plaza")
    return pr


def world(ids, dat, x0, z0, sy):
    """The painted columns in a World `sy` high, so tall trees and clouds fit."""
    from pgmvox.core.world import World
    w = World(x0, z0, ids.shape[0], ids.shape[2], sy=sy)
    w.ids[:, :ids.shape[1], :] = ids
    w.dat[:, :ids.shape[1], :] = dat
    return w


def keep_off(m, w, foot, paved, places, keep=None):
    """Where a trunk may stand (`tree_ok`) and where cover may grow (`cover_ok`), from the parts, the paving and
    the houses: no trunk on a flat area, a cave face, a rock or a path or within 4 of one, within `keep` of the
    monument or the spawn, nearer the seam than `keep["seam"]` or on ground past 40 degrees."""
    keep = dict(dict(monument=14, spawn=16, seam=14), **(keep or {}))
    X, Z = w.grid()
    walked = m["road"] | m["small"] | paved
    if m.get("worn") is not None:                    # a plaza is walked ground too
        walked = walked | m["worn"]
    m["land"] = m["has"] & ~m["wet"]
    no = (m["flats"] | m["cave_face"] | m["rocky"] | walked | foot)
    ok = ((m["kind"] == "grass") | (m["kind"] == "dirt")) & m["land"] \
        & (ndi.distance_transform_edt(~walked) >= 4) & (ndi.distance_transform_edt(~no) >= 3) \
        & (ndi.distance_transform_edt(~foot) >= 4)
    ring = np.zeros(foot.shape, bool)
    if "monument" in places:
        mon = places["monument"]
        ring = np.hypot(X - mon[0], Z - mon[1]) <= 9
        ok &= np.hypot(X - mon[0], Z - mon[1]) > keep["monument"]
    if "spawn" in places:
        sp = places["spawn"]
        ok &= np.hypot(X - sp[0], Z - sp[1]) > keep["spawn"]
    m["monument_ring"] = ring
    m["tree_ok"] = ok & (Z >= keep["seam"]) & (m["deg"] <= 40)
    m["cover_ok"] = (m["kind"] == "grass") & ~walked & ~ndi.binary_dilation(foot, iterations=1) & m["land"] \
        & (ndi.distance_transform_edt(~walked) >= 2)
    return m


# ---- provenance: which pass holds a column ---------------------------------------------------------------------
def claim(m, w, cells, pass_, kind, name):
    """Claim world columns in the maps' provenance (`m["prov"]`, if there is one), its corner set to the world's.
    A structure or a prop that stands as a volume takes the column from any painted path or worn ground: the
    stroke ends where the stamp begins, and the stamp's blocks are what stands there."""
    prov = m.get("prov")
    if prov is None:
        return 0
    prov.x0, prov.z0 = w.x0, w.z0
    n = prov.claim_cells(cells, pass_, kind, name)
    ends_at_stamps(m)
    return n


def ends_at_stamps(m):
    """Every painted path, worn ground and paint record entry taken off the columns a stamp holds (a structure, a
    made thing, a rock or a tree): what a finish calls once its held volumes are claimed and the paint is laid."""
    taken = m["prov"].taken()
    for k in ("small", "worn"):
        if m.get(k) is not None:
            m[k] = m[k] & ~taken
    if m.get("paint") is not None:                   # a stamp's column is textured by the stamp, not the paint
        m["paint"].kind[taken] = -1
        m["paint"].name[taken] = -1


def record_hamlet(m, w, branches, paved):
    """The hamlet's paths in the route record (a claiming surface route each, to its house's door) and their
    columns in the paint record as a path named for the hamlet."""
    if m.get("routes") is not None:
        for name, cells in branches.items():
            if cells:
                m["routes"].add(f"hamlet: {name}", [(int(round(x)), int(round(z))) for x, z in cells], width=3,
                                ends=("hamlet", name))
    if m.get("paint") is not None and paved is not None:
        m["paint"].paint(paved & ~m["prov"].taken() if m.get("prov") is not None else paved, "path", "hamlet")


def claim_houses(m, w, houses):
    """Each house's footprint (`built.build.hamlet`'s `claim`) as a structure in the provenance."""
    prov = m.get("prov")
    if prov is None:
        return
    prov.x0, prov.z0 = w.x0, w.z0
    for h in houses:
        if h.get("claim") is not None:
            prov.claim(h["claim"], PV.STRUCTURE, "house", h["name"])
    ends_at_stamps(m)


def claim_trees(m, w, placed):
    """Each trunk's column as a prop, a tree, in the provenance."""
    for x, z, _c, name in placed:
        claim(m, w, [(x, z)], PV.PROP, "tree", name)


# ---- the painted path network ----------------------------------------------------------------------------------
PATHS = dict(width=3, max_grade=0.3, max_step=1, wander=2.5, wander_length=14, cell=2, reach=4, seed=5151,
             stand_off=1)


def _resample(pts, step=1.0):
    p = np.array(pts, float)
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] == 0:
        return p, s
    t = np.arange(0, s[-1] + 1e-9, step)
    if t[-1] < s[-1]:
        t = np.append(t, s[-1])
    return np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]), t


def _wander(pts, amp, length, phase, ok):
    """A route bent from side to side, `amp` blocks every `length` along it, eased to nothing at both ends so it
    still arrives where it was found to (the studio's stroke `wander` and `wanderLength`). Each bent point must be
    `ok(x, z, previous)`; where one is not, the bend is halved, twice, and then dropped."""
    p, s = _resample(pts)
    if len(p) < 3 or amp <= 0:
        return [tuple(q) for q in p], 0.0
    d = np.gradient(p, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    ease = np.clip(np.minimum(s, s[-1] - s) / (length / 2), 0, 1)
    for a in (amp, amp / 2, amp / 4):
        q = p + n * (a * ease * np.sin(2 * np.pi * s / length + phase))[:, None]
        prev = None
        good = True
        for x, z in q:
            if not ok(x, z, prev):
                good = False
                break
            prev = (x, z)
        if good:
            return [tuple(v) for v in q], a
    return [tuple(v) for v in p], 0.0


def plaza(c, at, radius=8, rough=0.3, level=1, seed=1, keep=4, x0=0, z0=0):
    """Worn ground round a place: an irregular outline (a radius bent by four low harmonics, `rough` of it) round
    the open ground level with the place (within `level` blocks of its height), joined to it, on the terrain's own
    columns, never water, the road or the void, spurs opened away. Returns the mask; no height changes."""
    X, Z = np.meshgrid(np.arange(c["has"].shape[0]) + x0, np.arange(c["has"].shape[1]) + z0, indexing="ij")
    rng = np.random.default_rng(seed)
    th = np.arctan2(Z - at[1], X - at[0])
    r = np.ones(X.shape)
    for k in (2, 3, 4, 5):
        r += rough / (k - 1) * rng.uniform(0.4, 1.0) * np.cos(k * th + rng.uniform(0, 2 * np.pi))
    d = np.hypot(X - at[0], Z - at[1])
    i, k = int(at[0]) - x0, int(at[1]) - z0
    y = int(c["top"][i, k])
    owned = c["prov"].ground() if "prov" in c else c["has"]
    ok = owned & c["has"] & ~c["wet"] & ~c["road"] & (np.abs(c["top"].astype(int) - y) <= level)
    ok |= (d <= keep) & c["has"] & ~c["wet"]                          # the monument's own ring stays whole
    if "prov" in c:
        ok &= ~c["prov"].taken()
    m = (d <= radius * r) & ok
    m = ndi.binary_opening(m, iterations=1) | (m & (d <= keep))
    lab, _n = ndi.label(m)
    keep_lab = lab[i, k] if lab[i, k] else (np.bincount(lab[lab > 0]).argmax() if lab.max() else 0)
    return lab == keep_lab if keep_lab else m


def path_network(c, spec, places=None, keep=None, x0=0, z0=0):
    """The plan's `paths`: a network of painted paths joining named places on the finished surface. Each branch
    is found by `routes.find` over the tops (grade limited, no step over `max_step`), from its place to the road or
    the paths already laid (`to` "network", the default), to the road, or to another place, wanders a little, and
    is painted `width` wide on the terrain's own columns: never across the void or water, nor on a column a box, a
    space's apron, a rock, a tree or a house holds, nor more than a block off its line's height. Painting changes
    no height and claims nothing; routing round the stamps is layout. A `plaza` is laid first (`plaza`) and the
    paths to its place meet it. Returns {small, worn, branches: [...], lines}."""
    from pgmvox.geom.shapes import polyline, walk_cells
    from pgmvox.routes import route as RT
    sp = dict(PATHS, **{k: v for k, v in spec.items() if k in PATHS})
    has, wet, top = c["has"], c["wet"], c["top"].astype(int)
    H = top.astype(float)
    sx, sz = has.shape
    X, Z = np.meshgrid(np.arange(sx) + x0, np.arange(sz) + z0, indexing="ij")
    prov = c.get("prov")
    owned = prov.ground() if prov is not None else has.copy()
    held = prov.taken() if prov is not None else np.zeros_like(has)
    rocks = prov.prop_volume() if prov is not None else c["rocky"]
    hard = ~has | wet | ~owned | held
    for x0_, z0_, x1_, z1_ in spec.get("keep_off", []):                   # houses to come, and the like
        hard[max(x0_ - x0, 0):max(x1_ - x0 + 1, 0), max(z0_ - z0, 0):max(z1_ - z0 + 1, 0)] = True
    if keep is not None:
        hard |= keep
    blocked = ndi.binary_dilation(hard, iterations=sp["stand_off"]) | \
        PV.route_standoff(rocks, "boulder") | ~has | wet
    pts_of = dict(places or {})
    pts_of.update({k: tuple(v) for k, v in spec.get("places", {}).items()})

    def where(p):
        if isinstance(p, str):
            p = pts_of[p]
        return float(p[0]), float(p[1])

    def snap(p):
        """The nearest open column to a place (a door's apron, a mouth's floor), so a route can leave it."""
        i, k = int(round(p[0])) - x0, int(round(p[1])) - z0
        i, k = min(max(i, 0), sx - 1), min(max(k, 0), sz - 1)
        if not blocked[i, k]:
            return (i + x0, k + z0)
        d, (ii, kk) = ndi.distance_transform_edt(blocked, return_indices=True)
        return (int(ii[i, k]) + x0, int(kk[i, k]) + z0)

    lines = []
    small = np.zeros_like(has)
    worn = np.zeros_like(has)
    net = c["road"].copy()
    pz = spec.get("plaza")
    plaza_at = None
    if pz:
        plaza_at = pz["at"]
        worn = plaza(c, where(plaza_at), pz.get("radius", 8), pz.get("rough", 0.3), pz.get("level", 1),
                     pz.get("seed", 1), pz.get("keep", 4), x0, z0)
        net |= worn
        lines.append(f"  plaza round {plaza_at}: {int(worn.sum())} columns of worn ground, an outline bent "
                     f"{pz.get('rough', 0.3):g} round radius {pz.get('radius', 8)}, within {pz.get('level', 1)} of "
                     f"its height, painted in the theme's `worn` set; no height changed")
    rng = np.random.default_rng(sp["seed"])
    on_grid = np.zeros_like(has)
    on_grid[::sp["cell"], ::sp["cell"]] = True
    branches = []
    for br in spec.get("branches", []):
        name, frm, to = br[0], br[1], (br[2] if len(br) > 2 else "network")
        width = br[3] if len(br) > 3 else sp["width"]
        a = snap(where(frm))
        kw = dict(max_grade=sp["max_grade"], cell=sp["cell"], reach=sp["reach"], avoid=blocked, water=None,
                  bridge=None, max_step=sp["max_step"], prefer=net, reuse=0.5)
        if to == "network" or to == "road" or (plaza_at is not None and to == plaza_at):
            goals = {"network": net, "road": c["road"]}.get(to, worn)
            on_nodes = goals & on_grid                   # find rounds a goal cell to its node: keep the exact ones
            cells = RT.find(H, X, Z, a, None, goals=on_nodes if on_nodes.any() else goals, **kw)
        else:
            cells = RT.find(H, X, Z, a, snap(where(to)), **kw)
        if not cells:
            branches.append(dict(name=name, to=to, found=False))
            lines.append(f"  {name}: from {a} to {to}: no way found under a step of {sp['max_step']}")
            continue
        base = RT.smooth(RT.simplify(cells, 1.0))

        def ok(x, z, prev):
            i, k = int(round(x)) - x0, int(round(z)) - z0
            if not (0 <= i < sx and 0 <= k < sz) or blocked[i, k]:
                return False
            if prev is not None:
                pi, pk = int(round(prev[0])) - x0, int(round(prev[1])) - z0
                return abs(top[i, k] - top[pi, pk]) <= sp["max_step"]
            return True
        bent, amp = _wander(base, br[4] if len(br) > 4 else sp["wander"], sp["wander_length"],
                            rng.uniform(0, 2 * np.pi), ok)
        line = RT.simplify(bent, 0.25)
        d, s = polyline(X.astype(float), Z.astype(float), line if len(line) > 1 else line * 2)
        rp, rs = _resample(line)
        ri = np.clip(np.round(rp[:, 0]).astype(int) - x0, 0, sx - 1)
        rk = np.clip(np.round(rp[:, 1]).astype(int) - z0, 0, sz - 1)
        hline = np.interp(s, rs, top[ri, rk].astype(float))
        band = (d <= max(width / 2, 0.71)) & owned & has & ~wet & ~held & ~c["road"] & ~blocked
        band &= np.abs(top - hline) <= 1
        small |= band & ~worn
        net |= band
        wc = walk_cells([(int(round(x)), int(round(z))) for x, z in line])
        hs = [int(top[x - x0, z - z0]) for x, z in wc if 0 <= x - x0 < sx and 0 <= z - z0 < sz] \
            or [int(top[int(a[0]) - x0, int(a[1]) - z0])]
        steep = max((abs(q - p) for p, q in zip(hs, hs[1:])), default=0)
        L = float(rs[-1]) if len(rs) else 0.0
        branches.append(dict(name=name, to=to, found=True, line=line, length=L, steepest=steep, mask=band & ~worn,
                             columns=int(band.sum()), rise=(max(hs) - min(hs)) if hs else 0, wander=amp,
                             width=width, **{"from": a}))
        lines.append(f"  {name}: {L:.0f} blocks from {a} to {to}, {int(band.sum())} columns {width} wide, heights "
                     f"{min(hs)}..{max(hs)}, steepest step {steep}, wandering {amp:g}")
    ok_n = sum(1 for b in branches if b["found"])
    head = (f"painted paths (routes.find over the tops, grade {sp['max_grade']:g}, steps at most {sp['max_step']}, "
            f"wander {sp['wander']:g} every {sp['wander_length']}): {ok_n} of {len(branches)} branches, "
            f"{int(small.sum())} columns of small path")
    return dict(small=small, worn=worn, branches=branches, lines=[head] + lines)


def paint_lines(w, m, th, painted=None, roofs=None):
    """The check that paint lands only on the terrain: the planned path columns whose last claim is not Ground
    (a house, a box, a space's apron, a rock, a tree, a marker) that still carry a block of the theme's small path
    set at the painted height, the small path blocks lying on a house's eaves (`roofs`, a mask), and those anywhere
    in a held box's footprint (a keep, a gatehouse). All are 0 on a board finished in order."""
    prov = m.get("prov")
    if prov is None:
        return []
    painted = (m["small"] | (m["worn"] if m.get("worn") is not None else False)) if painted is None else painted
    blocks = {b for b, _s in th["sets"]["small path"]["blocks"]}
    taken = prov.taken()
    bad = []
    for i, k in np.argwhere(painted & taken):
        y = int(m["top"][i, k])
        if (int(w.ids[i, y, k]), int(w.dat[i, y, k])) in blocks:
            bad.append((int(i) + w.x0, int(k) + w.z0))
    on_roof = 0
    if roofs is not None and roofs.any():
        for i, k in np.argwhere(roofs):
            col = list(zip(w.ids[i, int(m["top"][i, k]) + 2:, k].tolist(), w.dat[i, int(m["top"][i, k]) + 2:, k].tolist()))
            on_roof += sum(1 for b in col if b in blocks)
    boxed = prov.of_kind("box") & (prov.passes == PV.STRUCTURE)
    in_box = 0
    if boxed.any():                                  # a held box built (a keep, a gatehouse): no path block at any height
        sel = np.zeros(w.ids.shape, bool)
        for b, d in blocks:
            sel |= (w.ids == b) & (w.dat == d)
        in_box = int((sel & boxed[:, None, :]).sum())
    return prov.lines(painted=painted, label="painted columns") + [
        f"  path-coloured blocks on a column a structure or prop holds: {len(bad)}" + (f" {bad[:6]}" if bad else "")
        + f"; on a house's eaves: {on_roof}"
        + (f"; in a held box's footprint (a keep, a gatehouse), at any height: {in_box}" if boxed.any() else "")]


def lay_paths(c, plan, places, x0, z0, keep=None):
    """The plan's `paths` found on the columns and added to them before the paint: the branches to `small`, the
    plaza to `worn`. Returns (the columns, the network's result or None)."""
    routes = PV.RouteRecord(*c["has"].shape, x0=x0, z0=z0)
    routes.add_mask("road", c["road"], width=4)
    if not plan.get("paths"):
        return dict(c, routes=routes), None
    spec = dict(plan["paths"])                       # the plan's houses, still to come: routing steers round them
    hs = ([plan["hamlet"]] if plan.get("hamlet") else []) + list(plan.get("hamlets", []))
    spec["keep_off"] = list(spec.get("keep_off", [])) + [
        [int(h[1] - r), int(h[2] - r), int(h[1] + r), int(h[2] + r)]
        for hp in hs for h in hp["houses"] for r in [max(h[4], h[5]) / 2 + 1]]
    res = path_network(c, spec, places, keep=keep, x0=x0, z0=z0)
    marks = []
    for b in res["branches"]:
        if b["found"]:
            routes.add_mask(b["name"], b["mask"], width=b["width"], line=b["line"], ends=(b["from"], b["to"]),
                            length=b["length"], steepest=b["steepest"])
            marks.append((b["name"], b["mask"]))
    return dict(c, small=c["small"] | res["small"], worn=res["worn"], routes=routes, path_marks=marks), res


def cloud_floor(plan, top, has):
    """The plan's clouds raised so each base stands `clouds.clear` over the board's highest ground (the rule for a
    board whose peaks reach the cloud line). Returns the plan with its spots raised and the line it held to."""
    cp = plan.get("clouds", {})
    if not cp.get("clear") or not has.any():
        return plan, None
    least = int(top[has].max()) + int(cp["clear"])
    spots = [[x, z, max(y, least), p] for x, z, y, p in cp.get("spots", [])]
    return dict(plan, clouds=dict(cp, spots=spots)), least


# ---- the dressing ----------------------------------------------------------------------------------------------
def library_kinds():
    """The corpus's trees by kind (`trees.library`; PGM_STUDIO_ROOT names the studio checkout)."""
    return TR.kinds(TR.library())


def woods(w, m, rng, th, plan, by=None):
    """The board's trees, in the theme's pair: a forest where the plan puts one, its canopy first and its gaps
    after, with clearings; copses round the plan's centres; trees on a lake's shore; one alone on the most
    prominent open knoll. Every trunk under DR-CLAIM."""
    by = by or library_kinds()
    tt = th["trees"]

    def kinds(name, max_crown=None):
        return [t for t in by[name] if max_crown is None or t.crown <= max_crown]
    X, Z = w.grid()
    gives = TR.GIVES_WAY | {TH.block(b)[0] for b in tt.get("gives_way", [])}
    stand = TR.Stand(w, m["tree_ok"], rng, gives_way=gives)
    fp = plan.get("forest")
    forest = np.zeros((w.sx, w.sz), bool)
    out = dict(clearings=[], clear=forest.copy(), props=[])
    if fp:
        box = tuple(fp["box"])
        slack = tuple(fp.get("slack", (0, 0, 0, 0)))
        forest = TR.forest_area(w, box, m["land"], m["deg"], fp.get("seed", 0), slack=slack)
        sw, se, sn, ss = slack                       # a clearing keeps off a side that is the board's own edge
        heart_off = np.zeros(forest.shape, bool)
        for s_, m_ in ((sw, X < box[0] + sw + 1), (se, X > box[2] - se - 1), (sn, Z < box[1] + sn + 1),
                       (ss, Z > box[3] - ss - 1)):
            if s_:
                heart_off |= m_
        groups = {tt["canopy"]: kinds(tt["canopy"], tt.get("canopy_max_crown")), tt["gaps"]: kinds(tt["gaps"])}
        out = TR.forest(stand, forest, groups, tt["canopy"], tt["gaps"], m["deg"],
                        radii=tuple(fp.get("clearings", (5, 4))), canopy_apart=tt.get("canopy_apart", 13),
                        density=tt.get("density", 1.0), heart_off=heart_off, log=th["props"]["log"])
    copses = [tuple(c) for c in plan.get("copses", [])]
    TR.copses(stand, copses, {k: kinds(k) for k, _s in tt["copse"]}, tt["copse"])
    sp = plan.get("shore", {})
    shore = tt["shore"]
    TR.shore(stand, m["wet"], kinds(shore["kind"], shore.get("max_crown")), n=sp.get("n", 2),
             side=sp.get("side", "north"))
    lone = tt["lone"]
    TR.knoll(stand, m["top"], m["deg"], kinds(lone["kind"], lone.get("max_crown"))[0],
             away=ndi.binary_dilation(forest, iterations=10), margin=plan.get("knoll", {}).get("margin", 0))
    area = int(forest.sum())
    in_forest = sum(1 for x, z, _c, _n in stand.placed if forest[x - w.x0, z - w.z0])
    return dict(placed=stand.placed, stats=stand.stats, forest=forest, clear=out["clear"], area=area,
                in_forest=in_forest, clearing_area=int((forest & out["clear"]).sum()), props=out["props"],
                copses=copses, clearings=out["clearings"])


def cover(w, m, rng, th, forest, hm=None, seed=1717):
    """Ground cover under an fbm density (about one cell in ten on the open ground, in drifts, and greener within 4
    of the forest), in the theme's two mixes; then flower fields of the theme's pairs on the open meadow under 20
    degrees. Coverage and the share of two-block plants stay low."""
    X, Z = w.grid()
    hm = w.heightmap() if hm is None else hm
    sx, sz = hm.shape
    cv = th["cover"]
    dens = noise.fbm((sx, sz), 18, 3, seed=seed)
    near_wood = ndi.distance_transform_edt(~forest) <= 4
    eligible = m["cover_ok"]
    p = np.clip(0.05 + 0.22 * (dens + 0.1), 0, 0.3)
    p = np.where(near_wood, np.clip(p + 0.25, 0, 0.5), p)
    pick = eligible & (rng.random((sx, sz)) < p)
    mon = m["monument_ring"]
    low = lambda x, z: bool(mon[x - w.x0, z - w.z0])                                   # noqa: E731
    wood_cells = [(int(X[i, k]), int(hm[i, k]), int(Z[i, k])) for i, k in np.argwhere(pick & near_wood)]
    open_cells = [(int(X[i, k]), int(hm[i, k]), int(Z[i, k])) for i, k in np.argwhere(pick & ~near_wood)]
    a = GR.ground_cover(w, wood_cells, rng, cv["wood"], low=low, on=cv["on"])
    b = GR.ground_cover(w, open_cells, rng, cv["open"], low=low, on=cv["on"])
    meadow = eligible & ~near_wood & (m["deg"] < 20)
    flowers, nf = GR.flower_fields(w, meadow, rng, th["flowers"], on=cv["on"], hm=hm)
    tall = int(((w.ids == B.DOUBLE_PLANT) & (w.dat < 8)).sum())
    return dict(wood=len(a), open=len(b), flowers=flowers, fields=nf, tall=tall, eligible=int(eligible.sum()))


def biome_field(w, m, forest, copse_mask, roles, high_above, seed=2020):
    """A biome byte a column: the theme's `water` biome at the lake and its shore, `wood` under the forest and the
    copses, `high` on ground over `high_above` and by the steep band, `open` on the rest. Each edge is bent by fbm
    so none is ruled. Returns {biome id: columns}."""
    bend = noise.fbm((w.sx, w.sz), 16, 3, seed=seed)
    top = m["top"].astype(float)
    hi = (top + 7 * bend > high_above) | ndi.binary_dilation(m["kind"] == "steep", iterations=2)
    bio = np.where(hi, roles["high"], roles["open"]).astype(np.uint8)
    woodish = ndi.distance_transform_edt(~(forest | copse_mask)) + 6 * bend < 5
    bio[woodish] = roles["wood"]
    bio[ndi.distance_transform_edt(~m["wet"]) + 2 * bend < 4] = roles["water"]
    w.biome[:] = bio
    return {b: int((bio == b).sum()) for b in dict.fromkeys(roles.values())}


def snow(w, m, th, rng, placed, walked, seed=2121):
    """The theme's snow: smooth snow (`terrain.smooth_snow`) over the ground above a line at the `above` share of
    the land's heights, bent by fbm, off the paths; and a layer on the crowns (`trees.snow_on_crowns`). Returns
    the columns covered and the crown layers."""
    sn = th["snow"]
    land = m["land"]
    top = m["top"].astype(float)
    line = np.quantile(top[land], sn.get("above", 0.0)) if land.any() else 0
    bend = noise.fbm((w.sx, w.sz), sn.get("bend_cell", 14), 2, seed=seed)
    mask = land & (top + sn.get("bend", 4) * bend >= line) & ~walked
    n = T.smooth_snow(w, smoothness=sn.get("smoothness", 6), mask=mask, on=sn["on"], added=sn.get("added", 0.4),
                      jitter=sn.get("jitter", 0.0), seed=seed)
    crowns = TR.snow_on_crowns(w, placed, rng, sn.get("crowns", 0.7)) if sn.get("crowns") else 0
    return dict(columns=n, crowns=crowns, line=float(line))


def dress(w, m, th, plan, places, rng):
    """Everything on the painted ground, in order: the marker, the hamlet, where trunks and cover may stand, the
    trees, the cover and flowers, the biome field, the snow. Returns what each piece reports."""
    if plan.get("marker"):
        mx, mz, hgt, blk = plan["marker"]
        y = int(m["top"][mx - w.x0, mz - w.z0])
        w.ids[mx - w.x0, y + 4:y + 4 + hgt, mz - w.z0] = TH.block(blk)[0]
        claim(m, w, [(mx, mz)], PV.STRUCTURE, "marker", "marker")
    hp = plan.get("hamlet")
    foot = np.zeros((w.sx, w.sz), bool)
    paved = np.zeros_like(foot)
    houses, branches = [], {}
    if hp:
        ps = th["sets"]["small path"]
        gs = th["sets"]["grass"]
        houses, branches, foot, paved = BB.hamlet(
            w, [tuple(h) for h in hp["houses"]], th["house"], tuple(hp["start"]),
            avoid=m["cave_face"] | m["wet"], path=tuple(b for b, _s in ps["blocks"]),
            path_weights=tuple(s for _b, s in ps["blocks"]), site_top=gs["blocks"][0][0],
            site_under=gs["soil"][0] if gs.get("soil") else th["fill"],
            site_fill=th["fill"], measure={"road": m["road"], "face": m["cave_face"], "water": m["wet"]})
    claim_houses(m, w, houses)
    record_hamlet(m, w, branches, paved)
    keep_off(m, w, foot, paved, places, plan.get("keep"))
    wd = woods(w, m, rng, th, plan)
    claim_trees(m, w, wd["placed"])
    X, Z = w.grid()
    copse_mask = np.zeros(foot.shape, bool)
    for px, pz, crown, _name in wd["placed"]:
        if not wd["forest"][px - w.x0, pz - w.z0]:
            copse_mask |= np.hypot(X - px, Z - pz) <= crown
    cv = cover(w, m, rng, th, wd["forest"])
    bp = plan.get("biomes", {})
    high = bp.get("high_above")
    if high is None:
        high = float(np.quantile(m["top"][m["has"]], bp.get("high_share", 0.7)))
    bio = biome_field(w, m, wd["forest"], copse_mask, th["biomes"], high)
    sn = snow(w, m, th, rng, wd["placed"], m["road"] | m["small"] | paved) if th.get("snow") else None
    return dict(houses=houses, branches=branches, foot=foot, paved=paved, woods=wd, cover=cv, biomes=bio, snow=sn,
                high_above=high)


def half_turn(w):
    """Both halves of a half-turned board: the other turned 180 degrees about the middle, its blocks' data turned
    with it, placed before the drawn half in z. Returns (ids, data, biome)."""
    from pgmvox.core.orient import data_table
    t = data_table("half")
    ids, dat = w.ids, w.dat
    tid, tdat = ids[::-1, :, ::-1], dat[::-1, :, ::-1]
    tdat = t[np.minimum(tid, 255), tdat & 15]
    return np.concatenate([tid, ids], axis=2), np.concatenate([tdat, dat], axis=2), \
        np.concatenate([w.biome[::-1, ::-1], w.biome], axis=1)


def sky(w, wi, wdt, plan, th, m=None):
    """The whole board widened by the plan's pad on x, with the theme's clouds over it at the plan's spots; given
    the maps `m` and a plan's `clouds.clear`, every base at least that far over the highest ground (`cloud_floor`).
    Returns (the sky world, its pad, the blocks laid)."""
    from pgmvox.core.world import World
    if m is not None:
        plan, _line = cloud_floor(plan, m["top"], m["has"])
    cp = plan.get("clouds", {})
    pad = cp.get("pad", 24)
    s = World(w.x0 - pad, w.z0 - w.sz, w.sx + 2 * pad, 2 * w.sz, sy=w.sy)
    s.ids[pad:pad + w.sx], s.dat[pad:pad + w.sx] = wi, wdt
    spots = [tuple(c) for c in cp.get("spots", [])]
    n = T.cumulus(s, spots, th["clouds"].get("scale", 0.75), th["clouds"]["block"]) if spots else 0
    return s, pad, dict(spots=spots, blocks=n)


# ---- the report ------------------------------------------------------------------------------------------------
def _mix(d):
    return ", ".join(f"{k.replace('_', ' ')} {v:g}" for k, v in d.items())


def _scale_words(s):
    return {0.75: "three quarters", 0.5: "half", 1.0: "the whole"}.get(s, f"{s:g}")


def report(m, th, plan, done, clouds, stage_names, title):
    """The finish's report, line by line: the slope, the cuts and the stripes, each stage's top by part, the
    hamlet, the trees, the cover, the biomes, the snow and the clouds."""
    sl, sets = th["slope"], th["sets"]
    bands = sl["bands"]
    lines = [f"{title}; no world written"]
    deg, has = m["deg"], m["has"]
    land = has & ~m["wet"] & ~m["road"] & ~m["small"]
    for nm, d in (("raw", m["raw"]), (f"smoothed (sigma {sl['sigma']})", deg)):
        hist = np.histogram(d[land], bins=range(0, 100, 10))[0]
        lines.append(f"slope {nm}, share of the land in each ten degrees: "
                     + ", ".join(f"{b}-{b + 9}: {100 * n / land.sum():.0f}%" for b, n in zip(range(0, 90, 10), hist)))
    cuts = sl["cuts"]
    soil = sets[bands[0]].get("soil")
    parts = [f"{sets[bands[0]]['says']} under {cuts[0]}"]
    parts += [f"{sets[bands[j]]['says']} to {cuts[j]}" for j in range(1, len(cuts))]
    lines.append(f"cuts: {', '.join(parts)}, {sets[bands[-1]]['says']} above; soil {soil[1] if soil else 0} deep")
    for j, (b, af) in enumerate(m["stripes"], start=1):
        lines.append(f"stripes: {bands[j]} cut on the raw slope {b['pieces']} pieces, {b['one_wide']} one-wide columns, "
                     f"{b['columns']} columns; smoothed, opened and patches under {sl.get('min_patch', 12)} dropped: "
                     f"{af['pieces']} pieces, {af['one_wide']} one-wide columns, {af['columns']} columns")
    kind = m["kind"]
    lines.append("each stage's top columns by paint:")
    for s in np.unique(m["top_stage"][has]):
        msk = has & (m["top_stage"] == s)
        cnt = {kd: int((kind[msk] == kd).sum()) for kd in KINDS}
        tot = max(1, int(msk.sum()))
        lines.append(f"  {stage_names.get(int(s), s):13s} {tot:5d} columns: "
                     + ", ".join(f"{kd} {100 * n / tot:.0f}%" for kd, n in cnt.items() if n))
    hp = plan.get("hamlet")
    if hp:
        lines.append(f"the hamlet (one half; the board has it twice, turned): {hp['says']}")
        for h in done["houses"]:
            lines.append(f"  {h['name']:9s} {h['size'][0]}x{h['size'][1]}, {h['storeys']} storey(s), heading "
                         f"{h['heading']}, centre {h['at']}, floor y {h['floor']} (ground rose {h['rise']} under it), "
                         f"door {h['door']}; {h['to_road']} from the road, {h['to_face']} from a cave face, "
                         f"{h['to_water']} from water: {h['why']}")
        br = done["branches"]
        pv = int(done["paved"].sum())
        lines.append(f"  paths: {sum(1 for c in br.values() if c)} of {len(br)} branches found "
                     f"(routes.network, width 3), {pv} columns paved in {sets['small path']['says']}"
                     + ("" if all(br.values()) else f"; not reached: {[k for k, c in br.items() if not c]}"))
    wd = done["woods"]
    by = {}
    for _x, _z, _c, nm in wd["placed"]:
        k = nm.rsplit("-", 1)[0]
        by[k] = by.get(k, 0) + 1
    lines.append(f"trees (one half): {len(wd['placed'])}; by kind {by}; by place {wd['stats']}")
    fp = plan.get("forest")
    if fp:
        fa = wd["area"]
        x0, z0, x1, z1 = fp["box"]
        lines.append(f"  the forest: {fa} columns {fp.get('says', 'in its box')} (x {x0}..{x1}, z {z0}..{z1}), "
                     f"{wd['in_forest']} trees in it, one per {fa / max(1, wd['in_forest']):.0f} columns "
                     f"({1000 * wd['in_forest'] / max(1, fa):.0f} a thousand); clearings at "
                     f"{[(c[0], c[1]) for c in wd['clearings']]}, {wd['clearing_area']} columns; props {wd['props']}")
    lines.append(f"  copse centres {wd['copses']}; spacing by DR-CLAIM: trunks at least the larger crown apart")
    cv = done["cover"]
    lines.append(f"ground cover (one half): {cv['eligible']} eligible grass columns; {cv['wood']} in and by the forest "
                 f"({_mix(th['cover']['wood'])}), {cv['open']} on the open ground ({_mix(th['cover']['open'])}): "
                 f"{100 * (cv['wood'] + cv['open']) / max(1, cv['eligible']):.1f}% covered; two-block plants "
                 f"{cv['tall']}; flowers {cv['flowers']} in {cv['fields']} fields of two kinds each")
    table = TH.biomes()
    lines.append("biomes (columns, one half): " + ", ".join(f"{table[b]['name']} {v}" for b, v in done["biomes"].items())
                 + "; the iso tint scales grass, ferns and oak leaves by each biome's grass colour over Forest's")
    if done.get("snow"):
        sn = done["snow"]
        lines.append(f"snow (one half): {sn['columns']} columns under smooth snow above y {sn['line']:.0f} (bent by "
                     f"noise); {sn['crowns']} layers on the crowns")
    blk = th["clouds"]["block"]
    lines.append(f"clouds: {len(clouds['spots'])} cumulus over the whole board at "
                 f"{[(c[0], c[1], c[2]) for c in clouds['spots']]} (x, z, y of the base), {clouds['blocks']} "
                 f"{B_NAMES.get(blk, 'cloud')} blocks, {_scale_words(th['clouds'].get('scale', 0.75))} of "
                 f"models.cumulus")
    return lines


B_NAMES = {(B.WOOL, 0): "wool", (B.SNOW, 0): "snow", (B.PACKED_ICE, 0): "packed ice"}


# ---- the pictures ----------------------------------------------------------------------------------------------
STRONG = {"open": (220, 200, 90), "wood": (40, 120, 40), "high": (120, 140, 170), "water": (60, 110, 220)}


def pictures(out, w, sky_w, pad, wi, wdt, wb, th, plan, forest):
    """Isometric views of the whole board with the biome tint, the ground cover small and the clouds, from the
    south-east and the south-west; the south-east one again bare of cover and clouds; close views of the forest
    and of the plan's boxes; and the biome field as a plan. A half-turned board's north-west view is its
    south-east view block for block, so the second whole view is from the south-west."""
    import os
    from PIL import Image
    from pgmvox.read import render as RR
    tint_of = TH.colours(th)
    vp = plan.get("views", {})
    ymin = vp.get("ymin", 8)
    tint = RR.biome_tint(wb, tint_of)
    tint_sky = np.ones((sky_w.sx, sky_w.sz, 3), np.float32)
    tint_sky[pad:pad + w.sx] = tint
    zw = w.z0 - w.sz
    for corner in ("se", "sw"):
        p = os.path.join(out, f"iso-{corner}.png")
        RR.iso(sky_w.ids, sky_w.dat, sky_w.x0, zw, p, scale=3, corner=corner, ymin=ymin, tint=tint_sky,
               plants="small", bark=True)
        RR.trim(p)
    p = os.path.join(out, "iso-se-bare.png")
    RR.iso(wi, wdt, w.x0, zw, p, scale=3, corner="se", ymin=ymin, tint=tint, plants="none", bark=True)
    RR.trim(p)
    close = []
    if forest.any():
        fx, fz = np.nonzero(forest)
        close.append(("forest", (int(fx.min()) + w.x0, int(fz.min()) + w.z0 - 4, int(fx.max()) + w.x0 + 6,
                                 int(fz.max()) + w.z0 + 4), "se", 6))
    close += [(n, tuple(b), c, s) for n, b, c, s in vp.get("close", [])]
    half_tint = RR.biome_tint(w.biome, tint_of)
    for nm, bx, corner, sc in close:
        bx = (max(bx[0], w.x0), max(bx[1], w.z0), min(bx[2], w.x0 + w.sx - 1), min(bx[3], w.z0 + w.sz - 1))
        p = os.path.join(out, f"{nm}.png")
        RR.iso(w.ids, w.dat, w.x0, w.z0, p, scale=sc, corner=corner, box=bx, ymin=ymin, tint=half_tint,
               plants="small", bark=True)
        RR.trim(p)
    img = np.zeros(wb.T.shape + (3,), np.uint8)
    for role, c in STRONG.items():
        img[wb.T == th["biomes"][role]] = c
    Image.fromarray(img).resize((wb.shape[0] * 3, wb.shape[1] * 3), Image.NEAREST).save(os.path.join(out, "biomes.png"))


def finish(c, th, plan, places, x0, z0, sy, title, stage_names, out=None):
    """The whole finish of one drawn half: paint, dress, make whole, sky, report and, given `out`, the pictures.
    Returns (the report's lines, the half's world, the maps, what was dressed)."""
    if "prov" in c:
        c["prov"].x0, c["prov"].z0 = x0, z0
    c, _paths = lay_paths(c, plan, places, x0, z0)
    ids, dat, m = paint(c, th)
    w = world(ids, dat, x0, z0, sy)
    rng = np.random.default_rng(plan.get("seed", 1616))
    done = dress(w, m, th, plan, places, rng)
    wi, wdt, wb = half_turn(w)
    sky_w, pad, cl = sky(w, wi, wdt, plan, th, m)
    lines = report(m, th, plan, done, cl, stage_names, title)
    if out:
        pictures(out, w, sky_w, pad, wi, wdt, wb, th, plan, done["woods"]["forest"])
    return lines, w, m, done


__all__ = ["load_plan", "columns", "columns_of_world", "paint", "paint_record", "world", "claim", "claim_houses",
           "claim_trees", "ends_at_stamps", "record_hamlet", "plaza", "path_network", "lay_paths", "paint_lines",
           "cloud_floor", "keep_off", "woods", "cover", "biome_field", "snow", "dress", "half_turn", "sky", "report", "pictures",
           "finish"]
