"""Step 2, the flat areas: each a lofted fabric at its height, the middle section, and the stepped face round a
cave's mouth in a wall. Also the places' marker pillars."""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage as ndi

from pgmvox.ground import arceon as A

from .road import road_cols


def fabric_world(F, u, v):
    a = math.radians(F["turn"])
    return F["cx"] + u * math.cos(a) - v * math.sin(a), F["cz"] + u * math.sin(a) + v * math.cos(a)


def fabric_frames(F, base):
    """A fabric's frames in world clicks: (u, v, height over the base) turned round its centre."""
    out = []
    for fr in F["frames"]:
        pts = []
        for u, v, dh in fr:
            x, z = fabric_world(F, u, v)
            pts.append((x, round(base + dh), z))
        out.append(np.array(pts, float))
    return out


def flat_frames(F):
    if "fr" in F:                                            # frames given in world clicks (the middle, a mouth)
        return [np.array(f, float) for f in F["fr"]]
    return fabric_frames(F, F["base"])


def lay_flat(cv, F):
    """A flat area lofted over everything but the path, the columns it missed inside its outline filled to their
    neighbours' height (inside its closed outline too, unless it says "fill": false). Returns its mask and frames.

    A piece of `pgmvox.ground.shaped` (a flat over an outline, a cliff's riser, a wall's face) gives `chains`, each
    lofted on its own in the one step; a `keep` outline, which no loft spills more than a block past and whose
    every column is the flat's; and `designed`, which marks its face in the canvas's `designed` mask."""
    V = cv.V
    chains = F.get("chains") or [flat_frames(F)]
    hb = V.top().copy()
    road_m = road_cols(V)
    skip, keep = road_m, None
    if F.get("keep") is not None:
        from pgmvox.geom.shapes import inside
        I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
        keep = inside(I, K, F["keep"])
        skip = road_m | ~ndi.binary_dilation(keep, iterations=1)
    cv.step(f"the {F['name']} flat area",
            lambda: sum(A.loft(V, fr, A.TERRAIN, down=True, per_block=4, skip_cols=skip) for fr in chains))
    changed = V.top() != hb
    m = ndi.binary_closing(changed | (road_m & ndi.binary_dilation(changed, iterations=3)), iterations=1)
    if keep is not None:
        m |= keep
    if F.get("fill", True):                                  # a ring (a pit's side) says "fill": false: its middle stays
        m = ndi.binary_fill_holes(m)
    m = m & ~road_m
    h = V.top()
    if changed.any():
        _d, idx = ndi.distance_transform_edt(~changed, return_indices=True)
        for i, k in zip(*np.nonzero(m & ~changed)):
            y = h[idx[0][i, k], idx[1][i, k]]
            V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
    if F.get("designed"):
        from pgmvox.ground.shaped import face_cells
        cv.design([c for ch in chains for c in face_cells(ch)])
    return m, [f for ch in chains for f in ch]


def wall_frames(m, rng):
    """The face round a cave's mouth in a wall: rows from the foot inward, rising 3 within 1.5 blocks, then 2, then
    1, the ends of each row lower so the face rounds off into the slopes beside it; spans drawn so no two faces are
    alike. The hill behind is the mesh's (caves.mouth_points)."""
    fx, fz = m["face"]
    L = math.hypot(fx, fz)
    fx, fz = fx / L, fz / L
    wx, wz = -fz, fx
    x0, z0 = m["at"]
    y0 = m["y"]
    rows = [(0, 5.5, 0, 0), (1.5, 6.5, 3, 1), (3.0, 7.5, 5, 2), (5.0, 8.0, 6, 3)]
    out = []
    for t, span, dc, de in rows:
        sa, sb, off = span * rng.uniform(0.8, 1.25), span * rng.uniform(0.8, 1.25), rng.uniform(-1, 1)
        out.append([(x0 - fx * t + wx * u, y0 + dh, z0 - fz * t + wz * u) for u, dh in ((-sa, de), (off, dc), (sb, de))])
    return out


def mark_places(V, places, floor):
    """Each place as a 3 x 3 pillar up to its height; a marker never replaces the path or ground."""
    for name, (x, z, y) in places.items():
        i, k = x - V.x0, z - V.z0
        mat = A.MONUMENT if name.startswith("monument") else {"spawn": A.SPAWN}.get(name, A.MARK)
        box = V.a[i - 1:i + 2, floor + 1:y + 1, k - 1:k + 2]
        box[box == A.AIR] = mat


def clear_marks(V):
    V.a[np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN))] = A.AIR


def markers(V, places):
    """Each monument (a place named "monument", "monument 2", ...) floating three high, its bottom 4 over the
    ground; the spawn pad 5 x 5 on the ground. A capture-the-wool board has no monument."""
    names = ["monument"] + sorted(n for n in places if n.startswith("monument") and n != "monument") + ["spawn"]
    for nm in names:
        if nm not in places:
            continue
        x, z, _ = places[nm]
        i, k = x - V.x0, z - V.z0
        g = (V.a[i, :, k] != 0) & (V.a[i, :, k] != A.WATER)
        y = int(np.max(np.nonzero(g)[0]))
        if nm.startswith("monument"):
            V.a[i, y + 4:y + 7, k] = A.MONUMENT
        else:
            V.a[i - 2:i + 3, y, k - 2:k + 3] = A.SPAWN
