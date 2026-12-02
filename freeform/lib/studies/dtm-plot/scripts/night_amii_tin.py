"""Alpine Mining II's ground compressed into triangles, and the triangles used to place the loft's clicks.

    python night_amii_tin.py      # night/renders/tin-*.png, tin-readings.txt

1. A triangulated irregular network (TIN) of the bare ground over the green half: start from the box's corners
   and its edges, and insert the column the surface misses most until a vertex budget is spent (Delaunay, by scipy).
   Its vertex count against its error is the terrain's own "fewest knots".
2. A straight frame across a TIN climbs in straight pieces and breaks exactly where it crosses a triangle's edge, so
   those crossings are its clicks: few on plain ground, more where the ground turns. The six lofts of
   `night_amii_sections` are clicked so, at several budgets, with frames heading for the board's edge or square to
   the road.
3. Every rebuild is read for the author's "shards": thin hill segments all running one way. The relief left once
   the ground is smoothed over 6 blocks is oriented by its structure tensor; the coherence says how strongly it
   lines up (0 none, 1 all one way) and the angle which way (0 degrees along x, the frames' heading).
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import Delaunay

import night_amii_sections as SEC
import night_blocks as NB
import night_board4 as B4
import night_common as C
import night_loft_lab as LAB
import night_read as RD

A = C.A
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


# ---------------------------------------------------------------- the TIN

class TIN:
    def __init__(self, grid, x0, z0, budget, struct=None):
        """grid [x, z] heights; greedy insertion of the worst-fitting column until `budget` vertices."""
        self.x0, self.z0 = x0, z0
        g = grid.astype(float)
        if struct is not None:                      # house foundations are not the ground's form
            g = ndi.median_filter(g, 3)
        nx, nz = g.shape
        self.g = g
        pts = [(0, 0), (nx - 1, 0), (0, nz - 1), (nx - 1, nz - 1)]
        for i in range(0, nx, 12):
            pts += [(i, 0), (i, nz - 1)]
        for k in range(0, nz, 12):
            pts += [(0, k), (nx - 1, k)]
        pts = list(dict.fromkeys(pts))
        X, Z = np.meshgrid(np.arange(nx), np.arange(nz), indexing="ij")
        allp = np.column_stack([X.ravel(), Z.ravel()]).astype(float)
        used = np.zeros(nx * nz, bool)
        for p in pts:
            used[p[0] * nz + p[1]] = True
        while True:
            P = np.array(pts, float)
            tri = Delaunay(P)
            fit = self._interp(tri, P, np.array([g[int(a), int(b)] for a, b in pts]), allp)
            err = np.abs(fit - g.ravel())
            err[used] = -1
            if len(pts) >= budget:
                break
            # insert several worst points per round, spread apart, to keep it quick
            order = np.argsort(-err)
            taken = []
            for j in order[:400]:
                if err[j] <= 0.5:
                    break
                a, b = divmod(int(j), nz)
                if all((a - c) ** 2 + (b - d) ** 2 > 36 for c, d in taken):
                    taken.append((a, b))
                if len(taken) >= max(1, min(40, (budget - len(pts)) // 4 + 1)):
                    break
            if not taken:
                break
            for a, b in taken:
                pts.append((a, b)); used[a * nz + b] = True
        self.P = np.array(pts, float)
        self.H = np.array([g[int(a), int(b)] for a, b in pts])
        self.tri = Delaunay(self.P)
        self.surface = self._interp(self.tri, self.P, self.H, allp).reshape(nx, nz)
        self.err = np.abs(self.surface - g)

    @staticmethod
    def _interp(tri, P, H, q):
        s = tri.find_simplex(q)
        T = tri.transform[s, :2]
        r = q - tri.transform[s, 2]
        b = np.einsum("ijk,ik->ij", T, r)
        w = np.column_stack([b, 1 - b.sum(axis=1)])
        v = H[tri.simplices[s]]
        out = (w * v).sum(axis=1)
        out[s < 0] = np.nan
        return out

    def height(self, x, z):
        q = np.array([[x - self.x0, z - self.z0]])
        return float(self._interp(self.tri, self.P, self.H, q)[0])

    def crossings(self, a, b):
        """Where the straight line a -> b (world x, z) crosses the TIN's edges: the distances along it."""
        A_, B_ = np.asarray(a, float) - [self.x0, self.z0], np.asarray(b, float) - [self.x0, self.z0]
        d = B_ - A_
        L = float(np.hypot(*d))
        out = []
        for s in self.tri.simplices:
            for u, v in ((s[0], s[1]), (s[1], s[2]), (s[2], s[0])):
                p, q = self.P[u], self.P[v]
                e = q - p
                den = d[0] * e[1] - d[1] * e[0]
                if abs(den) < 1e-9:
                    continue
                w = p - A_
                t = (w[0] * e[1] - w[1] * e[0]) / den
                r = (w[0] * d[1] - w[1] * d[0]) / den
                if 0 < t < 1 and 0 <= r <= 1:
                    out.append(t * L)
        return sorted(set(round(v, 2) for v in out)), L


# ---------------------------------------------------------------- shards

def shards(h, mask=None, sigma=6.0):
    """Orientation of the relief left after smoothing over `sigma`: (coherence 0..1, angle in degrees from x)."""
    h = h.astype(float)
    r = h - ndi.gaussian_filter(h, sigma)
    gx, gz = np.gradient(r)
    w = np.ones(h.shape) if mask is None else mask.astype(float)
    Jxx, Jzz, Jxz = (gx * gx * w).sum(), (gz * gz * w).sum(), (gx * gz * w).sum()
    lam1 = 0.5 * (Jxx + Jzz + math.sqrt((Jxx - Jzz) ** 2 + 4 * Jxz ** 2))
    lam2 = 0.5 * (Jxx + Jzz - math.sqrt((Jxx - Jzz) ** 2 + 4 * Jxz ** 2))
    coh = (lam1 - lam2) / (lam1 + lam2 + 1e-9)
    # the gradient's main direction; the ridges run square to it
    ang = 0.5 * math.degrees(math.atan2(2 * Jxz, Jxx - Jzz))
    ridge = (ang + 90) % 180
    return float(coh), float(ridge if ridge <= 90 else ridge - 180)


# ---------------------------------------------------------------- frames clicked at the TIN's edges

def frames_tin(tin, chain, side, zlo, zhi, spacing, rng, heading="edge", width=5, most=50):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(chain[:, :2], axis=0), axis=1))])
    t = np.gradient(chain[:, :2], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    want = 1 if side == "east" else -1
    nrm *= np.where(nrm[:, 0] * want >= 0, 1, -1)[:, None]
    xe = SEC.X1 if side == "east" else SEC.X0
    frames, pos = [], 0.0
    while pos < s[-1]:
        i = min(int(np.searchsorted(s, pos)), len(chain) - 1)
        x, z, y = chain[i]
        if zlo <= z <= zhi:
            start = np.array([x, z]) + nrm[i] * (width / 2 + 0.5)
            if heading == "edge":
                d = np.array([float(want), 0.0])
            else:                                   # square to the road, until the board's edge
                d = nrm[i]
            L = abs((xe - start[0]) / d[0]) if abs(d[0]) > 0.2 else 0
            end = start + d * L
            end[1] = np.clip(end[1], SEC.Z0, SEC.Z1)
            if L >= 3:
                cr, LL = tin.crossings(start, end)
                cr = [c for c in cr if 1.0 < c < LL - 1.0]
                if len(cr) > most - 2:
                    cr = list(np.array(cr)[np.linspace(0, len(cr) - 1, most - 2).round().astype(int)])
                pts = [(start[0], math.floor(y), start[1])]
                for c in cr:
                    p = start + (end - start) * (c / LL)
                    pts.append((p[0], round(tin.height(*p)), p[1]))
                pts.append((end[0], round(tin.height(*end)), end[1]))
                frames.append(np.array(pts, float))
        pos += spacing + rng.uniform(-1, 1)
    return frames


def build(ref, chain, knots, tin, spacing=4, heading="edge", peak=None, seed=0):
    rng = np.random.default_rng(seed)
    V = A.Volume(x0=SEC.X0, z0=SEC.Z0, nx=SEC.X1 - SEC.X0 + 1, nz=SEC.Z1 - SEC.Z0 + 1, ny=80)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    B4.lay_road(V, J, "main", dict(knots=knots, width=5))
    skip = RD.road_cols(V)
    plan = []
    for side in ("east", "west"):
        for a, b in zip(SEC.CUTS[:-1], SEC.CUTS[1:]):
            fr = frames_tin(tin, chain, side, a, b + 2, spacing, rng, heading)
            if len(fr) >= 2:
                plan.append((f"{side} z {a}-{b}", fr))
                J.step(f"loft {side} z {a}-{b}", lambda fr=fr: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=skip),
                       intent="terrain")
    if peak is not None:
        J.step("loft the back mountain on top", lambda: A.loft(V, peak, A.TERRAIN, down=True, skip_cols=skip),
               intent="peak")
        plan.append(("the back mountain", peak))
    J.step("gap fill", lambda: B4._gaps(V), intent="terrain")
    return V, J, plan


def peak_frames(ref, n=15):
    rng = np.random.default_rng(3)
    out = []
    for z in np.arange(186, 222, 4.0) + rng.uniform(-1, 1, 9):
        ds = np.arange(0, 57.5, 0.5)
        prof = np.array([ref.ground(SEC.X0 + q, z) for q in ds])
        pick = LAB._breaks(ds, prof, 1.0, n)
        out.append(np.array([(SEC.X0 + ds[q], prof[q], z) for q in pick]))
    return out


def main():
    ref = LAB.Ref()
    chain, knots = SEC.road_of(ref)
    truth = SEC.truth_grid(ref)
    struct = ref.struct[SEC.Z0 - ref.G.z0:SEC.Z1 - ref.G.z0 + 1, SEC.X0 - ref.G.x0:SEC.X1 - ref.G.x0 + 1].T
    keep = ~struct
    coh, ang = shards(truth, keep)
    say(f"the answer key: relief coherence {coh:.2f}, its ridges run at {ang:+.0f} degrees from x")
    say("")
    say("== the TIN: vertices against error (the bare ground, house foundations median-filtered out)")
    tins = {}
    for budget in (150, 300, 600, 1200):
        tin = TIN(truth, SEC.X0, SEC.Z0, budget, struct)
        tins[budget] = tin
        e = tin.err[keep]
        say(f"   {budget:5d} vertices ({len(tin.tri.simplices)} triangles): error mean {e.mean():.1f}, p90 "
            f"{np.percentile(e, 90):.1f}, within 1 {np.mean(e <= 1) * 100:.0f}%")
        V = A.Volume(x0=SEC.X0, z0=SEC.Z0, nx=truth.shape[0], nz=truth.shape[1], ny=80)
        hs = np.round(tin.surface).astype(int)
        for i in range(V.nx):
            for k in range(V.nz):
                V.a[i, :hs[i, k] + 1, k] = A.TERRAIN
        if budget in (300, 1200):
            NB.studio_iso(V.a, os.path.join(C.RENDERS, f"tin-{budget}.png"), x0=V.x0, z0=V.z0, corner="se", scale=3,
                          ymin=0, title=f"Alpine Mining II as {budget} triangle vertices (the TIN, rasterised)")
    say("")
    say("== the six lofts clicked where straight frames cross the TIN's edges")
    base = {}
    rows = [("truth breaks, 5 clicks (the earlier rebuild)", None, "edge", None),
            ("truth breaks, 15 clicks (the earlier rebuild)", None, "edge", None)]
    for label, budget, heading, pk in rows + [(f"TIN {b}, frames to the edge", b, "edge", None) for b in (150, 300, 600)] + \
            [("TIN 300, frames square to the road", 300, "normal", None),
             ("TIN 150, frames to the edge, the back mountain stacked on", 150, "edge", "peak")]:
        if budget is None:
            pts = int(label.split("breaks, ")[1].split(" ")[0])
            V, J, plan = SEC.build(ref, chain, knots, 4, pts)
        else:
            V, J, plan = build(ref, chain, knots, tins[budget], heading=heading,
                               peak=peak_frames(ref) if pk else None)
        r = SEC.score(ref, V, plan)
        h = V.top()
        road = RD.road_cols(V)
        c2, a2 = shards(h, keep & ~road)
        clicks = [len(f) for _n, fr in plan for f in fr]
        pkd = "; ".join(f"y {p['y']:.0f} prom {p['prominence']:.0f} -> " + (f"y {q['y']:.0f} prom {q['prominence']:.0f}"
                        if q else "gone") for p, q in r["peaks"][:2])
        say(f"   {label}: {r['frames']} frames, clicks a frame median {np.median(clicks):.0f} (max {max(clicks)}) | error "
            f"mean {r['mean']:.1f}, within 1 {r['within1']:.0f}% | relief coherence {c2:.2f} at {a2:+.0f} degrees "
            f"(truth {coh:.2f} at {ang:+.0f}) | curvature p90 {r['lap'][0]:.1f} (truth {r['lap'][1]:.1f}) | peaks {pkd}")
        tag = label.split(" (")[0].split(", frames")[0].replace(", ", "-").replace(" ", "-").lower() + ("-normal" if heading == "normal" else "") + \
            ("-stacked" if pk else "")
        if budget in (150, 300) or pk or budget is None:
            NB.studio_iso(V.a, os.path.join(C.RENDERS, f"tin-loft-{tag}.png"), x0=V.x0, z0=V.z0, corner="se", scale=3,
                          ymin=0, title=f"lofted again: {label}")
    with open(os.path.join(C.RENDERS, "tin-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
