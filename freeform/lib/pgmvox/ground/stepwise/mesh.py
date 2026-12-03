"""Steps 5-7, the mountains and the mesh: crest lines, the mesh's points (laid edges, crests, the board's edges,
basins, knolls, cave cover, turned copies across the seam), the land filled from their triangles and eased."""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage as ndi

from pgmvox.ground import arceon as A

from .board import STAGE_ID


def crest_points(crests, step=3.0):
    """Points every `step` blocks along every crest line: (x, z, height)."""
    pts = []
    for line in crests:
        for (x0, z0, y0), (x1, z1, y1) in zip(line, line[1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / step))
            for t in np.linspace(0, 1, n, endpoint=False):
                pts.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, y0 + (y1 - y0) * t))
        pts.append(line[-1])
    return np.array(pts, float)


def peaks(cv, crests):
    """The crests laid as a line of blocks at their heights, inside the board, so they can be seen where they run."""
    V = cv.V
    P = crest_points(crests, 1.0)

    def lay():
        n = 0
        h = V.top()
        for x, z, y in P:
            i, k = int(round(x)) - V.x0, int(round(z)) - V.z0
            if 0 <= i < V.nx and 0 <= k < V.nz and y > h[i, k]:
                V.a[i, h[i, k] + 1:int(round(y)) + 1, k] = A.TERRAIN
                n += 1
        return n
    cv.step("the mountains' crests", lay)


def outline_points(V, outline, heights, seam, out=4.0, every=5.0):
    """Points along a board's outline pushed `out` blocks past it, at heights given by the share of the outline's
    length ([[share, y], ...], 0 at its first corner); on a symmetric board (`seam`, its `sym.Sym`), none within 4
    of a seam."""
    P = np.array(list(outline) + [outline[0]], float)
    seg = np.diff(P, axis=0)
    L = np.hypot(seg[:, 0], seg[:, 1])
    cum = np.concatenate([[0], np.cumsum(L)])
    area = 0.5 * float(np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1]))
    sgn = 1.0 if area > 0 else -1.0                           # the outward normal's side, whichever way it runs
    pts = []
    for s in np.arange(0, cum[-1], every):
        j = min(int(np.searchsorted(cum, s, side="right") - 1), len(L) - 1)
        t = (s - cum[j]) / max(L[j], 1e-9)
        x, z = P[j] + seg[j] * t
        nx_, nz_ = seg[j, 1] / L[j] * sgn, -seg[j, 0] / L[j] * sgn
        if seam and seam.near(x, z, 4):
            continue
        y = float(np.interp(s / cum[-1], [p[0] for p in heights], [p[1] for p in heights]))
        pts.append((x + nx_ * out - V.x0, z + nz_ * out - V.z0, y))
    return np.array(pts, float)


def edge_points(V, laid, crests, edges, step=3, outline=None, seam=False):
    """Points every `step` blocks along the edge of everything laid, at its height; the crests; and the board's edges
    at their heights, a few blocks past them, so the land rises to them and is cut there. Grid coordinates (i, k)."""
    X0, Z0 = V.x0, V.z0
    h = V.top()
    edge = laid & ndi.binary_dilation(~laid)
    ii, kk = np.nonzero(edge)
    pts = {}
    for i, k in zip(ii, kk):
        key = (i // step, k // step)
        if key not in pts:
            pts[key] = (i, k, int(h[i, k]))
    P = [np.array(list(pts.values()), float)]
    C = crest_points(crests, step)
    P.append(np.column_stack([C[:, 0] - X0, C[:, 1] - Z0, C[:, 2]]))
    out = []
    if outline is not None:                                   # a board that is not a rectangle: its outline instead
        P.append(outline_points(V, outline, edges["outline"], seam))
        z_range, x_range = [], []
    else:
        z_range, x_range = range(-4, V.nz + 4, 6), range(-4, V.nx + 4, 6)
    for z in z_range:
        for side, x in (("east", V.nx - 1 + 4), ("west", -4)):
            if side not in edges:                             # a quarter-turn board's west side is a seam
                continue
            st = edges[side]
            out.append((x, z, float(np.interp(z, [p[0] for p in st], [p[1] for p in st]))))
    for x in x_range:
        st = edges["back"]
        out.append((x, V.nz - 1 + 4, float(np.interp(x + X0, [p[0] for p in st], [p[1] for p in st]))))
    P.append(np.array(out, float).reshape(-1, 3))
    P = np.vstack(P)
    keep = [True] * len(P)                                    # crest and edge points never land on laid ground
    for j, (x, z, _y) in enumerate(P):
        i, k = int(round(x)), int(round(z))
        if 0 <= i < V.nx and 0 <= k < V.nz and laid[i, k] and j >= len(pts):
            keep[j] = False
    return P[np.array(keep)]


def basin_points(basins):
    """A bowl with a wandering rim: the floor, and rings at a quarter, a half, three quarters and the whole radius,
    rising toward the rim; stretched one way and turned, each ring point's distance varied round it."""
    pts = []
    for j, (x, z, bed, r, _w) in enumerate(basins):
        stretch, turn = (1.35, 30 + 50 * j)
        ph = [1.3 + j, 2.9 + 2 * j, 0.7 + 3 * j]
        pts.append((x, z, bed))
        for frac, rise, n in ((0.25, 0.3, 7), (0.5, 1.0, 11), (0.75, 2.2, 14), (1.0, 4.0, 18)):
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False) + 0.4 * frac:
                wob = 1 + 0.18 * math.sin(2 * a + ph[0]) + 0.12 * math.sin(3 * a + ph[1]) + 0.07 * math.sin(5 * a + ph[2])
                u, v = frac * r * wob * stretch * math.cos(a), frac * r * wob * math.sin(a) / stretch ** 0.5
                t = math.radians(turn)
                pts.append((x + u * math.cos(t) - v * math.sin(t), z + u * math.sin(t) + v * math.cos(t), bed + rise))
    return np.array(pts, float)


def with_basins(V, P, basins):
    """The basins' bowls take over from the points inside them."""
    if not basins:
        return P
    B = basin_points(basins)
    B = np.column_stack([B[:, 0] - V.x0, B[:, 1] - V.z0, B[:, 2]])
    near = []
    for x, z, _y in P:
        inside = any(math.hypot(x - (bx - V.x0), z - (bz - V.z0)) < 0.8 * r for bx, bz, _b, r, _w in basins)
        near.append(not inside)
    return np.vstack([P[np.array(near)], B])


def knoll_points(V, knolls):
    """Knolls: single mesh points that lift a plane the mesh would leave flat."""
    return np.array([(x - V.x0, z - V.z0, y) for x, z, y in knolls], float).reshape(-1, 3)


def turned(V, P, sym=None):
    """The mesh sees the rest of the board: the points on the drawn side of every seam, and each image of them
    under the board's operation (`sym.Sym.turn_points`; left out, the half turn). Grid coordinates in and out."""
    X0, Z0 = V.x0, V.z0
    if sym is None:
        from .road import _half
        sym = _half(V)
    P = P[sym.drawn(P[:, 0] + X0, P[:, 1] + Z0)]
    out = [P]
    for x, z in sym.turn_points(P[:, 0] + X0, P[:, 1] + Z0):
        out.append(np.column_stack([x - X0, z - Z0, P[:, 2]]))
    return np.vstack(out)


def mesh_fill(cv, P, laid, crests, white):
    """The land where nothing is laid yet, from the triangles of the mesh points; eased toward a smoothed surface away
    from what is laid, so the triangles' edges do not show. Land within `white` of a crest is the mountains' stage."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    V = cv.V
    tri_f = LinearNDInterpolator(P[:, :2], P[:, 2])
    near_f = NearestNDInterpolator(P[:, :2], P[:, 2])
    I, K = np.meshgrid(np.arange(V.nx), np.arange(V.nz), indexing="ij")
    f = tri_f(I, K)
    f = np.where(np.isnan(f), near_f(I, K), f)
    h = V.top()
    f = np.where(laid, h, f)
    smooth = ndi.gaussian_filter(f, 1.0)                      # little easing: the facets stay, stray blocks go
    dist = ndi.distance_transform_edt(~laid)
    w = np.clip((dist - 1) / 4, 0, 1) * 0.6                   # 0 against laid ground
    target = np.round(f * (1 - w) + smooth * w).astype(int)

    def lay():
        n = 0
        for i, k in zip(*np.nonzero(~laid)):
            y = int(target[i, k])
            if y > h[i, k]:
                V.a[i, h[i, k] + 1:y + 1, k] = A.TERRAIN
                n += 1
        return n
    cv.step("the land from the mesh", lay)
    C = crest_points(crests, 1.0)
    cm = np.zeros((V.nx, V.nz), bool)
    for x, z, _y in C:
        i, k = int(round(x)) - V.x0, int(round(z)) - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz:
            cm[i, k] = True
    wm = (ndi.distance_transform_edt(~cm) <= white) & ~laid
    mesh_id, peak_id = STAGE_ID["mesh"], STAGE_ID["peaks"]
    for i, k in zip(*np.nonzero(wm)):
        col = cv.stage[i, :, k]
        col[col == mesh_id] = peak_id


def bowl(V, laid, basins, sym=None):
    """The land within 1.4 basin radii eased strongly (cut or filled), only where nothing was laid before the mesh.
    On a symmetric board the easing reads the whole board, so a basin across a seam is eased as one bowl."""
    h = V.top().astype(float)
    if sym is not None:
        sm = sym.drawn_slice(ndi.gaussian_filter(sym.whole(h, V.x0, V.z0, -1.0), 2.2), V.x0, V.z0, V.nx, V.nz)
    else:
        sm = ndi.gaussian_filter(h, 2.2)
    X, Z = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
    n = 0
    for x, z, _bed, r, _w in basins:
        dd = np.hypot(X - x, Z - z)
        w = np.clip(1.4 - dd / r, 0, 1) * 0.9
        for i, k in zip(*np.nonzero((w > 0) & ~laid)):
            y = int(round(h[i, k] * (1 - w[i, k]) + sm[i, k] * w[i, k]))
            hy = int(h[i, k])
            if y > hy:
                V.a[i, hy + 1:y + 1, k] = A.TERRAIN
            elif y < hy:
                V.a[i, y + 1:, k] = A.AIR
            n += int(y != hy)
    return n


def tidy(V, st):
    """Single-block spikes and pits in the land the passes and the mesh made: a column above all four neighbours is
    cut to the highest of them, one below all four filled to the lowest. Paths, flat areas and the middle stay."""
    ids = [STAGE_ID[k] for k in ("first pass", "mesh", "peaks", "cave")]
    n = 0
    for _ in range(2):
        h = V.top().astype(int)
        ts = st[np.arange(V.nx)[:, None], h, np.arange(V.nz)[None, :]]
        Pd = np.pad(h, 1, mode="edge")
        nb = np.stack([Pd[:-2, 1:-1], Pd[2:, 1:-1], Pd[1:-1, :-2], Pd[1:-1, 2:]])
        hi, lo = nb.max(0), nb.min(0)
        ok = np.isin(ts, ids) & ~(V.a == A.WATER).any(axis=1) & ~(V.a == A.PATH).any(axis=1)
        for i, k in zip(*np.nonzero(ok & (h > hi))):
            V.a[i, hi[i, k] + 1:h[i, k] + 1, k] = A.AIR
            st[i, hi[i, k] + 1:h[i, k] + 1, k] = 0
            n += 1
        for i, k in zip(*np.nonzero(ok & (h < lo))):
            V.a[i, h[i, k] + 1:lo[i, k] + 1, k] = A.TERRAIN
            st[i, h[i, k] + 1:lo[i, k] + 1, k] = ts[i, k]
            n += 1
    return n
