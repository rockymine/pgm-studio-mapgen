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

def design(seed=0, rule="meander", version=2):
    """The network's knots and every section's frames. rule: 'meander' (the knot rule) or 'sweep' (waypoints
    only, G's few-knot sweep). version 1 is the first try; version 2 the same after its diffs were read: the
    middle lofted level, and the back section lofted round the enchanting road, with the road's edges as frames."""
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
    if version >= 2:          # the middle is the fight: level with the roads by the lake
        brow_y = brow_y[:-2] + [(44, 14), (34, 12), (2, 11)]
        edge_y = edge_y[:-2] + [(44, 16), (34, 13), (2, 12)]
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
    if version >= 2:
        lakebed[:, 1] = [7.0, 6.0, 6.0]       # a shallow lake with level shores
    riv = np.vstack([subsample(riv), lakebed])
    frames["valley"] = dict(intent="the trough: a level shoulder by each road, falling to the river",
                            frames=[offset(m_v, mw, "east"), offset(m_v, mw + 2, "east"), riv,
                                    offset(e_v, ew + 2, "west"), offset(e_v, ew, "west")])
    # EAST: the east road's edge -> shoulder -> a ridge with a lesser peak and a house shelf -> the east edge.
    e_e = portion(east, (17, 150), None)
    ridge_y = [(150, 36), (134, 34), (124, 31), (112, 31), (104, 38), (98, 45), (92, 45), (84, 40), (70, 30),
               (50, 20), (30, 15), (2, 13)]
    if version >= 2:
        ridge_y = ridge_y[:-3] + [(50, 18), (38, 12), (2, 11)]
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
    if version == 1:
        frames["back-west"] = dict(intent="the back mountain in the corner, a flat top at the peak; shelves at its foot",
                                   frames=[line(L.X0, zs, [interp(z, crest) - 4 for z in zs]),
                                           line(-28, zs, [interp(z, crest) for z in zs]),
                                           line(-10, zs, [interp(z, foot) for z in zs]),
                                           rb])
    else:
        # the enchanting road runs through the section from the spawn to the back, so its edges are frames:
        # the west edge -> the crest (halfway to the road) -> the road's two edges -> the monument shelf -> river.
        en = roads["enchanting"]
        ew2 = en["width"] / 2 + 0.5
        spine = np.vstack([[[-30.0, 29.0, 150.0], [-33.0, 30.0, 157.0]], subsample(en["c"], 2.0)[1:],
                           [[-6.0, 40.0, 242.0], [-4.0, 46.0, 255.0]]])[::-1]          # back edge first
        spine = curve(spine - np.array([0.5, 0, 0.5]), step=1.0)
        crest2 = [(255, 58), (242, 64), (232, 64), (220, 58), (206, 50), (190, 47), (175, 46), (165, 46), (150, 44)]
        shelf = [(255, 48), (236, 42), (226, 37), (206, 38), (194, 40), (180, 40), (168, 34), (150, 30)]
        westedge = offset(spine, 60, "west"); westedge[:, 0] = L.X0
        westedge[:, 1] = [interp(z, crest2) - 4 for z in westedge[:, 2]]
        crestl = offset(spine, ew2 + 2, "west")
        crestl[:, 0] = (crestl[:, 0] + L.X0) / 2
        crestl[:, 1] = [interp(z, crest2) for z in crestl[:, 2]]
        shelfl = offset(spine, ew2 + 9, "east")
        shelfl[:, 1] = [max(interp(z, shelf), y) for z, y in zip(shelfl[:, 2], shelfl[:, 1])]
        road_frames = [offset(spine, ew2, "west"), offset(spine, ew2, "east")]
        if version >= 3:      # level shoulders, two blocks either side, so the road sits on a shelf, not in a V
            road_frames = [offset(spine, ew2 + 2, "west")] + road_frames + [offset(spine, ew2 + 2, "east")]
        frames["back-west"] = dict(intent="the back mountain in the corner with a flat top; the enchanting road along"
                                          " its foot as frames; the hill monument's shelf east of it",
                                   frames=[westedge, crestl] + road_frames + [shelfl, rb])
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


def carve_river(V, J, decline=1.0, start=3, end=7, noise=False, on_bank=True, banks_before=True):
    """`//river water 3 7 [decline] [-n]` over the river's knots. on_bank: each knot is clicked on the highest
    ground within 3 of it, as a person standing on the bank clicks; off, at the height the layout gave it."""
    knots = np.asarray(L.RIVER).copy()
    if on_bank:
        for k in knots:
            k[1] = max(V.ground_below(int(k[0]) + dx, NY - 1, int(k[2]) + dz)
                       for dx in range(-3, 4) for dz in range(-3, 4))
    out = J.step("river", lambda: A.river(V, knots, A.WATER, start=start, end=end, decline=decline, noise=noise,
                                          banks_before=banks_before), intent="river")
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


def readings(V, roads, river=None):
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
    out["road_fit"] = road_fit(V, roads)
    # every road's measures, read back off the blocks like Alpine Mining II's
    if river is not None:
        out["river"] = fmt_river(*river_readings(V, river))
    out["roads"] = {}
    for n, r in roads.items():
        c = r["c"]
        m = C.measures(c[:, [0, 2]], c[:, 1])
        out["roads"][n] = {k: round(v, 1) for k, v in m.items()}
    return out


def river_readings(V, river):
    """The built river read like Alpine Mining II's: every 5 blocks along it, a section square to it; width, depth
    below the water surface, the bank 1/3/6 columns out above the water, the steepest one-column step within 6;
    and the overhangs left over the channel (solid with air under it, within 8 of the line)."""
    mat, h = V.top_material()
    terr = np.where(mat == A.WATER, -1, h)
    solid = A.SOLID[V.a]
    # the bed under water: the highest solid block below the water's top
    bed = V.top()
    water = mat == A.WATER
    c = river[:: 20]
    rows = []
    for a in range(1, len(c) - 1):
        x, _y, z = c[a]
        d = c[a + 1] - c[a - 1]
        u = np.array([d[0], d[2]]) / (np.hypot(d[0], d[2]) + 1e-9)
        n = np.array([-u[1], u[0]])
        offs = np.arange(-14, 15)
        cells = [(int(math.floor(x + n[0] * o)) - V.x0, int(math.floor(z + n[1] * o)) - V.z0) for o in offs]
        ok = [0 <= i < V.nx and 0 <= k < V.nz for i, k in cells]
        if not all(ok):
            continue
        wet = np.array([water[i, k] for i, k in cells])
        if not wet[14]:
            continue
        l = r = 14
        while l > 0 and wet[l - 1]:
            l -= 1
        while r < 28 and wet[r + 1]:
            r += 1
        wl = h[cells[14]]
        bd = min(bed[i, k] for i, k in cells[l:r + 1])
        banks = []
        for side, edge in ((-1, l), (1, r)):
            seq = [h[cells[edge + side * k]] for k in range(1, 7) if 0 <= edge + side * k <= 28]
            seq = np.array(seq, float)
            banks.append(dict(b1=seq[0] - wl, b3=seq[min(2, len(seq) - 1)] - wl, b6=seq[-1] - wl,
                              step=float(np.abs(np.diff(np.concatenate([[wl], seq]))).max())))
        rows.append(dict(x=float(x), z=float(z), width=r - l + 1, depth=float(wl - bd), banks=banks))
    # overhangs within 8 of the line
    from scipy.spatial import cKDTree
    X, Z = V.grids()
    dist, _ = cKDTree(river[:, [0, 2]]).query(np.column_stack([X.ravel() + 0.5, Z.ravel() + 0.5]))
    near = (dist.reshape(X.shape) <= 8)
    below_air = np.zeros_like(solid)
    below_air[:, 1:, :] = V.a[:, :-1, :] == A.AIR
    over = (solid & below_air).any(axis=1) & near
    return rows, int(over.sum())


def fmt_river(rows, over):
    if not rows:
        return "  river: no wet sections"
    W = np.array([r["width"] for r in rows]); D = np.array([r["depth"] for r in rows])
    b = [bb for r in rows for bb in r["banks"]]
    st = np.array([bb["step"] for bb in b])
    return (f"  river: {len(rows)} sections; width median {np.median(W):.0f} (p10 {np.percentile(W, 10):.0f}, p90 "
            f"{np.percentile(W, 90):.0f}); depth median {np.median(D):.0f} (p10 {np.percentile(D, 10):.0f}, p90 "
            f"{np.percentile(D, 90):.0f}); bank above water 1/3/6 out: median {np.median([x['b1'] for x in b]):.0f}/"
            f"{np.median([x['b3'] for x in b]):.0f}/{np.median([x['b6'] for x in b]):.0f}; steepest step median "
            f"{np.median(st):.0f}, p90 {np.percentile(st, 90):.0f}, banks with a step of 4+: {100 * np.mean(st >= 4):.0f}%,"
            f" of 3+: {100 * np.mean(st >= 3):.0f}%; overhanging columns within 8 of the line: {over}")


def road_fit(V, roads):
    """Per road: the ground 2-4 beside it against the road's own top."""
    mat, h = V.top_material()
    out = {}
    for n, r in roads.items():
        c = r["c"][::8]
        hw = r["width"] / 2
        d = []
        for a in range(1, len(c) - 1):
            x, y, z = c[a]
            dv = c[a + 1] - c[a - 1]
            u = np.array([dv[0], dv[2]]) / (np.hypot(dv[0], dv[2]) + 1e-9)
            nn = np.array([-u[1], u[0]])
            for side in (-1, 1):
                for o in (hw + 2, hw + 3, hw + 4):
                    i, k = int(math.floor(x + nn[0] * o * side)) - V.x0, int(math.floor(z + nn[1] * o * side)) - V.z0
                    if 0 <= i < V.nx and 0 <= k < V.nz and mat[i, k] not in (A.PATH, A.WATER):
                        d.append(h[i, k] - math.floor(y))
        d = np.array(d)
        if len(d):
            out[n] = dict(median=float(np.median(d)), below3=float(np.mean(d <= -3) * 100),
                          above3=float(np.mean(d >= 3) * 100))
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
        f = R["road_fit"].get(n, {})
        fit = (f"   beside it: median {f['median']:+.0f}, 3+ below {f['below3']:.0f}%, 3+ above {f['above3']:.0f}%"
               if f else "")
        lines.append(f"  road {n}: " + C.fmt(m, ["length", "turn10_median", "turn10_p75", "inflections_per100",
                                                 "sinuosity", "rise40_median", "rise40_max"]) + fit)
    if "river" in R:
        lines.append(R["river"])
    return "\n".join(lines)


def journal_text(J):
    out = [J.report(), "faults:"]
    for f in J.faults(allowed=("cliff", "peak", "boulder", "rock", "cave", "marker", "paint", "water")):
        out.append(f"  {f}")
    return "\n".join(out)


# ---------------------------------------------------------------- the variants

CAVE = {1: [(-4, 30, 112), (-9, 28, 122), (-13, 26, 134), (-15, 25, 146), (-22, 26, 156), (-30, 27, 160)],
        3: [(-4, 26, 112), (-9, 25, 122), (-13, 24, 134), (-15, 24, 146), (-22, 26, 154), (-27, 29, 158),
            (-31, 31, 160)]}         # v3 rises to open at the spawn's ground instead of under its road
SMALL = {"hamlet lanes": [(-20, 0, 44), (-14, 0, 52), (-8, 0, 50), (-4, 0, 58)],
         "lane to the knoll": [(-30, 0, 96), (-36, 0, 86), (-40, 0, 76)]}


def build(variant, seed=0, rule="meander", decline=1.0, river_noise=False, cave=True, spray=True, spray_size=2,
          version=2):
    roads, river, frames = design(seed, rule, version)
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
    rv = carve_river(V, J, decline=decline, noise=river_noise, on_bank=version >= 2, banks_before=version >= 3)
    radius = 2.4 if version >= 3 else 1.2    # v3: the radius the author's 7-wide band and the cave's size point to
    if cave:
        if version >= 3:
            brush_cave(V, J, CAVE[3], size=3, height=3, every=2.75, seed=seed, radius=radius)
        else:
            brush_cave(V, J, CAVE[1], seed=seed)
    if spray:
        for n, k in SMALL.items():
            spray_path(V, J, k, size=spray_size, name=n, seed=seed, radius=radius)
    markers(V, J)
    return dict(V=V, J=J, roads=roads, river=river, frames=frames, river_samples=rv, version=version)


def main():
    import night_render as Rn
    os.makedirs(C.RENDERS, exist_ok=True)
    texts, summary = [], {}
    for variant, rule, version in (("loft", "meander", 1), ("loft", "meander", 2), ("loft", "meander", 3),
                                   ("membrane", "meander", 3), ("first", "meander", 3), ("loft", "sweep", 3)):
        tag = f"{variant}-{rule}-v{version}"
        b = build(variant, rule=rule, version=version, spray_size=2 if version >= 3 else 2)
        R = readings(b["V"], b["roads"], b["river"])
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
