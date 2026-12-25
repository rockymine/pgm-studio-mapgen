#!/usr/bin/env python3
"""Hypocaust: a Roman bath house for capture the flag, half turned about 0, 0.

Red's half (z 0 to 65) is stated and the studio turns it onto Blue's. Heights are feet levels: the exercise yard in
the middle stands at 13, the streets at 15, the spawn terrace at 17, the upper walk and the ledge of the flag hall at
19, the heating passage under the street at 9. The ground is painted onto a grid, later areas over earlier ones, and
the grid is written as the fewest rectangles, so no two shapes share a column.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.basename(HERE)

YARD, STREET, GARDEN, TERRACE, UPPER, PASSAGE = 13, 15, 16, 17, 19, 9
CEILING = 13


# ---------------------------------------------------------------- the ground, area by area

ground, passage = {}, {}


def area(west, east, north, south, feet, theme, floor=0, onto=ground):
    """Blocks west..east by north..south, both ends included, whose top is stood on at `feet`."""
    for x in range(west, east + 1):
        for z in range(north, south + 1):
            onto[x, z] = (floor, feet - floor, theme)


def flight(west, east, north, south, toward, first, theme):
    """Treads two blocks deep, each a block higher than the last, climbing `toward` from `first`."""
    for x in range(west, east + 1):
        for z in range(north, south + 1):
            along = {"south": z - north, "east": x - west}[toward]
            ground[x, z] = (0, first + along // 2, theme)


# The exercise yard, with a round floor in the middle and a swimming pool on each flank.
area(-37, 36, 0, 15, YARD, "yard")
for west, east in ((-31, -16), (15, 30)):
    area(west, east, 0, 5, YARD, "marble")
    area(west + 1, east - 1, 0, 4, YARD, "basin")
for x in range(-9, 9):
    for z in range(0, 9):
        if math.hypot(x + 0.5, z + 0.5) <= 8.2:
            ground[x, z] = (0, YARD, "marble")
        if math.hypot(x + 0.5, z + 0.5) <= 6.6:
            ground[x, z] = (0, YARD + 1, "mosaic")

# The streets, the garden and the plaza.
area(-4, 3, 16, 50, STREET, "paving")
area(-20, -5, 16, 50, STREET, "paving")
area(4, 26, 16, 48, STREET, "paving")
area(-37, -21, 16, 33, STREET, "garden")
area(-37, -21, 34, 50, GARDEN, "garden")
area(-31, -27, 16, 33, STREET, "paving")
area(-31, -27, 34, 50, GARDEN, "paving")
for z in (16, 50):
    area(-4, 3, z, z, STREET, "marble")
for x in (-4, 3):
    area(x, x, 17, 39, STREET, "kerb")
    area(x, x, 45, 49, STREET, "kerb")

# The spawn terrace behind them.
area(-37, 3, 51, 52, GARDEN, "marble")
area(-37, 3, 53, 64, TERRACE, "paving")
area(-37, -23, 53, 64, TERRACE, "team")
area(-18, -1, 54, 63, TERRACE, "marble")
area(-17, -2, 55, 62, TERRACE, "mosaic")
area(-15, -4, 57, 60, TERRACE, "paving")
area(-20, -19, 53, 56, TERRACE + 2, "masonry")
area(-10, -9, 61, 64, TERRACE + 2, "masonry")

# Garden walls to fight round, on the way past the spawn.
area(-37, -33, 38, 38, GARDEN + 2, "masonry")
area(-25, -21, 43, 43, GARDEN + 2, "masonry")
area(-26, -22, 34, 34, GARDEN + 1, "marble")
area(-36, -32, 46, 46, GARDEN + 1, "marble")

# Steps from the yard up to the street and the garden.
area(-6, 5, 14, 15, YARD + 1, "marble")
area(-34, -24, 14, 15, YARD + 1, "marble")

# The flag hall: a floor, a ledge round it four higher, a gate toward the spawn's street.
area(4, 26, 26, 48, STREET, "masonry")
area(5, 25, 27, 47, UPPER, "ledge")
area(8, 22, 30, 44, STREET, "marble")
area(9, 21, 31, 43, STREET, "mosaic")
area(12, 18, 34, 40, STREET, "marble")
area(13, 17, 35, 39, STREET + 1, "team")
area(4, 7, 40, 44, STREET, "team")
for west, north in ((10, 32), (19, 32), (10, 41), (19, 41)):
    area(west, west + 1, north, north + 1, STREET + 3, "masonry")

# The long way round: up from the yard, behind the changing rooms and over the upper walk to the ledge.
flight(28, 36, 14, 25, "south", YARD + 1, "marble")
area(27, 27, 16, 25, UPPER + 2, "masonry")
area(27, 36, 26, 43, UPPER, "paving")
area(26, 26, 35, 39, UPPER, "marble")

# The heating passage: down from the yard, under the closed bath and the plaza, up in front of the gate.
for x in range(-19, -12):
    for z in range(8, 16):
        ground[x, z] = (0, YARD - 1 - (z - 8) // 2, "passage")
area(-19, -13, 16, 44, STREET, "paving", CEILING)
area(-19, -8, 22, 33, STREET, "paving", CEILING)
area(-19, -13, 16, 44, PASSAGE, "passage", onto=passage)
area(-19, -8, 22, 33, PASSAGE, "passage", onto=passage)
for x in range(-12, -2):
    for z in range(40, 45):
        feet = PASSAGE + 1 + (x + 12) // 2
        if x <= -11:
            ground[x, z] = (CEILING, STREET - CEILING, "paving")
            passage[x, z] = (0, feet, "passage")
        else:
            ground[x, z] = (0, feet, "passage")
for x in (-17, -14, -11):
    for z in (23, 26, 29, 32):
        ground[x, z] = (0, STREET, "masonry")
        del passage[x, z]
for z in (19, 24, 31, 37, 42):
    passage[-16, z] = (0, PASSAGE, "lamp")

# The outer wall: nobody falls off this board.
area(-38, -38, 0, 15, YARD + 4, "masonry")
area(37, 37, 0, 15, YARD + 5, "masonry")
area(-38, -38, 16, 65, STREET + 6, "masonry")
area(-38, 4, 65, 65, TERRACE + 4, "masonry")
area(4, 4, 49, 65, TERRACE + 4, "masonry")
area(37, 37, 16, 44, UPPER + 5, "masonry")
area(27, 37, 44, 44, UPPER + 5, "masonry")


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


def shapes(prefix, cells):
    counts = {}
    for west, east, north, south, (floor, height, theme) in rectangles(cells):
        counts[theme] = counts.get(theme, 0) + 1
        yield {"id": f"{prefix}{theme}-{counts[theme]}", "type": "rectangle", "operation": "add",
               "min_x": west, "max_x": east + 1, "min_z": north, "max_z": south + 1,
               "floor": floor, "height": height, "theme": theme}


def layer(name, title, cells):
    drawn = list(shapes("" if name == "ground" else f"{name}-", cells))
    dyed = [shape for shape in drawn if shape["theme"] == "team"]
    red = [{**shape, "id": f"red-{shape['id']}", "theme": "red"} for shape in dyed]
    blue = [{**shape, "id": f"blue-{shape['id']}", "theme": "blue", "min_x": -shape["max_x"], "max_x": -shape["min_x"],
             "min_z": -shape["max_z"], "max_z": -shape["min_z"]} for shape in dyed]
    plain = [shape for shape in drawn if shape not in dyed]
    groups = [("side", f"{title}, one side", True, plain), ("red", "Red's floors", False, red),
              ("blue", "Blue's floors", False, blue)]
    return {"id": name, "name": title, "base_y": 0, "layout": {
        "shapes": plain + red + blue,
        "groups": [{"id": f"{name}-{group}", "name": says, "mirrors": mirrors, "shapeIds": [shape["id"] for shape in some]}
                   for group, says, mirrors, some in groups if some]}}


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(palette, size=3, seed=11, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": palette, "rise": rise}


def stack(axis, *bands):
    return {"kind": "banded", "axis": axis, "stack": {
        "bands": [{"material": material, "thickness": thickness} for material, thickness in bands], "ending": "hold"}}


BRICK, CLAY, ORANGE = solid(45), solid(172), solid(159, 1)
SANDSTONE, SMOOTH, END, SAND = solid(24), solid(24, 2), solid(121), solid(12)
QUARTZ, PRISMARINE, TEAL, DARK = solid(155), solid(168), solid(168, 1), solid(168, 2)
GRASS, DIRT, COARSE = solid(2), solid(3), solid(3, 1)

BRICKWORK = cell([CLAY, ORANGE, CLAY, BRICK], 3, 5, 2)
FOOTINGS = stack("height", (cell([solid(1), solid(1, 5)], 4, 3, 3), 5), (SANDSTONE, 4), (BRICKWORK, 40))


def theme(surface, depth=1, wall=None):
    return {"surface": {"material": surface, "depth": depth}, "wall": wall or FOOTINGS, "fill": wall or FOOTINGS,
            "rim": {"enabled": False}}


THEMES = {
    "paving": theme(cell([SMOOTH, SMOOTH, END, SMOOTH])),
    "kerb": theme(CLAY),
    "yard": theme({"kind": "noise", "seed": 8, "scale": 3, "octaves": 2, "stops": [SANDSTONE, SAND, SAND, SAND]}, 2),
    "marble": theme(QUARTZ),
    "basin": theme(PRISMARINE, 3),
    "mosaic": theme({"kind": "checker", "size": 1, "even": QUARTZ, "odd": TEAL}),
    "ledge": theme(QUARTZ),
    "red": theme(solid(35, 14)),
    "blue": theme(solid(35, 11)),
    "masonry": theme(CLAY, 1, FOOTINGS),
    "passage": theme(cell([BRICK, CLAY, BRICK], 2, 9)),
    "lamp": theme(solid(169)),
    "garden": theme(stack("depth", (GRASS, 1), (DIRT, 2)), 3),
}


# ---------------------------------------------------------------- what stands on it, block by block

QUARTZ_AT, CHISELED, PILLAR = (155, 0), (155, 1), (155, 2)
LYING_X, LYING_Z = (155, 3), (155, 4)
CLAY_AT, ORANGE_AT, BRICK_AT, SMOOTH_AT = (172, 0), (159, 1), (45, 0), (24, 2)
TEAL_AT, DARK_AT = (168, 1), (168, 2)
SLAB, SLAB_UP = (44, 7), (44, 15)
QUARTZ_STAIR, SAND_STAIR = 156, 128
CLIMBS = {"east": 0, "west": 1, "south": 2, "north": 3}
SPRUCE_LEAF, OAK_LEAF, SPRUCE_LOG = (18, 5), (18, 4), (17, 1)

styles, props = {}, []


def place(name, blocks, x, y, z, label="object", parts=None, **stated):
    """One thing of `blocks` ({(x, y, z): (id, data)}, y 0 its lowest course) with its corner at x, y, z."""
    rows = lambda some: [[*at, *block] for at, block in sorted(some.items())]
    if name not in styles:
        styles[name] = {"kind": "recipe", "label": label, "parts": [
            {"name": part, "blocks": rows(some)} for part, some in (parts or {"body": blocks}).items()]}
    props.append({"kind": "recipe", "id": f"{name}-{sum(p['style'] == name for p in props) + 1}", "style": name,
                  "x": x, "z": z, "turn": 0, "height": {"at": y}, **stated})


def dome(blocks, middle_x, middle_z, base, radius, skin, tall=1.0):
    """A shell of a dome over a round of `radius`, its lowest course at `base`."""
    reach = int(radius) + 1
    inside = lambda x, y, z: math.hypot(x, z, y / tall) <= radius
    for y in range(0, int(radius * tall) + 1):
        for x in range(-2 * reach, 2 * reach + 1):
            for z in range(-2 * reach, 2 * reach + 1):
                at = (x / 2, y, z / 2)
                if (middle_x + x / 2) % 1 or (middle_z + z / 2) % 1 or not inside(*at):
                    continue
                if not (inside(at[0] + 1.5, y, at[2]) and inside(at[0] - 1.5, y, at[2]) and inside(at[0], y, at[2] + 1.5)
                        and inside(at[0], y, at[2] - 1.5) and inside(at[0], y + 1.5, at[2])):
                    blocks[int(middle_x + at[0]), base + y, int(middle_z + at[2])] = skin


# The round temple in the middle, twelve columns under a teal dome.
temple = {}
for x in range(16):
    for z in range(16):
        far = math.hypot(x - 7.5, z - 7.5)
        if 4.6 < far <= 6.6:
            temple[x, 6, z] = SMOOTH_AT
            temple[x, 7, z] = QUARTZ_AT
        elif 6.6 < far <= 7.4:
            temple[x, 7, z] = SLAB
for turn in range(8):
    angle = math.radians(22.5 + 45 * turn)
    x, z = round(7.5 + 5.6 * math.cos(angle)), round(7.5 + 5.6 * math.sin(angle))
    for y in range(6):
        temple[x, y, z] = CHISELED if y in (0, 5) else PILLAR
dome(temple, 7.5, 7.5, 8, 5.7, TEAL_AT, 0.8)
place("round-temple", temple, -8, YARD + 1, -8, mirrors=False)

def block_house(wide, deep):
    """A closed building of the bath: piers, blind windows between them, a cornice. Its roof is laid by the caller."""
    blocks = {}
    for x in range(wide):
        for z in range(deep):
            if 0 < x < wide - 1 and 0 < z < deep - 1:
                blocks[x, 9, z] = CLAY_AT
                continue
            on_side = x in (0, wide - 1)
            along, length = (z, deep) if on_side else (x, wide)
            bay = min(along, length - 1 - along)
            pier = bay % 5 == 0
            for y in range(9):
                if y in (0, 8) and not pier:
                    block = SMOOTH_AT
                elif pier:
                    block = SMOOTH_AT if y == 0 else CHISELED if y in (1, 8) else PILLAR
                elif 3 <= y <= 5 or (y == 6 and bay % 5 in (2, 3)):
                    block = DARK_AT if y > 3 else ORANGE_AT
                else:
                    block = CLAY_AT if (along + y) % 7 else BRICK_AT
                blocks[x, y, z] = block
            blocks[x, 9, z] = QUARTZ_AT
            blocks[x, 10, z] = SLAB
    return blocks


def colonnade(wide, step):
    """A porch along x, three deep, columns `step` apart on its open side."""
    blocks = {}
    for x in range(wide):
        for z in range(3):
            blocks[x, 6, z] = SMOOTH_AT if z else QUARTZ_AT
            blocks[x, 7, z] = SLAB if z == 0 else CLAY_AT
        if x % step == 0 or x == wide - 1:
            for y in range(6):
                blocks[x, y, 0] = CHISELED if y in (0, 5) else PILLAR
    return blocks


# The closed bath over the heating passage, under a dome, and its porch toward the yard.
bath = block_house(16, 16)
for x in range(16):
    for z in range(16):
        edge = min(x, z, 15 - x, 15 - z)
        if edge in (1, 2):
            bath[x, 10, z] = BRICK_AT
        if edge == 2:
            bath[x, 11, z] = QUARTZ_AT
dome(bath, 7.5, 7.5, 11, 5.6, TEAL_AT, 0.85)
place("closed-bath", bath, -20, STREET, 20)
place("bath-porch", colonnade(16, 5), -20, STREET, 17)

# The changing rooms in front of the flag hall, closed too, under a tiled roof.
rooms = block_house(23, 7)
BRICK_STAIR = 108
for x in range(1, 22):
    for z in range(1, 6):
        edge = min(x, z, 22 - x, 6 - z)
        for y in range(10, 9 + edge):
            rooms[x, y, z] = BRICK_AT
        toward = [side for side, at in (("east", x), ("west", 22 - x), ("south", z), ("north", 6 - z)) if at == edge]
        rooms[x, 9 + edge, z] = (BRICK_STAIR, CLIMBS[toward[0]]) if len(toward) == 1 and edge < 3 else BRICK_AT
place("changing-rooms", rooms, 4, STREET, 19)
place("rooms-porch", colonnade(23, 5), 4, STREET, 16)

# The walls of the flag hall, each with a great arched window, open to the sky.
hall, span = {}, 23
for along in range(span):
    for up in range(17):
        far = along - 11
        arch = math.hypot(far, up - 7)
        corner = along <= 1 or along >= span - 2
        wall = up <= 7 or (corner and up <= 10) or (arch <= 8.6 and up >= 7)
        window = up >= 8 and arch <= 6.6 and far not in (-3, 3)
        if not wall or window:
            continue
        if up == 0:
            block = SMOOTH_AT
        elif corner:
            block = PILLAR if 1 < up < 10 else CHISELED
        elif far in (-3, 3) and up >= 8 and arch <= 6.6:
            block = PILLAR
        elif up == 7 or 6.6 < arch <= 7.6 and up > 7:
            block = QUARTZ_AT if up == 7 else ORANGE_AT
        elif up > 7:
            block = QUARTZ_AT
        else:
            block = CLAY_AT if (along * 3 + up * 5) % 11 else BRICK_AT
        gate = 14 <= along <= 18 and (up <= 4 or up == 5 and 15 <= along <= 17)
        if not gate:
            hall[0, up, along] = block
        if not (9 <= along <= 13 and up <= 7):
            hall[span - 1, up, along] = block
        hall[along, up, 0] = block
        hall[along, up, span - 1] = block
for along in (9, 10, 11, 12, 13):
    hall[span - 1, 8, along] = QUARTZ_AT
for z in range(14, 19):
    hall.setdefault((0, 5, z), CHISELED)
place("flag-hall", hall, 4, STREET, 26)


def column(tall, broken=False):
    """A standing column two blocks thick on a square foot; a broken one ends uneven."""
    blocks = {(x, 0, z): SMOOTH_AT for x in range(4) for z in range(4)}
    for x in (1, 2):
        for z in (1, 2):
            for y in range(1, tall - (broken and (x + 2 * z) % 3)):
                blocks[x, y, z] = PILLAR
    if not broken:
        blocks.update({(x, tall, z): CHISELED if x in (1, 2) and z in (1, 2) else SLAB for x in range(4) for z in range(4)})
    return blocks


def fallen(length, across):
    """A column lying in the sand, two high, broken into drums."""
    blocks = {}
    for along in range(length):
        if along == length - 3:
            continue
        for wide in (0, 1):
            for y in (0, 1):
                if along == length - 4 and y and wide:
                    continue
                at = (along, y, wide) if across == "x" else (wide, y, along)
                blocks[at] = LYING_X if across == "x" else LYING_Z
    gap = (length - 3, 0, 0) if across == "x" else (0, 0, length - 3)
    blocks[gap] = LYING_X if across == "x" else LYING_Z
    return blocks


# Cover in the yard.
place("column", column(8), -13, YARD, 2)
place("column", column(8), 9, YARD, 3)
place("broken-column", column(5, True), -36, YARD, 6)
place("broken-column", column(5, True), 22, YARD, 9)
place("broken-column", column(5, True), -10, YARD, 9)
place("fallen-x", fallen(9, "x"), -31, YARD, 9)
place("fallen-x", fallen(9, "x"), 9, YARD, 11)
place("fallen-z", fallen(8, "z"), 33, YARD, 2)


def crates(*heaps):
    """Oil jars and bales: heaps of (x, z, height, block)."""
    return {(x, y, z): block for x, z, tall, block in heaps for y in range(tall)}


JAR, BALE, CHEST = (172, 0), (170, 0), (5, 1)
place("jars", crates((0, 0, 2, JAR), (1, 0, 1, JAR), (0, 1, 1, ORANGE_AT), (1, 1, 2, CHEST), (2, 1, 1, CHEST)), 0, STREET, 28)
place("bench-wall", {(x, y, z): SMOOTH_AT if y == 0 else SLAB for x in range(6) for z in range(2) for y in range(2)},
      -10, STREET, 38)
place("jars", {}, -20, STREET, 47)
place("jars", {}, -4, STREET, 22)
place("jars", {}, 30, UPPER, 28)
place("bales", crates((0, 0, 2, CHEST), (0, 1, 2, CHEST), (1, 0, 1, CHEST), (1, 1, 1, JAR), (0, 2, 1, JAR)), 34, UPPER, 33)
place("bales", {}, 29, UPPER, 40)


# A pergola over the upper walk.
pergola = {}
for z in (0, 6, 12):
    for x in (0, 7):
        pergola.update({(x, y, z): PILLAR for y in range(5)})
for z in range(-1, 14):
    for x in (0, 7):
        pergola[x, 5, z] = SMOOTH_AT
for z in range(0, 13, 2):
    for x in range(1, 7):
        pergola[x, 5, z] = (126, 9)
place("pergola", pergola, 28, UPPER, 29)

# Where the match is watched from: a round floor of its own over the void beside Red's hall, on a corbel.
stand = {(x, 0, z): QUARTZ_AT if math.hypot(x - 5.5, z - 5.5) > 4.4 else TEAL_AT if (x + z) % 2 else QUARTZ_AT
         for x in range(12) for z in range(12) if math.hypot(x - 5.5, z - 5.5) <= 5.6}
stand.update({(x, 1, z): SLAB for x, _, z in list(stand) if math.hypot(x - 5.5, z - 5.5) > 4.9})
for down in range(1, 6):
    stand.update({(x, -down, z): SMOOTH_AT if down < 3 else CLAY_AT for x in range(12) for z in range(12)
                  if math.hypot(x - 5.5, z - 5.5) <= 5.6 - down})
place("stand", stand, 16, 30, 52, mirrors=False)


# The garden: clipped hedges, cypresses, a basin with a figure.
def hedge(length, across):
    return {((i, y, k) if across == "x" else (k, y, i)): OAK_LEAF for i in range(length) for k in (0, 1) for y in (0, 1)}


def cypress(tall):
    trunk = {(0, y, 0): SPRUCE_LOG for y in range(tall - 1)}
    crown = {}
    for y in range(1, tall):
        for x in (-1, 0, 1):
            for z in (-1, 0, 1):
                away = abs(x) + abs(z)
                if (x, y, z) not in trunk and away <= (2 if 2 <= y <= tall - 6 else 1 if y < tall - 1 else 0):
                    crown[x, y, z] = SPRUCE_LEAF
    return {"foot": {(0, 0, 0): SPRUCE_LOG}, "trunk": {at: b for at, b in trunk.items() if at[1]}, "crown": crown}


for x, z, name, tall, turn in (
        (-36, 19, "cypress-tall", 13, 0), (-36, 25, "cypress-low", 10, 90), (-36, 31, "cypress-tall", 13, 180),
        (-23, 19, "cypress-low", 10, 270), (-23, 25, "cypress-tall", 13, 0), (-23, 31, "cypress-low", 10, 90)):
    place(name, {}, x, STREET, z, "tree", cypress(tall), turn=turn)
place("hedge-z", hedge(5, "z"), -33, STREET, 21)
place("hedge-z", {}, -28, STREET, 27)


# Stair blocks on the treads, so that a flight is run and not hopped.
def treads(name, west, east, rows, block=QUARTZ_STAIR):
    """Rows of stairs climbing south: (z, feet) for each tread that has a riser behind it."""
    base = min(feet for _, feet in rows)
    first = min(z for z, _ in rows)
    for number, (z, feet) in enumerate(rows):
        place(f"{name}-{east - west + 1}", {(x, 0, 0): (block, CLIMBS["south"]) for x in range(east - west + 1)}, west, feet, z)


treads("steps", -6, 5, [(13, YARD)])
treads("steps", -4, 3, [(15, YARD + 1)])
treads("steps", -34, -24, [(13, YARD), (15, YARD + 1)])
treads("steps", 28, 36, [(13, YARD)] + [(15 + 2 * i, YARD + 1 + i) for i in range(5)])
treads("steps", -20, 3, [(50, STREET), (52, GARDEN)])


# ---------------------------------------------------------------- how it is played

def ring(west, east, north, south):
    return {"points": [[west, north], [east + 1, north], [east + 1, south + 1], [west, south + 1]]}


# The spawn building: the library's tiled house in the bath's own clay, with quartz corners.
SPAWN_HOUSE = {
    "library": "brick-roofed-sandstone-house",
    "wall": {"stack": {"bands": [{"material": SMOOTH, "thickness": 1}, {"material": CLAY, "thickness": 4},
                                 {"material": SMOOTH, "thickness": 1}], "ending": "hold"}, "extent": 6},
    "post": QUARTZ,
}

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 12,
    "spawns": [{"team": "red", "point": {"x": -29.5, "y": TERRACE, "z": 60.5}, "yaw": -135,
                "protection": [ring(-35, -24, 55, 64)], "doors": [{"edge": "north"}, {"edge": "east"}]}],
    "flags": [{"team": "red", "name": "Red Flag", "posts": [{"at": {"x": 15.5, "y": STREET + 1, "z": 37.5}, "yaw": 90}],
               "capture": "anytime"}],
    "build": {"mode": "never"},
    "spawners": [{"id": "temple-apple", "at": {"x": 0, "y": YARD + 1, "z": 0}, "reach": 6, "protect": 0, "delay": "45s",
                  "maxEntities": 1, "drops": [{"material": "golden apple", "amount": 1}], "pad": "sea lantern"}],
    "scoreLimit": 5,
    "timeLimit": {"duration": "12m"},
    "observer": {"point": {"x": 22, "y": 30, "z": 58}, "yaw": 159, "signHolders": [
        {"point": {"x": 22, "y": 31, "z": 55}, "facing": "south"}, {"point": {"x": 22, "y": 31, "z": 61}, "facing": "north"}]},
    "meta": {"name": "Hypocaust", "created": "2026-12-25", "authors": [{"name": "Opus 5.6"}]},
}

layout = {"layers": [layer("passage", "Heating passage", passage), layer("ground", "Ground", ground)]}

refinement = {
    "themes": THEMES, "mapTheme": "paving",
    "biome": {"kind": "solid", "id": 1},
    "roomStyles": {"spawn": SPAWN_HOUSE},
    "dressing": {"styles": styles, "props": props + [
        {"kind": "fluid", "id": "swimming-pool", "fluid": "water", "shape": "pool", "radius": 0, "depth": 1,
         "points": [[-30, -5], [-16, -5], [-16, 5], [-30, 5]], "level": YARD - 1}]},
    "authors": ["Opus 5.6"], "created": "2026-12-25",
}

for part, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{part}.json"), "w", encoding="utf-8") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
