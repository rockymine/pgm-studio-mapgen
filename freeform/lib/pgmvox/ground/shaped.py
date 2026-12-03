"""Shaped ground as loft frames: flat areas of any outline, stepped cliffs, rings and designed walls.

    pieces = shaped.pieces(spec, rng)      # a spec (below) as the lofts that lay it: [{name, chains, ...}, ...]
    chains = shaped.frames_across(outline, height_at, rng)  # frames across a polygon, as lofts
    cells = shaped.face_cells(frames)      # the columns a face's loft covers, for a mask of designed faces

**A piece is one loft or a few, laid in one step, and nothing in this module touches blocks.** Each piece is a dict:
`name`; `chains`, a list of frame lists, each frame a list of (x, y, z) clicks in world blocks, each chain lofted
on its own; `fill` (False keeps a ring's middle open); `designed` (True for a face the board means to be steep: a
cliff's riser, a wall's face, a ring's riser); and `keep`, the outline a loft may not spill past, or None.

**A stepwise board lays pieces as flat areas, and any other lofting board can loft the chains itself.** A stepwise
board lays pieces as flat areas (`pgmvox.ground.stepwise.flats.lay_flat`); any other lofting board can
hand the chains to `ground.arceon.loft`.

**A spec is plain data, one entry of a board's `flats`, and its `kind` says which shape it is.**

    {"name": "plateau", "outline": [[x, z], ...], "base": y, "tilt": {...}}                     # a flat
    {"kind": "cliff", "name": "mesa", "line": [[x, z], ...], "base": y, "rises": [4, 3, 2], "ledges": 1.6}
    {"kind": "rings", "name": "butte", "way": "butte", "centre": [x, z], "radius": r, "base": y, "rises": [...]}
    {"kind": "wall", "name": "scarp", "line": [[x, z], ...], "low": y, "high": y + 20, "run": 3}

A spec with neither `kind` nor `outline` is a fabric of written frames and is not this module's: `pieces` returns
it as it came, so a board's old flats are laid exactly as before.

**A flat's frames are cut across its long axis, so a long terrace is lofted along its length.** The long axis is
the outline's principal axis. Stations along it are 3 to 5 blocks apart, drawn from the rng, so no two flats
share a fabric. Each station's chord across the outline gets clicks about every 4 blocks, their spacing jittered
and their ends pulled in by up to half a block, so the rim is uneven.

**A chord the outline cuts in two starts new lofts.** A chord that crosses the outline twice (a U,
a crescent's horns) starts a chain of its own, and chains are lofted apart, so no loft bridges a notch.

**A tilt is a plane through the outline.** `{"toward": [dx, dz], "fall": f}` falls f blocks a block toward
(dx, dz) from `base` at the outline's centroid, or at `from: [x, z]`. `{"corners": [[x, z, y], ...]}` is the
least-squares plane through three or more heights.

**A cliff's risers are 0.3 deep by default, which is what made steps crisp in the DTM study's explorations.** The
cliff rises on the left of its foot line as the line is walked (`side: "right"` turns it). It is a foot strip
`foot` wide at `base`, then for each rise a riser `riser` deep and a ledge (`ledges`, one width or one per rise; the
last is the top's rim, widened by `top`).

**A cliff's ends are lowered so it rounds off instead of ending.** Every row's two end clicks stand lower by `ends` (one per rise), so the
cliff rounds off into the slopes beside it instead of ending. With `riser: 0.35` it is the dry map's `stepped()`.

**Rings are a butte stepped up inward or a pit stepped up outward.** `way: "butte"` starts at the foot ring
`radius` (or the `outline`) at `base` and steps inward: a riser, a ledge, ..., and a flat top inside the last
riser. `way: "pit"` starts at the floor ring at `base`, lays the floor as a flat, and steps outward, a ledge after
every riser, the last one the rim. `low: [angle, half, share]` lowers an arc of every ring to a share of its rise:
the side the butte is climbed from, or the pit walked into.

**The rings are the dry map's helpers but for the top and floor.** The rings are the dry map's `butte_rings()` and
`pit_rings()`; their top and floor are flats over the innermost ring's outline.

**A wall joins two levels about 20 apart with one steep lofted face.** Its foot line is walked with the high side
on the left. The face is `rows` frames across a horizontal `run` (2 to 4 blocks for 20 of rise is steep and still
lofts), rising from `low` to `high` along a profile `bend` (0 straight, over 0 a rounded top, under 0 a hollowed
foot). A `foot` strip at `low` and a `lip` at `high` frame it.

**A wall's ends come down into the slopes, and its line wanders.** Over `taper` blocks at each end the whole section
comes down to `end` of its rise, so the wall runs out into the slopes. The foot line wanders up to `wander` blocks,
smoothly, so no two walls are alike.
"""
from __future__ import annotations

import math

import numpy as np

KINDS = ("cliff", "rings", "wall")


# ---- lines and polygons -------------------------------------------------------------------------------------------
def resample(pts, step=2.5):
    """An open polyline resampled at an even step by length, its first and last points kept."""
    p = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(2, int(round(s[-1] / step)) + 1)
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])


def normals(pts):
    """Unit left normals of an open polyline at its vertices (walking along it, the left hand)."""
    p = np.asarray(pts, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return np.column_stack([-d[:, 1], d[:, 0]])


def area(poly):
    """The polygon's signed area: positive when its corners run counter-clockwise in (x, z)."""
    p = np.asarray(poly, float)
    x, z = p[:, 0], p[:, 1]
    return 0.5 * float(np.dot(x, np.roll(z, -1)) - np.dot(z, np.roll(x, -1)))


def centroid(poly):
    p = np.asarray(poly, float)
    x, z = p[:, 0], p[:, 1]
    cr = x * np.roll(z, -1) - np.roll(x, -1) * z
    a = cr.sum() / 2
    if abs(a) < 1e-9:
        return float(x.mean()), float(z.mean())
    return float(((x + np.roll(x, -1)) * cr).sum() / (6 * a)), float(((z + np.roll(z, -1)) * cr).sum() / (6 * a))


def boundary(poly, step=1.0):
    """The closed polygon's boundary resampled at about `step`, without repeating the first point."""
    p = np.asarray(poly, float)
    q = np.vstack([p, p[:1]])
    seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(8, int(round(s[-1] / step)))
    t = np.linspace(0, s[-1], n, endpoint=False)
    return np.column_stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])])


def axes(poly):
    """The outline's centroid and its principal axes: (c, long, across), unit vectors in (x, z)."""
    b = boundary(poly, 0.5)
    c = np.array(centroid(poly))
    w, v = np.linalg.eigh(np.cov((b - c).T))
    a = v[:, int(np.argmax(w))]
    if a[0] < 0 or (abs(a[0]) < 1e-9 and a[1] < 0):
        a = -a
    return c, a, np.array([-a[1], a[0]])


def offset(poly, d, step=1.5):
    """The closed polygon moved `d` blocks out (in, for d < 0) along its smoothed normals: a ring's outline. Good
    for convex and gently bent outlines; a deep inward offset of a concave one folds over itself."""
    b = boundary(poly, step)
    t = np.roll(b, -1, axis=0) - np.roll(b, 1, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12
    out = np.column_stack([t[:, 1], -t[:, 0]])             # the right normal: outward when counter-clockwise
    if area(poly) < 0:
        out = -out
    return b + out * d


def _chord(poly, c, a, b, s):
    """The intervals [t0, t1] along `b` where the line c + a s + b t lies inside the polygon (even-odd)."""
    p = np.asarray(poly, float)
    q = np.roll(p, -1, axis=0)
    o = c + a * s
    ts = []
    for (x1, z1), (x2, z2) in zip(p, q):
        e = np.array([x2 - x1, z2 - z1])
        m = np.array([[b[0], -e[0]], [b[1], -e[1]]])
        if abs(np.linalg.det(m)) < 1e-12:
            continue
        t, u = np.linalg.solve(m, np.array([x1 - o[0], z1 - o[1]]))
        if 0 <= u < 1:
            ts.append(t)
    ts = sorted(ts)
    return [(ts[j], ts[j + 1]) for j in range(0, len(ts) - 1, 2) if ts[j + 1] - ts[j] > 0.5]


# ---- heights ------------------------------------------------------------------------------------------------------
def plane(base, tilt=None, at=(0.0, 0.0)):
    """The height at (x, z) of a flat at `base` with a `tilt` (see the module's doc), `at` the centroid."""
    if not tilt:
        return lambda x, z: float(base)
    if "corners" in tilt:
        P = np.asarray(tilt["corners"], float)
        A_ = np.column_stack([P[:, 0], P[:, 1], np.ones(len(P))])
        gx, gz, k = np.linalg.lstsq(A_, P[:, 2], rcond=None)[0]
        return lambda x, z: float(gx * x + gz * z + k)
    dx, dz = tilt["toward"]
    L = math.hypot(dx, dz)
    dx, dz = dx / L, dz / L
    f = float(tilt["fall"])
    x0, z0 = tilt.get("from", at)
    return lambda x, z: float(base - f * ((x - x0) * dx + (z - z0) * dz))


# ---- frames -------------------------------------------------------------------------------------------------------
def frames_across(poly, height_at, rng, spacing=(3.0, 5.0), clicks=4.0, inset=0.5):
    """Loft frames across a polygon: chords square to its long axis at stations `spacing` apart (drawn), clicks
    about every `clicks` blocks along each, jittered, ends pulled in by up to `inset`; the heights from
    `height_at(x, z)`. Returns chains of frames, each lofted on its own (a chord cut in two starts new chains)."""
    c, a, b = axes(poly)
    rel = boundary(poly, 0.5) - c
    s0, s1 = float((rel @ a).min()), float((rel @ a).max())
    st, s = [], s0 + rng.uniform(0.3, 0.8)
    while s < s1 - 0.3:
        st.append(s)
        s += rng.uniform(*spacing)
    if not st or s1 - 0.3 - st[-1] > 1.0:
        st.append(s1 - rng.uniform(0.3, 0.8))
    chains, live = [], []                                    # live: (chain index, its last interval)
    for s in st:
        ivs = _chord(poly, c, a, b, s)
        frames = []
        for t0, t1 in ivs:
            e0, e1 = rng.uniform(0.1, inset), rng.uniform(0.1, inset)
            lo, hi = t0 + e0, t1 - e1
            n = max(2, int(math.ceil((hi - lo) / clicks)) + 1)
            ts = np.linspace(lo, hi, n)
            if n > 2:
                gap = (hi - lo) / (n - 1)
                ts[1:-1] += rng.uniform(-0.3, 0.3, n - 2) * gap
            fr = []
            for t in ts:
                x, z = c + a * s + b * t
                fr.append((float(x), height_at(x, z), float(z)))
            frames.append(((t0, t1), fr))
        nxt = []
        for (t0, t1), fr in frames:
            hits = [j for j, (ci, (u0, u1)) in enumerate(live) if u0 < t1 and t0 < u1]
            back = [k for k, ((v0, v1), _f) in enumerate(frames) if hits and any(
                live[j][1][0] < v1 and v0 < live[j][1][1] for j in hits)]
            if len(hits) == 1 and len(back) == 1 and len(ivs) == len(live):
                ci = live[hits[0]][0]
                chains[ci].append(fr)
            else:
                chains.append([fr])
                ci = len(chains) - 1
            nxt.append((ci, (t0, t1)))
        live = nxt
    return [ch for ch in chains if len(ch) >= 2] or [ch * 2 for ch in chains[:1]]


def flat(spec, rng):
    """A flat over an outline: one piece, its frames across the outline at its plane's heights."""
    poly = [tuple(p) for p in spec["outline"]]
    h = plane(spec["base"], spec.get("tilt"), centroid(poly))
    sp = tuple(spec.get("spacing", (3.0, 5.0)))
    chains = frames_across(poly, h, rng, spacing=sp, clicks=spec.get("clicks", 4.0))
    return [dict(name=spec["name"], chains=chains, fill=spec.get("fill", True), designed=False, keep=poly)]


def cliff(spec, rng=None):
    """A stepped cliff along a foot line (see the module's doc): its foot, risers and ledges as pieces."""
    name, base = spec["name"], spec["base"]
    rises = list(spec.get("rises", (4, 3, 2)))
    led = spec.get("ledges", 1.6)
    ledges = list(led) if isinstance(led, (list, tuple)) else [led] * len(rises)
    ends = spec.get("ends", (1, 2, 2))
    ends = list(ends) if isinstance(ends, (list, tuple)) else [ends] * len(rises)
    ends += [ends[-1]] * (len(rises) - len(ends))
    riser, foot, top = spec.get("riser", 0.3), spec.get("foot", 1.2), spec.get("top", 0.0)
    p = resample(spec["line"], spec.get("step", 2.5))
    n = normals(p) * (-1 if spec.get("side", "left") == "right" else 1)

    def row(off, dh, de):
        q = p + n * off
        out = [[round(float(x), 2), base + dh, round(float(z), 2)] for x, z in q]
        out[0][1], out[-1][1] = base + de, base + de
        return [tuple(c) for c in out]

    def piece(nm, frames, designed):
        return dict(name=nm, chains=[frames], fill=True, designed=designed, keep=None)
    out = [piece(f"{name} foot", [row(-foot, 0, 0), row(0.0, 0, 0)], False)]
    u, h, he = 0.0, 0, 0
    for j, r in enumerate(rises):
        hn, hen = h + r, he + max(r - ends[j], 1)
        out.append(piece(f"{name} riser {j + 1}", [row(u, h, he), row(u + riser, hn, hen)], True))
        u += riser
        w = ledges[j] + (top if j == len(rises) - 1 else 0.0)
        out.append(piece(f"{name} ledge {j + 1}", [row(u, hn, hen), row(u + w, hn, hen)], False))
        u += w
        h, he = hn, hen
    return out


def _low_at(deg, dh, low):
    if low is None:
        return dh
    a, half, by = low
    return dh * by if abs((deg - a + 180) % 360 - 180) < half else dh


def _ellipse(cx, cz, rx, rz, turn, dh, base, n=20, low=None):
    a0 = math.radians(turn)
    out = []
    for k in range(n + 1):
        t = 2 * math.pi * k / n
        u, v = rx * math.cos(t), rz * math.sin(t)
        x = cx + u * math.cos(a0) - v * math.sin(a0)
        z = cz + u * math.sin(a0) + v * math.cos(a0)
        out.append((round(x, 2), base + round(_low_at(math.degrees(t), dh, low)), round(z, 2)))
    return out


def _outline_ring(poly, d, dh, base, low=None):
    c = centroid(poly)
    q = offset(poly, d)
    out = []
    for x, z in np.vstack([q, q[:1]]):
        deg = math.degrees(math.atan2(z - c[1], x - c[0]))
        out.append((round(float(x), 2), base + round(_low_at(deg, dh, low)), round(float(z), 2)))
    return out


def rings(spec, rng):
    """A stepped butte or pit as rings (see the module's doc): each riser and ledge a piece, the top or floor a
    flat over the innermost ring's outline."""
    name, base, way = spec["name"], spec["base"], spec.get("way", "butte")
    rises = list(spec.get("rises", (4, 3, 2)))
    led = spec.get("ledges", 1.5 if way == "butte" else 2.5)
    ledges = list(led) if isinstance(led, (list, tuple)) else [led] * len(rises)
    riser, low, n = spec.get("riser", 0.3), spec.get("low"), spec.get("n", 20)
    sign = -1 if way == "butte" else 1                       # a butte's rings go in, a pit's out
    if "outline" in spec:
        poly = [tuple(p) for p in spec["outline"]]

        def ring(r, dh):
            return _outline_ring(poly, sign * r, dh, base, low)

        def inner(r):
            return [(float(x), float(z)) for x, z in offset(poly, sign * r, 2.0)]
    else:
        cx, cz = spec["centre"]
        rad = spec["radius"]
        rx, rz = (rad, rad) if isinstance(rad, (int, float)) else rad
        turn = spec.get("turn", 0)

        def ring(r, dh):
            return _ellipse(cx, cz, rx + sign * r, rz + sign * r, turn, dh, base, n, low)

        def inner(r):
            return [(x, z) for x, _y, z in _ellipse(cx, cz, rx + sign * r, rz + sign * r, turn, 0, 0, 24)[:-1]]

    def piece(nm, frames, designed):
        return dict(name=nm, chains=[frames], fill=False, designed=designed, keep=None)
    out, r, h = [], 0.0, 0
    if way == "pit":
        out += flat(dict(name=f"{name} floor", outline=inner(0.0), base=base), rng)
    for j, rise in enumerate(rises):
        out.append(piece(f"{name} riser {j + 1}", [ring(r, h), ring(r + riser, h + rise)], True))
        r += riser
        h += rise
        if way == "pit" or j < len(rises) - 1:
            out.append(piece(f"{name} ledge {j + 1}", [ring(r, h), ring(r + ledges[j], h)], False))
            r += ledges[j]
    if way == "butte":
        out += flat(dict(name=f"{name} top", outline=inner(r), base=base + h), rng)
    return out


def wall(spec, rng):
    """A designed wall of about 20 blocks (see the module's doc): its foot, its face and its lip as pieces."""
    name, lo, hi = spec["name"], float(spec["low"]), float(spec["high"])
    run, rows, bend = float(spec.get("run", 3.0)), int(spec.get("rows", 5)), float(spec.get("bend", 0.0))
    taper, end = float(spec.get("taper", 6.0)), float(spec.get("end", 0.3))
    foot, lip, wander = float(spec.get("foot", 1.5)), float(spec.get("lip", 1.5)), float(spec.get("wander", 0.6))
    p = resample(spec["line"], spec.get("step", 2.0))
    n = normals(p) * (-1 if spec.get("side", "left") == "right" else 1)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    L = s[-1]
    ph = rng.uniform(0, 2 * math.pi, 2)
    wl = rng.uniform(0.6, 1.4, 2)
    sway = wander * (0.6 * np.sin(s / (9.0 * wl[0]) + ph[0]) + 0.4 * np.sin(s / (4.0 * wl[1]) + ph[1]))
    p = p + n * sway[:, None]
    runs = run * (1 + 0.2 * np.sin(s / (7.0 * wl[1]) + ph[0] + 1.3))   # the face steeper and gentler along it
    e = np.minimum(s, L - s)
    k = np.clip(e / max(taper, 1e-9), 0, 1)
    share = end + (1 - end) * k * k * (3 - 2 * k)            # smoothstep: the section comes down at each end
    rise = hi - lo

    def prof(t):
        return t ** math.exp(-bend) if bend else t

    def row(off, frac):
        q = p + n * off[:, None] if np.ndim(off) else p + n * off
        return [(round(float(x), 2), round(lo + rise * frac * sh, 2), round(float(z), 2))
                for (x, z), sh in zip(q, share)]
    ts = np.linspace(0, 1, rows)
    face = [row(runs * t, prof(t)) for t in ts]
    return [dict(name=f"{name} foot", chains=[[row(-foot, 0.0), row(0.0, 0.0)]], fill=True, designed=False,
                 keep=None),
            dict(name=f"{name} face", chains=[face], fill=True, designed=True, keep=None),
            dict(name=f"{name} lip", chains=[[row(runs, 1.0), row(runs + lip, 1.0)]], fill=True, designed=False,
                 keep=None)]


def pieces(spec, rng):
    """A board's flat entry as the pieces that lay it; an entry of written frames is returned as it came, in a
    list."""
    kind = spec.get("kind")
    if kind == "cliff":
        return cliff(spec, rng)
    if kind == "rings":
        return rings(spec, rng)
    if kind == "wall":
        return wall(spec, rng)
    if kind not in (None, "flat"):
        raise ValueError(f"flat {spec.get('name')}: unknown kind {kind!r}; known: flat, {', '.join(KINDS)}")
    if "outline" in spec:
        return flat(spec, rng)
    return [spec]


def face_cells(frames, per=3.0):
    """The columns (x, z) a loft through these frames covers, read from the frames alone: each frame resampled to
    one count and the strip between neighbouring frames sampled `per` times a block. A block's column is the
    loft's: floor(coordinate + 0.5)."""
    fr = [np.asarray(f, float) for f in frames]
    M = max(len(f) for f in fr)
    rs = []
    for f in fr:
        if len(f) == M:
            rs.append(f)
            continue
        seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f[:, [0, 2]], axis=0), axis=1))])
        t = np.linspace(0, seg[-1], M)
        rs.append(np.column_stack([np.interp(t, seg, f[:, 0]), np.interp(t, seg, f[:, 1]),
                                   np.interp(t, seg, f[:, 2])]))
    out = set()
    for f, g in zip(rs, rs[1:]):
        for j in range(M - 1 if M > 1 else 1):
            quad = [f[j], f[min(j + 1, M - 1)], g[min(j + 1, M - 1)], g[j]]
            span = max(np.linalg.norm(quad[0][[0, 2]] - quad[1][[0, 2]]),
                       np.linalg.norm(quad[0][[0, 2]] - quad[3][[0, 2]]), 0.5)
            m = int(math.ceil(span * per)) + 1
            for u in np.linspace(0, 1, m):
                a = quad[0] + (quad[1] - quad[0]) * u
                b = quad[3] + (quad[2] - quad[3]) * u
                for v in np.linspace(0, 1, m):
                    x, _y, z = a + (b - a) * v
                    out.add((math.floor(x + 0.5), math.floor(z + 0.5)))
    return out
