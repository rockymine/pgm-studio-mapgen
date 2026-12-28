#!/usr/bin/env python3
"""Simoom: destroy the monument in a desert canyon on a caravan road, half turned about 0, 0.

Red holds the south. A dry river winds down from the camp at the back to the void in the middle, past a green pool. On its west bank a
caravanserai stands round one monument, on its east bank a temple front cut into the cliff looks at the other. A passage behind the temple
and a bow of rock over the river are the second ways.
"""
import importlib.util
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE]
import made  # noqa: E402

BED, LEVEL, RIM, FRONT = 8, 13, 27, 9                                                    # top courses: the river bed, the one level all stands on, the rim, the front
CENTRE = [(-8, 0), (18, -1), (28, 3), (38, 4), (50, 1), (62, 4), (77, 5)]                                   # where the river runs, from its spring to the void
CARAVAN, TEMPLE = (-31, 62), (29, 58)                                                    # the two monuments
CEILING = 40


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def middle(z):
    return between(z, CENTRE)


def section(z):
    """The cut across the canyon at z: rows of distance from the river and top course. One level from cliff to cliff, and the river let into it."""
    level = between(z, [(20, FRONT), (38, LEVEL)])
    bed = between(z, [(20, FRONT - 1), (40, BED), (84, BED), (93, LEVEL)])
    rim, m = between(z, [(20, level + 5), (40, RIM), (96, RIM), (122, RIM + 4)]), middle(z)
    bay = 2.6 * math.sin(z / 5.5) + 1.6 * math.sin(z / 2.9 + 1)                            # the cliffs wander, but run straight behind the inn and the temple
    west = between(z, [(18, -44), (40, -50), (86, -50), (104, -36), (122, -12)]) - m + bay * between(z, [(38, 1), (46, .25), (76, .25), (84, 1)])
    east = between(z, [(18, 41), (40, 39), (44, 44), (72, 44), (76, 39), (84, 39), (104, 34), (122, 12)]) - m + bay * between(z, [(36, 1), (44, 0), (72, 0), (80, .8)])
    shelf, wide = (level + rim) / 2 + 1, between(z, [(20, 19), (38, 14)])
    left = [(west - 16, rim + 2), (west - 7, rim), (west - 5, shelf), (west - 2, shelf), (west, level)]
    high = rim + between(z, [(38, 0), (45, 13), (71, 13), (79, 0)])                       # the mountain the temple is cut from
    face = between(z, [(42, 5), (46, 1), (70, 1), (74, 5)])                               # its front is sheer where the temple stands
    right = [(east, level), (east + face * .4, shelf), (east + face, shelf), (east + face + 2, high), (east + 16, high + 2)]
    return [*left, (-wide, level), (-5, bed), (5, bed), (wide, level), *right] if west < -wide and east > wide else [*left, (0, level), *right]


def top(x, z):
    height = between(x - middle(z), section(z))
    return max(height, between(z, [(116, LEVEL), (120, RIM), (134, RIM + 5)])) if z > 116 else height


COAST = [(-39, 16), (-14, 17), (-7, 15), (12, 15), (22, 17), (38, 16), (47, 24), (53, 33), (50, 44), (56, 56), (55, 70), (59, 83), (53, 96), (47, 108), (36, 121), (22, 127), (8, 133), (-8, 130),
         (-24, 134), (-37, 124), (-47, 112), (-51, 99), (-59, 90), (-55, 78), (-60, 65), (-56, 50), (-59, 38), (-49, 29), (-46, 20)]


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def pool_knots():
    """The bed of the pool: a hollow of its own in the net of the ground."""
    for share, course in ((.35, 5), (.8, 6), (1.1, 8)):
        for k in range(10):
            yield 4 + 8 * share * math.cos(math.tau * k / 10), 77 + 6 * share * math.sin(math.tau * k / 10), course


def knots():
    for z in range(18, 134, 4):
        for away, _ in section(z):
            x = middle(z) + away
            if inside(x, z + .01) and math.hypot((x - 4) / 8, (z - 77) / 6) > 1.4:
                yield x, z, top(x, z)


def past_the_coast(every=5, out=3):
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        steps = max(1, round(math.dist((ax, az), (bx, bz)) / every))
        for step in range(steps):
            x, z = ax + (bx - ax) * step / steps, az + (bz - az) * step / steps
            away = math.hypot(x, z - 70)
            yield x + out * x / away, z + out * (z - 70) / away, top(x, z)


HOUSES = [("house-1", "cube-tall", 31, 79, 270), ("house-2", "cube-long", 31, 89, 270), ("house-3", "cube-house", 28, 99, 270)]
shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "desert", "vertices": [list(at) for at in COAST],
           "points": [[round(x, 2), round(z, 2), round(y + 1, 2)] for x, z, y in (*knots(), *pool_knots(), *past_the_coast())]},
          {"id": "table", "type": "polygon", "operation": "add", "floor": 0, "theme": "desert", "vertices": [[-13, -4], [-8, -8], [2, -7], [10, -8], [14, -2], [13, 5], [7, 8], [-3, 7], [-10, 8], [-14, 2]], "height": 10}]


def group(name, held):
    return {"id": name, "name": name.capitalize(), "mirrors": True, "shapeIds": [shape["id"] for shape in held]}


layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [group("all", shapes)]}}]}


def oval(x, z, r, deep, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep, "turn": turn, **rest}


POOL = oval(4, 77, 9, 7)
modifiers = [
    {"id": "dunes", "op": "noise", "seed": 31, "sizes": [{"cell": 14, "octaves": 2, "rise": 2}], "mask": {"areas": [oval(-24, 26, 18, 7), oval(24, 26, 14, 7)]}},
    {"id": "crags", "op": "noise", "seed": 12, "sizes": [{"cell": 10, "octaves": 3, "rise": 4}], "mask": {"areas": [oval(-57, 62, 4, 36), oval(50, 62, 7, 32), oval(0, 129, 30, 5)]}},
    *[{"id": f"needle-{n}", "op": "spire", "top": rise, "taper": 1.3, "mask": {"areas": [oval(x, z, r, r, rough={"cell": 5, "share": .3, "seed": n + 3})]}} for n, (x, z, r, rise) in enumerate(((-48, 28, 6, 34), (45, 30, 6, 31)))],
    {"id": "inner-way", "op": "tunnel", "brush": "boulder", "cover": 3, "dress": False, "seed": 6, "mouth": 3, "mask": {"areas": [
        {"type": "polyline", "radius": 2.6, "rough": {"cell": 9, "share": .2, "seed": 6}, "vertices": [[41, 58, 14], [47, 57, 14], [48, 48, 14], [46, 40, 13], [38, 33, 12]]}]}},
    {"id": "tomb", "op": "chamber", "floor": 14, "height": 7, "cover": 3, "dress": False, "mask": {"areas": [oval(47, 57, 5, 7, rough={"cell": 5, "share": .15, "seed": 2})]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


SAND, STONE, CUT, RED_SAND, RED, RED_CUT = solid(12), solid(24), solid(24, 2), solid(12, 1), solid(179), solid(179, 2)
CLAY, ORANGE, GRASS, DIRT, COARSE, GRAVEL = solid(172), solid(159, 1), solid(2), solid(3), solid(3, 1), solid(13)
STRATA = bands("height", (RED, 3), (cell(3, 6, RED, ORANGE), 2), (STONE, 1), (RED_CUT, 3), (CLAY, 2), (RED, 2), (CUT, 1), (ORANGE, 2), ending="cycle", follow=70, reach=18)
DUNE = bands("depth", (SAND, 2), (STONE, 2))
OFF = {"enabled": False}
THEMES = {
    "desert": {"surface": {"material": bands("slope", (DUNE, 33), (STRATA, 57)), "depth": 3}, "wall": STRATA, "fill": STRATA, "rim": OFF},
    "court": {"surface": {"material": cell(5, 3, CUT, CUT, STONE), "depth": 1}, "wall": CUT, "fill": STONE, "rim": OFF},
    "cut": {"surface": {"material": CUT, "depth": 1}, "wall": CUT, "fill": STONE, "rim": OFF},
}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def box(x0, x1, z0, z1):
    return {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


# a sandstone stair laid head down shows its rough underside, so it paves a path where no side of it stands open
ROUGH = cell(27, 2, *[solid(128, data) for data in (4, 5, 6, 7, 4, 5)], solid(121))
CLOSED = {"kind": "blocks", "blocks": ["air"], "side": "beside", "not": True}


def paved(name, radius, *points):
    return [road(name, radius, *points), {"id": f"{name}-paving", "material": ROUGH, "outline": line(radius - .3, *points, rough={"cell": 7, "share": .2, "seed": len(name)}), "masks": [CLOSED]}]


def road(name, radius, *points, material=SAND):
    return {"id": name, "label": "path", "material": material, "outline": line(radius, *points, rough={"cell": 7, "share": .2, "seed": len(name)})}


AIR = {"kind": "blocks", "blocks": ["air"]}
ON = lambda *blocks: [AIR, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
NOISE = lambda scale, start: {"kind": "noise", "scale": scale, "from": start}
SHARE = lambda part: {"kind": "cell", "to": part}
FLAT = {"kind": "slope", "to": 34}
cx, cz = CARAVAN
FLOWERS = {"kind": "cell", "seed": 3, "cellSize": 1, "jitter": 0, "palette": [solid(38, 2), solid(38, 8), solid(37)]}
paint = [
    # one rule for the whole canyon: sand on the floor, red on the rock and on its tops
    {"id": "tops", "material": bands("depth", (RED_SAND, 1), (RED, 3)), "masks": [{"kind": "slope", "to": 40}, {"kind": "depth", "to": 3}, {"kind": "height", "from": 17}]},
    {"id": "gravel-bed", "material": cell(8, 3, SAND, STONE), "outline": line(5, (-2, 18), (-2, 26), (1, 40), (6, 52), (7, 64)), "masks": [NOISE(6, .4)]},
    {"id": "banks", "material": DUNE, "outline": box(-14, 24, 18, 94), "masks": [{"kind": "depth", "to": 4}, {"kind": "height", "to": 13}]},
    {"id": "oasis", "material": bands("depth", (GRASS, 1), (DIRT, 2)), "outline": oval(4, 77, 15, 12, 15), "masks": [ {"kind": "depth", "to": 2}, NOISE(5, .3)]},
    {"id": "oasis-floor", "material": cell(9, 2, solid(82), SAND, DIRT), "outline": POOL, "masks": [{"kind": "height", "to": 7}]},
    # the court of the inn: a star of tiles round the monument
    {"id": "inn-floor", "material": STONE, "outline": box(cx - 16, cx + 16, cz - 16, cz + 16)}, {"id": "court-frame", "material": solid(168, 1), "outline": box(cx - 10, cx + 10, cz - 10, cz + 10)},
    {"id": "court-field", "material": CUT, "outline": box(cx - 9, cx + 9, cz - 9, cz + 9)},
    *[{"id": f"star-{n}", "material": material, "outline": {"type": "polygon", "vertices": [[cx + .5 + r * math.cos(math.tau * k / 16 + .3927 * 0) * (1 if k % 2 == 0 else .62), cz + .5 + r * math.sin(math.tau * k / 16) * (1 if k % 2 == 0 else .62)] for k in range(16)]}, "masks": []}
      for n, (r, material) in enumerate(((9, solid(159, 9)), (7.6, CUT), (5.6, solid(168, 1)), (3.2, CUT)))],
    # the square before the temple: a frame of red stone, bars from the columns to the monument's round, and nothing that runs out of it
    {"id": "square-field", "material": {"kind": "checker", "size": 1, "even": CUT, "odd": STONE}, "outline": box(17, 39, 46, 70)},
    *[{"id": f"square-frame-{n}", "material": RED_CUT, "outline": box(*at)} for n, at in enumerate(((17, 39, 46, 46), (17, 39, 70, 70), (17, 17, 46, 70), (39, 39, 46, 70)))],
    *[{"id": f"square-round-{n}", "material": material, "outline": oval(TEMPLE[0] + .5, TEMPLE[1] + .5, r, r)} for n, (r, material) in enumerate(((5.6, RED_CUT), (4.6, CUT), (2.6, solid(168, 1)), (1.6, CUT)))],
    *paved("west-road", 2.3, (0, 97), (-10, 93), (-24, 91), (-31, 84), (-31, 79)), *paved("east-road", 2.3, (0, 97), (12, 94), (26, 88), (28, 78), (28, 71)),
    *paved("west-front", 2.3, (-31, 43), (-30, 34), (-24, 26), (-22, 18)), *paved("east-front", 2.3, (29, 45), (28, 34), (22, 26), (22, 18)),
    *[{"id": f"{name}-floor", "material": cell(9, 3, SAND, STONE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": name, "side": "above"}]} for name in ("inner-way", "tomb")],
    *[{"id": f"cloth-{name}", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]}
      for name in ("inn", "pavilion", *(f"camel-{n}" for n in range(5)))],
    {"id": "pale", "material": solid(121), "masks": [{"kind": "blocks", "blocks": ["sand"]}, {"kind": "height", "to": 13}, CLOSED, NOISE(4, .8)]},
    {"id": "reeds", "material": solid(31, 1), "masks": [*ON("grass block"), SHARE(.42)]},
    {"id": "blooms", "material": FLOWERS, "masks": [*ON("grass block"), NOISE(5, .6), SHARE(.3)]},
    {"id": "lilies", "material": solid(111), "masks": [*ON("water"), NOISE(4, .6), SHARE(.4)]},
    {"id": "scrub", "material": solid(32), "masks": [*ON("sand", "red sand", "coarse dirt"), NOISE(9, .45), SHARE(.09)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


spec = importlib.util.spec_from_file_location("foursuns", os.path.join(HERE, "..", "outlook-foursuns", "made.py"))
foursuns = importlib.util.module_from_spec(spec)
spec.loader.exec_module(foursuns)
styles = {**made.ALL, **{name: foursuns.ALL[name] for name in ("palm-a", "palm-b", "palm-c", "stall-red", "stall-orange")},
          "stone": {"kind": "boulder", "form": "round", "rough": {"share": .3}, "size": 1.6, "rock": cell(52, 3, solid(179), solid(24), solid(172))},
          "rock": {"kind": "boulder", "form": "round", "rough": {"share": .3}, "size": 2.4, "rock": cell(51, 3, solid(179), solid(24), solid(172))}}
BUILT = [recipe("inn", *CARAVAN, "caravanserai", height={"at": LEVEL + 1}), recipe("temple", 41, TEMPLE[1], "temple-front", turn=270, height={"at": LEVEL + 1}), recipe("pavilion", 0, 106, room="spawn-red"),
         recipe("bow", 3, 34, "natural-arch", height={"at": 11}), *[recipe(name, x, z, style, turn=turn, height={"at": LEVEL + 1}) for name, style, x, z, turn in HOUSES],
         recipe("columns-north", 28, TEMPLE[1] - 12, "colonnade", height={"at": LEVEL + 1}), recipe("columns-south", 28, TEMPLE[1] + 12, "colonnade-broken", height={"at": LEVEL + 1})]
# a caravan on its way up the dry river to the spring, and the one that has already made camp
CAMELS = [recipe(f"camel-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate((("camel-loaded", 0, 20, 180), ("camel-loaded", 2, 46, 180), ("camel", 3, 58, 180), ("camel-lying", -24, 86, 90), ("camel-lying", -33, 98, 0)))]
CAMP = [recipe(f"tent-{n}", x, z, "tent", turn=turn) for n, (x, z, turn) in enumerate(((-38, 86, 270), (-24, 101, 180)))] + [recipe("well", -17, 92)]
MARKET = [recipe(f"stall-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate((("stall-red", 22, 80, 90), ("stall-orange", 21, 90, 90), ("stall-orange", -20, 39, 0), ("rugs", -45, 38, 0)))]
JARS = [recipe(f"jars-{n}", x, z, "jars") for n, (x, z) in enumerate(((25, 84), (-31, 90), (-41, 40), (20, 97)))]
LAMPS = [recipe(f"lamp-{n}", x, z, "lamp") for n, (x, z) in enumerate(((-37, 41), (-25, 41), (25, 74), (25, 94), (-14, 86), (17, 43), (17, 73)))]
PALMS = [recipe(f"palm-{n}", x, z, ("palm-a", "palm-b", "palm-c")[n % 3], turn=90 * (n % 4)) for n, (x, z) in enumerate(((-6, 73), (15, 82), (13, 71), (-10, 85), (9, 88), (18, 76), (-15, 100), (18, 102)))]
ROCKS = [{"id": f"rock-{n}", "kind": "boulder", "style": style, "x": x, "z": z, "turn": 90 * (n % 4)} for n, (style, x, z) in enumerate((("rock", -36, 22), ("rock", 30, 21), ("rock", -6, -3), ("stone", -41, 27), ("stone", 34, 29),
    ("stone", 12, 23), ("stone", -20, 31), ("rock", -44, 97), ("stone", 30, 107)))]
CACTI = [recipe(f"cactus-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate((("saguaro-tall", -45, 33, 0), ("barrel", -39, 34, 0), ("saguaro", 34, 36, 0), ("pear", 27, 35, 0), ("saguaro-young", -17, 22, 90), ("saguaro", 16, 28, 90),
    ("barrel", 25, 23, 90), ("saguaro", -44, 84, 90), ("pear", -41, 92, 90), ("saguaro-tall", 27, 105, 90), ("barrel", 22, 109, 0), ("saguaro-young", -22, 110, 0), ("saguaro-young", 34, 73, 0), ("pear", -10, 25, 0), ("barrel", -2, 1, 0)))]
props = [*BUILT, *CAMELS, *CAMP, *MARKET, *JARS, *LAMPS, *PALMS, *CACTI, *ROCKS, {"kind": "fluid", "id": "pool", "shape": "basin", "level": 8, "fluid": "water", "outline": oval(4, 77, 9, 7)},
         recipe("carpet", 74, 0, height={"at": 42}, mirrors=False)]
CLOSE = [thing["id"] for thing in (*BUILT, *CAMELS, *CAMP, *MARKET, *JARS, *LAMPS, *CACTI) if thing["id"] != "pavilion"]
placement = [{"id": "prop back from house", "for": CLOSE, "masks": []}, {"id": "prop off object", "for": CLOSE, "masks": []}, {"id": "prop back from road", "for": CLOSE, "masks": []}]


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": .5, "y": LEVEL + 1, "z": 105.5}, "yaw": 180, "protection": [{"points": [[-9, 97], [15, 97], [15, 113], [-9, 113]]}],
                "house": {"wings": [{"corners": [[-8, 100], [8, 112]]}], "style": None}, "doors": [{"edge": "north"}], "iron": [{"x": 12.5, "y": LEVEL + 1, "z": 106.5}]}],
    "destroyables": [{"owner": "red", "name": f"{name} Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": x, "y": y + 1, "z": z}, "height": {"over": 2}}
                     for name, (x, z), y in (("Caravan", CARAVAN, LEVEL), ("Temple", TEMPLE, LEVEL))],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-38, -17], [38, -17], [38, 17], [-38, 17]]}]},
    "observer": {"point": {"x": 74, "y": 43, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 70, "y": 44, "z": -2}, "facing": "south"}, {"point": {"x": 70, "y": 44, "z": 2}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "desert", "biome": {"kind": "solid", "id": 23}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
