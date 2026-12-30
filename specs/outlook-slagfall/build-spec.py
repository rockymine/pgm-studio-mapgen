#!/usr/bin/env python3
"""Slagfall: capture the wool on the decks of an ironworks that stands on stilts over its own smoke, half turned about 0, 0.

Red holds the south. From the quay a broad yard runs round the ladle pit. The timber deck goes straight back to the rolling mill, the
grated deck goes out to the side to the power house, and the works office stands between them behind the blast furnace.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import made  # noqa: E402
from paint_rules import theme_rules  # noqa: E402

QUAY, YARD, OFFICE_DECK, THICK = 37, 38, 42, 6                                           # top courses, and how thick a deck is
SMOG, DEATH, CEILING = 14, 20, 64
OFFICE, MILL, POWER = (26, 89), (-33, 100), (80, 49)
FURNACE = (-5, 69)


# ---------------------------------------------------------------- the decks

def deck(name, course, theme, x0, x1, z0, z1):
    return {"id": name, "type": "rectangle", "operation": "add", "floor": course - THICK + 1, "height": THICK, "theme": theme, "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


FLIGHT = [deck(f"flight-{n}", YARD + 1 + n, "stone", 21, 31, 59 + 5 * n, 63 + 5 * n if n < 2 else 73) for n in range(3)]
SIDE_FLIGHT = [deck(f"side-flight-{n}", YARD + 1 + n, "stone", 4 + 3 * n, 6 + 3 * n if n < 2 else 12, 74, 80) for n in range(3)]
shapes = [
    deck("quay", QUAY, "stone", -34, 28, 17, 27), deck("yard", YARD, "stone", -40, 32, 28, 58),
    {"id": "pit", "type": "rectangle", "operation": "subtract", "min_x": -14, "max_x": 9, "min_z": 33, "max_z": 47},
    deck("timber", YARD, "timber", -40, -26, 59, 93), deck("mill-deck", YARD, "timber", -39, -27, 94, 106),
    deck("grate", YARD, "grate", 33, 73, 42, 56), deck("power-deck", YARD, "grate", 74, 86, 43, 55), deck("gangway", YARD, "grate", -25, -21, 59, 66),
    deck("casting", YARD, "casting", -20, 3, 59, 80), deck("casting-side", YARD, "casting", 4, 20, 59, 73),
    *FLIGHT, *SIDE_FLIGHT, deck("office-deck", OFFICE_DECK, "brick", 13, 40, 74, 101), deck("stack-deck", OFFICE_DECK, "casting", 41, 50, 83, 99),
    {"id": "barge", "type": "polygon", "operation": "add", "floor": QUAY - THICK + 1, "height": THICK, "theme": "grate",
     "vertices": [[-10, -4], [-6, -7], [6, -7], [10, -4], [10, 4], [6, 7], [-6, 7], [-10, 4]]},
]


# ---------------------------------------------------------------- what carries them: legs down into the smoke, girders between them, stairs on them

def block(name, x0, x1, z0, z1, floor, high, material):
    return {"id": name, "type": "rectangle", "operation": "add", "floor": floor, "height": high, "material": material, "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def plain(ident, data=0):
    return {"kind": "solid", "id": ident, "data": data}


IRON, RED_IRON, SOOTY, GREY, PALE = plain(159, 9), plain(159, 12), plain(35, 7), plain(35, 8), plain(35)
legs, girders, high_girders, smoke = [], [], [], []
# the rows of legs under a deck: x of the outer legs, z of each row, the deck's course
for n, (x0, x1, zs, course) in enumerate(((-32, -18, (19, 26), QUAY), (10, 26, (19, 26), QUAY), (-38, -18, (32, 52), YARD), (12, 30, (32, 52), YARD), (-38, -28, (64, 78, 91, 104), YARD), (-18, 0, (62, 78), YARD),
                                          (36, 50, (44, 53), YARD), (62, 84, (45, 52), YARD), (15, 38, (77, 99), OFFICE_DECK), (43, 48, (85, 97), OFFICE_DECK), (-7, 5, (-4, 3), QUAY))):
    under = course - THICK
    for m, row in enumerate(zs):
        for k, leg in enumerate((x0, x1)):
            legs.append(block(f"leg-{n}-{m}-{k}", leg, leg + 1, row, row + 1, 6, under - 5, IRON))
        girders.append(block(f"girder-{n}-{m}", x0, x1 + 1, row, row, SMOG + 7, 1, RED_IRON))
        high_girders.append(block(f"beam-{n}-{m}", x0 - 1, x1 + 2, row, row + 1, under, 1, RED_IRON))
    for k, leg in enumerate((x0, x1)):
        high_girders.append(block(f"sill-{n}-{k}", leg, leg + 1, zs[0], zs[-1], under, 1, RED_IRON))
        girders.append(block(f"tie-{n}-{k}", leg, leg, zs[0], zs[-1], SMOG + 7, 1, RED_IRON))
# smoke in billows: each cloud is five heaps of wool that run into each other, each heap a stack of discs that narrows upward
for n in range(17):
    x, z = -92 + 184 * (n * .7548776662 % 1), 36 + 74 * (n * .5698402910 % 1)
    for k in range(5):
        away, turn = (0, 0) if not k else (6 + 3 * (n * k * .37 % 1), 1.3 * k + n)
        cx, cz, r = x + 1.7 * away * math.cos(turn), max(33, z + away * math.sin(turn)), (8.5 if not k else 4.5 + 2.5 * (n * k * .61 % 1))
        for up in range(5):
            reach = r * math.sqrt(1 - (up / 5) ** 2)
            smoke.append({"id": f"smoke-{n}-{k}-{up}", "type": "ellipse", "operation": "add", "floor": 9, "height": 2 + up + (not k), "material": (SOOTY, SOOTY, GREY, GREY, PALE)[up],
                          "center_x": round(cx, 1), "center_z": round(cz, 1), "radius": round(reach * 1.25, 1), "radius_z": round(reach, 1), "turn": 0})
# a sheet of bedrock under every deck, a block in from its edge, so that nobody digs through the floor into the smoke
keel = [block(f"keel-{shape['id']}", shape["min_x"] + 1, shape["max_x"] - 2, shape["min_z"] + (shape["id"] != "yard"), shape["max_z"] - 2, shape["floor"] - 1, 1, plain(7)) for shape in shapes if "min_x" in shape and shape["id"] not in ("pit", "yard")]
keel += [block(f"keel-yard-{n}", *box, YARD - THICK, 1, plain(7)) for n, box in enumerate(((-39, 31, 28, 31), (-39, 31, 48, 58), (-39, -16, 32, 47), (10, 31, 32, 47)))]
CLIMB = lambda data: plain(109, data)                                                    # a stair of stone bricks: 0 east, 1 west, 2 south, 3 north
stairs = [block(f"step-{n}", 21, 31, row, row, YARD + 1 + n, 1, CLIMB(2)) for n, row in enumerate((58, 63, 68, 73))]
stairs += [block(f"side-step-{n}", x, x, 74, 80, YARD + 1 + n, 1, CLIMB(0)) for n, x in enumerate((3, 6, 9, 12))]


def things(name, held, mirrors=True):
    return {"id": name, "name": name.capitalize(), "base_y": 0, "piece": name, "layout": {"shapes": held, "groups": [{"id": f"{name}-all", "name": "All", "mirrors": mirrors, "shapeIds": [s["id"] for s in held]}]}}


MADE = {"keel": keel, "legs": legs, "girders": girders, "beams": high_girders, "stairs": stairs, "smoke": smoke}
layout = {"pieces": [{"id": name, "name": name.capitalize(), "kind": "object"} for name in MADE], "layers": [
    {"id": "ground", "name": "Decks", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "works", "name": "Works", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}},
    *[things(name, held) for name, held in MADE.items()]]}


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


STONE, ANDESITE, FLAG, COBBLE, GRAVEL, SETT = solid(1), solid(1, 5), solid(1, 6), solid(4), solid(13), solid(98)
BRICK, SAND, SOOT, PLATE, RUST = solid(45), solid(12), solid(159, 15), solid(159, 9), solid(159, 12)
SPRUCE, DARK, AMBER, GLOW = solid(5, 1), solid(5, 5), solid(159, 4), solid(159, 1)
TEAM = {"kind": "teamTint", "blockId": 159, "neutral": solid(159, 8)}
GIRDER = {"kind": "wallRun", "runs": [{"material": RUST, "length": 3}, {"material": PLATE, "length": 1}]}
EDGE = bands("depth", (SETT, 1), (PLATE, 1), (GIRDER, 2), (PLATE, 2))
FLOORS = {"stone": PLATE, "timber": DARK, "grate": PLATE, "casting": PLATE, "brick": PLATE}      # the frames; the fields between them are drawn below
THEMES = {name: theme_rules(STONE, EDGE, floor, 1) for name, floor in FLOORS.items()}


def area(x0, x1, z0, z1):
    return {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def ring(name, box, *materials):
    """A field drawn as frames in frames, each a block wide, from its edge to its middle; the last one fills the rest."""
    x0, x1, z0, z1 = box
    return [{"id": f"{name}-{n}", "material": material, "outline": area(x0 + n, x1 - n, z0 + n, z1 - n)} for n, material in enumerate(materials) if x0 + n <= x1 - n and z0 + n <= z1 - n]


def stripes(name, box, base, line, along="x", every=3):
    """A field of one block with lines across it, the same on both sides of its middle."""
    x0, x1, z0, z1 = box
    low, high = (x0, x1) if along == "x" else (z0, z1)
    rows = [at for at in range(low, high + 1) if min(at - low, high - at) % every == every - 1]
    return [{"id": name, "material": base, "outline": area(*box)},
            *[{"id": f"{name}-{n}", "material": line, "outline": area(at, at, z0, z1) if along == "x" else area(x0, x1, at, at)} for n, at in enumerate(rows)]]


def chess(name, box, even, odd, size=1):
    return [{"id": name, "material": {"kind": "checker", "size": size, "even": even, "odd": odd}, "outline": area(*box)}]


HAZARD = {"kind": "checker", "size": 2, "even": AMBER, "odd": SOOT}

AIR = {"kind": "blocks", "blocks": ["air"]}
CLOTHED = ("office", "mill", "power", "loco")
FURNACE_FLOOR = (-14, 3, 60, 78)
FIELDS = [
    *chess("quay-1", (-33, -23, 20, 26), STONE, ANDESITE), *stripes("quay-2", (-21, -11, 20, 26), STONE, ANDESITE), *ring("quay-3", (-9, 3, 20, 26), STONE, ANDESITE, STONE),
    *stripes("quay-4", (5, 15, 20, 26), STONE, ANDESITE), *chess("quay-5", (17, 27, 20, 26), STONE, ANDESITE),
    {"id": "ballast", "material": GRAVEL, "outline": area(-39, 31, 29, 31)},
    *stripes("yard-1", (-39, -29, 33, 44), STONE, ANDESITE, "z"), *chess("yard-2", (-27, -17, 33, 44), STONE, ANDESITE), *chess("yard-3", (-39, -29, 46, 57), STONE, ANDESITE), *ring("yard-4", (-27, -17, 46, 57), STONE, ANDESITE, STONE),
    *stripes("yard-5", (-15, -4, 49, 57), STONE, ANDESITE), *stripes("yard-6", (-2, 9, 49, 57), STONE, ANDESITE),
    *chess("yard-7", (11, 20, 33, 44), STONE, ANDESITE), *stripes("yard-8", (22, 31, 33, 44), STONE, ANDESITE, "z"), *ring("yard-9", (11, 20, 46, 57), STONE, ANDESITE, STONE), *chess("yard-10", (22, 31, 46, 57), STONE, ANDESITE),
    # the way to the mill: planks laid in turn across and in frames
    *stripes("timber-1", (-39, -27, 60, 68), SPRUCE, DARK, "z", 4), *ring("timber-2", (-39, -27, 70, 79), SPRUCE, SPRUCE, DARK, SPRUCE), *stripes("timber-3", (-39, -27, 84, 92), SPRUCE, DARK, "z", 4),
    # the way to the power house: large squares, then bars, then squares
    *[{"id": f"grate-side-{z}", "material": FLAG, "outline": area(33, 73, z, z)} for z in (43, 55)],
    *chess("grate-1", (36, 44, 45, 53), PLATE, FLAG, 3), *stripes("grate-2", (48, 58, 45, 53), PLATE, FLAG, "x", 2), *chess("grate-3", (63, 71, 45, 53), PLATE, FLAG, 3),
    # the casting floor: beds of sand with the channels between them, and an apron of stone under the furnace
    *stripes("beds-1", (-19, -15, 60, 79), SAND, solid(24, 2), "z", 3), *stripes("beds-2", (5, 19, 60, 72), SAND, solid(24, 2), "x", 3), *ring("apron", FURNACE_FLOOR, SOOT, STONE),
    *ring("office-court", (14, 39, 75, 100), STONE, STONE, ANDESITE, STONE), *ring("stack-floor", (42, 49, 84, 98), STONE, ANDESITE, STONE),
    *ring("barge-floor", (-7, 6, -5, 4), FLAG, PLATE), *chess("barge-field", (-6, 5, -4, 3), PLATE, FLAG, 2),
    # a floor in a house is never the block of its walls
    {"id": "office-floor", "material": SPRUCE, "outline": area(19, 33, 84, 94)}, {"id": "mill-floor", "material": DARK, "outline": area(-38, -28, 95, 105)}, {"id": "power-floor", "material": SPRUCE, "outline": area(75, 85, 44, 54)},
]
paint = [
    # the edge of every deck over the smoke is marked: the team's colour at the front, black and yellow at the pit and before the walls
    {"id": "front-line", "material": TEAM, "outline": area(-34, 28, 17, 18)},
    *[{"id": f"pit-edge-{n}", "material": HAZARD, "outline": area(*box)} for n, box in enumerate(((-15, 9, 32, 32), (-15, 9, 47, 47), (-15, -15, 32, 47), (9, 9, 32, 47)))],
    # every deck is a frame with fields in it, and a pattern ends inside its field
    *FIELDS,
    *[{"id": f"cloth-{name}", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in CLOTHED],
    {"id": "rails", "material": solid(66, 1), "outline": area(-39, 31, 30, 30), "masks": [AIR, {"kind": "blocks", "blocks": ["gravel"], "side": "below"}]},
]


# ---------------------------------------------------------------- what stands on them

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


PLAY = [recipe("office", *OFFICE, room="spawn-red"), recipe("mill", *MILL, "rolling-mill", room="wool-red-red", turn=0), recipe("power", *POWER, "power-house", room="wool-red-orange", turn=270)]
YARDS = [
    recipe("furnace", *FURNACE), recipe("stove-1", -16, 63, "stove"), recipe("stove-2", -16, 71, "stove"), recipe("moulds", -13, 76), recipe("chimney", 46, 87), recipe("chimney-2", 46, 95, "chimney"),
    recipe("loco", -26, 30, "locomotive", turn=90), recipe("wagon-1", -9, 30, "wagon", turn=90), recipe("wagon-hot", 5, 30, "wagon-hot", turn=90), recipe("wagon-coal", 28, 30, "wagon-coal", turn=90),
    recipe("pipes-1", -10, 24, "pipes"), recipe("pipes-2", 40, 44, "pipes-short"), recipe("pipes-3", 44, 55, "pipes-short"),
    recipe("ore", -36, 45, "heap-ore"), recipe("coal", 28, 41, "heap-coal"), recipe("pigs-1", -38, 66, "pigs"), recipe("pigs-2", -29, 74, "pigs"), recipe("pigs-3", 3, 21, "pigs"),
    recipe("barrels-1", -29, 62, "barrels"), recipe("barrels-2", 54, 54, "barrels"), recipe("barrels-3", 36, 75, "barrels"), recipe("barrels-4", -8, 55, "barrels"), recipe("pigs-4", 54, 43, "pigs"),
    recipe("crane", 0, 0, mirrors=False),
]
LAMPS = [recipe(f"lamp-{n}", x, z, "lamp") for n, (x, z) in enumerate(((-33, 20), (26, 20), (-24, 44), (13, 44), (-38, 57), (31, 54), (-38, 73), (-39, 89), (53, 44), (70, 43), (15, 76), (40, 80), (-18, 57), (0, 78)))]
props = [*PLAY, *YARDS, *LAMPS, recipe("airship", 62, 0, height={"at": 54}, mirrors=False)]
CLOSE = [thing["id"] for thing in (*YARDS, *LAMPS)]
placement = [{"id": "piece back from house", "for": CLOSE, "masks": []}, {"id": "piece off object", "for": CLOSE, "masks": []}, {"id": "piece back from road", "for": CLOSE, "masks": []}]


# ---------------------------------------------------------------- how it is played

def room(at, colour, box, facing, stand):
    x, z = at
    x0, x1, z0, z1 = box
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}],
            "spawn": {"x": x + stand[0] + .5, "y": YARD + 1, "z": z + stand[1] + .5}, "house": {"wings": [{"corners": [[x - 5, z - 5], [x + 5, z + 5]]}], "style": None, "chests": [[2, 9], [8, 9]] if facing == "north" else [[9, 3], [9, 7]]},
            "doors": [{"edge": facing}]}


OTHER = {"north": "south", "west": "east"}


def turned(piece, name, owner, colour=None):
    back = lambda points, off=0: [[-x - off, -z - off] for x, z in points]
    key = "spawn" if colour else "point"
    out = piece | {"id": name, "protection": [{"points": back(piece["protection"][0]["points"])}], key: {**piece[key], "x": -piece[key]["x"], "z": -piece[key]["z"]},
                   "house": piece["house"] | {"wings": [{"corners": back(piece["house"]["wings"][0]["corners"], 1)[::-1]}]}, "doors": [{"edge": OTHER[piece["doors"][0]["edge"]]}]}
    if colour:
        out["house"]["chests"] = [[10 - a, 10 - b] for a, b in piece["house"]["chests"]]
        return out | {"owner": owner, "color": colour}
    out["house"]["monuments"] = [[14 - a, 10 - b] for a, b in piece["house"]["monuments"]]
    return out | {"team": owner, "yaw": 0, "iron": [{**at, "x": -at["x"], "z": -at["z"]} for at in piece["iron"]]}


x, z = OFFICE
RED = {"id": "spawn-red", "team": "red", "point": {"x": x + .5, "y": OFFICE_DECK + 1, "z": z - .5}, "yaw": 180, "protection": [{"points": [[13, 81], [38, 81], [38, 95], [13, 95]]}],
       "house": {"wings": [{"corners": [[x - 7, z - 5], [x + 7, z + 5]]}], "style": None, "monuments": [[2, 8], [12, 8]]}, "doors": [{"edge": "north"}], "iron": [{"x": 14.5, "y": OFFICE_DECK + 1, "z": 84.5}]}
WOOLS = [room(MILL, "red", (-39, -26, 94, 107), "north", (0, 1)), room(POWER, "orange", (74, 87, 43, 56), "west", (1, 0))]
MILL_WALL, POWER_WALL = 82, 62
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24, "killHeight": DEATH,
    "spawns": [RED, turned(RED, "spawn-blue", "blue")],
    "wools": [*WOOLS, turned(WOOLS[0], "wool-blue-blue", "blue", "blue"), turned(WOOLS[1], "wool-blue-light_blue", "blue", "light_blue")],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-28, -17], [28, -17], [28, 17], [-28, 17]]}]},
    "structures": {"walls": [{"points": [[-40, MILL_WALL], [-25, MILL_WALL]], "topY": YARD + 3}, {"points": [[POWER_WALL, 42], [POWER_WALL, 57]], "topY": YARD + 3}],
                   "chests": [{"x": -37, "z": MILL_WALL - 2, "facing": "north"}, {"x": -29, "z": MILL_WALL - 2, "facing": "north"},
                              {"x": POWER_WALL - 2, "z": 45, "facing": "west"}, {"x": POWER_WALL - 2, "z": 53, "facing": "west"}]},
    "observer": {"point": {"x": 62, "y": 55, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 60, "y": 56, "z": -4}, "facing": "south"}, {"point": {"x": 60, "y": 56, "z": 4}, "facing": "north"}]},
    "gamemodes": ["ctw"],
}
refinement = {
    "themes": THEMES, "mapTheme": "stone", "biome": {"kind": "solid", "id": 4}, "paint": paint,
    "dressing": {"recipes": made.ALL, "pieces": made.kinds(props, made.ALL), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
