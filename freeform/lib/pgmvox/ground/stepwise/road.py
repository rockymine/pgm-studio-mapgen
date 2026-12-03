"""Step 1, the main path: its centre line, its edges, laid alone or joined with its own turned copy, and the middle
section that makes the board's centre the same from either half."""
from __future__ import annotations

import numpy as np

from pgmvox.ground import arceon as A

ROAD_THICK = 2          # `//road <mat> <width> 2`: a ribbon two blocks thick


def curve(knots, step=0.25):
    """The path's centre line as Arceon draws it: (x, y, z) every ~step blocks (knots at block centres)."""
    k = np.asarray(knots, float) + np.array([0.5, 0.0, 0.5])
    sp = A.Spline(k)
    n = max(2, int(sp.length / step))
    return sp.point(np.linspace(0, len(k) - 1, n))


def road_of(knots, width):
    """The path as the steps read it: its knots, width and centre line."""
    return dict(knots=np.array(knots), width=width, c=curve(np.array(knots)), name="road")


def edge_line(road, side, shoulder=1.5):
    """The path's edge on one side, every half block: (x, z) at the path's height, its normal, and the shoulder."""
    c = road["c"]
    t = np.gradient(c[:, [0, 2]], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    want = 1 if side == "east" else -1
    nrm *= np.where(nrm[:, 0] * want >= 0, 1, -1)[:, None]
    half = road["width"] / 2 + 0.5
    e = c[:, [0, 2]] + nrm * half
    sh = e + nrm * shoulder
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))])
    y = np.floor(c[:, 1])
    return dict(e=e, sh=sh, y=y, s=s, n=nrm)


def at(line, s):
    """The index of the edge line's point at arc length s."""
    return int(np.clip(np.searchsorted(line["s"], s), 0, len(line["s"]) - 1))


def stations(s0, s1, rng, step=(3.0, 6.0)):
    """Arc lengths from s0 to s1, a random step apart."""
    out, p = [s0], s0
    while True:
        p += rng.uniform(*step)
        if p >= s1 - 1.5:
            break
        out.append(p)
    out.append(s1)
    return out


def road_cols(V):
    return (V.a == A.PATH).any(axis=1)


def _bed(V):
    """The ground under the ribbon filled down to what is there, so it stands on something."""
    road = (V.a == A.PATH).any(axis=1)
    n = 0
    for i, k in zip(*np.nonzero(road)):
        ys = np.flatnonzero(V.a[i, :, k] == A.PATH)
        g = V.ground_below(i + V.x0, int(ys.min()) - 1, k + V.z0)
        if g + 1 < ys.min():
            V.a[i, g + 1:ys.min(), k] = A.TERRAIN
            n += ys.min() - g - 1
    return n


def lay_road(V, r):
    """The path on a board without a middle: `//road` two blocks thick, then its bed."""
    A.road(V, r["knots"], A.PATH, width=r["width"], height=ROAD_THICK, down=False)
    return _bed(V)


def lay_road_turned(V, r):
    """The path on a board with a middle: laid over both halves and joined with its own turned copy, so the seam's
    path is the same seen from either half whatever the brush's rounding; then its bed."""
    W = A.Volume(x0=V.x0, z0=V.z0 - V.nz, nx=V.nx, nz=2 * V.nz, ny=V.ny)
    A.road(W, r["knots"], A.PATH, width=r["width"], height=ROAD_THICK, down=False)
    p = W.a == A.PATH
    p = (p | p[::-1, :, ::-1])[:, :, V.nz:]
    V.a[p] = A.PATH
    return _bed(V)


def rot(x, z):
    """The other half's point for a click (x, z): turned 180 degrees round the map's centre, the corner where blocks
    -1 and 0 meet on both axes, so block x becomes block -1 - x."""
    return -1.0 - x, -1.0 - z


def middle_plan(road, middle):
    """The path through the centre, and the middle section's frames, both symmetric under the turn.

    The path: the half's knots, its first at the centre (-0.5, y, -0.5), with the turned knots ahead of it. The
    middle: rows of (u across the path, v along it, height over y) for v >= 0, the first row at v = 0 symmetric in
    itself; each row of v > 0 is also laid turned, so the loft from the first frame to the last is the same surface
    turned."""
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
    y0 = middle["y"]

    def world(row):
        out = []
        for u, v, dh in row:
            p = c + u * n + v * d
            out.append((p[0], y0 + dh, p[1]))
        return out
    rows = middle["rows"]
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
