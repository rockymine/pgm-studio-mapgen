"""The mountains seated again, after the second crease: a hillier base, three mountains whose peaks are offset rather
than in a line, the largest cut off by the board's edge the way Alpine Mining II's are, and a fade lofted round each
mountain on its own.

    python night_design2.py       # night/renders/design2-*.png, design2-readings.txt

Variants, each one change on the one before: the first design's flat-edged base under the three mountains; the
hillier base; the hillier base with a fade round each mountain and three hills. Read with the edge band
(`night_edge_band`), the straight creases (`night_read.creases`) and the edge readings (`night_am_tin.edges`).
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_am_tin as AT
import night_blocks as NB
import night_board5 as B5
import night_common as C
import night_edge_band as EB
import night_loft_design as D
import night_read as RD

A = C.A
OUT = []
X0, X1 = D.X0, D.X1


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def wander(rng, z0, z1, lo, hi, step=(14, 30)):
    """A height that wanders along z: random knots 14-30 blocks apart, joined smoothly (a cosine between knots)."""
    ks, z = [z0 - 5.0], z0 - 5.0
    while z < z1 + 5:
        z += rng.uniform(*step)
        ks.append(z)
    vs = rng.uniform(lo, hi, len(ks))

    def f(q):
        i = int(np.clip(np.searchsorted(ks, q) - 1, 0, len(ks) - 2))
        t = (q - ks[i]) / (ks[i + 1] - ks[i])
        t = 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0.0), 1.0))
        return vs[i] + (vs[i + 1] - vs[i]) * t
    return f


def hilly_base(road, rng):
    """Frames from the road's east edge to the board's edge, every 3-6 blocks, as the first design's, but the edge's
    height wanders (22..36), each frame rises at its own rate, and two low swells and a hollow run through the land:
    the clicks follow them, so the base is not one slope repeated."""
    E = B5.edge_line(road, "east")
    edge_y = wander(rng, 0, 160, 22, 36)
    swells = [(-2, 30, 4.0, 9, 14), (20, 96, 3.0, 8, 18), (6, 150, -3.0, 9, 10)]   # x, z, height, rx, rz
    frames = []
    for st in B5.stations(E["s"][0], E["s"][-1], rng):
        i = B5.at(E, st)
        p, y, sh = E["e"][i], E["y"][i], E["sh"][i]
        z = p[1]
        ey = edge_y(z)
        rise = rng.uniform(0.6, 1.5)
        pts = [(p[0], y, z), (sh[0], y, sh[1])]
        n = int(rng.integers(3, 7))
        for q in np.sort(rng.uniform(0.1, 0.92, n)):
            x = sh[0] + (X1 - sh[0]) * q
            hh = y + (ey - y) * q ** rise + rng.integers(-1, 2)
            for sx, sz, sh_, rx, rz in swells:
                g = 1 - ((x - sx) / rx) ** 2 - ((z - sz) / rz) ** 2
                if g > 0:
                    hh += sh_ * g ** 0.8
            pts.append((x, round(hh), z + rng.uniform(-1, 1)))
        pts.append((X1, round(ey), z))
        frames.append(np.array(pts, float))
    return frames


def massif(V, base_h, cx, cz, peak, half_x, half_z, rng, n_frames=9, lean=0.0):
    """A mountain's frames across it (in x), n_frames along z, unevenly spaced. Each frame's half-width varies by a
    quarter, its crest moves with `lean` blocks a frame side to side, and its clicks are at uneven places, 5-8 of
    them; a click past the board's east edge is set on the edge at the height the mountain has there, so a mountain
    centred beyond the edge is cut off by it with its highest ground on the edge."""
    zs = np.sort(cz + half_z * np.clip(np.linspace(-1, 1, n_frames) + rng.uniform(-0.08, 0.08, n_frames), -1, 1))
    frames = []
    for zf in zs:
        u = (zf - cz) / half_z
        hx = half_x * rng.uniform(0.75, 1.25) * math.sqrt(max(0.05, 1 - u * u))
        crest = cx + lean * math.sin(u * 2.5) + rng.uniform(-2, 2)
        n = int(rng.integers(5, 9))
        xs = np.sort(crest + hx * np.concatenate([[-1.0], rng.uniform(-0.9, 0.9, n - 2), [1.0]]))
        pts, past = [], False
        for xf in xs:
            v = (xf - crest) / hx
            xc = min(xf, X1)
            if xf >= X1:
                if past:
                    continue
                past = True
                v = (X1 - crest) / hx
            i = int(np.clip(math.floor(xc) - V.x0, 0, V.nx - 1)); k = int(np.clip(math.floor(zf) - V.z0, 0, V.nz - 1))
            g = 0.5 * (1 + math.cos(math.pi * min(1.0, math.hypot(u, v))))
            top = base_h[i, k] + (peak - base_h[i, k]) * g ** 1.1
            jag = 0.0 if abs(v) >= 0.99 else rng.uniform(-1.5, 1.5)
            pts.append((xc, round(top + jag), zf + rng.uniform(-0.8, 0.8)))
        frames.append(np.array(pts, float))
    return frames


def footprint(before, after):
    rise = (after - before) >= 2
    lab, k = ndi.label(rise)
    if not k:
        return rise
    sizes = ndi.sum(rise, lab, range(1, k + 1))
    return lab == 1 + int(np.argmax(sizes))


def fade_frames(V, under, m, rng, n=36, inset=(3, 6), out=(6, 16)):
    """A fade round one mountain into the ground it stands on: radial frames, each from a click 3-6 blocks up its
    flank to the ground 6-16 blocks out beyond its foot, with a click between on a hollow foot slope; both distances
    drawn afresh for every frame, so the fade's outer line wanders. A direction that leaves the board has no frame:
    the frames are ordered so that gap, if any, is where the loft opens, and it lies on the board's edge."""
    h = V.top()
    ii, kk = np.nonzero(m)
    cx, cz = ii.mean() + V.x0, kk.mean() + V.z0

    def ground(rr, u):
        x, z = cx + u[0] * rr, cz + u[1] * rr
        i = int(np.clip(math.floor(x) - V.x0, 0, V.nx - 1)); k2 = int(np.clip(math.floor(z) - V.z0, 0, V.nz - 1))
        inside = V.x0 + 1 <= x <= V.x0 + V.nx - 2 and V.z0 + 1 <= z <= V.z0 + V.nz - 2
        return x, z, int(h[i, k2]), int(under[i, k2]), inside

    got = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False) + rng.uniform(-0.05, 0.05, n):
        u = np.array([math.cos(a), math.sin(a)])
        r, foot = 0.0, None
        while r < 90:
            x, z, _t, _b, inside = ground(r, u)
            i, k2 = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
            if not inside or not m[i, k2]:
                foot = r if inside else None
                break
            r += 0.5
        if foot is None or foot < 3:
            got.append((a, None))
            continue
        o = rng.uniform(*out)
        xo, zo, _t, bo, inside = ground(foot + o, u)
        if not inside:
            got.append((a, None))
            continue
        xi, zi, ti, _b, _in = ground(max(foot - rng.uniform(*inset), 0.5), u)
        xm, zm, _t2, bm, _in = ground(foot + o * rng.uniform(0.25, 0.45), u)
        ym = bm + (ti - bm) * rng.uniform(0.2, 0.35)
        got.append((a, np.array([(xi, ti, zi), (xm, round(ym), zm), (xo, bo, zo)], float)))
    have = [g[1] is not None for g in got]
    if all(have):
        fr = [g[1] for g in got]
        return fr + [fr[0]], True
    # open the loop at the gap: start just after a missing direction and keep the longest unbroken run
    start = have.index(False)
    order = got[start + 1:] + got[:start + 1]
    runs, cur = [], []
    for a, f in order:
        if f is None:
            if cur:
                runs.append(cur)
            cur = []
        else:
            cur.append(f)
    if cur:
        runs.append(cur)
    best = max(runs, key=len) if runs else []
    return best, False


MOUNTAINS = [  # cx, cz, peak, half_x, half_z, lean: offset, the first beyond the east edge
    (54, 66, 64, 30, 30, 4.0),
    (6, 106, 50, 17, 20, 3.0),
    (32, 140, 44, 15, 16, 2.0),
]
HILLS = [(-8, 30, 7, 10, 12), (14, 44, 5, 8, 9), (-10, 136, 6, 9, 10)]


def build(tag, base, fades, hills, seed=21):
    rng = np.random.default_rng(seed)
    V, J, road = D.setup()
    fb = hilly_base(road, np.random.default_rng(3)) if base == "hilly" else D.base_frames(road, np.random.default_rng(1))
    D.loft(V, J, "loft the base", fb)
    base_h = V.top()
    marks = [(fb, D.COLOURS[0])]
    feet = []
    for (cx, cz, pk, hx, hz, lean) in MOUNTAINS:
        before = V.top()
        fr = massif(V, before, cx, cz, pk, hx, hz, rng, lean=lean)
        D.loft(V, J, f"loft a mountain at ({cx}, {cz})", fr, intent="peak")
        marks.append((fr, D.COLOURS[1]))
        m = footprint(before, V.top())
        feet.append((m, before))
    if fades:
        for j, (m, before) in enumerate(feet):
            fa, closed = fade_frames(V, before, m, rng)
            if len(fa) >= 4:
                D.loft(V, J, f"loft a fade round mountain {j + 1} ({len(fa)} frames, "
                             f"{'closed' if closed else 'open at the board edge'})", fa, ring=closed)
                marks.append((fa, D.COLOURS[2]))
    if hills:
        for (hx, hz, hr, ax, az) in HILLS:
            fh = D.hill_frames(hx, hz, hr, ax, az, V.top(), V, rng)
            D.loft(V, J, f"loft a hill at ({hx}, {hz})", fh)
            marks.append((fh, D.COLOURS[3]))
    return V, J, base_h, marks


def main():
    D.OUT = OUT
    say("== the three mountains seated again; the east edge read as a band of 20, the mountains' quarter for creases")
    for tag, base, fades, hills, why in (
            ("flat-base", "flat", False, False, "the first design's base: the edge one height, each frame one rate"),
            ("hilly", "hilly", False, False, "the hillier base: the edge's height wanders, two swells and a hollow"),
            ("faded", "hilly", True, True, "the hillier base, a fade round each mountain, three small hills")):
        V, J, base_h, marks = build(tag, base, fades, hills)
        h = V.top()
        D.read(V, J, f"design2-{tag}", why)
        eb = EB.edge_band(h, "x1")
        say("   east edge band: " + EB.fmt(eb))
        sub = (slice(-24 - V.x0, None), slice(None))
        road_m = RD.road_cols(V)
        keep = ~road_m.copy()
        keep[-3:, :] = False; keep[:, :3] = False; keep[:, -3:] = False      # the board's own border is not a crease
        lines, brk = RD.creases(h[sub], keep[sub])
        tot = sum(l[4] for l in lines)
        say(f"   straight creases of 15+ east of x -24, the border's 3 blocks left out: {len(lines)}, {tot:.0f} blocks "
            f"({tot / max(keep[sub].sum(), 1) * 1000:.1f} per 1000 columns); longest " +
            ", ".join(f"({a - 24},{b})->({c - 24},{d}) {L:.0f}" for a, b, c, d, L in sorted(lines, key=lambda l: -l[4])[:3]))
        ed = edges_one(h, "x1")
        say(f"   the east edge: falls to it {ed['fall']:+.0f}, hillside within 10 {ed['steep']:.0f}%, "
            f"a cut-off peak on {ed['cut']:.0f}% of its rows")
        D.pictures(V, f"2-{tag}", marks, corner="se")
        NB.studio_iso(V.a, os.path.join(C.RENDERS, f"design2-{tag}-ne.png"), x0=V.x0, z0=V.z0, box=(-30, 46, 0, 159),
                      corner="ne", scale=4, title=f"design 2, {tag}, from the north-east (the east edge in front)")
    with open(os.path.join(C.RENDERS, "design2-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


def edges_one(h, side, band=10):
    """`night_am_tin.edges` for one edge of h [x, z]."""
    a = h if side == "x1" else h[::-1]
    a = a.astype(float)
    nx, nz = a.shape
    gx, gz = np.gradient(ndi.gaussian_filter(a, 1.0))
    sl = np.hypot(gx, gz)
    falls = [a[nx - 4, k] - a[nx - 16, k] for k in range(nz)]
    cut = [a[nx - 1, k] >= a[nx - 1 - band:nx - 1, k].max() for k in range(nz)]
    return dict(fall=float(np.median(falls)), steep=float(np.mean(sl[-band:] > 0.25) * 100), cut=float(np.mean(cut) * 100))


if __name__ == "__main__":
    main()
