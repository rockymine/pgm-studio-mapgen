"""Design 13: design 12's way of making a board, after the author's look at it.

    python design13.py                  # renders/design13/
    python design13.py <world-dir>      # and the world: one copy per step in one line

What changed from design 12:

- **Every flat area is seated:** the first pass's last 3 blocks before a flat area are graded to the rim's height (cut
  or filled), so no step is left between them. Design 12 left 17 steps of 2-4 along the monument's shelf, where the
  first pass rose 2-3 over the road and the shelf lay at the road's height.
- **A basin is a bowl:** four rings of points round its floor instead of one, and the land within 1.4 of its radius
  eased strongly, so its triangles do not show.
- **The road bends in more than one way,** as Alpine Mining II's does: a long gentle sweep, a tight bend, small wiggles,
  a long diagonal, an S toward the spawn.
- **The road's sides differ:** on the diagonal a stepped cliff against the road on the east (5 up within 3 blocks,
  about 18 long) with the west side shallow; on the wiggles the other way round.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

import design10 as D10
import design11 as D11
import design12 as D12
import design7 as D7
import night_read as RD

A = D11.A
X0, Z0, FLOOR = D11.X0, D11.Z0, D11.FLOOR
OUTDIR = os.path.join(D7.HERE, "..", "renders", "design13")

ROAD = [(4, 12, 0), (10, 12, 12), (14, 13, 26), (12, 14, 38), (4, 15, 46), (-6, 16, 48), (-12, 17, 54),
        (-10, 18, 61), (-4, 19, 66), (-8, 20, 73), (-4, 21, 81), (4, 22, 90), (12, 24, 100), (18, 26, 110),
        (20, 27, 118), (14, 28, 126), (6, 29, 130), (-2, 30, 136), (-6, 31, 144), (-2, 31, 150), (4, 32, 154)]
PLACES = {"middle": (0, 3, 12), "monument": (-8, 99, 23), "spawn": (6, 153, 32), "village": (17, 63, 19),
          "lookout": (-40, 140, 44)}
VILLAGE_PATH = [(-5, 19, 64), (2, 19, 63), (9, 19, 63)]

FLATS = [
    dict(name="spawn", cx=8, cz=153, turn=15, base=32, frames=[
        [(-6, -5, 0), (6, -5.5, 0)],
        [(-9, -1.5, 0), (1, -1, 0), (8, -2, 0)],
        [(-8, 2.5, 0), (0, 3, 1), (8, 2, 1)],
        [(-5, 6, 1), (5, 5.5, 1)]]),
    dict(name="monument", cx=-12, cz=99, turn=60, base=23, frames=[
        [(-6, -6, 0), (6, -6.5, 0)],
        [(-9, -2, 0), (0, -1, 0), (10, -2.5, 1)],
        [(-8, 2.5, 1), (-1, 3.5, 1), (9, 2, 1)],
        [(-5, 6.5, 2), (4, 6, 2)]]),
    dict(name="village", cx=19, cz=63, turn=-20, base=19, frames=[
        [(-7, -7, 0), (6, -7.5, 0)],
        [(-10, -2.5, 0), (1, -1.5, 0), (11, -3, 1)],
        [(-9, 2.5, 0), (-1, 3.5, 1), (10, 2, 1)],
        [(-6, 7.5, 1), (5, 7, 1)]]),
]

# the first pass: (road z, blocks out, height over the road's edge). A cliff is a short distance and a large rise.
BAND = {
    "east": [(0, 7, 1), (20, 8, 2), (40, 7, 2), (55, 9, 0), (72, 10, 0), (88, 7, 2),
             (98, 3, 4), (104, 3, 5), (112, 3.5, 5), (118, 5, 3),          # a cliff against the road, stepped out
             (126, 8, 2), (140, 7, 2), (154, 6, 1)],
    "west": [(0, 6, 0), (15, 8, -1), (30, 9, -2), (45, 7, -1),
             (54, 3, 3), (60, 3, 4), (66, 3.5, 4), (72, 5, 2),             # a cliff on the wiggles, the other side
             (88, 8, 1), (98, 11, 0), (112, 11, 0), (120, 9, 1),           # shallow opposite the east cliff
             (135, 7, 3), (154, 6, 2)],
}

CRESTS = [
    [(57, 8, 36), (46, 16, 33), (38, 22, 28)],
    [(56, 80, 44), (46, 84, 40), (38, 78, 34)],
    [(54, 172, 48), (44, 164, 44), (36, 167, 40)],
    [(-57, 60, 42), (-46, 64, 39), (-38, 58, 33)],
    [(-46, 64, 39), (-42, 80, 36)],
    [(-52, 172, 52), (-44, 158, 48), (-34, 146, 42)],
]
EDGE = {"east": [(0, 20), (40, 28), (90, 36), (120, 40), (159, 38)],
        "west": [(0, 16), (40, 22), (90, 34), (120, 40), (159, 46)],
        "back": [(-47, 46), (0, 42), (46, 38)]}
BASINS = [(-31, 30, 9, 13, 12), (34, 139, 22, 8, None)]     # the pit kept clear of the east cliff


def basin_points():
    """A bowl with a wandering rim: the floor, and rings at a quarter, a half, three quarters and the whole radius,
    rising toward the rim; the bowl stretched one way and turned, and each ring point's distance varied round it, so
    neither the bowl nor its water is a regular shape."""
    pts = []
    for j, (x, z, bed, r, _w) in enumerate(BASINS):
        stretch, turn = (1.35, 30 + 50 * j)
        ph = [1.3 + j, 2.9 + 2 * j, 0.7 + 3 * j]
        pts.append((x, z, bed))
        for frac, rise, n in ((0.25, 0.3, 7), (0.5, 1.0, 11), (0.75, 2.2, 14), (1.0, 4.0, 18)):
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False) + 0.4 * frac:
                wob = 1 + 0.18 * math.sin(2 * a + ph[0]) + 0.12 * math.sin(3 * a + ph[1]) + 0.07 * math.sin(5 * a + ph[2])
                u, v = frac * r * wob * stretch * math.cos(a), frac * r * wob * math.sin(a) / stretch ** 0.5
                t = math.radians(turn)
                pts.append((x + u * math.cos(t) - v * math.sin(t), z + u * math.sin(t) + v * math.cos(t), bed + rise))
    return np.array(pts, float)


def seat(V, flat_m, reach=3):
    """The first pass's last `reach` blocks before a flat area graded to the rim's height, cut or filled."""
    h = V.top().astype(int)
    road = RD.road_cols(V)
    d, idx = ndi.distance_transform_edt(~flat_m, return_indices=True)
    n = 0
    for i, k in zip(*np.nonzero((d > 0) & (d <= reach) & ~road & ~flat_m & (h > FLOOR))):
        rim = h[idx[0][i, k], idx[1][i, k]]
        w = (d[i, k] - 0.5) / reach
        y = int(round(rim * (1 - w) + h[i, k] * w))
        if y > h[i, k]:
            V.a[i, h[i, k] + 1:y + 1, k] = A.TERRAIN
        elif y < h[i, k]:
            V.a[i, y + 1:, k] = A.AIR
        n += int(y != h[i, k])
    return n


def bowl(V, laid):
    """The land within 1.4 basin radii eased strongly (cut or filled), only where nothing was laid before the mesh."""
    h = V.top().astype(float)
    sm = ndi.gaussian_filter(h, 2.2)
    X, Z = np.meshgrid(np.arange(V.nx) + X0, np.arange(V.nz) + Z0, indexing="ij")
    n = 0
    for x, z, _bed, r, _w in BASINS:
        dd = np.hypot(X - x, Z - z)
        w = np.clip(1.4 - dd / r, 0, 1) * 0.9
        for i, k in zip(*np.nonzero((w > 0) & ~laid)):
            y = int(round(h[i, k] * (1 - w[i, k]) + sm[i, k] * w[i, k]))
            hy = int(h[i, k])
            if y > hy:
                V.a[i, hy + 1:y + 1, k] = A.TERRAIN
            elif y < hy:
                V.a[i, y + 1:, k] = A.AIR
            n += int(y != hy)
    return n


MIDDLE = None                   # the middle section: dict(y=road height, rows=[[(u, v, dh), ...], ...]) or None


def rot(x, z):
    """The other half's point for a click (x, z): turned 180 degrees round the map's centre, the corner where blocks
    -1 and 0 meet on both axes, so block x becomes block -1 - x."""
    return -1.0 - x, -1.0 - z


def middle_plan(road):
    """The road through the centre, and the middle section's frames, both symmetric under the turn.

    The road: the half's knots, its first at the centre (-0.5, y, -0.5), with the turned knots ahead of it, so the road
    runs straight on through the centre into the other half. The middle section: rows of (u across the road, v along
    it, height over y) for v >= 0, its first row at v = 0 symmetric in itself; each row of v > 0 is also laid turned,
    so the loft from the first frame to the last is the same surface turned."""
    c = np.array([-0.5, -0.5])
    knots = [(-0.5, float(road[0][1]), -0.5)] + [tuple(map(float, k)) for k in road[1:]]
    full = []
    for x, y, z in reversed(knots[1:]):
        rx, rz = rot(x, z)
        full.append((rx, y, rz))
    full += knots
    d = np.array([knots[1][0], knots[1][2]]) - c
    d /= np.linalg.norm(d)
    n = np.array([d[1], -d[0]])
    y0 = MIDDLE["y"]

    def world(row):
        out = []
        for u, v, dh in row:
            p = c + u * n + v * d
            out.append((p[0], y0 + dh, p[1]))
        return out
    rows = MIDDLE["rows"]
    first = rows[0]
    assert all(abs(v) < 1e-9 for _u, v, _dh in first), "the middle's first row lies on v = 0"
    assert sorted((round(-u, 6), dh) for u, _v, dh in first) == sorted((round(u, 6), dh) for u, _v, dh in first), \
        "the middle's first row must be symmetric in itself"
    half = [world(r) for r in rows]
    turned = []
    for r in reversed(half[1:]):
        row = []
        for x, y, z in reversed(r):
            rx, rz = rot(x, z)
            row.append((rx, y, rz))
        turned.append(row)
    return full, turned + half


def seam_check(a):
    """The seam's row against its own turned copy: across the seam, block (x, 0) meets the other half's block
    (x, -1), which is this half's block (-1 - x, 0)."""
    V = A.Volume(x0=X0, z0=Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
    h = V.top().astype(int)[:, 0]
    d = np.abs(h - h[::-1])
    road = (a == A.PATH).any(axis=1)[:, 0]
    across = road[::-1]                                      # the other half's road in row -1
    return dict(steps1=int((d >= 1).sum()) // 2, steps2=int((d >= 2).sum()) // 2, worst=int(d.max()),
                road_matches=f"{int((road & across).sum())} of {int(road.sum())} columns go on across")


PAINTED = []
AFTER_BUILD = []                # functions(shots), run after the land and before the water (the caves are carved here)                    # paths other than the main one: painted onto the finished terrain, never laid


def paint(V, stage, knots, radius=1.5):
    """A path painted onto the surface as the author sprays one: the top block of every column within `radius` of a
    line through the knots takes the painted path's stage. Heights do not change; water and the main path stay."""
    import night_board as B_
    c = B_.curve(np.array(knots, float))
    h = V.top()
    sid = D11.STAGE_ID["painted path"]
    done = set()
    for x, _y, z in c:
        for i in range(int(x - radius) - 1, int(x + radius) + 2):
            for k in range(int(z - radius) - 1, int(z + radius) + 2):
                ii, kk = i - X0, k - Z0
                if (ii, kk) in done or not (0 <= ii < V.nx and 0 <= kk < V.nz):
                    continue
                if (i + 0.5 - x) ** 2 + (k + 0.5 - z) ** 2 > radius ** 2:
                    continue
                y = h[ii, kk]
                if V.a[ii, y, kk] in (A.WATER, A.PATH, A.STONE):   # water, the road and rocks keep theirs
                    continue
                stage[ii, y, kk] = sid
                done.add((ii, kk))
    ys = [int(h[int(round(x)) - X0, int(round(z)) - Z0]) for x, _y, z in c
          if 0 <= int(round(x)) - X0 < V.nx and 0 <= int(round(z)) - Z0 < V.nz]
    steps = [abs(q - p) for p, q in zip(ys, ys[1:]) if q != p]
    print(f"  painted path from {tuple(knots[0][::2])} to {tuple(knots[-1][::2])}: {len(done)} columns, "
          f"height {min(ys)}..{max(ys)}, biggest step {max(steps, default=0)}")
    return len(done)


def main():
    D12.BASINS = BASINS
    D12.basin_points = basin_points
    D11.ROAD, D11.PLACES, D11.CRESTS, D11.EDGE = ROAD, PLACES, CRESTS, EDGE
    D11.OUTDIR = OUTDIR
    D10.VILLAGE_PATH, D10.BAND = VILLAGE_PATH, BAND
    flats_ = [dict(F) for F in FLATS]
    if MIDDLE:
        assert D11.X1 == -1 - X0, "the board's x must run symmetric round the centre"
        D11.SEAM = True
        D11.ROAD, mfr = middle_plan(ROAD)
        flats_ = [dict(name="middle", fr=mfr)] + flats_
    D11.flats = lambda: [dict(F) for F in flats_]
    D11.mesh_points = D12.mesh_points
    if MIDDLE:
        _mp = D12.mesh_points

        def mesh_points(V, laid, step=3):                    # the mesh sees the other half: every point turned too
            P = _mp(V, laid, step)
            P = P[P[:, 1] >= 0]
            Q = np.column_stack([-1 - (P[:, 0] + X0) - X0, -1 - (P[:, 1] + Z0) - Z0, P[:, 2]])
            return np.vstack([P, Q])
        D11.mesh_points = mesh_points
    _small = D10.small_lofts

    def small_lofts(bd, frames, name, skip, size=7):      # the first pass, then its seat round the flat areas
        n = _small(bd, frames, name, skip, size)
        if "first pass" in name and name.endswith("west"):
            flat_m = np.zeros((bd.V.nx, bd.V.nz), bool)
            g = (bd.V.a != 0)
            sid = D11.STAGE_ID["flat"]
            top = bd.V.top()
            st = bd.stage[np.arange(bd.V.nx)[:, None], top, np.arange(bd.V.nz)[None, :]]
            flat_m = st == sid
            bd.step("the first pass, seated round the flat areas", lambda: seat(bd.V, flat_m))
        return n
    D10.small_lofts = small_lofts
    _fill = D11.mesh_fill

    def mesh_fill(bd, P, laid):
        _fill(bd, P, laid)
        bd.step("the mesh, eased round the basins", lambda: bowl(bd.V, laid))
    D11.mesh_fill = mesh_fill
    _blocks = D11.blocks_of

    def blocks_of(a, stage):
        ids, dat = _blocks(a, stage)
        ids[a == A.WATER] = 9
        return ids, dat
    D11.blocks_of = blocks_of
    shots, passes, masks = D11.build()
    for f in AFTER_BUILD:
        f(shots)
    name, a, _m, stage = shots[-1]
    V = A.Volume(x0=X0, z0=Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
    nw = D12.water(V, stage)
    shots.append(("8 water in the lake", V.a.copy(), [], stage.copy()))
    if PAINTED:
        stage = stage.copy()
        npaint = sum(paint(V, stage, k) for k in PAINTED)
        shots.append(("8b paths painted on", V.a.copy(), [], stage.copy()))
        print(f"painted path columns: {npaint}")
    for nm in ("monument", "spawn"):
        x, z, _ = PLACES[nm]
        i, k = x - X0, z - Z0
        g = (V.a[i, :, k] != 0) & (V.a[i, :, k] != A.WATER)
        y = int(np.max(np.nonzero(g)[0]))
        if nm == "monument":
            V.a[i, y + 4:y + 7, k] = A.MONUMENT
        else:
            V.a[i - 2:i + 3, y, k - 2:k + 3] = A.SPAWN
    shots.append(("9 markers", V.a.copy(), [], stage.copy()))
    import textured as TX
    os.makedirs(OUTDIR, exist_ok=True)
    for nm, aa, marks, st in shots:
        n = nm.split()[0]
        D11.top_map(aa, os.path.join(OUTDIR, f"{n}-map.png"), nm, marks)
        ids, dat = blocks_of(aa, st)
        TX.shoot_blocks(ids, dat, X0, Z0, os.path.join(OUTDIR, "textured"), n)
    hh = A.Volume(x0=X0, z0=Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=shots[-1][1].copy()).top().astype(int)
    road = (shots[-1][1] == A.PATH).any(axis=1)
    st2 = sum(int(((np.abs(p - q) >= 2) & ~rp & ~rq).sum()) for p, q, rp, rq in
              ((hh[1:], hh[:-1], road[1:], road[:-1]), (hh[:, 1:], hh[:, :-1], road[:, 1:], road[:, :-1])))
    print(f"steps of 2+ {st2}, steps of 4+ {D11.cliffs(V, road)}, slim strips {D11.slivers(V, shots[-1][3])}, water {nw}")
    if MIDDLE:
        sc = seam_check(shots[-1][1])
        print(f"the seam: {sc['steps1']} places differ from their turned copy by 1+, {sc['steps2']} by 2+, worst "
              f"{sc['worst']}; the road: {sc['road_matches']}")
        a_, st_ = shots[-1][1], shots[-1][3]
        whole = np.concatenate([a_[::-1, :, ::-1], a_], axis=2)
        wst = np.concatenate([st_[::-1, :, ::-1], st_], axis=2)
        ids, dat = blocks_of(whole, wst)
        TX.shoot_blocks(ids, dat, X0, Z0 - a_.shape[2], os.path.join(OUTDIR, "textured"), "10-whole")
    import night_common as NC
    import night_board as B
    c = B.curve(np.array(ROAD))
    c = c[c[:, 2] >= 0]
    m = NC.measures(c[:, [0, 2]])
    print(f"the road: turn per 10 blocks median {m['turn10_median']:.1f} (p75 {m['turn10_p75']:.1f}, p90 "
          f"{m['turn10_p90']:.1f}), changes side {m['inflections_per100']:.1f} per 100; Alpine Mining II 24.4 (p75 39.2), 2.5")
    if len(sys.argv) > 1:
        D11.to_world(shots, sys.argv[1])


if __name__ == "__main__":
    main()
