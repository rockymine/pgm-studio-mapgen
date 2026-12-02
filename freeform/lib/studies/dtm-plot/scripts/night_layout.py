"""The night board's rectangle, its places and its path network, as data, and the rule that turns a path's
waypoints into the knots a person would click.

The board is Alpine Mining's footprint made even: 94 across (x -47..46) and 512 long (z -256..255), one half
(z 0..255) built and turned 180 degrees about the 2x2 centre (x -1..0, z -1..0), so (x, z) -> (-1 - x, -1 - z).
Heights are the places' heights, chosen from Alpine Mining II's (spawn 30, hill monument 43, river monument 24,
lake 8); see `night/NOTES.md`.
"""
from __future__ import annotations

import math

import numpy as np

X0, X1 = -47, 46          # across
Z0, Z1 = 0, 255           # the built half, along; the centre is at z -0.5
FLOOR = 4                 # the base the lofts stack down onto
LAKE_Y = 8

# places (x, y, z): the heights are the decisions of step 3
SPAWN = (-36, 30, 165)
HILL_MON = (-22, 40, 186)
RIVER_MON = (6, 24, 104)
PEAK = (-28, 63, 236)          # the back mountain, in the corner behind the spawn
SPRING = (14, 38, 214)
LAKE = dict(cx=0, cz=0, rx=30, rz=30)      # the middle lake, half of it on this half
POI = {
    "lookout": (-40, 27, 74),     # a knoll at the west edge over the middle
    "house": (38, 31, 118),       # a house on the east flank
    "enchanting": (-8, 35, 228),  # the room at the back, as Alpine Mining II's broadcast sends players
    "hamlet": (-20, 13, 44),      # by the lake
}

# the river's knots, clicked down the valley (x, y, z): y is the surface the carve starts from
RIVER = [(14, 38, 214), (18, 34, 196), (14, 31, 178), (20, 28, 160), (16, 26, 142), (19, 25, 124),
         (16, 23, 108), (21, 20, 92), (14, 17, 76), (17, 14, 60), (9, 11, 44), (6, 9, 30)]


# ---------------------------------------------------------------- the knot rule

def meander_knots(waypoints, seed=0, spacing=(8, 14), offset=(1.5, 4.5), run=(1, 2), shelf=0.6, fixed=()):
    """Waypoints (x, y, z) -> knots, by the rule the night notes state:

    1. between consecutive waypoints, knots are spaced by draws from `spacing` (Alpine Mining II: median 10,
       p25 8, p75 16), the leg split evenly into that many intervals;
    2. each inner knot is pushed square off the leg by a draw from `offset`, on one side for a run of
       `run` knots, then the other: the curve bends both ways, unevenly; the push fades to nothing at a waypoint;
    3. heights come in shelves: a share `shelf` of the leg's intervals is level and the rise is spent in the
       rest, so the path holds a level, climbs, holds again;
    4. waypoint indices in `fixed` are passed exactly (a monument's seat, a bridge).
    """
    rng = np.random.default_rng(seed)
    W = [np.asarray(w, float) for w in waypoints]
    out = [W[0]]
    side = rng.choice([-1, 1])
    left = int(rng.integers(run[0], run[1] + 1))
    for a, b in zip(W[:-1], W[1:]):
        d = np.array([b[0] - a[0], b[2] - a[2]])
        L = float(np.hypot(*d))
        n = max(1, int(round(L / rng.uniform(*spacing))))
        u = d / (L or 1)
        perp = np.array([-u[1], u[0]])
        # which intervals climb
        steps = np.zeros(n)
        climbing = rng.random(n) >= shelf
        if not climbing.any():
            climbing[rng.integers(n)] = True
        steps[climbing] = rng.uniform(0.6, 1.4, climbing.sum())
        steps = steps / steps.sum() * (b[1] - a[1])
        y = a[1] + np.concatenate([[0], np.cumsum(steps)])
        for k in range(1, n):
            f = k / n
            fade = min(1.0, 3 * min(f, 1 - f) + 0.2)
            mag = rng.uniform(*offset) * fade * min(1.0, L / 30)
            jitter = rng.uniform(-0.25, 0.25) * L / n
            p = a[[0, 2]] + u * (f * L + jitter) + perp * side * mag
            out.append(np.array([p[0], y[k], p[1]]))
            left -= 1
            if left <= 0:
                side = -side
                left = int(rng.integers(run[0], run[1] + 1))
        out.append(b)
    K = np.array(out)
    K[:, 0] = np.clip(K[:, 0], X0 + 4, X1 - 4)
    return np.round(K).astype(int)


# ---------------------------------------------------------------- the network

def network(seed=0, **kw):
    """The main paths first, then the offshoots, each with its knots: [(name, kind, width, knots)]."""
    s = seed
    # the main road: spawn, the river monument (passing within 8 of it, on its river side), along the river's west
    # bank to the lake's west shore and on along the edge to the centre line
    main = meander_knots([SPAWN, (-18, 28, 140), (RIVER_MON[0] - 6, 24, RIVER_MON[2] + 2), (2, 18, 74),
                          (-26, 11, 34), (-40, 10, 2)], seed=s, **kw)
    hill = meander_knots([SPAWN, (-30, 34, 176), (HILL_MON[0] + 2, 40, HILL_MON[2] - 6)], seed=s + 1,
                         **{**kw, "spacing": (7, 11)})
    # the east road: off the main road at the spawn's foot, over the river on a bridge, down the east flank
    east = meander_knots([(-18, 28, 142), (17, 27, 150), (34, 30, 126), (30, 22, 80), (36, 14, 40), (39, 10, 2)],
                         seed=s + 2, **kw)
    spurs = [
        ("lookout", meander_knots([tuple(main[len(main) * 3 // 4]), POI["lookout"]], seed=s + 3,
                                  **{**kw, "spacing": (8, 12)})),
        ("house", meander_knots([tuple(east[len(east) // 2]), POI["house"]], seed=s + 4,
                                **{**kw, "spacing": (6, 10)})),
        ("enchanting", meander_knots([SPAWN, (-22, 33, 206), POI["enchanting"]], seed=s + 5,
                                     **{**kw, "spacing": (8, 12)})),
        ("hamlet", meander_knots([tuple(main[-3]), POI["hamlet"]], seed=s + 6, **{**kw, "spacing": (6, 10)})),
    ]
    return [("main", "main", 5, main), ("hill", "main", 4, hill), ("east", "main", 5, east)] + \
           [(n, "spur", 3, k) for n, k in spurs]


def turn(x, z):
    """The half's point under the 180-degree turn about the 2x2 centre."""
    return -1 - x, -1 - z


def bend_knots(waypoints, seed=0, kappa=(2.0, 4.0), run=(20, 50), steer=0.06, shelf=0.6, margin=5, bounds=None):
    """Waypoints (x, y, z) -> knots, by walking the path rather than pushing knots off a line:

    1. the walk's heading turns at a steady rate drawn from `kappa` (degrees per block) for a run drawn from
       `run` blocks, then the turn flips side: long bends one way, then the other (Alpine Mining II's main road
       turns 24.4 degrees per 10 blocks and changes side 2.5 times per 100);
    2. a steer of `steer` per block turns the heading toward the next waypoint, so the walk arrives;
    3. heights come in shelves between the waypoints' heights, as `meander_knots`;
    4. the knots are the fewest whose spline stays within a block of the walk: where a person would click.

    bounds(z) -> (x_min, x_max) keeps the walk on its side of something (the valley); at a bound the heading is
    turned back along it, as a person drawing the path would turn before the river.
    """
    import night_common as C
    rng = np.random.default_rng(seed)
    W = [np.asarray(w, float) for w in waypoints]
    pos = W[0][[0, 2]].copy()
    first = W[1][[0, 2]] - pos
    head = math.atan2(first[1], first[0])
    side = rng.choice([-1, 1])
    k = math.radians(rng.uniform(*kappa)) * side
    left = rng.uniform(*run)
    pts, ys = [pos.copy()], [W[0][1]]
    for a, b in zip(W[:-1], W[1:]):
        target = b[[0, 2]]
        L0 = np.hypot(*(target - a[[0, 2]]))
        n_shelf = max(1, int(L0 / 12))
        climb = rng.random(n_shelf) >= shelf
        if not climb.any():
            climb[rng.integers(n_shelf)] = True
        w = np.where(climb, rng.uniform(0.6, 1.4, n_shelf), 0.0)
        cum = np.concatenate([[0], np.cumsum(w / w.sum())])
        steps = 0
        last = b is W[-1]
        while np.hypot(*(target - pos)) > (1.5 if last else 4.0) and steps < 3 * L0 + 50:
            want = math.atan2(target[1] - pos[1], target[0] - pos[0])
            err = (want - head + math.pi) % (2 * math.pi) - math.pi
            dist = np.hypot(*(target - pos))
            fade = min(1.0, dist / 18)                    # the bend fades out near a waypoint, so the walk
            gain = steer + (1 - fade) * 0.25              # straightens in rather than circling it
            head += k * fade + gain * err
            nxt = pos + np.array([math.cos(head), math.sin(head)])
            lo, hi = (X0 + margin, X1 - margin) if bounds is None else bounds(nxt[1])
            lo, hi = max(lo, X0 + margin), min(hi, X1 - margin)
            if not lo <= nxt[0] <= hi:                    # turn back along the bound, and bend the other way
                head = math.atan2(math.sin(head), 0.0) if abs(math.sin(head)) > 0.2 else head + math.pi / 2
                k = -k
                nxt = pos + np.array([math.cos(head), math.sin(head)])
                nxt[0] = np.clip(nxt[0], lo, hi)
            pos = nxt
            f = 1 - min(np.hypot(*(target - pos)) / max(L0, 1), 1)
            ys.append(a[1] + (b[1] - a[1]) * float(np.interp(f, np.linspace(0, 1, n_shelf + 1), cum)))
            pts.append(pos.copy())
            left -= 1
            steps += 1
            if left <= 0:
                side = -side
                k = math.radians(rng.uniform(*kappa)) * side
                left = rng.uniform(*run)
        if last:
            pts.append(target.copy()); ys.append(b[1])
    P = np.array(pts)
    from scipy import ndimage as ndi
    P = np.column_stack([ndi.gaussian_filter1d(P[:, j], 3.0, mode="nearest") for j in range(2)])
    P[0], P[-1] = W[0][[0, 2]], W[-1][[0, 2]]
    chain = np.column_stack([P, ys])
    chain, _ = C.resample(chain, step=2.0)
    idx = C.fit_knots(chain[:, :2], tol=1.0)
    K = np.column_stack([chain[idx, 0], np.round(chain[idx, 2]), chain[idx, 1]])
    return np.round(K).astype(int)
