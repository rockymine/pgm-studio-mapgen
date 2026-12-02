"""Design 5: design 4's road tilted across its width, and the places a map needs planned first: a spawn, a village and
a monument each stand on a plateau lofted before the land, and the land is lofted round them.

    python night_design5.py       # night/renders/design5-*.png, design5-readings.txt

The tilted road is lofted, not stamped: two frames, the road's two edges, the one higher than the other by the tilt,
lofted in path two blocks thick on a bed of terrain. The tilt follows the land the road passes: down toward the bay
at the low end, into the bends on the climb, down toward the shallow bay at the high end, at most 0.3 a block across.

A plateau is a loft of a flat shape on a tilted plane: a disc is chords across it, its ends on the circle; a half
moon is its inner and outer arcs. The section lofts then leave the plateaus out (a mask, as `//gmask` keeps a laid
road), and a fade lofted round each plateau, from its rim out to the ground beyond, seats it in the land.
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_am_tin as AT
import night_amii_tin as TN
import night_blocks as NB
import night_board as B
import night_board4 as B4
import night_board5 as B5
import night_common as C
import night_design2 as D2
import night_design3 as D3
import night_design4 as D4
import night_loft_design as D
import night_read as RD

A = C.A
X0, X1, Z0, Z1 = D4.X0, D4.X1, D4.Z0, D4.Z1
OUT = []
HALF = 2.5                                   # the road's half-width (5 wide)
TILT = [(0, -0.25), (40, -0.2), (60, 0.3), (86, -0.3), (104, 0.0), (125, 0.25), (159, 0.15)]   # z, east-minus-west a block

# the planned places: a plane through (cx, cz) at height h0, rising gx a block in x and gz a block in z
PLATEAUS = [
    dict(name="spawn", shape="disc", cx=24, cz=9, r=7, h0=12, gx=-0.08, gz=0.0),
    dict(name="village", shape="discs", parts=[(-22, 22, 8), (-31, 33, 7), (-17, 36, 5)], cx=-22, cz=22, h0=21,
         gx=-0.06, gz=0.03),
    dict(name="monument", shape="moon", cx=-26, cz=132, r_in=5, r_out=13, a0=100, a1=260, h0=28, gx=0.0, gz=0.05),
]


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def tilt_at(z):
    return float(np.interp(z, [t[0] for t in TILT], [t[1] for t in TILT]))


def tilted_road(V, J, knots):
    """The road lofted between its two edges: frames every 2 blocks along the centre line, the east edge higher than
    the west by tilt x width; path in its top two blocks, terrain under it to the ground."""
    c = B.curve(np.array(knots))
    t = np.gradient(c[:, [0, 2]], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.column_stack([-t[:, 1], t[:, 0]])
    n *= np.where(n[:, 0] >= 0, 1, -1)[:, None]                      # pointing east
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c[:, [0, 2]], axis=0), axis=1))])
    keep = np.searchsorted(s, np.arange(0, s[-1], 2.0))
    keep = np.unique(np.append(keep, len(c) - 1))
    W, E = [], []
    for i in keep:
        x, y, z = c[i]
        tl = tilt_at(z)
        for side, out in ((-1, W), (1, E)):
            p = c[i, [0, 2]] + n[i] * side * (HALF + 0.3)
            out.append((p[0] - 0.5, y + side * tl * HALF - 0.5, p[1] - 0.5))
    W, E = np.array(W), np.array(E)

    def lay():
        m = 0
        for dy in (0, -1):
            m += A.loft(V, [W + [0, dy, 0], E + [0, dy, 0]], A.PATH, per_block=4)
        return m
    J.step("the road, lofted between its edges, tilted", lay, intent="road")

    def bed():
        road = (V.a == A.PATH).any(axis=1)
        k = 0
        for i, kk in zip(*np.nonzero(road)):
            ys = np.flatnonzero(V.a[i, :, kk] == A.PATH)
            V.a[i, ys.min():ys.max() + 1, kk] = A.PATH                  # no holes inside the ribbon
            g = V.ground_below(i + V.x0, int(ys.min()) - 1, kk + V.z0)
            if g + 1 < ys.min():
                V.a[i, g + 1:ys.min(), kk] = A.TERRAIN
                k += ys.min() - g - 1
        return k
    J.step("the road's bed", bed, intent="road")
    return dict(knots=np.array(knots), width=5, c=c, name="road")


class TiltSide(D4.Side):
    """A side of the tilted road: its edge clicks at the edge's own height, not the centre's."""
    def road(self, s):
        p = super().road(s)
        p[1] = p[1] + self.sg * tilt_at(p[2]) * HALF
        return p


def plane(P, x, z):
    return P["h0"] + P["gx"] * (x - P["cx"]) + P["gz"] * (z - P["cz"])


def plateau_frames(P, rng):
    """The plateau's frames on its plane. A disc: chords 2.5-3.5 apart across it, each from circle to circle. A half
    moon: its inner and its outer arc."""
    out = []
    if P["shape"] in ("disc", "discs"):
        parts = P["parts"] if "parts" in P else [(P["cx"], P["cz"], P["r"])]
        for cx, cz, r in parts:
            fr, dz = [], -0.95 * r
            while dz <= 0.95 * r:
                hw = math.sqrt(max(r * r - dz * dz, 0.5))
                z = cz + dz
                fr.append(np.array([(cx - hw, round(plane(P, cx - hw, z)), z),
                                    (cx, round(plane(P, cx, z)), z),
                                    (cx + hw, round(plane(P, cx + hw, z)), z)], float))
                dz += rng.uniform(2.5, 3.5)
            out.append(fr)
    else:
        a = np.radians(np.linspace(P["a0"], P["a1"], 12))
        arcs = []
        for r in (P["r_in"], P["r_out"]):
            xs, zs = P["cx"] + r * np.cos(a), P["cz"] + r * np.sin(a)
            arcs.append(np.column_stack([xs, [round(plane(P, x, z)) for x, z in zip(xs, zs)], zs]))
        out.append(arcs)
    return out


def lay_plateaus(V, J, rng, plan=None):
    """Each plateau lofted on its plane, then the columns its chords missed inside its outline set on the plane too.
    With `plan` (the land's heights as lofted without plateaus), each plateau's height is read off the land first:
    its plane is set so that the land over its outline lies as much above it as below (cut and fill)."""
    masks = {}
    for P in PLATEAUS:
        if plan is not None:                      # where would this plateau land? lay it in a scratch volume first
            W = A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny)
            for fr in plateau_frames(P, np.random.default_rng(2)):
                A.loft(W, fr, A.TERRAIN, down=True, per_block=4)
            foot = ndi.binary_fill_holes((W.a != A.AIR).any(axis=1))
            ii, kk = np.nonzero(foot)
            off = [plan[i, k] - plane(P, i + V.x0, k + V.z0) for i, k in zip(ii, kk)]
            P["h0_planned"] = P["h0"]
            P["h0"] = int(round(P["h0"] + np.median(off)))
        hb = V.top().copy()
        for fr in plateau_frames(P, rng):
            J.step(f"loft the {P['name']} plateau ({len(fr)} frames)",
                   lambda fr=fr: A.loft(V, fr, A.TERRAIN, down=True, per_block=4), intent="plateau")
        changed = V.top() != hb
        m = ndi.binary_fill_holes(ndi.binary_closing(changed, iterations=1))

        def gaps(m=m, changed=changed, P=P):
            n = 0
            for i, k in zip(*np.nonzero(m & ~changed)):
                y = int(round(plane(P, i + V.x0, k + V.z0)))
                V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
                n += 1
            return n
        J.step(f"set the {P['name']} plateau's missed columns on its plane", gaps, intent="plateau")
        masks[P["name"]] = m
    return masks


def seat(frames, masks, V, reach=12.0, keep_first=True):
    """The land's clicks eased toward the plateaus: a click within `reach` of a plateau takes the plateau's height
    there blended with its own by its distance (all the plateau's at its rim, none at `reach`). The road's frame and
    each across frame's road clicks are left as they are."""
    if not masks:
        return frames
    near = {}
    for name, m in masks.items():
        P = next(p for p in PLATEAUS if p["name"] == name)
        d, idx = ndi.distance_transform_edt(~m, return_indices=True)
        near[name] = (P, d, idx)
    out = []
    for j, f in enumerate(frames):
        f = f.copy()
        for q in range(len(f)):
            if keep_first and (j == 0 and len(frames) == 4 and len(f) > 8):
                continue                                  # an along section's road frame
            if len(f) > 2 and q < 2 and len(frames) > 4:
                continue                                  # an across frame's road edge and shoulder
            x, y, z = f[q]
            i = int(np.clip(math.floor(x) - V.x0, 0, V.nx - 1)); k = int(np.clip(math.floor(z) - V.z0, 0, V.nz - 1))
            for P, d, idx in near.values():
                if d[i, k] < reach:
                    w = 1 - d[i, k] / reach
                    ri, rk = idx[0][i, k], idx[1][i, k]
                    ph = plane(P, ri + V.x0, rk + V.z0)
                    f[q, 1] = round(y * (1 - w) + ph * w)
        out.append(f)
    return out


def loft_masked(V, J, name, frames, skip, intent="terrain", **kw):
    return J.step(name, lambda: A.loft(V, frames, A.TERRAIN, down=True, skip_cols=skip, **kw), intent=intent)


def build(tilt=True, plateaus=True, seed=4):
    rng = np.random.default_rng(seed)
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=90)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    if tilt:
        road = tilted_road(V, J, D4.ROAD)
    else:
        road = dict(knots=np.array(D4.ROAD), width=5, c=B.curve(np.array(D4.ROAD)), name="road")
        B4.lay_road(V, J, "road", road)
    plan = None
    if plateaus:
        Vp, _J, _r, _m, _k = build(tilt, False, seed)
        plan = Vp.top()
    masks = lay_plateaus(V, J, np.random.default_rng(2), plan) if plateaus else {}
    flat = np.zeros((V.nx, V.nz), bool)
    for m in masks.values():
        flat |= m
    marks = []
    cols = {"east": D.COLOURS[0], "west": D.COLOURS[2]}
    for side in ("east", "west"):
        S = TiltSide(road, side) if tilt else D4.Side(road, side)
        ss = [S.E["s"][0]] + [S.s_at_z(z) for z in D4.CUTS[1:-1]] + [S.E["s"][-1]]
        bl = [D4.boundary(S, s, spec) for s, spec in zip(ss, D4.BOUNDS[side])]
        for p in bl[0][1:]:
            p[2] = Z0
        for p in bl[-1][1:]:
            p[2] = Z1
        for k in range(3):
            skip = RD.road_cols(V) | flat
            if k == 1:
                fr = D4.across_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], rng)
                how = f"across ({len(fr)} frames)"
            else:
                fr = D4.along_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], D4.ALONG[(side, k)], rng)
                how = "along (clicks " + "/".join(str(len(f)) for f in fr) + ")"
            fr = seat(fr, masks, V)
            loft_masked(V, J, f"loft the {side} side, z {D4.CUTS[k]}..{D4.CUTS[k + 1]}, {how}", fr, skip)
            marks.append((fr, cols[side] if k != 1 else D.COLOURS[1 if side == "east" else 3]))
    for name, m in masks.items():
        fa, closed = D2.fade_frames(V, V.top(), m, np.random.default_rng(len(name)), n=30, inset=(1.5, 2.5),
                                    out=(5, 11))
        if len(fa) >= 4:
            loft_masked(V, J, f"loft a fade round the {name} plateau ({len(fa)} frames)", fa,
                        RD.road_cols(V) | flat, ring=closed, intent="plateau")
            marks.append((fa, D.COLOURS[4]))
    if plateaus:
        P = PLATEAUS[2]
        mx, mz = P["cx"] - 9, P["cz"]
        y = int(round(plane(P, mx, mz)))
        J.step("the monument", lambda: V.a.__setitem__((slice(mx - 1 - V.x0, mx + 2 - V.x0), slice(y + 1, y + 4),
                                                        slice(mz - 1 - V.z0, mz + 2 - V.z0)), A.MONUMENT),
               intent="markers")
    else:
        D3.pad(V, J, *D4.SPAWN, 4, None, "spawn")
        D3.pad(V, J, *D4.MONUMENT, 3, A.MONUMENT, "monument")
    return V, J, road, marks, masks


def flat_share(h, keep, limit=0.15):
    """The share of the land whose slope over 3 blocks is at most `limit` (1 in 7): ground that reads flat."""
    gx, gz = np.gradient(ndi.gaussian_filter(h.astype(float), 1.0))
    return float(np.mean(np.hypot(gx, gz)[keep] <= limit) * 100)


def road_tilt(V, road):
    """Across the road, sampled every 2 blocks: the top of its east edge less its west edge's."""
    h = V.top()
    c = road["c"]
    out = []
    t = np.gradient(c[:, [0, 2]], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.column_stack([-t[:, 1], t[:, 0]])
    n *= np.where(n[:, 0] >= 0, 1, -1)[:, None]
    for i in range(0, len(c), 8):
        vals = []
        for sd in (1, -1):
            p = c[i, [0, 2]] + n[i] * sd * 1.8
            a, b = int(math.floor(p[0])) - V.x0, int(math.floor(p[1])) - V.z0
            vals.append(h[a, b] if 0 <= a < V.nx and 0 <= b < V.nz else np.nan)
        out.append(vals[0] - vals[1])
    out = np.array(out)
    return out[~np.isnan(out)]


def road_side(V, road, side, cliff=4, reach=3):
    """As `night_design4.road_side`, the road's height taken from the road itself a block in from its edge."""
    h = V.top()
    road_m = RD.road_cols(V)
    E = B5.edge_line(road, side)
    wall, flat, drop = [], [], []

    def at(p, want_road=False):
        i, k = int(math.floor(p[0])) - V.x0, int(math.floor(p[1])) - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz and road_m[i, k] == want_road:
            return h[i, k]
        return None
    for s in np.arange(E["s"][0], E["s"][-1], 1.0):
        i = B5.at(E, s)
        e, n = E["e"][i], E["n"][i]
        ry = at(e - n * 1.0, True)
        if ry is None:
            continue
        hs = {d: at(e + n * d) for d in range(1, 9)}
        near = [v for d, v in hs.items() if d <= reach and v is not None]
        mid = [v for d, v in hs.items() if 2 <= d <= 6 and v is not None]
        far = [v for d, v in hs.items() if 4 <= d <= 8 and v is not None]
        wall.append(bool(near) and max(near) - ry >= cliff)
        flat.append(bool(mid) and max(abs(v - ry) for v in mid) <= 1)
        drop.append(bool(far) and min(far) - ry <= -2)
    runs, cur = [], 0
    for w in wall:
        cur = cur + 1 if w else 0
        runs.append(cur)
    return dict(wall=float(np.mean(wall) * 100), longest=int(max(runs) if runs else 0),
                flat=float(np.mean(flat) * 100), drop=float(np.mean(drop) * 100))


def plateau_read(V, P, m):
    """A plateau as built: its columns, its tilt (a plane fitted to it), how far it strays from that plane, steps of
    2+ inside it, and its rim: the ground 1-3 outside it (not road) against the plateau's edge beside it."""
    h = V.top().astype(float)
    ii, kk = np.nonzero(m)
    X = np.column_stack([ii + V.x0, kk + V.z0, np.ones(len(ii))])
    coef, *_ = np.linalg.lstsq(X, h[m], rcond=None)
    res = h[m] - X @ coef
    p = np.pad(h, 1, mode="edge")
    step = np.maximum(np.abs(p[2:, 1:-1] - h), np.abs(p[1:-1, 2:] - h))
    inner = m & ndi.binary_erosion(m)
    road_m = RD.road_cols(V)
    ring = ndi.binary_dilation(m, iterations=3) & ~m & ~road_m
    edge_h = ndi.grey_dilation(np.where(m, h, -99), size=7)
    diff = (h - edge_h)[ring]
    return (f"{P['name']:9s} {int(m.sum()):4d} columns, tilt {math.degrees(math.atan(math.hypot(coef[0], coef[1]))):.1f} "
            f"degrees (planned {math.degrees(math.atan(math.hypot(P['gx'], P['gz']))):.1f}), height {P['h0']} read off the land "
            f"(first guessed {P.get('h0_planned', P['h0'])}), off its plane sd "
            f"{res.std():.2f}, steps of 2+ inside {int((step[inner] >= 2).sum())}; the ground round it within 1 of its "
            f"edge on {np.mean(np.abs(diff) <= 1) * 100:.0f}%, 4+ above it (a wall) on {np.mean(diff >= 4) * 100:.0f}%, "
            f"4+ below (a drop) on {np.mean(diff <= -4) * 100:.0f}%")


def read(V, J, road, masks, tag, why):
    D.OUT = OUT
    D.read(V, J, tag, why)
    h = V.top()
    road_m = RD.road_cols(V)
    keep = ~road_m.copy()
    keep[:3, :] = keep[-3:, :] = False; keep[:, :3] = keep[:, -3:] = False
    lines, brk = RD.creases(h, keep)
    tot = sum(l[4] for l in lines)
    coh, ang = TN.shards(h, keep)
    say(f"   relief coherence {coh:.2f}; straight creases of 15+ {tot / keep.sum() * 1000:.1f} per 1000 columns; "
        f"ground that reads flat (slope 1 in 7 or less) {flat_share(h, keep):.0f}% of the land")
    for side in ("east", "west"):
        r = road_side(V, road, side)
        say(f"   {side} of the road: a wall of 4+ within 3 blocks on {r['wall']:.0f}%, the longest {r['longest']} "
            f"blocks; reads flat on {r['flat']:.0f}%; drops 2+ below on {r['drop']:.0f}%")
    tl = road_tilt(V, road)
    say(f"   the road across its width (east edge less west): {np.mean(tl == 0) * 100:.0f}% level, {np.mean(np.abs(tl) == 1) * 100:.0f}% "
        f"one block, {np.mean(np.abs(tl) >= 2) * 100:.0f}% two or more")
    for P in PLATEAUS:
        if P["name"] in masks:
            say("   " + plateau_read(V, P, masks[P["name"]]))


def main():
    say("== design 5: design 4 with its road tilted, and three plateaus planned before the land")
    G, t, s, l = AT.bare("amii")
    ha = t[-10 - G.z0:, :].T[1:-1]
    say(f"   Alpine Mining II's bare ground: reads flat (slope 1 in 7 or less) on "
        f"{flat_share(ha, ~s[-10 - G.z0:, :].T[1:-1]):.0f}% of the land")
    for tag, tilt, plat, why in (("design4", False, False, "design 4 as built, read the same way"),
                                 ("design5-tilt", True, False, "the road tilted, nothing else changed"),
                                 ("design5", True, True, "the road tilted; spawn, village and monument plateaus "
                                                         "lofted first, the land lofted round them, a fade round each")):
        V, J, road, marks, masks = build(tilt, plat)
        read(V, J, road, masks, tag, why)
        if tag != "design4":
            D.pictures(V, tag.replace("design", ""), marks, corner="se")
            NB.studio_iso(V.a, os.path.join(C.RENDERS, f"{tag}-ne.png"), x0=V.x0, z0=V.z0, corner="ne", scale=4,
                          title=f"{tag} from the north-east")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design5-village.png"), x0=V.x0, z0=V.z0, box=(-47, 20, 4, 52),
                  corner="sw", scale=6, title="design 5: the village shelf and the spawn disc, from the south-west")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design5-monument.png"), x0=V.x0, z0=V.z0, box=(-47, 10, 108, 159),
                  corner="se", scale=6, title="design 5: the monument's half moon in the bay under the peak, from the "
                                              "south-east")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design5-road.png"), x0=V.x0, z0=V.z0, box=(-26, 26, 50, 106),
                  corner="sw", scale=7, title="design 5: the road tilting into its bends on the climb, from the "
                                              "south-west")
    with open(os.path.join(C.RENDERS, "design5-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
