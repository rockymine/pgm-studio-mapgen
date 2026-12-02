"""Design 4: a road whose grade changes (shallow, steep, shallow), cut into three sections, each lofted its own way on
each side, with few points away from the road.

    python night_design4.py       # night/renders/design4-*.png, design4-readings.txt

Design 3's along lofts had 55-57 clicks on every frame, the outer ones following every bend of the road, so the
land beside it came out as the road's shape repeated outwards, everything ending at about one height. Here the
road's edge keeps a click every 4 +- 1 blocks (it marks the road), and the frames beyond it have 5 or 6 clicks
each: they do not follow the road, they set a form.

The sections meet on shared boundary lines: a line from the road's edge to the board's edge at each section end, with
a click per frame. Every loft on either side of a boundary starts or ends on it, so the sections join without a seam.

    low end, z 0..52, the road nearly flat (y 12-13)   along: a bay that drops below the road east, a hill in the
                                                        road's bulge west
    middle, z 52..104, the road climbing 12 blocks     across, square to the road at the road and then out to the
                                                        board's edge, the heading wobbling, 4-5 clicks a frame
    high end, z 104..159, the road shallow again       along: a short cliff east easing into a hill, a shallow bay
                                                        west under a peak on the board's edge
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_amii_tin as TN
import night_blocks as NB
import night_board as B
import night_board4 as B4
import night_board5 as B5
import night_common as C
import night_design3 as D3
import night_edge_band as EB
import night_loft_design as D
import night_read as RD

A = C.A
X0, X1, Z0, Z1 = -47, 46, 0, 159
OUT = []
ROAD = [(0, 12, 0), (16, 12, 18), (18, 12, 36), (-6, 13, 52), (-20, 17, 68), (-12, 22, 86), (14, 25, 104),
        (20, 26, 120), (2, 27, 138), (-6, 27, 159)]
CUTS = [0, 52, 104, 159]          # section boundaries, by the road's z
SPAWN = (2, 5)
MONUMENT = (-14, 152)

# Boundary lines, per side, at each cut: (d, rel) for the first and second frames beyond the road (blocks out from
# the road's edge toward the board's edge, height above the road there), then the board edge's height.
BOUNDS = {
    "east": [((8, -1), (20, 2), 24), ((6, 1), (18, 6), 34), ((3, 3), (11, 7), 41), ((10, 0), (24, 4), 33)],
    "west": [((5, 2), (16, 6), 30), ((4, 3), (14, 8), 38), ((8, 1), (24, 5), 33), ((6, 2), (18, 8), 43)],
}
# Inside each along section: per frame, its interior clicks as (u along the section, d, rel); the board edge as (u,
# height). A few clicks, each a form: a dropped bay, a hill, a short cliff easing out.
ALONG = {
    ("east", 0): dict(f1=[(0.3, 13, -2), (0.55, 14, -3), (0.8, 11, -1)],          # a bay below the road, near flat
                      f2=[(0.45, 22, 0), (0.75, 22, 2)],
                      edge=[(0.4, 27), (0.75, 30)]),
    ("west", 0): dict(f1=[(0.35, 6, 3), (0.6, 7, 5)],                                # a hill in the road's bulge
                      f2=[(0.45, 18, 13), (0.65, 20, 11)],
                      edge=[(0.35, 33), (0.7, 36)]),
    ("east", 2): dict(f1=[(0.15, 2.5, 4), (0.32, 2.5, 4), (0.55, 8, 1), (0.8, 11, 0)],  # a short cliff, easing out
                      f2=[(0.3, 10, 8), (0.7, 20, 12)],                              # a hill in the wide end
                      edge=[(0.3, 38), (0.65, 31)]),
    ("west", 2): dict(f1=[(0.3, 16, -1), (0.5, 18, -2), (0.7, 12, 0)],              # a shallow bay
                      f2=[(0.4, 30, 1), (0.65, 28, 3)],
                      edge=[(0.45, 46), (0.8, 40)]),                                 # a peak on the edge above it
}


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def setup(road_knots=ROAD):
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=90)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    road = dict(knots=np.array(road_knots), width=5, c=B.curve(np.array(road_knots)), name="road")
    B4.lay_road(V, J, "road", road)
    return V, J, road


class Side:
    """One side of the road: its edge line, and a point d blocks out from the edge toward the board's edge at arc s."""
    def __init__(self, road, side):
        self.E = B5.edge_line(road, side)
        self.side = side
        self.bx = X1 if side == "east" else X0
        self.sg = 1 if side == "east" else -1

    def i(self, s):
        return B5.at(self.E, s)

    def s_at_z(self, z):
        return float(self.E["s"][int(np.argmin(np.abs(self.E["e"][:, 1] - z)))])

    def out(self, s, d, rel, cap=0.85):
        """The point d blocks out (square to the board's edge, in x), capped at `cap` of the room, rel above the road."""
        i = self.i(s)
        e, y = self.E["e"][i], self.E["y"][i]
        room = abs(self.bx - e[0])
        dd = min(d, cap * room)
        return np.array([e[0] + self.sg * dd, y + rel, e[1]])

    def edge(self, s, hgt):
        i = self.i(s)
        return np.array([self.bx, hgt, self.E["e"][i][1]])

    def road(self, s):
        i = self.i(s)
        return np.array([self.E["e"][i][0], self.E["y"][i], self.E["e"][i][1]])


def boundary(S, s, spec):
    (d1, r1), (d2, r2), eh = spec
    return [S.road(s), S.out(s, d1, r1), S.out(s, d2, r2), S.edge(s, eh)]


def along_section(S, s0, s1, b0, b1, spec, rng):
    """Four frames along the road from boundary b0 to boundary b1: the road's edge every 4 +- 1 blocks, then two
    frames of a few clicks each, then the board's edge; every click off the road wobbles by a block or two."""
    sts = B5.stations(s0, s1, rng, step=(3.0, 5.0))
    f0 = [S.road(s) for s in sts]
    frames = [np.array(f0, float)]
    for j, key in ((1, "f1"), (2, "f2")):
        pts = [b0[j]]
        for u, d, rel in spec[key]:
            s = s0 + (s1 - s0) * u
            p = S.out(s, d + rng.uniform(-1.5, 1.5), rel)
            p[1] = round(p[1] + rng.uniform(-0.5, 0.5))
            p[2] += rng.uniform(-2, 2)
            pts.append(p)
        pts.append(b1[j])
        frames.append(np.array(pts, float))
    pts = [b0[3]] + [S.edge(s0 + (s1 - s0) * u, hgt) for u, hgt in spec["edge"]] + [b1[3]]
    frames.append(np.array(pts, float))
    for f in frames[1:]:
        f[:, 2] = np.maximum.accumulate(np.clip(f[:, 2], Z0, Z1))     # a frame never doubles back in z
    return frames


def across_section(S, s0, s1, b0, b1, rng, step=(4.0, 7.0)):
    """Frames across the road from boundary b0 to b1: at the road's edge, a shoulder 1.5 out square to the road, then
    2-3 clicks heading out to the board's edge at a z wobbling by up to 6 blocks; heights blended between the two
    boundaries by the fraction of the way out, each click +-1."""
    def profile(b):
        q = [abs(p[0] - b[0][0]) / max(abs(b[3][0] - b[0][0]), 1) for p in b]
        r = [p[1] - b[0][1] for p in b]
        return q, r
    q0, r0 = profile(b0)
    q1, r1 = profile(b1)
    frames = [np.array(b0, float)]
    sts = B5.stations(s0, s1, rng, step=step)[1:-1]
    for s in sts:
        u = (s - s0) / (s1 - s0)
        i = S.i(s)
        e, y, n = S.E["e"][i], S.E["y"][i], S.E["n"][i]
        sh = e + n * 1.5
        zt = e[1] + rng.uniform(-6, 6)
        pts = [(e[0], y, e[1]), (sh[0], y, sh[1])]
        for q in np.sort(rng.uniform(0.15, 0.85, int(rng.integers(2, 4)))):
            x = sh[0] + (S.bx - sh[0]) * q
            z = sh[1] + (zt - sh[1]) * q
            rel = (1 - u) * np.interp(q, q0, r0) + u * np.interp(q, q1, r1)
            pts.append((x, round(y + rel + rng.integers(-1, 2)), z))
        eh = (1 - u) * b0[3][1] + u * b1[3][1] + rng.uniform(-2, 2)
        pts.append((S.bx, round(eh), np.clip(zt, Z0, Z1)))
        frames.append(np.array(pts, float))
    frames.append(np.array(b1, float))
    return frames


def build(seed=4):
    rng = np.random.default_rng(seed)
    V, J, road = setup()
    marks = []
    cols = {"east": D.COLOURS[0], "west": D.COLOURS[2]}
    for side in ("east", "west"):
        S = Side(road, side)
        ss = [S.E["s"][0]] + [S.s_at_z(z) for z in CUTS[1:-1]] + [S.E["s"][-1]]
        bl = [boundary(S, s, spec) for s, spec in zip(ss, BOUNDS[side])]
        for p in bl[0][1:]:
            p[2] = Z0                      # the board's ends: the first and last boundaries lie on them
        for p in bl[-1][1:]:
            p[2] = Z1
        for k in range(3):
            if k == 1:
                fr = across_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], rng)
                D.loft(V, J, f"loft the {side} side, z {CUTS[k]}..{CUTS[k + 1]}, across ({len(fr)} frames)", fr)
            else:
                fr = along_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], ALONG[(side, k)], rng)
                D.loft(V, J, f"loft the {side} side, z {CUTS[k]}..{CUTS[k + 1]}, along (clicks "
                             f"{'/'.join(str(len(f)) for f in fr)})", fr)
            marks.append((fr, cols[side] if k != 1 else D.COLOURS[1 if side == "east" else 3]))
    D3.pad(V, J, *SPAWN, 4, None, "spawn")
    D3.pad(V, J, *MONUMENT, 3, A.MONUMENT, "monument")
    return V, J, road, marks


def road_side(V, road, side, cliff=4, reach=3):
    """Along one side's road edge, a sample a block: the longest run of road edge with ground `cliff` or more above
    the road within `reach` blocks out (a wall), the share with the ground 2-6 out within a block of the road (reads
    flat) and the share where the ground 4-8 out lies 2 or more below it (drops)."""
    h = V.top()
    road_m = RD.road_cols(V)
    E = B5.edge_line(road, side)
    sts = np.arange(E["s"][0], E["s"][-1], 1.0)
    wall, flat, drop = [], [], []

    def at(p):
        i, k = int(math.floor(p[0])) - V.x0, int(math.floor(p[1])) - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz and not road_m[i, k]:
            return h[i, k]
        return None
    for s in sts:
        i = B5.at(E, s)
        e, n = E["e"][i], E["n"][i]
        ry = E["y"][i] + 1                     # the road's walking surface (two blocks of path on its bed)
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


def read(V, J, road, tag, why):
    D.OUT = OUT
    D.read(V, J, tag, why)
    h = V.top()
    road_m = RD.road_cols(V)
    keep = ~road_m.copy()
    keep[:3, :] = keep[-3:, :] = False; keep[:, :3] = keep[:, -3:] = False
    lines, brk = RD.creases(h, keep)
    tot = sum(l[4] for l in lines)
    coh, ang = TN.shards(h, keep)
    say(f"   relief coherence {coh:.2f} at {ang:+.0f}; straight creases of 15+ {tot / keep.sum() * 1000:.1f} per 1000 "
        f"columns, longest " + ", ".join(f"({a + V.x0},{b})->({c + V.x0},{d}) {L:.0f}" for a, b, c, d, L in
                                          sorted(lines, key=lambda l: -l[4])[:2]))
    for side in ("east", "west"):
        r = road_side(V, road, side)
        say(f"   {side} of the road: a wall of 4+ within 3 blocks on {r['wall']:.0f}% of its edge, the longest "
            f"{r['longest']} blocks; reads flat on {r['flat']:.0f}%; drops 2+ below it on {r['drop']:.0f}%")
    say(f"   the board's edges: height range east {np.ptp(h[-1]):.0f} (sd {np.std(h[-1]):.1f}), west {np.ptp(h[0]):.0f} "
        f"(sd {np.std(h[0]):.1f})")
    return coh


def main():
    say("== design 4 against design 3 (whose road climbs 9 blocks evenly)")
    for tag, mk in (("design3-across", lambda: D3.build("across")), ("design3-along", lambda: D3.build("along"))):
        V, J, road, marks = mk()
        read(V, J, road, tag, "design 3 read the same way")
    V, J, road, marks = build()
    read(V, J, road, "design4", "three sections, the road shallow, steep, shallow; along, across, along; few clicks "
                                "away from the road")
    D.pictures(V, "4", marks, corner="se")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design4-ne.png"), x0=V.x0, z0=V.z0, corner="ne", scale=4,
                  title="design 4 from the north-east")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design4-low.png"), x0=V.x0, z0=V.z0, box=(-47, 46, 0, 64),
                  corner="sw", scale=5, title="design 4, the low end from the south-west: the dropped bay east, the "
                                              "hill in the bulge west")
    NB.studio_iso(V.a, os.path.join(C.RENDERS, "design4-high.png"), x0=V.x0, z0=V.z0, box=(-47, 46, 96, 159),
                  corner="se", scale=5, title="design 4, the high end from the south-east: the short cliff and the "
                                              "hill east, the shallow bay west")
    with open(os.path.join(C.RENDERS, "design4-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
