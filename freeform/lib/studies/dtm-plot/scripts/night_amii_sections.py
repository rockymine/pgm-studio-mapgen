"""Alpine Mining II's green half lofted again section by section, the way the author says the map was made: a few
medium-to-large lofts round the main road, the frames clicked from the road's edge across to the board's edge,
each click taking the real ground's height. The real ground is the answer key: the error per section, and whether
the peaks keep their height and prominence, as the clicks per frame and the spacing change.

    python night_amii_sections.py        # night/renders/sections-*.png, sections-readings.txt

The road is laid through the knots read off the world, two blocks thick on its bed. The lofts: the road's north
side to the east edge and its south side to the west edge, each cut into three stretches along z (six lofts).
The river is not cut: the bare ground under the water is lofted as it stands, so the river's channel is part of it.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

import night_blocks as NB
import night_board as B
import night_board4 as B4
import night_common as C
import night_loft_lab as LAB
import night_mainroad as M
import night_read as RD
import night_terrain as T

A = C.A
X0, X1, Z0, Z1 = LAB.X0, LAB.X1, 40, 221
CUTS = [44, 100, 158, 218]
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def truth_grid(ref):
    i0, j0 = Z0 - ref.G.z0, X0 - ref.G.x0
    return ref.terr[i0:i0 + Z1 - Z0 + 1, j0:j0 + X1 - X0 + 1].T.copy()


def truth_volume(ref):
    g = truth_grid(ref).astype(int)
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=80)
    for i in range(V.nx):
        for k in range(V.nz):
            V.a[i, :g[i, k] + 1, k] = A.TERRAIN
    return V


def road_of(ref):
    """The main road through z 40..221: its centre line off the world and its knots."""
    G = ref.G
    raw, cl, wide, narrow = M.masks(G, C.reference_grid("amii")[1])
    main = M.anchored(G, wide, narrow, None, -18, 400)[0]
    ij = C.smooth_chain(main, 2.0)
    xz = np.column_stack([ij[:, 1] + G.x0, ij[:, 0] + G.z0])
    h = ndi.median_filter(G.hi[main[:, 0], main[:, 1]].astype(float), 9, mode="nearest")
    chain, _ = C.resample(np.column_stack([xz, h]))
    sel = (chain[:, 1] >= Z0) & (chain[:, 1] <= Z1)
    chain = chain[sel]
    idx = C.fit_knots(chain[:, :2], tol=1.0)
    knots = np.column_stack([chain[idx, 0], np.round(chain[idx, 2]), chain[idx, 1]])
    return chain, knots


def frames_side(ref, chain, side, zlo, zhi, spacing, points, rng, width=5):
    """Frames from the road's edge on one side straight across to that side's board edge, one every `spacing`
    (+-1) blocks along the road between zlo and zhi, up to `points` clicks where the real ground breaks."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(chain[:, :2], axis=0), axis=1))])
    t = np.gradient(chain[:, :2], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    want = 1 if side == "east" else -1
    nrm *= np.where(nrm[:, 0] * want >= 0, 1, -1)[:, None]
    d = np.array([float(want), 0.0])
    xe = X1 if side == "east" else X0
    frames, pos = [], 0.0
    while pos < s[-1]:
        i = min(int(np.searchsorted(s, pos)), len(chain) - 1)
        x, z, y = chain[i]
        if zlo <= z <= zhi:
            start = np.array([x, z]) + nrm[i] * (width / 2 + 0.5)
            L = abs(xe - start[0])
            if L >= 3:
                ds = np.arange(0, L + 1e-6, 0.5)
                prof = np.array([ref.ground(*(start + d * q)) for q in ds])
                prof[0] = math.floor(y)
                pick = LAB._breaks(ds, prof, 1.0, points)
                frames.append(np.array([(start[0] + d[0] * ds[q], prof[q], start[1]) for q in pick]))
        pos += spacing + rng.uniform(-1, 1)
    return frames


def build(ref, chain, knots, spacing, points, seed=0):
    rng = np.random.default_rng(seed)
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=80)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    B4.lay_road(V, J, "main", dict(knots=knots, width=5))
    skip = RD.road_cols(V)
    plan = []
    for side in ("east", "west"):
        for a, b in zip(CUTS[:-1], CUTS[1:]):
            fr = frames_side(ref, chain, side, a, b + 2, spacing, points, rng)
            if len(fr) >= 2:
                plan.append((f"{side} side, z {a}-{b}", fr))
                J.step(f"loft {side} z {a}-{b}", lambda fr=fr: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=skip),
                       intent="terrain")
    J.step("gap fill", lambda: B4._gaps(V), intent="terrain")
    return V, J, plan


def score(ref, V, plan):
    truth = truth_grid(ref)
    h = V.top()
    struct = ref.struct[Z0 - ref.G.z0:Z1 - ref.G.z0 + 1, X0 - ref.G.x0:X1 - ref.G.x0 + 1].T
    road = RD.road_cols(V)
    keep = ~struct & ~road
    err = (h - truth)[keep]
    S, _m, _h = B.surface(V)
    TS = T.Surface(truth.T.astype(int), np.ones(truth.T.shape, bool), np.zeros(truth.T.shape, bool),
                   np.zeros(truth.T.shape, bool), X0, Z0)
    pk_l = [p for p in T.peaks(S, S.land) if p["prominence"] >= 5]
    pk_t = [p for p in T.peaks(TS, TS.land) if p["prominence"] >= 5]
    match = []
    for p in pk_t:
        near = [q for q in pk_l if math.hypot(q["x"] - p["x"], q["z"] - p["z"]) <= 8]
        q = max(near, key=lambda q: q["prominence"]) if near else None
        match.append((p, q))
    sp = RD.spikes(h, mask=~road)
    wv = RD.waviness(h, keep)
    wt = RD.waviness(truth, keep)
    gr = RD.grooves(h, keep)
    gt = RD.grooves(truth, keep)
    return dict(mean=float(np.mean(np.abs(err))), p90=float(np.percentile(np.abs(err), 90)),
                within1=float(np.mean(np.abs(err) <= 1) * 100), bias=float(np.mean(err)), spikes=sp["spikes"],
                peaks=match, lap=(wv["lap4_p90"], wt["lap4_p90"]), groove=(gr["groove"], gt["groove"]),
                lofts=len(plan), clicks=sum(len(f) for _n, fr in plan for f in fr),
                frames=sum(len(fr) for _n, fr in plan))


def main():
    ref = LAB.Ref()
    chain, knots = road_of(ref)
    T_ = truth_volume(ref)
    NB.studio_iso(T_.a, os.path.join(C.RENDERS, "sections-truth.png"), x0=T_.x0, z0=T_.z0, corner="se", scale=3,
                  ymin=0, title="Alpine Mining II's bare ground, the green half z 40..221 (the answer key)")
    say(f"the green half z {Z0}..{Z1}, the main road's {len(knots)} knots read off the world; lofts: the road's two "
        f"sides, three stretches each (z cuts {CUTS})")
    for spacing, points in ((4, 3), (4, 5), (4, 9), (4, 15), (4, 25), (8, 9), (12, 9), (2, 9)):
        V, J, plan = build(ref, chain, knots, spacing, points)
        r = score(ref, V, plan)
        pk = "; ".join(f"truth y {p['y']:.0f} prom {p['prominence']:.0f} at ({p['x']},{p['z']}) -> "
                       + (f"y {q['y']:.0f} prom {q['prominence']:.0f}" if q else "gone")
                       for p, q in r["peaks"][:4])
        gap = next((row for row in J.rows if row.name == "gap fill"), None)
        say(f"frames every {spacing}, up to {points:2d} clicks: {r['lofts']} lofts, {r['frames']} frames, {r['clicks']} "
            f"clicks | error mean {r['mean']:.1f}, p90 {r['p90']:.0f}, within 1 {r['within1']:.0f}%, bias "
            f"{r['bias']:+.1f} | spikes {r['spikes']} | curvature p90 {r['lap'][0]:.1f} (truth {r['lap'][1]:.1f}) | "
            f"grooves {r['groove'][0]:.0f}% (truth {r['groove'][1]:.0f}%) | gap fill {gap.surface.raised if gap else 0}")
        say(f"    peaks: {pk}")
        if (spacing, points) in ((4, 5), (4, 15)):
            NB.studio_iso(V.a, os.path.join(C.RENDERS, f"sections-{spacing}x{points}.png"), x0=V.x0, z0=V.z0,
                          corner="se", scale=3, ymin=0,
                          title=f"lofted again: 6 lofts, frames every {spacing}, up to {points} clicks each")
            truth = truth_grid(ref)
            LAB.err_pic(V, truth, np.ones(truth.shape, bool),
                        os.path.join(C.RENDERS, f"sections-{spacing}x{points}-error.png"),
                        f"sections {spacing}x{points}", [f for _n, fr in plan for f in fr],
                        RD.spikes(V.top()), RD.seams(V))
    # stacking: the cheap base, and the back mountain lofted onto it on its own
    V, J, plan = build(ref, chain, knots, 4, 5)
    rng = np.random.default_rng(3)
    peak_frames = []
    for z in np.arange(186, 222, 4.0) + rng.uniform(-1, 1, 9):
        ds = np.arange(0, 57.5, 0.5)
        prof = np.array([ref.ground(X0 + q, z) for q in ds])
        pick = LAB._breaks(ds, prof, 1.0, 15)
        peak_frames.append(np.array([(X0 + ds[q], prof[q], z) for q in pick]))
    skip = RD.road_cols(V)
    J.step("loft the back mountain on top", lambda: A.loft(V, peak_frames, A.TERRAIN, down=True, skip_cols=skip),
           intent="peak")
    plan.append(("the back mountain", peak_frames))
    r = score(ref, V, plan)
    pk = "; ".join(f"truth y {p['y']:.0f} prom {p['prominence']:.0f} -> " + (f"y {q['y']:.0f} prom {q['prominence']:.0f}"
                   if q else "gone") for p, q in r["peaks"][:3])
    say(f"stacked: the 5-click base and one loft of {len(peak_frames)} frames (up to 15 clicks) over the back mountain: "
        f"{r['lofts']} lofts, {r['clicks']} clicks | error mean {r['mean']:.1f}, within 1 {r['within1']:.0f}% | spikes "
        f"{r['spikes']} | peaks: {pk}")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "sections-stacked.png"), x0=V.x0, z0=V.z0, corner="se", scale=3, ymin=0,
                  title="the 5-click base with the back mountain lofted onto it as a seventh loft")
    with open(os.path.join(C.RENDERS, "sections-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
