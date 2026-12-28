#!/usr/bin/env python3
"""Gallowglass: capture the wool below a white tower house, half turned about 0, 0.

The idea is Revetment's, a fort above a green, drawn new. The green lies in front with a hole in its middle, two lanes leave it at the
sides and run back to a weaving hall and a dye house, and the castle with the spawn stands between them over the void. Every tower
belongs to the castle. Red is south, z > 0.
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

FRONT, LOW, GREEN, YARD = 9, 10, 11, 15                                                  # top courses
KEEP, WEAVERS, DYERS, GATE = (0, 97), (-43, 95), (42, 99), (0, 62)                       # the middle of each building
CEILING = 37


# ---------------------------------------------------------------- the ground

def land(name, course, theme, *ring, **rest):
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "height": course + 1, "theme": theme, "vertices": [list(at) for at in ring], **rest}


def drum(name, x, z):
    return {"id": name, "type": "ellipse", "operation": "add", "floor": 0, "height": YARD + 1, "theme": "castle", "center_x": x + .5, "center_z": z + .5, "radius": 5.6}


shapes = [
    land("green-front", FRONT, "heath", (-31, 16), (-9, 16), (-8, 22), (8, 22), (9, 16), (31, 16), (33, 27), (31, 40), (-31, 40), (-33, 28)),
    land("green-low", LOW, "heath", (-32, 25), (-24, 23), (-14, 24), (-7, 27), (6, 27), (15, 25), (25, 24), (32, 26), (31, 40), (-31, 40)),
    land("green", GREEN, "heath", (-32, 33), (-23, 31), (-14, 32), (13, 31), (24, 32), (32, 33), (31, 53), (17, 54), (-16, 53), (-31, 53)),
    land("lane-west", GREEN, "heath", (-28, 38), (-43, 37), (-50, 41), (-51, 50), (-50, 60), (-50, 83), (-49, 87), (-49, 102), (-36, 102), (-36, 87), (-35, 83), (-35, 53), (-28, 53)),
    land("lane-east", GREEN, "heath", (28, 38), (42, 37), (49, 40), (51, 48), (50, 58), (50, 87), (49, 91), (49, 106), (36, 106), (36, 91), (35, 87), (35, 53), (28, 53)),
    {"id": "hole", "type": "polygon", "operation": "subtract", "vertices": [[-10, 32], [10, 32], [10, 46], [-10, 46]]},
    *[{"id": f"causeway-{n}", "type": "rectangle", "operation": "add", "floor": 0, "height": GREEN + 1 + n, "theme": "castle",
       "min_x": -5, "max_x": 6, "min_z": 50 + 2 * n + (n > 0), "max_z": 62} for n in range(0, 4)],
    {"id": "yard", "type": "rectangle", "operation": "add", "floor": 0, "height": YARD + 1, "theme": "castle", "min_x": -20, "max_x": 21, "min_z": 61, "max_z": 111},
    drum("gate-west", -7, 62), drum("gate-east", 7, 62), drum("corner-west", -19, 109), drum("corner-east", 19, 109),
    {"id": "rock-west", "type": "rectangle", "operation": "add", "floor": 0, "height": GREEN + 1, "theme": "tartan", "min_x": -49, "max_x": -36, "min_z": 87, "max_z": 102},
    {"id": "rock-east", "type": "rectangle", "operation": "add", "floor": 0, "height": GREEN + 1, "theme": "tartan", "min_x": 36, "max_x": 49, "min_z": 91, "max_z": 106},
    {"id": "stone", "type": "polygon", "operation": "add", "floor": 0, "height": FRONT + 1, "theme": "heath",
     "vertices": [[-8, -3], [-3, -6], [5, -5], [9, -1], [9, 4], [4, 7], [-4, 6], [-8, 2]]},
]
team = [shape["id"] for shape in shapes if shape["id"] != "stone"]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "team", "name": "Team island", "mirrors": True, "shapeIds": team + ["stone"]}]}}]}


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


def tint(block, neutral):
    return {"kind": "teamTint", "blockId": block, "neutral": neutral}


def runs(*rows):
    return {"kind": "wallRun", "runs": [{"material": m, "length": w} for m, w in rows]}


GRASS, DIRT, COARSE, PODZOL, GRAVEL = solid(2), solid(3), solid(3, 1), solid(3, 2), solid(13)
STONE, ANDESITE, FLAG, COBBLE, MOSSY, BRICK = solid(1), solid(1, 5), solid(1, 6), solid(4), solid(48), solid(98)
WHITE, INK, SLATE, COAL = solid(159, 0), solid(159, 15), solid(159, 9), solid(173)
TEAM = tint(159, WHITE)
DARK_ROCK, GREY_ROCK = cell(7, 5, SLATE, SLATE, STONE), cell(8, 4, STONE, ANDESITE)
ROCK = bands("height", (DARK_ROCK, 3), (GREY_ROCK, 2), (DARK_ROCK, 2), (ANDESITE, 1), ending="cycle", follow=60, reach=16)
TURF = bands("depth", (cell(9, 5, GRASS, GRASS, GRASS, PODZOL, GRASS), 1), (DIRT, 2))
MASONRY = bands("height", (cell(12, 2, COBBLE, MOSSY, COBBLE), 4), (cell(13, 2, BRICK, COBBLE, BRICK), 3), (cell(14, 2, BRICK, BRICK, solid(98, 2)), 9))
SETTS = cell(16, 2, ANDESITE, GRAVEL, COBBLE)
YARD_FLOOR = cell(15, 2, FLAG, FLAG, ANDESITE, COBBLE)
# the tartan on the rock below each wool room: broad bands of the team's colour and black that cross, and thin white lines over both
WARP = runs((TEAM, 4), (INK, 2), (TEAM, 1), (INK, 2))
DARK_WARP = runs((INK, 4), (COAL, 2), (INK, 1), (COAL, 2))
LINE = runs((WHITE, 1), (TEAM, 3), (WHITE, 1), (INK, 4))
TARTAN = bands("height", (WARP, 3), (DARK_WARP, 2), (LINE, 1), (DARK_WARP, 2), ending="cycle")
OFF = {"enabled": False}
THEMES = {
    "heath": {"surface": {"material": TURF, "depth": 3}, "wall": ROCK, "fill": ROCK, "rim": OFF},
    "tartan": {"surface": {"material": TURF, "depth": 1}, "wall": TARTAN, "fill": STONE, "rim": OFF},
    "castle": {"surface": {"material": YARD_FLOOR, "depth": 1}, "wall": MASONRY, "fill": STONE, "rim": OFF},
}


def area(x0, x1, z0, z1):
    return {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def road(name, radius, *points, material=cell(21, 2, GRAVEL, COARSE, GRAVEL, ANDESITE)):
    return {"id": name, "label": "path", "material": material,
            "outline": {"type": "polyline", "radius": radius, "rough": {"cell": 7, "share": .2, "seed": len(name)}, "vertices": [[x + .5, z + .5] for x, z in points]}}


def patch(radius, *points, seed):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": 6, "share": .25, "seed": seed}, "vertices": [[x + .5, z + .5] for x, z in points]}


def plaid(name, at):
    """The same tartan on a room's floor, eleven by eleven, as a carpet of stained clay."""
    x, z = at
    laid = [{"id": f"{name}-ground", "material": TEAM, "outline": area(x - 5, x + 5, z - 5, z + 5)}]
    for a in (-3, 3):
        laid += [{"id": f"{name}-dark-x{a}", "material": INK, "outline": area(x + a - 1, x + a + 1, z - 5, z + 5)},
                 {"id": f"{name}-dark-z{a}", "material": INK, "outline": area(x - 5, x + 5, z + a - 1, z + a + 1)}]
    for a in (-3, 0, 3):
        laid += [{"id": f"{name}-line-x{a}", "material": WHITE, "outline": area(x + a, x + a, z - 5, z + 5)},
                 {"id": f"{name}-line-z{a}", "material": WHITE, "outline": area(x - 5, x + 5, z + a, z + a)}]
    return laid


ON = lambda *blocks: [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
NOISE = lambda scale, start: {"kind": "noise", "scale": scale, "from": start}
WILD = {"kind": "height", "to": YARD - 1}                                                   # the lawns in the ward are mown
SHARE = lambda part: {"kind": "cell", "to": part}
HEATHER = {"kind": "cell", "seed": 3, "cellSize": 3, "jitter": 40, "warp": 1, "palette": [solid(38, 2), solid(38, 2), solid(38, 7)]}
paint = [
    *plaid("carpet-west", WEAVERS), *plaid("carpet-east", DYERS),
    {"id": "keep-floor", "material": {"kind": "checker", "size": 1, "even": FLAG, "odd": SLATE}, "outline": area(-6, 6, 92, 102)},
    # the ward: lawns either side of the way in, straw and mud before the stalls, soil under the gardens
    *[{"id": f"lawn-{name}", "material": bands("depth", (GRASS, 1), (DIRT, 2)), "outline": outline, "masks": [{"kind": "depth", "to": 2}]} for name, outline in (
        ("west", patch(5, (-12, 83), (-11, 90), seed=4)), ("east", patch(4.5, (12, 89), (12, 94), seed=6)), ("gate", patch(4.5, (11, 76), (14, 77), seed=9)),
        ("knot", area(-18, -8, 94, 108)), ("orchard", area(8, 18, 94, 108)), ("back", area(-7, 7, 104, 108)))],
    {"id": "stall-mud", "material": cell(25, 2, COARSE, DIRT, GRAVEL), "outline": patch(4.5, (9, 83), (9, 88), seed=5)},
    {"id": "forge-ash", "material": cell(26, 2, GRAVEL, ANDESITE, solid(159, 9)), "outline": patch(4, (-13, 75), (-11, 80), seed=7)},
    road("gate-way", 2, (0, 91), (0, 78), (0, 62), (0, 49), material=SETTS),
    road("postern-west-way", 1.5, (0, 74), (-8, 70), (-20, 67), (-43, 67), material=SETTS), road("postern-east-way", 1.5, (0, 75), (9, 71), (20, 71), (43, 71), material=SETTS),
    road("green-way", 2, (-19, 15), (-20, 25), (-17, 36), (-14, 47), (0, 50), (14, 47), (17, 37), (15, 26), (14, 15)),
    road("west-way", 2, (-14, 48), (-28, 48), (-39, 46), (-44, 56), (-43, 72), (-43, 89)),
    road("east-way", 2, (14, 48), (28, 48), (39, 46), (44, 56), (42, 74), (42, 93)),
    {"id": "kerb", "material": cell(24, 2, COBBLE, MOSSY, COBBLE), "outline": area(-18, 18, 64, 108),
     "masks": [{"kind": "blocks", "of": "curtain", "side": "around", "within": 2}, {"kind": "blocks", "of": "path", "not": True}, {"kind": "height", "from": YARD, "to": YARD}]},
    *[{"id": f"cloth-{name}", "material": tint(35, solid(35, 0)), "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]}
      for name in ("keep", "curtain", "butts", "weavers", "dyers", "rack-west", "rack-west-2", "rack-east", "rack-east-2")],
    {"id": "heather", "material": HEATHER, "masks": [WILD, *ON("grass block", "podzol"), NOISE(10, .58), SHARE(.55)]},
    {"id": "ferns", "material": solid(31, 2), "masks": [WILD, *ON("grass block", "podzol"), NOISE(9, .5), SHARE(.18)]},
    {"id": "grass", "material": solid(31, 1), "masks": [WILD, *ON("grass block"), NOISE(14, .35), SHARE(.35)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


TREES = showcase.trees()
styles = {**made.ALL, **{name: TREES[name]["style"] for name in ("tall-spruce-1", "tall-spruce-3", "birch-1")}}
ROOMS = [recipe("keep", *KEEP, room="spawn-red"), recipe("weavers", *WEAVERS, "weaving-hall", room="wool-red-red"), recipe("dyers", *DYERS, "dye-house", room="wool-red-orange")]
CASTLE = [recipe("curtain", *GATE, height={"at": YARD + 1}), recipe("bridge-west", -21, 67, turn=180, height={"at": GREEN}), recipe("bridge-east", 21, 71, height={"at": GREEN}),
          recipe("smithy", -11, 76, turn=90), recipe("stable", 12, 83, turn=270), recipe("well", -13, 87), recipe("cart", 14, 64, turn=90),
          recipe("bales-yard", -16, 83, "bales"), recipe("knot-garden", -14, 100), recipe("orchard", 13, 100), recipe("butts", -2, 106),
          *[recipe(f"hedge-{n}", x, z, "hedge-row") for n, (x, z) in enumerate(((-7, 76), (7, 76)))]]
GREENS = [recipe("croft-west", -26, 38, "croft-long"), recipe("croft-east", 27, 38, "croft", turn=180), recipe("croft-front", 25, 24, "croft", turn=90),
          recipe("stones", 0, 0), recipe("pen", -30, 26), recipe("cart-green", -13, 27, "cart"),
          recipe("rack-west", -48, 56, "rack", turn=90), recipe("rack-west-2", -38, 52, "rack", turn=90), recipe("rack-east", 47, 52, "rack", turn=90), recipe("rack-east-2", 47, 61, "rack", turn=90),
          recipe("bales-west", -39, 60, "bales"), recipe("bales-east", 37, 60, "bales")]
WOODS = [recipe(f"tree-{n}", x, z, style, turn=90 * (n % 4)) for n, (style, x, z) in enumerate((
    ("tall-spruce-1", -46, 42), ("tall-spruce-3", 46, 43), ("birch-1", -29, 20), ("birch-1", 11, 27)))]
props = [*CASTLE, *ROOMS, *GREENS, *WOODS, recipe("broch", 74, 0, height={"at": 26}, mirrors=False)]
CLOSE = [thing["id"] for thing in props if thing["kind"] == "recipe"]
placement = [{"id": "prop back from house", "for": CLOSE, "masks": []},
             {"id": "prop back from road", "for": CLOSE, "masks": [{"kind": "blocks", "of": "path", "side": "across", "within": 0, "not": True}]}]


# ---------------------------------------------------------------- how it is played

def room(at, colour, x0, x1, z0, z1):
    """A wool room whose building is an object, its door to the north."""
    x, z = at
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}],
            "spawn": {"x": x + .5, "y": GREEN + 1, "z": z + 1.5}, "house": {"wings": [{"corners": [[x - 5, z - 5], [x + 5, z + 5]]}], "style": None, "chests": [[2, 1], [8, 1], [1, 9], [9, 9]]}, "doors": [{"edge": "north"}]}


def turned(piece, name, owner, colour=None):
    """The same piece on the other side."""
    back = lambda points, off=0: [[-x - off, -z - off] for x, z in points]
    key = "spawn" if colour else "point"
    out = piece | {"id": name, "protection": [{"points": back(piece["protection"][0]["points"])}], key: {**piece[key], "x": -piece[key]["x"], "z": -piece[key]["z"]},
                   "house": piece["house"] | {"wings": [{"corners": back(piece["house"]["wings"][0]["corners"], 1)[::-1]}]}, "doors": [{"edge": "south"}]}
    if colour:
        out["house"]["chests"] = [[10 - a, 10 - b] for a, b in piece["house"]["chests"]]
        return out | {"owner": owner, "color": colour}
    out["house"]["monuments"] = [[12 - a, 10 - b] for a, b in piece["house"]["monuments"]]
    return out | {"team": owner, "yaw": 0, "iron": [{**at, "x": -at["x"], "z": -at["z"]} for at in piece["iron"]]}


x, z = KEEP
RED = {"id": "spawn-red", "team": "red", "point": {"x": x + .5, "y": YARD + 1, "z": z - .5}, "yaw": 180, "protection": [{"points": [[-8, 88], [13, 88], [13, 92], [8, 92], [8, 103], [-8, 103]]}],
       "house": {"wings": [{"corners": [[x - 6, z - 5], [x + 6, z + 5]]}], "style": None, "monuments": [[2, 8], [10, 8]]}, "doors": [{"edge": "north"}], "iron": [{"x": 10.5, "y": YARD + 1, "z": 89.5}]}
WOOLS = [room(WEAVERS, "red", -49, -36, 87, 102), room(DYERS, "orange", 36, 49, 91, 106)]
WEST_WALL, EAST_WALL = 77, 81
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 20,
    "spawns": [RED, turned(RED, "spawn-blue", "blue")],
    "wools": [*WOOLS, turned(WOOLS[0], "wool-blue-blue", "blue", "blue"), turned(WOOLS[1], "wool-blue-light_blue", "blue", "light_blue")],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-31, -16], [31, -16], [31, 16], [-31, 16]]}], "water": True},
    "structures": {"walls": [{"points": [[-51, WEST_WALL], [-34, WEST_WALL]], "topY": GREEN + 3}, {"points": [[34, EAST_WALL], [51, EAST_WALL]], "topY": GREEN + 3}],
                   "chests": [{"x": x, "z": z - 2, "facing": "north"} for x, z in ((-46, WEST_WALL), (-39, WEST_WALL), (39, EAST_WALL), (46, EAST_WALL))]},
    "observer": {"point": {"x": 71, "y": 26, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 71, "y": 27, "z": -3}, "facing": "south"}, {"point": {"x": 71, "y": 27, "z": 3}, "facing": "north"}]},
    "gamemodes": ["ctw"],
}
refinement = {
    "themes": THEMES, "mapTheme": "heath", "biome": {"kind": "solid", "id": 3}, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement},
    "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
