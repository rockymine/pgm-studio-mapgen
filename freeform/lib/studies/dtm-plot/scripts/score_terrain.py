"""Layout G (the first landscape attempt), design 7 and design 8 read by the same measures, with Alpine Mining II's bare
ground as the yardstick, and a score.

    python score_terrain.py      # renders/score-terrain.txt

Every measure is taken over terrain only: roads, water, the ground within 4 of a building and the markers are left
out. G is read on its own team's half, as the designs are halves.

    steps     neighbouring columns 2 or more apart, per 1,000 pairs
    creases   columns on a straight crease of 10+ blocks (the night study's reading), per 1,000 columns
    spikes    columns 2+ above all four neighbours, per 1,000 columns
    flat      the share of the land with a slope of 1 in 7 or less
    coherence how much the relief runs one way (0 none, 1 all one way): shards and streaks read high
    cliffs    the share of the land steeper than 55 degrees
    turning   the main road's median turn per 10 blocks, degrees
    sides     how often the main road changes the side it bends to, per 100 blocks

The score of a measure is how close it comes to Alpine Mining II's: the smaller value over the larger, 0 to 1. A
board's score is their mean, times 100. A measure where Alpine Mining II reads 0 (spikes) is shown but not scored. It is a yardstick, not a verdict: Alpine Mining II is one good map, not the
only good one, and the author's eye overrules it.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("REF_SCRATCH", os.path.join(os.environ.get("TEMP", "/tmp"), "amii-ref"))
os.makedirs(os.environ["REF_SCRATCH"], exist_ok=True)

import night_amii_tin as TN
import night_common as C
import night_design5 as D5
import night_read as RD
import seams7 as SM
from pgmvox.surface.terrain import slope_deg


def steps(h, m):
    h = h.astype(int)
    n = s = 0
    for a, b, ma, mb in ((h[1:], h[:-1], m[1:], m[:-1]), (h[:, 1:], h[:, :-1], m[:, 1:], m[:, :-1])):
        ok = ma & mb
        n += int(ok.sum())
        s += int(((np.abs(a - b) >= 2) & ok).sum())
    return 1000 * s / max(n, 1)


def measure(h, m, road_pts):
    keep = m.copy()
    keep[:3, :] = keep[-3:, :] = False
    keep[:, :3] = keep[:, -3:] = False
    cr = SM.crease_cells(h, ~m) & keep
    sp = RD.spikes(h, mask=m)
    coh, _ = TN.shards(h, keep)
    deg = slope_deg(h)
    out = dict(steps=steps(h, m), creases=1000 * cr.sum() / keep.sum(), spikes=1000 * sp["spikes"] / m.sum(),
               flat=D5.flat_share(h, keep), coherence=coh, cliffs=100 * float((deg[m] > 55).mean()))
    if road_pts is not None:
        r = C.measures(np.asarray(road_pts, float))
        out["turning"] = r.get("turn_median", r.get("turn10_median", np.nan))
        out["sides"] = r.get("inflections_per100", r.get("infl_per100", np.nan))
    return out


def amii():
    import night_mainroad as M
    G, R = C.reference_grid("amii")
    _raw, cl, wide, narrow = M.masks(G, R)
    terr = G.g["terr"].astype(int)
    land = (terr >= 0) & ~G.wet & ~G.bridge
    m = land & ~ndi.binary_dilation(G.struct, iterations=4) & ~ndi.binary_dilation(cl, iterations=1)
    roads = M.anchored(G, wide, narrow, None, -18, 400)
    ij = C.smooth_chain(roads[0], 2.0)
    pts = np.column_stack([ij[:, 1] + G.x0, ij[:, 0] + G.z0])
    return np.where(land, terr, 0).T, m.T, pts


def layout_g():
    sys.path.insert(0, HERE)
    import landscape as L
    H, river, _surface, roads, laid = L.ground()
    land = L.land()
    half = L.RED & land
    m = half & ~laid & ~ndi.binary_dilation(river, iterations=1)
    pts = [p for p in roads[0][1]]                       # the main road's smoothed centre line
    return np.where(land, H, 0), m, np.array([(x, z) for x, z in pts], float)


def design(mod):
    import importlib
    D = importlib.import_module(mod)
    if mod == "design7":
        S, road, _m = D.build()
        V = S.V
    else:
        bd, road, _m, _n = D.build()
        V = bd.V
    a = V.a
    solid = (a != 0) & (a != D.A.MONUMENT) & (a != D.A.SPAWN) & (a != D.A.STONE)
    h = np.where(solid.any(axis=1), a.shape[1] - 1 - np.argmax(solid[:, ::-1, :], axis=1), 0)
    m = ~RD.road_cols(V)
    c = road["c"]
    return h, m, c[:, [0, 2]]


def main():
    rows = {}
    for name, fn in (("Alpine Mining II", amii), ("layout G", layout_g), ("design 7", lambda: design("design7")),
                     ("design 8", lambda: design("design8"))):
        h, m, pts = fn()
        rows[name] = measure(h, m, pts)
        print(name, {k: round(float(v), 2) for k, v in rows[name].items()}, flush=True)
    ref = rows["Alpine Mining II"]
    keys = list(ref)
    lines = [f"{'':18s}" + "".join(f"{k:>11s}" for k in keys) + f"{'score':>8s}"]
    for name, r in rows.items():
        sc = []
        for k in keys:
            a, b = float(r[k]), float(ref[k])
            if np.isfinite(a) and np.isfinite(b) and max(abs(a), abs(b)) > 0 and abs(b) > 0:
                sc.append(min(abs(a), abs(b)) / max(abs(a), abs(b)))
        lines.append(f"{name:18s}" + "".join(f"{float(r[k]):11.2f}" for k in keys) + f"{100 * np.mean(sc):8.0f}")
    text = "\n".join(lines)
    print(text)
    with open(os.path.join(HERE, "..", "renders", "score-terrain.txt"), "w") as fh:
        fh.write(__doc__ + "\n" + text + "\n")


if __name__ == "__main__":
    main()
