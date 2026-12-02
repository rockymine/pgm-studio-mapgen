"""The night board, built the way the author built Alpine Mining II: places, then the path network as Arceon
ribbons, then terrain lofted section by section round the paths, then the river carved and the cave brushed.

    python night_board.py            # every variant: night/renders/board-*.png, night/renders/board-*.txt

Variants (each its own volume, the same places and knots):
    loft      paths first, terrain lofted between path edges and the board's edges (Arceon's loft, -d)
    membrane  paths first, terrain a smooth membrane pinned to the paths and the section heights (a heightfield,
              pgmvox's way: the frames' heights, interpolated, with no loft)
    first     terrain first (the same section heights as broad landforms), the path laid on it with //road -d
              afterwards: the labelled comparison, the order G used

Placeholders only: terrain, path, water, markers. Every step goes through `arceon.BlockJournal`.
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_common as C
import night_layout as L
import night_terrain as T

A = C.A
NY = 80


# ---------------------------------------------------------------- geometry helpers

def curve(knots, step=0.25):
    """The road's centre line as Arceon draws it: (x, y, z) every ~step blocks (knots at block centres)."""
    k = np.asarray(knots, float) + np.array([0.5, 0.0, 0.5])
    sp = A.Spline(k)
    n = max(2, int(sp.length / step))
    return sp.point(np.linspace(0, len(k) - 1, n))


def portion(c, a=None, b=None):
    """The stretch of curve c from the point nearest a to the point nearest b (x, z)."""
    def near(p):
        return int(np.argmin(np.hypot(c[:, 0] - p[0], c[:, 2] - p[-1])))
    i = 0 if a is None else near(a)
    j = len(c) - 1 if b is None else near(b)
    return c[i:j + 1] if i <= j else c[j:i + 1][::-1]


def offset(c, dist, side, every=4.0):
    """A polyline beside curve c, `dist` blocks off it on the `side` ('west' = -x, 'east' = +x, judged per
    point), at the curve's own heights, a point every `every` blocks: a road's edge or shoulder as clicked."""
    d = np.gradient(c[:, [0, 2]], axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    perp = np.column_stack([-d[:, 1], d[:, 0]])
    want = -1 if side == "west" else 1
    perp *= np.where(perp[:, 0] * want >= 0, 1, -1)[:, None]
    p = c[:, [0, 2]] + perp * dist
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c[:, [0, 2]], axis=0), axis=1))])
    idx = np.searchsorted(s, np.arange(0, s[-1], every))
    idx = np.unique(np.append(idx, len(c) - 1))
    out = np.column_stack([p[idx, 0], np.floor(c[idx, 1]), p[idx, 1]])
    out[:, 0] = np.clip(out[:, 0], L.X0, L.X1)
    return out


def line(x, zs, ys):
    """A frame clicked along a line of constant x: points (x, y(z), z)."""
    return np.array([(x if not callable(x) else x(z), y, z) for z, y in zip(zs, ys)], float)


def interp(z, table):
    zs, ys = zip(*sorted(table))
    return float(np.interp(z, zs, ys))


def lift(c, dy):
    out = c.copy(); out[:, 1] += dy
    return out


def subsample(c, every=4.0):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c[:, [0, 2]], axis=0), axis=1))])
    idx = np.unique(np.append(np.searchsorted(s, np.arange(0, s[-1], every)), len(c) - 1))
    return c[idx]


def thin(f, most=50):
    """Arceon keeps 50 points to a frame."""
    if len(f) <= most:
        return f
    return f[np.linspace(0, len(f) - 1, most).round().astype(int)]


# ---------------------------------------------------------------- the network and the frames

def design(seed=0, rule="meander"):
    """The network's knots and every section's frames. rule: 'meander' (the knot rule) or 'sweep' (waypoints
    only, G's few-knot sweep)."""
    kw = dict(spacing=(400, 400)) if rule == "sweep" else {}
    net = L.network(seed, **kw)
    roads = {n: dict(kind=k, width=w, knots=kn, c=curve(kn)) for n, k, w, kn in net}
    river = curve(L.RIVER)
    river[:, 0] -= 0.5; river[:, 2] -= 0.5           # the river's own clicks, taken at the same centres below
    J = (-18, 142)
    main, east = roads["main"]["c"], roads["east"]["c"]
    mw, ew = roads["main"]["width"] / 2 + 0.5, roads["east"]["width"] / 2 + 0.5

    frames = {}
    # WEST: the west edge -> a brow -> the main road's shoulder -> its west edge. From the spawn down to the lake.
    m_w = portion(main, None, None)                                  # spawn -> lake
    brow_y = [(165, 46), (150, 44), (128, 36), (104, 32), (90, 28), (84, 27), (66, 27), (58, 24), (40, 16), (2, 13)]
    edge_y = [(165, 48), (150, 46), (128, 40), (104, 34), (90, 30), (84, 28), (66, 28), (58, 26), (40, 19), (2, 15)]
    zs = subsample(m_w)[:, 2]
    frames["west"] = dict(intent="slope, a rock face behind the spawn, a flat-topped knoll at the lookout",
                          frames=[line(L.X0, zs, [interp(z, edge_y) for z in zs]),
                                  _brow(m_w, mw + 3, brow_y),
                                  offset(m_w, mw + 2, "west"),
                                  offset(m_w, mw, "west")])
    # VALLEY: the main road's east edge -> shoulder -> the river (the valley floor) -> the east road's shoulder
    # -> its west edge. From the junction to the lake; the river line runs on into the lake bed.
    m_v = portion(main, J, None)
    e_v = portion(east, J, None)
    riv = portion(river, (17, 150), None)
    lakebed = np.array([[4.0, 5.0, 22.0], [1.0, 4.0, 10.0], [0.0, 4.0, 1.0]])
    riv = np.vstack([subsample(riv), lakebed])
    frames["valley"] = dict(intent="the trough: a level shoulder by each road, falling to the river",
                            frames=[offset(m_v, mw, "east"), offset(m_v, mw + 2, "east"), riv,
                                    offset(e_v, ew + 2, "west"), offset(e_v, ew, "west")])
    # EAST: the east road's edge -> shoulder -> a ridge with a lesser peak and a house shelf -> the east edge.
    e_e = portion(east, (17, 150), None)
    ridge_y = [(150, 36), (134, 34), (124, 31), (112, 31), (104, 38), (98, 45), (92, 45), (84, 40), (70, 30),
               (50, 20), (30, 15), (2, 13)]
    zs = subsample(e_e)[:, 2]
    frames["east"] = dict(intent="a flank rising to the edge: a lesser peak with a small flat top, a house shelf",
                          frames=[offset(e_e, ew, "east"), offset(e_e, ew + 2, "east"),
                                  line(lambda z: min(L.X1 - 3, 43), zs, [interp(z, ridge_y) for z in zs]),
                                  line(L.X1, zs, [interp(z, ridge_y) - 1 for z in zs])])
    # BACK-WEST: the west edge -> the mountain's crest (the peak with a flat top) -> its foot, where the hill
    # monument's shelf and the enchanting room stand -> the river.
    zs = np.arange(255, 149, -5)
    rb = subsample(portion(river, None, (17, 150)))                  # the spring down to the bridge
    rb = np.vstack([[[12.0, 46.0, 255.0], [13.0, 42.0, 232.0]], rb])  # on up the spring's gully to the back edge
    crest = [(255, 54), (244, 62), (238, 63), (230, 63), (220, 57), (206, 48), (192, 42), (186, 41), (174, 42),
             (160, 44), (150, 40)]
    foot = [(255, 46), (236, 40), (228, 35), (220, 35), (206, 38), (192, 40), (180, 40), (170, 36), (160, 31),
            (150, 29)]
    frames["back-west"] = dict(intent="the back mountain in the corner, a flat top at the peak; shelves at its foot",
                               frames=[line(L.X0, zs, [interp(z, crest) - 4 for z in zs]),
                                       line(-28, zs, [interp(z, crest) for z in zs]),
                                       line(-10, zs, [interp(z, foot) for z in zs]),
                                       rb])
    # BACK-EAST: the river -> a flank -> the east edge, from the back edge to the bridge.
    flank = [(255, 44), (230, 46), (210, 40), (190, 36), (170, 35), (150, 34)]
    frames["back-east"] = dict(intent="a flank from the river to the edge",
                               frames=[rb, line(30, zs, [interp(z, flank) for z in zs]),
                                       line(L.X1, zs, [interp(z, flank) - 2 for z in zs])])
    for f in frames.values():
        f["frames"] = [thin(np.asarray(x, float)) for x in f["frames"]]
    return roads, river, frames


def _brow(c, dist, table):
    b = offset(c, dist, "west")
    b[:, 0] = np.clip((b[:, 0] + L.X0) / 2, L.X0 + 1, None)          # halfway between the shoulder and the edge
    b[:, 1] = [interp(z, table) for z in b[:, 2]]
    return b


# ---------------------------------------------------------------- the steps

def new_volume():
    V = A.Volume(x0=L.X0, z0=L.Z0, nx=L.X1 - L.X0 + 1, nz=L.Z1 - L.Z0 + 1, ny=NY)
    return V


def lay_roads(V, J, roads, down=True, which=("main", "spur")):
    for n, r in roads.items():
        if r["kind"] in which:
            J.step(f"road {n}", lambda r=r: A.road(V, r["knots"], A.PATH, width=r["width"], down=down), intent="road")


def path_cols(V):
    return (V.a == A.PATH).any(axis=1)


def gap_fill(V, J, lake=True):
    """Columns no loft reached, filled by relaxation from their neighbours (a membrane), down to the floor."""
    def op():
        h = V.top()
        unknown = h <= L.FLOOR
        if lake:
            unknown &= ~lake_zone(V)
        known = ~unknown
        H = np.where(known, h, np.nan)
        H0 = np.where(known, h, np.nanmean(np.where(known, h, np.nan)))
        for _ in range(400):
            p = np.pad(H0, 1, mode="edge")
            avg = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
            H0 = np.where(known, H0, avg)
        ii, kk = np.nonzero(unknown)
        for i, k in zip(ii, kk):
            V.a[i, L.FLOOR + 1:int(round(H0[i, k])) + 1, k] = A.TERRAIN
        return int(unknown.sum())
    return J.step("gap fill", op, intent="terrain")


def lake_zone(V):
    X, Z = V.grids()
    lk = L.LAKE
    return ((X - lk["cx"]) / lk["rx"]) ** 2 + ((Z - lk["cz"]) / lk["rz"]) ** 2 <= 1


def fill_lake(V, J):
    def op():
        X, Z = V.grids()
        zone = lake_zone(V)
        h = V.top()
        n = 0
        for i, k in zip(*np.nonzero(zone & (h < L.LAKE_Y))):
            V.a[i, h[i, k] + 1:L.LAKE_Y + 1, k] = A.WATER; n += 1
        return n
    return J.step("lake", op, intent="water")


def loft_sections(V, J, frames, down=True, low_poly=False):
    skip = path_cols(V)
    for name, f in frames.items():
        J.step(f"loft {name}", lambda f=f: A.loft(V, f["frames"], A.TERRAIN, down=down, low_poly=low_poly,
                                                  skip_cols=skip), intent="terrain")


def membrane(V, J, roads, frames):
    """pgmvox's way, for comparison: the frames' points and the roads pin a heightfield, solved as a smooth
    membrane between them, then stood on the floor. No loft."""
    def op():
        nx, nz = V.nx, V.nz
        pin = np.full((nx, nz), np.nan)
        for f in frames.values():
            for fr in f["frames"]:
                q = _densify(fr)
                for x, y, z in q:
                    i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
                    if 0 <= i < nx and 0 <= k < nz:
                        pin[i, k] = y
        h = V.top()
        roadm = path_cols(V)
        pin[roadm] = h[roadm]
        lz = lake_zone(V)
        known = ~np.isnan(pin)
        H0 = np.where(known, pin, np.nanmean(pin))
        # multigrid-lite: relax on a coarse grid first
        for scale in (8, 4, 2, 1):
            for _ in range(300 if scale > 1 else 800):
                p = np.pad(H0, 1, mode="edge")
                avg = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
                H0 = np.where(known, H0, avg)
        n = 0
        for i in range(nx):
            for k in range(nz):
                if roadm[i, k]:
                    continue
                top = int(round(H0[i, k]))
                if top > L.FLOOR:
                    V.a[i, L.FLOOR + 1:top + 1, k] = A.TERRAIN; n += 1
        return n
    return J.step("membrane", op, intent="terrain")


def _densify(fr, step=0.5):
    fr = np.asarray(fr, float)
    out = [fr[0]]
    for a, b in zip(fr[:-1], fr[1:]):
        n = max(1, int(np.linalg.norm((b - a)[[0, 2]]) / step))
        for t in np.linspace(0, 1, n + 1)[1:]:
            out.append(a + (b - a) * t)
    return np.array(out)


def terrain_first(V, J, frames):
    """G's order, as the labelled comparison: the same section heights as broad landforms with no road in them
    (the membrane through the frames' far points only, roads left out), and then the roads laid on with -d."""
    far = {k: dict(f, frames=[fr for j, fr in enumerate(f["frames"]) if j not in _road_frames(k)])
           for k, f in frames.items()}
    def op():
        nx, nz = V.nx, V.nz
        pin = np.full((nx, nz), np.nan)
        for f in far.values():
            for fr in f["frames"]:
                for x, y, z in _densify(fr):
                    i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
                    if 0 <= i < nx and 0 <= k < nz:
                        pin[i, k] = y
        known = ~np.isnan(pin)
        H0 = np.where(known, pin, np.nanmean(pin))
        for _ in range(1500):
            p = np.pad(H0, 1, mode="edge")
            H0 = np.where(known, H0, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
        for i in range(nx):
            for k in range(nz):
                top = int(round(H0[i, k]))
                if top > L.FLOOR:
                    V.a[i, L.FLOOR + 1:top + 1, k] = A.TERRAIN
        return int(known.sum())
    J.step("landforms", op, intent="terrain")


def _road_frames(section):
    return {"west": (2, 3), "valley": (0, 1, 3, 4), "east": (0, 1), "back-west": (), "back-east": ()}[section]


def carve_river(V, J, decline=1.0, start=3, end=7, noise=False):
    knots = np.asarray(L.RIVER)
    out = J.step("river", lambda: A.river(V, knots, A.WATER, start=start, end=end, decline=decline, noise=noise),
                 intent="river")
    return out


def brush_cave(V, J, knots, size=(3, 4), height=(3, 4), width=None, every=2.5, seed=0, radius=1.2):
    """Air boulders along a 3-D spline: the first click makes the mouth, each later one carries the hole on."""
    rng = np.random.default_rng(seed)
    sp = A.Spline(np.asarray(knots, float))
    def op():
        n = 0
        s = 0.0
        q = sp.sample(400)
        seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        while s <= seg[-1]:
            j = int(np.searchsorted(seg, s))
            j = min(j, len(q) - 2)
            p = q[j]
            d = q[j + 1] - q[j]
            yaw = math.degrees(math.atan2(-d[0], d[2]))
            n += A.boulder(V, np.floor(p).astype(int), A.AIR, size=size, smoothness=3, height=height, width=width,
                           yaw=yaw, rng=rng, radius=radius)
            s += every
        return n
    return J.step("cave", op, intent="cave")


def spray_path(V, J, knots, size=2, every=2.0, seed=0, radius=1.2, name="small path"):
    """`/brush boulder 22 <size>` masked to terrain and the surface (#below[0][1]), clicked every `every` blocks
    along a flown curve: the clicks land on the surface under the curve."""
    rng = np.random.default_rng(seed)
    sp = A.Spline(np.asarray(knots, float))
    def op():
        q = sp.sample(400)
        seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, [0, 2]], axis=0), axis=1))])
        n, s = 0, 0.0
        while s <= seg[-1]:
            j = min(int(np.searchsorted(seg, s)), len(q) - 1)
            x, z = int(math.floor(q[j, 0])), int(math.floor(q[j, 2]))
            y = V.ground_below(x, NY - 1, z)
            mask = A.surface_mask(V, (A.TERRAIN,))
            n += A.boulder(V, (x, y, z), A.MARK, size=size, smoothness=3, rng=rng, radius=radius, mask=mask)
            s += every
        return n
    return J.step(name, op, intent="paint")


def markers(V, J):
    def op():
        n = 0
        for (x, y, z), mat in [(L.HILL_MON, A.MONUMENT), (L.RIVER_MON, A.MONUMENT), (L.SPAWN, A.SPAWN)]:
            g = V.ground_below(x, NY - 1, z)
            for yy in range(g + 4, g + 7) if mat == A.MONUMENT else range(g + 1, g + 3):
                V.set(x, yy, z, mat); n += 1
        return n
    return J.step("markers", op, intent="marker")


# ---------------------------------------------------------------- reading a volume back

def surface(V):
    """The volume's top as a night_terrain.Surface, indexed [z, x]."""
    mat, h = V.top_material()
    wet = (mat == A.WATER)
    land = h > L.FLOOR - 1
    hi = h.copy()
    path = mat == A.PATH
    return T.Surface(hi.T, land.T, wet.T, path.T, V.x0, V.z0), mat.T, h.T


def whole(V):
    """The half and its 180-degree turn, as one board (z -256..255)."""
    W = A.Volume(x0=L.X0, z0=-256, nx=V.nx, nz=2 * V.nz, ny=V.ny)
    W.a[:, :, V.nz:] = V.a
    W.a[:, :, :V.nz] = V.a[::-1, :, ::-1]
    return W


def readings(V, roads):
    Wv = whole(V)
    S, mat, h = surface(Wv)
    Sh, _, _ = surface(V)
    out = {}
    land = S.land & ~S.wet
    out["shares"] = {
        "whole land": T.shares(S, land),
        "middle |z|<=40": T.shares(S, S.zband(-40, 40)),
        "path columns": T.shares(S, S.path),
        "within 12 of the hill monument": T.shares(S, S.disk(L.HILL_MON[0], L.HILL_MON[2], 12)),
        "within 12 of the river monument": T.shares(S, S.disk(L.RIVER_MON[0], L.RIVER_MON[2], 12)),
        "within 20 of the spawn": T.shares(S, S.disk(L.SPAWN[0], L.SPAWN[2], 20)),
    }
    out["fight_patches"] = T.fight_patches(S)
    out["trough"] = T.trough(S)
    out["cliffs"], _ = T.cliffs(S)
    out["peaks"] = T.peaks(Sh, Sh.land & ~Sh.wet)[:6]
    out["path_fit"] = T.path_fit(Sh)
    # every road's measures, read back off the blocks like Alpine Mining II's
    out["roads"] = {}
    for n, r in roads.items():
        c = r["c"]
        m = C.measures(c[:, [0, 2]], c[:, 1])
        out["roads"][n] = {k: round(v, 1) for k, v in m.items()}
    return out


def fmt_readings(name, R):
    lines = [f"== {name}"]
    lines.append("  fightable shares, % of dry land: flat<=1/8 | gentle | hillside | cliff>1   (n)")
    for k, (n, sh) in R["shares"].items():
        lines.append(f"    {k:34s} " + " ".join(f"{v:5.1f}" for v in sh) + f"   ({n})   fightable {sh[0] + sh[1]:.0f}%")
    fp = R["fight_patches"]
    lines.append(f"  fight patches (>=64 columns, slope<=1/4): {fp['share']:.0f}% of land in {fp['count']}, largest {fp['largest']}")
    lines.append("  median height across the map, edge to edge: " + " -> ".join(f"{v:.0f}" for v in R["trough"]))
    c = R["cliffs"]
    lines.append(f"  cliff groups (step>=4, >=6 columns): {c['count']}, drop median {c['drop_median']:.0f}, largest "
                 f"{c['drop_max']}, length median {c['length_median']:.0f}")
    lines.append("  peaks on the half (prominence >= 5): " + "; ".join(
        f"({p['x']},{p['z']}) y {p['y']:.0f} prom {p['prominence']:.0f} upper half {p['upper']} flat top {p['flat_top']}"
        for p in R["peaks"]))
    pf = R["path_fit"]
    if pf:
        lines.append(f"  ground 2-4 off a path against the path: median {pf['median']:+.0f} (p10 {pf['p10']:+.0f}, "
                     f"p90 {pf['p90']:+.0f}); 3+ below (embankment) {pf['below3']:.0f}%, 3+ above (cut/buried) {pf['above3']:.0f}%")
    for n, m in R["roads"].items():
        lines.append(f"  road {n}: " + C.fmt(m, ["length", "turn10_median", "turn10_p75", "inflections_per100",
                                                 "sinuosity", "rise40_median", "rise40_max"]))
    return "\n".join(lines)


def journal_text(J):
    out = [J.report(), "faults:"]
    for f in J.faults(allowed=("cliff", "peak", "boulder", "rock", "cave", "marker", "paint", "water")):
        out.append(f"  {f}")
    return "\n".join(out)


# ---------------------------------------------------------------- the variants

CAVE = [(-4, 30, 112), (-9, 28, 122), (-13, 26, 134), (-15, 25, 146), (-22, 26, 156), (-30, 27, 160)]
SMALL = {"hamlet lanes": [(-20, 0, 44), (-14, 0, 52), (-8, 0, 50), (-4, 0, 58)],
         "lane to the knoll": [(-30, 0, 96), (-36, 0, 86), (-40, 0, 76)]}


def build(variant, seed=0, rule="meander", decline=1.0, river_noise=False, cave=True, spray=True, spray_size=2):
    roads, river, frames = design(seed, rule)
    V = new_volume()
    J = A.BlockJournal(V)
    J.step("base", lambda: V.fill_floor(L.FLOOR, A.TERRAIN), intent="base")
    if variant == "first":
        terrain_first(V, J, frames)
        lay_roads(V, J, roads, down=True)
    else:
        lay_roads(V, J, roads, down=True)
        if variant == "loft":
            loft_sections(V, J, frames)
            gap_fill(V, J)
        elif variant == "membrane":
            membrane(V, J, roads, frames)
    fill_lake(V, J)
    rv = carve_river(V, J, decline=decline, noise=river_noise)
    if cave:
        brush_cave(V, J, CAVE, seed=seed)
    if spray:
        for n, k in SMALL.items():
            spray_path(V, J, k, size=spray_size, name=n, seed=seed)
    markers(V, J)
    return dict(V=V, J=J, roads=roads, river=river, frames=frames, river_samples=rv)


def main():
    import night_render as Rn
    os.makedirs(C.RENDERS, exist_ok=True)
    texts, summary = [], {}
    for variant, rule in (("loft", "meander"), ("membrane", "meander"), ("first", "meander"), ("loft", "sweep")):
        tag = f"{variant}-{rule}"
        b = build(variant, rule=rule)
        R = readings(b["V"], b["roads"])
        t = fmt_readings(tag, R) + "\n" + journal_text(b["J"])
        texts.append(t)
        print(t)
        Rn.top(b, os.path.join(C.RENDERS, f"board-{tag}-top.png"), title=tag)
        Rn.sections(b, os.path.join(C.RENDERS, f"board-{tag}-sections.png"), title=tag)
        summary[tag] = R
        np.savez_compressed(os.path.join(os.environ.get("REF_SCRATCH", "/tmp"), f"night-{tag}.npz"), a=b["V"].a)
    with open(os.path.join(C.RENDERS, "board-readings.txt"), "w") as fh:
        fh.write("\n\n".join(texts) + "\n")
    with open(os.path.join(C.RENDERS, "board-readings.json"), "w") as fh:
        json.dump(summary, fh, indent=1, default=float)


if __name__ == "__main__":
    main()
