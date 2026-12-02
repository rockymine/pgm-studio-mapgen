"""Design 3: a road that curves the way Alpine Mining II's does, terrain lofted on both sides of it, and the second way
of using the loft the author describes: frames running along the road rather than across it.

    python night_design3.py       # night/renders/design3-*.png, design3-readings.txt

Across (the way every board here has been lofted): each frame starts at the road's edge and runs out to the board's
edge, one every 4 +- 1 blocks along the road. Along: the first frame is the road's edge itself, clicked every 4 +- 1
blocks over its whole length; the second runs beside it a little way out; the third further, the last on the board's
edge. Where the second frame stays close to the road and well above it, a cliff runs along the road; at a turn it
moves in deep and low, and the land between is a bay.

Both on the same road, the same board and the same heights at the board's edges (the edges carry the peaks, cut off
the way Alpine Mining II's are). A spawn pad at the road's low end and a monument at its high end, as placeholders.
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_amii_tin as TN
import night_blocks as NB
import night_board as B
import night_board4 as B4
import night_board5 as B5
import night_common as C
import night_design2 as D2
import night_edge_band as EB
import night_loft_design as D
import night_read as RD

A = C.A
X0, X1, Z0, Z1 = -47, 46, 0, 159
OUT = []
ROAD = [(2, 12, 0), (18, 13, 16), (21, 14, 34), (-4, 15, 50), (-20, 16, 68), (-12, 17, 86), (16, 18, 102),
        (22, 19, 120), (4, 20, 138), (-6, 21, 159)]
SPAWN = (2, 4)            # x, z: beside the road's low end
MONUMENT = (-12, 150)


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def setup():
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=90)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    road = dict(knots=np.array(ROAD), width=5, c=B.curve(np.array(ROAD)), name="road")
    B4.lay_road(V, J, "road", road)
    return V, J, road


def edge_heights(rng):
    """The heights on the two board edges along z: a wander between 28 and 44 with two peaks on each edge, 8-12 above
    it, placed apart from each other's and from the other edge's."""
    out = {}
    for side, peaks in (("east", [(30, 10), (112, 12)]), ("west", [(74, 11), (146, 8)])):
        w = D2.wander(rng, 0, 160, 28, 38)
        out[side] = lambda z, w=w, peaks=peaks: w(z) + sum(p * math.exp(-((z - c) / 11.0) ** 2) for c, p in peaks)
    return out


def side_line(road, side):
    E = B5.edge_line(road, side)
    nrm = (E["sh"] - E["e"]) / np.linalg.norm(E["sh"] - E["e"], axis=1, keepdims=True)
    return E, nrm


def across_frames(road, side, edge_y, rng):
    """Frames from the road's edge out to the board's edge, square to the board's edge, every 3-6 blocks: the road
    edge, a shoulder, 3-6 clicks rising at their own rate, the board edge."""
    E, _n = side_line(road, side)
    bx = X1 if side == "east" else X0
    frames = []
    for st in B5.stations(E["s"][0], E["s"][-1], rng):
        i = B5.at(E, st)
        p, y, sh = E["e"][i], E["y"][i], E["sh"][i]
        z = p[1]
        ey = edge_y(z)
        rise = rng.uniform(0.6, 1.5)
        pts = [(p[0], y, z), (sh[0], y, sh[1])]
        for q in np.sort(rng.uniform(0.1, 0.92, int(rng.integers(3, 7)))):
            x = sh[0] + (bx - sh[0]) * q
            pts.append((x, round(y + (ey - y) * q ** rise + rng.integers(-1, 2)), z + rng.uniform(-1, 1)))
        pts.append((bx, round(ey), z))
        frames.append(np.array(pts, float))
    return frames


def turns(road, side):
    """Where the road turns away from this side: the apexes of its bends whose outside is on this side (s along the
    edge line). There the land beside the road opens out."""
    c = road["c"]
    x = c[:, 0]
    want = 1 if side == "east" else -1
    E, _n = side_line(road, side)
    out = []
    for j in range(1, len(x) - 1):
        if (x[j] - x[j - 1]) * (x[j + 1] - x[j]) < 0 and (x[j] - x[j - 1]) * want < 0:
            # an x-minimum for the east side (the road bends away west), an x-maximum for the west
            k = int(np.argmin(np.hypot(E["e"][:, 0] - x[j], E["e"][:, 1] - c[j, 2])))
            out.append(E["s"][k])
    return out


def smooth_line(P, r=3):
    if len(P) < 2 * r + 1:
        return P
    Q = P.copy()
    for j in (0, 2):
        Q[r:-r, j] = np.convolve(P[:, j], np.ones(2 * r + 1) / (2 * r + 1), mode="valid")
    return Q


def along_frames(road, side, edge_y, rng, bay_depth=(12, 17), cliff=(5, 7), deep=None):
    """The road's edge as the first frame, clicked every 4 +- 1 blocks over its whole length; a second frame beside
    it, 2-3 blocks out and 5-7 above the road (a cliff along the road), moving in 12-17 blocks and only 1-2 above the
    road at each turn whose outside is this side (a bay); a third 6-10 blocks beyond the second at the cliff's top,
    held near one height (a flatter top); the last on the board's edge at the edge's heights. Where the board's edge
    is near, the second frame keeps within 0.4 of the room and the third within 0.75, so neither runs along the
    edge."""
    E, nrm = side_line(road, side)
    bx = X1 if side == "east" else X0
    s_all = E["s"]
    sts = np.array(B5.stations(s_all[0], s_all[-1], rng, step=(3.0, 5.0)))
    idx = np.array([B5.at(E, s) for s in sts])
    tp = turns(road, side) if deep is None else deep
    w = np.zeros(len(sts))
    for t in tp:
        w = np.maximum(w, np.exp(-((sts - t) / 13.0) ** 2))      # 1 at a turn's apex, gone 25 blocks either side
    depth = rng.uniform(*bay_depth, len(tp)) if tp else []
    dbay = np.zeros(len(sts))
    for t, dd in zip(tp, depth):
        dbay = np.maximum(dbay, dd * np.exp(-((sts - t) / 13.0) ** 2))
    d1 = 2.0 + rng.uniform(0, 1, len(sts)) + dbay
    lift = D2.wander(rng, 0, s_all[-1], *cliff)
    top = D2.wander(rng, 0, s_all[-1], 8, 13)
    f0, f1, f2, f3 = [], [], [], []
    for j, (s, i) in enumerate(zip(sts, idx)):
        e, n, y = E["e"][i], nrm[i], E["y"][i]
        z = e[1]
        f0.append((e[0], y, e[1]))
        room = abs(bx - e[0]) / max(abs(n[0]), 0.2)               # how far the board's edge is along the normal
        d1[j] = min(d1[j], 0.4 * room)
        p1 = e + n * d1[j]
        h1 = y + lift(s) * (1 - w[j]) + rng.uniform(1, 2) * w[j] + rng.integers(-1, 2) * 0.5
        f1.append((p1[0], round(h1), p1[1]))
        p2 = e + n * min(d1[j] + rng.uniform(6, 10), 0.4 * room + (0.75 - 0.4) * room * rng.uniform(0.7, 1.0))
        h2 = y + top(s) * (1 - 0.5 * w[j]) + rng.uniform(-0.6, 0.6)
        f2.append((p2[0], round(h2), p2[1]))
        f3.append((bx, round(edge_y(z)), z))
    out = []
    for f in (f0, f1, f2, f3):
        P = np.array(f, float)
        if f is not f0:
            P = smooth_line(P, 2 if f is f1 else 3)
            P[:, 0] = np.clip(P[:, 0], X0, X1) if f is f3 else np.clip(P[:, 0], X0 + 2, X1 - 2)
            P[:, 2] = np.clip(P[:, 2], Z0, Z1)
        out.append(P)
    return out


def pad(V, J, x, z, r, mat=None, name="spawn"):
    """Level a square pad of radius r at the median height of the ground under it (cut above, fill below)."""
    def go():
        h = V.top()
        i0, i1 = x - r - V.x0, x + r - V.x0 + 1
        k0, k1 = z - r - V.z0, z + r - V.z0 + 1
        y = int(np.median(h[i0:i1, k0:k1]))
        for i in range(i0, i1):
            for k in range(k0, k1):
                if (V.a[i, :, k] == A.PATH).any():
                    continue
                V.a[i, y + 1:, k] = A.AIR
                V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
        if mat is not None:
            ii, kk = x - V.x0, z - V.z0
            V.a[ii - 1:ii + 2, y + 1:y + 4, kk - 1:kk + 2] = mat
        return y
    return J.step(f"level the {name} pad at ({x}, {z})", go, intent="markers")


def cliff_along(V, road_m, side_mask, reach=4, rise=4):
    """The share of the road's edge on one side where the ground within `reach` blocks stands `rise` or more above
    the road: a cliff along the road."""
    h = V.top()
    edge = ndi.binary_dilation(road_m, iterations=1) & ~road_m & side_mask
    near = ndi.maximum_filter(np.where(road_m, -1, h), size=2 * reach + 1)
    rt = ndi.maximum_filter(np.where(road_m, h, -1), size=3)
    return float(np.mean((near - rt)[edge] >= rise) * 100)


def build(method, seed=5):
    rng = np.random.default_rng(seed)
    V, J, road = setup()
    ey = edge_heights(np.random.default_rng(9))
    marks = []
    for side, col in (("east", D.COLOURS[0]), ("west", D.COLOURS[2])):
        if method == "across":
            fr = across_frames(road, side, ey[side], rng)
            D.loft(V, J, f"loft the {side} side across the road ({len(fr)} frames)", fr)
        else:
            fr = along_frames(road, side, ey[side], rng)
            D.loft(V, J, f"loft the {side} side along the road (4 frames of {len(fr[0])} clicks)", fr)
        marks.append((fr, col))
    pad(V, J, *SPAWN, 4, None, "spawn")
    pad(V, J, *MONUMENT, 3, A.MONUMENT, "monument")
    return V, J, road, marks


def read(V, J, tag, why):
    D.OUT = OUT
    D.read(V, J, f"design3-{tag}", why)
    h = V.top()
    road_m = RD.road_cols(V)
    keep = ~road_m.copy()
    keep[:3, :] = keep[-3:, :] = False; keep[:, :3] = keep[:, -3:] = False
    lines, brk = RD.creases(h, keep)
    tot = sum(l[4] for l in lines)
    say(f"   straight creases of 15+: {len(lines)}, {tot:.0f} blocks ({tot / keep.sum() * 1000:.1f} per 1000 columns); "
        f"longest " + ", ".join(f"({a + V.x0},{b})->({c + V.x0},{d}) {L:.0f}" for a, b, c, d, L in
                                 sorted(lines, key=lambda l: -l[4])[:3]))
    coh, ang = TN.shards(h, keep)
    say(f"   relief coherence {coh:.2f} at {ang:+.0f} degrees (Alpine Mining II 0.17; 1 is all one way: streaks)")
    for sd, nm in (("x1", "east"), ("x0", "west")):
        say(f"   {nm} edge band: " + EB.fmt(EB.edge_band(h, sd)))
    X, Z = V.grids()
    cx = np.interp(Z[0], [k[2] for k in ROAD], [k[0] for k in ROAD])
    east = X >= cx[None, :]
    say(f"   road edge with a cliff (4+ above the road within 4 blocks): east {cliff_along(V, road_m, east):.0f}%, "
        f"west {cliff_along(V, road_m, ~east):.0f}%")


def main():
    say("== design 3: a road curving like Alpine Mining II's, both sides lofted, across against along")
    for method, why in (("across", "frames across the road, road edge to board edge, every 3-6 blocks"),
                        ("along", "four frames along the road: its edge, a cliff or a bay beside it, the cliff's top, "
                                  "the board's edge")):
        V, J, road, marks = build(method)
        read(V, J, method, why)
        D.pictures(V, f"3-{method}", marks, corner="se")
        NB.studio_iso(V.a, os.path.join(C.RENDERS, f"design3-{method}-ne.png"), x0=V.x0, z0=V.z0, corner="ne",
                      scale=4, title=f"design 3, {method}, from the north-east")
        NB.studio_iso(V.a, os.path.join(C.RENDERS, f"design3-{method}-close.png"), x0=V.x0, z0=V.z0,
                      box=(-40, 40, 40, 130), corner="sw", scale=5,
                      title=f"design 3, {method}, close: the middle bends, from the south-west")
    with open(os.path.join(C.RENDERS, "design3-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
