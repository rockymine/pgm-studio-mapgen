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
    {"id": "pit", "type": "rectangle", "operation": "subtract", "min_x": -14, "max_x": 9, "min_z": 34, "max_z": 47},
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
            legs.append(block(f"leg-{n}-{m}-{k}", leg, leg + 1, row, row + 1, 0, under, IRON))
        girders.append(block(f"girder-{n}-{m}", x0, x1 + 1, row, row, SMOG + 7, 1, RED_IRON))
        high_girders.append(block(f"beam-{n}-{m}", x0 - 1, x1 + 2, row, row + 1, under - 1, 1, RED_IRON))
    for k, leg in enumerate((x0, x1)):
        high_girders.append(block(f"sill-{n}-{k}", leg, leg + 1, zs[0], zs[-1], under - 1, 1, RED_IRON))
        girders.append(block(f"tie-{n}-{k}", leg, leg, zs[0], zs[-1], SMOG + 7, 1, RED_IRON))
# A block on course 0 lets players build in its whole column, so the smoke beside the decks starts on course 2, the lowest a layer
# takes without a block on course 0, and only the smoke under a deck reaches the floor. The studio lays block 36 under the rest of the decks.
# smoke in billows: each cloud is five heaps of wool that run into each other, each heap a stack of discs that narrows upward
for n in range(17):
    x, z = -92 + 184 * (n * .7548776662 % 1), 36 + 74 * (n * .5698402910 % 1)
    for k in range(5):
        away, turn = (0, 0) if not k else (6 + 3 * (n * k * .37 % 1), 1.3 * k + n)
        cx, cz, r = x + 1.7 * away * math.cos(turn), max(33, z + away * math.sin(turn)), (8.5 if not k else 4.5 + 2.5 * (n * k * .61 % 1))
        for up in range(5):
            reach = r * math.sqrt(1 - (up / 5) ** 2)
            smoke.append({"id": f"smoke-{n}-{k}-{up}", "type": "ellipse", "operation": "add", "floor": 2, "height": 2 + up + (not k), "material": (BLACK, BLACK, SOOTY, SOOTY, GREY)[up],
                          "center_x": round(cx, 1), "center_z": round(cz, 1), "radius": round(reach * 1.25, 1), "radius_z": round(reach, 1), "turn": 0})


# ---------------------------------------------------------------- a sheet of bedrock under every column of the decks

def deck_course(x, z):
    """The course the deck over a column has its lowest block on, or nothing where no deck is."""
    lowest = None
    for shape in shapes:
        if "min_x" in shape and shape["min_x"] <= x < shape["max_x"] and shape["min_z"] <= z < shape["max_z"]:
            lowest = None if shape["operation"] == "subtract" else shape["floor"]
    return lowest


SHEET = {(x, z): course - 1 for x in range(-42, 90) for z in range(15, 110) if (course := deck_course(x, z)) is not None}


def rectangles(name, cells, material):
    """Columns that each hold a lowest course and a height, as blocks: every rectangle of columns that hold the same is one."""
    cells, found = dict(cells), []
    while cells:
        (x, z), kind = min(cells.items(), key=lambda cell: (cell[0][1], cell[0][0]))
        x1, z1 = x, z
        while cells.get((x1 + 1, z)) == kind:
            x1 += 1
        while all(cells.get((a, z1 + 1)) == kind for a in range(x, x1 + 1)):
            z1 += 1
        for a in range(x, x1 + 1):
            for c in range(z, z1 + 1):
                del cells[a, c]
        found.append(block(f"{name}-{len(found)}", x, x1, z, z1, *kind, material))
    return found


def sheet():
    """The bedrock under the decks: a course under every column, and where the next deck lies lower, down to the sheet of that one."""
    cells = {}
    for (x, z), course in SHEET.items():
        low = min([course, *(SHEET[at] + 1 for at in ((x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)) if at in SHEET)])
        cells[x, z] = (low, course - low + 1)
    return rectangles("keel", cells, plain(7))


def smoky(x, z):
    """Whether a cloud lies over the middle of a column."""
    return any(((x + .5 - heap["center_x"]) / heap["radius"]) ** 2 + ((z + .5 - heap["center_z"]) / heap["radius_z"]) ** 2 <= 1 for heap in smoke)


keel = sheet()
keel.append({**shapes[-1], "id": "keel-barge", "floor": QUAY - THICK, "height": 1, "material": plain(7)})
del keel[-1]["theme"]
smoke_floor = rectangles("smoke-floor", {at: (0, 2) for at in SHEET if smoky(*at)}, BLACK)
CLIMB = lambda data: plain(109, data)                                                    # a stair of stone bricks: 0 east, 1 west, 2 south, 3 north
stairs = [block(f"step-{n}", 21, 31, row, row, YARD + 1 + n, 1, CLIMB(2)) for n, row in enumerate((58, 63, 68, 73))]
stairs += [block(f"side-step-{n}", x, x, 74, 80, YARD + 1 + n, 1, CLIMB(0)) for n, x in enumerate((3, 6, 9, 12))]


def things(name, held, mirrors=True):
    return {"id": name, "name": name.capitalize(), "base_y": 0, "piece": name, "layout": {"shapes": held, "groups": [{"id": f"{name}-all", "name": "All", "mirrors": mirrors, "shapeIds": [s["id"] for s in held]}]}}


# the columns under a house take one material from top to bottom, so what hangs and stands there is left out of the layers and built as a piece
HOUSES = {"office": (19, 33, 84, 94), "mill": (-38, -28, 95, 105), "power": (75, 85, 44, 54)}


def stands(shape, x, z):
    """Whether a shape of a layer lies over the middle of a column."""
    if shape["type"] == "ellipse":
        return ((x + .5 - shape["center_x"]) / shape["radius"]) ** 2 + ((z + .5 - shape["center_z"]) / shape["radius_z"]) ** 2 <= 1
    return "min_x" in shape and shape["min_x"] <= x < shape["max_x"] and shape["min_z"] <= z < shape["max_z"]


def beneath(name):
    """What the layers hold under a house, as a recipe about the corner of its walls, course 1 of the map its y 0."""
    x0, x1, z0, z1 = HOUSES[name]
    part = {}
    for shape in (*smoke_floor, *smoke, *legs, *girders, *high_girders, *keel):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if stands(shape, x, z):
                    part |= {(x - x0, y - 1, z - z0): (shape["material"]["id"], shape["material"]["data"]) for y in range(shape["floor"], shape["floor"] + shape["height"])}
    return made.recipe("object", under=part)


UNDER = {f"under-{name}": beneath(name) for name in HOUSES}
for held in (smoke_floor, smoke, legs, girders, high_girders, keel):
    held += [{"id": f"{held[0]['id']}-off-{name}", "type": "rectangle", "operation": "subtract", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1} for name, (x0, x1, z0, z1) in HOUSES.items()]
MADE = {"smoke-floor": smoke_floor, "smoke": smoke, "legs": legs, "girders": girders, "beams": high_girders, "stairs": stairs, "keel": keel}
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


def dots(name, box):
    """Stone with polished andesite in every second block of every second row, so that no two of them meet, not even at a corner."""
    x0, x1, z0, z1 = box
    even, odd = (FLAG, STONE) if (x0 + z0) % 2 == 0 else (STONE, FLAG)
    return [{"id": name, "material": STONE, "outline": area(*box)}, *[{"id": f"{name}-row-{z}", "material": {"kind": "checker", "size": 1, "even": even, "odd": odd}, "outline": area(x0, x1, z, z)} for z in range(z0, z1 + 1, 2)]]


def inlaid(name, box, rim=1):
    """A slab of stone with a frame of andesite `rim` blocks from its edge and dots of polished andesite inside, a block of stone between them."""
    x0, x1, z0, z1 = box
    return [*ring(name, box, *[STONE] * rim, ANDESITE, STONE), *dots(f"{name}-dots", (x0 + rim + 2, x1 - rim - 2, z0 + rim + 2, z1 - rim - 2))]


def lined(name, box, along="x"):
    """A slab of stone with a line of andesite across it in every fourth row and polished andesite dotted along the middle between two lines."""
    x0, x1, z0, z1 = box
    low, high = (x0, x1) if along == "x" else (z0, z1)
    first = ((high - low) // 2 + 2) % 4                                                     # a row of dots lies on the middle
    field = [{"id": name, "material": STONE, "outline": area(*box)}]
    for at in range(low, high + 1):
        if (at - low - first) % 4 == 0:
            field.append({"id": f"{name}-line-{at}", "material": ANDESITE, "outline": area(at, at, z0, z1) if along == "x" else area(x0, x1, at, at)})
        elif (at - low - first) % 4 == 2:
            field += dots(f"{name}-dots-{at}", (at, at, z0, z1) if along == "x" else (x0, x1, at, at))
    return field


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
    *inlaid("quay-1", (-33, -23, 20, 26), 0), *lined("quay-2", (-21, -11, 20, 26)), *inlaid("quay-3", (-9, 3, 20, 26), 0), *lined("quay-4", (5, 15, 20, 26)), *inlaid("quay-5", (17, 27, 20, 26), 0),
    # the track: sleepers across the ballast, two rails of steel along it
    {"id": "ballast", "material": GRAVEL, "outline": area(-39, 31, 28, 32)}, *[{"id": f"sleeper-{x}", "material": DARK, "outline": area(x, x, 28, 32)} for x in range(-38, 32, 2)],
    *[{"id": f"rail-{z}", "material": solid(43, 8), "outline": area(-39, 31, z, z)} for z in (29, 31)],
    *lined("yard-1", (-39, -29, 34, 44), "z"), *inlaid("yard-2", (-27, -17, 34, 44)), *inlaid("yard-3", (-39, -29, 47, 57), 0), *inlaid("yard-4", (-27, -17, 47, 57)),
    *lined("yard-5", (-15, -5, 49, 57)), *lined("yard-6", (-1, 9, 49, 57)),
    *inlaid("yard-7", (11, 21, 34, 44)), *lined("yard-8", (23, 31, 34, 44), "z"), *inlaid("yard-9", (11, 21, 47, 57)), *inlaid("yard-10", (23, 31, 47, 57), 0),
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
    *inlaid("office-court", (14, 39, 75, 100), 2), *ring("stack-floor", (42, 49, 84, 98), STONE, ANDESITE, STONE),
    *ring("barge-floor", (-7, 6, -5, 4), FLAG, PLATE), *chess("barge-field", (-6, 5, -4, 3), PLATE, FLAG, 2),
    # a floor in a house is never the block of its walls
    {"id": "office-floor", "material": SPRUCE, "outline": area(19, 33, 84, 94)}, {"id": "mill-floor", "material": DARK, "outline": area(-38, -28, 95, 105)}, {"id": "power-floor", "material": SPRUCE, "outline": area(75, 85, 44, 54)},
]
paint = [
    # the edge of every deck over the smoke is marked: the team's colour at the front, black and yellow at the pit and before the walls
    {"id": "front-line", "material": TEAM, "outline": area(-34, 28, 17, 18)},
    *[{"id": f"pit-edge-{n}", "material": HAZARD, "outline": area(*box)} for n, box in enumerate(((-15, 9, 33, 33), (-15, 9, 47, 47), (-15, -15, 33, 47), (9, 9, 33, 47)))],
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
BENEATH = [recipe(f"under-{name}", x0, z0, height={"at": 1}) for name, (x0, _, z0, _) in HOUSES.items()]
props = [*PLAY, *BENEATH, *YARDS, *LAMPS, recipe("airship", 62, 0, height={"at": 54}, mirrors=False), {"id": "marker", "kind": "object", "recipe": "gear", "for": "goal marker", "paint": "wool"}]
CLOSE = [thing["id"] for thing in (*YARDS, *LAMPS, *BENEATH)]
placement = [{"id": "piece back from house", "for": CLOSE, "masks": []}, {"id": "piece off object", "for": CLOSE, "masks": []}, {"id": "piece back from road", "for": CLOSE, "masks": []},
             *[{"id": rule, "for": ["cast"], "masks": []} for rule in ("piece off door approach", "piece off drawn object")],
             # these hang under the deck of a house, under the feet of a player
             *[{"id": rule, "for": [thing["id"] for thing in BENEATH], "masks": []} for rule in ("piece keeps clear", "piece off kept clear", "piece off goal", "piece off door approach", "piece off drawn object", "piece off chest")]]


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
    "dressing": {"recipes": made.ALL | UNDER, "paints": {"wool": [{"id": "wool colour", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, made.ALL | UNDER), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
