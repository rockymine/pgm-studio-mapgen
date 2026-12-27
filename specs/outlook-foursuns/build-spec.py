#!/usr/bin/env python3
"""Four Suns: four teams round a painted step pyramid in the jungle, score boxes, no building.

The board turns by quarters about 0, 0. Everything is written for the red team, whose spawn is at z > 0, and turned from there.
A team scores on the face of the pyramid that looks away from its spawn, and a pillared hall lies under the pyramid.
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

PLAZA, TERRACE, HALL = 15, 20, 7                                                        # top courses
SPAWN, COURT, CENOTE, CRAG = (0, 72), (-27, 53), (30, 59), (57, 47)
TIERS = ((22, 20), (17, 23), (13, 26), (9, 29))                                         # half width and top course of each step of the pyramid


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
    """The top course of the ground at a place."""
    lift, sink, calm = 0, 0, smooth(42, 50, max(abs(x), abs(z)))
    for a, b in quarters(x, z):
        way = 5 * smooth(44, 59, b) * smooth(15, 9, abs(a))                             # the way up to the terrace
        lift = max(lift, way, 5 * smooth(9, 0, box(a, b, SPAWN, 11, 10)))
        far = math.hypot((a - CRAG[0]) / 15, (b - CRAG[1]) / 14) + .06 * math.sin(a / 2.5) + .05 * math.cos(b / 3)
        lift = max(lift, 13 * smooth(1.05, .5, far))
        court = smooth(7, 0, box(a, b, COURT, 6, 11))
        sink = max(sink, 2 * court)
        calm *= 1 - max(court, smooth(8, 0, box(a, b, SPAWN, 12, 12)), smooth(6, 0, box(a, b, (0, 50), 5, 12)))
        pool = math.hypot(a - CENOTE[0], b - CENOTE[1])
        way_out = max(0, (-.75 * (a - CENOTE[0]) - .66 * (b - CENOTE[1])) / max(pool, 1)) ** 6   # it falls gently toward the city
        sink = max(sink, 8 * smooth(9.5 + 11 * way_out, 6.5, pool))
    roll = sum(1.3 * math.sin(a / 8 + 1) * math.cos(b / 9) + .8 * math.sin((a + 2 * b) / 11) for a, b in quarters(x, z)) * .8
    return PLAZA + lift - sink + max(-1.5, roll + .8) * calm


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
STONE, COBBLE, MOSSY, ANDESITE, GRANITE = solid(1), solid(4), solid(48), solid(1, 5), solid(1, 1)
RED, YELLOW, CREAM, ORANGE, SEA = solid(159, 14), solid(159, 4), solid(159, 0), solid(159, 1), solid(168, 1)


def square(name, half, top, **rest):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": -half, "max_x": half, "min_z": -half, "max_z": half, "floor": 0, "height": top + 1, **rest}


arms = []
for turn in range(4):
    for x, z in ((14, 20), (8, 20), (8, 14)):
        for _ in range(turn):
            x, z = -z, x
        arms.append([x, z])
hall = {"id": "hall", "type": "polygon", "operation": "enclose", "floor": 0, "height": HALL + 1, "vertices": arms, "clearance": 6, "cover": 1, "theme": "hall",
        "entries": [{"edge": edge, "width": 6, "rise": 7, "place": 10, "lip": 2, "cheeks": "level", "cheek_height": 1} for edge in (0, 3, 6, 9)]}
FOOT = [[a, b, PLAZA + 1] for n in range(-45, 46, 2) for off in (22.1, 23.5) for x, z in ((n / 2, off),) if abs(x) <= off for a, b in ((x, z), (z, -x), (-x, -z), (-z, x))]   # the plaza runs flat to the foot of the pyramid
land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "jungle", "vertices": [coast(math.tau * n / 120) for n in range(120)],
        "points": [[x, z, round(height(x, z) + 1, 2)] for x in range(-90, 91, 3) for z in range(-90, 91, 3)] + FOOT}
steps = [square(f"step-{n}", half, top, theme="pyramid", height_mode="level", skirt=0) for n, (half, top) in enumerate(TIERS)]


def layer(name, thing, shapes, mirrors=False):
    return {"id": name, "name": name.replace("-", " ").capitalize(), "base_y": 0, **({"thing": thing} if thing else {}),
            "layout": {"shapes": shapes, "groups": [{"id": f"{name}-all", "name": "All", "mirrors": mirrors, "shapeIds": [shape["id"] for shape in shapes]}]}}


def slab(name, x0, z0, x1, z1, floor, high, material):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": high, "material": material}


def turned(x0, z0, x1, z1, turn):
    for _ in range(turn):
        x0, z0, x1, z1 = -z1, x0, -z0, x1
    return x0, z0, x1, z1


def pyramid_stairs():
    """The stairs up the four faces: treads that climb, what carries them, and painted cheeks. A tread's data turns with its face."""
    treads, bodies = [], []
    for turn, climbs in enumerate((3, 0, 2, 1)):                                        # north, east, south, west
        for n in range(14):
            z, y = 26 - n, PLAZA + 1 + n
            under = max([PLAZA] + [top for half, top in TIERS if z < half]) + 1
            treads.append(slab(f"tread-{turn}-{n}", *turned(-10, z, -5, z + 1, turn), y, 1, solid(128, climbs)))
            if y > under:
                bodies.append(slab(f"body-{turn}-{n}", *turned(-10, z, -5, z + 1, turn), under, y - under, LIME))
            for side, x in (("a", -11), ("b", -5)):
                bodies.append(slab(f"cheek-{turn}-{n}-{side}", *turned(x, z, x + 1, z + 1, turn), under, y - under + 2, (RED, CREAM)[n // 2 % 2]))
        bodies.append(slab(f"landing-{turn}", *turned(-10, 9, -5, 13, turn), 27, 3, SMOOTH))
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


def ceiling():
    """The painted ceiling of the hall: square rings about the well."""
    rings = [slab(f"ceiling-{half}", -half, -half, half, half, HALL + 6, 1, material) for half, material in ((14, CUT), (12, RED), (10, YELLOW), (7, SEA), (4, RED))]
    for turn in range(4):
        rings.append(slab(f"ceiling-arm-{turn}", *turned(8, 14, 14, 20, turn), HALL + 6, 1, CUT))
        rings.append(slab(f"ceiling-lip-{turn}", *turned(8, 23, 14, 24, turn), HALL + 5, 3, SEA))
    return [*rings, {"id": "ceiling-well", "type": "rectangle", "operation": "subtract", "min_x": -2, "max_x": 2, "min_z": -2, "max_z": 2}]


SUN = 59
TINT = {"kind": "teamTint", "blockId": 159, "neutral": CREAM}
treads, bodies = pyramid_stairs()
layout = {"things": [{"id": name, "name": name.capitalize(), "kind": "object"} for name in ("stairs", "sun", "ceiling", "colours")], "layers": [
    layer("ground", None, [land, *steps, hall]),
    layer("stair-bodies", "stairs", bodies), layer("stair-treads", "stairs", treads), layer("sun", "sun", sun_stone()), layer("ceiling", "ceiling", ceiling()),
    layer("well-water", "ceiling", [{"id": "well-water", "type": "ellipse", "operation": "add", "center_x": 0, "center_z": 0, "radius": 8.6, "radius_z": 8.6, "floor": HALL - 3, "height": 3, "material": solid(9)}]),
    layer("colours", "colours", [                                                       # red paints the face it scores on, and its own way
        slab("lintel", -4, -22, 4, -20, 21, 2, TINT), slab("post-west", -4, -23, -3, -22, PLAZA + 1, 7, TINT), slab("post-east", 3, -23, 4, -22, PLAZA + 1, 7, TINT),
        slab("mast-west", -10, 65, -9, 66, TERRACE + 1, 8, TINT), slab("mast-east", 9, 65, 10, 66, TERRACE + 1, 8, TINT)], True),
]}

modifiers = [
    {"id": "crag-road", "op": "road", "grade": .45, "shoulder": 4, "mask": {"areas": [{"type": "polyline", "radius": 2.5, "vertices": [[22, 73], [38, 73], [52, 70], [64, 62], [68, 50], [63, 44], [58, 45]]}]}},
    {"id": "well", "op": "shaft", "floor": HALL, "ladder": False, "mask": {"mirror": False, "areas": [{"type": "ellipse", "center_x": 0, "center_z": 0, "radius": 2.4, "radius_z": 2.4}]}},
    {"id": "pool", "op": "crater", "floor": HALL - 3, "flat": 5, "slope": 1, "melt": 0, "mask": {"mirror": False, "areas": [{"type": "ellipse", "center_x": 0, "center_z": 0, "radius": 11, "radius_z": 11}]}, "masks": [{"kind": "blocks", "of": "hall", "parts": ["floor"]}]},
]

ROCK = bands("height", (cell(4, 4, STONE, ANDESITE), 3), (COBBLE, 1), (cell(5, 3, STONE, GRANITE, STONE), 3), (ANDESITE, 2), ending="cycle") | {"follow": 40, "reach": 16}
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
FACE = bands("height", (LIME, 1), (RED, 1), (CUT, 1))
THEMES = {
    "jungle": {"surface": {"material": bands("slope", (TURF, 42), (cell(3, 3, COARSE, DIRT, STONE), 8), (ROCK, 40)), "depth": 3}, "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
    "pyramid": {"surface": {"material": SMOOTH, "depth": 1}, "wall": FACE, "fill": LIME, "rim": {"enabled": True, "material": CREAM, "depth": 1}},
    "hall": {"surface": {"material": SMOOTH, "depth": 1}, "wall": LIME, "fill": LIME, "rim": {"enabled": False}},
}


def line(radius, *points, seed=2, share=.25):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": max(8, radius), "share": share, "seed": seed}, "vertices": [[x, z] for x, z in points]}


def round_(x, z, wide, deep):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep}


def rect(x0, z0, x1, z1):
    return {"type": "rectangle", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1}


CRAG_WAY = ((8, 70), (22, 73), (38, 73), (52, 70), (64, 62), (68, 50), (63, 44), (58, 45))
GENTLE = {"kind": "slope", "to": 40}
LOW = {"kind": "height", "from": PLAZA - 2, "to": PLAZA + 2}
PAVING = cell(21, 3, SMOOTH, LIME, SMOOTH, LIME)
WORN = {"kind": "noise", "seed": 4, "scale": 7, "from": .42}
TRAIL = cell(22, 2, SAND, COARSE, LIME)
paint = [
    {"id": "leaf-litter", "material": PODZOL, "masks": [{"kind": "blocks", "of": "land"}, GENTLE, {"kind": "noise", "seed": 5, "scale": 10, "from": .66}]},
    {"id": "plaza", "material": PAVING, "outline": rect(-38, -38, 38, 38), "masks": [GENTLE, LOW]},
    {"id": "plaza-green", "material": GRASS, "outline": rect(-38, -38, 38, 38), "masks": [GENTLE, LOW, {"kind": "noise", "seed": 8, "scale": 6, "from": .62}]},
    {"id": "plaza-kerb", "material": RED, "outline": rect(-25, -25, 25, 25), "masks": [GENTLE, {"kind": "height", "from": PLAZA, "to": PLAZA}]},
    {"id": "pyramid-foot", "material": SMOOTH, "outline": rect(-24, -24, 24, 24), "masks": [GENTLE, {"kind": "height", "from": PLAZA, "to": PLAZA}]},
    {"id": "way-edge", "material": RED, "outline": rect(-5, 36, 5, 66), "masks": [GENTLE]},
    {"id": "way", "material": PAVING, "label": "path", "outline": rect(-4, 24, 4, 66), "masks": [GENTLE]},
    {"id": "way-line", "material": YELLOW, "outline": rect(-1, 26, 1, 65), "masks": [GENTLE]},
    {"id": "terrace", "material": PAVING, "outline": rect(-9, 63, 9, 81), "masks": [GENTLE]},
    {"id": "court", "material": cell(23, 4, SAND, LIME, SAND), "outline": rect(-32, 42, -22, 65), "masks": [GENTLE]},
    {"id": "court-line", "material": RED, "outline": rect(-32, 53, -22, 54), "masks": [GENTLE]},
    *[{"id": f"trail-{name}", "material": TRAIL, "label": "path", "masks": [{"kind": "slope", "to": 50}], "outline": line(2, *points, seed=n + 3)} for n, (name, points) in enumerate({
        "crag": CRAG_WAY, "court": ((-8, 70), (-18, 69), (-27, 66)),
    }.items())],
    {"id": "crag-moss", "material": cell(26, 2, MOSSY, COBBLE, MOSSY), "masks": [{"kind": "blocks", "of": "land"}, {"kind": "slope", "from": 46}, {"kind": "noise", "seed": 17, "scale": 6, "from": .56}]},
    {"id": "hall-mouth", "material": FACE, "outline": rect(4, 19, 19, 42), "masks": [{"kind": "slope", "from": 40}, {"kind": "height", "to": PLAZA + 1}, {"kind": "blocks", "of": "land"}]},
    {"id": "cenote-rim", "material": cell(24, 2, MOSSY, COBBLE, MOSSY), "outline": round_(*CENOTE, 11, 11), "masks": [{"kind": "slope", "from": 40}]},
    {"id": "cenote-shore", "material": SAND, "masks": [{"kind": "blocks", "blocks": ["water"], "of": "cenote", "side": "around", "within": 2}]},
    {"id": "pyramid-moss", "material": MOSSY, "outline": rect(-22, -22, 22, 22), "masks": [{"kind": "height", "from": 16, "to": 28}, {"kind": "noise", "seed": 14, "scale": 4, "from": .74}]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


def many(style, *places):
    return [recipe(f"{style}-{n}", x, z, style, turn=90 * (n % 4)) for n, (x, z) in enumerate(places)]


styles = {**made.ALL, "rock": {"kind": "boulder", "form": "angular", "size": 2, "rock": cell(51, 2, STONE, COBBLE, MOSSY)}}
props = [
    recipe("temple", 0, 0, height={"at": 30}, mirrors=False),
    recipe("shrine", 0, 73, room="spawn-red"), recipe("hall-pillar", 6, 5, height={"at": HALL - 1}),
    recipe("hall-light", 12, 5, "brazier", height={"at": HALL + 1}),
    recipe("court-east", -23, 53, "court-wall", height={"at": PLAZA - 1}), recipe("court-west", -31, 53, "court-wall", turn=180, height={"at": PLAZA - 1}),
    recipe("serpent-west", -13, 44, "serpent"), recipe("serpent-east", 13, 44, "serpent"),
    recipe("great-head", 24, 40, turn=0), recipe("lookout", *CRAG), recipe("arch", 0, 41, height={"at": PLAZA + 1}),
    recipe("columns", 28, 30), recipe("stela-west", -8, 36, "stela"), recipe("stela-east", -15, 27, "stela-gold"),
    recipe("stall-sea", -16, 32, turn=180), recipe("stall-gold", 22, 27),
    recipe("brazier-west", -10, 61, "brazier"), recipe("brazier-east", 10, 61, "brazier"),
    {"id": "cenote", "kind": "fluid", "fluid": "water", "shape": "basin", "level": 10, "outline": round_(*CENOTE, 10, 10)},
    *many("giant-a", (-47, 38), (24, 77)), *many("giant-b", (47, 60), (-17, 76)), *many("giant-c", (57, 73),),
    *many("palm-a", (-14, 58), (42, 40), (-38, 72)), *many("palm-b", (15, 51), (-62, 71), (72, 32)), *many("palm-c", (-11, 82), (38, 78)),
    *[{"id": f"rock-{n}", "kind": "boulder", "x": x, "z": z, "turn": 90 * n, "style": "rock"} for n, (x, z) in enumerate(((-52, 74),))],
    {"id": "undergrowth", "kind": "flora", "outline": rect(-86, -86, 86, 86), "spec": {"coverage": .28, "scale": 8, "fernShare": .45, "flowerShare": .12, "tallShare": .15, "mushroomShare": 0}},
]
placement = [{"id": line_, "for": [thing["id"] for thing in props if thing["kind"] == "recipe"], "masks": []} for line_ in ("prop back from house", "prop back from road", "prop off drawn object")]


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


def sold(material, price, amount=1, **rest):
    return {"material": material, "amount": amount, "payments": [{"price": price, "currency": "emerald"}], **rest}


SHOP = {"id": "sun-market", "name": "Sun market", "keeper": {"name": "Sun priest", "mob": "Villager"}, "categories": [{"id": "supplies", "material": "emerald", "name": "Supplies", "items": [
    sold("golden apple", 2), sold("diamond sword", 6), sold("ender pearl", 4), sold("iron helmet", 3), sold("iron boots", 3), sold("iron leggings", 6), sold("iron chestplate", 8)]}]}
SPAWNERS = [
    *everywhere("hall-emerald", 11, HALL + 1, 11, pad="emerald block", delay="8s", maxEntities=6, drops=[{"material": "emerald", "amount": 1}]),
    *everywhere("crag-apple", 57, 32, 53, pad="gold block", delay="45s", maxEntities=1, drops=[{"material": "golden apple", "amount": 1}]),
]
TEAMS = [("red", "Red"), ("blue", "Blue"), ("green", "Green"), ("yellow", "Yellow")]
intent = {
    "symmetry": {"mode": "rot_90", "centerX": 0, "centerZ": 0},
    "teams": [{"id": name, "name": label, "color": name} for name, label in TEAMS], "maxPlayers": 10,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": 0, "y": TERRACE + 1, "z": 73}, "yaw": 180, "protection": region(-7, 65, 7, 80), "doors": [{"edge": "north"}], "house": {"wings": [{"corners": [[-6, 67], [5, 78]]}], "style": None}}],
    "scoreBoxes": [{"team": "red", "box": {"minX": -2, "maxX": 2, "minY": PLAZA + 1, "maxY": PLAZA + 4, "minZ": -20, "maxZ": -17}, "door": "north", "points": 1, "home": True}],
    "shops": [SHOP], "spawners": SPAWNERS,
    "scoreLimit": 10, "timeLimit": {"duration": "12m", "result": "score"}, "respawn": {"auto": True, "delay": "3s"}, "killHeight": -4,
    "observer": {"point": {"x": 0, "y": SUN, "z": 0}, "yaw": 180, "signHolders": [{"point": {"x": 0, "y": SUN + 1, "z": -5}, "facing": "south"}, {"point": {"x": 0, "y": SUN + 1, "z": 5}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "jungle", "biome": {"kind": "solid", "id": 21}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement},
    "roomStyles": {"spawn": None}, "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
