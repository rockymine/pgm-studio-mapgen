#!/usr/bin/env python3
"""Vesperhold: capture the wool in an abbey on white rock over the sea, half turned about 0, 0.

The arrangement is a composed board (`POST /compose/map`, the descriptor in outlook-vesperhold.compose.json), and its shapes
keep their ids. The composer's hole becomes the shaft inside the cloister, its front line three terraces of vines, its two
stones the piers of a fallen bridge. Red is south, z > 0.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
import made  # noqa: E402
import showcase  # noqa: E402

FRONT, FIRST, SECOND, COURT, HIGH, LOW = 9, 10, 11, 12, 13, 11                          # top courses
SPAWN, SCRIPTORIUM, PRESS = (-19, 98), (-42, 65), (42, 81)                              # the middle of each building


# ---------------------------------------------------------------- the ground

def land(name, course, theme, *ring, **rest):
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "height": course + 1, "theme": theme, "vertices": [list(at) for at in ring], **rest}


shapes = [
    land("frontline-9", FRONT, "terrace", (-27, 16), (-12, 16), (-12, 24), (4, 24), (4, 16), (27, 16), (27, 22), (29, 27), (28, 34), (25, 41), (-25, 41), (-28, 35), (-29, 29), (-27, 23)),
    land("terrace-first", FIRST, "terrace", (-30, 30), (-19, 28), (-8, 27), (4, 28), (16, 29), (30, 28), (28, 34), (25, 41), (-25, 41), (-28, 35)),
    land("terrace-second", SECOND, "terrace", (-29, 36), (-17, 35), (-5, 34), (7, 34), (18, 35), (29, 34), (25, 41), (-25, 41)),
    land("hub-9", COURT, "abbey", (-24, 41), (-11, 40), (2, 40), (13, 41), (25, 41), (31, 42), (32, 48), (30, 54), (24, 55), (24, 70), (24, 80), (25, 88), (27, 95), (25, 101), (15, 101), (13, 92), (12, 88), (-26, 88), (-28, 81), (-24, 74)),
    land("wool-a-9", COURT, "abbey", (-47, 44), (-24, 44), (-24, 56), (-36, 56), (-36, 71), (-47, 71), (-47, 57), (-49, 52), (-48, 47)),
    land("scriptorium-yard", HIGH, "abbey", (-47, 44), (-35, 44), (-35, 56), (-36, 56), (-36, 71), (-47, 71), (-47, 57), (-49, 52), (-48, 47)),
    land("wool-b-9", LOW, "abbey", (24, 56), (44, 56), (49, 59), (50, 64), (48, 69), (48, 87), (37, 87), (37, 68), (24, 68)),
    land("spawn-9", HIGH, "abbey", (-28, 87), (-9, 87), (-7, 96), (-9, 107), (-13, 115), (-21, 120), (-30, 116), (-34, 105), (-32, 94)),
    land("mid-stone-0-9", FRONT, "abbey", (8, -4), (17, -5), (21, -2), (20, 4), (11, 5), (7, 2)),
    {"id": "void-1-cut", "type": "rectangle", "operation": "subtract", "min_x": -8, "max_x": 8, "min_z": 56, "max_z": 72},
]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "team", "name": "Team island", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def ellipse(x, z, wide, deep, seed=None):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep, **({"rough": {"cell": 5, "share": .3, "seed": seed}} if seed else {})}


modifiers = [
    {"id": "crag", "op": "butte", "top": 23, "cliff": 1.6, "talus": 5, "apron": .5, "mask": {"areas": [ellipse(-22, 115, 11, 6, 4)]}},
    {"id": "crag-top", "op": "butte", "top": 30, "cliff": 1.5, "talus": 2, "apron": .3, "mask": {"areas": [ellipse(-26, 116, 6, 4, 7)]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def solid_biome(number):
    return {"kind": "solid", "id": number}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


GRASS, DIRT, COARSE, GRAVEL = solid(2), solid(3), solid(3, 1), solid(13)
STONE, DIORITE, POLISHED, ANDESITE, SMOOTHED = solid(1), solid(1, 3), solid(1, 4), solid(1, 5), solid(1, 6)
PALE, GREY = cell(7, 4, POLISHED, DIORITE, POLISHED), cell(5, 3, ANDESITE, STONE)
ROCK = bands("height", (PALE, 4), (GREY, 1), (PALE, 3), (GREY, 2), (PALE, 5), (GREY, 1)) | {"follow": 40, "reach": 16}   # beds of chalk with thin grey ones between
ROCK["stack"]["ending"] = "cycle"
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
SOIL = bands("depth", (cell(9, 3, GRASS, COARSE, GRASS), 1), (DIRT, 2))
DUST = cell(21, 2, GRAVEL, COARSE, GRAVEL)
BOARDS = solid(5, 1)
PAVING = {"kind": "checker", "size": 1, "even": POLISHED, "odd": SMOOTHED}
THEMES = {
    "abbey": {"surface": {"material": bands("slope", (TURF, 34), (cell(3, 3, COARSE, STONE), 8), (ROCK, 48)), "depth": 3}, "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
    "terrace": {"surface": {"material": SOIL, "depth": 3}, "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
}


def area(x0, x1, z0, z1):
    return {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def road(name, radius, *points):
    return {"id": name, "label": "path", "material": DUST, "outline": {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points]}}


VINES = [("vines", -24, 31), ("vines", -11, 30), ("vines", 5, 31), ("vines-short", 20, 31), ("vines-short", -23, 38), ("vines", -11, 37), ("vines", 5, 37), ("vines-short", 20, 38)]


def patch(x, z, wide, deep, seed):
    """An uneven round outline for a paint rule."""
    reach = [1 + .16 * math.sin(3 * n + seed) + .1 * math.sin(5 * n + 2 * seed) for n in (math.tau * k / 20 for k in range(20))]
    return {"type": "polygon", "vertices": [[round(x + wide * r * math.cos(math.tau * k / 20)), round(z + deep * r * math.sin(math.tau * k / 20))] for k, r in enumerate(reach)]}


SUNNY, WATERED = solid_biome(35), solid_biome(1)                                          # dry gold on the rock, green where the monks water
paint = [
    {"id": "garden", "biome": WATERED, "outline": patch(0, 66, 24, 22, 11)},
    {"id": "spawn-green", "biome": WATERED, "outline": patch(-19, 92, 9, 9, 12)},
    *[{"id": f"vines-green-{n}", "biome": WATERED, "outline": area(x - 1, x + (7 if style == "vines" else 4), z - 1, z + 1)} for n, (style, x, z) in enumerate(VINES)],
    *[{"id": f"row-{n}", "material": cell(30 + n, 2, COARSE, DIRT, COARSE), "outline": area(x - 1, x + (7 if style == "vines" else 4), z - 1, z + 1)} for n, (style, x, z) in enumerate(VINES)],
    {"id": "cloister-walk", "material": PAVING, "outline": area(-14, 13, 50, 77)},
    {"id": "church-floor", "material": PAVING, "outline": area(16, 22, 80, 96)},
    *[{"id": f"floor-{name}", "material": floor, "outline": area(x - wide, x + wide, z - 3, z + 3)} for name, (x, z), wide, floor in (
        ("gatehouse", SPAWN, 3, PAVING), ("scriptorium", SCRIPTORIUM, 3, BOARDS), ("press-house", PRESS, 3, solid(1, 6)), ("refectory", (26, 48), 2, BOARDS))],
    road("spawn-way", 2, (-19, 94), (-19, 88), (-19, 66), (-18, 50), (-12, 45)),
    road("front-way", 1.5, (-20, 16), (-20, 22), (-15, 28), (-15, 37), (-12, 45)),
    road("east-front", 1.5, (15, 16), (15, 28), (15, 37), (12, 44), (0, 46), (-12, 45)),
    road("scriptorium-way", 2, (-12, 45), (-20, 49), (-32, 50), (-42, 50), (-42, 60)),
    road("press-way", 2, (12, 44), (17, 50), (18, 58), (22, 62), (34, 62), (42, 64), (42, 76)),
    road("church-way", 1.5, (18, 58), (19, 68), (19, 78)),
    road("refectory-way", 1, (13, 43), (19, 42), (26, 42)),
    *[{"id": name, "material": material, "outline": area(-49, 49, 16, 119), "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["grass block"], "side": "below"},
                                                                                     {"kind": "noise", "scale": 9, "from": start}, {"kind": "cell", "to": share}]}
      for name, material, start, share in (("blooms", {"kind": "cell", "seed": 3, "cellSize": 1, "jitter": 0, "palette": [solid(37), solid(38, 8)]}, .6, .12), ("grass", solid(31, 1), .4, .25))],
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


TREES = showcase.trees()
styles = {**made.ALL, "olive": TREES["small-olive-1"]["style"], "olive-wide": TREES["small-olive-2"]["style"],
          "rock": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 2.2, "rock": cell(51, 2, DIORITE, STONE)}}
HOUSES = [recipe("church", 19, 88, height={"at": COURT + 1}), recipe("refectory", 26, 48, height={"at": COURT + 1})]
ROOMS = [{"id": name, "kind": "recipe", "style": style, "x": x, "z": z, "room": room} for name, style, (x, z), room in (
    ("gatehouse", "house-spawn", SPAWN, "spawn-red"), ("scriptorium", "scriptorium", SCRIPTORIUM, "wool-red-red"), ("press-house", "press-house", PRESS, "wool-red-orange"))]
GOODS = [recipe(f"goods-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate((
("barrels", 40, 57, 0), ("barrels", 47, 64, 90), ("barrels", 21, 47, 0), ("bed-lavender", -8, 82, 0), ("bed-daisy", 1, 83, 0), ("bed-lavender", -22, 60, 90), ("bed-daisy", -22, 68, 90)))]
props = [
    recipe("cloister", 0, 64, height={"at": COURT + 1}), *HOUSES, *ROOMS,
    recipe("pier", 14, 0), recipe("bridgehead", 15, 18), recipe("bridgehead-west", -20, 19, "bridgehead", turn=180),
    *[recipe(f"vines-{n}", x, z, style) for n, (style, x, z) in enumerate(VINES)], *GOODS,
    *[recipe(f"cypress-{n}", x, z, style, turn=90 * (n % 4)) for n, (style, x, z) in enumerate((
        ("cypress-tall", -27, 83), ("cypress", -11, 84), ("cypress-tall", 11, 85), ("cypress", 22, 73), ("cypress-tall", -45, 47), ("cypress", -31, 98), ("cypress-tall", 46, 60),
        ("cypress", -23, 43)))],
    *[recipe(f"olive-{n}", x, z, style, turn=90 * n) for n, (style, x, z) in enumerate((("olive-wide", -25, 26), ("olive", 24, 24), ("olive-wide", -32, 107)))],
    recipe("eyrie", 66, 0, height={"at": 28}, mirrors=False),
]
CLOSE = [thing["id"] for thing in props if thing["kind"] == "recipe"]
placement = [{"id": "prop back from house", "for": CLOSE, "masks": []},
             {"id": "prop back from road", "for": CLOSE, "masks": [{"kind": "blocks", "of": "path", "side": "across", "within": 0, "not": True}]}]


# ---------------------------------------------------------------- how it is played

def room(x, z, course, colour, x0, x1, z0, z1):
    """A wool room whose building is an object, its door to the north."""
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}],
            "spawn": {"x": x + .5, "y": course + 1, "z": z + 1.5}, "house": {"wings": [{"corners": [[x - 4, z - 4], [x + 4, z + 4]]}], "style": None, "chests": [[1, 1], [7, 1], [1, 7], [7, 7]]}, "doors": [{"edge": "north"}]}


def turned(piece, name, owner, colour=None):
    """The same piece on the other side."""
    back = lambda points, off=0: [[-x - off, -z - off] for x, z in points]
    key = "spawn" if colour else "point"
    out = piece | {"id": name, "protection": [{"points": back(piece["protection"][0]["points"])}], key: {**piece[key], "x": -piece[key]["x"], "z": -piece[key]["z"]},
                   "house": piece["house"] | {"wings": [{"corners": back(piece["house"]["wings"][0]["corners"], 1)[::-1]}]} | ({} if colour else {"monuments": [[7, 1], [1, 1]]}), "doors": [{"edge": "south"}]}
    return out | ({"owner": owner, "color": colour} if colour else {"team": owner, "yaw": 0, "iron": [{**at, "x": -at["x"], "z": -at["z"]} for at in piece["iron"]]})


x, z = SPAWN
RED = {"id": "spawn-red", "team": "red", "point": {"x": x + .5, "y": HIGH + 1, "z": z + .5}, "yaw": 180, "protection": [{"points": [[-27, 87], [-9, 87], [-9, 106], [-27, 106]]}],
       "house": {"wings": [{"corners": [[x - 4, z - 4], [x + 4, z + 4]]}], "style": None, "monuments": [[1, 7], [7, 7]]}, "doors": [{"edge": "north"}], "iron": [{"x": -10.5, "y": HIGH + 1, "z": 91.5}]}
WOOLS = [room(*SCRIPTORIUM, HIGH, "red", -47, -36, 58, 71), room(*PRESS, LOW, "orange", 37, 48, 74, 87)]
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [RED, turned(RED, "spawn-blue", "blue")],
    "wools": [*WOOLS, turned(WOOLS[0], "wool-blue-blue", "blue", "blue"), turned(WOOLS[1], "wool-blue-light_blue", "blue", "light_blue")],
    "build": {"areas": [{"points": [[-27, -16], [27, -16], [27, 16], [-27, 16]]}], "water": True},
    "structures": {"walls": [{"points": [[-27, 44], [-27, 56]], "topY": COURT + 3}, {"points": [[32, 56], [32, 68]], "topY": LOW + 3}],
                   "chests": [{"x": -26, "z": 47, "facing": "east"}, {"x": -26, "z": 53, "facing": "east"}, {"x": 30, "z": 60, "facing": "west"}, {"x": 30, "z": 65, "facing": "west"}]},
    "observer": {"point": {"x": 66, "y": 28, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 66, "y": 29, "z": -3}, "facing": "south"}, {"point": {"x": 66, "y": 29, "z": 3}, "facing": "north"}]},
    "gamemodes": ["ctw"],
}
refinement = {
    "themes": THEMES, "mapTheme": "abbey", "biome": SUNNY, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement},
    "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
