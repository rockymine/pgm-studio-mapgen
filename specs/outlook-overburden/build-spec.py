#!/usr/bin/env python3
"""Overburden: destroy the monument between a quarry and the stone circle its stones are cut for, half turned about 0, 0.

Red holds the south. In the west a round pit goes 12 blocks down, a haul road winds once round its wall, and one monument stands on its floor.
In the east a low mound carries a circle of standing stones round the other. An adit runs from the front into the pit, a gallery from the pit
under the road to the foot of the mound. In the middle lies an old working that has filled with water.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE]
import made  # noqa: E402

LEVEL, FRONT, FLOOR, MIDDLE, KNOLL, RIDGE = 20, 15, 8, 14, 23, 28                           # top courses
PIT, CIRCLE = (-27, 64), (28, 62)                                                         # the two monuments
START = 1.0                                                                               # the angle at which the haul road leaves the rim
CEILING = 44


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def warp(angle):
    """How far the pit reaches at an angle, as a share of its mean."""
    return 1 + .07 * math.sin(2 * angle + 1) + .04 * math.sin(3 * angle + 2)


def road_at(angle):
    """The course of the haul road at an angle: once round, from the rim to the floor."""
    return LEVEL - (LEVEL - FLOOR) * min(1, ((angle - START) / math.tau % 1) / .92)


def pit(reach, angle):
    road = road_at(angle)
    return between(reach, [(10.4, FLOOR), (11.6, road), (17.4, road), (18.6, LEVEL)])


def open_ground(x, z):
    away = math.dist((x, z), CIRCLE)
    level = between(z, [(26, FRONT), (44, LEVEL), (113, LEVEL), (122, RIDGE), (134, RIDGE + 2)])
    return max(level, between(away, [(14, KNOLL), (23, LEVEL)])) if away < 23 else level


COAST = [(-38, 21), (-20, 19), (0, 21), (20, 19), (38, 21), (48, 32), (49, 46), (55, 60), (52, 76), (56, 92), (48, 108), (34, 120), (16, 126), (-6, 127), (-26, 124), (-42, 114), (-52, 98), (-51, 82),
         (-55, 64), (-50, 46), (-48, 32)]
ISLAND = [(-20, -6), (-8, -8), (10, -8), (22, -5), (20, 6), (8, 8), (-10, 8), (-22, 5)]


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def knots():
    turns = [START + math.tau * k / 44 for k in range(44)]
    for angle in (*turns, START - .03):
        for reach in (5, 10.4, 11.6, 14.5, 17.4, 18.6):
            wide = reach * warp(angle)
            yield PIT[0] + wide * math.cos(angle), PIT[1] + wide * math.sin(angle), pit(reach, angle)
    yield *PIT, FLOOR
    for reach in (0, 7, 14, 18, 23):
        for k in range(20 if reach else 1):
            x, z = CIRCLE[0] + reach * math.cos(math.tau * k / 20), CIRCLE[1] + reach * math.sin(math.tau * k / 20)
            if inside(x, z):
                yield x, z, open_ground(x, z)
    for x in range(-55, 56, 5):
        for z in (*range(21, 113, 5), 113, 117, 122, 126):
            angle = math.atan2(z - PIT[1], x - PIT[0])
            if inside(x, z) and math.dist((x, z), PIT) > 20 * warp(angle) and math.dist((x, z), CIRCLE) > 24:
                yield x, z, open_ground(x, z)


def past_the_coast(every=5, out=3):
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        steps = max(1, round(math.dist((ax, az), (bx, bz)) / every))
        for step in range(steps):
            x, z = ax + (bx - ax) * step / steps, az + (bz - az) * step / steps
            away = math.hypot(x, z - 72)
            yield x + out * x / away, z + out * (z - 72) / away, open_ground(x, z)


shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "moor", "vertices": [list(at) for at in COAST],
           "points": [[round(x, 2), round(z, 2), round(y + 1, 2)] for x, z, y in (*knots(), *past_the_coast())]},
          {"id": "island", "type": "polygon", "operation": "add", "floor": 0, "theme": "moor", "vertices": [list(at) for at in ISLAND], "height": MIDDLE + 1}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def oval(x, z, r, deep, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep, "turn": turn, **rest}


def way(radius, *points, seed=1):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .2, "seed": seed}, "vertices": [list(at) for at in points]}


modifiers = [
    {"id": "tussocks", "op": "noise", "seed": 9, "sizes": [{"cell": 12, "octaves": 2, "rise": 3}], "mask": {"areas": [oval(0, 126, 44, 8), oval(-48, 98, 7, 14), oval(52, 88, 6, 14)]}},
    {"id": "adit", "op": "tunnel", "brush": "boulder", "cover": 3, "dress": False, "seed": 4, "mouth": 3, "mask": {"areas": [way(2.7, (-30, 26, 14), (-31, 36, 11), (-28, 46, 9), (-27, 56, 9))]}},
    {"id": "gallery", "op": "tunnel", "brush": "boulder", "cover": 3, "dress": False, "seed": 5, "mouth": 3, "mask": {"areas": [way(2.7, (-18, 68, 9), (-8, 72, 9), (2, 66, 10), (8, 54, 13), (13, 42, 16), (16, 34, 18), seed=2)]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


STONE, ANDESITE, DIORITE, GRASS, DIRT = solid(1), solid(1, 5), solid(1, 3), solid(2), solid(3)
STRATA = bands("height", (STONE, 3), (DIORITE, 2), (ANDESITE, 3), ending="cycle", follow=70, reach=18)
OFF = {"enabled": False}
THEMES = {"moor": {"surface": {"material": bands("slope", (bands("depth", (GRASS, 1), (DIRT, 2)), 36), (STRATA, 54)), "depth": 3}, "wall": STRATA, "fill": STRATA, "rim": OFF}}
paint = []
styles, props, placement = {**made.ALL}, [], []


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": .5, "y": LEVEL + 1, "z": 102.5}, "yaw": 180, "protection": [{"points": [[-10, 93], [16, 93], [16, 110], [-10, 110]]}],
                "house": {"wings": [{"corners": [[-7, 97], [7, 108]]}], "style": None}, "doors": [{"edge": "north"}], "iron": [{"x": 12.5, "y": LEVEL + 1, "z": 102.5}]}],
    "destroyables": [{"owner": "red", "name": f"{name} Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": x, "y": y + 1, "z": z}, "height": {"over": 2}}
                     for name, (x, z), y in (("Quarry", PIT, FLOOR), ("Circle", CIRCLE, KNOLL))],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-38, -21], [38, -21], [38, 21], [-38, 21]]}]},
    "observer": {"point": {"x": 74, "y": 43, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 70, "y": 44, "z": -2}, "facing": "south"}, {"point": {"x": 70, "y": 44, "z": 2}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "moor", "biome": {"kind": "solid", "id": 1}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
