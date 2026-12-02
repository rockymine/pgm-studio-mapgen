"""Design 16: a new large board with two caves planned into it from the start.

    python design16.py                  # renders/design16/
    python design16.py <world-dir>      # and the world: one copy per step in one line

Design 15 found that a finished board leaves almost nowhere for a cave to begin: the land rises too gently behind a
wall for 3 blocks of rock over a passage. So here the caves are part of the layout, decided with the places:

- **A mouth in a wall** is laid with the flat areas, before the first pass: a stepped face rising 4, then 3, then 2
  (the author's rule for a cliff), its foot level, in the cave stage's colour (magenta). The first pass meets it as it
  meets a flat area's rim.
- **A noodle mouth on flat ground** needs no wall: the passage starts at the surface and sinks at most 1 in 2.
- **Rock over the course:** before the mesh fills the land, the mesh's surface is tried; where it would leave less
  than COVER blocks over the passage's roof, points at the height needed are added to the mesh along the course.
- **The carving last,** as the author brushed Alpine Mining II's cave: air boulders every 2.5 blocks along the course,
  each of a size drawn from a range.

Cave A runs from the village's back wall, under the east hills, to a wall behind the monument. Cave B starts in a wall
west of the road by the spawn, runs south under the west hills, branches out to a wall facing the road, and ends in
a noodle shaft opening on the middle section.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

import design10 as D10
import design11 as D11
import design12 as D12
import design13 as D13
import design7 as D7

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "renders", "design16")
A = D11.A
X0, Z0, FLOOR = D11.X0, D11.Z0, D11.FLOOR

ROAD = [(-0.5, 12, -0.5), (8, 12, 10), (14, 13, 22), (12, 14, 34), (2, 15, 42), (-10, 16, 46), (-20, 17, 54),
        (-22, 18, 64), (-14, 19, 72), (-4, 20, 78), (4, 21, 88), (6, 22, 100), (0, 24, 110), (-8, 26, 118),
        (-12, 27, 128), (-6, 28, 138), (4, 29, 146), (10, 30, 152)]
PLACES = {"middle": (0, 3, 12), "monument": (24, 98, 22), "spawn": (14, 152, 30), "village": (28, 44, 15),
          "lookout": (-40, 150, 44)}
MIDDLE = dict(y=11, rows=[
    [(-11, 0, 1), (-6, 0, 0), (0, 0, 0), (6, 0, 0), (11, 0, 1)],
    [(-10, 4, 1), (-4, 4.5, 0), (4, 4, 0), (9, 3.5, 1)],
    [(-6, 7.5, 0), (5, 7, 0)],
])
FLATS = [
    dict(name="spawn", cx=14, cz=152, turn=15, base=30, frames=[
        [(-6, -5, 0), (6, -5.5, 0)], [(-9, -1.5, 0), (1, -1, 0), (8, -2, 0)],
        [(-8, 2.5, 0), (0, 3, 1), (8, 2, 1)], [(-5, 6, 1), (5, 5.5, 1)]]),
    dict(name="monument", cx=24, cz=98, turn=-70, base=22, frames=[
        [(-6, -6, 0), (6, -6.5, 0)], [(-9, -2, 0), (0, -1, 0), (8, -2.5, 0)],
        [(-8, 2.5, 0), (-1, 3.5, 1), (7, 2, 1)], [(-5, 6, 1), (4, 5.5, 1)]]),
    dict(name="village", cx=28, cz=44, turn=20, base=15, frames=[
        [(-7, -7, 0), (6, -7.5, 0)], [(-9, -2.5, 0), (1, -1.5, 0), (8, -3, 0)],
        [(-8, 2.5, 0), (-1, 3.5, 0), (8, 2, 1)], [(-6, 7, 1), (5, 6.5, 1)]]),
]
BAND = {
    "east": [(0, 7, 1), (20, 6, 1), (32, 6, 1), (40, 7, 1), (60, 8, 2), (80, 7, 2), (100, 6, 1), (120, 7, 2), (140, 7, 2),
             (159, 6, 1)],
    "west": [(0, 7, 1), (20, 8, 0), (40, 9, 0), (55, 4, 4), (62, 3, 5), (70, 4, 4), (80, 8, 2), (100, 8, 2),
             (120, 7, 3), (140, 6, 2), (159, 6, 2)],
}
CRESTS = [
    [(57, 62, 40), (47, 66, 36), (40, 72, 31)],
    [(54, 172, 48), (45, 164, 44), (38, 160, 40)],
    [(-57, 40, 38), (-46, 44, 35), (-39, 40, 30)],
    [(-57, 100, 46), (-46, 104, 42), (-38, 98, 36)],
    [(-52, 172, 52), (-44, 160, 48), (-37, 152, 42)],
]
EDGE = {"east": [(0, 16), (40, 26), (90, 36), (120, 40), (159, 38)],
        "west": [(0, 16), (40, 24), (90, 36), (120, 42), (159, 46)],
        "back": [(-47, 46), (0, 42), (46, 38)]}
BASINS = [(35, 25, 8, 6, 12)]                                           # the lake, clear of the edge and the road
PAINTED = [
    [(11, 14, 38), (16, 15, 41), (21, 15, 43)],                         # to the village
    [(8, 22, 93), (13, 22, 95), (17, 22, 96)],                          # to the monument, from below
    [(4, 24, 106), (10, 23, 104), (16, 22, 101)],                       # to the monument, from above
    [(14, 13, 18), (21, 13, 21), (28, 13, 24)],                         # to the lake
]

KNOLLS = [(13, 113, 29)]        # (x, z, height): mesh points that lift a plane the mesh would leave flat

# ---------------------------------------------------------------- the caves

HEADROOM, COVER = 3, 3
# mouths: where a cave meets the open. "wall": a stepped face is laid round it, its foot at height y, `face` pointing
# out of the wall toward the open ground. "shaft": on flat ground, the passage sinks from the surface.
MOUTHS = {
    "A1": dict(kind="wall", at=(37, 46), y=15, face=(-1, 0), why="the village's back wall"),
    "A2": dict(kind="wall", at=(34, 99), y=22, face=(-1, 0), why="behind the monument"),
    "B1": dict(kind="wall", at=(-18, 140), y=30, face=(1, 0), why="west of the road by the spawn"),
    "B2": dict(kind="wall", at=(-9, 93), y=23, face=(1, 0), why="facing the road"),
    "B3": dict(kind="shaft", at=(-6, 7), y=11, why="on the middle section"),
}
# passages: (x, floor y, z) knots, the floor being the first air block; each starts or ends at a mouth
PASSAGES = {
    "A": dict(mouths=("A1", "A2"), amp=2.0, knots=[(37, 16, 46), (40, 14, 46), (41, 11, 51), (38, 9, 57),
                                                    (32, 11, 63), (28, 13, 69), (34, 15, 76), (40, 17, 82),
                                                    (36, 18, 88), (39, 18, 93), (40, 20, 99), (37, 22, 99),
                                                    (34, 23, 99)]),
    "B": dict(mouths=("B3", "B1"), knots=[(-6, 12, 7), (-12, 9, 14), (-20, 7, 22), (-28, 9, 34), (-34, 12, 48),
                                           (-36, 15, 62), (-34, 18, 78), (-30, 21, 94), (-30, 24, 110),
                                           (-28, 26, 124), (-26, 28, 134), (-22, 29, 139.5), (-18, 31, 140)]),
    "B, the branch": dict(mouths=(None, "B2"), knots=[(-30, 21, 94), (-20, 22, 94), (-12, 24, 93), (-9, 24, 93)]),
}
ZONE = {"wall": 5.0, "shaft": 14.0}      # how far along the passage from a mouth the cover may be thin


def wall_frames(m, rng):
    """The face round a mouth: rows from the foot inward, rising 3 within 1.5 blocks, then 2, then 1, the ends of each
    row lower so the face rounds off into the slopes beside it; spans drawn so no two faces are alike. The hill behind
    is not lofted: mouth_points give the mesh the height it needs there, so it is the same land as the rest."""
    fx, fz = m["face"]
    L = math.hypot(fx, fz)
    fx, fz = fx / L, fz / L
    wx, wz = -fz, fx
    x0, z0 = m["at"]
    y0 = m["y"]
    rows = [(0, 5.5, 0, 0), (1.5, 6.5, 3, 1), (3.0, 7.5, 5, 2), (5.0, 8.0, 6, 3)]   # 3, 2, 1 up: the hill is the mesh's
    out = []
    for t, span, dc, de in rows:
        sa, sb, off = span * rng.uniform(0.8, 1.25), span * rng.uniform(0.8, 1.25), rng.uniform(-1, 1)
        out.append([(x0 - fx * t + wx * u, y0 + dh, z0 - fz * t + wz * u) for u, dh in ((-sa, de), (off, dc), (sb, de))])
    return out


def mouth_points(m):
    """Mesh points behind a wall mouth's face: inward at the height 3 blocks of rock over the passage need, and to
    the sides a little lower, so the mesh raises a hillside round the face rather than a mound."""
    fx, fz = m["face"]
    L = math.hypot(fx, fz)
    fx, fz = fx / L, fz / L
    wx, wz = -fz, fx
    x0, z0 = m["at"]
    y = m["y"] + 1 + HEADROOM + COVER
    pts = []
    for t, dy in ((5, 0), (8, 1), (11, 2)):
        for u, du in ((0, 0), (-5, -1), (5, -1)):
            pts.append((x0 - fx * t + wx * u, z0 - fz * t + wz * u, y + dy + du))
    return pts


# the passages' shape: winding round their knots, of varying size, with rooms; and loops off them
WIND = dict(amp=3.5, waves=(13.0, 21.0, 34.0), vamp=0.8)    # sideways weave (blocks) and its wavelengths; up and down
NARROW = (3.6, 4.2)             # a passage's width and height where nothing makes it bigger (height: floor to roof)
ROOMS = {                       # (fraction along, width, height, length): chambers
    "A": [(0.45, 7.5, 6.5, 7)],
    "B": [(0.22, 8.0, 7.0, 8), (0.62, 6.5, 5.5, 6), (0.85, 7.0, 6.0, 6)],
}
LOOPS = {                       # a passage that leaves another and rejoins it, round a pillar of rock
    "B, the loop": dict(on="B", span=(0.36, 0.50), side=-1, out=9.0, rise=2.5),
}
MAX_SLOPE = 0.45
_COURSES = {}


def _smooth_ramp(d, a=3.0, b=11.0):
    t = np.clip((d - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _line(knots, rng, amp, ends=(True, True)):
    """A winding floor line round the knots, a point every 0.5 blocks: (x, y, z, distance). The weave fades out
    toward each end, so mouths and joins stay where they were set."""
    sp = A.Spline(np.array(knots, float))
    P = sp.point(np.linspace(0, len(knots) - 1, max(4, int(sp.length / 0.1))))
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 2])))])
    s = np.arange(0, d[-1] + 1e-9, 0.5)
    Q = np.column_stack([np.interp(s, d, P[:, j]) for j in range(3)])
    t = np.gradient(Q[:, [0, 2]], axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    n = np.column_stack([-t[:, 1], t[:, 0]])
    ramp = np.minimum(_smooth_ramp(s) if ends[0] else 1, _smooth_ramp(s[-1] - s) if ends[1] else 1)
    off = sum(rng.uniform(0.6, 1.0) * np.sin(2 * math.pi * s / w + rng.uniform(0, 2 * math.pi)) for w in WIND["waves"])
    off = amp * off / len(WIND["waves"]) * 1.6 * ramp
    Q[:, 0] += n[:, 0] * off
    Q[:, 2] += n[:, 1] * off
    Q[:, 1] += WIND["vamp"] * np.sin(2 * math.pi * s / 17.0 + rng.uniform(0, 6)) * ramp
    ds = np.hypot(np.diff(Q[:, 0]), np.diff(Q[:, 2]))
    for _ in range(3):                                        # the floor climbs at most MAX_SLOPE a block
        for i in range(1, len(Q)):
            Q[i, 1] = np.clip(Q[i, 1], Q[i - 1, 1] - MAX_SLOPE * ds[i - 1], Q[i - 1, 1] + MAX_SLOPE * ds[i - 1])
        for i in range(len(Q) - 2, -1, -1):
            Q[i, 1] = np.clip(Q[i, 1], Q[i + 1, 1] - MAX_SLOPE * ds[i], Q[i + 1, 1] + MAX_SLOPE * ds[i])
    d2 = np.concatenate([[0], np.cumsum(ds)])
    return np.column_stack([Q, d2])


def _sizes(name, L, rng, ends):
    """Width and height along a passage: the narrow size swelling a little and back, and the rooms; at a mouth the
    narrow size."""
    s = L[:, 3]
    w = np.full(len(s), NARROW[0]) + 0.9 * (np.sin(2 * math.pi * s / 23 + rng.uniform(0, 6)) * 0.5 + 0.5)
    h = np.full(len(s), NARROW[1]) + 0.8 * (np.sin(2 * math.pi * s / 29 + rng.uniform(0, 6)) * 0.5 + 0.5)
    for f, W, H, R in ROOMS.get(name, []):
        g = np.exp(-((s - f * s[-1]) / R) ** 2)
        w = np.maximum(w, NARROW[0] + (W - NARROW[0]) * g)
        h = np.maximum(h, NARROW[1] + (H - NARROW[1]) * g)
    near = np.minimum(s if ends[0] else 99, (s[-1] - s) if ends[1] else 99)
    k = np.clip(near / 6, 0, 1)
    return NARROW[0] + (w - NARROW[0]) * k, NARROW[1] + (h - NARROW[1]) * k


def courses():
    """Every passage's winding line with its sizes: name -> rows of (x, floor y, z, distance, width, height)."""
    if _COURSES:
        return _COURSES
    rng = np.random.default_rng(1616)
    for name, pas in list(PASSAGES.items()):
        L = _line(pas["knots"], rng, pas.get("amp", WIND["amp"]), (True, True))
        w, h = _sizes(name, L, rng, tuple(m is not None for m in pas["mouths"]))
        _COURSES[name] = np.column_stack([L, w, h])
    for name, lp in LOOPS.items():
        T = _COURSES[lp["on"]]
        i0, i1 = (int(f * (len(T) - 1)) for f in lp["span"])
        p0, p1 = T[i0], T[i1]
        t = np.array([p1[0] - p0[0], p1[2] - p0[2]])
        t /= np.linalg.norm(t)
        n = np.array([-t[1], t[0]]) * lp["side"]
        knots = [(p0[0], p0[1], p0[2])]
        for f, o, r in ((0.25, 0.7, 0.6), (0.5, 1.0, 1.0), (0.75, 0.7, 0.6)):
            q = T[int(i0 + f * (i1 - i0))]
            knots.append((q[0] + n[0] * lp["out"] * o, q[1] + lp["rise"] * r, q[2] + n[1] * lp["out"] * o))
        knots.append((p1[0], p1[1], p1[2]))
        L = _line(knots, rng, 1.5, (True, True))
        w, h = _sizes(name, L, rng, (False, False))
        _COURSES[name] = np.column_stack([L, w * 0.92, h])
        PASSAGES[name] = dict(mouths=(None, None), knots=knots)
    return _COURSES


def course(name, step):
    """The passage's line, a point every `step` blocks: rows of (x, floor y, z, distance, width, height); and its
    length."""
    C = courses()[name]
    want = np.arange(0, C[-1, 3] + 1e-9, step)
    return np.column_stack([np.interp(want, C[:, 3], C[:, j]) for j in range(6)]), C[-1, 3]


def zone_of(name, dist, total):
    """Whether a point of a passage lies in a mouth's zone (where the cover may be thin)."""
    m0, m1 = PASSAGES[name]["mouths"]
    for m, dd in ((m0, dist), (m1, total - dist)):
        if m is not None and dd <= ZONE[MOUTHS[m]["kind"]]:
            return True
    return False


def cover_points(V, laid, P):
    """Mesh points over the courses where the mesh as it stands would leave less than COVER over the roof."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    tri, near = LinearNDInterpolator(P[:, :2], P[:, 2]), NearestNDInterpolator(P[:, :2], P[:, 2])
    h = V.top()
    add, short = [], []
    courses()
    for name in PASSAGES:
        C, total = course(name, 2.0)
        for x, y, z, dist, _w, hh in C:
            if zone_of(name, dist, total):
                continue
            i, k = x - X0, z - Z0
            need = y + hh + COVER + 1                         # one more: the mesh's easing takes some off
            ii, kk = int(round(i)), int(round(k))
            if not (0 <= ii < V.nx and 0 <= kk < V.nz):
                continue
            if laid[ii, kk]:
                if h[ii, kk] < need:
                    short.append((name, round(x), round(z), int(h[ii, kk] - y - hh)))
                continue
            f = tri(i, k)
            f = near(i, k) if np.isnan(f) else f
            if f < need:
                add.append((i, k, need))
    for m in MOUTHS.values():
        if m["kind"] != "wall":
            continue
        for x, z, need in mouth_points(m):
            i, k = x - X0, z - Z0
            ii, kk = int(round(i)), int(round(k))
            if 0 <= ii < V.nx and 0 <= kk < V.nz and not laid[ii, kk]:
                f = tri(i, k)
                f = near(i, k) if np.isnan(f) else f
                if f < need:
                    add.append((i, k, need))
    return np.array(add, float).reshape(-1, 3), short


def carve(V, rng):
    """Air boulders every block along every passage, each the passage's width and height there (a little drawn
    either way), its bottom on the floor line; water and the road are kept."""
    n = 0
    keep = (A.WATER, A.PATH)
    courses()
    for name in PASSAGES:
        C, _t = course(name, 1.0)
        for x, y, z, _d, w, h in C:
            j = rng.uniform(0.94, 1.06)
            n += A.boulder(V, (x - 0.5, y + h / 2 - 0.5, z - 0.5), A.AIR, size=w * j / 1.2, smoothness=3,
                           height=h / 1.2, rng=rng, mask=lambda bx, by, bz: V.get(bx, by, bz) not in keep)
    return n


def check(V, before):
    """Along every passage, a block at a time on the line players walk: the clear height over the floor, the rock
    over the roof (outside the mouths' zones), holes to the sky, nearness to the board's side, the steepest floor,
    and how much the line turns."""
    import night_common as NC
    a = V.a
    top0 = A.Volume(x0=X0, z0=Z0, nx=V.nx, nz=V.nz, ny=V.ny, a=before).top()
    top1 = V.top()
    lines = []
    for name in PASSAGES:
        C, total = course(name, 1.0)
        heads, covers, holes, low = [], [], 0, 0
        hole_at, thin_at = [], []
        for x, y, z, dist, _w, _h in C:
            i, k = int(math.floor(x)) - X0, int(math.floor(z)) - Z0
            if not (0 <= i < V.nx and 0 <= k < V.nz):
                continue
            col = a[i, :, k]
            fy = int(math.floor(y + 0.5))
            ys = [yy for yy in range(fy - 1, fy + 2) if col[yy] == A.AIR and col[yy - 1] != A.AIR]
            if not ys:
                heads.append(0)
                low += 1
                continue
            lo = ys[-1]
            hi = lo
            while hi + 1 < V.ny and col[hi + 1] == A.AIR:
                hi += 1
            solid_above = np.flatnonzero(col[hi + 1:] != A.AIR)
            hd = min(hi - lo + 1, 12)                         # 12: open above (a mouth)
            heads.append(hd)
            low += hd < 3
            if zone_of(name, dist, total):
                continue
            if len(solid_above) == 0:
                holes += 1
                hole_at.append((round(x), round(z), round(dist)))
            else:
                covers.append(int(top1[i, k]) - hi)
                if covers[-1] < COVER:
                    thin_at.append((round(x), round(z), covers[-1]))
        side = min(min(x - X0, D11.X1 - x, D11.Z1 - z) for x, _y, z, *_r in C)
        dy = np.abs(np.diff(C[:, 1]))
        m = NC.measures(C[:, [0, 2]])
        lines.append(f"cave {name}: {total:.0f} blocks long, clear height over the floor least {min(heads)} (median "
                     f"{int(np.median(heads))}, under 3 at {low} blocks), width {C[:, 4].min():.1f}-{C[:, 4].max():.1f}, "
                     f"rock over the roof least {min(covers) if covers else '-'} outside the mouths, holes to the sky "
                     f"{holes}, nearest the board's side {side:.0f}, steepest floor 1 in {1 / max(dy.max(), 1e-9):.1f}, "
                     f"turn per 10 blocks median {m['turn10_median']:.0f} degrees"
                     + (f"; holes at {hole_at[:4]}" if hole_at else "") + (f"; thin at {thin_at[:4]}" if thin_at else ""))
    opened = int(((top1 < top0) & ~((a == A.WATER).any(axis=1))).sum())
    lines.append(f"columns whose top the carving lowered (the mouths included): {opened}")
    for k_, m in MOUTHS.items():
        x, z = m["at"]
        d = {p: math.hypot(x - v[0], z - v[1]) for p, v in PLACES.items() if p != "lookout"}
        p = min(d, key=d.get)
        lines.append(f"mouth {k_} ({m['kind']}, {m['why']}): {d[p]:.0f} from the {p}")
    return lines


# ---------------------------------------------------------------- rocks

def _ring(cx, cz, r, angles):
    return [(round(cx + r * math.cos(math.radians(a))), round(cz + r * math.sin(math.radians(a)))) for a in angles]


STANDING = dict(size=3, height=(8, 9), width=3, smoothness=2)
GAP = 2                         # rocks keep at least this many blocks apart (one clear column between)
# (what, at (x, z), the brush's parameters, why). Placed rocks are clicked on the ground's top block; falling ones
# (-f) drape over it. Rounded, never pointy: smoothness 1-3, and tall ones only round the monument.
ROCKS = [
    ("big flat rock", (10, 78), dict(size=13, height=3, width=11, smoothness=2, lie=True),
     "a place of its own on the flat ground between the road and the monument"),
    ("flat rock", (32, 8), dict(size=10, height=3, width=8, smoothness=2, lie=True),
     "the flat ground east of the middle"),
    ("big round rock", (-32, 26), dict(size=8, smoothness=1), "a cluster on the flat west of the middle"),
    ("small rock", (-26, 21), dict(size=4, smoothness=2), "the cluster"),
    ("small rock", (-36, 31), dict(size=3, smoothness=1), "the cluster"),
    ("low rock", (-28, 31), dict(size=5, height=3, smoothness=2), "the cluster"),
    ("small rock", (-1, 4), dict(size=3, smoothness=2), "beside the shaft on the middle"),
    ("draped slab", (-32, 80), dict(size=9, height=2, width=8, smoothness=2, lie=True), "the west slope"),
    ("draped slab", (-27, 118), dict(size=10, height=3, width=8, smoothness=2, lie=True), "the west slope"),
    ("draped slab", (38, 70), dict(size=8, height=2, width=9, smoothness=2, lie=True), "the east slope"),
    ("draped slab", (38, 122), dict(size=9, height=2, width=9, smoothness=2, lie=True), "the east slope"),
    ("draped slab", (35, 40), dict(size=6, height=2, width=5, smoothness=2, lie=True), "beside mouth A1"),
    ("draped slab", (38, 53), dict(size=5, height=2, width=6, smoothness=2, lie=True), "beside mouth A1"),
    ("hiding rock", (-3, 98), dict(size=6, height=5, smoothness=2), "half hides mouth B2 from the road"),
    ("small rock", (-6, 88), dict(size=3, smoothness=1), "by mouth B2"),
    ("round rock", (-14, 134), dict(size=6, height=5, smoothness=1), "by mouth B1"),
] + [("standing stone", p, STANDING, "the ring round the monument")
     for p in _ring(24, 98, 10, (30, 62, 90, 118, 212, 240, 270, 300, 330))]


def mouth_clear(m):
    """The space a wall mouth needs kept open: from its foot 5 blocks out, 2 to each side, 5 high."""
    fx, fz = m["face"]
    L = math.hypot(fx, fz)
    fx, fz = fx / L, fz / L
    cells = set()
    for t in np.arange(-1, 5.5, 0.5):
        for u in np.arange(-2, 2.5, 0.5):
            x, z = m["at"][0] + fx * t - fz * u, m["at"][1] + fz * t + fx * u
            for y in range(m["y"] + 1, m["y"] + 6):
                cells.add((int(round(x)), y, int(round(z))))
    return cells


def lie_on(h, x, z, r=5):
    """-a for a rock laid on the ground at (x, z): the plane through the ground within r, the player looking down it
    (yaw toward the downhill side) at the slope's angle (pitch), so a flat rock lies along the slope."""
    i0, k0 = x - X0, z - Z0
    I, K = np.meshgrid(np.arange(max(0, i0 - r), min(h.shape[0], i0 + r + 1)),
                       np.arange(max(0, k0 - r), min(h.shape[1], k0 + r + 1)), indexing="ij")
    M = np.column_stack([I.ravel(), K.ravel(), np.ones(I.size)])
    (gx, gz, _c), *_ = np.linalg.lstsq(M, h[I, K].ravel().astype(float), rcond=None)
    g = math.hypot(gx, gz)
    if g < 0.05:
        return dict(angled=True, pitch=0.0, yaw=0.0), 0.0
    dx, dz = -gx / g, -gz / g                                 # downhill
    yaw = math.degrees(math.atan2(-dx, dz))                   # Minecraft: yaw 0 looks +z, 90 looks -x
    return dict(angled=True, pitch=math.degrees(math.atan(g)), yaw=yaw), math.degrees(math.atan(g))


def prune(a, new):
    """A rock's stray blocks: any of its blocks touching fewer than 2 solid blocks face to face, twice over."""
    n = 0
    for _ in range(2):
        solid = (a != A.AIR) & (a != A.WATER)
        cnt = np.zeros(a.shape, np.int8)
        for ax in range(3):
            for d in (1, -1):
                cnt += np.roll(solid, d, axis=ax)
        stray = new & (cnt < 2)
        a[stray] = A.AIR
        new &= ~stray
        n += int(stray.sum())
    return n


def tidy(V, st):
    """Single-block spikes and pits in the land the passes and the mesh made: a column above all four of its
    neighbours is cut to the highest of them, one below all four filled to the lowest. Roads, flat areas and the
    middle are left as laid."""
    ids = [D11.STAGE_ID[k] for k in ("first pass", "mesh", "peaks", "cave")]
    n = 0
    for _ in range(2):
        h = V.top().astype(int)
        ts = st[np.arange(V.nx)[:, None], h, np.arange(V.nz)[None, :]]
        P = np.pad(h, 1, mode="edge")
        nb = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]])
        hi, lo = nb.max(0), nb.min(0)
        ok = np.isin(ts, ids) & ~(V.a == A.WATER).any(axis=1) & ~(V.a == A.PATH).any(axis=1)
        for i, k in zip(*np.nonzero(ok & (h > hi))):
            V.a[i, hi[i, k] + 1:h[i, k] + 1, k] = A.AIR
            st[i, hi[i, k] + 1:h[i, k] + 1, k] = 0
            n += 1
        for i, k in zip(*np.nonzero(ok & (h < lo))):
            V.a[i, h[i, k] + 1:lo[i, k] + 1, k] = A.TERRAIN
            st[i, h[i, k] + 1:lo[i, k] + 1, k] = ts[i, k]
            n += 1
    return n


def painted_cols(V, margin=1.0):
    """Where the painted paths will go (they are painted last), so rocks keep off them."""
    import night_board as B_
    m = np.zeros((V.nx, V.nz), bool)
    for knots in PAINTED:
        for x, _y, z in B_.curve(np.array(knots, float)):
            for i in range(int(x) - 3, int(x) + 4):
                for k in range(int(z) - 3, int(z) + 4):
                    if (i + 0.5 - x) ** 2 + (k + 0.5 - z) ** 2 <= (1.5 + margin) ** 2:
                        ii, kk = i - X0, k - Z0
                        if 0 <= ii < V.nx and 0 <= kk < V.nz:
                            m[ii, kk] = True
    return m


def place_rocks(V, st, carved, rng):
    """Every rock in ROCKS, kept off the road, water, painted paths, cave air and the space before each mouth."""
    a = V.a
    h = V.top()
    ts = st[np.arange(V.nx)[:, None], h, np.arange(V.nz)[None, :]]
    banned = (a == A.PATH).any(axis=1) | (a == A.WATER).any(axis=1) | painted_cols(V)
    keep_open = set()
    for m in MOUTHS.values():
        if m["kind"] == "wall":
            keep_open |= mouth_clear(m)

    def ok(x, y, z):
        i, k = x - X0, z - Z0
        if not (0 <= i < V.nx and 0 <= k < V.nz) or banned[i, k] or carved[i, y, k] or (x, y, z) in keep_open:
            return False
        return a[i, y, k] == A.AIR
    lines = []
    sid = D11.STAGE_ID["rocks"]
    taken = np.zeros((V.nx, V.nz), bool)                     # columns other rocks stand on
    placed_at = []
    for j, (what, (x, z), kw, why) in enumerate(ROCKS):
        x0_, z0_ = x, z
        kept = False
        kw = dict(kw)
        lie = kw.pop("lie", False)
        tilt = 0.0
        for tries in range(12):
            i, k = x - X0, z - Z0
            top = int(h[i, k])
            if lie:
                ang, tilt = lie_on(h, x, z)
                kw.update(ang)
            before = a.copy()
            n = A.rock(V, (x, top, z), A.STONE, rng=np.random.default_rng(1000 + j), mask=ok, **kw)
            new = (a == A.STONE) & (before != A.STONE)
            pruned = prune(a, new)
            n -= pruned
            cols = new.any(axis=1)
            if not taken.any():
                kept = True
                break
            d, idx = ndi.distance_transform_edt(~taken, return_indices=True)
            if d[cols].min() >= GAP:
                kept = True
                break
            a[:] = before                                    # too close: undo, step away from the nearest rock
            ci, ck = np.nonzero(cols & (d < GAP))
            ni, nk = idx[0][ci[0], ck[0]], idx[1][ci[0], ck[0]]
            vx, vz = i - ni, k - nk
            L = math.hypot(vx, vz) or 1.0
            x, z = int(round(x + vx / L * 1.5)), int(round(z + vz / L * 1.5))
        if not kept:                                         # no place for it apart from the others: left out
            a[:] = before
            lines.append(f"  {what} near ({x0_},{z0_}), {why}: left out, no room apart from its neighbours")
            placed_at.append(None)
            continue
        taken |= new.any(axis=1)
        st[new] = sid
        ci_, ck_ = np.nonzero(new.any(axis=1))
        j_ = int(np.argmin(np.hypot(ci_ + X0 - x, ck_ + Z0 - z))) if len(ci_) else 0
        placed_at.append((int(ci_[j_] + X0), int(ck_[j_] + Z0)) if len(ci_) else (x, z))
        if (x, z) != (x0_, z0_):
            why = f"{why}; moved {math.hypot(x - x0_, z - z0_):.0f} to keep apart"
        if lie:
            why = f"{why}; laid with -a to the ground's {tilt:.0f} degrees"
        if pruned:
            why = f"{why}; {pruned} stray blocks trimmed"
        ys = np.nonzero(new.any(axis=(0, 2)))[0]
        foot = int(new.any(axis=1).sum())
        relief = int(h[max(0, i - 4):i + 5, max(0, k - 4):k + 5].max() - h[max(0, i - 4):i + 5, max(0, k - 4):k + 5].min())
        lines.append(f"  {what} at ({x},{z}), {why}: {n} blocks, {foot} columns, top {int(ys.max()) - top if len(ys) else 0:+d} "
                     f"over the ground, thickest column {int(new.sum(axis=1).max())}, ground relief round it {relief}")
    lab, nlab = ndi.label(taken, structure=np.ones((3, 3)))
    d_all = []
    for j in range(1, nlab + 1):                             # the gap from each rock to its nearest neighbour
        dd = ndi.distance_transform_edt(lab != j)
        others = (lab > 0) & (lab != j)
        if others.any():
            d_all.append(dd[others].min())
    owner = {}
    for (what, (x, z), _kw, _w), c in zip(ROCKS, placed_at):
        if c is None:
            continue
        owner.setdefault(int(lab[c[0] - X0, c[1] - Z0]), []).append(f"{what} ({c[0]},{c[1]})")
    for v in owner.values():
        if len(v) > 1:
            lines.append(f"  touching: {', '.join(v)}")
    lines.append(f"  {sum(c is not None for c in placed_at)} rocks stand as {nlab} separate footprints; nearest neighbours {min(d_all):.0f} to "
                 f"{np.median(d_all):.0f} (median) blocks apart")
    return lines


def mouths_open(V, carved_before_rocks):
    """For each wall mouth: is the way in still 2 high from its foot out 4 blocks; and for B2, how much of it a
    player on the road sees past the hiding rock."""
    out = []
    for k_, m in MOUTHS.items():
        if m["kind"] != "wall":
            continue
        fx, fz = m["face"]
        L = math.hypot(fx, fz)
        fx, fz = fx / L, fz / L
        blocked, where, prev = 0, [], m["y"]
        for t in range(0, 6):
            x, z = int(round(m["at"][0] + fx * t)), int(round(m["at"][1] + fz * t))
            col = V.a[x - X0, :, z - Z0]
            g = int(np.max(np.nonzero(col[:m["y"] + 6] != A.AIR)[0]))
            bad = abs(g - prev) > 1 or col[g + 1] != A.AIR or col[g + 2] != A.AIR or col[g] == A.STONE
            if bad:
                blocked += 1
                where.append(f"{t} out: ground {g}{' (a rock)' if col[g] == A.STONE else ''}")
            prev = g
        out.append(f"  mouth {k_} (foot {m['y']}): the way in {'walkable' if blocked == 0 else f'not walkable at {blocked} of 6 blocks: ' + ', '.join(where)}")
    m = MOUTHS["B2"]
    eye = np.array([m["at"][0] + 0.5, m["y"] + 2.5, m["at"][1] + 0.5])
    seen = 0
    tries = 0
    for rz in range(m["at"][1] - 10, m["at"][1] + 11, 2):         # players on the road east of the mouth
        rx = 5
        top = int(V.top()[rx - X0, rz - Z0])
        p = np.array([rx + 0.5, top + 2.6, rz + 0.5])
        d = np.linalg.norm(eye - p)
        hit = False
        for s in np.linspace(0, 1, int(d * 4))[1:-1]:
            q = p + (eye - p) * s
            if V.a[int(q[0]) - X0, int(q[1]), int(q[2]) - Z0] == A.STONE:
                hit = True
                break
        tries += 1
        seen += not hit
    out.append(f"  mouth B2 seen from {seen} of {tries} places on the road beside it (the hiding rock takes the rest)")
    return out


def main():
    rng = np.random.default_rng(16)
    walls = [dict(name=f"cave mouth {k}", fr=wall_frames(m, rng)) for k, m in MOUTHS.items() if m["kind"] == "wall"]
    D13.ROAD, D13.PLACES, D13.VILLAGE_PATH, D13.FLATS = ROAD, PLACES, [], FLATS + walls
    D13.BAND, D13.CRESTS, D13.EDGE, D13.BASINS = BAND, CRESTS, EDGE, BASINS
    D13.PAINTED, D13.MIDDLE, D13.OUTDIR = PAINTED, MIDDLE, OUTDIR
    report = []
    _mp = D12.mesh_points

    def mesh_points(V, laid, step=3):                        # rock over the courses
        P = _mp(V, laid, step)
        K_ = np.array([(x - X0, z - Z0, y) for x, z, y in KNOLLS], float).reshape(-1, 3)
        P = np.vstack([P, K_])
        Q, short = cover_points(V, laid, P)
        report.append(f"rock over the courses: {len(Q)} mesh points added; under laid ground, short of cover at "
                      f"{len(short)} points {short[:8]}")
        return np.vstack([P, Q]) if len(Q) else P
    D12.mesh_points = mesh_points

    def caves(shots):
        name, a, _m, st = shots[-1]
        V = A.Volume(x0=X0, z0=Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
        st = st.copy()
        report.append(f"single-block spikes and pits evened: {tidy(V, st)}")
        shots.append(("7a single blocks evened", V.a.copy(), [], st.copy()))
        before = V.a.copy()
        n = carve(V, np.random.default_rng(161))
        st = st.copy()
        st[V.a == A.AIR] = 0
        shots.append(("7b the caves carved", V.a.copy(), [], st))
        report.append(f"carved {n} blocks")
        report.extend(check(V, before))
        carved = (before != A.AIR) & (V.a == A.AIR)
        st = st.copy()
        report.append("before the rocks:")
        report.extend(mouths_open(V, carved)[:-1])
        report.append("rocks:")
        report.extend(place_rocks(V, st, carved, np.random.default_rng(162)))
        report.extend(mouths_open(V, carved))
        shots.append(("7d the rocks", V.a.copy(), [], st))
        hh = A.Volume(x0=X0, z0=Z0, nx=V.nx, nz=V.nz, ny=V.ny, a=np.where(V.a == A.STONE, A.AIR, V.a)).top().astype(int)
        road = (V.a == A.PATH).any(axis=1)
        st2 = sum(int(((np.abs(p_ - q_) >= 2) & ~rp & ~rq).sum()) for p_, q_, rp, rq in
                  ((hh[1:], hh[:-1], road[1:], road[:-1]), (hh[:, 1:], hh[:, :-1], road[:, 1:], road[:, :-1])))
        st4 = sum(int((np.abs(p_ - q_) >= 4).sum()) for p_, q_ in ((hh[1:], hh[:-1]), (hh[:, 1:], hh[:, :-1])))
        report.append(f"the land without its rocks: steps of 2+ {st2}, steps of 4+ {st4}")
        os.makedirs(os.path.join(OUTDIR, "textured"), exist_ok=True)
        lines = []
        for nm in PASSAGES:
            C, _t = course(nm, 1.0)
            lines.append(([(x, z) for x, _y, z, *_r in C], (230, 40, 200)))
        spots = [(m["at"][0], m["at"][1], k, (230, 40, 200) if m["kind"] == "wall" else (255, 200, 0),
                  m.get("face")) for k, m in MOUTHS.items()]
        D11.top_map(V.a, os.path.join(OUTDIR, "0-cave-plan.png"), "the caves' courses and mouths (yellow: a shaft)",
                    [("lines", lines), ("spots", spots)])
        ids = np.where(carved, 35, 0).astype(np.uint16)
        dat = np.where(carved, 2, 0).astype(np.uint8)
        ids[:, FLOOR, :], dat[:, FLOOR, :] = 35, 8
        import textured as TX
        TX.shoot_blocks(ids, dat, X0, Z0, os.path.join(OUTDIR, "textured"), "7c-cave-cast")
    D13.AFTER_BUILD = [caves]
    D13.main()
    print("\n".join(report))
    open(os.path.join(OUTDIR, "caves.txt"), "w", encoding="utf8").write("\n".join(report) + "\n")


if __name__ == "__main__":
    main()
