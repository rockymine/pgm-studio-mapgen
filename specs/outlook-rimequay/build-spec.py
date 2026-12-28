#!/usr/bin/env python3
"""Rimequay: capture the flag in a snowed-in harbour town, half turned about 0, 0.

Two trading ships froze in side by side between two quays, and their decks are the way across. Each town keeps its flag on
the floor of a warehouse whose roof fell in: open from the quay, and from the town only by a loft that drops into it.
Red is north, z < 0.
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
from sculpt.layers import compile_layers  # noqa: E402
from cave_rules import cave_rules  # noqa: E402
from snow_rules import snow_rules  # noqa: E402

ICE, QUAY, TOWN = 8, 12, 18                                                            # top courses
FLAG, SPAWN = (4, -36), (-27, -80)


# ---------------------------------------------------------------- the ground

def slab(name, x0, x1, z0, z1, course, theme):
    """Level ground from the first to the last column of each axis, both included."""
    return {"id": name, "type": "rectangle", "operation": "add", "floor": 0, "height": course + 1, "relief_scope": "hold", "theme": theme,
            "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def land(name, course, theme, *ring):
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "height": course + 1, "relief_scope": "hold", "theme": theme, "vertices": [list(at) for at in ring]}


def flight(name, x0, x1, foot, low, head, high):
    """Steps along z, from the edge of one level to the edge of the other."""
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "height_mode": "level", "skirt": 0, "keepClear": True, "theme": "steps",
            "vertices": [[x0, foot], [x1 + 1, foot], [x1 + 1, head], [x0, head]], "anchor_heights": [low + 1, low + 1, high + 1, high + 1]}


def wall(name, x0, x1, z0, z1, course):
    """A wall of brick that holds a level up, or stands on its edge."""
    return slab(name, x0, x1, z0, z1, course, "masonry")


def cheek(name, x, foot, low, head, high):
    """The wall along one side of a stair, one block over its steps."""
    return flight(name, x, x, foot, low + 1, head, high + 1) | {"theme": "masonry"}


EDGE = -45                                                                             # the row of the town's wall
BUTTRESSES = (-50, -42, -34, -20, -12, 38, 45, 51)
WALLS = [
    *[wall(f"town-wall-{n}", x0, x1, EDGE, EDGE, TOWN + 1) for n, (x0, x1) in enumerate(((-52, -32), (-23, -7), (15, 28), (36, 52)))],
    *[wall(f"pier-{n}", x, x + 1, EDGE, EDGE, TOWN + 2) for n, x in enumerate((*BUTTRESSES, 16, 24))],
    *[wall(f"buttress-{n}", x, x + 1, EDGE + 1, EDGE + 1, TOWN - 1) for n, x in enumerate(BUTTRESSES)],
    *[wall(f"buttress-foot-{n}", x, x + 1, EDGE + 2, EDGE + 2, QUAY + 2) for n, x in enumerate(BUTTRESSES)],
    cheek("cheek-0", -31, -31, QUAY, -44, TOWN), cheek("cheek-1", -24, -31, QUAY, -44, TOWN), cheek("cheek-2", 29, -31, QUAY, -44, TOWN), cheek("cheek-3", 35, -31, QUAY, -44, TOWN),
    wall("quay-wall-west", -52, 15, -19, -19, QUAY), wall("quay-wall-east", 26, 35, -19, -19, QUAY), wall("quay-wall-end", 49, 52, -19, -19, QUAY),
    wall("canal-wall-west", 15, 15, -44, -19, QUAY), wall("canal-wall-east", 26, 26, -44, -19, QUAY),
    wall("mole-wall-west", 35, 35, -19, -5, QUAY), wall("mole-wall-east", 49, 49, -19, -5, QUAY), wall("mole-wall-head", 35, 49, -5, -5, QUAY),
]
DRIFTS = [(-42, -6, 7, 4), (26, -3, 7, 4), (-27, -14, 6, 3)]                           # snow blown over the ice: x, z, half its size



def blown(x, z, wide, deep, seed):
    """An outline that bulges and draws in, longer to one side as wind leaves snow."""
    return [[round(x + wide * (1 + .22 * math.sin(2 * a + seed) + .12 * math.cos(5 * a)) * math.cos(a), 1), round(z + deep * (1 + .22 * math.cos(3 * a + seed)) * math.sin(a), 1)]
            for a in (step * math.pi / 8 for step in range(16))]


FELL = [(-52, -86), (-20, -89), (12, -88), (52, -85), (56, -96), (51, -107), (34, -113), (10, -116), (-14, -114), (-36, -112), (-50, -106), (-57, -96)]


def fell_top(x, z):
    """How high the hill behind the town stands: level at the town, a wall of crags at the back."""
    back = max(0, min(1, (-88 - z) / 19))
    return TOWN - 1 + (13 + 7 * (abs(x) / 50) ** 2 - 6 * (abs(x + 27) < 12)) * back ** 1.4


shapes = [
    *WALLS,
    land("harbour", ICE, "ice", (-52, -20), (-55, -12), (-53, -3), (-56, 6), (-52, 14), (-54, 20), (52, 20), (55, 12), (53, 3), (56, -6), (52, -14), (54, -20)),
    slab("quay-west", -52, 15, -45, -19, QUAY, "quay"),
    slab("quay-east", 26, 52, -45, -19, QUAY, "quay"),
    slab("canal", 16, 25, -45, -19, ICE, "ice"),
    slab("mole", 35, 49, -20, -5, QUAY, "quay"),
    land("town", TOWN, "town", (-52, -44), (52, -44), (55, -58), (52, -70), (54, -90), (-53, -90), (-55, -74), (-52, -60)),
    {"id": "fell", "type": "polygon", "operation": "add", "floor": 0, "theme": "fell", "vertices": [list(at) for at in FELL],
     "points": [[x + .5, z + .5, round(fell_top(x, z) + 1, 2)] for x in range(-62, 63, 6) for z in range(-122, -83, 4)]},
    flight("stair-west", -30, -25, -31, QUAY, -46, TOWN), flight("stair-east", 30, 34, -31, QUAY, -46, TOWN),
    flight("slip-west", -34, -30, -10, ICE, -19, QUAY), flight("slip-middle", -2, 1, -10, ICE, -19, QUAY), flight("slip-east", 28, 31, -10, ICE, -19, QUAY),
]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "side", "name": "One side", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def built(name, recipe, x0, y0, z0):
    """A recipe as the layers of one drawn thing: no prop may stand so near a flag, a drawn room may."""
    cells = {(x + x0, y + y0, z + z0): (block, data) for part in recipe["parts"] for x, y, z, block, data in part["blocks"]}
    layers = compile_layers(cells, prefix=f"{name}-", layer_prefix=f"{name}-run-", thing=name, group_name=name)
    for shape in (shape for layer in layers for shape in layer["layout"]["shapes"]):
        block, data = shape.pop("theme")
        shape["material"] = {"kind": "solid", "id": block, "data": data}
    return layers


layout["layers"] += built("warehouse", made.ALL["warehouse"], FLAG[0], QUAY + 1, FLAG[1] - 1)
layout["layers"] += built("floe", made.ALL["floe"], 74, 33, 0)                          # where those who watch stand
layout["things"] = [{"id": "warehouse", "kind": "object"}, {"id": "floe", "kind": "object"}]

for shape in shapes:
    if shape["id"] == "harbour":
        del shape["relief_scope"]                                                      # the drifts lie on it

modifiers = [
    *[{"id": f"drift-{n}", "op": "mound", "rise": 2, "power": 1.5, "mask": {"areas": [{"type": "polygon", "vertices": blown(x, z, wide, deep, n)}]}} for n, (x, z, wide, deep) in enumerate(DRIFTS)],
    {"id": "crags", "op": "noise", "seed": 9, "sizes": [{"cell": 13, "octaves": 2, "rise": 5}], "mask": {"areas": [
        {"type": "polygon", "vertices": [[-48, -97], [48, -97], [44, -106], [10, -112], [-34, -108]]}]}},
    # the old drain: out of the canal, under the houses, up a ladder into the yard behind them
    {"id": "drain", "op": "tunnel", "brush": "tube", "cover": 3, "mask": {"areas": [
        {"type": "polyline", "radius": 2, "vertices": [[21, -40, ICE + 1], [21, -50, ICE + 1], [21, -56, ICE + 1], [16, -57, ICE + 1]]}]}},
    {"id": "drain-shaft", "op": "shaft", "floor": ICE + 1, "ladder": True, "mask": {"areas": [{"type": "ellipse", "center_x": 16, "center_z": -54, "radius": 1.5, "radius_z": 1.5}]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


SNOW, PACKED, STONE, ANDESITE, COBBLE, GRAVEL = solid(80), solid(174), solid(1), solid(1, 5), solid(4), solid(13)
BRICK, CRACKED, MOSSY, PLANK, DARK = solid(98), solid(98, 2), solid(98, 1), solid(5, 1), solid(5, 5)
WALLING = cell(5, 3, BRICK, BRICK, ANDESITE, BRICK, COBBLE, CRACKED)
PAVING = cell(6, 2, BRICK, ANDESITE, BRICK, solid(1, 6))
ROCK = cell(7, 5, STONE, ANDESITE, STONE, ANDESITE, COBBLE, rise=3)
STREET = cell(8, 2, COBBLE, GRAVEL, ANDESITE)
BRICKWORK = cell(12, 3, solid(45), solid(45), solid(45), solid(1, 1), rise=2)
THEMES = {
    "ice": {"surface": {"material": PACKED, "depth": 2}, "wall": PACKED, "fill": PACKED, "rim": {"enabled": False}},
    "quay": {"surface": {"material": PAVING, "depth": 1}, "wall": ROCK, "fill": ROCK, "rim": {"material": solid(1, 6), "depth": 1}},
    "masonry": {"surface": {"material": solid(1, 6), "depth": 1}, "wall": BRICKWORK, "fill": BRICKWORK, "rim": {"enabled": False}},
    "steps": {"surface": {"material": solid(1, 6), "depth": 1}, "wall": WALLING, "fill": WALLING, "rim": {"enabled": False}},
    "town": {"surface": {"material": bands("depth", (SNOW, 1), (solid(3), 2)), "depth": 3}, "wall": ROCK, "fill": ROCK, "rim": {"material": solid(1, 6), "depth": 1}},
    "fell": {"surface": {"material": bands("slope", (bands("depth", (SNOW, 1), (solid(3), 2)), 42), (cell(3, 3, SNOW, ANDESITE, STONE), 10), (ROCK, 38)), "depth": 3},
             "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def area(x0, x1, z0, z1):
    return {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def road(name, radius, *points):
    return {"id": name, "label": "path", "material": STREET, "outline": line(radius, *points)}


paint = [
    *cave_rules("drain-shaft"),
    {"id": "drift-ice", "material": SNOW, "outline": area(-57, 57, -45, 20), "masks": [{"kind": "height", "from": ICE, "to": ICE}, {"kind": "noise", "seed": 14, "scale": 9, "from": .5}]},
    {"id": "clear-ice", "material": solid(174), "outline": area(-57, 57, -45, 20), "masks": [{"kind": "height", "from": ICE, "to": ICE}, {"kind": "voronoi", "seed": 3, "cellSize": 11, "to": .8}]},
    *[{"id": f"drift-snow-{n}", "material": SNOW, "outline": {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide + 1, "radius_z": deep + 1},
       "masks": [{"kind": "height", "from": ICE + 1, "to": ICE + 3}]} for n, (x, z, wide, deep) in enumerate(DRIFTS)],
    {"id": "drift-quay", "material": SNOW, "outline": area(-52, 52, -45, -5), "masks": [{"kind": "height", "from": QUAY, "to": QUAY}, {"kind": "noise", "seed": 15, "scale": 7, "from": .58}]},
    {"id": "floor", "material": cell(9, 2, PLANK, PLANK, DARK), "outline": area(-4, 12, -43, -31)},
    road("front", 1.5, (-48, -48), (-27, -48), (4, -48), (32, -48), (48, -48)),
    road("street", 2.5, (-39, -75), (-36, -67), (-27, -65), (4, -65), (34, -65), (37, -70)),
    road("spawn-way", 2.5, (-27, -73), (-27, -65), (-27, -45)),
    road("alley", 1.5, (4, -65), (4, -45)),
    road("canal-way", 1.5, (32, -48), (32, -55), (32, -65)),
    *[{"id": f"cliff-{n}", "material": ROCK, "outline": area(x0, x1, z, z), "masks": [{"kind": "depth", "to": 24}, {"kind": "height", "to": course}]}
      for n, (x0, x1, z, course) in enumerate(((-52, -51, EDGE, QUAY), (51, 52, EDGE, QUAY), (-52, -51, -19, ICE), (51, 52, -19, ICE)))],
    {"id": "drain-hatch", "label": "path", "material": DARK, "outline": area(14, 17, -56, -53)},
    {"id": "threshold", "material": PLANK, "outline": area(2, 6, -46, -45)},
    *snow_rules(1, name="fell-snow", outline={"type": "polygon", "vertices": [list(at) for at in FELL]}),
    *snow_rules(1, name="town-snow", masks=[{"kind": "blocks", "side": "below", "blocks": ["snow block", "polished andesite"]},
                                               {"kind": "height", "from": 14}]),
]

# ---------------------------------------------------------------- what stands on it


def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


HOUSES = [recipe(f"house-{n}", x, z, f"house-{style}", turn=turn) for n, (style, x, z, turn) in enumerate((
    ("white", -45, -55, 0), ("orange", -36, -55, 0), ("slate", -18, -55, 0), ("ochre", -10, -55, 0), ("slate", -2, -55, 0), ("slate", 11, -55, 0),
    ("orange", 40, -55, 0), ("slate", 47, -55, 0),
    ("ochre", -47, -75, 90), ("orange", -11, -74, 0), ("white", 27, -75, 0), ("ochre", 37, -76, 0), ("slate", 46, -75, 0)))]
GOODS = [recipe(f"goods-{n}", x, z, style, turn=turn, height={"at": y + 1}) for n, (style, x, z, turn, y) in enumerate((
    ("stack", -14, -24, 0, QUAY), ("stack", -40, -28, 90, QUAY), ("crates", -20, -36, 0, QUAY), ("barrels", -9, -33, 90, QUAY), ("crates", 12, -23, 0, QUAY), ("stack", -47, -38, 0, QUAY),
    ("stack", 38, -26, 0, QUAY), ("barrels", 45, -33, 0, QUAY), ("crates", 28, -39, 90, QUAY), ("crates", 47, -8, 0, QUAY),
    ("crates", 25, -52, 90, TOWN), ("barrels", 27, -56, 0, TOWN), ("barrels", 10, -70, 0, TOWN), ("crates", -47, -68, 0, TOWN)))]
LAMPS = [recipe(f"lamp-{n}", x, z, "lamp", height={"at": y + 1}) for n, (x, z, y) in enumerate((
    (-22, -21, QUAY), (-44, -21, QUAY), (14, -26, QUAY), (28, -21, QUAY), (48, -21, QUAY), (-14, -46, TOWN), (20, -46, TOWN), (-40, -46, TOWN), (45, -46, TOWN), (-34, -69, TOWN), (-20, -69, TOWN), (19, -58, TOWN), (41, -68, TOWN), (-42, -67, TOWN)))]
TREES = showcase.trees()
SPRUCES = [n for n in TREES if n.startswith(("tiny-spruce", "tall-spruce"))]
styles = {**made.ALL, **{n: TREES[n]["style"] for n in SPRUCES}}
WOOD = [("tall-spruce-1", -46, -96), ("tiny-spruce-1", -38, -92), ("tall-spruce-4", -34, -101), ("tiny-spruce-3", -16, -92), ("tall-spruce-2", -9, -101), ("tiny-spruce-2", 14, -93),
        ("tall-spruce-5", 21, -100), ("tiny-spruce-4", 30, -92), ("tall-spruce-3", 40, -101), ("tiny-spruce-5", 48, -93), ("tall-spruce-7", 5, -105), ("tall-spruce-6", -23, -106),
        ("tiny-spruce-1", 17, -76), ("tiny-spruce-4", 50, -64)]
props = [
    recipe("ship", -11, 0, height={"at": ICE + 1}),
    recipe("planks", 0, 0, height={"at": ICE + 6}),
    recipe("lighthouse", 42, -13, height={"at": QUAY + 1}),
    recipe("canal-bridge", 21, -24, "footbridge", height={"at": QUAY}),
    recipe("crane", -24, -26, height={"at": QUAY + 1}),
    recipe("church", 4, -77),
    {"id": "town-hall", "kind": "recipe", "style": "house-spawn", "x": SPAWN[0], "z": SPAWN[1], "room": "spawn-red"},
    *[recipe(f"drain-light-{n}", x, z, "light", height={"at": ICE + 1}) for n, (x, z) in enumerate(((22, -48), (22, -56)))],
    recipe("racks", -46, -31, height={"at": QUAY + 1}), recipe("racks-2", -46, -27, "racks", height={"at": QUAY + 1}),
    recipe("boat-0", -23, -10, "boat", turn=90, height={"at": ICE + 1}), recipe("boat-1", 44, 2, "boat", height={"at": ICE + 1}),
    recipe("boat-3", 23, -34, "boat", height={"at": ICE + 1}),
    recipe("hut", 23, -13, height={"at": ICE + 1}, turn=270), recipe("sledge-0", -39, -14, "sledge", height={"at": ICE + 1}, turn=90),
    recipe("sledge-1", 34, 1, "sledge", height={"at": ICE + 1}),
    *HOUSES, *GOODS, *LAMPS, *[recipe(f"tree-{n}", x, z, style, turn=90 * (n % 4)) for n, (style, x, z) in enumerate(WOOD)],
]
# the harbour is close: goods lean on walls, the warehouse is the flag's own room, lamps stand on the edge of a street
CLOSE = [thing["id"] for thing in (*HOUSES, *GOODS, *LAMPS)] + ["hut", "crane", "church", "lighthouse", "canal-bridge", "town-hall"]
placement = [{"id": "prop back from house", "for": CLOSE, "masks": []},
             {"id": "prop back from road", "for": CLOSE, "masks": [{"kind": "blocks", "of": "path", "side": "across", "within": 0, "not": True}]}]

# ---------------------------------------------------------------- how it is played

x, z = SPAWN
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"team": "red", "point": {"x": x + .5, "y": TOWN + 1, "z": z + .5}, "yaw": 0,
                "protection": [{"points": [[x - 7, z - 7], [x + 8, z - 7], [x + 8, z + 9], [x - 7, z + 9]]}],
                "house": {"wings": [{"corners": [[x - 5, z - 5], [x + 5, z + 5]]}], "style": None}, "doors": [{"edge": "south"}]}],
    "flags": [{"team": "red", "name": "Red Flag", "posts": [{"at": {"x": FLAG[0] + .5, "y": QUAY + 1, "z": FLAG[1] + .5}, "yaw": 0}], "capture": "anytime"}],
    "scoreLimit": 5, "timeLimit": {"duration": "15m"},
    "observer": {"point": {"x": 74, "y": 33, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 74, "y": 34, "z": -4}, "facing": "south"}, {"point": {"x": 74, "y": 34, "z": 3}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "town", "biome": {"kind": "solid", "id": 12}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement},
    "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
