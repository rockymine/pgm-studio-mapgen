"""Design 16 with the studio's noise landforms laid on the mesh's unlaid ground: does the loft combine with noise?

    python combine16.py none        # the control: the hook in place, nothing added (must give design 16's checks)
    python combine16.py crests      # studio Ridges along design 16's crest lines, roughened, one with a plateau top
    python combine16.py ground      # studio Hills on the unlaid ground away from every laid thing
    python combine16.py both        # the two together, stamped on after the mesh
    python combine16.py mesh        # the two fed to the mesh as points instead, so the mesh carries them

Writes `renders/design16-combine/<variant>-*.png` (height-line maps, and pgmvox isometric views of the whole board in
stage colours) and `<variant>.txt` (every check design 16 prints, plus the terrain score's row).

**Where the noise may go.** Only on columns whose top block the mesh or the crests made. Its weight is 0 within
`NEAR` blocks of anything laid (the road, the flat areas, the first pass, the middle, the cave faces, the lake) and
climbs to 1 by `FULL` blocks, so the loft's ground round the road and the places is untouched. It also fades out
toward the seam, so the middle still survives the rotation.

**What the noise is.** The studio's own formulas (pgm-studio `src/PgmStudio.Geom/Relief`): a Ridge is
`rise * (1 - across^2)` with its foot wandering by fractal noise (`Landforms.Ridge`); a Hill is
`rise * (1 - e^power)` (`Modifiers.MoundChange`), power under 1 a peak and over 2 a plateau. pgmvox's fbm and ridged
noise stand in for the studio's ValueNoise, so the shapes match but not the exact grain.

**When it runs.** After the mesh (step 7) and before the single blocks are evened (7a), so the tidy, the caves, the
rocks, the water and the painted paths all run on the combined ground and report as they do on design 16.
"""
from __future__ import annotations

import contextlib
import io
import os
import sys

import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if "textured" not in sys.modules:                   # the textured renderer is on the author's machine only
    import types
    _tx = types.ModuleType("textured")
    _tx.shoot_blocks = _tx.shoot = lambda *a, **k: None
    sys.modules["textured"] = _tx

import design11 as D11  # noqa: E402
import design13 as D13  # noqa: E402
import design16 as D16  # noqa: E402
from pgmvox.geom import noise  # noqa: E402
from pgmvox.geom.noise import smoothstep  # noqa: E402
from pgmvox.geom.shapes import ellipse_distance, polyline  # noqa: E402

A = D11.A
X0, Z0 = D11.X0, D11.Z0
OUT = os.path.join(HERE, "..", "renders", "design16-combine")
NEAR, FULL = 3.0, 10.0          # the noise's weight: 0 within NEAR of laid ground, 1 from FULL out
SEAM_NEAR, SEAM_FULL = 6.0, 18.0

D11.STAGES["noise"] = (35, 13)  # green wool: blocks the noise added, so they can be told from the loft's
D11.STAGE_ID["noise"] = len(D11.STAGES)

# Ridges along the crests (design 16's CRESTS, x z y, running in from past the board's edge): half width, rise at the
# outer end and the inner end, and the power of the cross-section (2 is the studio's Ridge; 4 a broad, flat top)
RIDGES = [
    dict(crest=0, half=12, rise=(22, 8), power=2.0),
    dict(crest=1, half=11, rise=(18, 6), power=2.0),
    dict(crest=2, half=14, rise=(14, 6), power=4.0),        # a plateau: a broad flat top a tree can stand on
    dict(crest=3, half=13, rise=(24, 9), power=2.0),
    dict(crest=4, half=11, rise=(20, 7), power=1.2),        # a sharper peak
]
# Hills on the unlaid ground: (x, z, rx, rz, turn, rise, power), placed where the weight is 1
HILLS = [
    (-36, 70, 9, 6, 30, 9, 0.9),        # a peaked knoll on the west slope beside the climb
    (40, 140, 10, 7, -20, 8, 3.0),      # a small plateau at the back-east
    (-30, 116, 8, 5, 70, 5, 1.6),       # a rounded hill west of the road behind the monument
    (42, 84, 7, 6, 10, 6, 1.0),         # a peak on the east slope between the village and the monument
]


def weight(st_top, h):
    """0 on and near laid ground, 1 far from it; 0 toward the seam; and nothing on the lake."""
    open_ = np.isin(st_top, [D11.STAGE_ID["mesh"], D11.STAGE_ID["peaks"]])
    laid = ~open_
    for bx, bz, *_ in D16.BASINS:
        I, K = np.meshgrid(np.arange(h.shape[0]) + X0, np.arange(h.shape[1]) + Z0, indexing="ij")
        laid |= np.hypot(I - bx, K - bz) < 12
    d = ndi.distance_transform_edt(~laid)
    k = np.arange(h.shape[1])[None, :] + Z0
    return smoothstep(NEAR, FULL, d) * smoothstep(SEAM_NEAR, SEAM_FULL, k.astype(float)) * open_


def ridges(X, Z):
    out = np.zeros(X.shape)
    for j, r in enumerate(RIDGES):
        line = D16.CRESTS[r["crest"]]
        pts = [(x, z) for x, z, _y in line]
        d, s = _dist_along(X, Z, pts)
        wander = 0.5 + 0.5 * noise.fbm(X.shape, 10, 2, seed=40 + j)            # the studio's foot wander
        across = d / r["half"] * (1 + 0.35 * wander)
        rise = r["rise"][0] + (r["rise"][1] - r["rise"][0]) * s
        ch = np.where(across < 1, rise * (1 - np.clip(across, 0, 1) ** r["power"]), 0)
        out = np.maximum(out, ch)
    rough = noise.ridged(X.shape, 7, 3, seed=77)                                # broken ground on the high flanks
    return out + 2.5 * rough * smoothstep(1, 6, out)


def hills(X, Z):
    out = np.zeros(X.shape)
    for j, (x, z, rx, rz, turn, rise, power) in enumerate(HILLS):
        e = ellipse_distance(X, Z, (x, z), rx, rz, angle=turn) + 0.12 * noise.fbm(X.shape, 5, 2, seed=60 + j)
        out = np.maximum(out, np.where(e < 1, rise * (1 - np.clip(e, 0, 1) ** power), 0))
    return out


def _dist_along(X, Z, pts):
    """Distance from a polyline, and the share of its length (0 at its first point) of the nearest point."""
    P = np.array(pts, float)
    seg = np.diff(P, axis=0)
    L = np.hypot(seg[:, 0], seg[:, 1])
    cum = np.concatenate([[0], np.cumsum(L)])
    best = np.full(X.shape, np.inf)
    share = np.zeros(X.shape)
    for i, ((ax, az), (sx, sz), l) in enumerate(zip(P[:-1], seg, L)):
        t = np.clip(((X - ax) * sx + (Z - az) * sz) / max(l * l, 1e-9), 0, 1)
        d = np.hypot(X - ax - t * sx, Z - az - t * sz)
        nearer = d < best
        best = np.where(nearer, d, best)
        share = np.where(nearer, (cum[i] + t * l) / cum[-1], share)
    return best, share


def mesh_hook(report):
    """The noise as mesh points: every 2 blocks on open ground, at the mesh's own surface plus the change there.
    The crest points on open ground give way to them, so the mesh does not pull a pit between the two."""
    import design12 as D12
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    _mp = D12.mesh_points

    def mesh_points(V, laid, step=3):
        P = _mp(V, laid, step)
        lake = np.zeros(laid.shape, bool)
        I, K = np.meshgrid(np.arange(V.nx), np.arange(V.nz), indexing="ij")
        for bx, bz, *_ in D16.BASINS:
            lake |= np.hypot(I + X0 - bx, K + Z0 - bz) < 12
        d = ndi.distance_transform_edt(~(laid | lake))
        w = smoothstep(NEAR, FULL, d) * smoothstep(SEAM_NEAR, SEAM_FULL, (K + Z0).astype(float))
        X, Z = I + X0, K + Z0
        ch = np.maximum(ridges(X, Z), hills(X, Z)) * w
        base_f = LinearNDInterpolator(P[:, :2], P[:, 2])
        sel = (w > 0.05) & (I % 2 == 0) & (K % 2 == 0)
        ii, kk = I[sel], K[sel]
        base = base_f(ii, kk)
        base = np.where(np.isnan(base), NearestNDInterpolator(P[:, :2], P[:, 2])(ii, kk), base)
        Q = np.column_stack([ii, kk, base + ch[sel]])
        Q = Q[ch[sel] > 0.5]
        inb = (P[:, 0] >= 0) & (P[:, 0] < V.nx) & (P[:, 1] >= 0) & (P[:, 1] < V.nz)
        pi = np.clip(np.round(P[:, 0]).astype(int), 0, V.nx - 1)
        pk = np.clip(np.round(P[:, 1]).astype(int), 0, V.nz - 1)
        drop = inb & (w[pi, pk] > 0.05) & (ch[pi, pk] > 0.5)
        report.append(f"noise (mesh): {len(Q)} points added at up to {float((Q[:, 2] - base[ch[sel] > 0.5]).max()):.0f} "
                      f"over the mesh, {int(drop.sum())} mesh points on open ground given way")
        return np.vstack([P[~drop], Q])
    D12.mesh_points = mesh_points


def make_hook(variant, report):
    def mountains(shots):
        name, a, _m, st = shots[-1]
        V = A.Volume(x0=X0, z0=Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
        st = st.copy()
        h = V.top().astype(int)
        st_top = st[np.arange(V.nx)[:, None], h, np.arange(V.nz)[None, :]]
        X, Z = np.meshgrid(np.arange(V.nx) + X0, np.arange(V.nz) + Z0, indexing="ij")
        ch = np.zeros(X.shape)
        if variant in ("crests", "both"):
            ch = np.maximum(ch, ridges(X, Z))
        if variant in ("ground", "both"):
            ch = np.maximum(ch, hills(X, Z))
        w = weight(st_top, h)
        add = np.round(ch * w).astype(int)
        add = np.minimum(add, V.ny - 2 - h)
        n = 0
        for i, k in zip(*np.nonzero(add > 0)):
            V.a[i, h[i, k] + 1:h[i, k] + 1 + add[i, k], k] = A.TERRAIN
            st[i, h[i, k] + 1:h[i, k] + 1 + add[i, k], k] = D11.STAGE_ID["noise"]
            n += 1
        report.append(f"noise ({variant}): {n} columns raised, by up to {int(add.max())} (mean {add[add > 0].mean() if n else 0:.1f}); "
                      f"weight 1 on {int((w >= 0.999).sum())} columns, over 0 on {int((w > 0).sum())}")
        shots.append(("7m the noise landforms", V.a.copy(), [], st))
    return mountains


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "both"
    sys.argv = sys.argv[:1]                         # the design scripts take argv[1] as a world to write: never here
    report = []
    out = os.path.join(OUT, variant)
    os.makedirs(out, exist_ok=True)
    D16.OUTDIR = out
    shots_seen = []
    _top_map = D11.top_map

    def top_map(a, path, title, marks, s=6):
        shots_seen.append((title, a.copy()))
        return _top_map(a, path, title, marks, s)
    D11.top_map = top_map
    _bo = D11.blocks_of
    stage_seen = {}

    def blocks_of(a, stage):
        stage_seen.setdefault("all", []).append((a, stage))
        return _bo(a, stage)
    D11.blocks_of = blocks_of
    _main13 = D13.main
    if variant == "mesh":
        mesh_hook(report)

    def main13():
        if variant not in ("none", "mesh"):
            D13.AFTER_BUILD = [make_hook(variant, report)] + D13.AFTER_BUILD
        _main13()
    D13.main = main13
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        D16.main()
    text = buf.getvalue()
    # the terrain score's reading of the finished ground (rocks, water and markers left out), as G/7/8 were read
    import score_terrain as ST
    final = [s for s in shots_seen if s[0].startswith("8b")][0][1]
    solid = (final != 0) & (final != A.WATER) & (final != A.MONUMENT) & (final != A.SPAWN) & (final != A.STONE)
    hgt = np.where(solid.any(axis=1), final.shape[1] - 1 - np.argmax(solid[:, ::-1, :], axis=1), 0)
    road = (final == A.PATH).any(axis=1)
    water = (final == A.WATER).any(axis=1)
    m = ~road & ~water & (hgt > 0)
    r = ST.measure(hgt, m, None)
    from pgmvox.surface.terrain import slope_deg
    deg = slope_deg(hgt)
    extra = (f"terrain score reading (bare ground, rocks left out): "
             + ", ".join(f"{k} {float(v):.2f}" for k, v in r.items())
             + f"; over 45 degrees {100 * float((deg[m] > 45).mean()):.1f}%, highest ground {int(hgt[m].max())}, "
             f"median {int(np.median(hgt[m]))}")
    lines = report + [ln for ln in text.splitlines() if not ln.startswith("  painted path")] + [extra]
    open(os.path.join(OUT, f"{variant}.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    # pgmvox's isometric view of the whole board in stage colours, both halves joined
    from pgmvox.read import render as RR
    a_, st_ = [p for p in stage_seen["all"] if p[0].shape == final.shape][-1]
    whole = np.concatenate([a_[::-1, :, ::-1], a_], axis=2)
    wst = np.concatenate([st_[::-1, :, ::-1], st_], axis=2)
    ids, dat = _bo(whole, wst)
    ids[:, 0, :] = 0
    for corner in ("se", "nw"):
        p = os.path.join(out, f"iso-{corner}.png")
        RR.iso(ids.astype(np.uint8), dat, X0, Z0 - a_.shape[2], p, scale=3, corner=corner, ymin=8)
        RR.trim(p)


if __name__ == "__main__":
    main()
