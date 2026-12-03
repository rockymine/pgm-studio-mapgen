"""Islands: the half board's land as several outlines, each with a tapered underside instead of straight sides to the
floor. The taper is pgmvox's (`surface.terrain.island_bottom`, as the layer document's `underside` and `levels` use
it), and the build zones over the void between the pieces are `play.rules.void_bridges`, rectangles for
`play.rules.Build`. This module only puts them into the steps.

    {"outline": [...], "underside": {"taper": [4, 0.9]},
     "islands": [{"outline": [[x, z], ...], "rim": y, "top": y, "underside": {"taper": [3, 0.8], "rough": 1}}]}

The main land is `outline`; each island is a floating piece beside it. The first pass sees only the main land, so
a loft never reaches an island; the islands' columns are the mesh's alone, at `rim` a block and a half inside
their outline and `top` toward their middle. The main outline's edge points near an island give way to it.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from pgmvox.geom.shapes import inside as _inside
from pgmvox.ground import arceon as A


def _grid(V):
    return np.meshgrid(np.arange(V.nx) + V.x0 + 0.5, np.arange(V.nz) + V.z0 + 0.5, indexing="ij")


def masks(V, bd):
    """Each island's columns, in order."""
    I, K = _grid(V)
    return [_inside(I, K, isl["outline"]) for isl in bd["islands"]]


def clear(cv, bd, floor):
    """Each island's columns cut to the floor before the mesh: what the passes laid there is not the island's."""
    V = cv.V
    m = np.any(masks(V, bd), axis=0)

    def cut():
        V.a[m[:, None, :] & (np.arange(V.ny)[None, :, None] > floor)] = A.AIR
        return int(m.sum())
    cv.step("the islands cleared for the mesh", cut)


def points(V, P, bd, near=4):
    """The mesh points with the islands': the points within `near` of an island dropped, then each island's ring a
    block and a half inside its outline at `rim`, a ring half way in between rim and top, and its middle at `top`
    (grid coordinates)."""
    ms = masks(V, bd)
    grow = ndi.binary_dilation(np.any(ms, axis=0), iterations=near)
    keep = []
    for x, z, _y in P:
        i, k = int(round(x)), int(round(z))
        keep.append(not (0 <= i < V.nx and 0 <= k < V.nz and grow[i, k]))
    add = []
    for isl, m in zip(bd["islands"], ms):
        d = ndi.distance_transform_edt(m)
        rim, top = isl.get("rim", isl.get("top")), isl.get("top", isl.get("rim"))
        mid = d.max()
        for i, k in np.argwhere(m & (np.abs(d - 1.5) < 0.5)):
            if (i + k) % 3 == 0:
                add.append((i, k, rim))
        for i, k in np.argwhere(m & (np.abs(d - (1.5 + mid) / 2) < 0.5)):
            if (i + k) % 3 == 0:
                add.append((i, k, (rim + top) / 2))
        ci, ck = np.argwhere(d == mid)[0]
        add.append((ci, ck, top))
    return np.vstack([P[np.array(keep, bool)], np.array(add, float).reshape(-1, 3)])


def undersides(cv, bd, main, seam):
    """Every piece of land with an underside cut to it: below `island_bottom` of its ground, air. The main land's
    is taken on both halves at once on a board with a middle, so the taper is the same either side of the seam.
    Returns the blocks cut."""
    from pgmvox.surface.terrain import island_bottom
    V = cv.V
    top = V.top().astype(int)
    pieces = [(main, bd["underside"])] if bd["underside"] else []
    pieces += [(m, isl.get("underside")) for isl, m in zip(bd["islands"], masks(V, bd)) if isl.get("underside")]
    n = 0
    for land, u in pieces:
        taper = tuple(u.get("taper", (4, 0.9)))
        rough = 0.0
        if u.get("rough"):
            from pgmvox.geom.noise import fbm
            rough = u["rough"] * fbm(land.shape, 12, 2, seed=u.get("seed", 0))
        if seam and land is main:                            # the whole board, every image of the drawn part
            L = seam.whole(land, V.x0, V.z0, False)
            T = seam.whole(top, V.x0, V.z0, -1)
            R = seam.whole(rough, V.x0, V.z0, 0.0) if np.ndim(rough) else rough
            bottom = seam.drawn_slice(island_bottom(T, L, np.zeros(L.shape, bool), taper=taper, rough=R),
                                      V.x0, V.z0, V.nx, V.nz)
        else:
            bottom = island_bottom(top, land, np.zeros(land.shape, bool), taper=taper, rough=rough)
        for i, k in np.argwhere(land):
            b = int(bottom[i, k])
            if b > 0:
                n += int((V.a[i, :b, k] != A.AIR).sum())
                V.a[i, :b, k] = A.AIR
                cv.stage[i, :b, k] = 0
    return n


def zones(V, land):
    """The build zones over the void between the pieces: `play.rules.void_bridges` rectangles."""
    from pgmvox.play.rules import void_bridges
    return void_bridges(land, V.x0, V.z0)
