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
sys.path[:0] = [HERE]
import made  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "write"))
from paint_rules import theme_rules  # noqa: E402

TOP = 14                                                                                # the top course where a player stands level
SPAWN, WOOL = (42, 84), (-30, 114)
CHASM = (-18, 18, 34, 56)
LEVELS = ((*SPAWN, 9, 13), (38, 37, 5, 9))                           # flat places: centre, flat reach, eased reach
WRECK = (-31, 38)
KNOLLS = ((-40, 60, 9, 3), (44, 46, 8, 3), (-3, 65, 8, 2), (0, 25, 12, 2), (54, 60, 8, 3), (-42, 26, 8, 2.5), (43, 24, 8, 2.5))


# ---------------------------------------------------------------- the ground

def smooth(low, high, value):
    t = max(0, min(1, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


STANDS = []                                                                             # what the gardens hold: middle, reach and course, filled in below


def bare(x, z):
    """The course of the sea bed before anything stands on it, whole."""
    held, STANDS[:] = list(STANDS), []
    course = round(height(x, z))
    STANDS[:] = held
    return course


def height(x, z):
    """The top course of the sea bed: dunes that run across, knolls, and flats where a thing stands."""
    ground = TOP + 1.1 * math.sin(z / 5.5 + 1.3 * math.sin(x / 13)) + .8 * math.sin(x / 9 + z / 17)
    for a, b, reach, rise in KNOLLS:
        ground += rise * max(0, 1 - ((x - a) ** 2 + (z - b) ** 2) / reach ** 2) ** 1.3
    for a, b, flat, eased in LEVELS:
        ground += (TOP - ground) * smooth(eased, flat, math.hypot(x - a, z - b))
    beside = max(abs(x - WRECK[0]) - 6, abs(z - WRECK[1]) - 17)                           # the ship settled on level sand
    ground += (TOP - ground) * smooth(5, 1, beside)
    for a, b, reach, course in STANDS:                                                              # and every larger coral on a flat of its own
        off = math.hypot(x - a, z - b)
        if off < reach + 6:
            ground += (course + .5 - ground) * smooth(reach + 6, reach, off)
    lane = smooth(82, 90, z) * smooth(-10, -18, x)                                      # the lane to the shrine and the shrine's own ground lie level
    return ground + (TOP - ground) * lane


SHORE = [(36, 16), (45, 24), (45, 38), (49, 50), (59, 58), (62, 74), (58, 88), (46, 97), (33, 97)]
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


base = [[-36, 16]] + ragged(SHORE, 3) + [[24, 97]] + ragged(SHORE_BACK, 7) + [list(p) for p in SHRINE] + ragged([*SHORE_WEST, (-36, 16)], 5)[:-1]                              # straight where a build zone meets it
bed = [
    mesh("bed", base, height),
    {"id": "chasm", "type": "rectangle", "operation": "subtract", "min_x": CHASM[0], "max_x": CHASM[1], "min_z": CHASM[2], "max_z": CHASM[3]},
    isle("middle-reef", (0, 0), 11, 6, 1), isle("side-reef", (33, -2), 8, 5, 2), isle("back-reef", (0, 89), 6.5, 5.5, 4),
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
    {"id": "way", "material": cell(11, 3, SMOOTH, SAND, SANDSTONE, SMOOTH), "outline": line(2.2, (42, 74), (32, 56), (30, 40), (28, 22), seed=3), "masks": []},
    {"id": "way-west", "material": cell(12, 3, SMOOTH, SAND, SANDSTONE, SMOOTH), "outline": line(2.2, (34, 66), (14, 66), (-14, 66), (-27, 72), (-30, 88), (-30, 104), seed=6), "masks": []},
    {"id": "shrine-floor", "material": cell(13, 3, SMOOTH, SANDSTONE, SMOOTH), "outline": {"type": "rectangle", "min_x": -38, "max_x": -22, "min_z": 104, "max_z": 122}, "masks": []},
    {"id": "shell-bands", "material": {"kind": "teamTint", "blockId": 159, "neutral": solid(159)}, "masks": [{"kind": "blocks", "of": "shell", "blocks": ["wool"]}]},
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
    ((56, 64), 7, ("weed-tall", "staghorn-orange", "brain-lime")), ((57, 81), 7, ("weed-mid",)),
    ((29, 88), 5, ("staghorn-red", "weed-tall", "brain-yellow")), ((38, 66), 0, ()),
    ((-22, 62), 6, ("staghorn-orange", "sponge", "weed-low")), ((22, 62), 5, ("clam", "weed-low")),
    ((-36, 75), 5, ("weed-tall", "fan-red")), ((33, -2), 5, ("staghorn-pink", "weed-low")), ((0, 89), 4, ("weed-mid",)),
    ((16, 22), 5, ("table-blue", "sponge")),
]
FIXED = [recipe("shell", *SPAWN, **{"for": "spawn-red"}), recipe("shrine", *WOOL, **{"for": "wool-red-red"}),
         recipe("wreck", *WRECK), recipe("anchor", 38, 37, turn=90), recipe("arch", 0, 0)]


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
    ways = [((42, 74), (32, 56)), ((32, 56), (30, 40)), ((30, 40), (28, 22)), ((34, 66), (-14, 66)), ((-14, 66), (-27, 72)), ((-27, 72), (-30, 88))]
    for (a, b), (c, d) in ways:
        t = max(0, min(1, ((x - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        if math.hypot(x - a - t * (c - a), z - b - t * (d - b)) < reach * .7 + 2:
            return False
    return True


def planted():
    """The gardens: each kind takes the first free place out from the middle of its garden."""
    draw, taken, out = random.Random(12), [(-31, 28, 10), (-31, 46, 10), (38, 37, 6), (42, 84, 12), (42, 72, 9), (42, 63, 9), (42, 56, 7), (0, 0, 9), (-30, 104, 9)], []
    for garden, ((a, b), spread, kinds) in enumerate(GARDENS):
        for kind in kinds:
            reach = REACH[kind.split("-")[0]] - (kind in ("weed-low", "brain-lime", "brain-pink"))
            for tries in range(400):
                far, turn = spread * math.sqrt(tries / 400), draw.random() * math.tau
                x, z = round(a + far * math.cos(turn)), round(b + far * math.sin(turn))
                if dry(x, z, reach * .95) and all(math.hypot(x - c, z - d) > (reach + e) * .82 for c, d, e in taken):
                    taken.append((x, z, reach))
                    if kind.split("-")[0] != "weed":
                        STANDS.append((x, z, reach + 1, bare(x, z)))
                    out.append(recipe(f"{kind}-{garden}", x, z, kind, turn=draw.choice((0, 90, 180, 270))))
                    break
    return out, taken


def fringe(taken):
    """Sea grass along every coast, and small creatures and anemones between the gardens."""
    draw, out = random.Random(8), []
    for shape in bed:
        rim = shape.get("vertices")
        if not rim:
            continue
        middle = sum(p[0] for p in rim) / len(rim), sum(p[1] for p in rim) / len(rim)
        for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
            for n in range(max(1, round(math.hypot(c - a, d - b) / 4))):
                t, back = (n + draw.random()) / max(1, round(math.hypot(c - a, d - b) / 4)), draw.uniform(2.6, 5)
                far = math.hypot(c - a, d - b) or 1
                for side in (1, -1):
                    x, z = round(a + (c - a) * t - side * (d - b) / far * back), round(b + (d - b) * t + side * (c - a) / far * back)
                    if free(x, z, 2, taken) and not (z > 84 and x < -20) and draw.random() < .8:
                        taken.append((x, z, 2))
                        out.append(recipe(f"grass-at-{len(out)}", x, z, draw.choice(("grass-0", "grass-1", "grass-2", "grass-3", "weed-low"))))
                        break
    for kind, count in (("anemone-pink", 5), ("anemone-lime", 4), ("anemone-white", 4), ("grass-1", 10), ("grass-3", 10), ("starfish", 4), ("starfish-violet", 3), ("crab", 4), ("urchin", 4), ("conch", 3)):
        for n in range(count):
            for tries in range(200):
                x, z = draw.randint(-44, 60), draw.randint(18, 94)
                if free(x, z, 1.5, taken) and not (z > 84 and x < -20):
                    taken.append((x, z, 1.5))
                    out.append(recipe(f"{kind}-{n}", x, z, kind))
                    break
    return out


def free(x, z, reach, taken):
    return dry(x, z, reach + 1.8) and not (30 < x < 55 and z > 72) and all(math.hypot(x - c, z - d) > reach + e * .85 + .6 for c, d, e in taken)


PLANTED, TAKEN = planted()
bed[0] = mesh("bed", base, height)                                                      # once more, now that the corals stand
props = [{"id": "howdah", "kind": "object", "recipe": "howdah", "for": "observer"}, *FIXED, *PLANTED, *fringe(TAKEN),
         {"id": "marker", "kind": "object", "recipe": "star", "for": "goal marker", "paint": "wool"}, {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "wool"}]                                        # those who watch stand in the howdah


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
CREATURES = {
    "fish": [
        ((-14, 41, 30), made.posed(made.fish(6, 3.4, 1.9, clown), 25, 13)), ((-3, 45, 38), made.posed(made.fish(5, 2.8, 1.6, clown), 35, 11)),
        ((22, 42, 48), made.posed(made.fish(7, 4.6, 1.8, tang), 160, 14)), ((4, 39, 62), made.posed(made.fish(5, 5, 1.4, angel), 60, 12)),
        ((-58, 27, 78), made.posed(made.fish(8, 5, 2.4, parrot), 70, 16)), ((70, 26, 44), made.posed(made.fish(6, 4.4, 1.6, angel), 230, 13)),
        ((-62, 24, 16), made.posed(made.fish(6, 4, 1.7, tang), 300, 13)), ((20, 25, 110), made.posed(made.fish(5, 3.2, 1.5, royal), 200, 11)),
        ((32, 30, 116), made.posed(made.fish(5, 3.2, 1.5, royal), 205, 11)),
        *[(at, made.posed(made.fish(3, 1.8, .9, lemon), 140, 6)) for at in ((60, 40, 14), (67, 43, 17), (62, 46, 21), (70, 38, 22), (74, 44, 26), (66, 49, 27), (57, 44, 24))],
    ],
    "whale": [((-94, 46, 44), made.posed(made.whale, 285, 31, 6))], "manta": [((62, 54, 84), made.posed(made.manta, 250, 18))],
    "shark": [((-66, 34, 112), made.posed(made.shark, 20, 16))], "squid": [((98, 26, 66), made.posed(made.squid, 225, 21, 18))],
    "jelly": [((-10, 44, 92), made.jelly(5, 1, "g-pink")), ((-54, 46, 96), made.jelly(4, 2, "g-blue")), ((74, 36, 104), made.jelly(6, 3, "g-purple")), ((-72, 40, 4), made.jelly(5, 4, "g-pink")), ((12, 52, 80), made.jelly(3, 5, "g-blue"))],
}
DYE = {"white": 0, "orange": 1, "yellow": 4, "lime": 5, "pink": 6, "cyan": 9, "purple": 10, "blue": 11, "black": 15}
KINDS = {f"w-{name}": (35, data) for name, data in DYE.items()} | {
    "black": (35, 15), "white": (35, 0), "groove": (35, 8), "whale": (159, 9), "deep": (159, 11), "ink": (159, 15), "spot": (35, 8), "grey": (159, 9),
    "red": (159, 14), "pale": (159, 6), "g-pink": (95, 6), "g-blue": (95, 3), "g-purple": (95, 2), "core": (35, 6),
    "tile": (159, 13), "back": (159, 5), "belly": (24, 2), "skin": (35, 13), "eye": (35, 0)}


SWIM, swimmers = {}, []
for name, models in {**CREATURES, "turtle": [((0, 58, 0), made.posed(made.turtle, 0, 17))]}.items():
    for n, ((x, y, z), blocks) in enumerate(models):
        SWIM[f"{name}-{n}"] = made.recipe("object", body={at: KINDS[block] for at, block in blocks.items()})
        swimmers.append(recipe(f"{name}-{n}", x, z, height={"at": y}, **({"mirrors": False} if name == "turtle" else {})))
props += swimmers
RECIPES = {**made.ALL, **SWIM}
layout = {"layers": [
    {"id": "bed", "name": "Bed", "base_y": 0, "layout": {"shapes": bed, "groups": [{"id": "bed-all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in bed]}]}}]}


# ---------------------------------------------------------------- the game

def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}], "maxPlayers": 12,
    "spawns": [{"id": "spawn-red", "team": "red", "x": 42.5, "z": 85.5, "turn": 180, "doors": [{"edge": "north"}], "protection": [box(35, 77, 50, 91)],
                "house": {"wings": [{"corners": [[35, 77], [49, 90]]}], "style": None, "monuments": [[2, 9]]}}],
    "wools": [{"id": "wool-red-red", "owner": "red", "color": "red", "protection": [box(-38, 104, -22, 122)], "spawn": {"x": -30, "z": 115}, "doors": [{"edge": "north"}],
               "house": {"wings": [{"corners": [[-37, 107], [-24, 120]]}], "style": None, "chests": [[1, 12], [12, 12]]}}],
    "chests": [{"x": -35, "z": 89, "turn": 0}, {"x": -25, "z": 89, "turn": 0}],
    "walls": [{"points": [[-38, 91], [-22, 91]]}],
    "build": {"maxHeight": 36, "areas": [box(-36, -16, 36, 16), box(-22, 72, 24, 97)]},
    "observer": {"x": 0, "z": 1, "height": {"at": 64}, "turn": 180, "head": made.CLAUDE, "signHolders": [{"x": -2, "z": -3, "turn": 180}, {"x": 3, "z": -3, "turn": 180}]},
    "meta": {"name": "Coralline"}, "gamemodes": ["ctw"],
}
refinement = {
    "themes": THEMES, "mapTheme": "bed", "biome": {"kind": "solid", "id": 21}, "modifiers": [], "paint": paint,
    "dressing": {"recipes": RECIPES, "paints": {"wool": [{"id": "goal colour", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, RECIPES), "placement": [{"id": rule, "for": [prop["id"] for prop in props if prop["id"] not in ("marker", "pad")], "masks": []} for rule in ("piece off drawn object", "piece off object")] + [{"id": "object stands whole", "for": [prop["id"] for prop in props if prop["id"].split("-")[0] in ("grass", "weed", "anemone")], "masks": []}]}, "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
