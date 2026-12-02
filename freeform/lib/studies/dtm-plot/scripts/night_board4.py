"""The night board again, made the way the author lofts (`../night-feedback.md`): two main paths walked by the
bend rule, a loft along each side of each road with frames across it every few blocks, cliffs as their own
two-click lofts with the ground lofted on from their tops, and a river that only falls, into the lake.

    python night_board4.py          # night/renders/b4-*.png, b4-readings.txt, b4.json

Variants, each its own volume over the same paths:
    author        frames every 4 +- 1 blocks, a shoulder click, clicks at uneven distances, cliffs layered, the
                  river carved before the lake is filled and levelled so it only falls
    even          a mistake: frames every 4 exactly, every frame clicked at the same fractions
    one-loft      a mistake: cliffs clicked inside the long frames (2 out, 5 up), not as their own lofts
    no-shoulder   a mistake: the frames climb from the road's edge with no shoulder click
    unlevelled    the river as the plugin leaves it
    lake-first    a mistake: the lake filled before the river is carved through it
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_blocks as NB
import night_board as B
import night_common as C
import night_layout as L
import night_read as RD
import night_terrain as T

A = C.A
NY = 80
OUT = []
LAKE = dict(cx=0, cz=0, rx=24, rz=24)
LAKE_Y = 8

# places (x, y, z)
SPAWN = (-40, 30, 160)
HILL_MON = (26, 42, 152)
RIVER_MON = (-8, 23, 104)
# the two main paths' waypoints, from the middle to the back; the main on the east (+x) bank as on Alpine Mining II
MAIN = [(30, 10, 2), (36, 13, 36), (22, 20, 80), (30, 30, 128), (24, 40, 160), (16, 44, 200), (30, 48, 248)]
SECOND = [(-30, 10, 26), (-36, 17, 70), (-22, 24, 112), (-34, 30, 154), (-30, 38, 200), (-36, 46, 248)]
# the valley's line, the river's design: it only falls, and it ends inside the lake
VALLEY = [(4, 40, 252), (2, 36, 226), (-4, 33, 196), (2, 29, 168), (-2, 26, 140), (4, 23, 112), (0, 19, 84),
          (6, 15, 58), (2, 11, 36), (0, 8, 22), (0, 5, 12)]
# cliffs: (road, z0, z1, side, rise): a face two blocks out and `rise` up, the ground lofted on from its top
CLIFFS = [("main", 120, 145, "east", 7), ("second", 92, 118, "west", 6), ("second", 150, 172, "west", 9)]


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


# ---------------------------------------------------------------- the paths

def valley_x(z):
    v = np.asarray(VALLEY, float)
    o = np.argsort(v[:, 2])
    return float(np.interp(z, v[o, 2], v[o, 0]))


def paths(seed=3):
    """The roads keep 12 blocks off the valley's line, each on its own side of it."""
    main = L.bend_knots(MAIN, seed=seed, bounds=lambda z: (valley_x(z) + 12, L.X1))
    second = L.bend_knots(SECOND, seed=seed + 1, bounds=lambda z: (L.X0, valley_x(z) - 12))
    return {"main": dict(knots=main, width=5, c=B.curve(main)), "second": dict(knots=second, width=5,
                                                                                 c=B.curve(second))}


def valley_curve():
    return B.curve(np.asarray(VALLEY))


# ---------------------------------------------------------------- frames, the author's way

def edge_profile(z, side):
    """The height of the board's edge beside the road at z, per side: the hills stand at the edges and the back."""
    if side == "east":
        return float(np.interp(z, [0, 40, 90, 110, 150, 200, 255], [14, 20, 34, 46, 50, 48, 54]))
    return float(np.interp(z, [0, 40, 80, 120, 160, 200, 236, 255], [13, 22, 30, 34, 48, 56, 63, 58]))


def frames_for(road, side, to, rng, spacing=4.0, jitter=1.0, clicks=(2, 4), even=False, cliff=None, start=None,
               shoulder=0.0):
    """Frames across one side of a road, every `spacing` (+- jitter) blocks along it.

    Each frame starts on the road's edge at the road's height (the left click) and runs to `to(x, z)` -> (x, y, z),
    the board's edge or the valley's line, with clicks at uneven distances in between whose heights follow a
    gentle rise with small irregularities (+- 1) inside the frame. `even` makes every frame alike: the same
    spacing, the same fractions, no irregularity (the mistake). `cliff(z)` returns a rise where a cliff stands:
    the frame then starts on the cliff's top, two blocks out (its face is lofted on its own)."""
    c = road["c"]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c[:, [0, 2]], axis=0), axis=1))])
    t = np.gradient(c[:, [0, 2]], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    want = 1 if side == "east" else -1
    nrm *= np.where(nrm[:, 0] * want >= 0, 1, -1)[:, None]
    half = road["width"] / 2 + 0.5
    frames, faces = [], []
    pos = 0.0 if start is None else start
    while pos < s[-1]:
        i = min(int(np.searchsorted(s, pos)), len(c) - 1)
        x, y, z = c[i]
        e = np.array([x, z]) + nrm[i] * half
        y0 = math.floor(y)
        far = np.asarray(to(e[0], e[1]), float)
        rise = cliff(z) if cliff else 0
        pts = []
        if rise:
            top = e + nrm[i] * 2.0
            faces.append(np.array([(e[0], y0, e[1]), (top[0], y0 + rise, top[1])]))
            pts.append((top[0], y0 + rise, top[1]))
            base = np.array([top[0], top[1]]); h0 = y0 + rise
        else:
            pts.append((e[0], y0, e[1]))
            base = e; h0 = y0
            if shoulder:                               # a click on the shoulder, at the road's own height
                sh = e + nrm[i] * shoulder
                pts.append((sh[0], y0, sh[1]))
                base = sh
        n = int(rng.integers(clicks[0], clicks[1] + 1)) if not even else clicks[1]
        if even:
            fr = np.linspace(0, 1, n + 2)[1:-1]
        else:
            fr = np.sort(rng.uniform(0.08, 0.92, n))
        for f in fr:
            q = base + (far[[0, 2]] - base) * f
            h = h0 + (far[1] - h0) * (f ** 0.8)
            if not even:
                h += rng.integers(-1, 2)
            pts.append((q[0], round(h), q[1]))
        pts.append(tuple(far))
        frames.append(np.array(pts, float))
        pos += spacing + (0 if even else rng.uniform(-jitter, jitter))
    return frames, faces


def to_edge(side):
    def f(x, z):
        return (L.X1 if side == "east" else L.X0, edge_profile(z, side), z)
    return f


def to_valley(vc):
    def f(x, z):
        d = np.hypot(vc[:, 0] - x, vc[:, 2] - z)
        j = int(np.argmin(d))
        return (vc[j, 0], math.floor(vc[j, 1]) + 1, vc[j, 2])
    return f


def cliff_fn(road_name, side):
    spans = [(z0, z1, r) for rn, z0, z1, sd, r in CLIFFS if rn == road_name and sd == side]

    def f(z):
        for z0, z1, r in spans:
            if z0 <= z <= z1:
                return r
        return 0
    return f if spans else None


SHOULDER = 1.5


def all_frames(roads, variant, seed=5):
    rng = np.random.default_rng(seed)
    vc = valley_curve()
    even = variant == "even"
    plan = {}
    for rn, outer, inner in (("main", "east", "west"), ("second", "west", "east")):
        r = roads[rn]
        cl = None if variant == "one-loft" else cliff_fn(rn, outer)
        sh = 0.0 if variant == "no-shoulder" else SHOULDER
        fo, faces = frames_for(r, outer, to_edge(outer), rng, even=even, cliff=cl, clicks=(2, 4), shoulder=sh)
        if variant == "one-loft":
            fo = [_cliff_inside(f, rn, outer) for f in fo]
        fi, _ = frames_for(r, inner, to_valley(vc), rng, even=even, clicks=(1, 3), shoulder=sh)
        plan[f"{rn} {outer} (outer)"] = fo
        plan[f"{rn} {inner} (to the valley)"] = fi
        if faces:
            plan[f"{rn} cliffs"] = faces
    return plan


def _cliff_inside(f, rn, side):
    """The one-loft mistake: the cliff clicked inside the long frame (2 out, `rise` up) instead of on its own."""
    z = f[0][2]
    rise = 0
    for r, z0, z1, sd, rr in CLIFFS:
        if r == rn and sd == side and z0 <= z <= z1:
            rise = rr
    if not rise:
        return f
    d = f[-1] - f[0]
    u = d / (np.hypot(d[0], d[2]) + 1e-9)
    top = f[0] + np.array([u[0] * 2, rise, u[2] * 2])
    rest = [p for p in f[1:] if np.hypot(*(p - f[0])[[0, 2]]) > 3]
    rest = [np.array([p[0], max(p[1], top[1]), p[2]]) for p in rest]
    return np.vstack([f[:1], top[None], rest])


# ---------------------------------------------------------------- the build

def runs(frames, gap=8.0):
    """Frames split where consecutive ones lie more than `gap` apart: each run is one area, and one loft."""
    out, cur = [], []
    for f in frames:
        if cur and np.hypot(*(f[0] - cur[-1][0])[[0, 2]]) > gap:
            out.append(cur); cur = []
        cur.append(f)
    if cur:
        out.append(cur)
    return [r for r in out if len(r) >= 2]


ROAD_THICK = 2


def lay_road(V, J, name, r):
    """`//road granite <width> 2`: a ribbon two blocks thick at the road's own heights; then the ground under it
    filled with terrain down to the floor, so it stands on something until the lofts come (the road itself stays
    two blocks of path, not a column of it)."""
    J.step(f"road {name}", lambda: A.road(V, r["knots"], A.PATH, width=r["width"], height=ROAD_THICK, down=False),
           intent="road")

    def bed():
        road = (V.a == A.PATH).any(axis=1)
        n = 0
        for i, k in zip(*np.nonzero(road)):
            ys = np.flatnonzero(V.a[i, :, k] == A.PATH)
            g = V.ground_below(i + V.x0, int(ys.min()) - 1, k + V.z0)
            if g + 1 < ys.min():
                V.a[i, g + 1:ys.min(), k] = A.TERRAIN
                n += ys.min() - g - 1
        return n
    J.step(f"road {name}, its bed", bed, intent="road")


def lake_zone(V):
    X, Z = V.grids()
    return ((X - LAKE["cx"]) / LAKE["rx"]) ** 2 + ((Z - LAKE["cz"]) / LAKE["rz"]) ** 2 <= 1


def build(variant="author", seed=3):
    roads = paths(seed)
    plan = all_frames(roads, variant)
    V = A.Volume(x0=L.X0, z0=0, nx=L.X1 - L.X0 + 1, nz=256, ny=NY)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    for n, r in roads.items():
        lay_road(V, J, n, r)
    skip = RD.road_cols(V)
    # cliffs first, so the outer lofts lean against their tops; the faces may be steep by intent
    for name, frames in plan.items():
        if name.endswith("cliffs"):
            for g, run in enumerate(runs(frames)):
                J.step(f"loft {name} {g + 1}", lambda fr=run: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=skip),
                       intent="cliff")
    for name, frames in plan.items():
        if not name.endswith("cliffs"):
            J.step(f"loft {name}", lambda fr=frames: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=skip),
                   intent="terrain")
    # the middle and the back beyond the roads' ends: one loft each, frames across the board
    mid = [np.array([(L.X0, 12, z), (-30, 10, z), (-12, 7, z), (0, 5, z), (12, 7, z), (30, 10, z), (L.X1, 13, z)], float)
           for z in (0, 4, 8, 12, 16)]
    J.step("loft the middle", lambda: A.loft(V, mid, A.TERRAIN, down=True, skip_cols=skip), intent="terrain")
    back = [np.array([(L.X0, edge_profile(z, "west"), z), (-30, edge_profile(z, "west") - 6, z),
                      (-6, 44, z), (4, 43, z), (20, 47, z), (L.X1, edge_profile(z, "east"), z)], float)
            for z in (244, 248, 252, 255)]
    J.step("loft the back", lambda: A.loft(V, back, A.TERRAIN, down=True, skip_cols=skip), intent="terrain")
    J.step("gap fill", lambda: _gaps(V), intent="terrain")
    if variant == "lake-first":                        # the mistake: the river carved through a lake already there
        J.step("lake", lambda: _lake(V), intent="water")
    river = river_knots(V)
    J.step("river", lambda: A.river(V, river, A.WATER, start=2, end=4, decline=1.0, banks_before=True, lowest=1),
           intent="river")
    if variant != "unlevelled":
        J.step("level the river", lambda: _level(V), intent="water")
    if variant != "lake-first":
        J.step("lake", lambda: _lake(V), intent="water")
    J.step("markers", lambda: _markers(V), intent="marker")
    return dict(V=V, J=J, roads=roads, plan=plan, variant=variant)


def river_knots(V, on_bank=True, falling=True, lift=0):
    """The valley's knots as clicked on the built ground: each on the highest ground within 3 of it (a person on
    the bank). falling: never above the knot upstream of it. Off, a knot on a hump stays on the hump, so the carve
    reaches the surface there and the bed, which never rises, cuts a gorge through it."""
    k = np.asarray(VALLEY, float).copy()
    if on_bank:
        for p in k:
            p[1] = max(V.ground_below(int(p[0]) + dx, NY - 1, int(p[2]) + dz) for dx in range(-3, 4)
                       for dz in range(-3, 4))
        if falling:
            k[:, 1] = np.minimum.accumulate(k[:, 1])
        k[:, 1] += lift                                # clicked above the bank: the carve's top clears humps
    return k


def _gaps(V):
    h = V.top()
    unknown = (h <= 4) & ~lake_zone(V)
    known = ~unknown
    H0 = np.where(known, h, h[known].mean()).astype(float)
    for _ in range(300):
        p = np.pad(H0, 1, mode="edge")
        H0 = np.where(known, H0, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
    for i, k in zip(*np.nonzero(unknown)):
        V.a[i, 5:int(round(H0[i, k])) + 1, k] = A.TERRAIN
    return int(unknown.sum())


def _lake(V):
    """The lake to its level, and on into every open cell at or below that level joined to it (the river's mouth),
    as water left to settle would."""
    zone = lake_zone(V)
    h = V.top()
    for i, k in zip(*np.nonzero(zone & (h < LAKE_Y))):
        V.a[i, h[i, k] + 1:LAKE_Y + 1, k] = A.WATER
    open_ = (V.a == A.AIR) | (V.a == A.WATER)
    open_[:, LAKE_Y + 1:, :] = False
    lab, _ = ndi.label(open_)
    lake_lab = set(np.unique(lab[:, LAKE_Y, :][zone & (V.a[:, LAKE_Y, :] == A.WATER)])) - {0}
    flood = np.isin(lab, list(lake_lab)) & (V.a == A.AIR)
    # only what lies under the sky's own air would be held: open cells under a roof are left
    V.a[flood] = A.WATER
    return int(flood.sum())


def _level(V, reach=4):
    """Downstream along the valley, water standing above the lowest water top so far is cleared: a river that only
    falls. Not the plugin: the cleanup a person makes where the carve left the water a block high."""
    vc = valley_curve()
    mat, h = V.top_material()
    zone = lake_zone(V)
    low = 10 ** 6
    n = 0
    for x, _y, z in vc[::2]:
        i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
        if not (0 <= k < V.nz) or zone[min(max(i, 0), V.nx - 1), k]:
            continue                                   # the lake keeps its own level
        cols = [ii for ii in range(i - reach, i + reach + 1)
                if 0 <= ii < V.nx and mat[ii, k] == A.WATER and not zone[ii, k]]
        if not cols:
            continue
        top = min(h[ii, k] for ii in cols)
        low = max(min(low, top), LAKE_Y)
        for ii in cols:
            for y in range(low + 1, h[ii, k] + 1):
                if V.a[ii, y, k] == A.WATER:
                    V.a[ii, y, k] = A.AIR; n += 1
    return n


def _markers(V):
    for (x, y, z), mat in ((HILL_MON, A.MONUMENT), (RIVER_MON, A.MONUMENT), (SPAWN, A.SPAWN)):
        g = V.ground_below(x, NY - 1, z)
        for yy in range(g + 4, g + 6):
            V.set(x, yy, z, mat); V.set(x, yy, z + 1, mat)


# ---------------------------------------------------------------- readings

def river_flow(V):
    """Along the valley's line, downstream: the water's top every 2 blocks; how often it rises (it must not), and
    whether the river's water joins the lake's as one body."""
    vc = valley_curve()
    mat, h = V.top_material()
    zone0 = lake_zone(V)
    tops = []
    for x, y, z in vc[::8]:
        i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz and not zone0[i, k]:
            best = None
            for di in range(-3, 4):
                ii = i + di
                if 0 <= ii < V.nx and mat[ii, k] == A.WATER:
                    best = h[ii, k] if best is None else min(best, h[ii, k])
            tops.append(best)
    w = [t for t in tops if t is not None]
    rises = sum(1 for a, b in zip(w[:-1], w[1:]) if b > a)
    dry = sum(1 for t in tops if t is None)
    water = V.a == A.WATER
    lab, n = ndi.label(water)
    zone = lake_zone(V)
    lake_labels = set(np.unique(lab[:, LAKE_Y, :][zone & water[:, LAKE_Y, :]])) - {0}   # the lake's surface layer
    river_cells = np.zeros_like(water)
    lower = np.zeros_like(water)                       # the river's last stretch above the lake, 25 blocks of it
    for x, y, z in vc[::8]:
        i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz and not zone[i, k]:
            river_cells[max(i - 3, 0):i + 4, :, k] = True
            if LAKE["rz"] + 4 <= z <= LAKE["rz"] + 25:
                lower[max(i - 3, 0):i + 4, :, k] = True
    river_labels = set(np.unique(lab[river_cells & water])) - {0}
    joined = bool(lake_labels & (set(np.unique(lab[lower & water])) - {0}))
    solid = A.SOLID[V.a]
    above = np.flip(np.cumsum(np.flip(solid, axis=1), axis=1), axis=1) > 0      # a solid block somewhere above
    roofed = water.copy()
    roofed[:, :-1, :] &= above[:, 1:, :]
    roofed[:, -1, :] = False
    buried = int(roofed.any(axis=1).sum())
    widths = []
    for x, y, z in vc[::16]:
        i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz and not zone0[i, k]:
            row = mat[max(i - 12, 0):i + 13, k]
            hrow = h[max(i - 12, 0):i + 13, k]
            wet = np.flatnonzero(row == A.WATER)
            if len(wet):
                wl = h[i, k] if mat[i, k] == A.WATER else hrow[wet].max()
                cut = np.flatnonzero(hrow <= wl + 1)               # the open channel: no higher than a block over
                widths.append(int(cut.max() - cut.min() + 1))
    return dict(samples=len(tops), dry=dry, rises=rises, bodies=len(river_labels), joins_lake=joined,
                buried=buried, channel=float(np.median(widths)) if widths else 0.0,
                top_start=w[0] if w else None, top_end=w[-1] if w else None)


def readings(b):
    V = b["V"]
    h = V.top()
    road = RD.road_cols(V)
    land = ~lake_zone(V) & ~road
    out = {}
    out["spikes"] = RD.spikes(h, mask=land)["spikes"]
    out["pits"] = RD.spikes(h, mask=land)["pits"]
    se = RD.seams(V, road)
    out["seam"] = {k: v for k, v in se.items() if not k.endswith("cells")}
    decided = 0
    for i, k in se["wall_cells"]:
        z = k + V.z0
        side = "east" if i + V.x0 > 0 else "west"
        if any(z0 - 3 <= z <= z1 + 3 for rn, z0, z1, sd, r in CLIFFS if sd == side):
            decided += 1
    out["seam"]["wall_decided"] = decided / max(se["n"], 1) * 100
    out["overhang_cols"] = RD.overhangs(V)["columns"]
    wv = RD.waviness(h, land)
    out["waviness"] = wv
    out["grooves"] = RD.grooves(h, land)["groove"]
    rep = {}
    for n, r in b["roads"].items():
        for side in (1, -1):
            pr = RD.periodicity(h, r["c"][:, [0, 2]], x0=V.x0, z0=V.z0, side=side)
            rep[f"{n} {side:+d}"] = (round(pr["peak"], 2), pr["lag"])
    out["repeat"] = rep
    out["river"] = river_flow(V)
    S, mat, hh = B.surface(V)
    out["shares"] = {"whole land": T.shares(S, S.land & ~S.wet), "middle (z <= 40)": T.shares(S, S.zband(0, 40)),
                     "path columns": T.shares(S, S.path),
                     "within 12 of the hill monument": T.shares(S, S.disk(HILL_MON[0], HILL_MON[2], 12)),
                     "within 12 of the river monument": T.shares(S, S.disk(RIVER_MON[0], RIVER_MON[2], 12))}
    out["trough"] = T.trough(S)
    out["cliffs"], _ = T.cliffs(S)
    out["peaks"] = T.peaks(S, S.land & ~S.wet)[:5]
    out["roads"] = {n: {k: round(v, 1) for k, v in C.measures(r["c"][:, [0, 2]], r["c"][:, 1]).items()}
                    for n, r in b["roads"].items()}
    return out


def fmt(name, R, J):
    lines = [f"== {name}"]
    for n, m in R["roads"].items():
        lines.append(f"  road {n}: " + C.fmt(m, ["length", "turn10_median", "turn10_p75", "inflections_per100",
                                                 "sinuosity", "rise40_median", "rise40_max"]))
    se = R["seam"]
    lines.append(f"  road edges ({se['n']}): flush {se['flush']:.0f}%, one step {se['step1']:.0f}%, ditch {se['ditch']:.0f}%,"
                 f" wall {se['wall']:.0f}% ({se['wall_decided']:.0f}% at a decided cliff, {se['wall'] - se['wall_decided']:.0f}% not)"
                 f"   (Alpine Mining II: 64 / 26 / 5 / 5)")
    wv = R["waviness"]
    lines.append(f"  spikes {R['spikes']}, pits {R['pits']}, overhanging columns {R['overhang_cols']}; curvature at 4 "
                 f"blocks median {wv['lap4_median']:.2f} p90 {wv['lap4_p90']:.1f}, level neighbours {wv['level']:.0f}%, "
                 f"single steps {wv['single']:.0f}%, grooves {R['grooves']:.0f}%   (Alpine Mining II: 0 spikes; 0.9 / 6.1; "
                 f"56%; 84%; 30%)")
    lines.append("  repeat along the roads (peak@lag): " + ", ".join(f"{k} {v[0]}@{v[1]}" for k, v in R["repeat"].items())
                 + "   (Alpine Mining II beside its main road: 0.31@16, 0.42@13)")
    rv = R["river"]
    lines.append(f"  river: {rv['samples']} samples down the valley, {rv['dry']} dry, the water's top rises {rv['rises']} "
                 f"times (from y {rv['top_start']} to {rv['top_end']}); {rv['bodies']} water bodies along it; joins the "
                 f"lake: {'yes' if rv['joins_lake'] else 'NO'}; water under a roof in {rv['buried']} columns; the open "
                 f"channel (no higher than a block over the water) median {rv['channel']:.0f} wide")
    lines.append("  fightable, % (flat | gentle | hillside | cliff): " + "; ".join(
        f"{k} {sh[0] + sh[1]:.0f}% ({' / '.join(f'{v:.0f}' for v in sh)})" for k, (n, sh) in R["shares"].items()))
    lines.append("  median height across the map, edge to edge: " + " -> ".join(f"{v:.0f}" for v in R["trough"]))
    c = R["cliffs"]
    lines.append(f"  cliff groups {c['count']}, drop median {c['drop_median']:.0f}, largest {c['drop_max']}")
    lines.append("  peaks: " + "; ".join(f"({p['x']},{p['z']}) y {p['y']:.0f} prom {p['prominence']:.0f} flat top "
                                         f"{p['flat_top']}" for p in R["peaks"]))
    lines.append(J.report())
    f = J.faults(allowed=("cliff", "marker", "water", "base"))
    lines.append("  faults: " + ("; ".join(f"{a} {b} {c}" for a, b, c, *_ in f) if f else "none"))
    return "\n".join(lines)


def renders(b, tag):
    V = b["V"]
    marks = []
    for name, frames in b["plan"].items():
        col = (255, 200, 0) if "cliff" not in name else (255, 60, 60)
        marks += [dict(kind="line", pts=[tuple(p) for p in f], color=col, width=1) for f in frames]
    for r in b["roads"].values():
        marks.append(dict(kind="points", pts=[(x, y, z) for x, y, z in r["knots"]], color=(0, 220, 255), r=3))
    NB.render(V.a, os.path.join(C.RENDERS, f"b4-{tag}-view.png"), x0=V.x0, z0=V.z0, yaw=135, pitch=28, scale=4.5,
              ylo=0, title=f"board 4, {tag}: the built half from the author's screenshot's side")
    NB.render(V.a, os.path.join(C.RENDERS, f"b4-{tag}-frames.png"), x0=V.x0, z0=V.z0, yaw=180 + 0.01, pitch=70,
              scale=4, ylo=0, marks=marks, title=f"board 4, {tag}: from above, the loft frames (yellow), the cliffs' "
                                                f"faces (red) and the road knots (cyan)")
    for nm, box, yaw, pitch in (("cliff", (0, 46, 105, 165), -35, 45), ("valley", (-30, 30, 60, 130), 135, 40)):
        NB.render(V.a, os.path.join(C.RENDERS, f"b4-{tag}-{nm}.png"), x0=V.x0, z0=V.z0, box=box, yaw=yaw,
                  pitch=pitch, scale=7, title=f"board 4, {tag}: {nm}, close")


def main():
    import sys
    variants = sys.argv[1:] or ["author", "even", "one-loft", "no-shoulder", "unlevelled", "lake-first"]
    allr = {}
    for v in variants:
        b = build(v)
        R = readings(b)
        txt = fmt(v, R, b["J"])
        say(txt)
        renders(b, v)
        allr[v] = {k: val for k, val in R.items() if k not in ("peaks",)}
        np.savez_compressed(os.path.join(os.environ.get("REF_SCRATCH", "/tmp"), f"b4-{v}.npz"), a=b["V"].a)
    with open(os.path.join(C.RENDERS, "b4-readings.txt"), "w") as fh:
        fh.write("\n\n".join(OUT) + "\n")
    with open(os.path.join(C.RENDERS, "b4.json"), "w") as fh:
        json.dump(allr, fh, indent=1, default=lambda o: o if not hasattr(o, "tolist") else o.tolist())


if __name__ == "__main__":
    main()
