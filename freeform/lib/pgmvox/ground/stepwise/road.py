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


def lay_road_turned(V, r, sym=None):
    """The path on a symmetric board: laid over the whole board and joined with every image of itself, so a path
    that meets a seam is the same seen from either side whatever the brush's rounding; then its bed. `sym` is the
    board's symmetry (`sym.Sym`); left out, the half turn."""
    sym = sym or _half(V)
    nx, nz = sym.shape()
    W = A.Volume(x0=sym.wx0, z0=sym.wz0, nx=nx, nz=nz, ny=V.ny)
    A.road(W, r["knots"], A.PATH, width=r["width"], height=ROAD_THICK, down=False)
    p = W.a == A.PATH
    q = p
    for _ in range(sym.order - 1):
        q = sym.image(q)
        p = p | q
    p = sym.drawn_slice(p, V.x0, V.z0, V.nx, V.nz)
    V.a[p] = A.PATH
    return _bed(V)


def _half(V):
    from .sym import Sym
    return Sym("half", dict(x=[V.x0, V.x0 + V.nx - 1], z=[V.z0, V.z0 + V.nz - 1]))


def rot(x, z, op="half"):
    """The other half's point for a click (x, z): its image under the board's operation (`Symmetry.point`); under
    the half turn round the corner where blocks -1 and 0 meet, block x becomes block -1 - x."""
    from pgmvox.plan.raster import Symmetry
    return Symmetry(op).point(x, z)


def middle_plan(road, middle, sym=None):
    """The path through the centre, and the middle section's frames, both symmetric under the board's operation.

    The path: the half's knots, its first on the seam ((-0.5, y, -0.5) under a turn; (x, y, -0.5) at the first knot's
    x under a mirror), with the knots' images ahead of it. The middle: rows of (u across the path, v along it,
    height over y) for v >= 0, the first row at v = 0; each row of v > 0 is also laid as its image, so the loft from
    the first frame to the last is the same surface turned. Under a turn the first row must be symmetric in itself
    and the rows run along the path's first leg; under a mirror they run square to the seam, which the mirror
    leaves in place. A quarter-turn board lays these frames and their quarter turn (`quarter_frames`)."""
    op = sym.op if sym else "half"
    mirror = op.startswith("mirror")
    cx = float(road[0][0]) if mirror else -0.5
    c = np.array([cx, -0.5])
    knots = [(cx, float(road[0][1]), -0.5)] + [tuple(map(float, k)) for k in road[1:]]
    full = []
    for x, y, z in reversed(knots[1:]):
        rx, rz = rot(x, z, op)
        full.append((rx, y, rz))
    full += knots
    if mirror:
        d = np.array([0.0, 1.0])
    else:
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
    if not mirror:
        assert sorted((round(-u, 6), dh) for u, _v, dh in first) == sorted((round(u, 6), dh) for u, _v, dh in first), \
            "the middle's first row must be symmetric in itself"
    half = [world(r) for r in rows]
    turned = []
    for r in reversed(half[1:]):
        row = []
        for x, y, z in reversed(r):
            rx, rz = rot(x, z, op)
            row.append((rx, y, rz))
        turned.append(row)
    return full, turned + half


def quarter_frames(frames):
    """A quarter-turn board's middle: the half-turn middle's frames turned a quarter (`Symmetry("cw").point`)."""
    from pgmvox.plan.raster import Symmetry
    S = Symmetry("cw")
    out = []
    for fr in frames:
        row = []
        for x, y, z in fr:
            px, pz = S.point(x, z)
            row.append((px, y, pz))
        out.append(row)
    return out


def snap_to(knots, roads, sym=None):
    """A branch's knots with its first moved onto the nearest point of the centre lines of the roads before it (on
    the drawn side of every seam), so it leaves an earlier road exactly where it meets it."""
    best, at = None, None
    for r in roads:
        c = r["c"]
        if sym is not None:
            c = c[sym.drawn(c[:, 0], c[:, 2])]
        d = np.hypot(c[:, 0] - (knots[0][0] + 0.5), c[:, 2] - (knots[0][2] + 0.5))
        j = int(np.argmin(d))
        if best is None or d[j] < best:
            best, at = d[j], c[j]
    first = (float(at[0]) - 0.5, float(np.floor(at[1])), float(at[2]) - 0.5)   # curve points sit at block centres
    return [first] + [tuple(map(float, k)) for k in knots[1:]]
