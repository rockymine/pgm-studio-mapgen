"""Design 12, "Lakeside": a different board made with design 11's steps as they stand, plus basins.

    python design12.py                  # renders/design12/ (height-line maps with clicks, and textured views)
    python design12.py <world-dir>      # and the world: one copy per step in one line

Nothing in design 11's rules changes; this file only gives them a different board:

- the road from the middle swings out to the west, crosses to the east on the climb, swings back west past the
  monument, and ends east on the spawn's shelf at the back
- flat areas: the spawn at the back-east (the road runs onto it), the monument just west of the road, a village east of
  the road on the climb with a short path level onto it
- **basins, new:** a lake in the low ground west of the road by the middle (its bed 3 below the middle, water to the
  middle's level) and a dry pit east of the road behind the monument. In the mesh a basin is a low point and a ring
  round it, so the land is pulled down to it as it is pulled up to a crest; water fills only the hollow that lies
  below the lake's level and is closed round
- mountains as crest lines from past the edges, clear of the basins, the flat areas and the road
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

import design10 as D10
import design11 as D11
import design7 as D7
import night_read as RD

A = D11.A
X0, Z0, FLOOR = D11.X0, D11.Z0, D11.FLOOR
OUTDIR = os.path.join(D7.HERE, "..", "renders", "design12")
D11.OUTDIR = OUTDIR

ROAD = [(6, 12, 0), (-2, 12, 10), (-12, 13, 21), (-17, 14, 33), (-13, 15, 45), (-3, 17, 53), (9, 19, 61),
        (17, 21, 71), (18, 22, 83), (10, 23, 92), (-2, 24, 100), (-10, 26, 110), (-12, 28, 122), (-6, 30, 132),
        (4, 31, 140), (10, 32, 147), (14, 32, 152)]
PLACES = {"middle": (0, 3, 12), "monument": (-17, 101, 24), "spawn": (16, 152, 32), "village": (31, 64, 21),
          "lookout": (-40, 140, 44)}
VILLAGE_PATH = [(17, 21, 66), (22, 21, 64), (27, 21, 65)]

FLATS = [
    dict(name="spawn", cx=18, cz=152, turn=-20, base=32, frames=[
        [(-6, -5, 0), (6, -5.5, 0)],
        [(-9, -1.5, 0), (1, -1, 0), (8, -2, 0)],
        [(-8, 2.5, 0), (0, 3, 1), (8, 2, 1)],
        [(-5, 6, 1), (5, 5.5, 1)]]),
    dict(name="monument", cx=-21, cz=100, turn=70, base=24, frames=[
        [(-6, -6, 0), (6, -6.5, 0)],
        [(-9, -2, 0), (0, -1, 0), (10, -2.5, 1)],
        [(-8, 2.5, 1), (-1, 3.5, 1), (9, 2, 1)],
        [(-5, 6.5, 2), (4, 6, 2)]]),
    dict(name="village", cx=34, cz=64, turn=25, base=21, frames=[
        [(-7, -7, 0), (6, -7.5, 0)],
        [(-10, -2.5, 0), (1, -1.5, 0), (11, -3, 1)],
        [(-9, 2.5, 0), (-1, 3.5, 1), (10, 2, 1)],
        [(-6, 7.5, 1), (5, 7, 1)]]),
]

# the first pass beside the road, keyed by the road's z: (z, blocks out, height above the road's edge)
BAND = {
    "east": [(0, 7, 1), (20, 8, 2), (40, 6, 3), (55, 5, 3), (70, 7, 1), (85, 8, 2), (100, 9, 3), (115, 8, 4),
             (130, 7, 3), (148, 6, 1)],
    "west": [(0, 6, 0), (15, 8, -1), (30, 9, -2), (45, 7, -1), (60, 6, 2), (75, 7, 3), (90, 6, 1), (105, 5, 2),
             (120, 7, 4), (135, 8, 3), (148, 6, 2)],
}

CRESTS = [
    [(57, 10, 36), (46, 20, 33), (36, 28, 27)],                                 # east, by the middle
    [(56, 96, 44), (46, 100, 41), (38, 92, 35)],                                # east, between village and pit
    [(54, 172, 48), (44, 164, 44), (36, 166, 40)],                              # the back-east corner, past the spawn
    [(-57, 66, 42), (-46, 70, 39), (-37, 64, 33)],                              # west, above the lake
    [(-46, 70, 39), (-44, 82, 36)],                                             # its spur toward the monument
    [(-52, 172, 52), (-44, 158, 48), (-36, 148, 42), (-30, 138, 37)],           # the back-west corner
]
EDGE = {"east": [(0, 20), (40, 28), (90, 36), (120, 40), (159, 38)],
        "west": [(0, 16), (40, 22), (90, 34), (120, 40), (159, 46)],
        "back": [(-47, 46), (0, 42), (46, 38)]}

# basins: (x, z, the bed's height, radius, water level or None)
BASINS = [(-33, 34, 9, 13, 12), (31, 118, 19, 9, None)]


def basin_points():
    pts = []
    for x, z, bed, r, _w in BASINS:
        pts.append((x, z, bed))
        for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            pts.append((x + 0.55 * r * math.cos(a), z + 0.55 * r * math.sin(a), bed + 1))
    return np.array(pts, float)


_mesh_points = D11.mesh_points


def mesh_points(V, laid, step=3):
    P = _mesh_points(V, laid, step)
    B = basin_points()
    B = np.column_stack([B[:, 0] - X0, B[:, 1] - Z0, B[:, 2]])
    near = []
    for j, (x, z, _y) in enumerate(P):                       # the basin's ring takes over from points inside it
        inside = any(math.hypot(x - (bx - X0), z - (bz - Z0)) < 0.8 * r for bx, bz, _b, r, _w in BASINS)
        near.append(not inside)
    return np.vstack([P[np.array(near)], B])


def water(V, stage):
    """Each lake: water from the bed up to its level, only over the hollow closed round below that level."""
    h = V.top()
    n = 0
    for x, z, _bed, r, level in BASINS:
        if level is None:
            continue
        low = h < level
        lab, _k = ndi.label(low)
        i0, k0 = x - X0, z - Z0
        sid = lab[i0, k0]
        if sid == 0:
            continue
        m = lab == sid
        X, Z = np.meshgrid(np.arange(V.nx), np.arange(V.nz), indexing="ij")
        if (m & (np.hypot(X - i0, Z - k0) > 2.2 * r)).any() or m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any():
            continue                                         # it would spill: no water
        for i, k in zip(*np.nonzero(m)):
            V.a[i, h[i, k] + 1:level + 1, k] = A.WATER
            n += 1
    return n


def main():
    D11.ROAD = ROAD
    D11.PLACES = PLACES
    D10.VILLAGE_PATH = VILLAGE_PATH
    D10.BAND = BAND
    D11.CRESTS = CRESTS
    D11.EDGE = EDGE
    D11.flats = lambda: [dict(F) for F in FLATS]
    D11.mesh_points = mesh_points
    _blocks = D11.blocks_of

    def blocks_of(a, stage):
        ids, dat = _blocks(a, stage)
        ids[a == A.WATER] = 9
        return ids, dat
    D11.blocks_of = blocks_of
    shots, passes, masks = D11.build()
    name, a, _m, stage = shots[-1]
    V = A.Volume(x0=X0, z0=Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
    nw = water(V, stage)
    shots.append(("8 water in the lake", V.a.copy(), [], stage.copy()))
    h = V.top()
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
    print(f"steps of 2+ {st2}, steps of 4+ {D11.cliffs(V, road)}, slim strips {D11.slivers(V, shots[-1][3])}, "
          f"water columns {nw}")
    for side, fr in passes.items():
        from collections import Counter
        print(side, len(fr), "frames:", dict(Counter(how for _, how in fr)))
    if len(sys.argv) > 1:
        D11.to_world(shots, sys.argv[1])


if __name__ == "__main__":
    main()
