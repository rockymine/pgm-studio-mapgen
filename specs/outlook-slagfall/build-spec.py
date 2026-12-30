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


IRON, RED_IRON, BLACK, SOOTY, GREY = plain(159, 9), plain(159, 12), plain(35, 15), plain(35, 7), plain(35, 8)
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
            smoke.append({"id": f"smoke-{n}-{k}-{up}", "type": "ellipse", "operation": "add", "floor": 9, "height": 2 + up + (not k), "material": (BLACK, BLACK, SOOTY, SOOTY, GREY)[up],
                          "center_x": round(cx, 1), "center_z": round(cz, 1), "radius": round(reach * 1.25, 1), "radius_z": round(reach, 1), "turn": 0})
# a sheet of bedrock under every deck, a block in from its edge, so that nobody digs through the floor into the smoke
keel = [block(f"keel-{shape['id']}", shape["min_x"] + 1, shape["max_x"] - 2, shape["min_z"] + (shape["id"] != "yard"), shape["max_z"] - 2, shape["floor"] - 1, 1, plain(7)) for shape in shapes if "min_x" in shape and shape["id"] not in ("pit", "yard")]
keel += [block(f"keel-yard-{n}", *box, YARD - THICK, 1, plain(7)) for n, box in enumerate(((-39, 31, 28, 31), (-39, 31, 48, 58), (-39, -16, 32, 47), (10, 31, 32, 47)))]


def around(shape, box):
    """The sheet of `shape` as four strips round `box`: the ground a house stands on takes the block below it, so no bedrock lies under a floor."""
    x0, x1, z0, z1 = box
    a, b, c, d, y = shape["min_x"], shape["max_x"] - 1, shape["min_z"], shape["max_z"] - 1, shape["floor"]
    strips = ((a, b, c, z0 - 1), (a, b, z1 + 1, d), (a, x0 - 1, z0, z1), (x1 + 1, b, z0, z1))
    return [block(f"{shape['id']}-{n}", *strip, y, 1, plain(7)) for n, strip in enumerate(strips) if strip[0] <= strip[1] and strip[2] <= strip[3]]


HOUSES = {"keel-office-deck": (19, 33, 84, 94), "keel-mill-deck": (-38, -28, 95, 105), "keel-power-deck": (75, 85, 44, 54)}
keel = [strip for shape in keel for strip in (around(shape, HOUSES[shape["id"]]) if shape["id"] in HOUSES else [shape])]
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


def planks(name, box):
    """Boards along x, in pairs of stairs that lean apart so that a gap half a block deep lies between them, and a dark board between two pairs."""
    x0, x1, z0, z1 = box
    kind = {0: SPRUCE, 1: solid(134, 3), 2: solid(134, 2), 3: DARK}
    return [{"id": name, "material": SPRUCE, "outline": area(*box)}, *[{"id": f"{name}-{z}", "material": kind[(z - z0) % 4], "outline": area(x0, x1, z, z)} for z in range(z0, z1 + 1)]]


FIELDS = [
    *chess("quay-1", (-33, -23, 20, 26), STONE, ANDESITE), *stripes("quay-2", (-21, -11, 20, 26), STONE, ANDESITE), *ring("quay-3", (-9, 3, 20, 26), STONE, ANDESITE, STONE),
    *stripes("quay-4", (5, 15, 20, 26), STONE, ANDESITE), *chess("quay-5", (17, 27, 20, 26), STONE, ANDESITE),
    # the track: sleepers across the ballast, two rails of steel along it
    {"id": "ballast", "material": GRAVEL, "outline": area(-39, 31, 28, 32)}, *[{"id": f"sleeper-{x}", "material": DARK, "outline": area(x, x, 28, 32)} for x in range(-38, 32, 2)],
    *[{"id": f"rail-{z}", "material": solid(43, 8), "outline": area(-39, 31, z, z)} for z in (29, 31)],
    *stripes("yard-1", (-39, -29, 33, 44), STONE, ANDESITE, "z"), *chess("yard-2", (-27, -17, 33, 44), STONE, ANDESITE), *chess("yard-3", (-39, -29, 46, 57), STONE, ANDESITE), *ring("yard-4", (-27, -17, 46, 57), STONE, ANDESITE, STONE),
    *stripes("yard-5", (-15, -4, 49, 57), STONE, ANDESITE), *stripes("yard-6", (-2, 9, 49, 57), STONE, ANDESITE),
    *chess("yard-7", (11, 20, 33, 44), STONE, ANDESITE), *stripes("yard-8", (22, 31, 33, 44), STONE, ANDESITE, "z"), *ring("yard-9", (11, 20, 46, 57), STONE, ANDESITE, STONE), *chess("yard-10", (22, 31, 46, 57), STONE, ANDESITE),
    # the way to the mill: planks laid in turn across and in frames
    *planks("timber-1", (-39, -27, 60, 68)), *ring("timber-2", (-39, -27, 70, 79), SPRUCE, SPRUCE, DARK, SPRUCE), *planks("timber-3", (-39, -27, 84, 92)),
    # the way to the power house: large squares, then bars, then squares
    *[{"id": f"grate-side-{z}", "material": FLAG, "outline": area(33, 73, z, z)} for z in (43, 55)],
    *chess("grate-1", (36, 44, 45, 53), PLATE, FLAG, 3), *stripes("grate-2", (48, 58, 45, 53), PLATE, FLAG, "x", 2), *chess("grate-3", (63, 71, 45, 53), PLATE, FLAG, 3),
    # the casting floor: beds of sand with the channels between them, and an apron of stone under the furnace
    *[{"id": f"apron-{n}", "material": m, "outline": area(*box)} for n, (m, box) in enumerate(((SOOT, (-19, 3, 60, 79)), (SOOT, (4, 9, 60, 72)), (STONE, (-18, 3, 61, 78)), (STONE, (4, 8, 61, 71)), (SAND, (10, 19, 60, 72))))],
    # the iron runs from the tap hole along a channel into the beds, brightest near the furnace
    {"id": "runner-edge", "material": SETT, "outline": area(-7, 10, 61, 63)}, {"id": "runner-tap", "material": GLOW, "outline": area(-5, -5, 62, 63)}, {"id": "runner", "material": GLOW, "outline": area(-5, 14, 62, 62)}, {"id": "trunk", "material": GLOW, "outline": area(14, 15, 62, 65)}, {"id": "trunk-cool", "material": SOOT, "outline": area(14, 15, 66, 71)},
    *[{"id": f"mould-{z}-{x}", "material": AMBER if z < 65 else SOOT, "outline": area(x, x + 2, z, z)} for z in (64, 66, 68, 70) for x in (11, 16)],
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
]


# ---------------------------------------------------------------- what stands on them

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


PLAY = [recipe("office", *OFFICE, **{"for": "spawn-red"}), recipe("mill", *MILL, "rolling-mill", **{"for": "wool-red-red"}, turn=0), recipe("power", *POWER, "power-house", **{"for": "wool-red-orange"}, turn=270)]
YARDS = [
    recipe("furnace", *FURNACE), recipe("chimney", 46, 87), recipe("chimney-2", 46, 95), recipe("cast", 10, 60), recipe("coke", -9, 77, "bunker-coke"),
    recipe("loco", -19, 30), recipe("coal-car", 22, 30), recipe("stop", 31, 30, turn=180), recipe("stop-2", -39, 30, "stop"),
    recipe("ore", -38, 36, "bunker-ore"), recipe("coal", 23, 36, "bunker-coal"), recipe("ladle", 15, 51),
    recipe("beams-1", -19, 22, "beams"), recipe("pipes-1", -7, 23, "pipes"), recipe("coils-1", 19, 23, "coils-2"),
    recipe("coils-2", -37, 74, "coils"), recipe("coils-3", -31, 74, "coils"), recipe("coils-4", -25, 51, "coils-2"),
    recipe("pipes-2", 36, 44, "pipes"), recipe("pipes-3", 36, 54, "pipes"), recipe("beams-2", 47, 45, "beams"),
    recipe("barrels-1", -38, 61, "barrels"), recipe("barrels-3", 36, 75, "barrels"), recipe("barrels-4", -8, 55, "barrels"),
    recipe("crane", 0, 0, mirrors=False),
]
LAMPS = [recipe(f"lamp-{n}", x, z, "lamp") for n, (x, z) in enumerate(((-33, 19), (27, 19), (-24, 44), (12, 34), (-38, 57), (31, 54), (-38, 70), (-39, 89), (57, 54), (70, 43), (15, 76), (40, 80), (-18, 57), (0, 78)))]
props = [*PLAY, *YARDS, *LAMPS, recipe("airship", 62, 0, height={"at": 54}, mirrors=False), {"id": "marker", "kind": "object", "recipe": "gear", "for": "goal marker", "paint": "wool"}]
CLOSE = [thing["id"] for thing in (*YARDS, *LAMPS)]
placement = [{"id": "piece back from house", "for": CLOSE, "masks": []}, {"id": "piece off object", "for": CLOSE, "masks": []}, {"id": "piece back from road", "for": CLOSE, "masks": []},
             *[{"id": rule, "for": ["cast"], "masks": []} for rule in ("piece off door approach", "piece off drawn object")]]


# ---------------------------------------------------------------- how it is played

def room(at, colour, box, facing, stand):
    x, z = at
    x0, x1, z0, z1 = box
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}],
            "spawn": {"x": x + stand[0] + .5, "z": z + stand[1] + .5, "height": {"at": YARD + 1}}, "house": {"wings": [{"corners": [[x - 5, z - 5], [x + 5, z + 5]]}], "style": None, "chests": [[2, 9], [8, 9]] if facing == "north" else [[9, 3], [9, 7]]},
            "doors": [{"edge": facing}]}


x, z = OFFICE
RED = {"id": "spawn-red", "team": "red", "x": x + .5, "z": z - .5, "turn": 180, "protection": [{"points": [[13, 81], [38, 81], [38, 95], [13, 95]]}],
       "house": {"wings": [{"corners": [[x - 7, z - 5], [x + 7, z + 5]]}], "style": None, "monuments": [[4, 1], [10, 1]]}, "doors": [{"edge": "north"}], "iron": [{"minX": 14, "minZ": 84, "renew": True}]}
WOOLS = [room(MILL, "red", (-39, -26, 94, 107), "north", (0, 1)), room(POWER, "orange", (74, 87, 43, 56), "west", (1, 0))]
MILL_WALL, POWER_WALL = 82, 62
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24, "killHeight": DEATH,
    "spawns": [RED],
    "wools": WOOLS,
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-28, -17], [28, -17], [28, 17], [-28, 17]]}]},
    "walls": [{"points": [[-40, MILL_WALL], [-25, MILL_WALL]], "topY": YARD + 3}, {"points": [[POWER_WALL, 42], [POWER_WALL, 57]], "topY": YARD + 3}],
    "chests": [{"x": -37, "z": MILL_WALL - 2, "turn": 0}, {"x": -29, "z": MILL_WALL - 2, "turn": 0},
                              {"x": POWER_WALL - 2, "z": 45, "turn": 270}, {"x": POWER_WALL - 2, "z": 53, "turn": 270}],
    "observer": {"x": 62, "z": 0, "height": {"at": 55}, "turn": 90, "signHolders": [{"x": 60, "z": -4, "height": {"at": 56}, "turn": 0}, {"x": 60, "z": 4, "height": {"at": 56}, "turn": 180}]},
    "meta": {"name": "Slagfall"},
    "gamemodes": ["ctw"],
}
refinement = {
    "themes": THEMES, "mapTheme": "stone", "biome": {"kind": "solid", "id": 4}, "paint": paint,
    "dressing": {"recipes": made.ALL, "paints": {"wool": [{"id": "wool colour", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, made.ALL), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
