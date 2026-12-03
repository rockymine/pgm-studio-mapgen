"""The checks the method prints: steps of 2+ and 4+, slim strips, the seam against its turned copy, and how much the
main path turns (a curve's measures, as the night study took them)."""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from pgmvox.ground import arceon as A

# Alpine Mining II's main road, measured the same way: turn per 10 blocks median (p75), changes of side per 100
AMII_ROAD = "Alpine Mining II 24.4 (p75 39.2), 2.5"


def _resample(pts, step=1.0):
    p = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    ss = np.arange(0, s[-1] + 1e-9, step)
    return np.stack([np.interp(ss, s, p[:, j]) for j in range(p.shape[1])], 1), ss


def _headings(p, half=3.5):
    """Heading in degrees at each point of a 1-block resampled curve, from the chord over +-half blocks."""
    n = len(p)
    h = int(round(half))
    a = np.clip(np.arange(n) - h, 0, n - 1)
    b = np.clip(np.arange(n) + h, 0, n - 1)
    return np.degrees(np.arctan2(p[b, 1] - p[a, 1], p[b, 0] - p[a, 0]))


def _wrap(d):
    return (d + 180) % 360 - 180


def measures(pts):
    """A curve's turn per 10 blocks (median, p75, p90) and its changes of side per 100 blocks, from (x, z) points."""
    p, ss = _resample(pts)
    L = ss[-1] if len(ss) else 0
    out = dict(length=float(L))
    if L < 20:
        return out
    hd = _headings(p[:, :2])
    turns = np.array([abs(_wrap(hd[a + 10] - hd[a])) for a in range(4, len(p) - 14, 5)])
    out["turn10_median"] = float(np.median(turns)) if len(turns) else 0.0
    out["turn10_p75"] = float(np.percentile(turns, 75)) if len(turns) else 0.0
    out["turn10_p90"] = float(np.percentile(turns, 90)) if len(turns) else 0.0
    # an inflection is a change of sign between bends of at least 1 degree per block either way
    hd10 = _headings(p[:, :2], half=5)
    k = np.gradient(np.unwrap(np.radians(hd10)))
    k = np.degrees(ndi.uniform_filter1d(k, 5))
    state, flips = 0, 0
    for v in k[5:-5]:
        s = 1 if v > 1.0 else (-1 if v < -1.0 else 0)
        if s and state and s != state:
            flips += 1
        if s:
            state = s
    out["inflections_per100"] = float(flips / L * 100)
    return out


def steps2(h, road):
    """Steps of 2+ between neighbouring columns, neither of them the path nor empty (off an island's outline)."""
    return sum(int(((np.abs(p - q) >= 2) & ~rp & ~rq & (p >= 0) & (q >= 0)).sum()) for p, q, rp, rq in
               ((h[1:], h[:-1], road[1:], road[:-1]), (h[:, 1:], h[:, :-1], road[:, 1:], road[:, :-1])))


def cliffs(h):
    """Single steps of 4+ between neighbouring columns, neither of them empty."""
    return sum(int(((np.abs(a - b) >= 4) & (a >= 0) & (b >= 0)).sum()) for a, b in ((h[1:], h[:-1]), (h[:, 1:], h[:, :-1])))


def slivers(V, stage, least=5):
    """Strips 1-2 blocks wide of one stage's top blocks between others: the noodles."""
    h = V.top()
    top_stage = stage[np.arange(V.nx)[:, None], h, np.arange(V.nz)[None, :]]
    n = 0
    for sid in np.unique(top_stage):
        if sid == 0:
            continue
        m = top_stage == sid
        thin = m & ~ndi.binary_opening(m, iterations=1)
        lab, k = ndi.label(thin)
        n += sum(1 for r in range(1, k + 1) if (lab == r).sum() >= least)
    return n


def surface_line(V, stage, nw):
    """The finished board's steps, slim strips and water columns, as one line."""
    h = V.top().astype(int)
    road = (V.a == A.PATH).any(axis=1)
    return (f"steps of 2+ {steps2(h, road)}, steps of 4+ {cliffs(h)}, slim strips {slivers(V, stage)}, "
            f"water {nw}")


def seam_check(V):
    """The seam's row against its own turned copy: across the seam, block (x, 0) meets the other half's block
    (x, -1), which is this half's block (-1 - x, 0)."""
    a = V.a
    h = V.top().astype(int)[:, 0]
    d = np.abs(h - h[::-1])
    road = (a == A.PATH).any(axis=1)[:, 0]
    across = road[::-1]
    return dict(steps1=int((d >= 1).sum()) // 2, steps2=int((d >= 2).sum()) // 2, worst=int(d.max()),
                road_matches=f"{int((road & across).sum())} of {int(road.sum())} columns go on across")


def seam_line(V):
    sc = seam_check(V)
    return (f"the seam: {sc['steps1']} places differ from their turned copy by 1+, {sc['steps2']} by 2+, worst "
            f"{sc['worst']}; the road: {sc['road_matches']}")


def road_line(c):
    """How much the main path turns, on this half (z >= 0), against Alpine Mining II's road."""
    c = c[c[:, 2] >= 0]
    m = measures(c[:, [0, 2]])
    return (f"the road: turn per 10 blocks median {m['turn10_median']:.1f} (p75 {m['turn10_p75']:.1f}, p90 "
            f"{m['turn10_p90']:.1f}), changes side {m['inflections_per100']:.1f} per 100; {AMII_ROAD}")


def land_line(V):
    """Steps of 2+ and 4+ of the land with its rocks taken off."""
    a = np.where(V.a == A.STONE, A.AIR, V.a)
    hh = A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny, a=a).top().astype(int)
    road = (V.a == A.PATH).any(axis=1)
    return f"the land without its rocks: steps of 2+ {steps2(hh, road)}, steps of 4+ {cliffs(hh)}"
