"""Step 8, water and painted paths: water in the closed basins, and every path but the main one painted onto the
finished surface as a colour that changes no height."""
from __future__ import annotations

import numpy as np

from pgmvox.ground import arceon as A
from pgmvox.ground.landform import hollow

from .board import STAGE_ID
from .road import curve


def water(V, basins, sym=None):
    """Each lake: water from the bed up to its level, only over the hollow closed round below that level. On a
    symmetric board (`sym`, a `sym.Sym`) the hollow is read on the whole board, so a lake across a seam fills when it
    is closed there; its image fills with the whole. The hollow is `landform.hollow`'s: one that reaches the board's
    edge or its void, or runs past 2.2 radii, spills."""
    h = V.top()
    X0, Z0 = V.x0, V.z0
    if sym is not None:
        h = sym.whole(h, V.x0, V.z0, -1)
        X0, Z0 = sym.wx0, sym.wz0
    n = 0
    for x, z, _bed, r, level in basins:
        if level is None:
            continue
        m = hollow(h, (x - X0, z - Z0), level, reach=2.2 * r)
        if m is None:
            continue                                         # it would spill: no water
        if sym is not None:
            m = sym.drawn_slice(m, V.x0, V.z0, V.nx, V.nz)
            hv = sym.drawn_slice(h, V.x0, V.z0, V.nx, V.nz)
        else:
            hv = h
        for i, k in zip(*np.nonzero(m)):
            V.a[i, hv[i, k] + 1:level + 1, k] = A.WATER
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
