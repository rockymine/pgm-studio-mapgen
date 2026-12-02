"""Readbacks of a placeholder volume, for judging one step against the one before: what a loft, a road or a river
left that nobody asked for. Every function takes the volume (and the road's columns where it needs them) and
returns numbers with the coordinates of the worst cases, so a reading can be checked in the render.

    spikes(h)                 columns standing 2+ above all four neighbours, and pits 2+ below
    seams(V, road)            the height step from each road-edge column to the ground beside it
    overhangs(V, box)         solid blocks with air under them
    coverage(V, footprint)    columns inside a loft's footprint it left at the floor
    overshoot(h, frames, fp)  the loft's surface above its highest frame point / below its lowest, near each
    periodicity(h, road)      how strongly the ground beside a road repeats along it, and at what spacing
    waviness(h, mask)         the curvature of the ground at 1 and 4 blocks, and how much of it is single steps
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

import night_common as C

A = C.A


def heights(V):
    """Top of solid ground per column [x, z] (water not counted)."""
    return V.top()


def spikes(h, step=2, mask=None):
    p = np.pad(h, 1, mode="edge")
    nb = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
    up = h - nb.max(axis=0)
    dn = nb.min(axis=0) - h
    sp = up >= step
    pt = dn >= step
    if mask is not None:
        sp &= mask; pt &= mask
    return dict(spikes=int(sp.sum()), pits=int(pt.sum()), spike_cells=np.argwhere(sp), pit_cells=np.argwhere(pt),
                worst=int(max(up.max(), 0)))


def road_cols(V):
    return (V.a == A.PATH).any(axis=1)


def seams(V, road=None, beside=None):
    """For every road column at the road's edge (a non-road 4-neighbour on dry land), the neighbour's top minus the
    road's top. 0 is a flush join, -1/+1 a single step; -2 or less is a ditch or an embankment, +2 or more a wall.
    beside, an [x, z] mask, keeps only neighbours inside it (the side a loft filled)."""
    road = road_cols(V) if road is None else road
    h = V.top()
    mat, _ = V.top_material()
    d = []
    cells = []
    nx, nz = h.shape
    for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        src = road[max(0, -di):nx - max(0, di), max(0, -dk):nz - max(0, dk)]
        nbr_road = road[max(0, di):nx - max(0, -di) or None, max(0, dk):nz - max(0, -dk) or None]
        hs = h[max(0, -di):nx - max(0, di), max(0, -dk):nz - max(0, dk)]
        hn = h[max(0, di):nx - max(0, -di) or None, max(0, dk):nz - max(0, -dk) or None]
        mn = mat[max(0, di):nx - max(0, -di) or None, max(0, dk):nz - max(0, -dk) or None]
        m = src & ~nbr_road & (mn != A.WATER)
        if beside is not None:
            m &= beside[max(0, di):nx - max(0, -di) or None, max(0, dk):nz - max(0, -dk) or None]
        dd = (hn - hs)[m]
        d.append(dd)
        ii, kk = np.nonzero(m)
        cells.append(np.column_stack([ii + max(0, -di), kk + max(0, -dk), dd]))
    d = np.concatenate(d)
    cells = np.vstack(cells)
    if not len(d):
        return {}
    return dict(n=len(d), flush=float(np.mean(d == 0) * 100), step1=float(np.mean(np.abs(d) == 1) * 100),
                ditch=float(np.mean(d <= -2) * 100), wall=float(np.mean(d >= 2) * 100),
                median=float(np.median(d)), worst_ditch=int(d.min()), worst_wall=int(d.max()),
                ditch_cells=cells[cells[:, 2] <= -2][:, :2], wall_cells=cells[cells[:, 2] >= 2][:, :2])


def overhangs(V, ignore=None):
    """Solid blocks with air directly under them (and the columns they stand in)."""
    s = A.SOLID[V.a]
    below = np.zeros_like(s)
    below[:, 1:, :] = V.a[:, :-1, :] == A.AIR
    o = s & below
    o[:, 0, :] = False
    if ignore is not None:
        o &= ~ignore
    cols = o.any(axis=1)
    return dict(blocks=int(o.sum()), columns=int(cols.sum()), cells=np.argwhere(cols))


def coverage(V, footprint, floor=4):
    """Columns inside a footprint [x, z] whose top is still the floor."""
    h = V.top()
    left = footprint & (h <= floor)
    return dict(footprint=int(footprint.sum()), left=int(left.sum()), cells=np.argwhere(left))


def polygon_mask(shape, poly, x0, z0):
    """A footprint from a polygon of world (x, z) points."""
    from matplotlib.path import Path
    X, Z = np.meshgrid(np.arange(shape[0]) + x0 + 0.5, np.arange(shape[1]) + z0 + 0.5, indexing="ij")
    return Path(np.asarray(poly)[:, :2]).contains_points(np.column_stack([X.ravel(), Z.ravel()])).reshape(shape)


def overshoot(V, frames, footprint, radius=6):
    """Where the lofted top rises above every frame point within `radius` (in x, z) of the column, or falls below
    every one: blocks of overshoot, the columns, the worst."""
    from scipy.spatial import cKDTree
    pts = np.vstack([np.asarray(f, float) for f in frames])
    tree = cKDTree(pts[:, [0, 2]])
    h = V.top()
    ii, kk = np.nonzero(footprint)
    xs, zs = ii + V.x0 + 0.5, kk + V.z0 + 0.5
    near = tree.query_ball_point(np.column_stack([xs, zs]), radius)
    over, under = [], []
    for i, k, nb in zip(ii, kk, near):
        if not nb:
            continue
        ys = pts[nb, 1]
        over.append(h[i, k] - ys.max())
        under.append(ys.min() - h[i, k])
    over, under = np.array(over), np.array(under)
    return dict(above=int((over >= 1).sum()), below=int((under >= 1).sum()),
                worst_above=float(over.max()) if len(over) else 0.0,
                worst_below=float(under.max()) if len(under) else 0.0)


def periodicity(h, line_xz, offsets=(4, 7, 10), x0=0, z0=0, side=1, maxlag=16):
    """The ground along lines beside a road (its centre line offset square to it), detrended over 25 blocks; the
    strongest local peak of its autocorrelation at lags 3..maxlag, as its rise over the dip before it (0 when the
    ground never repeats). A loft clicked at an even spacing repeats at that spacing."""
    c = np.asarray(line_xz, float)
    seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    ss = np.arange(0, s[-1], 1.0)
    p = np.column_stack([np.interp(ss, s, c[:, 0]), np.interp(ss, s, c[:, 1])])
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]]) * side
    best = (0.0, 0)
    for off in offsets:
        q = p + nrm * off
        i = np.clip(np.floor(q[:, 0]).astype(int) - x0, 0, h.shape[0] - 1)
        k = np.clip(np.floor(q[:, 1]).astype(int) - z0, 0, h.shape[1] - 1)
        v = h[i, k].astype(float)
        v = v - ndi.uniform_filter1d(v, 25, mode="nearest")
        v = v - v.mean()
        if v.std() < 1e-6:
            continue
        ac = np.correlate(v, v, "full")[len(v) - 1:] / (v.var() * len(v))
        for lag in range(3, min(maxlag, len(ac) - 2) + 1):
            if ac[lag] >= ac[lag - 1] and ac[lag] >= ac[lag + 1]:
                rise = float(ac[lag] - ac[1:lag].min())       # a repeat stands above the dip before it
                if rise > best[0]:
                    best = (rise, lag)
    return dict(peak=best[0], lag=best[1])


def waviness(h, mask=None):
    """|Laplacian| of the top at 1 block (raw) and of the top smoothed over 4: median and p90; and the share of
    neighbour steps that are exactly one block, among steps that are not level."""
    h = h.astype(float)
    lap1 = np.abs(ndi.laplace(h))
    hs = ndi.gaussian_filter(h, 2.0)
    lap4 = np.abs(ndi.laplace(hs)) * 4
    m = np.ones(h.shape, bool) if mask is None else mask
    dx = np.abs(np.diff(h, axis=0))[(m[1:] & m[:-1])]
    dz = np.abs(np.diff(h, axis=1))[(m[:, 1:] & m[:, :-1])]
    steps = np.concatenate([dx, dz])
    st = steps[steps > 0]
    return dict(lap1_median=float(np.median(lap1[m])), lap1_p90=float(np.percentile(lap1[m], 90)),
                lap4_median=float(np.median(lap4[m])), lap4_p90=float(np.percentile(lap4[m], 90)),
                level=float(np.mean(steps == 0) * 100), single=float(np.mean(st == 1) * 100) if len(st) else 0.0)


def grooves(h, mask=None, least=0.12):
    """Of the one-block steps between neighbours on sloping ground (smoothed gradient of `least` or more), the share
    that run down the slope rather than across it. A natural slope steps along its contours, so its steps face down
    the gradient; a loft's cross-curves leave steps along the frames' direction, grooves down the slope."""
    h = h.astype(float)
    hs = ndi.gaussian_filter(h, 2.0)
    gx, gz = np.gradient(hs)
    mag = np.hypot(gx, gz)
    m = np.ones(h.shape, bool) if mask is None else mask
    groove = total = 0
    for axis, (ux, uz) in ((0, (1.0, 0.0)), (1, (0.0, 1.0))):
        d = np.abs(np.diff(h, axis=axis))
        if axis == 0:
            gxx, gzz, mm, mg = gx[:-1], gz[:-1], m[:-1] & m[1:], mag[:-1]
        else:
            gxx, gzz, mm, mg = gx[:, :-1], gz[:, :-1], m[:, :-1] & m[:, 1:], mag[:, :-1]
        step = (d == 1) & mm & (mg >= least)
        cos = np.abs(gxx * ux + gzz * uz) / (mg + 1e-9)       # 1: the step faces down the slope (a contour step)
        total += int(step.sum())
        groove += int((step & (cos < 0.5)).sum())             # within 30 degrees of across the slope
    return dict(steps=total, groove=float(groove / max(total, 1) * 100))


def fmt(name, d, keys):
    return f"{name}: " + ", ".join(f"{k} {d[k]:.1f}" if isinstance(d[k], float) else f"{k} {d[k]}" for k in keys if k in d)


def creases(h, mask=None, sigma=1.5, least=15, gap=2, quantile=92):
    """Straight creases: lines where the ground's slope breaks, running straight for `least` blocks or more. The top
    is smoothed over `sigma` so the one-block staircase does not count; the breaks are the columns whose curvature
    (|Laplacian|) is in the top (100 - quantile)%, thinned to lines, and the straight runs among them found by a
    probabilistic Hough transform. A natural slope breaks along curves; a loft's facet or a rail leaves a line.
    Returns [(x0, z0, x1, z1, length)] in array coordinates and the break mask."""
    from skimage.morphology import skeletonize
    from skimage.transform import probabilistic_hough_line
    hs = ndi.gaussian_filter(h.astype(float), sigma)
    lap = np.abs(ndi.laplace(hs))
    m = np.ones(h.shape, bool) if mask is None else mask
    thr = np.percentile(lap[m], quantile)
    brk = (lap >= thr) & m
    sk = skeletonize(brk)
    lines = probabilistic_hough_line(sk, threshold=8, line_length=least, line_gap=gap, rng=0)
    out = []
    for (a, b), (c, d) in lines:          # skimage gives (col, row): col is the second axis (z), row the first (x)
        out.append((b, a, d, c, float(np.hypot(d - b, c - a))))
    return out, brk
