"""Design 6: design 5's plateaus spanned the author's way, as a piece of fabric, and seated in the land the way the
land is seated against the road.

    python night_design6.py       # night/renders/design6-*.png, design6-readings.txt

A plateau is four frames lofted one to the next: 2, 3, 3 and 2 clicks, the frames near parallel but not straight,
each click at its own height (the author's sketch). Straight frames at one height would give a flat plane; the
heights and the bends shape it: a tilt, a soft bulge, a rise to the back. Its corner points (each frame's two ends)
are then taken as the road's edge is: the first frame of a loft that runs round the plateau, out to the land.

That skirt has three frames, each a loop through the eight corners: the plateau's outline, a loop a share of the way
out a little above the rim, and a loop 6 to 10 blocks out on the land as it would be lofted without the plateau.
The land's own lofts leave the plateau and its skirt out, so they meet the skirt's outer loop at its heights.
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_amii_tin as TN
import night_blocks as NB
import night_common as C
import night_design4 as D4
import night_design5 as D5
import night_loft_design as D
import night_read as RD

A = C.A
X0, X1, Z0, Z1 = D5.X0, D5.X1, D5.Z0, D5.Z1
OUT = []

# Each plateau: a centre, a turn (degrees; its frames run along u, follow one another along v) and a tilt along u
# and v; its four frames as (u, v, height above the plateau's base) clicks. The base is read off the land plan.
FABRICS = [
    dict(name="spawn", cx=24, cz=9, turn=0, gu=-0.07, gv=0.0, frames=[
        [(-5, -6, 0), (5, -6.5, 0)],
        [(-8, -2, 0), (1, -1, 0), (8, -2.5, 0)],
        [(-8, 2.5, 0), (-1, 3, 0), (8, 2, 1)],
        [(-4, 6.5, 0), (4, 6, 1)]]),
    dict(name="village", cx=-25, cz=28, turn=30, gu=0.0, gv=0.0, frames=[    # rising 2 to the back, a soft bulge
        [(-7, -9, 0), (7, -9, 0)],
        [(-11, -3, 0), (0, -2, 1), (11, -4, 1)],
        [(-11, 3, 1), (-1, 4, 2), (10, 3, 1)],
        [(-6, 9, 2), (6, 9, 2)]]),
    dict(name="monument", cx=-27, cz=132, turn=90, gu=0.0, gv=0.0, frames=[  # bent toward the road: a half moon
        [(-6, -7, 0), (6, -7, 0)],
        [(-9, -2, 0), (0, -4.5, 0), (9, -2, 0)],
        [(-9, 3, 1), (0, 0.5, 1), (9, 3, 1)],
        [(-6, 7, 2), (6, 7, 2)]]),
]


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def world(F, u, v):
    a = math.radians(F["turn"])
    return F["cx"] + u * math.cos(a) - v * math.sin(a), F["cz"] + u * math.sin(a) + v * math.cos(a)


def fabric_frames(F, base):
    out = []
    for fr in F["frames"]:
        pts = []
        for u, v, dh in fr:
            x, z = world(F, u, v)
            pts.append((x, round(base + dh + F["gu"] * u + F["gv"] * v), z))
        out.append(np.array(pts, float))
    return out


def corners(frames):
    """The plateau's outline through its corner points: the first frame, the frames' far ends, the last frame
    backwards, the near ends back to the start."""
    f = frames
    return np.array([f[0][0], f[0][-1]] + [g[-1] for g in f[1:-1]] + [f[-1][-1], f[-1][0]] +
                    [g[0] for g in f[-2:0:-1]], float)


def lay_fabric(V, J, F, plan, road_m):
    """The plateau, its base read off the land plan (the land over its outline as much above it as below), lofted
    from its four frames; then its skirt, three loops from its corners out to the land."""
    W = A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny)
    A.loft(W, fabric_frames(F, 0), A.TERRAIN, per_block=4)
    foot = ndi.binary_fill_holes((W.a != A.AIR).any(axis=1))
    top0 = W.top()
    F["base"] = int(round(np.median((plan - top0)[foot])))
    fr = fabric_frames(F, F["base"])
    hb = V.top().copy()
    J.step(f"loft the {F['name']} plateau, four frames of {'/'.join(str(len(f)) for f in fr)} clicks",
           lambda: A.loft(V, fr, A.TERRAIN, down=True, per_block=4), intent="plateau")
    changed = V.top() != hb
    m = ndi.binary_fill_holes(ndi.binary_closing(changed, iterations=1))

    def gaps():
        h = V.top()
        _d, idx = ndi.distance_transform_edt(~changed, return_indices=True)
        n = 0
        for i, k in zip(*np.nonzero(m & ~changed)):
            y = h[idx[0][i, k], idx[1][i, k]]
            V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
            n += 1
        return n
    J.step(f"the {F['name']} plateau's missed columns, at their neighbours' height", gaps, intent="plateau")
    cs = corners(fr)
    cen = cs[:, [0, 2]].mean(axis=0)
    rng = np.random.default_rng(len(F["name"]))
    mid, outer = [], []
    for p in cs:
        u = p[[0, 2]] - cen
        u /= np.linalg.norm(u) + 1e-9
        d = rng.uniform(6, 10)
        r = 1.0
        while r < d:                                       # stop short of the road and the board's edge
            x, z = p[0] + u[0] * r, p[2] + u[1] * r
            i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
            if not (1 <= i < V.nx - 1 and 1 <= k < V.nz - 1) or road_m[i, k]:
                break
            r += 0.5
        d = max(r - 1.0, 2.0)
        xo, zo = p[0] + u[0] * d, p[2] + u[1] * d
        io = int(np.clip(math.floor(xo) - V.x0, 0, V.nx - 1)); ko = int(np.clip(math.floor(zo) - V.z0, 0, V.nz - 1))
        ho = plan[io, ko]
        q = rng.uniform(0.3, 0.45)
        mid.append((p[0] + u[0] * d * q, round(p[1] + (ho - p[1]) * rng.uniform(0.15, 0.3)), p[2] + u[1] * d * q))
        outer.append((xo, ho, zo))
    skirt = [cs, np.array(mid, float), np.array(outer, float)]
    J.step(f"loft the {F['name']} plateau's skirt, three loops of {len(cs)} corners",
           lambda: A.loft(V, skirt, A.TERRAIN, down=True, closed=True, skip_cols=road_m | m), intent="plateau")
    after = V.top()
    sk = (after != hb) & ~m
    return m, sk, fr, skirt


def build(seed=4):
    rng = np.random.default_rng(seed)
    Vp, _J, _r, _m, _k = D5.build(True, False, seed)
    plan = Vp.top()
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=90)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    road = D5.tilted_road(V, J, D4.ROAD)
    road_m = RD.road_cols(V)
    masks, skirts, marks = {}, np.zeros((V.nx, V.nz), bool), []
    for F in FABRICS:
        m, sk, fr, skirt = lay_fabric(V, J, F, plan, road_m)
        masks[F["name"]] = m
        skirts |= sk
        marks += [(fr, D.COLOURS[4]), (skirt, D.COLOURS[3])]
    keep_out = road_m | skirts
    for m in masks.values():
        keep_out |= m
    cols = {"east": D.COLOURS[0], "west": D.COLOURS[2]}
    for side in ("east", "west"):
        S = D5.TiltSide(road, side)
        ss = [S.E["s"][0]] + [S.s_at_z(z) for z in D4.CUTS[1:-1]] + [S.E["s"][-1]]
        bl = [D4.boundary(S, s, spec) for s, spec in zip(ss, D4.BOUNDS[side])]
        for p in bl[0][1:]:
            p[2] = Z0
        for p in bl[-1][1:]:
            p[2] = Z1
        for k in range(3):
            if k == 1:
                fr = D4.across_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], rng)
                how = f"across ({len(fr)} frames)"
            else:
                fr = D4.along_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], D4.ALONG[(side, k)], rng)
                how = "along (clicks " + "/".join(str(len(f)) for f in fr) + ")"
            D5.loft_masked(V, J, f"loft the {side} side, z {D4.CUTS[k]}..{D4.CUTS[k + 1]}, {how}", fr, keep_out)
            marks.append((fr, cols[side] if k != 1 else D.COLOURS[1]))
    F = FABRICS[2]
    mx, mz = (int(round(c)) for c in world(F, 0, 3.5))
    y = int(V.top()[mx - V.x0, mz - V.z0])
    J.step("the monument", lambda: V.a.__setitem__((slice(mx - 1 - V.x0, mx + 2 - V.x0), slice(y + 1, y + 4),
                                                    slice(mz - 1 - V.z0, mz + 2 - V.z0)), A.MONUMENT),
           intent="markers")
    return V, J, road, marks, masks, skirts


def plateau_read(V, F, m):
    h = V.top().astype(float)
    gx, gz = np.gradient(h)
    sl = np.hypot(gx, gz)
    inner = m & ndi.binary_erosion(m)
    p = np.pad(h, 1, mode="edge")
    step = np.maximum(np.abs(p[2:, 1:-1] - h), np.abs(p[1:-1, 2:] - h))
    road_m = RD.road_cols(V)
    ring = ndi.binary_dilation(m, iterations=3) & ~m & ~road_m
    edge_h = ndi.grey_dilation(np.where(m, h, -99), size=7)
    diff = (h - edge_h)[ring]
    return (f"{F['name']:9s} {int(m.sum()):4d} columns, base {F['base']}, heights {int(h[m].min())}..{int(h[m].max())}, "
            f"slope inside median {np.median(sl[inner]):.2f} p95 {np.percentile(sl[inner], 95):.2f}, steps of 2+ inside "
            f"{int((step[inner] >= 2).sum())}; the ground round it within 1 of its edge on "
            f"{np.mean(np.abs(diff) <= 1) * 100:.0f}%, a wall of 4+ on {np.mean(diff >= 4) * 100:.0f}%")


def main():
    D.OUT = OUT
    D5.OUT = OUT
    say("== design 6: design 5's plateaus as fabric lofts of 2/3/3/2 clicks, a skirt from their corners to the land")
    V, J, road, marks, masks, skirts = build()
    D.read(V, J, "design6", "fabric plateaus, skirts from their corners, the land lofted round both")
    h = V.top()
    road_m = RD.road_cols(V)
    keep = ~road_m.copy()
    keep[:3, :] = keep[-3:, :] = False; keep[:, :3] = keep[:, -3:] = False
    lines, brk = RD.creases(h, keep)
    tot = sum(l[4] for l in lines)
    coh, ang = TN.shards(h, keep)
    say(f"   relief coherence {coh:.2f}; straight creases of 15+ {tot / keep.sum() * 1000:.1f} per 1000 columns, longest "
        + ", ".join(f"({a + V.x0},{b})->({c + V.x0},{d}) {L:.0f}" for a, b, c, d, L in
                    sorted(lines, key=lambda l: -l[4])[:3]) +
        f"; land that reads flat {D5.flat_share(h, keep):.0f}%")
    for F in FABRICS:
        say("   " + plateau_read(V, F, masks[F["name"]]))
    D.pictures(V, "6", marks, corner="se")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design6-ne.png"), x0=V.x0, z0=V.z0, corner="ne", scale=4,
                  title="design 6 from the north-east")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design6-village.png"), x0=V.x0, z0=V.z0, box=(-47, 34, 0, 52),
                  corner="sw", scale=6, title="design 6: the village fabric and the spawn, from the south-west")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design6-monument.png"), x0=V.x0, z0=V.z0, box=(-47, 10, 108, 159),
                  corner="se", scale=6, title="design 6: the monument's fabric under the peak, from the south-east")
    import night_board5 as B5
    pts = [dict(kind="points", pts=np.array([p for f in fabric_frames(F, F["base"]) for p in f]) + [0.5, 1.5, 0.5],
                color=(255, 255, 255), r=3, outline=(0, 0, 0)) for F in FABRICS[:2]]
    mk = [dict(kind="points", pts=B5.fire(f, 1.0), color=c, r=1, outline=None) for f, c in marks
          if c in (D.COLOURS[3], D.COLOURS[4])]
    NB.render(V.a, os.path.join(C.RENDERS, "design6-fabric-frames.png"), x0=V.x0, z0=V.z0, box=(-47, 36, 0, 50),
              yaw=200, pitch=50, scale=7, marks=mk + pts,
              title="design 6: the village and spawn fabrics (pink, white dots their clicks) and their skirts (green)")
    with open(os.path.join(C.RENDERS, "design6-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
