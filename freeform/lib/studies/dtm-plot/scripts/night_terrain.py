"""The terrain measures of `REFERENCES.md`, over any top surface, so a night board and Alpine Mining II are read by
the same code: slope over 8 blocks on ground smoothed by one, the four classes, fight patches, the trough across
the map, cliff groups and peak prominence.

A surface is arrays indexed [z, x] (as the reference grids): `hi` the walk height, `land`, `wet`, `path`.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

import references as R


class Surface:
    def __init__(self, hi, land, wet, path, x0, z0):
        self.hi, self.land, self.wet, self.path = hi.astype(int), land, wet, path
        self.x0, self.z0 = x0, z0
        h = hi.astype(float)
        idx = ndi.distance_transform_edt(~land, return_distances=False, return_indices=True)
        hf = h[idx[0], idx[1]]
        self.hs = ndi.gaussian_filter(hf, 1.0)
        p = np.pad(self.hs, 4, mode="edge")
        gx = (p[4:-4, 8:] - p[4:-4, :-8]) / 8.0
        gz = (p[8:, 4:-4] - p[:-8, 4:-4]) / 8.0
        self.slope = np.hypot(gx, gz)

    @classmethod
    def of_grid(cls, G):
        s = cls.__new__(cls)
        s.hi, s.land, s.wet, s.path, s.x0, s.z0, s.hs, s.slope = G.hi, G.land, G.wet, G.path, G.x0, G.z0, G.hs, G.slope
        return s

    def disk(self, x, z, r):
        H, W = self.hi.shape
        zz, xx = np.mgrid[0:H, 0:W]
        return (xx + self.x0 - x) ** 2 + (zz + self.z0 - z) ** 2 <= r * r

    def zband(self, lo, hi):
        H, W = self.hi.shape
        z = np.arange(H)[:, None] + self.z0
        return np.broadcast_to((z >= lo) & (z <= hi), (H, W))


def shares(S, mask):
    """% of land columns in mask: flat <= 1/8, gentle, hillside, cliff > 1; and n."""
    m = mask & S.land & ~S.wet
    n, sh = R.classify(S.slope, m)
    return n, sh


def fight_patches(S, mask=None, limit=0.25, least=64):
    m = S.land & ~S.wet & (S.slope <= limit)
    if mask is not None:
        m &= mask
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n + 1)) if n else np.array([])
    big = sizes[sizes >= least]
    dry = (S.land & ~S.wet).sum() if mask is None else (S.land & ~S.wet & mask).sum()
    return dict(share=float(big.sum() / max(dry, 1) * 100), count=int(len(big)),
                largest=int(big.max()) if len(big) else 0)


def trough(S, bins=5):
    """Median height in `bins` bands across the map, edge to edge (dry land)."""
    H, W = S.hi.shape
    edges = np.linspace(0, W, bins + 1).astype(int)
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = S.land[:, a:b] & ~S.wet[:, a:b]
        out.append(float(np.median(S.hi[:, a:b][m])) if m.any() else float("nan"))
    return out


def cliffs(S, step=4, least=6):
    """Groups of top columns with a drop of `step` or more to a 4-neighbour: count, median and largest drop, and
    the median group length."""
    hi, land = S.hi, S.land
    H, W = hi.shape
    best = np.zeros_like(hi)
    p = np.pad(np.where(land, hi, 10 ** 4), 1, constant_values=10 ** 4)
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nb = p[1 + di:1 + di + H, 1 + dj:1 + dj + W]
        best = np.maximum(best, np.where(nb < 10 ** 4, hi - nb, 0))
    m = (best >= step) & land
    lab, n = ndi.label(m, np.ones((3, 3)))
    groups = [k for k in range(1, n + 1) if (lab == k).sum() >= least]
    drops = [int(best[lab == k].max()) for k in groups]
    lens = [int((lab == k).sum()) for k in groups]
    return dict(count=len(groups), drop_median=float(np.median(drops)) if drops else 0.0,
                drop_max=max(drops) if drops else 0, length_median=float(np.median(lens)) if lens else 0.0), m


def peaks(S, mask=None):
    m = S.land if mask is None else (S.land & mask)
    res = R.prominence(m, S.hs)
    res = sorted(res, key=lambda r: -r[1])
    W = S.hi.shape[1]
    out = []
    for pk, prom, top in res:
        if prom < 5:
            break
        i, j = divmod(int(pk), W)
        # the peak's upper half: land joined to it above the height halfway up its prominence
        lab, _ = ndi.label(m & (S.hs >= top - prom / 2))
        upper = int((lab == lab[i, j]).sum())
        # a cone has no flat: ground within 4 of the top whose slope is <= 1/8
        near = m & (S.hs >= top - 4) & (lab == lab[i, j])
        flat_top = int((near & (S.slope <= 0.125)).sum())
        out.append(dict(x=j + S.x0, z=i + S.z0, y=float(top), prominence=float(prom), upper=upper, flat_top=flat_top))
    return out


def path_fit(S, ring=(2, 4)):
    """How a path sits in its ground: for land columns 2..4 off a path, the height above (+) or below (-) the
    nearest path column. A road on an embankment reads negative, a road in a cut positive."""
    if not S.path.any():
        return {}
    dist, idx = ndi.distance_transform_edt(~S.path, return_indices=True)
    m = (dist >= ring[0]) & (dist <= ring[1]) & S.land & ~S.wet
    d = S.hi[m] - S.hi[idx[0][m], idx[1][m]]
    return dict(median=float(np.median(d)), p10=float(np.percentile(d, 10)), p90=float(np.percentile(d, 90)),
                below3=float(np.mean(d <= -3) * 100), above3=float(np.mean(d >= 3) * 100))
