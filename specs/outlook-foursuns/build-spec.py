#!/usr/bin/env python3
"""Four Suns: four teams round a hollow step pyramid in the jungle, one score box in its middle, no building.

The board turns by quarters about 0, 0. Everything is written for the red team, whose spawn is at z > 0, and turned from there.
Kills and the ball courts give coins. Whoever jumps into the pit under the pyramid turns the coins they carry into points; `match.py` writes that part.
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

PLAZA, TERRACE, PIT = 15, 20, 11                                                        # top courses
SPAWN, COURT, GLADE, CRAG = (0, 72), (-27, 54), (28, 50), (57, 47)


# ---------------------------------------------------------------- the ground

def smooth(low, high, value):
    t = max(0, min(1, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def box(x, z, at, wide, deep):
    """How far outside a rectangle about `at` a place lies."""
    return math.hypot(max(0, abs(x - at[0]) - wide), max(0, abs(z - at[1]) - deep))


def quarters(x, z):
    for _ in range(4):
        yield x, z
        x, z = z, -x


def height(x, z):
    """The top course of the ground at a place: a level city, with jungle that rolls outside it and a crag in each corner."""
    lift, calm = 0, smooth(38, 48, max(abs(x), abs(z)))
    for a, b in quarters(x, z):
        far = math.hypot((a - CRAG[0]) / 15, (b - CRAG[1]) / 14) + .06 * math.sin(a / 2.5) + .05 * math.cos(b / 3)
        lift = max(lift, 13 * smooth(1.05, .5, far))
        for at, wide, deep in ((SPAWN, 18, 14), ((0, 48), 8, 14), (COURT, 7, 12)):
            calm *= 1 - smooth(8, 0, box(a, b, at, wide, deep))
    roll = sum(1.3 * math.sin(a / 8 + 1) * math.cos(b / 9) + .8 * math.sin((a + 2 * b) / 11) for a, b in quarters(x, z)) * .8
    return PLAZA + lift + max(-1.5, roll + .8) * calm


def coast(turn):
    reach = 84 + 1.5 * math.sin(8 * turn) + 1.2 * math.sin(20 * turn + 1)
    c, s = math.cos(turn), math.sin(turn)
    reach /= (abs(c) ** 4 + abs(s) ** 4) ** .25
    return [round(reach * c, 1), round(reach * s, 1)]


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}}


GRASS, DIRT, COARSE, PODZOL, SAND = solid(2), solid(3), solid(3, 1), solid(3, 2), solid(12)
LIME, SMOOTH, CUT = solid(24), solid(24, 2), solid(24, 1)                               # sandstone
CLAY, GRANITE, END = solid(172), solid(1, 1), solid(121)
RED, YELLOW, ORANGE, SEA, GOLD = solid(159, 14), solid(159, 4), solid(159, 1), solid(168, 1), solid(41)


FOOT = [[a, b, PLAZA + 1] for off in (.1, 1.5) for n in range(-24, 25)                  # the ground runs level to the foot of the terrace
        for x, z in ((n / 2, 61 - off), (n / 2, 82 + off), (12 + off, 71.5 + n * .45), (-12 - off, 71.5 + n * .45)) for a, b in quarters(x, z)]
land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "jungle", "vertices": [coast(math.tau * n / 120) for n in range(120)],
        "points": [[x, z, round(height(x, z) + 1, 2)] for x in range(-90, 91, 3) for z in range(-90, 91, 3)] + FOOT}
terrace = {"id": "terrace", "type": "rectangle", "operation": "add", "min_x": -12, "max_x": 12, "min_z": 61, "max_z": 82, "floor": 0, "height": TERRACE + 1, "theme": "terrace", "height_mode": "level", "skirt": 0}


def layer(name, thing, shapes, mirrors=False):
    return {"id": name, "name": name.replace("-", " ").capitalize(), "base_y": 0, **({"piece": thing} if thing else {}),
            "layout": {"shapes": shapes, "groups": [{"id": f"{name}-all", "name": "All", "mirrors": mirrors, "shapeIds": [shape["id"] for shape in shapes]}]}}


def slab(name, x0, z0, x1, z1, floor, high, material):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": high, "material": material}


def front_stairs():
    """The stair before each shrine, stated for all four, since a layer does not turn the direction of a stair block."""
    treads, bodies = [], []
    for turn, climbs in enumerate((2, 1, 3, 0)):                                        # south, west, north, east
        def place(x0, z0, x1, z1):
            for _ in range(turn):
                x0, z0, x1, z1 = -z1, x0, -z0, x1
            return x0, z0, x1, z1
        for n in range(5):
            treads.append(slab(f"tread-{turn}-{n}", *place(-4, 56 + n, 4, 57 + n), PLAZA + 1 + n, 1, solid(128, climbs)))
            if n:
                bodies.append(slab(f"body-{turn}-{n}", *place(-4, 56 + n, 4, 57 + n), PLAZA + 1, n, LIME))
            for side, x in (("a", -5), ("b", 4)):
                bodies.append(slab(f"cheek-{turn}-{n}-{side}", *place(x, 56 + n, x + 1, 57 + n), PLAZA + 1, n + 1, RED if n else GOLD))
    return treads, bodies


def sun_stone():
    """The sun that hangs over the city, where those who watch stand: rings and eight rays."""
    out = []
    for n in range(8):
        turn, half = n * math.pi / 4, .17
        out.append({"id": f"ray-{n}", "type": "polygon", "operation": "add", "floor": SUN, "height": 1, "material": YELLOW,
                    "vertices": [[round(r * math.cos(turn + t), 2), round(r * math.sin(turn + t), 2)] for r, t in ((9, -2.2 * half), (15, 0), (9, 2.2 * half), (4, half), (4, -half))]})
    for n, (reach, material) in enumerate(((10, ORANGE), (8.5, CUT), (7, SEA), (5, RED), (3, solid(41)))):
        out.append({"id": f"ring-{n}", "type": "ellipse", "operation": "add", "center_x": 0, "center_z": 0, "radius": reach, "radius_z": reach, "floor": SUN, "height": 1, "material": material})
    return out


SUN = 59
TINT = {"kind": "teamTint", "blockId": 159, "neutral": YELLOW}
treads, bodies = front_stairs()
layout = {"pieces": [{"id": name, "name": name.capitalize(), "kind": "object"} for name in ("sun", "stairs", "colours")], "layers": [
    layer("ground", None, [land, terrace], True), layer("sun", "sun", sun_stone()), layer("stair-bodies", "stairs", bodies), layer("stair-treads", "stairs", treads),
    layer("colours", "colours", [                                                       # the cornice of a team's shrine and the floor before its door
        slab("cornice-north", -7, 66, 7, 67, TERRACE + 6, 1, TINT), slab("cornice-south", -7, 79, 7, 80, TERRACE + 6, 1, TINT),
        slab("cornice-west", -7, 67, -6, 79, TERRACE + 6, 1, TINT), slab("cornice-east", 6, 67, 7, 79, TERRACE + 6, 1, TINT),
        slab("welcome", -3, 62, 3, 66, TERRACE, 1, TINT)], True),
]}

modifiers = [
    {"id": "crag-road", "op": "road", "grade": .45, "shoulder": 4, "mask": {"areas": [{"type": "polyline", "radius": 2.5, "vertices": [[22, 73], [38, 73], [52, 70], [64, 62], [68, 50], [63, 44], [58, 45]]}]}},
    {"id": "pit", "op": "shaft", "floor": PIT, "ladder": False, "mask": {"mirror": False, "areas": [{"type": "rectangle", "min_x": -3, "max_x": 3, "min_z": -3, "max_z": 3}]}},
]

CLIFF = bands("height", (cell(4, 5, CLAY, CLAY, COARSE), 3), (LIME, 1), (CLAY, 2), (cell(5, 4, CLAY, GRANITE), 2), (cell(6, 4, LIME, END), 2), (CLAY, 1), (GRANITE, 1), ending="cycle") | {"follow": 40, "reach": 16}
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
FACE = bands("height", (LIME, 4), (CUT, 1), (SEA, 1), ending="cycle")
THEMES = {
    "jungle": theme_rules(CLIFF, CLIFF, bands("slope", (TURF, 42), (cell(3, 3, COARSE, DIRT, CLAY), 8), (CLIFF, 40)), 3),
    "terrace": theme_rules(LIME, FACE, SMOOTH, 1, rim=RED),
}


def line(radius, *points, seed=2, share=.25):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": max(8, radius), "share": share, "seed": seed}, "vertices": [[x, z] for x, z in points]}


def round_(x, z, wide, deep):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep}


def rect(x0, z0, x1, z1):
    return {"type": "rectangle", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1}


CRAG_WAY = ((17, 70), (28, 71), (38, 71), (52, 69), (64, 62), (68, 50), (63, 44), (58, 45))
GENTLE = {"kind": "slope", "to": 40}
LOW = {"kind": "height", "from": PLAZA - 1, "to": PLAZA + 1}
INSIDE = [{"kind": "height", "from": PLAZA, "to": PLAZA}, {"kind": "blocks", "blocks": ["air"], "side": "above"}]
PAVING = cell(21, 3, SMOOTH, LIME, END, SMOOTH)
TRAIL = cell(22, 2, SAND, COARSE, LIME)
paint = [
    *cave_rules(),
    {"id": "leaf-litter", "material": PODZOL, "masks": [{"kind": "blocks", "of": "land"}, GENTLE, {"kind": "noise", "seed": 5, "scale": 10, "from": .66}]},
    {"id": "plaza", "material": PAVING, "outline": rect(-40, -40, 40, 40), "masks": [GENTLE, LOW]},
    {"id": "plaza-green", "material": GRASS, "outline": rect(-40, -40, 40, 40), "masks": [GENTLE, LOW, {"kind": "noise", "seed": 8, "scale": 7, "from": .64}]},
    {"id": "plaza-sea", "material": SEA, "outline": rect(-31, -31, 31, 31), "masks": [GENTLE, LOW]},
    {"id": "plaza-kerb", "material": RED, "outline": rect(-30, -30, 30, 30), "masks": [GENTLE, LOW]},
    {"id": "plaza-ring", "material": PAVING, "outline": rect(-29, -29, 29, 29), "masks": [GENTLE, LOW]},
    {"id": "way-edge", "material": RED, "outline": rect(-5, 31, 5, 60), "masks": [GENTLE]},
    {"id": "way", "material": PAVING, "label": "path", "outline": rect(-4, 22, 4, 60), "masks": [GENTLE]},
    {"id": "way-line", "material": YELLOW, "outline": rect(-1, 31, 1, 55), "masks": [GENTLE]},
    {"id": "room-floor", "material": PAVING, "outline": rect(-22, -22, 22, 22), "masks": INSIDE},
    {"id": "room-sea", "material": SEA, "outline": rect(-6, -6, 6, 6), "masks": INSIDE},
    {"id": "room-red", "material": RED, "outline": rect(-5, -5, 5, 5), "masks": INSIDE},
    {"id": "room-gold", "material": GOLD, "outline": rect(-4, -4, 4, 4), "masks": INSIDE},
    {"id": "pit-walls", "material": bands("height", (SEA, 1), (GOLD, 1), ending="cycle"), "outline": rect(-4, -4, 4, 4), "masks": [{"kind": "height", "from": PIT - 1, "to": PLAZA - 1}, {"kind": "depth", "to": 6}]},
    {"id": "court", "material": cell(23, 4, SAND, LIME, END), "outline": rect(-31, 43, -23, 66), "masks": [GENTLE]},
    {"id": "court-line", "material": RED, "outline": rect(-31, 54, -23, 55), "masks": [GENTLE]},
    *[{"id": f"trail-{name}", "material": TRAIL, "label": "path", "masks": [{"kind": "slope", "to": 50}], "outline": line(2, *points, seed=n + 3)} for n, (name, points) in enumerate({
        "crag": CRAG_WAY, "court": ((-17, 70), (-24, 70), (-27, 66)), "court-plaza": ((-27, 44), (-27, 38)),
    }.items())],
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def many(style, *places):
    return [recipe(f"{style}-{n}", x, z, style, turn=90 * (n % 4)) for n, (x, z) in enumerate(places)]


styles = dict(made.ALL)
props = [
    recipe("pyramid", 0, 0, mirrors=False, height={"at": PLAZA + 1}),
    recipe("shrine", 0, 73, room="spawn-red"),
    recipe("stair-east", 12, 70, "stair", turn=90, height={"at": PLAZA + 1}), recipe("stair-west", -12, 70, "stair", turn=270, height={"at": PLAZA + 1}),
    recipe("court-east", -23, 54, "court-wall", height={"at": PLAZA + 1}), recipe("court-west", -31, 54, "court-wall", turn=180, height={"at": PLAZA + 1}),
    recipe("great-head", *GLADE), recipe("lookout", *CRAG),
    recipe("stall-red", -13, 35, turn=180), recipe("stall-orange", 13, 35, turn=180),
    *many("giant-a", (-47, 38), (31, 77)), *many("giant-b", (46, 62), (-40, 76)), *many("giant-c", (58, 74)),
    *many("palm-a", (42, 38)), *many("palm-b", (-62, 71),), *many("palm-c", (17, 57), (-19, 74)),
]
placement = [{"id": line_, "for": [thing["id"] for thing in props if thing["kind"] is None], "masks": []} for line_ in ("piece back from house", "piece back from road", "piece off drawn object")]


# ---------------------------------------------------------------- how it is played

def region(x0, z0, x1, z1):
    return [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}]


def everywhere(name, x, y, z, **rest):
    """A spawner on every side: the block turns to -z - 1, x."""
    out = []
    for turn in range(4):
        out.append({"id": f"{name}-{turn}", "at": {"x": x + .5, "y": y, "z": z + .5}, **rest})
        x, z = -z - 1, x
    return out


COIN = {"material": "gold nugget", "amount": 1}
SPAWNERS = [
    *everywhere("court-coin", COURT[0], PLAZA + 1, COURT[1], pad="gold block", delay="5s", maxEntities=4, drops=[COIN]),
    *everywhere("crag-apple", 57, 32, 53, pad="gold block", delay="45s", maxEntities=1, drops=[{"material": "golden apple", "amount": 1}]),
]
TEAMS = [("red", "Red"), ("blue", "Blue"), ("green", "Green"), ("yellow", "Yellow")]
FLOWERS = {"kind": "cell", "seed": 88, "cellSize": 1, "jitter": 0, "warp": 0, "palette": [solid(38), solid(37), solid(38, 1), solid(38, 8)]}
UNDERGROWTH = rect(-86, -86, 86, 86)
OPEN = [drawn(17, .21648), clear_of("tree"), clear_of("path", "below", 1)]
TALL = [drawn(61, .1), *OPEN[:1], AIR_ABOVE, clear_of("goal", "across", 4), *OPEN[1:]]
paint += [
    plant("undergrowth-large-ferns", solid(175, 3), UNDERGROWTH, TALL[0], drawn(62, .45), *TALL[1:]),
    plant("undergrowth-tall-grass", solid(175, 2), UNDERGROWTH, *TALL),
    plant("undergrowth-flowers", FLOWERS, UNDERGROWTH, drawn(33, .00302), *OPEN),
    plant("undergrowth-ferns", solid(31, 2), UNDERGROWTH, drawn(21, .45), *OPEN),
    plant("undergrowth-grass", solid(31, 1), UNDERGROWTH, *OPEN),
]

intent = {
    "symmetry": {"mode": "rot_90", "centerX": 0, "centerZ": 0},
    "teams": [{"id": name, "name": label, "color": name} for name, label in TEAMS], "maxPlayers": 10,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": 0, "y": TERRACE + 1, "z": 73}, "yaw": 180, "protection": region(-7, 65, 7, 80), "doors": [{"edge": "north"}], "house": {"wings": [{"corners": [[-6, 67], [5, 78]]}], "style": None}}],
    "killPoints": 1,                                                                    # a stand-in: match.py writes how points are made
    "spawners": SPAWNERS, "timeLimit": {"duration": "10m", "result": "score"}, "respawn": {"auto": True, "delay": "3s"}, "killHeight": -4,
    "observer": {"point": {"x": 0, "y": SUN, "z": 0}, "yaw": 180, "signHolders": [{"point": {"x": 0, "y": SUN + 1, "z": -5}, "facing": "south"}, {"point": {"x": 0, "y": SUN + 1, "z": 5}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "jungle", "biome": {"kind": "solid", "id": 21}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "pieces": made.kinds(props, styles), "placement": placement},
    "roomStyles": {"spawn": None}, "authors": ["Opus 5.6"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
