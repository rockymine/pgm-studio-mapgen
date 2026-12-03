"""Step 8, water and painted paths: water in the closed basins, and every path but the main one painted onto the
finished surface as a colour that changes no height."""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from pgmvox.ground import arceon as A

from .board import STAGE_ID
from .road import curve


def water(V, basins):
    """Each lake: water from the bed up to its level, only over the hollow closed round below that level."""
    h = V.top()
    n = 0
    for x, z, _bed, r, level in basins:
        if level is None:
            continue
        low = h < level
        lab, _k = ndi.label(low)
        i0, k0 = x - V.x0, z - V.z0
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


def paint(V, stage, knots, radius=1.5):
    """A path painted onto the surface as the author sprays one: the top block of every column within `radius` of a
    line through the knots takes the painted path's stage. Heights do not change; water, the main path and rocks
    keep theirs. Returns the columns painted and the report line."""
    c = curve(np.array(knots, float))
    h = V.top()
    sid = STAGE_ID["painted path"]
    done = set()
    for x, _y, z in c:
        for i in range(int(x - radius) - 1, int(x + radius) + 2):
            for k in range(int(z - radius) - 1, int(z + radius) + 2):
                ii, kk = i - V.x0, k - V.z0
                if (ii, kk) in done or not (0 <= ii < V.nx and 0 <= kk < V.nz):
                    continue
                if (i + 0.5 - x) ** 2 + (k + 0.5 - z) ** 2 > radius ** 2:
                    continue
                y = h[ii, kk]
                if V.a[ii, y, kk] in (A.WATER, A.PATH, A.STONE):
                    continue
                stage[ii, y, kk] = sid
                done.add((ii, kk))
    ys = [int(h[int(round(x)) - V.x0, int(round(z)) - V.z0]) for x, _y, z in c
          if 0 <= int(round(x)) - V.x0 < V.nx and 0 <= int(round(z)) - V.z0 < V.nz]
    steps = [abs(q - p) for p, q in zip(ys, ys[1:]) if q != p]
    line = (f"  painted path from {tuple(knots[0][::2])} to {tuple(knots[-1][::2])}: {len(done)} columns, "
            f"height {min(ys)}..{max(ys)}, biggest step {max(steps, default=0)}")
    return len(done), line


def painted_cols(V, painted, margin=1.0):
    """Where the painted paths will go (they are painted last), so rocks keep off them."""
    m = np.zeros((V.nx, V.nz), bool)
    for knots in painted:
        for x, _y, z in curve(np.array(knots, float)):
            for i in range(int(x) - 3, int(x) + 4):
                for k in range(int(z) - 3, int(z) + 4):
                    if (i + 0.5 - x) ** 2 + (k + 0.5 - z) ** 2 <= (1.5 + margin) ** 2:
                        ii, kk = i - V.x0, k - V.z0
                        if 0 <= ii < V.nx and 0 <= kk < V.nz:
                            m[ii, kk] = True
    return m
