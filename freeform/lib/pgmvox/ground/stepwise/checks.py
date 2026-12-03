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


def steps_apart(h, road, designed, skip=None, fault=4):
    """Steps between neighbouring columns counted apart: on a designed face (either column in `designed`) or stray.
    Neither column empty (-1) nor in `skip` (the markers' columns); steps of 2+ also leave out the path, as `steps2`
    does. Returns {designed2, designed4, stray2, stray4, faults: [(i, k, rise), ...] stray steps of `fault`+}, the
    faults by index into h, the steepest first."""
    skip = np.zeros(h.shape, bool) if skip is None else skip
    out = dict(designed2=0, designed4=0, stray2=0, stray4=0, faults=[])
    for di, dk in ((1, 0), (0, 1)):
        a, b = h[di:, dk:], h[:h.shape[0] - di, :h.shape[1] - dk]
        ok = (a >= 0) & (b >= 0) & ~skip[di:, dk:] & ~skip[:h.shape[0] - di, :h.shape[1] - dk]
        on = designed[di:, dk:] | designed[:h.shape[0] - di, :h.shape[1] - dk]
        off_road = ~road[di:, dk:] & ~road[:h.shape[0] - di, :h.shape[1] - dk]
        d = np.abs(a - b)
        out["designed2"] += int((ok & on & off_road & (d >= 2)).sum())
        out["stray2"] += int((ok & ~on & off_road & (d >= 2)).sum())
        out["designed4"] += int((ok & on & (d >= 4)).sum())
        out["stray4"] += int((ok & ~on & (d >= 4)).sum())
        out["faults"] += [(int(i), int(k), int(d[i, k])) for i, k in np.argwhere(ok & ~on & (d >= fault))]
    out["faults"].sort(key=lambda f: -f[2])
    return out


def apart_line(V, designed, relief, bands=()):
    """The steps on designed faces and stray ones, apart, with the relief profile's faults and band rises: one line.
    `bands`: the first pass's bands ({east: [[z, out, rise], ...], ...}), whose rises over `relief["band_rise"]` are
    listed."""
    h = V.top().astype(int)
    road = (V.a == A.PATH).any(axis=1)
    marks = np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    s = steps_apart(h, road, designed, marks, relief["fault"])
    f = [(i + V.x0, k + V.z0, r) for i, k, r in s["faults"]]
    over = [(side, z, rise) for b in bands for side, st in b.items() for z, _o, rise in st
            if abs(rise) > relief["band_rise"]]
    return (f"steps apart (relief {relief['name']}, markers left out): on designed faces 2+ {s['designed2']}, 4+ "
            f"{s['designed4']}; stray 2+ {s['stray2']}, 4+ {s['stray4']}; faults (stray {relief['fault']}+) {len(f)}"
            + (f" {f[:8]}" if f else "") + f"; band rises over {relief['band_rise']}: "
            + (f"{over}" if over else "none") + f"; designed columns {int(designed.sum())}")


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


def seam_check(V, sym=None):
    """Each seam's facing rows against each other on the whole board (`sym`, a `sym.Sym`; left out, the half turn):
    across the seam, block (x, 0) meets block (x, -1), which under the half turn is this half's block (-1 - x, 0).
    With a gap the facing rows are the land's first rows either side of the void. Under a turn every place is
    counted once up to the symmetry; under a mirror the seam meets its own image and every place is counted."""
    if sym is None:
        from .road import _half
        sym = _half(V)
    h = sym.whole(V.top().astype(int), V.x0, V.z0, -1)
    road = sym.whole((V.a == A.PATH).any(axis=1), V.x0, V.z0, False)
    ia, ka, ib, kb = sym.seam_pairs()
    d = np.abs(h[ia, ka] - h[ib, kb])
    per = sym.order if not sym.op.startswith("mirror") else 1
    ra, rb = road[ia, ka], road[ib, kb]
    if sym.op == "cw":                                       # the drawn quadrant's own two seam rows
        own = sym.drawn(ia + sym.wx0, ka + sym.wz0)
    else:
        own = np.ones(len(ra), bool)
    return dict(steps1=int((d >= 1).sum()) // per, steps2=int((d >= 2).sum()) // per, worst=int(d.max()),
                road_matches=f"{int((ra & rb & own).sum())} of {int((ra & own).sum())} columns go on across")


def seam_line(V, sym=None):
    sc = seam_check(V, sym)
    what = "the seam" if sym is None or not sym.gap else f"the facing edges across the {2 * sym.gap}-block gap"
    image = "turned copy" if sym is None or not sym.op.startswith("mirror") else "mirrored copy"
    return (f"{what}: {sc['steps1']} places differ from their {image} by 1+, {sc['steps2']} by 2+, worst "
            f"{sc['worst']}; the road: {sc['road_matches']}")


def road_line(c, sym=None, name="the road"):
    """How much a path turns, on the drawn part (z >= 0, or the drawn quadrant), against Alpine Mining II's road."""
    if sym is not None and sym.op == "cw":
        c = c[(c[:, 0] >= 0) & (c[:, 2] >= 0)]
    else:
        c = c[c[:, 2] >= 0]
    m = measures(c[:, [0, 2]])
    if "turn10_median" not in m:
        return f"{name}: {m['length']:.0f} blocks, too short to measure its turns"
    return (f"{name}: turn per 10 blocks median {m['turn10_median']:.1f} (p75 {m['turn10_p75']:.1f}, p90 "
            f"{m['turn10_p90']:.1f}), changes side {m['inflections_per100']:.1f} per 100; {AMII_ROAD}")


def land_line(V):
    """Steps of 2+ and 4+ of the land with its rocks taken off."""
    a = np.where(V.a == A.STONE, A.AIR, V.a)
    hh = A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny, a=a).top().astype(int)
    road = (V.a == A.PATH).any(axis=1)
    return f"the land without its rocks: steps of 2+ {steps2(hh, road)}, steps of 4+ {cliffs(hh)}"
