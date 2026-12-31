#!/usr/bin/env python3
"""Rootfall: rage, everybody against everybody, in a wood where one of the giants has fallen across a ravine. Nothing is mirrored.

The ground is one mesh from `height`. North is z < 0. The fallen trunk runs from the stump in the north west to its crown in
the south east, and a player walks through it, along its back and under it.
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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "write"))
from paint_rules import cave_rules  # noqa: E402
from paint_rules import theme_rules  # noqa: E402
from paint_rules import AIR_ABOVE, clear_of, drawn, plant  # noqa: E402

FLOOR, BED, WATER = 20, 8, 10                                                           # top courses: the wood, the ravine, its stream
STUMP, NORTH_HOUSE, SOUTH_HOUSE, TOWER, CAMP = (-32, -27), (-36, 8), (-36, 46), (6, -46), (43, -2)


# ---------------------------------------------------------------- the ground

RAVINE = [(66, -40), (50, -35), (36, -28), (20, -14), (0, 3), (-16, 18), (-36, 27), (-50, 30), (-66, 27)]
WAYS = [(35, -14), (-24, 9), (-10, 33), (46, -48), (10, -16)]                           # where a bank is gentle enough to walk
RAMPS = [([(-22, -42, 20), (-13, -46, 25), (0, -47, 34)], 3), ([(52, -50, 20), (42, -48, 26), (30, -45, 34)], 3)]


def smooth(low, high, value):
    t = max(0, min(1, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def along(line, x, z):
    """How far a place is from a line, and how far along it, with a third number of the line's points carried over."""
    best, gone = (1e9, 0, None), 0
    for a, b in zip(line, line[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)))
        far = math.hypot(x - a[0] - t * dx, z - a[1] - t * dz)
        if far < best[0]:
            best = far, gone + t * math.hypot(dx, dz), a[2] + t * (b[2] - a[2]) if len(a) > 2 else None
        gone += math.hypot(dx, dz)
    return best


def hill(x, z, at_x, at_z, reach):
    return math.exp(-((x - at_x) ** 2 + (z - at_z) ** 2) / reach ** 2)


def flat(x, z):
    """1 where something stands or lies that wants level ground."""
    trunk = 1 - smooth(9, 14, along([(-22, -18), (38, 40)], x, z)[0])
    return max([trunk] + [1 - smooth(r, r + 6, math.hypot(x - a, z - b)) for (a, b), r in ((STUMP, 13), (NORTH_HOUSE, 7), (SOUTH_HOUSE, 7), (CAMP, 18))])


def height(x, z):
    """The top course of the ground at a place."""
    roll = 1.5 * math.sin(x / 9 + 1) * math.cos(z / 11) + 1.1 * math.sin((x + 2 * z) / 13)
    wild = roll + 9 * hill(x, z, -54, -8, 11) + 7 * hill(x, z, 54, 50, 12) + 6 * hill(x, z, 58, 18, 9) + 5 * hill(x, z, -52, -54, 13) - 6 * hill(x, z, 4, 47, 11) + 4 * hill(x, z, -14, 58, 8)
    ground = FLOOR + wild * (1 - flat(x, z))
    rock = math.hypot((x - 14) / 21, (z + 45) / 13) + .07 * math.sin(x / 3) + .05 * math.cos(z / 2.5)
    ledge = math.hypot((x - 16) / 25, (z + 42) / 16) + .06 * math.sin(x / 4)
    ground = max(ground, FLOOR + 6 * smooth(1.1, .97, ledge) if z > -44 else ground, FLOOR + 14 * smooth(1.12, .95, rock) + roll * .4 * smooth(1, .8, rock))
    for line, wide in RAMPS:
        far, _, level = along(line, x, z)
        ground = max(ground, level - 1.4 * max(0, far - wide))
        if far < wide + 1:
            ground = level
    far, gone, _ = along(RAVINE, x, z)
    steep = 3 - 2.3 * max(math.exp(-((x - a) ** 2 + (z - b) ** 2) / 81) for a, b in WAYS)
    bars = 3.2 * smooth(.1, .8, math.sin(gone / 7))                                     # gravel that stands out of the stream
    ends = 7 * smooth(50, 58, abs(x))
    return min(ground, BED + bars + ends + steep * max(0, far - 4.5 - 1.2 * math.sin(gone / 5)))


def coast(turn):
    c, s = math.cos(turn), math.sin(turn)
    reach = 59 / (abs(c) ** 5 + abs(s) ** 5) ** .2 - 1.6 + 1.6 * math.sin(7 * turn) + 1.1 * math.sin(17 * turn + 2)
    return [round(max(-60, min(60, reach * c)), 1), round(max(-60, min(60, reach * s)), 1)]


land = {"id": "wood", "type": "polygon", "operation": "add", "floor": 0, "theme": "wood", "vertices": [coast(math.tau * n / 90) for n in range(90)],
        "points": [[x, z, round(height(x, z) + 1, 2)] for x in range(-66, 67, 3) for z in range(-66, 67, 3)]}
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [land]}}]}


def way(name, radius, *points, seed=1, **rest):
    return {"id": name, "op": "tunnel", "brush": "boulder", "cover": 2, "seed": seed, **rest,
            "mask": {"areas": [{"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .22, "seed": seed}, "vertices": [list(at) for at in points]}]}}


modifiers = [
    way("den", 4, (4, -42, 20), (12, -43, 20), (22, -42, 20), seed=5),
    way("den-west", 2.5, (-12, -36, 21), (-4, -39, 20), (5, -42, 20), seed=6, mouth=3),
    way("den-ravine", 2.5, (19, -17, 11), (19, -26, 14), (17, -35, 18), (16, -42, 20), seed=7, mouth=3),
    way("den-east", 2.5, (40, -40, 20), (31, -42, 20), (21, -42, 20), seed=8, mouth=3),
    {"id": "den-shaft", "op": "shaft", "floor": 20, "ladder": True, "mask": {"areas": [{"type": "ellipse", "center_x": 24, "center_z": -44, "radius": 1.5, "radius_z": 1.5}]}},
    way("rootway", 2.5, (-9, 11, 11), (-18, 2, 12), (-30, -6, 14), (-42, -10, 17), (-51, -21, 21), seed=9, mouth=3),
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


GRASS, DIRT, COARSE, PODZOL, GRAVEL = solid(2), solid(3), solid(3, 1), solid(3, 2), solid(13)
STONE, ANDESITE, COBBLE, MOSSY = solid(1), solid(1, 5), solid(4), solid(48)
SLATE, CLAY = solid(159, 9), solid(82)                                                  # cyan stained clay, which is grey
ROCK = bands("height", (cell(4, 4, STONE, STONE, ANDESITE), 3), (SLATE, 2), (cell(6, 3, STONE, COBBLE, STONE), 3), (SLATE, 1), (ANDESITE, 2), (cell(5, 3, STONE, ANDESITE), 2), (SLATE, 1)) | {"follow": 40, "reach": 16}
ROCK["stack"]["ending"] = "cycle"
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
THEMES = {"wood": theme_rules(ROCK, ROCK, bands("slope", (TURF, 38), (cell(3, 3, COARSE, DIRT, STONE), 9), (ROCK, 43)), 3)}


def line(radius, *points, seed=2):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": max(8, radius), "share": .3, "seed": seed}, "vertices": [[x + .5, z + .5] for x, z in points]}


def round_(x, z, wide, deep):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep}


GENTLE = {"kind": "slope", "to": 36}
TRAIL = cell(21, 2, COARSE, GRAVEL, COARSE)
paint = [
    *cave_rules("den-shaft"),
    {"id": "needles", "material": PODZOL, "masks": [GENTLE, {"kind": "noise", "seed": 4, "scale": 11, "from": .58}]},
    {"id": "rotten-ground", "material": cell(8, 2, PODZOL, COARSE, PODZOL), "outline": line(10, (-18, -14), (36, 38)), "masks": [GENTLE, {"kind": "noise", "seed": 9, "scale": 5, "from": .35}]},
    {"id": "hollow", "material": cell(12, 3, solid(110), PODZOL, solid(110)), "outline": round_(4, 47, 12, 10), "masks": [GENTLE]},
    {"id": "saw-dust", "material": cell(13, 2, COARSE, GRAVEL, DIRT), "outline": round_(43, 0, 13, 13), "masks": [GENTLE, {"kind": "noise", "seed": 6, "scale": 6, "from": .3}]},
    *[{"id": f"trail-{name}", "material": TRAIL, "masks": [{"kind": "slope", "to": 48}], "outline": line(1.6, *points, seed=n + 3)} for n, (name, points) in enumerate({
        "rock-west": ((-20, -16), (-22, -42), (-13, -46), (0, -47), (14, -46), (30, -45), (42, -48), (52, -50)),
        "west": ((-20, -16), (-44, -14), (-50, 0), (-46, 14), (-28, 12), (-20, -2), (-20, -16)),
        "camp": ((43, -2), (35, -14), (30, -22)), "east": ((43, -2), (50, 14), (52, 34), (46, 50), (28, 54), (4, 47)),
        "south": ((4, 47), (-14, 46), (-30, 48), (-50, 48), (-54, 40)), "ford": ((-24, 9), (-16, 18), (-10, 33), (-14, 46)), "crown": ((22, 4), (43, -2)),
    }.items())],
    {"id": "stream-bed", "material": cell(14, 3, GRAVEL, CLAY, GRAVEL), "outline": line(6, *RAVINE[1:-1]), "masks": [{"kind": "slope", "to": 40}]},
    {"id": "ravine-moss", "material": cell(16, 2, MOSSY, COBBLE, MOSSY), "outline": line(17, *RAVINE), "masks": [{"kind": "slope", "from": 40}, {"kind": "noise", "seed": 11, "scale": 6, "from": .55}]},
    {"id": "den-moss", "material": cell(17, 2, MOSSY, COARSE, MOSSY), "masks": [{"kind": "blocks", "of": "den", "side": "around", "within": 1}, {"kind": "noise", "seed": 12, "scale": 5, "from": .55}]},
    {"id": "shore", "material": cell(15, 3, GRAVEL, GRAVEL, CLAY), "masks": [{"kind": "blocks", "blocks": ["water"], "of": "stream", "side": "around", "within": 3}]},
    {"id": "shore-far", "material": GRAVEL, "masks": [{"kind": "blocks", "blocks": ["water"], "of": "stream", "side": "around", "within": 6}, {"kind": "height", "to": WATER + 4}, {"kind": "noise", "seed": 7, "scale": 5, "from": .5}, {"kind": "depth", "to": 1}]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def many(style, *places):
    return [recipe(f"{style}-{n}", x, z, style, turn=90 * (n % 4)) for n, (x, z) in enumerate(places)]


GROUND = {"at": FLOOR + 1}
styles = {**made.ALL, "rock": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 2.4, "rock": cell(51, 2, STONE, COBBLE, ANDESITE)},
          "rock-low": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 1.6, "rock": cell(52, 2, STONE, COBBLE, ANDESITE)}}
props = [
    {"id": "stream", "kind": "fluid", "fluid": "water", "shape": "basin", "level": WATER, "outline": {"type": "polygon", "vertices": [[x, z - 10] for x, z in RAVINE[1:-1]] + [[x, z + 10] for x, z in RAVINE[-2:0:-1]]}},
    recipe("giant", *made.MIDDLE, height={"at": made.FOOT}), recipe("stump", *STUMP, height=GROUND),
    recipe("tree-house-north", *NORTH_HOUSE, "tree-house", turn=180, height=GROUND), recipe("tree-house-south", *SOUTH_HOUSE, "tree-house", height=GROUND),
    recipe("rope-bridge", -36, 15, turn=90, height={"at": FLOOR + 12}),
    recipe("watchtower", *TOWER),
    recipe("cabin", 47, -8, turn=90), recipe("cabin-south", 38, 10, "cabin", turn=0), recipe("sawmill", 36, -3, turn=90),
    recipe("stack-saw", 29, 5, "stack", turn=90), recipe("stack-yard", 42, 1, "stack"), recipe("stack-low", 26, 0, "stack-low"), recipe("tent-red", 46, 20), recipe("tent-green", 47, 14, turn=90), recipe("fire", 40, -16),
    *many("giant-tall", (-50, -34), (-9, -28), (49, -19), (-50, 15), (27, 53), (49, 29)),
    *many("giant-wide", (-31, -49), (22, -50), (12, 32)),
    *many("spruce", (-19, -37), (-44, 3), (-22, 40), (-28, 54), (16, 43), (-14, 35)),
    *many("spruce-low", (-12, -20), (-22, -46), (-5, 36), (36, 50), (53, -8), (-27, -1), (12, 54), (-53, -25), (40, 18), (-36, 55), (28, -6), (-54, -4), (50, -46), (-49, 44)),
    *many("red-high", (0, 44), (-44, -34)), *many("red-low", (8, 54), (-20, -30), (-6, 46)), *many("brown-high", (10, 45), (-38, -44)), *many("brown-low", (3, 52), (13, 50), (-30, -12), (-44, -20)),
    *[{"id": f"rock-{n}", "kind": "boulder", "x": x, "z": z, "turn": 90 * (n % 4), "recipe": style} for n, (x, z, style) in enumerate((
        (-18, 8, "rock"), (14, -22, "rock"), (30, -14, "rock-low"), (-1, 22, "rock"), (44, 46, "rock"), (8, -35, "rock-low"), (4, -54, "rock"), (-40, -6, "rock-low"), (-20, 50, "rock-low")))],
    *[recipe(f"lamp-{n}", x, z, "lamp", height={"at": y}) for n, (x, z, y) in enumerate(((9, -46, 20), (19, -39, 20), (0, -38, 20), (33, -39, 20), (-29, -9, 14), (-45, -11, 18), (-9, -9, 21), (13, 18, 21), (26, 26, 21)))],
    recipe("lookout", -2, 74, height={"at": 46}),
]
CLOSE = [thing["id"] for thing in props if thing["kind"] is None]
placement = [{"id": "piece back from house", "for": CLOSE, "masks": []}]


# ---------------------------------------------------------------- how it is played

FLOWERS = {"kind": "cell", "seed": 88, "cellSize": 1, "jitter": 0, "warp": 0, "palette": [solid(38), solid(37), solid(38, 1), solid(38, 8)]}
FERNS = {"type": "rectangle", "min_x": -60, "max_x": 60, "min_z": -60, "max_z": 60}
OPEN = [drawn(17, .2952), clear_of("tree"), clear_of("boulder")]
TALL = [drawn(61, .12), *OPEN[:1], AIR_ABOVE, clear_of("goal", "across", 4), *OPEN[1:]]
paint += [
    plant("ferns-mushrooms", {"kind": "cell", "seed": 52, "cellSize": 1, "jitter": 0, "warp": 0, "palette": [solid(39), solid(39), solid(40)]},
          FERNS, drawn(51, .05), *OPEN, on=("mycelium", "podzol")),
    plant("ferns-large-ferns", solid(175, 3), FERNS, TALL[0], drawn(62, .55), *TALL[1:]),
    plant("ferns-tall-grass", solid(175, 2), FERNS, *TALL),
    plant("ferns-flowers", FLOWERS, FERNS, drawn(33, .00022), *OPEN),
    plant("ferns-ferns", solid(31, 2), FERNS, drawn(21, .55), *OPEN),
    plant("ferns-grass", solid(31, 1), FERNS, *OPEN),
]

intent = {
    "symmetry": {"mode": "none", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "players", "name": "Players", "color": "red"}],                    # a stand-in: match.py writes the map without teams
    "maxPlayers": 32,
    "spawns": [{"id": "camp-bed", "team": "players", "point": {"x": 49, "y": FLOOR + 1, "z": 9}, "yaw": 270}],   # its red pad is the blanket by the tents
    "rage": True, "killPoints": 1, "timeLimit": {"duration": "8m", "result": "score"}, "respawn": {"auto": True, "delay": "1s"}, "killHeight": -4,
    "observer": {"point": {"x": -2, "y": 46, "z": 74}, "yaw": 180, "signHolders": [{"point": {"x": -2, "y": 47, "z": 78}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "wood", "biome": {"kind": "solid", "id": 4}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "pieces": made.kinds(props, styles), "placement": placement},
    "roomStyles": {"spawn": None}, "authors": ["Opus 5.6"], "created": "2026-12-27",
    "kits": [{"library": "rage", "id": "spawn-kit"}],
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
