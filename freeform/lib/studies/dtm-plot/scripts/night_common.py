"""Shared by the night scripts: the reference grids, a curve's measures, the knot fit and the drawing helpers.

A curve here is a centre line in (x, z), with an optional height per point. Its measures are the ones the night
brief asks for: turning per 10 blocks, inflections per 100, knot spacing, width and rise per 40.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.abspath(os.path.join(HERE, ".."))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
NIGHT = os.path.join(STUDY, "night")
RENDERS = os.path.join(NIGHT, "renders")
sys.path.insert(0, LIB)                     # this checkout's pgmvox before any installed copy
sys.path.insert(0, HERE)
os.makedirs(RENDERS, exist_ok=True)

from pgmvox.ground import arceon as A  # noqa: E402

# the repository's world reader, loaded by file path: a pip package named `anvil` can shadow it
import importlib.util as _ilu  # noqa: E402
_spec = _ilu.spec_from_file_location("anvil", os.path.join(LIB, "..", "..", "tools", "anvil.py"))
anvil = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(anvil)
sys.modules["anvil"] = anvil

REPOS = os.environ.get("REF_REPOS", os.path.abspath(os.path.join(LIB, "..", "..", "..")))   # the reference clones sit beside this checkout
os.environ.setdefault("REF_SCRATCH", os.path.join(os.environ.get("TEMP", "/tmp"), "dtm-references-grids"))


def reference_grid(name):
    """references.Grid for 'amii' or 'am', extracting the world first if its grids are not in the scratch dir."""
    import references as R
    R.MAPS["amii"]["region"] = os.path.join(REPOS, "CommunityMaps", "dtcm", "alpine_mining_ii", "region")
    R.MAPS["am"]["region"] = os.path.join(REPOS, "PublicMaps", "dtcm", "alpine_mining", "region")
    R.SCRATCH = os.environ["REF_SCRATCH"]
    if not os.path.exists(R.grid_path(name)):
        R.extract(name)
    return R.Grid(name), R


# ---------------------------------------------------------------- a curve's measures

def resample(pts, step=1.0):
    p = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    ss = np.arange(0, s[-1] + 1e-9, step)
    return np.stack([np.interp(ss, s, p[:, j]) for j in range(p.shape[1])], 1), ss


def headings(p, half=3.5):
    """Heading in degrees at each point of a 1-block resampled curve, from the chord over +-half blocks."""
    n = len(p)
    h = int(round(half))
    a = np.clip(np.arange(n) - h, 0, n - 1)
    b = np.clip(np.arange(n) + h, 0, n - 1)
    return np.degrees(np.arctan2(p[b, 1] - p[a, 1], p[b, 0] - p[a, 0]))


def wrap(d):
    return (d + 180) % 360 - 180


def measures(pts, heights=None, width=None):
    """pts (x, z) along the curve -> dict of the brief's measures."""
    p, ss = resample(pts)
    L = ss[-1] if len(ss) else 0
    out = dict(length=float(L))
    if L < 20:
        return out
    hd = headings(p[:, :2])
    turns = np.array([abs(wrap(hd[a + 10] - hd[a])) for a in range(4, len(p) - 14, 5)])
    out["turn10_median"] = float(np.median(turns)) if len(turns) else 0.0
    out["turn10_p25"] = float(np.percentile(turns, 25)) if len(turns) else 0.0
    out["turn10_p75"] = float(np.percentile(turns, 75)) if len(turns) else 0.0
    out["turn10_p90"] = float(np.percentile(turns, 90)) if len(turns) else 0.0
    # curvature at a 10-block scale, signed, in degrees per block; an inflection is a change of sign between
    # bends of at least 1 degree per block either way (a straight stretch between them does not count twice)
    hd10 = headings(p[:, :2], half=5)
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
    out["straightest_run"] = float(_straight_run(k))
    chord = np.hypot(*(p[-1, :2] - p[0, :2]))
    out["sinuosity"] = float(L / max(chord, 1e-9))
    if heights is not None:
        hh = np.interp(ss, *_s_of(pts, heights))
        rises = np.array([abs(hh[a + 40] - hh[a]) for a in range(0, len(hh) - 40, 5)])
        if len(rises):
            out["rise40_median"] = float(np.median(rises))
            out["rise40_p75"] = float(np.percentile(rises, 75))
            out["rise40_max"] = float(rises.max())
    if width is not None:
        out["width_median"] = float(np.median(width))
    return out


def _s_of(pts, heights):
    p = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1)
    return np.concatenate([[0], np.cumsum(seg)]), np.asarray(heights, float)


def _straight_run(k, thr=1.0):
    best = run = 0
    for v in k:
        run = run + 1 if abs(v) < thr else 0
        best = max(best, run)
    return best


# ---------------------------------------------------------------- the knot fit

def spline_xz(knots):
    sp = A.Spline(np.column_stack([knots[:, 0], np.zeros(len(knots)), knots[:, 1]]))
    q = sp.sample(60)
    return q[:, [0, 2]]


def deviation(chain, knot_idx):
    q = spline_xz(chain[knot_idx])
    d, _ = cKDTree(q).query(chain)
    # and the other way: the spline must not wander off the chain either
    d2, _ = cKDTree(chain).query(q)
    return max(d.max(), d2.max()), d.mean()


def fit_knots(chain, tol=1.0, slide=6):
    """Fewest knots, chosen from the chain's own points, whose natural spline stays within tol of the chain (both
    ways). Greedy insertion at the worst point, then sliding and removal. Returns sorted chain indices."""
    n = len(chain)
    idx = [0, n - 1]
    for _ in range(200):
        q = spline_xz(chain[idx])
        d, _ = cKDTree(q).query(chain)
        if d.max() <= tol:
            break
        w = int(np.argmax(d))
        if w in idx:
            break
        idx = sorted(idx + [w])
    # remove knots that are not needed, and slide the rest to make room
    changed = True
    while changed:
        changed = False
        for j in range(1, len(idx) - 1):
            trial = idx[:j] + idx[j + 1:]
            if deviation(chain, trial)[0] <= tol:
                idx = trial; changed = True
                break
        if changed:
            continue
        for j in range(1, len(idx) - 1):
            best = deviation(chain, idx)[0]
            for dj in range(-slide, slide + 1):
                c = idx[j] + dj
                if dj == 0 or c <= idx[j - 1] or c >= idx[j + 1]:
                    continue
                trial = idx[:j] + [c] + idx[j + 1:]
                e = deviation(chain, trial)[0]
                if e < best - 1e-6:
                    idx, best = trial, e
        # one more removal pass after sliding
        for j in range(1, len(idx) - 1):
            trial = idx[:j] + idx[j + 1:]
            if deviation(chain, trial)[0] <= tol:
                idx = trial; changed = True
                break
    return idx


def knot_positions(chain, idx):
    """Where the knots stand: spacing along the chain, and whether each inner knot is at a bend (its |curvature|
    in the top third of the curve's) or between bends."""
    p, ss = resample(chain)
    seg = np.linalg.norm(np.diff(chain, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    sk = s[idx]
    hd = headings(p, half=5)
    k = np.abs(np.degrees(ndi.uniform_filter1d(np.gradient(np.unwrap(np.radians(hd))), 5)))
    thr = np.percentile(k, 67)
    at_bend = []
    for v in sk[1:-1]:
        a = int(round(v))
        at_bend.append(bool(k[max(a - 2, 0):a + 3].max() >= thr))
    return np.diff(sk), at_bend


# ---------------------------------------------------------------- skeleton to roads

def skeleton_roads(mask, prune=8, min_len=25, join_angle=40):
    """A path mask -> centre lines [(N, 2) arrays of (i, j)], spurs under `prune` dropped and lines joined through
    junctions where they run on within join_angle degrees."""
    from skimage.morphology import skeletonize
    sk = skeletonize(mask)
    for _ in range(3):
        sk = _prune(sk, prune)
    edges = _trace(sk)
    edges = [e for e in edges if len(e) >= 3]
    roads = _join(edges, join_angle)
    return [r for r in roads if _plen(r) >= min_len], sk


NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def _deg(sk):
    k = np.ones((3, 3)); k[1, 1] = 0
    return ndi.convolve(sk.astype(int), k, mode="constant") * sk


def _trace(sk):
    deg = _deg(sk)
    H, W = sk.shape
    node = sk & (deg != 2)
    seen = set()
    edges = []
    def nbrs(i, j):
        for di, dj in NB:
            a, b = i + di, j + dj
            if 0 <= a < H and 0 <= b < W and sk[a, b]:
                yield a, b
    for i, j in zip(*np.nonzero(node)):
        for a, b in nbrs(i, j):
            key = frozenset([(i, j), (a, b)])
            if key in seen:
                continue
            path = [(i, j), (a, b)]
            seen.add(key)
            prev, cur = (i, j), (a, b)
            while not node[cur]:
                nxt = [q for q in nbrs(*cur) if q != prev and frozenset([cur, q]) not in seen]
                if not nxt:
                    break
                # prefer 4-neighbours to avoid corner shortcuts doubling back
                nxt.sort(key=lambda q: abs(q[0] - cur[0]) + abs(q[1] - cur[1]))
                q = nxt[0]
                seen.add(frozenset([cur, q]))
                path.append(q)
                prev, cur = cur, q
            edges.append(np.array(path))
    # closed loops without nodes
    rest = sk.copy()
    for e in edges:
        rest[e[:, 0], e[:, 1]] = False
    lab, n = ndi.label(rest, structure=np.ones((3, 3)))
    for c in range(1, n + 1):
        pts = np.argwhere(lab == c)
        if len(pts) > 20:
            edges.append(_order_loop(pts))
    return edges


def _order_loop(pts):
    left = set(map(tuple, pts))
    cur = tuple(pts[0]); out = [cur]; left.discard(cur)
    while left:
        cand = [q for q in left if abs(q[0] - cur[0]) <= 1 and abs(q[1] - cur[1]) <= 1]
        if not cand:
            break
        cur = min(cand, key=lambda q: abs(q[0] - cur[0]) + abs(q[1] - cur[1]))
        out.append(cur); left.discard(cur)
    return np.array(out)


def _prune(sk, n):
    sk = sk.copy()
    edges = _trace(sk)
    deg = _deg(sk)
    for e in edges:
        a, b = tuple(e[0]), tuple(e[-1])
        ends = [deg[a] == 1, deg[b] == 1]
        if any(ends) and not all(ends) and len(e) < n:
            body = e[1:] if not ends[0] else e
            body = body[:-1] if not ends[1] else body
            sk[body[:, 0], body[:, 1]] = False
            if ends[0]:
                sk[a] = False
            if ends[1]:
                sk[b] = False
    from skimage.morphology import skeletonize
    return skeletonize(sk)


def _plen(e):
    return float(np.sum(np.linalg.norm(np.diff(e, axis=0), axis=1)))


def _dir(e, end, n=8):
    e = e if end == 1 else e[::-1]
    a = e[max(len(e) - 1 - n, 0)]; b = e[-1]
    d = b - a
    return d / (np.hypot(*d) or 1)


def _join(edges, ang):
    edges = [e.astype(float) for e in edges]
    changed = True
    cos = np.cos(np.radians(ang))
    while changed:
        changed = False
        best = None
        for i in range(len(edges)):
            for ei in (0, 1):
                pi = edges[i][-1] if ei else edges[i][0]
                di = _dir(edges[i], ei)
                for j in range(i + 1, len(edges)):
                    for ej in (0, 1):
                        pj = edges[j][-1] if ej else edges[j][0]
                        if np.hypot(*(pi - pj)) > 1.5:
                            continue
                        dj = -_dir(edges[j], ej)
                        c = float(di @ dj)
                        if c >= cos and (best is None or c > best[0]):
                            best = (c, i, ei, j, ej)
        if best:
            _, i, ei, j, ej = best
            a = edges[i] if ei else edges[i][::-1]
            b = edges[j][::-1] if ej else edges[j]
            edges[i] = np.vstack([a, b[1:]])
            edges.pop(j)
            changed = True
    return edges


def smooth_chain(e, sigma=1.5):
    e = np.asarray(e, float)
    if len(e) < 5:
        return e
    return np.column_stack([ndi.gaussian_filter1d(e[:, 0], sigma, mode="nearest"),
                            ndi.gaussian_filter1d(e[:, 1], sigma, mode="nearest")])


def fmt(d, keys=None):
    keys = keys or list(d)
    return "  ".join(f"{k}={d[k]:.1f}" if isinstance(d[k], float) else f"{k}={d[k]}" for k in keys if k in d)
