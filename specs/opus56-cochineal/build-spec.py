#!/usr/bin/env python3
"""Cochineal: a dyers' quarter for team deathmatch, half turned about 0, 0.

Red's half (x -62 to -1) is stated and the studio turns it onto Blue's. Heights are feet levels: the vat yard in the
middle stands at 10, the streets at 14, the roof terraces at 19. The ground is painted onto a grid, later areas over
earlier ones, and the grid is written as the fewest rectangles, so no two shapes share a column.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.basename(HERE)

BASIN, YARD, RIM, STREET, ROOF = 8, 10, 12, 14, 19


# ---------------------------------------------------------------- the ground, area by area

ground, upper = {}, {}


def area(west, east, north, south, feet, theme, floor=0, onto=ground):
    """Blocks west..east by north..south, both ends included, whose top is stood on at `feet`."""
    for x in range(west, east + 1):
        for z in range(north, south + 1):
            onto[x, z] = (floor, feet - floor, theme)


stairs = []                         # (west, east, north, south, feet, climbs): a row of stair blocks on a tread


def flight(west, east, north, south, climbs, foot, theme, rises_on=True):
    """Treads two blocks deep, each a block higher than the last, climbing from `foot` toward `climbs`."""
    rises = ((east - west if climbs in ("east", "west") else south - north) + 1) // 2
    for step in range(rises):
        near = 2 * step
        box = {"east": (west + near, west + near + 1, north, south), "west": (east - near - 1, east - near, north, south),
               "south": (west, east, north + near, north + near + 1),
               "north": (west, east, south - near - 1, south - near)}[climbs]
        area(*box, foot + step, theme)
        last = {"east": (box[1], box[1], north, south), "west": (box[0], box[0], north, south),
                "south": (west, east, box[3], box[3]), "north": (west, east, box[2], box[2])}[climbs]
        if step < rises - 1 or rises_on:
            stairs.append((*last, foot + step, climbs))


# The quarter: streets and courts at one level, then everything that is not.
area(-62, -1, -38, 37, STREET, "street")
area(-55, -38, 3, 32, STREET, "court")

# The vat yard with an arcade along both long sides, and the gallery that lies on the arcade.
area(-22, -1, -19, 18, YARD, "yard")
area(-22, -1, -19, -17, YARD, "arcade")
area(-22, -1, 16, 18, YARD, "arcade")
area(-22, -1, -19, -17, STREET, "gallery", STREET - 1, upper)
area(-22, -1, 16, 18, STREET, "gallery", STREET - 1, upper)
for x in (-22, -16, -10, -4):
    for z in (-17, 16):
        area(x, x + 1, z, z, STREET - 1, "masonry")

# The rows of houses between the yard and the streets: their roofs are terraces, an alley runs through each row.
area(-36, -1, -25, -20, ROOF, "roof")
area(-36, -1, 19, 24, ROOF, "roof")
area(-15, -11, -25, -20, STREET, "street")
area(-15, -11, 19, 24, STREET, "street")
area(-15, -11, -23, -21, ROOF, "planks", ROOF - 1, upper)
area(-15, -11, 20, 22, ROOF, "planks", ROOF - 1, upper)
# The dyer's house beside the yard, a terrace that sees all of it.
area(-36, -23, -19, -9, ROOF, "roof")

# Down from the west: a broad stair, and the drying floor beside it.
flight(-30, -23, -8, 7, "west", YARD + 1, "steps", False)
stairs.append((-22, -22, -8, 7, YARD, "west"))
area(-36, -23, 8, 18, RIM, "drying")
area(-36, -36, 8, 12, STREET - 1, "steps")
stairs.append((-35, -35, 8, 12, RIM, "west"))
area(-24, -23, 9, 15, YARD + 1, "steps")
area(-24, -23, 16, 18, STREET - 1, "steps")
stairs.append((-25, -25, 16, 18, RIM, "east"))
# The wall that keeps the yard from looking into Red's court.
area(-38, -37, 13, 18, STREET + 4, "masonry")
area(-36, -31, 7, 7, STREET + 2, "masonry")

# The market, its stair to the roofs and the wall and gate toward the court.
flight(-46, -37, -25, -22, "east", STREET + 0, "steps")
area(-56, -37, 1, 2, STREET + 5, "masonry")
area(-49, -44, 1, 2, STREET, "street")

area(-62, -62, -33, -33, STREET + 5, "masonry")

# Blue's score box lies at the end of the long lane, under a roof of its own.
area(-56, -47, -25, -20, STREET + 7, "masonry")

# The sunken well house in the middle.
for x in range(-8, 0):
    for z in range(-8, 8):
        far = math.hypot(x + .5, z + .5)
        if far <= 7.2:
            ground[x, z] = (0, YARD - 1, "well")
        if far <= 4.6:
            ground[x, z] = (0, BASIN, "well")

# The vats: honeycombs of round pits with rims a player runs along, two over the floor.
RED, YELLOW, BLUE, PURPLE, ORANGE, WHITE, GREEN, PINK = (
    "dye-red", "dye-yellow", "dye-blue", "dye-purple", "dye-orange", "dye-white", "dye-green", "dye-pink")
VATS = [((-17.5, -6.5), RED), ((-11.5, -6.5), YELLOW), ((-14.5, -11.5), None),
        ((-17.5, 6.5), BLUE), ((-11.5, 8.0), PURPLE), ((-5.5, 10.5), ORANGE)]
for x in range(-22, 0):
    for z in range(-16, 16):
        far, dye = min((math.hypot(x + .5 - cx, z + .5 - cz), dye or "empty") for (cx, cz), dye in VATS)
        if far <= 3.7:
            ground[x, z] = (0, RIM, "rim")
        if far <= 2.4:
            ground[x, z] = (0, YARD, "yard") if dye == "empty" else (0, RIM - 1, dye)
area(-16, -14, -16, -14, YARD, "yard")                     # the empty vat is open toward the arcade
for west, east, north, south in ((-21, -21, -4, -3), (-9, -8, -4, -3), (-8, -8, 5, 6), (-19, -18, 10, 11), (-3, -2, 7, 7)):
    area(west, east, north, south, YARD + 1, "rim")


def rectangles(cells):
    """The cells as few rectangles of one height and one theme each."""
    left = dict(cells)
    for x, z in sorted(cells, key=lambda at: (at[1], at[0])):
        if (x, z) not in left:
            continue
        what = left[x, z]
        east = x
        while left.get((east + 1, z)) == what:
            east += 1
        south = z
        while all(left.get((i, south + 1)) == what for i in range(x, east + 1)):
            south += 1
        for i in range(x, east + 1):
            for k in range(z, south + 1):
                del left[i, k]
        yield x, east, z, south, what


def layer(name, title, cells):
    drawn, counts = [], {}
    for west, east, north, south, (floor, height, theme) in rectangles(cells):
        counts[theme] = counts.get(theme, 0) + 1
        drawn.append({"id": f"{name}-{theme}-{counts[theme]}", "type": "rectangle", "operation": "add",
                      "min_x": west, "max_x": east + 1, "min_z": north, "max_z": south + 1,
                      "floor": floor, "height": height, "theme": theme})
    return {"id": name, "name": title, "base_y": 0, "layout": {
        "shapes": drawn, "groups": [{"id": f"{name}-side", "name": f"{title}, one side", "mirrors": True,
                                     "shapeIds": [shape["id"] for shape in drawn]}]}}


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(palette, size=3, seed=11, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": palette, "rise": rise}


def stack(axis, *bands):
    return {"kind": "banded", "axis": axis, "stack": {
        "bands": [{"material": material, "thickness": thickness} for material, thickness in bands], "ending": "hold"}}


CLAY, POLISHED_GRANITE, SANDSTONE, SMOOTH = solid(172), solid(1, 2), solid(24), solid(24, 2)
CREAM, STONE, ANDESITE, COBBLE, GRAVEL = solid(159), solid(1), solid(1, 5), solid(4), solid(13)
ROCK = cell([STONE, ANDESITE, STONE, COBBLE], 3, 4, 3)
PLASTER = cell([SMOOTH, SANDSTONE, SMOOTH], 3, 7, 2)
ZELLIGE = {"kind": "checker", "size": 1, "even": solid(168, 2), "odd": CREAM}
WALLS = stack("height", (ROCK, 7), (CLAY, 3), (PLASTER, STREET - 10), (CLAY, 2), (PLASTER, 60))


def theme(surface, depth=1, wall=None):
    return {"surface": {"material": surface, "depth": depth}, "wall": wall or WALLS, "fill": wall or WALLS,
            "rim": {"enabled": False}}


THEMES = {
    "street": theme(cell([CLAY, POLISHED_GRANITE, CLAY], 2)),
    "court": theme(cell([POLISHED_GRANITE, CLAY, POLISHED_GRANITE], 2, 5)),
    "yard": theme(cell([COBBLE, ANDESITE, GRAVEL], 2)),
    "arcade": theme(cell([STONE, ANDESITE, solid(98)], 2)),
    "gallery": theme(solid(5, 1), 1, solid(5, 1)),
    "planks": theme(solid(5, 1), 1, solid(5, 1)),
    "roof": theme(cell([SMOOTH, SANDSTONE, SMOOTH], 4)),
    "steps": theme(SMOOTH),
    "drying": theme(cell([CLAY, solid(159, 1), CLAY], 3)),
    "masonry": theme(SMOOTH, 1, stack("height", (ROCK, 7), (CLAY, 3), (PLASTER, STREET - 10), (CLAY, 1), (ZELLIGE, 2),
                                      (solid(159, 1), 1), (PLASTER, 60))),
    "well": theme(solid(168, 1)),
    "rim": theme(CREAM, 1, stack("height", (ROCK, 9), (CREAM, 40))),
}
for name, colour in ((RED, 14), (YELLOW, 4), (BLUE, 11), (PURPLE, 2), (ORANGE, 1)):
    THEMES[name] = theme(solid(35, colour))


# ---------------------------------------------------------------- what stands on it, block by block

SMOOTH_AT, SAND_AT, CHISEL_AT = (24, 2), (24, 0), (24, 1)
CLAY_AT, RUST_AT, CREAM_AT, OCHRE_AT = (172, 0), (159, 1), (159, 0), (159, 4)
TILE_AT, TEAL_AT = (168, 2), (168, 1)
SPRUCE_AT, DARK_AT, POST_AT, LATTICE_AT = (5, 1), (5, 5), (17, 1), (188, 0)
BEAM_X, BEAM_Z = (17, 5), (17, 9)
SAND_SLAB, SPRUCE_SLAB, SPRUCE_SLAB_UP = (44, 1), (126, 1), (126, 9)
SAND_STAIR = 128
LAMP_AT = (169, 0)
CLIMBS = {"east": 0, "west": 1, "south": 2, "north": 3}

styles, props = {}, []


def wool(colour):
    return 35, colour


def place(name, blocks, x, y, z, label="object", parts=None, **stated):
    """One thing of `blocks` ({(x, y, z): (id, data)}, y 0 its lowest course) with its corner at x, y, z."""
    rows = lambda some: [[*at, *block] for at, block in sorted(some.items())]
    if name not in styles:
        styles[name] = {"kind": "recipe", "label": label, "parts": [
            {"name": part, "blocks": rows(some)} for part, some in (parts or {"body": blocks}).items()]}
    props.append({"kind": "recipe", "id": f"{name}-{sum(p['style'] == name for p in props) + 1}", "style": name,
                  "x": x, "z": z, "turn": 0, "height": {"at": y}, **stated})


def box(blocks, x0, x1, y0, y1, z0, z1, block):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                blocks[x, y, z] = block


def town_house(wide, deep, tall, plaster, seed, front):
    """A shut house of the quarter: plaster over a clay foot, few small windows, a flat roof behind a parapet."""
    blocks = {}
    for x in range(wide):
        for z in range(deep):
            shell = x in (0, wide - 1) or z in (0, deep - 1)
            if not shell:
                blocks[x, tall - 1, z] = SMOOTH_AT
                continue
            for y in range(tall):
                blocks[x, y, z] = CLAY_AT if y < 2 else RUST_AT if y == tall - 2 else plaster
            corner = x in (0, wide - 1) and z in (0, deep - 1)
            blocks[x, tall, z] = plaster
            if corner or (x + z) % 3 == seed % 3:
                blocks[x, tall + 1, z] = plaster if corner else SAND_SLAB
    # Windows and a door in the long face toward the street; lattice boxes hang on two of them.
    along, out = (wide, "z") if front in ("north", "south") else (deep, "x")
    face = {"north": 0, "west": 0, "south": deep - 1, "east": wide - 1}[front]
    ahead = -1 if front in ("north", "west") else 1
    at = lambda i, y, off=0: (i, y, face + off * ahead) if out == "z" else (face + off * ahead, y, i)
    door = along // 2
    for y in range(3):
        for i in (door - 1, door):
            blocks[at(i, y)] = TILE_AT if y == 2 else DARK_AT
    for i in (door - 2, door + 1):
        blocks[at(i, 2)] = blocks[at(i, 3)] = RUST_AT
    blocks[at(door - 1, 3)] = blocks[at(door, 3)] = RUST_AT
    for level in range(5, tall - 3, 4):
        for i in range(2, along - 2, 3):
            if (i + level + seed) % 4 == 0 and i + 1 < along - 1:
                for j in (i, i + 1):
                    for y in (level, level + 1):
                        blocks[at(j, y, 1)] = LATTICE_AT
                    blocks[at(j, level - 1, 1)] = blocks[at(j, level + 2, 1)] = SPRUCE_AT
            else:
                blocks[at(i, level)] = blocks[at(i, level + 1)] = LATTICE_AT
                blocks[at(i, level + 2)] = TILE_AT
    # A stair hut on some of the roofs.
    if seed % 3 == 0 and wide > 7 and deep >= 5:
        box(blocks, 1, 4, tall, tall + 2, 1, deep - 2, plaster)
        box(blocks, 1, 4, tall + 3, tall + 3, 1, deep - 2, TILE_AT)
    return blocks


TONES = [SMOOTH_AT, CREAM_AT, SAND_AT, CLAY_AT]
seed = 0
# North and south rows, seen from their street; the west row looks into the market and the court.
for front, z, widths in (("south", -38, (10, 9, 0, 11, 7, 10, 9)), ("north", 33, (10, 9, 11, 7, 9, 8, 8))):
    x = -62
    for wide in widths:
        if not wide:
            x += 6                                         # the minaret stands here
            continue
        wide = min(wide, -x)
        if wide < 5:
            break
        seed += 1
        tall = 7 + (seed * 5) % 6
        place(f"house-{seed}", town_house(wide, 5, tall, TONES[seed * 3 % 4], seed, front), x, STREET, z)
        x += wide
z = -32
for deep in (8, 8, 10, 11, 9, 10, 9):
    seed += 1
    place(f"house-{seed}", town_house(4, deep, 7 + (seed * 5) % 6, TONES[seed * 3 % 4], seed, "east"), -62, STREET, z)
    z += deep

# The minaret the quarter is known by.
minaret = {}
for y in range(27):
    for x in range(6):
        for z in range(5):
            edge = x in (0, 5) or z in (0, 4)
            if y < 21 and edge:
                minaret[x, y, z] = (TILE_AT if y in (15, 19) else CLAY_AT if y in (14, 18, 20) or y < 2 else
                                    LATTICE_AT if y in (6, 7, 11, 12, 16, 17) and (x in (2, 3) or z == 2) else SMOOTH_AT)
            if y == 20:
                minaret[x, y, z] = TILE_AT
            if y == 21 and edge:
                minaret[x, y, z] = SMOOTH_AT if (x + z) % 2 == 0 else SAND_SLAB
            if 21 <= y <= 24 and 2 <= x <= 3 and 1 <= z <= 3:
                minaret[x, y, z] = TILE_AT if y == 24 else SMOOTH_AT
            if y in (25, 26) and 2 <= x <= 3 and z == 2:
                minaret[x, y, z] = (41, 0) if y == 26 else TILE_AT
place("minaret", minaret, -43, STREET, -38)

# The well house: eight columns and a dome of green tiles over the middle of the yard.
well = {}
for i in range(8):
    a = math.radians(22.5 + 45 * i)
    x, z = round(7.5 + 5.9 * math.cos(a)), round(7.5 + 5.9 * math.sin(a))
    for y in range(6):
        well[x, y, z] = CHISEL_AT if y in (0, 5) else SMOOTH_AT
for x in range(16):
    for z in range(16):
        far = math.hypot(x - 7.5, z - 7.5)
        if 4.7 < far <= 7:
            well[x, 6, z] = RUST_AT
            if far <= 6.7:
                well[x, 7, z] = SMOOTH_AT
        for y in range(8, 14):
            r = math.hypot(far, (y - 7.4) / .85)
            if 4.6 < r <= 6.1:
                well[x, y, z] = TILE_AT if far > 1.6 or y < 12 else TEAL_AT
for y in range(12, 15):
    box(well, 7, 8, y, y, 7, 8, (41, 0) if y == 14 else TEAL_AT)
place("well-house", well, -8, YARD - 1, -8, mirrors=False)


# Parapets and what hangs on the terraces. A parapet is one high: a player shoots over it and can jump it.
def parapet(length, across, gaps=()):
    return {((i, 0, 0) if across == "x" else (0, 0, i)): SMOOTH_AT if i % 4 == 0 else SAND_SLAB
            for i in range(length) if i not in gaps}


place("parapet-a", parapet(20, "x"), -36, ROOF, -25)
place("parapet-b", parapet(10, "x"), -25, ROOF, 24)
place("parapet-c", parapet(7, "x"), -7, ROOF, -20)
place("parapet-c", {}, -7, ROOF, 19)
rail = {(x, 0, 0): LATTICE_AT for x in range(20) if not 8 <= x <= 11}
place("rail", {k: v for k, v in rail.items() if k[0] < 8}, -22, STREET, -17)
place("rail-short", {k: v for k, v in rail.items() if k[0] < 8}, -10, STREET, -17)
place("rail", {}, -22, STREET, 16)
place("rail-short", {}, -10, STREET, 16)


# A pergola on the dyer's house, hung with cloth: the high ground, and cover on it.
pergola = {}
for x in (0, 9):
    for z in (0, 5):
        box(pergola, x, x, 0, 3, z, z, POST_AT)
for z in (0, 5):
    box(pergola, -1, 10, 4, 4, z, z, BEAM_X)
for x in range(-1, 11, 2):
    box(pergola, x, x, 4, 4, 1, 4, SPRUCE_SLAB_UP)
place("pergola", pergola, -35, ROOF, -17)


def drying_line(length, across, colours):
    """A rack three high with dyed cloth on it: a screen that hides who runs behind."""
    blocks = {}
    for i in range(length):
        at = (lambda y: (i, y, 0)) if across == "x" else (lambda y: (0, y, i))
        post = i % 4 == 0 or i == length - 1
        for y in range(3):
            if post:
                blocks[at(y)] = POST_AT
            elif y:
                blocks[at(y)] = wool(colours[(i // 4) % len(colours)])
        if not post:
            blocks[at(3)] = SPRUCE_SLAB
    return blocks


place("cloth-warm", drying_line(5, "z", (14,)), -28, RIM, 9)
place("cloth-cool", drying_line(5, "z", (11,)), -32, RIM, 9)
place("cloth-roof", drying_line(9, "x", (4, 14)), -24, ROOF, 21)
place("cloth-roof-cool", drying_line(5, "x", (11,)), -9, ROOF, 22)
place("cloth-roof-cool", {}, -21, ROOF, -23)
place("cloth-yard", drying_line(5, "x", (10,)), -7, YARD, -13)
place("cloth-court", drying_line(9, "z", (2, 4)), -41, STREET, 4)


def heap(*piles):
    """Bales and jars: piles of (x, z, height, block)."""
    return {(x, y, z): block for x, z, tall, block in piles for y in range(tall)}


JAR, HIDE, BALE = (172, 0), wool(12), (170, 0)
place("jars", heap((0, 0, 2, JAR), (1, 0, 1, RUST_AT), (0, 1, 1, RUST_AT), (1, 1, 2, JAR), (2, 1, 1, JAR)), -20, YARD, 0)
place("jars", {}, -11, YARD, 1)
place("jars", {}, -34, STREET, -29)
place("jars", {}, -52, STREET, 29)
place("jars", {}, -20, STREET, 27)
place("jars", {}, -27, ROOF, -11)
place("jars", {}, -5, ROOF, -23)
place("jars", {}, -20, ROOF, 22)
place("bales", heap((0, 0, 2, HIDE), (1, 0, 2, HIDE), (2, 0, 1, HIDE), (0, 1, 2, wool(1)), (1, 1, 1, HIDE)), -21, YARD, -15)
place("bales", {}, -5, YARD, -2 - 13)
place("bales", {}, -28, STREET, 30)
place("bales", {}, -41, STREET, 28)
place("bales", {}, -24, STREET, -32)
place("bales", {}, -8, STREET, -28)
place("bales", {}, -54, STREET, -8)
place("bales", {}, -33, STREET, -3)
place("bales", {}, -47, STREET, 8)


def stall(length, across, colours):
    """A market stall: a counter to crouch behind and a striped awning."""
    blocks = {}
    for i in range(length):
        for j in range(3):
            at = (lambda y: (i, y, j)) if across == "x" else (lambda y: (j, y, i))
            if i in (0, length - 1) and j in (0, 2):
                for y in range(3):
                    blocks[at(y)] = (188, 0)
            elif j == 0:
                blocks[at(0)] = SPRUCE_AT
                if i % 2:
                    blocks[at(1)] = wool(colours[i % len(colours)])
            blocks[at(3)] = wool(colours[i % 2])
    return blocks


place("stall-red", stall(6, "z", (14, 0, 4)), -52, STREET, -17)
place("stall-blue", stall(6, "z", (11, 0, 1)), -44, STREET, -17)
place("stall-green", stall(6, "x", (13, 0, 4)), -53, STREET, -4)
place("stall-gold", stall(6, "x", (4, 0, 14)), -44, STREET, -7)
place("stall-street", stall(6, "x", (1, 0, 11)), -30, STREET, 25)
place("stall-street", {}, -9, STREET, 30)

# The roof of the souk: beams over the lane, reed mats on half of them.
souk = {}
for x in range(0, 40):
    if x % 5 == 0:
        box(souk, x, x, 0, 5, 0, 0, POST_AT)
        box(souk, x, x, 0, 5, 7, 7, POST_AT)
        box(souk, x, x, 5, 5, 1, 6, BEAM_Z)
    else:
        souk[x, 5, 0] = souk[x, 5, 7] = BEAM_X
        if x % 5 in (1, 2, 3, 4) and (x // 5) % 3 != 2:
            for z in range(1, 7):
                if (x + z) % 5:
                    souk[x, 5, z] = BALE if (x // 5) % 3 else SPRUCE_SLAB_UP
for x in (2, 17, 22, 32):
    souk[x, 4, 3] = LAMP_AT
    souk[x, 5, 3] = SPRUCE_AT
place("souk-roof", {(x, y, z): b for (x, y, z), b in souk.items() if x <= 35}, -44 + 7, STREET, -33)

# The vault over the last stretch of the lane, where the score box lies.
vault = {}
for x in range(5):
    for z in range(6):
        vault[x, 5, z] = TILE_AT if x in (0, 4) or z in (0, 5) else SMOOTH_AT
    if x in (0, 4):
        for z in (0, 5):
            box(vault, x, x, 0, 4, z, z, RUST_AT)
        for z in (1, 4):
            vault[x, 4, z] = RUST_AT
vault[2, 4, 3] = LAMP_AT
place("lane-vault", vault, -47, STREET, -32)

# The gate between the market and the court.
gate = {}
box(gate, 0, 7, 4, 5, 0, 1, SMOOTH_AT)
for z in (0, 1):
    for x in (1, 6):
        gate[x, 3, z] = RUST_AT
    gate[2, 4, z] = gate[5, 4, z] = RUST_AT
    for x in (3, 4):
        del gate[x, 4, z]
    for x in range(0, 8):
        gate[x, 6, z] = TILE_AT
for z in (0, 1):
    for x in (0, 7):
        gate[x, 5, z] = SMOOTH_AT
place("gate", {k: v for k, v in gate.items() if not (k[0] in (0, 7) and k[1] < 5)}, -50, STREET, 1)


def treads():
    for number, (west, east, north, south, feet, climbs) in enumerate(stairs):
        name = f"tread-{climbs}-{east - west + 1}-{south - north + 1}"
        place(name, {(x, 0, z): (SAND_STAIR, CLIMBS[climbs]) for x in range(east - west + 1)
                     for z in range(south - north + 1)}, west, feet, north)


treads()


def palm(tall, lean):
    trunk = {(0 if y < tall // 2 else lean, y, 0): (17, 3) for y in range(tall)}
    trunk[0, tall // 2, 0] = (17, 3)
    crown = {(lean, tall, 0): (18, 7)}
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for step in range(1, 5):
            crown[lean + dx * step, tall - (step > 2) - (step > 3), dz * step] = (18, 7)
            if step in (3, 4):
                crown[lean + dx * step, tall - (step > 3), dz * step] = (18, 7)
        crown[lean + dx + dz, tall, dz + dx] = (18, 7)
        crown[lean + 2 * dx + dz, tall, 2 * dz + dx] = (18, 7)
    return {"foot": {(0, 0, 0): (17, 3)}, "trunk": {k: v for k, v in trunk.items() if k != (0, 0, 0)}, "crown": crown}


place("palm", {}, -43, STREET, 29, "object", palm(8, 1))
place("palm", {}, -39, STREET, -11, "object", palm(8, 1))

# Each court flies its team's colour. The copies would keep one dye, so both sides are stated.
for team, dye, side in (("red", 14, 1), ("blue", 11, -1)):
    pennant = {(0, y, 0): (188, 0) for y in range(7)}
    pennant.update({(side * x, y, 0): wool(dye) for x in range(1, 5) for y in (4, 5, 6) if x < 4 or y == 5})
    for x, z in ((-44, 10), (-44, 28), (-36, 5)):
        place(f"pennant-{team}", pennant, x if side > 0 else -x - 1, STREET, z if side > 0 else -z - 1, mirrors=False)

# Where the match is watched from: a tiled roof of its own, beside the board.
stand = {(x, 0, z): SMOOTH_AT if x in (0, 11) or z in (0, 9) else TILE_AT if (x + z) % 2 else SMOOTH_AT
         for x in range(12) for z in range(10)}
stand.update({(x, 1, z): SAND_SLAB for x, _, z in list(stand) if x in (0, 11) or z == 0})
for down in range(1, 6):
    box(stand, down, 11 - down, -down, -down, min(down, 4), max(9 - down, 5), CLAY_AT if down % 2 else SMOOTH_AT)
place("stand", stand, -6, 33, -58, mirrors=False)


# ---------------------------------------------------------------- how it is played

def ring(west, east, north, south):
    return {"points": [[west, north], [east + 1, north], [east + 1, south + 1], [west, south + 1]]}


wall_stack = {"stack": {"bands": [{"material": CLAY, "thickness": 1}, {"material": SMOOTH, "thickness": 3},
                                  {"material": solid(159, 1), "thickness": 1}], "ending": "hold"}, "extent": 5}
WINDOWS = {"form": "pane", "block": 188, "sill": 2, "width": 1, "height": 2, "spacing": 2}
SPAWN_HOUSE = {
    "foundation": {"plate": {"stack": {"bands": [{"material": solid(5, 1), "thickness": 1}], "ending": "hold"}, "extent": 1}},
    "roof": {"form": "hip", "pitch": 1, "overhang": 1, "body": solid(168, 2), "verge": solid(159, 1)},
    "post": solid(24, 1), "wall": wall_stack, "windows": WINDOWS,
    "storeys": [{"clear": 4, "post": solid(24, 1), "wall": wall_stack, "windows": WINDOWS}],
}


def sold(material, price, amount=1, **rest):
    return {"material": material, "amount": amount, "payments": [{"price": price, "currency": "emerald"}], **rest}


intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 12,
    "spawns": [{"team": "red", "point": {"x": -51, "y": STREET, "z": 20}, "yaw": -90,
                "protection": [ring(-56, -46, 13, 25)], "doors": [{"edge": "east"}],
                "house": {"wings": [{"corners": [[-55, 14], [-48, 24]]}]}}],
    "scoreBoxes": [{"team": "blue", "door": "east", "points": 3,
                    "box": {"minX": -55, "maxX": -53, "minY": STREET, "maxY": STREET + 3, "minZ": -30, "maxZ": -27}}],
    "killPoints": 1,
    "build": {"mode": "never"},
    "spawners": [
        {"id": "well-apple", "at": {"x": 0, "y": BASIN, "z": 0}, "reach": 5, "protect": 0, "delay": "40s",
         "maxEntities": 1, "drops": [{"material": "golden apple", "amount": 1}], "pad": "sea lantern"},
        *({"id": f"{side}-terrace-emerald", "at": {"x": x, "y": ROOF, "z": z}, "reach": 5, "protect": 0, "delay": "12s",
           "maxEntities": 4, "drops": [{"material": "emerald", "amount": 1}], "pad": "emerald block"}
          for side, x, z in (("west", -30, -14), ("east", 30, 14)))],
    "shops": [{"id": "outfitter", "name": "Outfitter", "keeper": {"name": "Outfitter", "mob": "Villager"},
               "categories": [{"id": "arms", "material": "iron sword", "name": "Arms", "items": [
                   sold("golden apple", 2), sold("iron helmet", 3), sold("iron boots", 3), sold("iron leggings", 5),
                   sold("iron chestplate", 6), sold("diamond sword", 8)]}]}],
    "timeLimit": {"duration": "10m"},
    "observer": {"point": {"x": 0, "y": 33, "z": -53}, "yaw": 0, "signHolders": [
        {"point": {"x": -3, "y": 34, "z": -53}, "facing": "east"}, {"point": {"x": 3, "y": 34, "z": -53}, "facing": "west"}]},
    "meta": {"name": "Cochineal", "created": "2026-12-25", "authors": [{"name": "Opus 5.6"}]},
}

layout = {"layers": [layer("ground", "Ground", ground), layer("upper", "Galleries", upper)]}
refinement = {
    "themes": THEMES, "mapTheme": "street",
    "biome": {"kind": "solid", "id": 35},
    "roomStyles": {"spawn": SPAWN_HOUSE},
    "dressing": {"styles": styles, "props": props},
    "authors": ["Opus 5.6"], "created": "2026-12-25",
}

for part, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{part}.json"), "w", encoding="utf-8") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
