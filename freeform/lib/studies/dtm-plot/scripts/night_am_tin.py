"""The original Alpine Mining lofted again from triangles, and what both maps do at their edges.

    python night_am_tin.py       # night/renders/am-tin-*.png, edges-readings.txt

Alpine Mining has no road to loft from (its path is a one-block gravel line), so its blue half, z 80..320, is
lofted with frames straight across the board, edge to edge, every 4 +- 1 blocks, clicked where they cross the
edges of a TIN of its bare ground, in four lofts along z.

The edge readings, for a board's two side edges: how much the ground falls toward the edge (the median of the top
3 blocks in from the edge less the top 15 in: negative falls away, positive rises to the edge), how much of the
band within 10 of the edge is hillside or cliff (slope over 1/4), and how often the edge column is the highest within
10 blocks of it (a peak cut off by the map's edge, the silhouette Alpine Mining II has).
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_amii_tin as TN
import night_blocks as NB
import night_board4 as B4
import night_common as C
import night_read as RD
import night_terrain as T

A = C.A
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def bare(name):
    G, R = C.reference_grid(name)
    terr = G.g["terr"].astype(float)
    land = terr >= 0
    idx = ndi.distance_transform_edt(~land, return_distances=False, return_indices=True)
    t = terr[idx[0], idx[1]]
    struct = ndi.binary_dilation(G.struct, iterations=3)
    return G, t, struct, land


def edges(h, land=None, band=10):
    """The edge readings over the two side edges (the first axis's ends) of h [x, z]."""
    h = h.astype(float)
    nx, nz = h.shape
    land = np.ones(h.shape, bool) if land is None else land
    gx, gz = np.gradient(ndi.gaussian_filter(h, 1.0))
    sl = np.hypot(gx, gz)
    falls, steep, cut = [], [], []
    for side in (0, 1):
        idx = (lambda d: d) if side == 0 else (lambda d: nx - 1 - d)
        rows = [k for k in range(nz) if land[idx(0), k] and land[idx(15), k]]
        falls += [h[idx(3), k] - h[idx(15), k] for k in rows]
        bandm = np.zeros(h.shape, bool)
        if side == 0:
            bandm[:band] = True
        else:
            bandm[-band:] = True
        steep.append(float(np.mean(sl[bandm & land] > 0.25)))
        cut += [h[idx(0), k] >= max(h[idx(d), k] for d in range(1, band)) for k in rows]
    return dict(fall=float(np.median(falls)), steep=float(np.mean(steep) * 100), cut=float(np.mean(cut) * 100))


def frames_across(tin, z0, z1, x0, x1, spacing, rng):
    frames, z = [], z0
    while z <= z1:
        zc = min(z, z1 - 2.0, tin.z0 + tin.g.shape[1] - 1.01)
        a, b = (x0 + 0.01, zc), (x1 - 0.01, zc)
        cr, L = tin.crossings(a, b)
        cr = [c for c in cr if 1.0 < c < L - 1.0]
        if len(cr) > 48:
            cr = list(np.array(cr)[np.linspace(0, len(cr) - 1, 48).round().astype(int)])
        pts = [(a[0], round(tin.height(*a)), z)]
        for c in cr:
            pts.append((a[0] + c, round(tin.height(a[0] + c, zc)), z))
        pts.append((b[0], round(tin.height(*b)), z))
        frames.append(np.array(pts, float))
        z += spacing + rng.uniform(-1, 1)
    return frames


def main():
    G, t, struct, land = bare("am")
    Z0, Z1 = 80, 320
    i0, i1 = Z0 - G.z0, Z1 - G.z0
    truth = t[i0:i1 + 1, :].T.copy()                  # [x, z]
    st = struct[i0:i1 + 1, :].T
    X0 = G.x0
    nx, nz = truth.shape
    TV = A.Volume(x0=X0, z0=Z0, nx=nx, nz=nz, ny=80)
    for i in range(nx):
        for k in range(nz):
            TV.a[i, :int(truth[i, k]) + 1, k] = A.TERRAIN
    NB.studio_iso(TV.a, os.path.join(C.RENDERS, "am-tin-truth.png"), x0=X0, z0=Z0, corner="se", scale=3, ymin=0,
                  title="Alpine Mining (the first map), its blue half, bare: the answer key")
    say(f"Alpine Mining's blue half, z {Z0}..{Z1}, x {X0}..{X0 + nx - 1}")
    coh, ang = TN.shards(truth, ~st)
    say(f"   the answer key: relief coherence {coh:.2f} at {ang:+.0f} degrees; edges: " +
        ", ".join(f"{k} {v:.0f}" for k, v in edges(truth).items()))
    for budget in (150, 300):
        tin = TN.TIN(truth, X0, Z0, budget, st)
        rng = np.random.default_rng(0)
        V = A.Volume(x0=X0, z0=Z0, nx=nx, nz=nz, ny=80)
        J = A.BlockJournal(V)
        J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
        cuts = np.linspace(Z0, Z1, 5)
        plan = []
        for a, b in zip(cuts[:-1], cuts[1:]):
            fr = frames_across(tin, a, b + 2, X0, X0 + nx - 1, 4, rng)
            plan.append(fr)
            J.step(f"loft z {a:.0f}-{b:.0f}", lambda fr=fr: A.loft(V, fr, A.TERRAIN, down=True), intent="terrain")
        J.step("gap fill", lambda: B4._gaps(V), intent="terrain")
        h = V.top()
        err = np.abs(h - truth)[~st]
        c2, a2 = TN.shards(h, ~st)
        clicks = [len(f) for fr in plan for f in fr]
        say(f"   TIN {budget}: 4 lofts, {len(clicks)} frames, clicks a frame median {np.median(clicks):.0f} | error mean "
            f"{err.mean():.1f}, within 1 {np.mean(err <= 1) * 100:.0f}% | relief coherence {c2:.2f} at {a2:+.0f} | "
            f"edges: " + ", ".join(f"{k} {v:.0f}" for k, v in edges(h).items()))
        NB.studio_iso(V.a, os.path.join(C.RENDERS, f"am-tin-{budget}.png"), x0=X0, z0=Z0, corner="se", scale=3, ymin=0,
                      title=f"Alpine Mining lofted again: 4 lofts, frames across the board clicked at a {budget}-vertex "
                            f"TIN's edges")
    # the same edge readings over Alpine Mining II and the night's own designs
    say("")
    say("== the edge readings: fall to the edge (negative falls away), % hillside within 10, % edge rows a cut-off peak")
    for name in ("amii", "am"):
        G2, t2, s2, l2 = bare(name)
        mid = -18 if name == "amii" else 72
        hz = t2[(mid + 8 - G2.z0):, :].T if name == "amii" else t2[(mid + 8 - G2.z0):, :].T
        say(f"   {('Alpine Mining II' if name == 'amii' else 'Alpine Mining'):24s} " +
            ", ".join(f"{k} {v:.0f}" for k, v in edges(hz).items()))
    with open(os.path.join(C.RENDERS, "edges-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
