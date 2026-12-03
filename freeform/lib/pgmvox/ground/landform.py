"""Landforms: operations that shape a heightfield the way the boards shaped theirs by hand.

    X, Z = w.grid()                                   # world x, z of every column
    H = 40 + 12 * noise.fbm(X.shape, 40, 4, seed=3)   # any ground
    H, river = watercourse(H, X, Z, [(-90, -20), (-30, 0), (40, 10), (90, 40)], width=6, depth=2)
    H = canyon(H, X, Z, [(-60, 60), (60, 70)], width=24, depth=14, ledges=3)
    H = butte(H, X, Z, (30, -40), r=10, top=72)
    H, road = grade(H, X, Z, [(-80, 50), (0, 30), (80, 60)], width=5, max_grade=0.2)
    H, sea = coast(H, X, Z, sea=30, outline=[...])
    H = profile(H, d, floor=41, steps=[Step(26, 34, 57), Step(46, 63, 74)], jag=jag)   # a canyon's cross-section
    H = gullies(H, *noise.warp(X, Z, seed=5), (0, 0), 30, 6, 70, 135, seed=8)   # grooves down a cone's flank
    H = lumps(H, X, Z, 26, (-50, -45, 50, 45), (3, 8), (3, 8), seed=13, mask=ring)  # fallen blocks in a ring

Every function takes the heights H (floats or ints, the y of each column's top) over the world's X and Z and returns
new heights, and where a landform holds water, a description of it. Nothing here is a recipe: the numbers that give
a board its look are the board's, passed in. Each function only cuts or only lifts unless it says otherwise, so they
compose in any order without one undoing another, and the board decides the order.
"""
from dataclasses import dataclass

import numpy as np
from scipy import ndimage

from pgmvox.geom import noise
from pgmvox.geom.noise import smoothstep
from pgmvox.geom.shapes import distance_in, ellipse_distance, nearest_on, polyline, signed_distance


MODES = ("set", "lift", "cut")


def _apply(H, shaped, mode):
    """What an op that shapes ground does to it: replaces it (`set`), only raises it (`lift`), only lowers it (`cut`)."""
    assert mode in MODES, mode
    if mode == "lift":
        return np.maximum(H, shaped)
    if mode == "cut":
        return np.minimum(H, shaped)
    return shaped


def smooth_min(a, b, k):
    """The lower of a and b, the seam between them rounded over k blocks: a crater meeting the hill it is cut into
    takes a rounded rim instead of a crease. k = 0 is the plain minimum; where a and b lie k or more apart it is
    the plain minimum too, and where they meet it lies k / 4 under both."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smooth_max(a, b, k):
    """The higher of a and b, the seam rounded over k blocks: a hill stated on its own base grows out of the ground
    with a foot instead of standing on it. The mirror of `smooth_min`. Where one of the two is defined only inside
    an area, give it a value k or more below the other at the area's edge, or the seam's k / 4 shows there as a step."""
    return -smooth_min(-np.asarray(a, float), -np.asarray(b, float), k)


def join(rises, p=0, cut=False):
    """Several rises over the same ground (each a form's height over it, 0 off the form) as one: `p` = 0 is the
    plain maximum, and a lower p fills the saddle where two overlap, so the hills of one layer melt into a ridge.
    Where none rises nothing changes. With `cut` the rises are depths, given negative, and join the same way."""
    if not rises:
        raise ValueError("join takes at least one rise")
    sign = -1.0 if cut else 1.0
    mags = [np.maximum(sign * np.asarray(r, float), 0) for r in rises]
    out = np.maximum.reduce(mags) if p <= 0 else sum(m ** p for m in mags) ** (1.0 / p)
    return sign * out


def soften(H, shaped, e, band=1 / 3):
    """A form's change to the ground eased to nothing over the outer `band` of its area: `e` is the form's distance
    field, 0 inside and 1 on its rim (a shapes.ellipse_distance, or a polygon's 1 - depth / deepest), and inside
    1 - band the change holds in full. A hill gets a foot that runs out flat and a crater a rounded lip, whatever
    the form."""
    H = np.asarray(H, float)
    return H + (np.asarray(shaped, float) - H) * smoothstep(1.0, 1.0 - band, np.asarray(e, float))


@dataclass
class Step:
    """One cliff of a cross-section and the ground past it: from `start` to `end` blocks out the ground eases
    (smoothstep) from the level before it to `top`, and from `end` on it is `ground`, `top` where none is given.
    `top` is the cliff's nominal height; `ground` (a field, or "ground" for the ground the cross-section is laid
    on) is what the flat past it is, noise and all."""
    start: object
    end: object
    top: object
    ground: object = None


@dataclass
class Water:
    """Where a landform holds water: the cells and the surface y over each (the top water block)."""
    mask: np.ndarray
    surface: np.ndarray
    falls: list = None                    # [(x, z, drop)] where a watercourse steps down


def _sample(H, X, Z, pts, step=1.0):
    """The ground along a path: arc lengths s and the height of the column nearest each sample."""
    x0, z0 = X[0, 0], Z[0, 0]
    segs = list(zip(pts, pts[1:]))
    L = [float(np.hypot(b[0] - a[0], b[1] - a[1])) for a, b in segs]
    s_all, g_all, xz = [], [], []
    acc = 0.0
    for (a, b), l in zip(segs, L):
        n = max(1, int(l / step))
        for t in np.arange(n) / n:
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            i = int(np.clip(round(x - x0), 0, H.shape[0] - 1))
            k = int(np.clip(round(z - z0), 0, H.shape[1] - 1))
            s_all.append(acc + t * l)
            g_all.append(float(H[i, k]))
            xz.append((x, z))
        acc += l
    i = int(np.clip(round(pts[-1][0] - x0), 0, H.shape[0] - 1))
    k = int(np.clip(round(pts[-1][1] - z0), 0, H.shape[1] - 1))
    s_all.append(acc); g_all.append(float(H[i, k])); xz.append(pts[-1])
    return np.array(s_all), np.array(g_all), xz


def _downhill(level):
    """A profile that never rises downstream: the running minimum."""
    return np.minimum.accumulate(level)


def watercourse(H, X, Z, pts, width=6, depth=2, water=1, bank=4, fall_min=2, reach_min=10, lowest=None, into=None):
    """A river along a path, flowing from its first point to its last: a bed that never climbs, held level in
    reaches and stepping down in falls where the ground drops `fall_min` or more, and only once a reach has run
    `reach_min` blocks. The channel is `width` wide with its floor `depth` under the ground it follows, banks easing
    back to the ground over `bank` blocks from the water's surface, and `water` blocks of water in it. `lowest` holds
    the bed no lower than that: a river running into a sea or a lake takes lowest = its surface - water, so its last
    reach arrives at that level. It only cuts, except the ring of cells beside the water, which is raised to the
    surface where the ground there is lower, so no water stands over its bank. `into` is the Water it runs into (a
    lake, a sea), whose cells get no bank. Returns (H, Water)."""
    H = np.asarray(H, float)
    s, g, xz = _sample(H, X, Z, pts)
    want = _downhill(g - depth)
    if lowest is not None:
        want = np.maximum(want, lowest)
    bed = np.empty_like(want)
    level, since, falls = want[0], 0.0, []
    for j in range(len(want)):
        if j and want[j] <= level - fall_min and since >= reach_min:
            falls.append((xz[j][0], xz[j][1], float(level - want[j])))
            level, since = want[j], 0.0
        bed[j] = level
        since += (s[j] - s[j - 1]) if j else 0.0
    bed = np.floor(bed)
    d, along = polyline(X, Z, pts)
    b = np.floor(np.interp(along, s, bed))
    half = width / 2
    surf = b + water
    mask = d <= half
    t = smoothstep(half, half + bank, d)
    cut = np.where(mask, b, surf + t * (H - surf))                  # banks rise from the water's surface
    Hn = np.where(d <= half + bank, np.minimum(H, cut), H)
    held = ndimage.maximum_filter(np.where(mask, surf, -np.inf), size=3)
    lip = ~mask & np.isfinite(held)                                 # every cell beside water is at least as high
    if into is not None:
        lip &= ~into.mask
    Hn = np.where(lip, np.maximum(Hn, held), Hn)                    # as the highest water next to it
    return Hn, Water(mask, np.where(mask, surf, -1), falls)


def lake(H, X, Z, centre, r, level, depth=3, shore=3, rz=None, jag=0.2, seed=0):
    """A lake: an outline r across (rz the other way) about centre, broken by `jag`, holding water to `level`. Its
    bed lies `depth` under the level in the middle and rises to a block under it at the edge; the ground within
    `shore` blocks outside is held at the level or above, rising back to the ground, so no water stands against air.
    Returns (H, Water)."""
    H = np.asarray(H, float)
    cx, cz = centre
    rz = r if rz is None else rz
    e = np.hypot((X - cx) / r, (Z - cz) / rz) * (1 + jag * noise.fbm(X.shape, 6, 3, seed=seed))
    mask = e <= 1
    bed = np.floor(level - 1 - (depth - 1) * np.clip(1 - e, 0, 1) ** 0.6)
    Hn = np.where(mask, np.minimum(H, bed), H)
    d = distance_in(~mask, "euclid")
    t = smoothstep(0, shore, d)
    rim = ~mask & (d <= shore)
    Hn = np.where(rim, np.maximum(H, level) * (1 - t) + H * t, Hn)   # the shore eases from the level to the ground
    Hn = np.where(rim & (d <= 1.5), np.maximum(Hn, level), Hn)      # and the cells beside the water hold it
    return Hn, Water(mask, np.where(mask, float(level), -1), [])


def hollow(H, at, level, reach=None):
    """The closed hollow below `level` that holds the column `at` (grid indices, rounded to the nearest column), as
    a mask, or None where water there would spill: the hollow runs off the grid, into void (a column under 0), or
    further than `reach` from `at`. Read on the whole board, a hollow across a seam is closed or not as it is in the
    world, not as one half sees it."""
    H = np.asarray(H)
    lab, _n = ndimage.label(H < level)
    i0, k0 = at
    sid = lab[int(np.floor(i0 + 0.5)), int(np.floor(k0 + 0.5))]
    if sid == 0:
        return None
    m = lab == sid
    if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any() or (m & (H < 0)).any():
        return None
    if reach is not None:
        X, Z = np.meshgrid(np.arange(H.shape[0]), np.arange(H.shape[1]), indexing="ij")
        if (m & (np.hypot(X - i0, Z - k0) > reach)).any():
            return None
    return m


def hold(H, *waters):
    """Raise every dry cell beside water to that water's surface, so nothing laid after a river or a lake (a road
    graded down to a bridge, a path) leaves water standing over its bank. Call it last, with every Water."""
    H = np.asarray(H, float)
    wet = np.zeros(H.shape, bool)
    level = np.full(H.shape, -np.inf)
    for wat in waters:
        wet |= wat.mask
        level = np.maximum(level, np.where(wat.mask, wat.surface, -np.inf))
    near = ndimage.maximum_filter(level, size=3)
    return np.where(~wet & np.isfinite(near), np.maximum(H, near), H)


def canyon(H, X, Z, pts, width=20, depth=12, floor=0.35, wall=2.5, ledges=0, downhill=False, lowest=None):
    """A canyon along a path: a floor `floor` of the width across and `depth` under the ground it follows (with
    downhill, never climbing along the path, which cuts deeper wherever the ground rises again), walls rising to the rim as (distance across) ** `wall` (higher is steeper and
    more cliff-like), cut in steps of `ledges` blocks if given, its floor no lower than `lowest`. A wash is the same
    with a wide floor, a small depth and a wall of 1. Only cuts."""
    H = np.asarray(H, float)
    s, g, _ = _sample(H, X, Z, pts)
    lvl = g - depth
    if downhill:
        lvl = _downhill(lvl)
    if lowest is not None:
        lvl = np.maximum(lvl, lowest)
    d, along = polyline(X, Z, pts)
    f = np.interp(along, s, lvl)
    half, flat = width / 2, floor * width / 2
    u = np.clip((d - flat) / max(half - flat, 1e-6), 0, 1)
    target = f + (H - f) * u ** wall
    if ledges:
        target = np.where(d <= half, f + np.floor((target - f) / ledges) * ledges, target)
    return np.where(d <= half, np.minimum(H, target), H)


def _radial(X, Z, centre, jag=0.0, cell=6, seed=0, stretch=None, angle=0.0):
    """Distance from `centre` in blocks of the x radius: with `stretch` (z radius over x radius) and `angle`
    (degrees from east toward south) an ellipse's, otherwise a circle's; `jag` roughens it."""
    if stretch is None and not angle:
        d = np.hypot(X - centre[0], Z - centre[1])
    else:
        dx, dz = X - centre[0], Z - centre[1]
        if angle:
            a = np.radians(angle)
            dx, dz = dx * np.cos(a) + dz * np.sin(a), -dx * np.sin(a) + dz * np.cos(a)
        d = np.hypot(dx, dz / (stretch or 1.0))
    if jag:
        d = d * (1 + jag * noise.fbm(X.shape, cell, 3, seed=seed))
    return d


def spire(H, X, Z, centre, r, top, taper=1.6, jag=0.15, seed=0, rz=None, angle=0.0):
    """A spire: rising from the ground at radius r to `top` at its centre, its sides falling as
    (1 - d / r) ** (1 / taper), so a higher taper is a needle and a lower one a cone. With `rz` its foot is an
    ellipse, r across x and rz across z, turned `angle` degrees. Only lifts."""
    H = np.asarray(H, float)
    d = _radial(X, Z, centre, jag, 4, seed, None if rz is None else rz / r, angle)
    base = float(H[np.unravel_index(np.argmin(np.hypot(X - centre[0], Z - centre[1])), H.shape)])
    rise = (top - base) * np.clip(1 - d / r, 0, 1) ** (1 / taper)
    return np.where(d < r, np.maximum(H, base + rise), H)              # nothing outside its own radius


def butte(H, X, Z, centre, r, top, cliff=1.5, talus=6, talus_height=0.3, jag=0.12, seed=0, rz=None, angle=0.0):
    """A butte or a mesa: a flat top at `top` out to radius r, a cliff `cliff` blocks wide, and a talus apron
    `talus` blocks wide from `talus_height` of the way up the cliff down to the ground. With `rz` its top is an
    ellipse, r across x and rz across z, turned `angle` degrees. Only lifts."""
    H = np.asarray(H, float)
    d = _radial(X, Z, centre, jag, 8, seed, None if rz is None else rz / r, angle)
    foot = H + (top - H) * talus_height
    shape = np.where(d <= r, top,
                     np.where(d <= r + cliff, foot + (top - foot) * (1 - (d - r) / cliff),
                              foot + (H - foot) * np.clip((d - r - cliff) / max(talus, 1e-6), 0, 1)))
    return np.maximum(H, shape)


def scarp(H, X, Z, pts, height, side=1, cliff=2, talus=5, talus_height=0.3, reach=None):
    """A scarp: the ground on `side` of a path (+1 right walking along it, -1 left) lifted `height`, a cliff
    `cliff` blocks wide on the line and a talus apron below it; `reach` (blocks) lets the lift fade far back from
    the line, so the scarp is a step in the land rather than a wall round the world. Only lifts."""
    H = np.asarray(H, float)
    d, _, sd = polyline(X, Z, pts, side=True)
    on = sd == side
    lift = height * (1.0 if reach is None else np.clip(1 - (d - cliff) / reach, 0, 1))
    up = np.where(on, np.where(d <= cliff, lift * (0.5 + 0.5 * d / cliff), lift), 0.0)
    apron = np.where(~on, lift * talus_height * np.clip(1 - d / max(talus, 1e-6), 0, 1), 0.0)
    return np.maximum(H, H + np.maximum(up, apron))


def terraces(H, mask, step=4, base=None, riser=1.0):
    """Ground cut into terraces `step` blocks apart inside mask: each column held to the terrace under it, so a
    slope becomes a flight of level stages with risers between. riser < 1 keeps some of the slope on each
    terrace instead: 1 is level, 0 the slope as it was. Only cuts."""
    H = np.asarray(H, float)
    b = np.min(H[mask]) if base is None else base
    q = b + np.floor((H - b) / step) * step
    t = q + (H - q) * (1 - riser) if riser < 1 else q
    return np.where(mask, np.minimum(H, t), H)


def stage(H, X, Z, centre, rings, jag=0.0, seed=0):
    """A stepped stage: rings [(radius, y)] from the outside in, each a level disc at y, the next one up inside
    it. Lifts and cuts to the given levels inside the outermost ring."""
    H = np.asarray(H, float)
    d = _radial(X, Z, centre, jag, 8, seed)
    out = H.copy()
    for r, y in sorted(rings, key=lambda ry: -ry[0]):
        out = np.where(d <= r, y, out)
    return out


def grade(H, X, Z, pts, width=5, max_grade=0.25, shoulder=4, water=None, keep=None):
    """A route graded into the ground: the ground along the path smoothed so it climbs or falls no more than
    `max_grade` blocks a block, cut and filled to that level `width` wide, with shoulders easing back to the
    ground over `shoulder` blocks. Over `water` (a mask) the ground is not followed: the level runs on from bank
    to bank, which is a bridge deck's, and the water is neither cut nor filled. Ground in `keep` (roads already
    graded) is left as it is, and the route's ends hold the ground they stand on, so a branch meets the road it
    joins at that road's level; where the grade cannot join the two, the last point's ground wins, which is the
    end a network branch joins by. Cuts and fills. Returns (H, (s, level)), the level along the path by arc length."""
    H = np.asarray(H, float)
    s, g, xz = _sample(H, X, Z, pts)
    if water is not None:
        x0, z0 = X[0, 0], Z[0, 0]
        wet = np.array([bool(water[int(np.clip(round(x - x0), 0, H.shape[0] - 1)),
                                   int(np.clip(round(z - z0), 0, H.shape[1] - 1))]) for x, z in xz])
        if wet.any() and (~wet).any():
            g = np.where(wet, np.interp(s, s[~wet], g[~wet]), g)
    p = g.copy()
    for j in range(1, len(p)):                                   # forward and back: no step steeper than the grade
        dg = max_grade * (s[j] - s[j - 1])
        p[j] = np.clip(p[j], p[j - 1] - dg, p[j - 1] + dg)
    for j in range(len(p) - 2, -1, -1):
        dg = max_grade * (s[j + 1] - s[j])
        p[j] = np.clip(p[j], p[j + 1] - dg, p[j + 1] + dg)
    for end in (0, -1):                                          # the ends hold their ground, eased in
        p = _pin(p, s, end, g[end], max_grade)
    d, along = polyline(X, Z, pts)
    r = np.round(np.interp(along, s, p))
    half = width / 2
    t = smoothstep(half, half + shoulder, d)
    Hn = np.where(d <= half, r, np.where(d <= half + shoulder, r + t * (H - r), H))
    if water is not None:
        Hn = np.where(water, H, Hn)
    if keep is not None:
        Hn = np.where(keep, H, Hn)
    return Hn, (s, p)


def _pin(p, s, end, value, max_grade):
    """The profile held to `value` at one end, the change eased back along it no steeper than the grade."""
    p = p.copy()
    idx = range(len(p)) if end == 0 else range(len(p) - 1, -1, -1)
    origin = s[0] if end == 0 else s[-1]
    for j in idx:
        reach = max_grade * abs(s[j] - origin)
        lo, hi = value - reach, value + reach
        if lo <= p[j] <= hi:
            break
        p[j] = min(max(p[j], lo), hi)
    return p


def coast(H, X, Z, sea, outline=None, shelf=10, depth=6, slope=0.35):
    """Land meeting the sea at an outline (a polygon), or at the world's edge when none is given: inland the
    ground eases down to the sea over `shelf` blocks, so the shore is a beach and not a cliff, and nothing inside
    the outline lies under the sea; seaward the floor falls `slope` blocks a block to `depth` under the surface
    at `sea`. Cuts, and lifts low land inside the outline to a block over the sea. The sea runs on to the world's
    edge, where it meets the void. Returns (H, Water)."""
    H = np.asarray(H, float)
    if outline is not None:
        sd = signed_distance(X, Z, outline)                         # negative inland
    else:
        x0, x1, z0, z1 = X.min(), X.max(), Z.min(), Z.max()
        sd = -np.minimum.reduce([X - x0, x1 - X, Z - z0, z1 - Z]) + shelf / 2
    inland = np.clip(-sd / shelf, 0, 1)
    land = sea + 1 + (H - sea - 1) * smoothstep(0, 1, inland)
    floor = sea - np.minimum(depth, 1 + slope * np.maximum(sd, 0))
    Hn = np.where(sd < 0, np.maximum(np.minimum(H, land), sea + 1), np.minimum(H, floor))
    mask = Hn < sea
    return Hn, Water(mask, np.where(mask, sea, -1))


def blend(Ha, Hb, mask, width=8):
    """One terrain inside mask and another outside, eased together over `width` blocks inside the mask's edge,
    so a built quarter meets the wild ground without a seam."""
    inside = distance_in(mask, "euclid")
    t = np.clip(inside / max(width, 1e-6), 0, 1)
    t = t * t * (3 - 2 * t)
    return np.asarray(Ha, float) * (1 - t) + np.asarray(Hb, float) * t


def profile(H, d, floor, steps, floor_ground=None, jag=0.0, talus=None, mode="set"):
    """A cross-section set by distance from a line: `d` is how far out each column lies (shapes.polyline gives it
    from a path, `x - f(z)` from a straight one). Out to the first step the ground is `floor_ground` (a field; the
    floor's nominal height `floor` where none is given); each `Step` then eases from the nominal level before it to
    its `top` and holds its ground past its end, so floor, lower cliff, bench, upper cliff and plateau are a floor
    and two steps. The first cliff rises out of the floor and never cuts it (or, falling, never lifts it), so a
    talus against its foot stays; `talus` (rise, reach) lifts the floor by up to `rise` over the last `reach`
    blocks before it. `jag` (a number or a field) is added to every start and end, so cliffs are ragged and not
    ruled. A level of "ground" is the ground the cross-section is laid on. `mode` is set, lift or cut."""
    H = np.asarray(H, float)
    level = lambda v: H if isinstance(v, str) and v == "ground" else v          # noqa: E731
    h = np.zeros(np.shape(d)) + (floor if floor_ground is None else level(floor_ground))
    if talus is not None and steps:
        rise, reach = talus
        h = h + rise * smoothstep(steps[0].start - reach, steps[0].start, d)
    before = level(floor)
    for n, step in enumerate(steps):
        top = level(step.top)
        cliff = before + (top - before) * smoothstep(step.start + jag, step.end + jag, d)
        if n == 0:
            cliff = np.where(top >= before, np.maximum(h, cliff), np.minimum(h, cliff))
        h = np.where(d >= step.start + jag, cliff, h)
        h = np.where(d >= step.end + jag, top if step.ground is None else level(step.ground), h)
        before = top
    return _apply(H, h, mode)


def level(H, e, top="median", inner=1.0, outer=1.5, mode="set"):
    """Level ground: `top` (a height, or "median" for the median ground inside) where the distance field `e` is
    under `inner`, eased back to the ground (top * (1 - k) + H * k, k a smoothstep) out to `outer`. `e` is any distance, in
    blocks from a point or a path, or 1 on an ellipse's rim (shapes.ellipse_distance), plus noise for a ragged edge;
    `inner` and `outer` are in its units. `mode` lift only raises the skirt, cut only lowers it; inside it is top."""
    H = np.asarray(H, float)
    if isinstance(top, str) and top == "median":
        top = float(np.median(H[e < inner]))
    k = smoothstep(inner, outer, e)
    skirt = _apply(H, top * (1 - k) + H * k, mode)
    return np.where(e < inner, top, np.where(e < outer, skirt, H))


def mound(H, e, rise, power=1.6, mode="lift"):
    """A heap on the ground: `rise` blocks at the centre of the distance field `e` (0 there, 1 on the rim; a
    shapes.ellipse_distance, noise added for a ragged foot), falling as 1 - e ** power to nothing at the rim. A
    negative rise with mode cut is a hollow."""
    H = np.asarray(H, float)
    return np.where(e < 1, _apply(H, H + rise * (1 - np.clip(e, 0, 1) ** power), mode), H)


def gullies(H, X, Z, centre, count, depth, r0, r1, wander=0.9, sharpness=3.0, seed=0):
    """Gullies down the flanks of a form round `centre`: `count` grooves running outward between r0 and r1 blocks,
    faded in and out at both ends, each up to `depth` deep and its own depth by noise. `wander` bends them (0 runs
    them straight out like spokes); a higher `sharpness` makes each groove narrower against the ground between.
    X and Z may be warped (noise.warp), and the grooves then follow the warped outline. Only cuts."""
    H = np.asarray(H, float)
    X, Z = np.asarray(X, float), np.asarray(Z, float)
    theta = np.arctan2(Z - centre[1], X - centre[0])
    d = np.hypot(X - centre[0], Z - centre[1])
    phi = theta * count / (2 * np.pi)
    if wander:
        phi = phi + wander * noise.fbm(X.shape, 50, 3, seed=seed)
    groove = (1 - np.abs(np.sin(np.pi * phi))) ** sharpness
    each = 0.55 + 0.45 * noise.fbm(X.shape, 25, 2, seed=seed + 1)
    along = smoothstep(r0, r0 + 0.25 * (r1 - r0), d) * smoothstep(r1, r1 - 0.3 * (r1 - r0), d)
    return H - depth * groove * np.maximum(each, 0) * along


def lumps(H, X, Z, n, box, size, rise, seed=0, mask=None, stretch=(0.5, 1.0), angle=None, rough=0.25, power=1.8):
    """Up to n lumps strewn over the ground: fallen blocks, rubble, hummocks. Each is a mound on an ellipse drawn at
    random in `box` (x0, z0, x1, z1), `size` (lo, hi) blocks across its long axis, its short axis a share
    `stretch` (lo, hi) of that, turned at random (or `angle` ± 25 degrees, so a stream of them lines up), its
    foot roughened by `rough`, `rise` (lo, hi) blocks high. A lump whose centre falls outside `mask` is skipped,
    so a box and a mask together say where they may lie. Only lifts."""
    H = np.asarray(H, float)
    X, Z = np.asarray(X, float), np.asarray(Z, float)
    x0, z0 = X[0, 0], Z[0, 0]
    rng = np.random.default_rng(seed)
    for k in range(n):
        x, z = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        i, j = int(np.floor(x - x0)), int(np.floor(z - z0))
        if not (0 <= i < H.shape[0] and 0 <= j < H.shape[1]) or (mask is not None and not mask[i, j]):
            continue
        rx = rng.uniform(*size)
        e = ellipse_distance(X, Z, (x, z), rx, rx * rng.uniform(*stretch),
                             angle=rng.uniform(0, 180) if angle is None else angle + rng.uniform(-25, 25))
        if rough:
            e = e + rough * noise.fbm(X.shape, 4, 2, seed=seed + k)
        H = mound(H, e, rng.uniform(*rise), power=power)
    return H


def crater(H, e, floor, r, flat=0.0, slope=1.0):
    """A bowl cut into the ground out to `r` of the distance field `e` (blocks from its centre): its floor at
    `floor` out to `flat`, then climbing `slope` blocks a block, so at one it is a flight a player walks out of.
    Only cuts."""
    H = np.asarray(H, float)
    return np.where(e <= r, np.minimum(H, floor + slope * np.maximum(0, e - flat)), H)


def ridge(H, coord, foot, reach, crest, rough=0.0, spurs=(), terrace=None):
    """A ridge along a board's back: from its `foot` (a line along the other axis, noise.line) it climbs over
    `reach` blocks toward lower `coord` (X or Z; a negative reach climbs toward higher) to `crest` (a height or a
    field), with `rough` (a field) added in proportion as it climbs. Each spur (d, top, (far, near)) is an arm
    reaching out from it: `top` (a field) where d, the distance from the spur's line, is under `near`, eased to
    the ground by `far`. `terrace` (step, riser, above) cuts the slope into terraces where it has climbed more
    than `above` of the way. Only lifts."""
    H = np.asarray(H, float)
    t = smoothstep(foot, foot - reach, coord)
    lifted = H + (crest - H).clip(0) * t + t * rough
    for d, top, (far, near) in spurs:
        lifted = np.maximum(lifted, H + (top - H).clip(0) * smoothstep(far, near, d))
    if terrace is not None:
        step, riser, above = terrace
        lifted = terraces(lifted, t > above, step=step, riser=riser)
    return np.where(lifted > H, lifted, H)


def spire_sites(box, n, r=(1.6, 3.4), rise=(8, 22), needles=0.7, spacing=2.5, keep_clear=(), seed=0, tries=400):
    """Up to n spire sites (x, z, r, rise, kind) drawn in `box` (x0, z0, x1, z1) from seed: a radius and a rise
    drawn from their ranges, a share `needles` of them needles and the rest hoodoos, no two closer than their radii
    and `spacing`, none within its radius and the margin of a path in `keep_clear` [(path, margin)]."""
    rng = np.random.default_rng(seed)
    x0, z0, x1, z1 = box
    sites = []
    for _ in range(tries):
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        radius = rng.uniform(*r)
        if any(np.hypot(x - a, z - b) < radius + c + spacing for a, b, c, _, _ in sites):
            continue
        if any(nearest_on(path, x, z)[0] < radius + margin for path, margin in keep_clear):
            continue
        sites.append((x, z, radius, rng.uniform(*rise), "needle" if rng.random() < needles else "hoodoo"))
        if len(sites) >= n:
            break
    return sites


def spire_field(H, X, Z, sites, needle=1.3, hoodoo=5.0):
    """Spires standing on the ground at each site (x, z, r, rise, kind): rising `rise` over the ground at the
    site's column as 1 - (d / r) ** p, p `needle` for a pointed one and `hoodoo` for a capped one. Only lifts."""
    H = np.asarray(H, float)
    for x, z, radius, rise, kind in sites:
        d = np.hypot(X - x, Z - z)
        prof = np.clip(1 - (d / radius) ** (needle if kind == "needle" else hoodoo), 0, 1)
        base = H[int(x - X[0, 0]), int(z - Z[0, 0])]
        H = np.where(prof > 0.02, np.maximum(H, base + rise * prof), H)
    return H


# --- the studio's modifiers as changes: what each adds to a column, for a caller that feeds them somewhere ---------
#
#     spec = {"op": "ridge", "line": [[x, z], ...], "half": 12, "rise": [22, 8], "power": 2, "wander": 4}
#     c = change(spec, X, Z)                              # blocks added over each column, 0 off the form
#     c = changes([spec, hill, butte], X, Z, ground=H)    # several: the greater change where they overlap
#     H = apply(H, specs, X, Z, weight=w)                 # a heightfield board takes them directly
#
# The shapes are pgm-studio's (`src/PgmStudio.Geom/Relief/Landforms.cs`, `Modifiers.cs`): a Ridge is
# rise * (1 - across ** power) with its foot wandering in by noise, a Hill rise * (1 - e ** power), a Butte and a
# Spire the forms above. Noise is pgmvox's fbm on the grid's own shape, where the studio reads ValueNoise at the
# drawn point: the shapes match, the grain does not.

def along_share(X, Z, pts):
    """Distance from a polyline, and the share of its length (0 at its first point, 1 at its last) of the nearest
    point on it."""
    P = np.array(pts, float)
    seg = np.diff(P, axis=0)
    L = np.hypot(seg[:, 0], seg[:, 1])
    cum = np.concatenate([[0], np.cumsum(L)])
    best = np.full(np.shape(X), np.inf)
    share = np.zeros(np.shape(X))
    for i, ((ax, az), (sx, sz), l) in enumerate(zip(P[:-1], seg, L)):
        t = np.clip(((X - ax) * sx + (Z - az) * sz) / max(l * l, 1e-9), 0, 1)
        d = np.hypot(X - ax - t * sx, Z - az - t * sz)
        nearer = d < best
        best = np.where(nearer, d, best)
        share = np.where(nearer, (cum[i] + t * l) / cum[-1], share)
    return best, share


def mound_change(e, rise, power=1.6):
    """A Hill's change over the distance field `e` (0 at its middle, 1 on its rim): rise * (1 - e ** power), nothing
    at or past the rim (`Modifiers.MoundChange`). A power under 1 is a peak and over 2 a plateau; a negative rise
    is a hollow."""
    return np.where(e < 1, rise * (1 - np.clip(e, 0, 1) ** power), 0)


def ridge_change(X, Z, line, half, rise, power=2.0, wander=2.0, seed=0, rough=0.0, rough_seed=0, cell=10):
    """A Ridge's change along `line` ([(x, z), ...]): rise * (1 - across ** power), across being the distance from
    the line in half widths `half`, its foot wandering in by up to `wander` blocks by noise (`Landforms.Ridge`,
    whose power is 2). `rise` is a height, or (first, last) eased along the line by the share of its length.

    `rough` adds broken ground on the flanks, which the studio's Ridge has not: that many blocks of ridged noise
    where the change is over 1, in full from 6."""
    d, s = along_share(X, Z, line)
    wandering = 0.5 + 0.5 * noise.fbm(np.shape(X), cell, 2, seed=seed)
    across = d / half * (1 + wander / half * wandering)
    if np.ndim(rise):
        rise = rise[0] + (rise[1] - rise[0]) * s
    ch = np.where(across < 1, rise * (1 - np.clip(across, 0, 1) ** power), 0)
    if rough:
        ch = ch + rough * noise.ridged(np.shape(X), 7, 3, seed=rough_seed) * smoothstep(1, 6, ch)
    return ch


def _radii(spec):
    r = spec["radius"]
    return (float(r), float(r)) if not np.ndim(r) else (float(r[0]), float(r[1]))


def change(spec, X, Z, ground=None, crests=(), seed=0):
    """The change one studio modifier makes to every column of X, Z (world coordinates), as a field. `spec`:

        {"op": "ridge", "line": [[x, z], ...] or "crest": i, "half", "rise": y or [first, last], "power", "wander",
         "rough", "rough_seed"}
        {"op": "hill", "at": [x, z], "radius": r or [rx, rz], "turn", "rise", "power", "jag"}
        {"op": "butte", "at", "radius", "turn", "top" or "height", "cliff", "talus", "apron", "jag"}
        {"op": "spire", "at", "radius", "turn", "top" or "height", "taper", "jag"}

    Each takes an optional "seed", `seed` where it is left out. A ridge's `crest` is the index of a line in `crests`
    ([[x, z, ...], ...]). A butte and a spire stand on `ground` (the heights over X, Z), their top `height` over the
    median ground inside them where no `top` is stated; a ridge and a hill need no ground. The defaults are the
    studio's (`ModifierDefaults`). Every change only lifts."""
    op = spec["op"]
    seed = spec.get("seed", seed)
    if op == "ridge":
        line = spec.get("line")
        if line is None:
            line = crests[spec["crest"]]
        return ridge_change(X, Z, [(p[0], p[1]) for p in line], spec.get("half", 8.0), spec.get("rise", 8.0),
                            spec.get("power", 2.0), spec.get("wander", 2.0), seed, spec.get("rough", 0.0),
                            spec.get("rough_seed", seed + 37))
    rx, rz = _radii(spec)
    turn = spec.get("turn", 0.0)
    if op in ("hill", "mound"):
        e = ellipse_distance(X, Z, tuple(spec["at"]), rx, rz, angle=turn)
        if spec.get("jag"):
            e = e + spec["jag"] * noise.fbm(np.shape(X), 5, 2, seed=seed)
        return mound_change(e, spec.get("rise", 8.0), spec.get("power", 1.6))
    if op in ("butte", "spire"):
        assert ground is not None, f"a {op} stands on the ground: pass ground="
        H = np.asarray(ground, float)
        top = spec.get("top")
        if top is None:
            inner = ellipse_distance(X, Z, tuple(spec["at"]), rx, rz, angle=turn) < 1
            top = float(np.median(H[inner])) + spec.get("height", 12.0 if op == "butte" else 20.0)
        if op == "butte":
            shaped = butte(H, X, Z, tuple(spec["at"]), rx, top, cliff=spec.get("cliff", 1.5),
                           talus=spec.get("talus", 6.0), talus_height=spec.get("apron", 0.3),
                           jag=spec.get("jag", 0.12), seed=seed, rz=rz, angle=turn)
        else:
            shaped = spire(H, X, Z, tuple(spec["at"]), rx, top, taper=spec.get("taper", 1.6),
                           jag=spec.get("jag", 0.15), seed=seed, rz=rz, angle=turn)
        return shaped - H
    raise ValueError(f"unknown landform {op!r}: ridge, hill, butte or spire")


def changes(specs, X, Z, ground=None, crests=(), seed=0):
    """Several modifiers' changes as one, the greatest on each column (`join` with p 0). A spec without a "seed"
    takes `seed` plus its index in the list."""
    out = np.zeros(np.shape(X))
    for j, spec in enumerate(specs):
        out = np.maximum(out, change(spec, X, Z, ground, crests, seed + j))
    return out


def apply(H, specs, X, Z, weight=1.0, crests=(), seed=0):
    """The ground with modifiers added, each change scaled by `weight` (a field: 0 where the ground must stay, 1
    where a form stands in full). A heightfield board takes them this way; a lofted board feeds the same changes to
    its mesh instead (`stepwise.landforms`)."""
    H = np.asarray(H, float)
    return H + changes(specs, X, Z, H, crests, seed) * weight

