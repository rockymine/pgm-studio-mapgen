"""Hollows in rock: smooth noise, sets of columns, and the outline a set of columns has.

A column is `(x, z)`, the block whose corners are x, z and x + 1, z + 1. An outline runs along block corners.
"""
import math
import random


def noise(x, z, size, seed):
    """Smooth noise in -1..1 with features about `size` blocks across."""
    def corner(i, k):
        return random.Random(f"{seed}:{i}:{k}").uniform(-1, 1)
    fx, fz = x / size, z / size
    i, k = math.floor(fx), math.floor(fz)
    tx, tz = (t * t * (3 - 2 * t) for t in (fx - i, fz - k))
    near = corner(i, k) * (1 - tx) + corner(i + 1, k) * tx
    far = corner(i, k + 1) * (1 - tx) + corner(i + 1, k + 1) * tx
    return near * (1 - tz) + far * tz


def rough_disc(cx, cz, rx, rz, rough, seed, power=2.4):
    """The columns of an ellipse whose rim wanders by `rough` of its radius."""
    reach = 1 + rough
    return {(x, z)
            for x in range(math.floor(cx - rx * reach), math.ceil(cx + rx * reach) + 1)
            for z in range(math.floor(cz - rz * reach), math.ceil(cz + rz * reach) + 1)
            if (abs((x + .5 - cx) / rx) ** power + abs((z + .5 - cz) / rz) ** power) ** (1 / power)
            < 1 + rough * noise(x, z, 9, seed)}


def box(x0, z0, x1, z1):
    """The columns of a rectangle, its far edges one past the last block."""
    return {(x, z) for x in range(x0, x1) for z in range(z0, z1)}


def passage(points, width, rough, seed):
    """The columns within half of `width` of a line, its width wandering by `rough` blocks."""
    out = set()
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        steps = int(math.dist((x0, z0), (x1, z1)) * 2) + 1
        for step in range(steps + 1):
            cx, cz = x0 + (x1 - x0) * step / steps, z0 + (z1 - z0) * step / steps
            reach = width / 2 + rough * noise(cx, cz, 6, seed)
            out |= {(x, z) for x in range(math.floor(cx - reach), math.ceil(cx + reach) + 1)
                    for z in range(math.floor(cz - reach), math.ceil(cz + reach) + 1)
                    if math.dist((x + .5, z + .5), (cx, cz)) <= reach}
    return out


def rings(columns):
    """The edges of a set of columns, each as corners in order: outer edges and the edges of its holes."""
    edges = {}
    for x, z in columns:
        for beside, start, end in (((x, z - 1), (x, z), (x + 1, z)), ((x + 1, z), (x + 1, z), (x + 1, z + 1)),
                                   ((x, z + 1), (x + 1, z + 1), (x, z + 1)), ((x - 1, z), (x, z + 1), (x, z))):
            if beside not in columns:
                edges.setdefault(start, []).append(end)
    out = []
    while edges:
        start = min(edges)
        ring, at, came = [start], start, None
        while True:
            ways = edges[at]
            if came and len(ways) > 1:
                ways.sort(key=lambda to: came[0] * (to[1] - at[1]) - came[1] * (to[0] - at[0]))
            to = ways.pop()
            if not ways:
                del edges[at]
            came, at = (to[0] - at[0], to[1] - at[1]), to
            if at == start:
                break
            ring.append(at)
        out.append([ring[i] for i in range(len(ring))
                    if (ring[i][0] - ring[i - 1][0]) * (ring[(i + 1) % len(ring)][1] - ring[i][1])
                    != (ring[i][1] - ring[i - 1][1]) * (ring[(i + 1) % len(ring)][0] - ring[i][0])])
    return out


def pieces(columns):
    """The connected parts of a set of columns, the largest first."""
    left, out = set(columns), []
    while left:
        part, edge = set(), [left.pop()]
        while edge:
            x, z = edge.pop()
            part.add((x, z))
            for beside in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if beside in left:
                    left.remove(beside)
                    edge.append(beside)
        out.append(part)
    return sorted(out, key=len, reverse=True)


def outlines(columns):
    """Closed lines that together cover a set of columns, parted through every hole so that none of them has one."""
    out = []
    for part in pieces(columns):
        outer, *holes = sorted(rings(part), key=min)
        if not holes:
            out.append(outer)
            continue
        middle = sum(x for x, _ in holes[0]) // len(holes[0])
        out += outlines({c for c in part if c[0] < middle}) + outlines({c for c in part if c[0] >= middle})
    return out


def depths(columns, most=12):
    """How many blocks each column lies from the edge of its set, 1 at the edge, up to `most`."""
    out, left = {}, set(columns)
    for step in range(1, most):
        edge = {(x, z) for x, z in left if any((x + i, z + k) not in left for i in (-1, 0, 1) for k in (-1, 0, 1))}
        out.update(dict.fromkeys(edge, step))
        left -= edge
    return {**out, **dict.fromkeys(left, most)}
