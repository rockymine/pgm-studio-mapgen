"""Steps 7b-7c, the caves: planned into the layout (mouth faces with the flat areas, rock over the courses as mesh
points), carved last with air boulders along winding courses of varying size, and checked."""
from __future__ import annotations

import math

import numpy as np

from pgmvox.ground import arceon as A

from .checks import measures


def _smooth_ramp(d, a=3.0, b=11.0):
    t = np.clip((d - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _line(knots, rng, amp, wind, max_slope, ends=(True, True)):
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
    waves = wind["waves"]
    off = sum(rng.uniform(0.6, 1.0) * np.sin(2 * math.pi * s / w + rng.uniform(0, 2 * math.pi)) for w in waves)
    off = amp * off / len(waves) * 1.6 * ramp
    Q[:, 0] += n[:, 0] * off
    Q[:, 2] += n[:, 1] * off
    Q[:, 1] += wind["vamp"] * np.sin(2 * math.pi * s / 17.0 + rng.uniform(0, 6)) * ramp
    ds = np.hypot(np.diff(Q[:, 0]), np.diff(Q[:, 2]))
    for _ in range(3):                                        # the floor climbs at most max_slope a block
        for i in range(1, len(Q)):
            Q[i, 1] = np.clip(Q[i, 1], Q[i - 1, 1] - max_slope * ds[i - 1], Q[i - 1, 1] + max_slope * ds[i - 1])
        for i in range(len(Q) - 2, -1, -1):
            Q[i, 1] = np.clip(Q[i, 1], Q[i + 1, 1] - max_slope * ds[i], Q[i + 1, 1] + max_slope * ds[i])
    d2 = np.concatenate([[0], np.cumsum(ds)])
    return np.column_stack([Q, d2])


def _sizes(rooms, narrow, L, rng, ends):
    """Width and height along a passage: the narrow size swelling a little and back, and the rooms; at a mouth the
    narrow size."""
    s = L[:, 3]
    w = np.full(len(s), narrow[0]) + 0.9 * (np.sin(2 * math.pi * s / 23 + rng.uniform(0, 6)) * 0.5 + 0.5)
    h = np.full(len(s), narrow[1]) + 0.8 * (np.sin(2 * math.pi * s / 29 + rng.uniform(0, 6)) * 0.5 + 0.5)
    for f, W, H, R in rooms:
        g = np.exp(-((s - f * s[-1]) / R) ** 2)
        w = np.maximum(w, narrow[0] + (W - narrow[0]) * g)
        h = np.maximum(h, narrow[1] + (H - narrow[1]) * g)
    near = np.minimum(s if ends[0] else 99, (s[-1] - s) if ends[1] else 99)
    k = np.clip(near / 6, 0, 1)
    return narrow[0] + (w - narrow[0]) * k, narrow[1] + (h - narrow[1]) * k


def courses(caves, seed):
    """Every passage's winding line with its sizes, the loops after the passages they leave: name -> dict(rows of
    (x, floor y, z, distance, width, height), mouths)."""
    rng = np.random.default_rng(seed)
    wind, narrow, rooms = caves["wind"], caves["narrow"], caves["rooms"]
    out = {}
    for name, pas in caves["passages"].items():
        mouths = tuple(pas["mouths"])
        L = _line(pas["knots"], rng, pas.get("amp", wind["amp"]), wind, caves["max_slope"], (True, True))
        w, h = _sizes(rooms.get(name, []), narrow, L, rng, tuple(m is not None for m in mouths))
        out[name] = dict(rows=np.column_stack([L, w, h]), mouths=mouths)
    for name, lp in caves["loops"].items():
        T = out[lp["on"]]["rows"]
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
        L = _line(knots, rng, 1.5, wind, caves["max_slope"], (True, True))
        w, h = _sizes(rooms.get(name, []), narrow, L, rng, (False, False))
        out[name] = dict(rows=np.column_stack([L, w * 0.92, h]), mouths=(None, None))
    return out


def course(cs, name, step):
    """The passage's line, a point every `step` blocks: rows of (x, floor y, z, distance, width, height); and its
    length."""
    C = cs[name]["rows"]
    want = np.arange(0, C[-1, 3] + 1e-9, step)
    return np.column_stack([np.interp(want, C[:, 3], C[:, j]) for j in range(6)]), C[-1, 3]


def zone_of(caves, cs, name, dist, total):
    """Whether a point of a passage lies in a mouth's zone (where the cover may be thin)."""
    m0, m1 = cs[name]["mouths"]
    for m, dd in ((m0, dist), (m1, total - dist)):
        if m is not None and dd <= caves["zone"][caves["mouths"][m]["kind"]]:
            return True
    return False


def wall_mouths(caves):
    return [(k, m) for k, m in caves["mouths"].items() if m["kind"] == "wall"]


def mouth_points(m, headroom, cover):
    """Mesh points behind a wall mouth's face: inward at the height `cover` blocks of rock over the passage need, and
    to the sides a little lower, so the mesh raises a hillside round the face rather than a mound."""
    fx, fz = m["face"]
    L = math.hypot(fx, fz)
    fx, fz = fx / L, fz / L
    wx, wz = -fz, fx
    x0, z0 = m["at"]
    y = m["y"] + 1 + headroom + cover
    pts = []
    for t, dy in ((5, 0), (8, 1), (11, 2)):
        for u, du in ((0, 0), (-5, -1), (5, -1)):
            pts.append((x0 - fx * t + wx * u, z0 - fz * t + wz * u, y + dy + du))
    return pts


def cover_points(V, laid, P, caves, cs):
    """Mesh points over the courses where the mesh as it stands would leave less than `cover` over the roof, and
    behind each wall mouth; and the places under laid ground that are short of cover."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    X0, Z0 = V.x0, V.z0
    tri, near = LinearNDInterpolator(P[:, :2], P[:, 2]), NearestNDInterpolator(P[:, :2], P[:, 2])
    h = V.top()
    add, short = [], []
    for name in cs:
        C, total = course(cs, name, 2.0)
        for x, y, z, dist, _w, hh in C:
            if zone_of(caves, cs, name, dist, total):
                continue
            i, k = x - X0, z - Z0
            need = y + hh + caves["cover"] + 1                # one more: the mesh's easing takes some off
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
    for _k, m in wall_mouths(caves):
        for x, z, need in mouth_points(m, caves["headroom"], caves["cover"]):
            i, k = x - X0, z - Z0
            ii, kk = int(round(i)), int(round(k))
            if 0 <= ii < V.nx and 0 <= kk < V.nz and not laid[ii, kk]:
                f = tri(i, k)
                f = near(i, k) if np.isnan(f) else f
                if f < need:
                    add.append((i, k, need))
    return np.array(add, float).reshape(-1, 3), short


def carve(V, cs, rng):
    """Air boulders every block along every passage, each the passage's width and height there (a little drawn
    either way), its bottom on the floor line; water and the path are kept."""
    n = 0
    keep = (A.WATER, A.PATH)
    for name in cs:
        C, _t = course(cs, name, 1.0)
        for x, y, z, _d, w, h in C:
            j = rng.uniform(0.94, 1.06)
            n += A.boulder(V, (x - 0.5, y + h / 2 - 0.5, z - 0.5), A.AIR, size=w * j / 1.2, smoothness=3,
                           height=h / 1.2, rng=rng, mask=lambda bx, by, bz: V.get(bx, by, bz) not in keep)
    return n


def check(V, before, caves, cs, places, box):
    """Along every passage, a block at a time on the line players walk: the clear height over the floor, the rock
    over the roof (outside the mouths' zones), holes to the sky, nearness to the board's side, the steepest floor,
    and how much the line turns. Then the columns the carving opened, and each mouth's nearest place."""
    X0, Z0 = V.x0, V.z0
    X1, Z1 = box["x"][1], box["z"][1]
    a = V.a
    top0 = A.Volume(x0=X0, z0=Z0, nx=V.nx, nz=V.nz, ny=V.ny, a=before).top()
    top1 = V.top()
    lines = []
    for name in cs:
        C, total = course(cs, name, 1.0)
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
            if zone_of(caves, cs, name, dist, total):
                continue
            if len(solid_above) == 0:
                holes += 1
                hole_at.append((round(x), round(z), round(dist)))
            else:
                covers.append(int(top1[i, k]) - hi)
                if covers[-1] < caves["cover"]:
                    thin_at.append((round(x), round(z), covers[-1]))
        side = min(min(x - X0, X1 - x, Z1 - z) for x, _y, z, *_r in C)
        dy = np.abs(np.diff(C[:, 1]))
        m = measures(C[:, [0, 2]])
        lines.append(f"cave {name}: {total:.0f} blocks long, clear height over the floor least {min(heads)} (median "
                     f"{int(np.median(heads))}, under 3 at {low} blocks), width {C[:, 4].min():.1f}-{C[:, 4].max():.1f}, "
                     f"rock over the roof least {min(covers) if covers else '-'} outside the mouths, holes to the sky "
                     f"{holes}, nearest the board's side {side:.0f}, steepest floor 1 in {1 / max(dy.max(), 1e-9):.1f}, "
                     f"turn per 10 blocks median {m['turn10_median']:.0f} degrees"
                     + (f"; holes at {hole_at[:4]}" if hole_at else "") + (f"; thin at {thin_at[:4]}" if thin_at else ""))
    opened = int(((top1 < top0) & ~((a == A.WATER).any(axis=1))).sum())
    lines.append(f"columns whose top the carving lowered (the mouths included): {opened}")
    for k_, m in caves["mouths"].items():
        x, z = m["at"]
        d = {p: math.hypot(x - v[0], z - v[1]) for p, v in places.items() if p != "lookout"}
        p = min(d, key=d.get)
        lines.append(f"mouth {k_} ({m['kind']}, {m['why']}): {d[p]:.0f} from the {p}")
    return lines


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


def mouth_ways(V, caves):
    """For each wall mouth: is the way in still 2 high from its foot out 6 blocks, stepping at most 1."""
    out = []
    for k_, m in wall_mouths(caves):
        fx, fz = m["face"]
        L = math.hypot(fx, fz)
        fx, fz = fx / L, fz / L
        blocked, where, prev = 0, [], m["y"]
        for t in range(0, 6):
            x, z = int(round(m["at"][0] + fx * t)), int(round(m["at"][1] + fz * t))
            col = V.a[x - V.x0, :, z - V.z0]
            g = int(np.max(np.nonzero(col[:m["y"] + 6] != A.AIR)[0]))
            bad = abs(g - prev) > 1 or col[g + 1] != A.AIR or col[g + 2] != A.AIR or col[g] == A.STONE
            if bad:
                blocked += 1
                where.append(f"{t} out: ground {g}{' (a rock)' if col[g] == A.STONE else ''}")
            prev = g
        out.append(f"  mouth {k_} (foot {m['y']}): the way in "
                   f"{'walkable' if blocked == 0 else f'not walkable at {blocked} of 6 blocks: ' + ', '.join(where)}")
    return out


def mouth_seen(V, caves, seen):
    """How much of a mouth a player on the path sees past the rock hiding it: sight lines from the path's x, every
    `every` blocks within `reach` of the mouth's z, to the mouth's eye height."""
    m = caves["mouths"][seen["mouth"]]
    eye = np.array([m["at"][0] + 0.5, m["y"] + 2.5, m["at"][1] + 0.5])
    hits, tries = 0, 0
    for rz in range(m["at"][1] - seen["reach"], m["at"][1] + seen["reach"] + 1, seen["every"]):
        rx = seen["x"]
        top = int(V.top()[rx - V.x0, rz - V.z0])
        p = np.array([rx + 0.5, top + 2.6, rz + 0.5])
        d = np.linalg.norm(eye - p)
        hit = False
        for s in np.linspace(0, 1, int(d * 4))[1:-1]:
            q = p + (eye - p) * s
            if V.a[int(q[0]) - V.x0, int(q[1]), int(q[2]) - V.z0] == A.STONE:
                hit = True
                break
        tries += 1
        hits += hit
    return (f"  mouth {seen['mouth']} seen from {tries - hits} of {tries} places on the road beside it "
            f"(the hiding rock takes the rest)")
