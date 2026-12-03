"""Landforms fed to the mesh: the studio's Ridges, Hills, Buttes and Spires as mesh points on the ground nobody laid.

    {"landforms": [{"op": "ridge", "crest": 0, "half": 12, "rise": [22, 8], "power": 2, "wander": 4},
                   {"op": "hill", "at": [-36, 70], "radius": [9, 6], "turn": 30, "rise": 9, "power": 0.9}]}

or, with the fading stated, `{"items": [...], "fade": [3, 10], "seam": [6, 18], "every": 2, "clear": 2}`.

The changes are pgmvox's (`ground.landform.change`, the studio's formulas); this module only puts them into step 6.
On open ground (the columns nothing laid before the mesh, inside the land, `clear` basin radii off every basin's
centre) a point every `every` grid blocks is added at the mesh's own height plus the change there. The change is
weighted 0 within `fade[0]` blocks of laid ground, 1 from `fade[1]` out, and faded in from the seam over `seam`.
The mesh points already on open ground where a landform stands give way, so the mesh does not pull a pit between
the two. The points are added before the knolls and the cave cover, and are turned with every other point, so each
image of the board carries the same landforms.

Stamped on after the mesh, the same landforms read as pasted lumps with a foot along a line; as points the mesh's
triangles carry them into the land (the DTM study's REFLECTION.md, section 6).
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from pgmvox.geom.noise import smoothstep
from pgmvox.ground import landform as LF

DEFAULTS = dict(fade=(3.0, 10.0), seam=(6.0, 18.0), every=2, clear=2.0, least=0.5, weight_least=0.05)


def load(raw):
    """A board's `landforms` key made whole: its items and the fading, or None where it has none."""
    if not raw:
        return None
    if isinstance(raw, list):
        raw = {"items": raw}
    out = dict(DEFAULTS)
    out.update({k: v for k, v in raw.items() if k != "items"})
    out["items"] = [dict(it) for it in raw["items"]]
    return out


def weight(V, laid, bd, seam, land=None):
    """How much of a landform stands on each column: 0 on and near laid ground and the basins, 1 from `fade[1]`
    out, faded in from the seam; 0 outside `land`."""
    lf = bd["landforms"]
    I, K = np.meshgrid(np.arange(V.nx), np.arange(V.nz), indexing="ij")
    lake = np.zeros(laid.shape, bool)
    for bx, bz, _bed, r, _w in bd["basins"]:
        lake |= np.hypot(I + V.x0 - bx, K + V.z0 - bz) < lf["clear"] * r
    d = ndi.distance_transform_edt(~(laid | lake))
    w = smoothstep(lf["fade"][0], lf["fade"][1], d)
    if seam is not None:
        off = (K + V.z0).astype(float)
        if seam.op == "cw":
            off = np.minimum(off, (I + V.x0).astype(float))
        w = w * smoothstep(lf["seam"][0], lf["seam"][1], off)
    if land is not None:
        w = w * land
    return w


def points(V, P, laid, bd, seam, land=None):
    """The mesh points with the landforms': `P` (grid coordinates, before the turned copies) less the points on
    open ground where a landform stands, and a point every `every` blocks there at the mesh's height plus the
    change. Returns (points, report line)."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    lf = bd["landforms"]
    I, K = np.meshgrid(np.arange(V.nx), np.arange(V.nz), indexing="ij")
    w = weight(V, laid, bd, seam, land)
    X, Z = I + V.x0, K + V.z0
    base_f = LinearNDInterpolator(P[:, :2], P[:, 2])
    near_f = NearestNDInterpolator(P[:, :2], P[:, 2])

    def base_at(ii, kk):
        b = base_f(ii, kk)
        return np.where(np.isnan(b), near_f(ii, kk), b)
    ground = None
    if any(it["op"] in ("butte", "spire") for it in lf["items"]):
        ground = base_at(I, K)
    crests = [[(x, z) for x, z, *_y in c] for c in bd["crests"]]
    ch = LF.changes(lf["items"], X, Z, ground, crests, bd["seeds"]["landforms"]) * w
    every = lf["every"]
    sel = (w > lf["weight_least"]) & (I % every == 0) & (K % every == 0)
    ii, kk = I[sel], K[sel]
    base = base_at(ii, kk)
    up = ch[sel] > lf["least"]
    Q = np.column_stack([ii, kk, base + ch[sel]])[up]
    inb = (P[:, 0] >= 0) & (P[:, 0] < V.nx) & (P[:, 1] >= 0) & (P[:, 1] < V.nz)
    pi = np.clip(np.round(P[:, 0]).astype(int), 0, V.nx - 1)
    pk = np.clip(np.round(P[:, 1]).astype(int), 0, V.nz - 1)
    drop = inb & (w[pi, pk] > lf["weight_least"]) & (ch[pi, pk] > lf["least"])
    most = float((Q[:, 2] - base[up]).max()) if len(Q) else 0.0
    line = (f"landforms fed to the mesh: {len(Q)} points added at up to {most:.0f} over the mesh, "
            f"{int(drop.sum())} mesh points on open ground given way")
    return np.vstack([P[~drop], Q]), line
