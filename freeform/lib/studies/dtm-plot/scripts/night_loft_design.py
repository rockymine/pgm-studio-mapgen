"""Terraform by design with stacked lofts: a large base lofted from a road, then mountains, cliffs and gullies
lofted onto it, each a loft of its own. A loft only adds: a surface below the ground is already solid and changes
nothing, so a dip has to be planned into the base.

    python night_loft_design.py [case ...]      # night/renders/design-*.png, design-readings.txt

The test area: one road (a two-block granite ribbon on its bed) meandering up z at x about -25, and the land east of
it to the board's edge, x up to 46, z 0..159. Every loft is its own journal step and is read back.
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
import night_board5 as B5
import night_common as C
import night_read as RD
import night_terrain as T

A = C.A
X0, X1, Z0, Z1 = -47, 46, 0, 159
FLOOR = 4
OUT = []
ROAD = [(-28, 12, 0), (-22, 13, 22), (-30, 14, 46), (-24, 15, 70), (-31, 17, 96), (-25, 18, 120), (-29, 20, 145),
        (-26, 20, 159)]


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def setup():
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=90)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(FLOOR, A.TERRAIN), intent="base")
    road = dict(knots=np.array(ROAD), width=5, c=B.curve(np.array(ROAD)), name="road")
    B4.lay_road(V, J, "road", road)
    return V, J, road


def loft(V, J, name, frames, intent="terrain", **kw):
    skip = RD.road_cols(V)
    return J.step(name, lambda: A.loft(V, frames, A.TERRAIN, down=True, skip_cols=skip, **kw), intent=intent)


# ---------------------------------------------------------------- the base

def base_frames(road, rng, clicks=(3, 5), edge_y=lambda z: 26.0, rise=0.8, dip=None):
    """Frames from the road's east edge square across to the board's edge, every 3-6 blocks: the edge click, a
    shoulder at the road's height, then a few clicks rising to the edge, each +-1. dip = (z0, z1, x, depth, r):
    a hollow planned into the base (a loft cannot take it out later)."""
    E = B5.edge_line(road, "east")
    frames = []
    for st in B5.stations(E["s"][0], E["s"][-1], rng):
        i = B5.at(E, st)
        p, y, sh = E["e"][i], E["y"][i], E["sh"][i]
        z = p[1]
        ey = edge_y(z)
        pts = [(p[0], y, z), (sh[0], y, sh[1])]
        n = int(rng.integers(clicks[0], clicks[1] + 1))
        for q in np.sort(rng.uniform(0.12, 0.9, n)):
            x = sh[0] + (X1 - sh[0]) * q
            h = y + (ey - y) * q ** rise + rng.integers(-1, 2)
            if dip and dip[0] <= z <= dip[1]:
                h -= dip[3] * max(0.0, 1 - abs(x - dip[2]) / dip[4])
            pts.append((x, round(h), z + rng.uniform(-1, 1)))
        pts.append((X1, ey, z))
        frames.append(np.array(pts, float))
    return frames


# ---------------------------------------------------------------- a mountain stacked on

def mountain_frames(centre, peak_y, base_y, half_x, half_z, n_frames, n_points, rng, flat=0.0, jag=1.0):
    """Frames across a mountain (running in x), n_frames of them along z, each n_points clicks from foot to foot.
    The height at (x, z) is the base plus a bell: a cosine in both directions, its top held flat over `flat` of the
    width, each click +-jag."""
    cx, cz = centre
    frames = []
    for zf in np.linspace(cz - half_z, cz + half_z, n_frames):
        u = (zf - cz) / half_z
        pts = []
        for xf in np.linspace(cx - half_x, cx + half_x, n_points):
            v = (xf - cx) / half_x
            r = max(abs(u), abs(v)) * 0.4 + math.hypot(u, v) * 0.6
            r = max(0.0, (r - flat) / (1 - flat)) if flat else r
            g = 0.5 * (1 + math.cos(math.pi * min(r, 1.0)))
            h = base_y + (peak_y - base_y) * g
            if 0 < abs(v) < 1 and 0 < abs(u) < 1:
                h += rng.uniform(-jag, jag)
            pts.append((xf + rng.uniform(-0.5, 0.5), round(h), zf))
        frames.append(np.array(pts, float))
    return frames


# ---------------------------------------------------------------- a cliff plane, then terrain against it

def cliff_plane(trace, bottom, height):
    """The plane of a cliff: one frame per point of the trace, two clicks each, its foot and its top one block
    further out: a face, filled down behind (-d)."""
    return [np.array([(x, bottom, z), (x + 1.0, bottom + height, z)], float) for x, z in trace]


def above_cliff(trace, bottom, height, rng):
    """Terrain lofted on from the cliff's top edge out to the board's edge."""
    frames = []
    for x, z in trace:
        top = bottom + height
        pts = [(x + 1.0, top, z), (x + 3.0, top, z)]
        for q in np.sort(rng.uniform(0.2, 0.85, 2)):
            pts.append((x + 3 + (X1 - x - 3) * q, top + 2 * q + rng.integers(0, 2), z))
        pts.append((X1, top + 3, z))
        frames.append(np.array(pts, float))
    return frames


# ---------------------------------------------------------------- gullies

def gully_frames(z0, z1, x0, x1, y0, y1, gullies, rng, every=4.0, depth=4, half=3.0, drift=0.6, points=None):
    """A hillside rising from x0 (y0) to x1 (y1), lofted across: frames of constant x running along z, one every
    `every` blocks up the slope, each notched where a gully crosses it (a V `depth` deep, `half` wide either side).
    The rails along x carry the notches down the slope; `drift` moves each gully a little from frame to frame so it
    meanders."""
    pos = list(gullies)
    frames = []
    x = x0
    while x <= x1 + 1e-6:
        t = (x - x0) / (x1 - x0)
        y = y0 + (y1 - y0) * t
        zs = [z0]
        for g in sorted(pos):
            zs += [g - half, g, g + half]
        zs.append(z1)
        pts = []
        for z in zs:
            h = y
            for g in pos:
                if abs(z - g) < 1e-6:
                    h = y - depth * (0.4 + 0.6 * t)       # deeper up the slope, where the gully is cut
            pts.append((x, round(h), z))
        if points:                                         # many points: the same frame clicked densely
            f = np.array(pts, float)
            dense = []
            for zz in np.linspace(z0, z1, points):
                dense.append((x, float(np.interp(zz, f[:, 2], f[:, 1])), zz))
            pts = dense
        frames.append(np.array(pts, float))
        pos = [g + rng.uniform(-drift, drift) for g in pos]
        x += every
    return frames


def ridge_frames(z0, z1, x0, x1, y0, y1, every, amp, rng):
    """The other way to a gully: frames running down the slope (along x), every `every` blocks along z, alternately
    `amp` above and below the hillside; the loft across them leaves a gully at every low frame."""
    frames = []
    k = 0
    for z in np.arange(z0, z1 + 1e-6, every):
        off = amp if k % 2 == 0 else -amp
        pts = [(x, round(y0 + (y1 - y0) * (x - x0) / (x1 - x0) + off * min(1, (x - x0) / 6)), z)
               for x in np.linspace(x0, x1, 5)]
        frames.append(np.array(pts, float))
        k += 1
    return frames


def gully_read(V, z0, z1, x0, x1, gullies):
    """Down each gully: at every x, its depth below the mean of the ground 4-6 blocks to either side; the share of
    the slope it stays 2 or more deep, its median depth and width (columns 1+ below that mean)."""
    h = V.top()
    out = []
    for g in gullies:
        ds, ws = [], []
        for x in range(int(x0) + 2, int(x1) - 1):
            i = x - V.x0
            k = int(round(g)) - V.z0
            lo = max(k - 4, 0)
            seg = h[i, lo:k + 5]
            if len(seg) < 9:
                continue
            j = int(np.argmin(seg))
            kk = lo + j
            sides = np.concatenate([h[i, max(kk - 6, 0):max(kk - 3, 0)], h[i, kk + 4:kk + 7]])
            if not len(sides):
                continue
            m = sides.mean()
            ds.append(m - h[i, kk])
            ws.append(int((h[i, max(kk - 5, 0):kk + 6] <= m - 1).sum()))
        ds = np.array(ds)
        out.append(dict(depth=float(np.median(ds)), held=float(np.mean(ds >= 2) * 100), width=float(np.median(ws))))
    return out


# ---------------------------------------------------------------- reading

def read(V, J, name, why, extra=""):
    h = V.top()
    road = RD.road_cols(V)
    land = ~road
    sp = RD.spikes(h, mask=land)
    ov = RD.overhangs(V)
    wv = RD.waviness(h, land)
    gr = RD.grooves(h, land)
    se = RD.seams(V, road, beside=ndi.binary_dilation(~road, iterations=1))
    S, mat, hh = B.surface(V)
    pk = T.peaks(S, S.land & ~S.wet)[:2]
    steps = []
    for r in J.rows:
        if r.name.startswith("loft"):
            steps.append(f"{r.name}: +{sum(r.placed.values())} blocks, raised {r.surface.raised} cut {r.surface.cut}")
    say(f"== {name}: {why}")
    say(f"   spikes {sp['spikes']}, overhanging columns {ov['columns']}, curvature at 4 p90 {wv['lap4_p90']:.1f}, "
        f"grooves {gr['groove']:.0f}%, road edges flush {se.get('flush', 0):.0f}% wall {se.get('wall', 0):.0f}%")
    if pk:
        say("   peaks: " + "; ".join(f"({p['x']},{p['z']}) y {p['y']:.0f} prominence {p['prominence']:.0f} upper half "
                                     f"{p['upper']} flat top {p['flat_top']}" for p in pk))
    for s in steps:
        say("   " + s)
    if extra:
        say("   " + extra)


def pictures(V, name, frames=None, corner="se", box=None):
    NB.studio_iso(V.a, os.path.join(C.RENDERS, f"design-{name}.png"), x0=V.x0, z0=V.z0, corner=corner, scale=3,
                  box=box, title=f"design, {name}")
    if frames:
        marks = [dict(kind="points", pts=B5.fire(f, 1.0), color=c, r=1, outline=None) for f, c in frames]
        NB.render(V.a, os.path.join(C.RENDERS, f"design-{name}-frames.png"), x0=V.x0, z0=V.z0, yaw=200, pitch=45,
                  scale=4, marks=marks, title=f"design, {name}: the lofts' frames as fire, one colour per loft")


COLOURS = [(255, 170, 30), (255, 60, 60), (60, 200, 255), (120, 255, 120), (255, 120, 255)]


# ---------------------------------------------------------------- the cases

def case_base(name="base"):
    rng = np.random.default_rng(1)
    V, J, road = setup()
    fb = base_frames(road, rng)
    loft(V, J, "loft the base", fb)
    read(V, J, name, f"one loft of {len(fb)} frames, road to edge, 3-5 clicks each, rising to 26")
    pictures(V, name, [(fb, COLOURS[0])])
    return V, J, road, fb


def case_mountains():
    """The base, then a mountain stacked on, at frame and point counts from few to many."""
    res = []
    for nf, npnt in ((3, 5), (5, 5), (5, 9), (9, 9), (9, 15), (15, 15), (15, 25), (25, 25)):
        rng = np.random.default_rng(2)
        V, J, road = setup()
        fb = base_frames(road, np.random.default_rng(1))
        loft(V, J, "loft the base", fb)
        fm = mountain_frames((18, 80), 58, 22, 24, 28, nf, npnt, rng, flat=0.12)
        hi_click = max(f[:, 1].max() for f in fm)
        loft(V, J, f"loft a mountain, {nf} frames x {npnt} clicks", fm, intent="peak")
        h = V.top()
        sub = (slice(18 - 24 - V.x0, 18 + 24 - V.x0), slice(80 - 28 - V.z0, 80 + 28 - V.z0))
        m = h[sub]
        lap = RD.waviness(h[sub[0], sub[1]].astype(float))
        sp = RD.spikes(h)
        S, mat, hh = B.surface(V)
        pk = T.peaks(S, S.land & ~S.wet)
        p0 = max(pk, key=lambda p: p["y"]) if pk else dict(y=0, prominence=0, flat_top=0, upper=0)
        gx, gz = np.gradient(m.astype(float))
        flank = np.hypot(gx, gz)
        r = dict(frames=nf, points=npnt, top=int(m.max()), click=int(hi_click), over=int(m.max() - hi_click),
                 prom=p0["prominence"], flat=p0["flat_top"], upper=p0["upper"], spikes=sp["spikes"],
                 rough=lap["lap4_p90"], steep=float(np.percentile(flank, 95)))
        res.append(r)
        say(f"   mountain {nf:2d} frames x {npnt:2d} clicks: top y {r['top']} (highest click {r['click']}, over "
            f"{r['over']:+d}), prominence {r['prom']:.0f}, flat top {r['flat']}, upper half {r['upper']}, spikes "
            f"{r['spikes']}, curvature p90 {r['rough']:.1f}, steepest flank p95 {r['steep']:.1f}")
        if (nf, npnt) in ((5, 9), (15, 25)):
            pictures(V, f"mountain-{nf}x{npnt}", [(fb, COLOURS[0]), (fm, COLOURS[1])])
    return res


def case_cliff():
    rng = np.random.default_rng(3)
    V, J, road = setup()
    trace = [(6 + 4 * math.sin(z / 9.0) + rng.uniform(-0.5, 0.5), z) for z in np.arange(20, 76, 2.5)]
    # the base is planned low east of the cliff's line: its top is lofted on, so the base must not stand above it
    fb = base_frames(road, np.random.default_rng(1), edge_y=lambda z: 22.0)
    loft(V, J, "loft the base", fb)
    bottom = 18
    fc = cliff_plane(trace, bottom, 11)
    loft(V, J, "loft the cliff's plane", fc, intent="cliff")
    fa = above_cliff(trace, bottom, 11, rng)
    loft(V, J, "loft the ground above the cliff", fa)
    h = V.top()
    drops = []
    for x, z in trace:
        i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
        row = h[i - 4:i + 5, k]
        drops.append(int(np.max(np.abs(np.diff(row)))))
    top_seam = []
    for x, z in trace:
        i, k = int(math.floor(x + 1)) - V.x0, int(math.floor(z)) - V.z0
        top_seam.append(int(h[i + 1, k] - h[i, k]))
    read(V, J, "cliff", "the base planned low, then a cliff's plane (two clicks a frame, 11 high), then the ground "
                        "lofted on from its top edge",
         extra=f"the face: steepest one-column step along the trace median {np.median(drops):.0f}, min "
               f"{min(drops)}; at the top edge the ground beyond steps {np.median(top_seam):+.0f} (median)")
    pictures(V, "cliff", [(fb, COLOURS[0]), (fc, COLOURS[1]), (fa, COLOURS[2])], corner="sw")
    # the same cliff clicked inside the base's frames
    V2, J2, road2 = setup()
    fb2 = base_frames(road2, np.random.default_rng(1), edge_y=lambda z: 22.0)
    for f in fb2:
        z = f[0][2]
        if 20 <= z <= 76:
            x_c = 6 + 4 * math.sin(z / 9.0)
            f[:, 1] = np.where(f[:, 0] > x_c, np.maximum(f[:, 1], bottom + 11), f[:, 1])
    loft(V2, J2, "loft the base with the cliff in its frames", fb2)
    h2 = V2.top()
    drops2 = []
    for x, z in trace:
        i, k = int(math.floor(x)) - V2.x0, int(math.floor(z)) - V2.z0
        drops2.append(int(np.max(np.abs(np.diff(h2[i - 4:i + 5, k])))))
    read(V2, J2, "cliff-in-base", "the same cliff clicked into the base's own frames",
         extra=f"the face: steepest one-column step along the trace median {np.median(drops2):.0f}, min {min(drops2)}")
    pictures(V2, "cliff-in-base", [(fb2, COLOURS[0])], corner="sw")


def case_dip():
    rng = np.random.default_rng(4)
    V, J, road = setup()
    fb = base_frames(road, np.random.default_rng(1))
    loft(V, J, "loft the base", fb)
    # a dip lofted afterwards: frames below the ground change nothing
    fd = [np.array([(x, 14, z) for x in np.linspace(0, 30, 5)], float) for z in np.arange(110, 141, 5)]
    before = V.top().copy()
    loft(V, J, "loft a dip afterwards", fd)
    lowered = int((V.top() < before).sum())
    read(V, J, "dip-after", "a dip lofted onto the finished base", extra=f"columns lowered: {lowered}")
    V2, J2, road2 = setup()
    fb2 = base_frames(road2, np.random.default_rng(1), dip=(105, 145, 15, 9, 14))
    loft(V2, J2, "loft the base with the dip planned in", fb2)
    h = V2.top()
    sub = h[15 - 14 - V2.x0:15 + 14 - V2.x0, 105:146]
    rim = np.concatenate([h[15 - 18 - V2.x0, 105:146], h[15 + 18 - V2.x0, 105:146]])
    read(V2, J2, "dip-planned", "the hollow clicked into the base's frames (9 deep at its middle, 14 wide each side)",
         extra=f"the hollow's floor y {int(sub.min())}, its rim median y {np.median(rim):.0f}")
    pictures(V2, "dip-planned", [(fb2, COLOURS[0])], corner="sw")


def case_gullies():
    rng = np.random.default_rng(5)
    for tag, fn, why in (
        ("gullies-notched", lambda: gully_frames(10, 150, 0, 44, 16, 40, [40, 75, 110], rng),
         "frames across a hillside every 4 blocks up it, each notched where three gullies cross (4 deep, 3 wide)"),
        ("gullies-notched-dense", lambda: gully_frames(10, 150, 0, 44, 16, 40, [40, 75, 110], rng, points=40),
         "the same notches clicked with 40 points a frame"),
        ("gullies-notched-every8", lambda: gully_frames(10, 150, 0, 44, 16, 40, [40, 75, 110], rng, every=8),
         "the same, frames every 8 up the slope"),
        ("gullies-ridges", lambda: ridge_frames(10, 150, 0, 44, 16, 40, 6, 2, rng),
         "frames down the slope every 6 blocks along it, alternately 2 above and 2 below the hillside"),
    ):
        V, J, road = setup()
        fb = base_frames(road, np.random.default_rng(1), edge_y=lambda z: 16.0)
        loft(V, J, "loft the base", fb)
        fg = fn()
        loft(V, J, "loft the hillside", fg)
        gul = [40, 75, 110] if "notched" in tag else list(np.arange(10, 151, 6)[1::2])[:6]
        gr = gully_read(V, 10, 150, 0, 44, gul)
        extra = "gullies: " + "; ".join(f"at z {g:.0f} median depth {r['depth']:.1f}, held 2+ deep over {r['held']:.0f}% "
                                         f"of the slope, width {r['width']:.0f}" for g, r in zip(gul, gr))
        read(V, J, tag, why, extra=extra)
        pictures(V, tag, [(fb, COLOURS[0]), (fg, COLOURS[2])], corner="sw")


def main():
    cases = sys.argv[1:] or ["base", "mountains", "cliff", "dip", "gullies", "cliff-tapered", "ridge", "breaking",
                             "gullies-placed", "ridge-gullies", "ridge-integrated"]
    for c in cases:
        ({"base": case_base, "mountains": case_mountains, "cliff": case_cliff, "dip": case_dip,
          "gullies": case_gullies} | EXTRA)[c]()
    with open(os.path.join(C.RENDERS, "design-readings.txt"), "a" if len(sys.argv) > 1 else "w") as fh:
        fh.write("\n".join(OUT) + "\n")



# ---------------------------------------------------------------- the second round: tapers, a ridge, breaking points

def case_cliff_tapered():
    """The cliff again, its height and the ground above it tapering to the base over its last 12 blocks each end, so
    the stacked loft does not end in a wall."""
    rng = np.random.default_rng(3)
    V, J, road = setup()
    zs = np.arange(14, 83, 2.5)
    trace = [(6 + 4 * math.sin(z / 9.0) + rng.uniform(-0.5, 0.5), z) for z in zs]
    fb = base_frames(road, np.random.default_rng(1), edge_y=lambda z: 22.0)
    loft(V, J, "loft the base", fb)
    h0 = V.top()
    bottom = 18

    def env(z):
        return max(0.0, min(1.0, (z - zs[0]) / 12, (zs[-1] - z) / 12))
    fc, fa = [], []
    for x, z in trace:
        hh = 11 * env(z)
        base_here = int(h0[int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0])
        top = max(base_here, bottom + hh)
        fc.append(np.array([(x, base_here, z), (x + 1.0, top, z)], float))
        edge = int(h0[X1 - V.x0, int(math.floor(z)) - V.z0])
        pts = [(x + 1.0, top, z), (x + 3.0, top, z)]
        for q in (0.35, 0.7):
            xx = x + 3 + (X1 - x - 3) * q
            bb = int(h0[int(math.floor(xx)) - V.x0, int(math.floor(z)) - V.z0])
            pts.append((xx, bb + (top + 2 * q - bb) * env(z) + rng.integers(0, 2) * env(z), z))
        pts.append((X1, edge + 3 * env(z), z))
        fa.append(np.array(pts, float))
    loft(V, J, "loft the cliff's plane, tapered", fc, intent="cliff")
    loft(V, J, "loft the ground above it, tapered", fa)
    h = V.top()
    ends = []
    for z in (zs[0] + 2, zs[-1] - 2):
        k = int(z) - V.z0
        ends.append(int(np.max(np.abs(np.diff(h[10 - V.x0:40 - V.x0, k - 2:k + 3], axis=1)))))
    mids = []
    for x, z in trace[len(trace) // 3: 2 * len(trace) // 3]:
        i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
        mids.append(int(np.max(np.abs(np.diff(h[i - 4:i + 5, k])))))
    read(V, J, "cliff-tapered", "the cliff and the ground above it tapering into the base over 12 blocks each end",
         extra=f"the face in its middle third: steepest step median {np.median(mids):.0f}; across the stacked loft's ends "
               f"the steepest step along z: {ends[0]}, {ends[1]}")
    pictures(V, "cliff-tapered", [(fb, COLOURS[0]), (fc, COLOURS[1]), (fa, COLOURS[2])], corner="nw")


def mountain_ridge_frames(cx, cz, rng, n_frames=9, n_points=11, base=22):
    """A designed mountain: a ridge curving over 60 blocks with two summits (y 60 and 52) and a saddle (44), the
    west side steep and the east side long, a shoulder flat enough for a tree halfway down the east side."""
    frames = []
    zs = np.linspace(cz - 30, cz + 30, n_frames)
    for zf in zs:
        u = (zf - cz) / 30
        crest_x = cx + 6 * math.sin(u * 2.2)
        crest_y = base + (60 - base) * math.exp(-((u + 0.45) / 0.3) ** 2) + (52 - base) * math.exp(
            -((u - 0.5) / 0.28) ** 2)
        crest_y = max(crest_y, base + (44 - base) * (1 - abs(u)) ** 0.6)
        pts = []
        for xf in np.linspace(cx - 24, cx + 26, n_points):
            if xf <= crest_x:                                  # the steep west side
                t = (crest_x - xf) / max(crest_x - (cx - 24), 1)
                h = crest_y - (crest_y - base) * min(1, t * 1.6) ** 0.7
            else:                                              # the long east side, with a shoulder
                t = (xf - crest_x) / max((cx + 26) - crest_x, 1)
                h = crest_y - (crest_y - base) * t ** 1.3
                if 0.35 < t < 0.5:
                    h = crest_y - (crest_y - base) * 0.35 ** 1.3
            if abs(u) > 0.85:
                h = base + (h - base) * (1 - abs(u)) / 0.15   # the ends come down to the base
            pts.append((xf + rng.uniform(-0.7, 0.7), round(h + rng.uniform(-1, 1)), zf + rng.uniform(-1, 1)))
        frames.append(np.array(pts, float))
    return frames


def case_ridge():
    for nf, npnt in ((5, 7), (9, 11), (15, 21)):
        rng = np.random.default_rng(7)
        V, J, road = setup()
        fb = base_frames(road, np.random.default_rng(1))
        loft(V, J, "loft the base", fb)
        fr = mountain_ridge_frames(14, 80, rng, nf, npnt)
        loft(V, J, f"loft the ridge, {nf} frames x {npnt} clicks", fr, intent="peak")
        S, mat, hh = B.surface(V)
        pk = [p for p in T.peaks(S, S.land & ~S.wet) if p["prominence"] >= 5]
        read(V, J, f"ridge-{nf}x{npnt}", "a designed mountain: a curving ridge, two summits and a saddle, a steep "
                                          "west side, a long east side with a shoulder",
             extra=f"summits of prominence 5+: {len(pk)}")
        pictures(V, f"ridge-{nf}x{npnt}", [(fb, COLOURS[0]), (fr, COLOURS[1])], corner="ne")


def case_breaking():
    """Where a stacked peak falls apart: a narrow peak (24 x 28 blocks at its foot) with clicks jagged by +-3, at
    frames and clicks from few to the plugin's 50."""
    for nf, npnt, jag in ((5, 9, 3.0), (9, 25, 3.0), (15, 49, 3.0), (25, 49, 3.0), (40, 49, 3.0), (15, 49, 0.0),
                          (40, 49, 0.0), (15, 49, 1.0)):
        rng = np.random.default_rng(9)
        V, J, road = setup()
        fb = base_frames(road, np.random.default_rng(1))
        loft(V, J, "loft the base", fb)
        fm = mountain_frames((18, 80), 60, 22, 12, 14, nf, npnt, rng, jag=jag)
        hi = max(f[:, 1].max() for f in fm)
        loft(V, J, "loft the peak", fm, intent="peak")
        h = V.top()
        sub = h[18 - 14 - V.x0:18 + 14 - V.x0, 80 - 16:80 + 16]
        sp = RD.spikes(h)
        ov = RD.overhangs(V)
        wv = RD.waviness(sub.astype(float))
        gr = RD.grooves(sub)
        say(f"   narrow peak, clicks +-{jag:.0f}, {nf:2d} frames x {npnt:2d} clicks: top {int(sub.max())} (highest click {int(hi)}), "
            f"spikes {sp['spikes']}, pits {sp['pits']}, overhanging columns {ov['columns']}, curvature p90 "
            f"{wv['lap4_p90']:.1f}, single steps {wv['single']:.0f}%, grooves {gr['groove']:.0f}%")
        if (nf, npnt) in ((5, 9), (40, 49)):
            pictures(V, f"peak-{nf}x{npnt}-jag{jag:.0f}", [(fm, COLOURS[1])], corner="se", box=(-10, 46, 50, 110))


def case_gullies_placed():
    """Two gullies where they are wanted: frames down the hillside every 5 +- 2 blocks along it, on the hillside's
    own height except the two frames at the gullies, 3 below it; each frame starts at the base's height at its foot,
    so the hillside rises out of the base rather than standing on it."""
    rng = np.random.default_rng(6)
    V, J, road = setup()
    fb = base_frames(road, np.random.default_rng(1), edge_y=lambda z: 16.0)
    loft(V, J, "loft the base", fb)
    h0 = V.top()
    gullies = (52.0, 103.0)
    zs, z = [], 10.0
    while z <= 150:
        zs.append(z)
        z += 5 + rng.uniform(-2, 2)
    zs = sorted(set([round(v, 1) for v in zs] + list(gullies)))
    frames = []
    for zf in zs:
        foot = int(h0[0 - V.x0, int(zf) - V.z0])
        low = 3.0 if any(abs(zf - g) < 0.5 for g in gullies) else 0.0
        pts = []
        for x in np.linspace(0, 44, 6):
            t = x / 44
            hill = foot + (40 - foot) * t ** 0.9 + rng.uniform(-0.5, 0.5)
            pts.append((x, round(hill - low * min(1, t / 0.15)), zf))
        frames.append(np.array(pts, float))
    loft(V, J, "loft the hillside", frames)
    gr = gully_read(V, 10, 150, 0, 44, list(gullies))
    others = gully_read(V, 10, 150, 0, 44, [30.0, 78.0, 128.0])
    read(V, J, "gullies-placed", "two gullies placed: frames down the slope every 5 +- 2, two of them 3 below the hillside",
         extra="gullies: " + "; ".join(f"at z {g:.0f} depth {r['depth']:.1f}, held 2+ over {r['held']:.0f}%, width "
                                       f"{r['width']:.0f}" for g, r in zip(gullies, gr))
         + "; elsewhere (z 30, 78, 128): " + ", ".join(f"{r['depth']:.1f}" for r in others))
    pictures(V, "gullies-placed", [(fb, COLOURS[0]), (frames, COLOURS[2])], corner="sw")


def _undug(f, plain, zf):
    """A gully frame with its drop taken out: the plain ridge's nearest frame moved to its z."""
    j = int(np.argmin(np.abs(zf - f[:, 2].mean())))
    out = plain[j].copy()
    out[:, 2] = f[:, 2]
    return out


def case_ridge_gullies():
    """Gullies down the designed ridge's long east flank, planned into the mountain's own loft (a loft cannot cut
    them later): at each gully a frame whose east side drops below the flank from 4 blocks under the crest, deepest
    halfway down and fading at the foot, with a frame at full height 2 blocks either side so the gully stays narrow.
    Three gullies, each its own depth."""
    rng = np.random.default_rng(7)
    V, J, road = setup()
    fb = base_frames(road, np.random.default_rng(1))
    loft(V, J, "loft the base", fb)
    plain = mountain_ridge_frames(14, 80, rng, 15, 13)
    gullies = [(66.0, 3.0), (84.0, 4.5), (97.0, 2.5)]
    zf = np.array([f[:, 2].mean() for f in plain])
    keep = [f for f, z in zip(plain, zf) if all(abs(z - g) > 3.0 for g, _d in gullies)]
    extra = []
    for g, depth in gullies:
        for dz, dd in ((-2.0, 0.0), (0.0, depth), (2.0, 0.0)):
            r2 = np.random.default_rng(int(g * 10 + dz))
            # the frame of the plain ridge nearest this z, moved to it
            j = int(np.argmin(np.abs(zf - (g + dz))))
            fr = plain[j].copy()
            fr[:, 2] = g + dz + r2.uniform(-0.3, 0.3, len(fr))
            if dd:
                crest = int(np.argmax(fr[:, 1]))
                n = len(fr) - crest - 1
                for m in range(crest + 1, len(fr)):
                    t = (m - crest) / max(n, 1)                  # 0 at the crest, 1 at the foot
                    fr[m, 1] -= round(dd * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - 0.12) / 0.88)))))
            extra.append(fr)
    frames = sorted(keep + extra, key=lambda f: f[:, 2].mean())
    loft(V, J, "loft the ridge with its gullies planned in", frames, intent="peak")
    h = V.top()
    # the same ridge without its gullies, for the depth: the plain frames at the same z
    V0, J0, _r = setup()
    loft(V0, J0, "loft the base", fb)
    plain_frames = sorted(keep + [f if not any(abs(f[:, 2].mean() - g) < 0.5 for g, _d in gullies) else
                                  _undug(f, plain, zf) for f in extra], key=lambda f: f[:, 2].mean())
    loft(V0, J0, "loft the plain ridge", plain_frames, intent="peak")
    h0 = V0.top()
    out = []
    for g, depth in gullies:
        ds = []
        for x in range(16, 38):
            i = x - V.x0
            k = int(round(g)) - V.z0
            ds.append(float((h0[i, k - 1:k + 2] - h[i, k - 1:k + 2]).max()))
        ds = np.array(ds)
        out.append(f"at z {g:.0f} (planned {depth:.1f}) below the plain ridge: median {np.median(ds):.1f}, deepest "
                   f"{ds.max():.0f}, 1.5+ over {np.mean(ds >= 1.5) * 100:.0f}% of the flank")
    read(V, J, "ridge-gullies", "the designed ridge with three gullies planned into its east flank",
         extra="gullies: " + "; ".join(out))
    pictures(V, "ridge-gullies", [(fb, COLOURS[0]), (frames, COLOURS[1])], corner="se")
    for corner in ("se", "ne"):
        NB.studio_iso(V.a, os.path.join(C.RENDERS, f"design-ridge-gullies-close-{corner}.png"), x0=V.x0, z0=V.z0,
                      box=(-8, 46, 44, 116), corner=corner, scale=6,
                      title=f"design, the ridge's east flank with three gullies planned in, close (from the {corner})")


def ridge_with_gullies(V, J, fb, seed=7):
    """The base and the gullied ridge of `case_ridge_gullies`, built into V; returns the ridge's frames."""
    rng = np.random.default_rng(seed)
    loft(V, J, "loft the base", fb)
    plain = mountain_ridge_frames(14, 80, rng, 15, 13)
    gullies = [(66.0, 3.0), (84.0, 4.5), (97.0, 2.5)]
    zf = np.array([f[:, 2].mean() for f in plain])
    keep = [f for f, z in zip(plain, zf) if all(abs(z - g) > 3.0 for g, _d in gullies)]
    extra = []
    for g, depth in gullies:
        for dz, dd in ((-2.0, 0.0), (0.0, depth), (2.0, 0.0)):
            r2 = np.random.default_rng(int(g * 10 + dz))
            j = int(np.argmin(np.abs(zf - (g + dz))))
            fr = plain[j].copy()
            fr[:, 2] = g + dz + r2.uniform(-0.3, 0.3, len(fr))
            if dd:
                crest = int(np.argmax(fr[:, 1]))
                n = len(fr) - crest - 1
                for m in range(crest + 1, len(fr)):
                    t = (m - crest) / max(n, 1)
                    fr[m, 1] -= round(dd * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - 0.12) / 0.88)))))
            extra.append(fr)
    frames = sorted(keep + extra, key=lambda f: f[:, 2].mean())
    loft(V, J, "loft the ridge with its gullies", frames, intent="peak")
    return frames


def apron_frames(V, base_h, rng, n=40, out=(9, 15), up=0.45, keep_inside=True, inset=None):
    """A loft round the whole mountain: radial frames, each from a point on the mountain's flank (a share `up` of
    the way up from its foot) out to the floor ahead (9-15 blocks beyond the foot), with a click between on a
    concave foot slope. Ordered round the mountain and closed, so it is one loft going all the way round."""
    h = V.top()
    rise = (h - base_h) >= 2
    lab, k = ndi.label(rise)
    sizes = ndi.sum(rise, lab, range(1, k + 1))
    m = lab == 1 + int(np.argmax(sizes))
    ii, kk = np.nonzero(m)
    cx, cz = ii.mean() + V.x0, kk.mean() + V.z0
    frames = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False) + rng.uniform(-0.04, 0.04, n):
        u = np.array([math.cos(a), math.sin(a)])
        # walk out from the centre to the mountain's foot
        r, foot = 0.0, None
        while r < 80:
            x, z = cx + u[0] * r, cz + u[1] * r
            i, k2 = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
            if not (0 <= i < V.nx and 0 <= k2 < V.nz) or not m[i, k2]:
                foot = r
                break
            r += 0.5
        if foot is None or foot < 3:
            continue
        def ground(rr):
            x, z = cx + u[0] * rr, cz + u[1] * rr
            i = int(np.clip(math.floor(x) - V.x0, 0, V.nx - 1)); k2 = int(np.clip(math.floor(z) - V.z0, 0, V.nz - 1))
            return x, z, int(h[i, k2]), int(base_h[i, k2])
        # the inner click: back up the flank to where it has risen `up` of its height above the base
        rr = foot
        x, z, top, b = ground(foot - 1)
        inner = None
        if inset is not None:                      # one rule round the whole mountain: `inset` blocks in from the foot
            x, z, top, b = ground(max(foot - inset, 0.5))
            inner = (x, top, z, foot - inset)
        for back in (np.arange(1, foot, 0.5) if inner is None else []):
            x, z, top, b = ground(foot - back)
            if top - b >= max(3, up * (h[m].max() - b)):
                inner = (x, top, z, foot - back)
                break
        if inner is None:                          # a low flank: the click 2 blocks in from the foot, never a gap
            if not keep_inside:
                continue
            x, z, top, b = ground(max(foot - 2, 0.5))
            inner = (x, top, z, foot - 2)
        o = rng.uniform(*out)
        if not keep_inside:
            xo, zo, _t, bo = ground(foot + o)
            if not (V.x0 + 1 <= xo <= V.x0 + V.nx - 2 and V.z0 + 1 <= zo <= V.z0 + V.nz - 2):
                continue
        # an outer click beyond the board is pulled back inside it, so no frame is dropped and the loop has no gap
        while o > 3:
            xo, zo, _t, bo = ground(foot + o)
            if V.x0 + 1 <= xo <= V.x0 + V.nx - 2 and V.z0 + 1 <= zo <= V.z0 + V.nz - 2:
                break
            o -= 1.0
        xo, zo, _t, bo = ground(foot + o)
        xm, zm, _t2, bm = ground(foot + o * 0.35)
        ym = bm + (inner[1] - bm) * 0.28 + rng.uniform(-0.5, 0.5)
        frames.append(np.array([(inner[0], inner[1], inner[2]), (xm, round(ym), zm), (xo, bo, zo)], float))
    if frames:
        frames.append(frames[0])
    return frames


def hill_frames(cx, cz, rise, half_x, half_z, base_h, V, rng, n=5, pts=5):
    """A small hill on its own: n frames across it, its ends tapering into the ground under it."""
    frames = []
    for zf in np.linspace(cz - half_z, cz + half_z, n):
        u = (zf - cz) / half_z
        row = []
        for xf in np.linspace(cx - half_x, cx + half_x, pts):
            v = (xf - cx) / half_x
            i = int(np.clip(math.floor(xf) - V.x0, 0, V.nx - 1)); k = int(np.clip(math.floor(zf) - V.z0, 0, V.nz - 1))
            g = max(0.0, 1 - (u * u + v * v)) ** 1.2
            row.append((xf + rng.uniform(-0.5, 0.5), round(base_h[i, k] + rise * g + rng.uniform(-0.4, 0.4)), zf))
        frames.append(np.array(row, float))
    return frames


def case_ridge_integrated():
    """The gullied ridge seated in the land: a loft round the whole mountain from points on its flank out to the floor
    ahead, and three small hills of their own nearby so the mountain does not rise out of a flat plain."""
    for tag, apron, hills in (("ridge-alone", False, False), ("ridge-apron", True, False),
                              ("ridge-integrated", True, True)):
        rng = np.random.default_rng(11)
        V, J, road = setup()
        fb = base_frames(road, np.random.default_rng(1))
        base_only = V.copy()
        J0 = A.BlockJournal(base_only)
        loft(base_only, J0, "loft the base", fb)
        base_h = base_only.top()
        fr = ridge_with_gullies(V, J, fb)
        marks = [(fb, COLOURS[0]), (fr, COLOURS[1])]
        if apron:
            fa = apron_frames(V, base_h, rng, inset=4)
            loft(V, J, f"loft round the mountain ({len(fa) - 1} frames)", fa, ring=True)
            marks.append((fa, COLOURS[2]))
        if hills:
            for (hx, hz, hr, ax, az) in ((-6, 36, 9, 11, 13), (38, 126, 8, 9, 11), (-8, 124, 7, 10, 10)):
                fh = hill_frames(hx, hz, hr, ax, az, base_h, V, rng)
                loft(V, J, f"loft a hill at ({hx}, {hz})", fh)
                marks.append((fh, COLOURS[3]))
        h = V.top()
        rise = (h - base_h) >= 2
        lab, k = ndi.label(rise)
        sizes = ndi.sum(rise, lab, range(1, k + 1))
        m = lab == 1 + int(np.argmax(sizes))
        ring = ndi.binary_dilation(m, iterations=6) & ~ndi.binary_erosion(m, iterations=6)
        gx, gz = np.gradient(h.astype(float))
        sl = np.hypot(gx, gz)[ring]
        edge = ndi.binary_dilation(m, iterations=1) & ~m
        p = np.pad(h, 1, mode="edge")
        nb = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        jump = (nb.max(axis=0) - h)[edge]
        read(V, J, tag, "the gullied ridge" + (", a loft round it" if apron else "") + (", three small hills" if hills
                                                                                       else ""),
             extra=f"at the mountain's foot: steepest step to the mountain from the ground beside it median "
                   f"{np.median(jump):.0f}, p90 {np.percentile(jump, 90):.0f}; slope within 6 of the foot median "
                   f"{np.median(sl):.2f}, p90 {np.percentile(sl, 90):.2f}; the mountain's footprint {int(m.sum())} columns")
        pictures(V, tag, marks, corner="se")
        NB.studio_iso(V.a, os.path.join(C.RENDERS, f"design-{tag}-close.png"), x0=V.x0, z0=V.z0,
                      box=(-24, 46, 24, 140), corner="ne", scale=5, title=f"design, {tag}, close (from the north-east)")


EXTRA = {"cliff-tapered": case_cliff_tapered, "ridge": case_ridge, "breaking": case_breaking,
         "gullies-placed": case_gullies_placed, "ridge-gullies": case_ridge_gullies,
         "ridge-integrated": case_ridge_integrated}


if __name__ == "__main__":
    main()
