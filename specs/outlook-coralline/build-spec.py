#!/usr/bin/env python3
"""Coralline: capture the wool on a sea bed without water. Two teams, one wool each, in a shrine at the end of a reef behind the base.

The board is its own half turn about 0, 0, and everything is written for the red team at z > 0. A chasm splits each base into two lanes. The wool lies
behind a wall in the south west, and a small reef beside it gives a second way in over the void.
"""
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "sculpt")]
import layers as sculpt  # noqa: E402
import made  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "write"))
from paint_rules import theme_rules  # noqa: E402

TOP = 14                                                                                # the top course where a player stands level
SPAWN, WOOL = (42, 76), (-30, 114)
CHASM = (-18, 18, 34, 56)
LEVELS = ((*SPAWN, 9, 13), (38, 37, 4, 9), (-30, 38, 9, 14))                           # flat places: centre, flat reach, eased reach
KNOLLS = ((-40, 60, 9, 3), (44, 46, 8, 3), (-3, 65, 8, 2), (0, 25, 12, 2), (54, 60, 8, 3), (-42, 26, 8, 2.5), (43, 24, 8, 2.5))


# ---------------------------------------------------------------- the ground

def smooth(low, high, value):
    t = max(0, min(1, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def height(x, z):
    """The top course of the sea bed: dunes that run across, knolls, and flats where a thing stands."""
    ground = TOP + 1.1 * math.sin(z / 5.5 + 1.3 * math.sin(x / 13)) + .8 * math.sin(x / 9 + z / 17)
    for a, b, reach, rise in KNOLLS:
        ground += rise * max(0, 1 - ((x - a) ** 2 + (z - b) ** 2) / reach ** 2) ** 1.3
    for a, b, flat, eased in LEVELS:
        ground += (TOP - ground) * smooth(eased, flat, math.hypot(x - a, z - b))
    lane = smooth(82, 90, z) * smooth(-10, -18, x)                                      # the lane to the shrine and the shrine's own ground lie level
    return ground + (TOP - ground) * lane


SHORE = [(36, 16), (45, 24), (45, 38), (49, 50), (59, 58), (62, 74), (57, 88), (42, 96), (24, 97)]
SHORE_BACK = [(24, 82), (16, 73), (4, 74), (-12, 74), (-20, 78), (-22, 84)]
SHRINE = [(-22, 122), (-38, 122), (-38, 86)]
SHORE_WEST = [(-41, 76), (-47, 62), (-44, 48), (-47, 32)]


def ragged(points, seed):
    """A line of points with a wandering coast between them."""
    draw, out = random.Random(seed), []
    for (a, b), (c, d) in zip(points, points[1:]):
        far = math.hypot(c - a, d - b)
        count = max(1, round(far / 4))
        for n in range(count):
            t, off = n / count, draw.uniform(-1, 1) if n else 0
            out.append([round(a + (c - a) * t - (d - b) / far * off, 1), round(b + (d - b) * t + (c - a) / far * off, 1)])
    return out + [list(points[-1])]


def isle(name, at, long, wide, seed):
    """A small reef, highest in its middle."""
    rim = []
    for n in range(28):
        turn = math.tau * n / 28
        reach = 1 + .07 * math.sin(3 * turn + seed) + .05 * math.sin(5 * turn + 2 * seed)
        rim.append([round(at[0] + long * reach * math.cos(turn), 1), round(at[1] + wide * reach * math.sin(turn), 1)])
    return mesh(name, rim, lambda x, z: TOP + 1 - 1.6 * min(1.4, ((x - at[0]) / long) ** 2 + ((z - at[1]) / wide) ** 2))


def mesh(name, rim, course):
    xs, zs = [p[0] for p in rim], [p[1] for p in rim]
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "theme": "bed", "vertices": rim,
            "points": [[x, z, round(course(x, z) + 1, 2)] for x in range(math.floor(min(xs)) - 4, math.ceil(max(xs)) + 5, 2) for z in range(math.floor(min(zs)) - 4, math.ceil(max(zs)) + 5, 2)]}


base = [[-36, 16]] + ragged(SHORE, 3) + ragged(SHORE_BACK, 7) + [list(p) for p in SHRINE] + ragged([*SHORE_WEST, (-36, 16)], 5)[:-1]                              # straight where a build zone meets it
bed = [
    mesh("bed", base, height),
    {"id": "chasm", "type": "rectangle", "operation": "subtract", "min_x": CHASM[0], "max_x": CHASM[1], "min_z": CHASM[2], "max_z": CHASM[3]},
    isle("middle-reef", (0, 0), 11, 6, 1), isle("side-reef", (33, -2), 8, 5, 2), isle("back-reef", (0, 90), 8, 7, 4),
]


# ---------------------------------------------------------------- materials

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *stack):
    return {"kind": "banded", "axis": axis, "stack": {"ending": "hold", "bands": [{"material": material, "thickness": thick} for material, thick in stack]}}


SAND, SANDSTONE, SMOOTH, GRAVEL, CLAY = solid(12), solid(24), solid(24, 2), solid(13), solid(82)
PRISM, BRICK, DARK, CYAN, BLUE = solid(168), solid(168, 1), solid(168, 2), solid(159, 9), solid(159, 3)


def beds(seed, size, *rows):
    """Layers that follow the ground and run into each other: one pattern of cells goes through all of them, and each cell changes its block at a depth of its own."""
    return bands("depth", *((cell(seed, size, *palette, rise=3), thick) for thick, *palette in rows))


ROCK = beds(5, 5, (1, SANDSTONE, PRISM, SANDSTONE, SMOOTH, SAND), (1, PRISM, PRISM, SANDSTONE, SMOOTH, SANDSTONE), (1, PRISM, PRISM, SANDSTONE, PRISM, SANDSTONE), (1, PRISM, CYAN, PRISM, PRISM, SANDSTONE),
            (2, DARK, CYAN, PRISM, PRISM, PRISM), (2, DARK, CYAN, DARK, PRISM, CYAN), (30, DARK, CYAN, DARK, DARK, CYAN))
THEMES = {"bed": theme_rules(ROCK, ROCK, SAND, 3)}


def round_(x, z, wide, deep=None):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep or wide}


def line(radius, *points, seed=2):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": 8, "share": .25, "seed": seed}, "vertices": [[x, z] for x, z in points]}


paint = [
    {"id": "ripples", "material": SMOOTH, "masks": [{"kind": "noise", "seed": 4, "scale": 5, "from": .68}]},
    {"id": "gravel", "material": GRAVEL, "masks": [{"kind": "noise", "seed": 9, "scale": 9, "from": .76}]},
    {"id": "clay", "material": CLAY, "masks": [{"kind": "noise", "seed": 17, "scale": 7, "from": .82}]},
    *[{"id": f"knoll-{n}", "material": cell(20 + n, 3, PRISM, SANDSTONE, SMOOTH, SAND), "outline": round_(a, b, reach * .75), "masks": [{"kind": "noise", "seed": 30 + n, "scale": 4, "from": .42}]} for n, (a, b, reach, _) in enumerate(KNOLLS)],
    {"id": "way", "material": cell(11, 3, SMOOTH, SAND, SANDSTONE, SMOOTH), "outline": line(2.2, (42, 66), (32, 56), (30, 40), (28, 22), seed=3), "masks": []},
    {"id": "way-west", "material": cell(12, 3, SMOOTH, SAND, SANDSTONE, SMOOTH), "outline": line(2.2, (34, 66), (14, 66), (-14, 66), (-27, 72), (-30, 88), (-30, 104), seed=6), "masks": []},
    {"id": "shrine-floor", "material": cell(13, 3, SMOOTH, SANDSTONE, SMOOTH), "outline": {"type": "rectangle", "min_x": -38, "max_x": -22, "min_z": 104, "max_z": 122}, "masks": []},
    {"id": "shell-floor", "material": cell(14, 3, SMOOTH, SAND), "outline": round_(SPAWN[0], SPAWN[1] - 1, 8, 9), "masks": []},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


REACH = {"staghorn": 4, "brain": 4, "table": 5, "tubes": 3, "fan": 5, "weed": 4, "sponge": 3, "clam": 5}
GARDENS = [                                                                              # a garden: its middle, how far it spreads, what it grows, the largest first
    ((-42, 27), 9, ("table-magenta", "weed-tall", "brain-yellow", "staghorn-pink", "sponge", "tubes-purple")),
    ((42, 26), 9, ("staghorn-orange", "weed-mid", "brain-pink", "fan-magenta", "tubes-yellow", "weed-low")),
    ((-41, 60), 9, ("table-orange", "weed-tall", "tubes-blue", "staghorn-purple", "brain-lime", "weed-low", "sponge")),
    ((50, 54), 8, ("table-blue", "weed-mid", "staghorn-pink", "brain-yellow", "sponge")),
    ((-3, 25), 9, ("brain-yellow", "fan-red", "weed-low", "staghorn-red", "tubes-yellow")),
    ((0, 63), 8, ("staghorn-purple", "brain-pink", "weed-low", "tubes-blue")),
    ((56, 64), 7, ("weed-tall", "staghorn-orange", "brain-lime")), ((57, 81), 7, ("table-magenta", "weed-mid")),
    ((30, 85), 6, ("staghorn-red", "weed-tall", "brain-yellow")), ((44, 90), 4, ("weed-mid", "fan-magenta")),
    ((-22, 62), 6, ("staghorn-orange", "sponge", "weed-low")), ((22, 62), 5, ("clam", "weed-low")),
    ((-36, 75), 5, ("weed-tall", "fan-red")), ((33, -2), 5, ("staghorn-pink", "weed-low")), ((0, 90), 5, ("weed-mid", "brain-pink")),
    ((16, 22), 5, ("table-blue", "sponge")),
]
FIXED = [recipe("shell", *SPAWN, room="spawn-red", height={"at": TOP + 1}), recipe("shrine", *WOOL, room="wool-red-red", height={"at": TOP + 1}),
         recipe("wreck", -31, 39), recipe("anchor", 38, 37, turn=90), recipe("arch", 0, 0)]


def inside(x, z, rim):
    held = False
    for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
        if (b > z) != (d > z) and x < (c - a) * (z - b) / (d - b) + a:
            held = not held
    return held


def dry(x, z, reach):
    """Whether a foot of this reach stands on ground, off the chasm and clear of the ways."""
    for n in range(8):
        a, b = x + reach * math.cos(math.tau * n / 8), z + reach * math.sin(math.tau * n / 8)
        if CHASM[0] - 1 < a < CHASM[1] + 1 and CHASM[2] - 1 < b < CHASM[3] + 1:
            return False
        if not any(inside(a, b, shape["vertices"]) for shape in bed if shape["type"] == "polygon"):
            return False
    ways = [((42, 66), (32, 56)), ((32, 56), (30, 40)), ((30, 40), (28, 22)), ((34, 66), (-14, 66)), ((-14, 66), (-27, 72)), ((-27, 72), (-30, 88))]
    for (a, b), (c, d) in ways:
        t = max(0, min(1, ((x - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        if math.hypot(x - a - t * (c - a), z - b - t * (d - b)) < reach * .7 + 2:
            return False
    return True


def planted():
    """The gardens: each kind takes the first free place out from the middle of its garden."""
    draw, taken, out = random.Random(12), [(-31, 39, 11), (38, 37, 5), (42, 76, 13), (42, 64, 9), (42, 55, 9), (42, 48, 6), (0, 0, 9), (-30, 104, 9)], []
    for garden, ((a, b), spread, kinds) in enumerate(GARDENS):
        for kind in kinds:
            reach = REACH[kind.split("-")[0]] - (kind in ("weed-low", "brain-lime", "brain-pink"))
            for tries in range(400):
                far, turn = spread * math.sqrt(tries / 400), draw.random() * math.tau
                x, z = round(a + far * math.cos(turn)), round(b + far * math.sin(turn))
                if dry(x, z, reach * .95) and all(math.hypot(x - c, z - d) > (reach + e) * .82 for c, d, e in taken):
                    taken.append((x, z, reach))
                    out.append(recipe(f"{kind}-{garden}", x, z, kind, turn=draw.choice((0, 90, 180, 270))))
                    break
    return out


props = [recipe("howdah", 0, 0, height={"at": 64}, mirrors=False), *FIXED, *planted()]                                        # those who watch stand in the howdah


# ---------------------------------------------------------------- what swims

def stripes(first, *marks):
    """A skin of one colour with bands across, each `(from, to, colour)` along the fish."""
    return lambda u, v: next((name for low, high, name in marks if low <= u < high), first)


clown = stripes("w-orange", (-.95, -.75, "w-white"), (-.2, .1, "w-white"), (.38, .55, "w-white"), (-1.3, -1.15, "w-black"))
tang = lambda u, v: "w-yellow" if u < -1 else "w-black" if abs(v - .25) < .2 and -.7 < u < .3 else "w-blue"
lemon = lambda u, v: "w-white" if u < -.95 else "w-yellow"
angel = stripes("w-yellow", (-.6, -.35, "w-black"), (0, .2, "w-black"), (.5, .68, "w-black"), (-1.3, -1, "w-white"))
parrot = lambda u, v: "w-pink" if u < -.95 or v > .75 else "w-lime" if v < -.35 else "w-cyan"
royal = lambda u, v: "w-purple" if u > 0 else "w-yellow"
SWIM = {
    "fish": [
        made.posed(made.fish(6, 3.4, 1.9, clown), (-14, 41, 30), 25, 13), made.posed(made.fish(5, 2.8, 1.6, clown), (-3, 45, 38), 35, 11),
        made.posed(made.fish(7, 4.6, 1.8, tang), (22, 42, 48), 160, 14), made.posed(made.fish(5, 5, 1.4, angel), (4, 39, 62), 60, 12),
        made.posed(made.fish(8, 5, 2.4, parrot), (-58, 27, 78), 70, 16), made.posed(made.fish(6, 4.4, 1.6, angel), (70, 26, 44), 230, 13),
        made.posed(made.fish(6, 4, 1.7, tang), (-62, 24, 16), 300, 13), made.posed(made.fish(5, 3.2, 1.5, royal), (20, 25, 110), 200, 11),
        made.posed(made.fish(5, 3.2, 1.5, royal), (32, 30, 116), 205, 11),
        *[made.posed(made.fish(3, 1.8, .9, lemon), at, 140, 6) for at in ((60, 40, 14), (67, 43, 17), (62, 46, 21), (70, 38, 22), (74, 44, 26), (66, 49, 27), (57, 44, 24))],
    ],
    "whale": [made.posed(made.whale, (-94, 46, 44), 285, 31, 6)], "manta": [made.posed(made.manta, (62, 54, 84), 250, 18)],
    "shark": [made.posed(made.shark, (-66, 34, 112), 20, 16)], "squid": [made.posed(made.squid, (98, 26, 66), 225, 21, 18)],
    "jelly": [made.jelly((-10, 44, 92), 5, 1, "g-pink"), made.jelly((-54, 46, 96), 4, 2, "g-blue"), made.jelly((74, 36, 104), 6, 3, "g-purple"), made.jelly((-72, 40, 4), 5, 4, "g-pink"), made.jelly((12, 52, 80), 3, 5, "g-blue")],
}
DYE = {"white": 0, "orange": 1, "yellow": 4, "lime": 5, "pink": 6, "cyan": 9, "purple": 10, "blue": 11, "black": 15}
KINDS = {f"w-{name}": solid(35, data) for name, data in DYE.items()} | {
    "black": solid(35, 15), "white": solid(35, 0), "groove": solid(35, 8), "whale": solid(159, 9), "deep": solid(159, 11), "ink": solid(159, 15), "spot": solid(35, 8), "grey": solid(159, 9),
    "red": solid(159, 14), "pale": solid(159, 6), "g-pink": solid(95, 6), "g-blue": solid(95, 3), "g-purple": solid(95, 2), "core": solid(159, 6),
    "tile": solid(159, 13), "back": solid(159, 5), "belly": solid(24, 2), "skin": solid(35, 13)}


def flying(name, voxels, mirrors=True):
    """A model of blocks as layers of one drawn object, each shape in the material its block names."""
    out = sculpt.compile_layers(voxels, prefix=f"{name}-", layer_prefix=f"{name}-", mirrors=mirrors, piece=name)
    for held in out:
        for shape in held["layout"]["shapes"]:
            shape["material"] = KINDS[shape.pop("theme")]
            shape.pop("keepClear")
    return out


swimmers = []
for name, models in SWIM.items():
    swimmers += flying(name, {at: block for model in models for at, block in model.items()})
swimmers += flying("turtle", made.posed(made.turtle, (0, 58, 0), 0, 17), False)
layout = {"pieces": [{"id": name, "name": name.capitalize(), "kind": "object"} for name in (*SWIM, "turtle")], "layers": [
    {"id": "bed", "name": "Bed", "base_y": 0, "layout": {"shapes": bed, "groups": [{"id": "bed-all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in bed]}]}}, *swimmers]}


# ---------------------------------------------------------------- the game

def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}], "maxPlayers": 12,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": 42, "y": TOP + 1, "z": 77}, "yaw": 180, "doors": [{"edge": "north"}], "protection": [box(33, 67, 51, 84)],
                "house": {"wings": [{"corners": [[34, 69], [49, 82]]}], "style": None, "monuments": [[7, 11]]}}],
    "wools": [{"id": "wool-red-red", "owner": "red", "color": "red", "protection": [box(-38, 104, -22, 122)], "spawn": {"x": -30, "y": TOP + 1, "z": 115}, "doors": [{"edge": "north"}],
               "house": {"wings": [{"corners": [[-37, 107], [-24, 120]]}], "style": None, "chests": [[1, 12], [12, 12]]}}],
    "structures": {"walls": [{"id": "wall-red", "points": [[-38, 91], [-22, 91]]}]},
    "build": {"maxHeight": 36, "areas": [box(-36, -16, 36, 16), box(6, 84, 24, 97), box(-22, 84, -6, 97)]},
    "observer": {"point": {"x": 0, "y": 64, "z": 0}, "yaw": 180, "signHolders": [{"point": {"x": 0, "y": 65, "z": -3}, "facing": "south"}, {"point": {"x": 0, "y": 65, "z": 3}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "bed", "biome": {"kind": "solid", "id": 21}, "modifiers": [], "paint": paint,
    "dressing": {"recipes": dict(made.ALL), "pieces": made.kinds(props, dict(made.ALL)), "placement": [{"id": rule, "for": [prop["id"] for prop in props], "masks": []} for rule in ("piece off drawn object", "piece off object")]}, "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
