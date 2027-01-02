"""The land of one side of Jadewater, as a height for every column and as the contour polygons the layout states.

A height is the number of blocks in a column, so a player stands at y = height. Red's side is z >= 0; the studio turns it
onto Blue's. Along z = 0 the heights are their own half turn.
"""
import math
from functools import lru_cache

WATER = 3                       # the course of the water's top block
BEACH, FRONT, COURT, SPAWN = 5, 13, 14, 18
TEMPLE = (-12, 79, 12, 101)      # the made ground of the spawn temple: x0, z0, x1, z1, ends past the last block
PAGODA = (35, 76)
HUT = (-50, 75)
STAIR = (-3, 4)                 # the columns of the temple stair, x0 and one past the last
GOALS = ((-29, 56), (28, 55))

FIELD_PATH = [(-12, 72, 0), (-22, 69, 2.5), (-30, 75, 5), (-38, 73, 7), (-45, 76, 8.6)]      # the way up the rice slope
# The worn ways that the land is cut and filled for, as (x, z, height): up the pagoda's hill, and to the west goal.
WORN = {"hill": [(4, 75, 17.3), (14, 73, 17.9), (22, 68, 19.2), (29, 67, 20.6), (35, 69, 21.5)],
        "west": [(0, 66, 15.9), (-10, 62, 15.2), (-20, 58, 14.6), (-29, 56, 14.5)],
        "east": [(0, 66, 15.9), (10, 63, 15.2), (19, 58, 14.6), (28, 55, 14.5)]}
COAST = [(63, -4), (65, 12), (63, 27), (57, 37), (59, 50), (55, 60), (57, 70), (54, 81), (47, 90), (38, 99), (25, 104),
         (10, 110), (-8, 108), (-22, 106), (-36, 100), (-47, 92), (-53, 82), (-56, 72), (-59, 62), (-54, 52), (-58, 38),
         (-64, 29), (-66, 12), (-64, -4)]
GULLIES = {"west": [(-37, 27, 5), (-40, 35, 6), (-45, 41, 8.5), (-43, 48, 11.5), (-38, 53, 14)],
           "east": [(33, 27, 5), (37, 35, 6), (43, 41, 8.5), (42, 48, 11.5), (37, 53, 14)]}


def smooth(points, rounds=2):
    """A closed ring with its corners cut, so that a coast is a curve."""
    for _ in range(rounds):
        points = [at for (ax, az), (bx, bz) in zip(points, points[1:] + points[:1])
                  for at in ((.75 * ax + .25 * bx, .75 * az + .25 * bz), (.25 * ax + .75 * bx, .25 * az + .75 * bz))]
    return points


def inside(x, z, ring):
    held = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


@lru_cache(None)
def _corner(seed, i, k):
    value = math.sin(i * 127.1 + k * 311.7 + seed * 74.7) * 43758.5453
    return value - math.floor(value)


def noise(seed, x, z, scale):
    """A smooth number in 0..1, about `scale` blocks from hill to hill."""
    u, v = x / scale, z / scale
    i, k = math.floor(u), math.floor(v)
    u, v = u - i, v - k
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    near = _corner(seed, i, k) * (1 - u) + _corner(seed, i + 1, k) * u
    far = _corner(seed, i, k + 1) * (1 - u) + _corner(seed, i + 1, k + 1) * u
    return near * (1 - v) + far * v


def turned(seed, x, z, scale):
    """`noise` that is its own half turn near z = 0."""
    share = .5 * max(0, 1 - z / 10)
    return noise(seed, x, z, scale) * (1 - share) + noise(seed, -x, -z, scale) * share


def ease(value, low, high):
    """0 below `low`, 1 over `high`, a soft step between."""
    t = min(1, max(0, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def along(x, z, line):
    """The distance to a line of (x, z, height) and the height of the line there."""
    best = (1e9, 0)
    for (ax, az, ah), (bx, bz, bh) in zip(line, line[1:]):
        t = ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)
        t = min(1, max(0, t))
        best = min(best, (math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)), ah + t * (bh - ah)))
    return best


LAND = smooth(COAST)


def shore(x):
    """Where the water ends, in z: coves and tongues, and the rock that closes the lake at both ends."""
    return (21.5 + 2.6 * math.sin(x / 8.2 + .6) + 1.6 * math.sin(x / 3.9)) * (1 - ease(abs(x), 38, 49) ** 2)


def cliff(x):
    """The brink of the front terrace, in z."""
    return 36 + 3.2 * math.sin(x / 9.5 + 2.2) + 1.8 * math.sin(x / 4.1 + 1) - 3 * ease(abs(x), 46, 56)


def upland(x, z):
    """The fields over the cliff: a valley that climbs to the temple, the rice slope west of it, the pagoda's hill east."""
    valley = FRONT + .6 + 1.6 * ease(z, 42, 58) + 3.6 * ease(z, 62, 81)
    wander = 1.1 * (noise(3, x, z, 19) - .5) + .5 * (noise(4, x, z, 8) - .5)
    rows = ease(z, 57, 72) * max(0, (-x - 13) / 7.4) + ease(-x, 14, 30) * max(0, z - 69) / 18 + .9 * (noise(3, x, z, 17) - .5)
    west = 2 * math.floor(max(0, rows))
    away, step = along(x, z, FIELD_PATH)
    if away < 1.9:
        west = step
    elif west:
        valley, wander = 16.5, 0
    east = 7.2 * ease(25 + 5 * (noise(13, x, z, 12) - .5) - math.hypot((x - PAGODA[0]) * .95, z - PAGODA[1]), 0, 17)
    back = ease(z, 94, 104) * 5 * ease(abs(x), 10, 22) + ease(z, 102, 107) * 3
    knoll = 2.6 * ease(11 - math.hypot(x + 15, (z - 43) * 1.2), 0, 9)
    flat = 1 - max(ease(13 - math.hypot(x - gx, z - gz), 0, 6) for gx, gz in GOALS)
    return valley + (wander + west + east + back + knoll) * flat + (COURT + .5 - valley) * (1 - flat)


def height(x, z):
    """How many blocks stand in the column x, z of Red's side, 0 outside the land."""
    u, v = x + .5, z + .5
    if not inside(u, v, LAND):
        return 0
    bank, brink = shore(u), cliff(u)
    if v < bank:                                                    # the bed, a deeper channel and gravel bars
        bar = turned(11, u, v, 9)
        channel = abs(v - 2.5 * math.sin(u / 11) * ease(v, 0, 8)) < 5.5 + 3 * turned(12, u, v, 13)
        if bar > .74 and bank - v > 3:
            return 4
        return 2 if channel and bank - v > 3 else 3
    out = ease(abs(u), 44, 50) * (1 - ease(v, 22, 32))               # the rock that holds the lake at both ends
    low = 4.2 + 1.9 * ease(v, bank, brink - 1) + .9 * (noise(5, u, v, 7) - .5) + out * (1 + 5 * turned(6, u, v, 6))
    if v >= brink:
        ledge = brink + 3.4 * ease(noise(7, u, 0, 6), .45, .8)
        high = upland(u, v)
        low = high if v >= ledge else low + (high - low) * (.45 + .35 * noise(8, u, v, 5))
    if abs(u + 27.5) < 7 and v >= 33 + .7 * math.sin(u * 1.3):         # a whole face of rock for the mouth of the cave
        low = max(low, 12.5)
    for line in GULLIES.values():
        away, floor = along(u, v, line)
        rough = 1.2 * (noise(9, u, v, 4) - .5)
        low = min(low, floor + max(0, away - 2.3 + rough) * (1.1 + 1.6 * noise(10, u, v, 6)))
    for line in WORN.values():
        away, floor = along(u, v, line)
        if away < 7:
            slack = max(0, away - 2) * 1.1
            low = min(floor + slack, max(floor - slack, low))
    x0, z0, x1, z1 = TEMPLE
    if x0 <= x < x1 and z0 <= z < z1:
        return SPAWN
    gap = max(x0 - u, u - x1, z0 - v, v - z1)
    if gap < 7:                                                     # the land eases to the temple's ground
        low += (SPAWN + .5 - low) * (1 - ease(gap, 1, 7))
    if STAIR[0] - 1 <= x < STAIR[1] + 1 and 27 <= z < 50:            # the notch of the stair, the stair is a piece of its own
        low = BEACH if z < 44 else FRONT
    elif STAIR[0] - 4 <= x < STAIR[1] + 4 and 34 <= z < 50:
        low = FRONT
    if abs(u - HUT[0] - .5) < 5 and abs(v - HUT[1] - .5) < 5:
        low = 26
    hill = math.hypot(u - PAGODA[0] - .5, v - PAGODA[1] - .5)
    if hill < 7.5:
        low = COURT + 7.5
    return max(4, math.floor(low))


def heights():
    return {(x, z): h for x in range(-70, 70) for z in range(0, 124) if (h := height(x, z))}


def rings(columns):
    """The outlines of a set of columns along the edges of its blocks; an outline inside another is a hole."""
    edges = {}
    for x, z in columns:
        for a, b, off in (((x, z), (x + 1, z), (x, z - 1)), ((x + 1, z), (x + 1, z + 1), (x + 1, z)),
                          ((x + 1, z + 1), (x, z + 1), (x, z + 1)), ((x, z + 1), (x, z), (x - 1, z))):
            if off not in columns:
                edges.setdefault(a, []).append(b)
    while edges:
        start = next(iter(edges))
        ring, at, came = [], start, None
        while True:
            ways = edges[at]
            way = ways[0]
            if len(ways) > 1 and came:                              # at a pinch, turn right and stay with the same block
                dx, dz = at[0] - came[0], at[1] - came[1]
                way = next((w for w in ways if (w[0] - at[0], w[1] - at[1]) == (-dz, dx)), way)
            ways.remove(way)
            if not ways:
                del edges[at]
            ring.append(at)
            came, at = at, way
            if at == start:
                break
        yield [b for a, b, c in zip(ring[-1:] + ring[:-1], ring, ring[1:] + ring[:1])
               if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]) and (a[0] - b[0]) * (c[1] - b[1]) != (a[1] - b[1]) * (c[0] - b[0])]


def area(ring):
    return sum(ax * bz - bx * az for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1])) / 2


def parts(columns):
    """The separate pieces of a set of columns, joined by faces, each without holes: a piece with one is cut along its column."""
    left = set(columns)
    while left:
        todo, piece = [left.pop()], set()
        while todo:
            x, z = at = todo.pop()
            piece.add(at)
            for beside in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if beside in left:
                    left.remove(beside)
                    todo.append(beside)
        outlines = list(rings(piece))
        holes = [ring for ring in outlines if area(ring) < 0]
        if holes:
            cut = round(sum(x for x, _ in holes[0]) / len(holes[0]))
            yield from parts({at for at in piece if at[0] < cut})
            yield from parts({at for at in piece if at[0] >= cut})
        else:
            yield from outlines


def contours(columns, smallest=3):
    """Every level of the land as polygons: a level's polygon holds all columns at least that high."""
    for level in sorted(set(columns.values())):
        at = {c for c, h in columns.items() if h >= level}
        for i, ring in enumerate(parts(at)):
            if abs(area(ring)) >= smallest:
                yield f"level-{level}-{i}", level, ring
