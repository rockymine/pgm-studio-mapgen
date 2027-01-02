#!/usr/bin/env python3
"""Hypocaust: a Roman bath house for capture the flag, half turned about 0, 0.

Red's half (z 0 to 65) is stated and the studio turns it onto Blue's. Heights are feet levels: the exercise yard in
the middle stands at 13, the streets at 15, the spawn terrace at 17, the upper walk and the ledge of the flag hall at
19, the heating passage under the street at 9. The ground is painted onto a grid, later areas over earlier ones, and
the grid is written as the fewest rectangles, so no two shapes share a column. `mosaics.py` holds the floors, `made.py`
what stands on them.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.basename(HERE)
sys.path.insert(0, HERE)
import made
import mosaics
from made import moved, turned

YARD, STREET, GARDEN, TERRACE, UPPER, PASSAGE = 13, 15, 16, 17, 19, 9
CEILING = 13
YARD_WALL, WALL, HIGH_WALL = 18, 21, 24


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
            ground[x, z] = (0, YARD + 1, "marble")

# The streets, the garden and the plaza.
area(-20, 26, 16, 48, STREET, "paving")
area(-20, 3, 49, 50, STREET, "paving")
area(-37, -21, 16, 33, STREET, "garden")
area(-37, -21, 34, 50, GARDEN, "garden")
area(-31, -27, 16, 33, STREET, "paving")
area(-31, -27, 34, 50, GARDEN, "paving")
area(-37, -21, 34, 34, GARDEN, "marble")
area(-21, -21, 34, 50, GARDEN, "marble")
area(-37, 26, 16, 16, STREET, "marble")

# The spawn terrace behind them.
area(-37, 3, 51, 52, GARDEN, "marble")
area(-37, 3, 53, 64, TERRACE, "paving")

# Steps from the yard up to the street and the garden.
area(-6, 5, 14, 15, YARD + 1, "marble")
area(-34, -24, 14, 15, YARD + 1, "marble")

# The flag hall: a floor, a ledge round it four higher, a gate toward the spawn's street.
area(4, 26, 26, 48, STREET, "masonry")
area(5, 25, 27, 47, UPPER, "masonry")
area(8, 22, 30, 44, STREET, "marble")
area(13, 17, 35, 39, STREET + 1, "marble")
area(4, 7, 40, 44, STREET, "paving")

# The long way round: up from the yard, behind the changing rooms and over the upper walk to the ledge.
flight(28, 36, 14, 25, "south", YARD + 1, "marble")
area(27, 27, 16, 25, UPPER + 2, "masonry")
area(27, 36, 26, 43, UPPER, "paving")
area(26, 26, 35, 39, UPPER, "marble")

# The heating passage: down from the yard, under the closed bath and the plaza, up in front of the gate.
area(-20, -12, 7, 15, YARD, "marble")
area(-12, -2, 39, 45, STREET, "marble")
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
area(-19, -13, 16, 16, STREET, "marble", CEILING)
area(-11, -11, 40, 44, STREET, "marble", CEILING)
PILLARS = [(x, z) for x in (-17, -14, -11) for z in (23, 26, 29, 32)]
for at in PILLARS:
    ground[at] = (0, STREET, "paving")
    del passage[at]
for z in (19, 24, 31, 37, 42):
    passage[-16, z] = (0, PASSAGE, "lamp")

# The outer wall: nobody falls off this map.
area(-38, -38, 0, 15, YARD_WALL, "masonry")
area(37, 37, 0, 15, YARD_WALL, "masonry")
area(-38, -38, 16, 65, WALL, "masonry")
area(-38, 4, 65, 65, WALL, "masonry")
area(4, 4, 49, 65, WALL, "masonry")
area(37, 37, 16, 44, HIGH_WALL, "masonry")
area(27, 37, 44, 44, HIGH_WALL, "masonry")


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
    counts, drawn = {}, []
    for west, east, north, south, (floor, height, theme) in rectangles(cells):
        counts[theme] = counts.get(theme, 0) + 1
        drawn.append({"id": f"{'' if name == 'ground' else name + '-'}{theme}-{counts[theme]}", "type": "rectangle",
                      "operation": "add", "min_x": west, "max_x": east + 1, "min_z": north, "max_z": south + 1,
                      "floor": floor, "height": height, "theme": theme})
    return {"id": name, "name": title, "base_y": 0, "layout": {
        "shapes": drawn,
        "groups": [{"id": f"{name}-side", "name": f"{title}, one side", "mirrors": True, "shapeIds": [shape["id"] for shape in drawn]}]}}


# ---------------------------------------------------------------- paint

def solid(block):
    return {"kind": "solid", "id": block[0], "data": block[1]}


def courses(*beds):
    return {"kind": "banded", "axis": "height", "stack": {
        "bands": [{"material": solid(block), "thickness": thick} for block, thick in beds], "ending": "hold"}}


# The one masonry of the map: footings of cream stone, then a course of brick after every three of red clay.
MASONRY = courses((made.STONE, 9), *[bed for _ in range(5) for bed in ((made.BRICK, 1), (made.CLAY, 3))])


def theme(top, depth=1):
    return {"paint": [{"id": "fill", "material": MASONRY},
                      {"id": "surface", "material": top if isinstance(top, dict) else solid(top), "masks": [{"kind": "depth", "to": depth}]}]}


LAWN = {"kind": "banded", "axis": "depth", "stack": {"bands": [{"material": solid((2, 0)), "thickness": 1},
                                                              {"material": solid((3, 0)), "thickness": 2}], "ending": "hold"}}
THEMES = {
    "paving": theme(made.STONE), "yard": theme((12, 0), 2), "marble": theme(made.QUARTZ), "basin": theme((168, 0), 3),
    "masonry": theme(made.QUARTZ), "passage": theme(made.BRICK), "lamp": theme(made.GLOW), "garden": theme(LAWN, 3),
}

INKS = {"G": solid(made.QUARTZ), "L": solid(made.TEAL), "D": solid(made.DARK), "R": solid(made.CLAY), "S": solid(made.STONE),
        "W": solid((35, 0)), "T": {"kind": "teamTint", "blockId": 35, "neutral": solid((35, 0))}}   # blue clay reads as violet, so the teams have wool
paint = []


def tile(blocks):
    """One outline that holds exactly the `blocks`, a set of (x, z): a drawn pattern in one paint rule. Its rectangles hang
    together by lines without width, walked out and back."""
    ring, home = [], None
    for west, east, north, south, _ in rectangles({at: 1 for at in blocks}):
        x0, x1, z0, z1 = west, east + 1, north, south + 1
        home = home or [x0, z0]
        ring += [home, [x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]]
    return {"type": "polygon", "vertices": ring + [home]}


def floor(name, west, east, north, south, ink, masks=({"kind": "depth", "to": 1},)):
    """Lays the floor `name`: `ink(x, z)` answers a letter of `INKS` for a block, or None to leave it."""
    held = {}
    for x in range(west, east + 1):
        for z in range(north, south + 1):
            letter = ink(x, z)
            if letter:
                held.setdefault(letter, set()).add((x, z))
    for letter, blocks in held.items():
        paint.append({"id": f"{name}-{letter}", "material": INKS[letter], "outline": tile(blocks), "masks": list(masks)})


def paved(x, z):
    """Cream paving in squares of five, parted by lines of red clay that run from pier to pier."""
    if ground[x, z][2] != "paving":
        return None
    if x in (-4, 3) and z < 51:
        return None if 40 <= z <= 44 and x == -4 else "G"
    return "R" if z % 5 == 0 or (x % 5 == 0 and x < -4) else None


floor("street", -20, 3, 17, 50, paved)
floor("terrace", -26, 3, 53, 64, paved)
floor("garden-way", -31, -27, 16, 50, lambda x, z: "R" if x in (-31, -27) and z not in (16, 34) else None)
floor("upper", 27, 36, 26, 43, lambda x, z: "R" if x in (28, 35) or z in (29, 35, 41) else None)


def framed(name, west, east, north, south, field):
    """A mosaic in a running key; `field(x, z)` draws inside the frame, from its own corner."""
    wide, deep = east - west + 1, south - north + 1
    floor(name, west, east, north, south,
          lambda x, z: mosaics.key_frame(x - west, z - north, wide, deep) or field(x - west - 3, z - north - 3) or "G")


floor("terrace-rim", -18, 0, 54, 64, lambda x, z: "G")
framed("terrace-mosaic", -17, -1, 55, 63, lambda x, z: "D" if z == 1 and x % 2 and x not in (0, 10) else None)
framed("hall-mosaic", 9, 21, 31, 43, lambda x, z: None)
floor("flag-step", 13, 17, 35, 39, lambda x, z: "T" if max(abs(x - 15), abs(z - 37)) != 1 else "W")
floor("gate-floor", 4, 7, 40, 44, lambda x, z: "T" if z in (40, 44) else None)
floor("temple-star", -7, 6, 0, 6, lambda x, z: mosaics.star(x, z) if math.hypot(x + .5, z + .5) <= 6.6 else None)
floor("spawn-front", -37, -25, 54, 64, lambda x, z: "T" if z == 54 or x == -25 else None)
floor("spawn-floor", -36, -28, 57, 63, lambda x, z: "T" if max(abs(x + 32), abs(z - 60)) == 2 else "W")
floor("yard-walk", -11, 27, 12, 15, lambda x, z: None if ground[x, z][2] != "yard" else "R" if z == 12 or x == -11 else "S")
for west, east in ((-31, -16), (15, 30)):
    floor(f"pool-ring-{east}", west - 1, east + 1, 0, 6, lambda x, z: "R" if z == 6 or x in (west - 1, east + 1) else None)
    floor(f"pool-floor-{east}", west + 1, east - 1, 0, 4, lambda x, z: "D" if z == 4 or x in (west + 1, east - 1) else None)


def meadow(name, block, share, seed):
    paint.append({"id": name, "material": solid(block), "masks": [
        {"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["grass block"], "side": "below"},
        {"kind": "cell", "to": share, "seed": seed}]})


meadow("grass", (31, 1), .16, 4)
meadow("daisies", (38, 8), .05, 9)
meadow("alliums", (38, 2), .05, 21)

# ---------------------------------------------------------------- what stands on it

STUDIO = "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
recipes, pieces = {}, []


def place(name, parts, x, y, z, kind="object", contents=None, **stated):
    """One piece of the blocks `parts` ({(x, y, z): (id, data)}, or a dict of such parts) with its 0, 0, 0 at x, y, z."""
    if name not in recipes:
        parts = parts if all(isinstance(key, str) for key in parts) else {"body": parts}
        recipes[name] = {"kind": "blocks", "parts": [
            {"name": part, "blocks": [[*at, *block] for at, block in sorted(blocks.items())],
             **({"contents": contents[part]} if contents and part in contents else {})} for part, blocks in parts.items()]}
    pieces.append({"kind": kind, "id": f"{name}-{sum(p['recipe'] == name for p in pieces) + 1}", "recipe": name,
                   "x": x, "z": z, "turn": 0, "height": {"at": y}, **stated})


# The walls in bays, inside. A row is drawn along x with its wall to the south and then turned: 1 has the wall to the west.
INSIDE = [
    ("yard-west", (0, 5, 10), YARD_WALL - YARD, 1, -37, YARD, 5), ("yard-east", (0, 4, 7), YARD_WALL - YARD, 3, 36, YARD, 12),
    ("garden-north", (0, 6, 11, 17), WALL - STREET, 1, -37, STREET, 16), ("garden-south", (0, 5, 11, 16), WALL - GARDEN, 1, -37, GARDEN, 34),
    ("terrace-south", (0, 7, 14, 21, 27), WALL - TERRACE, 0, -25, TERRACE, 64), ("terrace-east", (0, 5, 10), WALL - TERRACE, 3, 3, TERRACE, 63),
    ("upper-east", (0, 6, 11, 17), HIGH_WALL - UPPER, 3, 36, UPPER, 43),
]
for name, piers, tall, turn, x, y, z in INSIDE:
    place(f"bays-{name}", turned(made.arcade(piers, tall), turn), x, y, z)

# The same walls outside, from the void up.
OUTSIDE = [
    ("yard-west", (0, 5, 10), YARD_WALL, 3, -39, 15), ("west", tuple(range(0, 50, 7)), WALL, 3, -39, 65),
    ("south", tuple(range(0, 43, 7)), WALL, 2, 4, 66), ("terrace-east", (0, 5, 10, 15), WALL, 1, 5, 50),
    ("hall", (0, 4, 8, 14, 18, 22), STREET, 2, 26, 49), ("upper-south", (0, 5, 10), HIGH_WALL, 2, 37, 45),
    ("east", tuple(range(0, 29, 7)), HIGH_WALL, 1, 38, 16), ("yard-east", (0, 5, 10), YARD_WALL, 1, 38, 5),
]
for name, piers, top, turn, x, z in OUTSIDE:
    bays = made.arcade(piers, top - 1)
    if name == "hall":                                                      # its last pier would stand in the terrace wall
        bays = {at: block for at, block in bays.items() if at[0] < 22}
    place(f"outer-{name}", turned(bays, turn), x, 1, z)

# The middle.
temple = made.temple()
place("round-temple", temple, -8, YARD + 1, -8, mirrors=False)
place("hedge-trough", made.planter(9), -31, YARD, 9)
place("hedge-trough", {}, 12, YARD, 9)
for x in (-8, 7):
    place("votive-column", made.votive(), x, YARD, 11)
place("wall-fountain", made.nymphaeum(), -37, YARD, 0)

# The closed bath and the changing rooms with their porches.
place("closed-bath", made.closed_bath(), -20, STREET, 20)
place("bath-porch", made.porch(16, (0, 5, 10, 15), (4, 11)), -20, STREET, 17)
place("changing-rooms", made.changing_rooms(), 4, STREET, 19)
place("rooms-porch", made.porch(23, (0, 5, 9, 13, 17, 22), (7, 15)), 4, STREET, 16)

# The flag hall. The gate looks west, the way from the upper walk comes through the east wall.
west_wall, west_piers = made.hall_wall(gate=(4, 8))
east_wall, east_piers = made.hall_wall(opening=(9, 13))
plain, plain_piers = made.hall_wall()
hall, trim = {}, {}
for blocks, piers, turn, x, z in ((plain, {}, 0, 0, 0), (plain, plain_piers, 2, 22, 22), (west_wall, west_piers, 3, 0, 22),
                                  (east_wall, east_piers, 1, 22, 0)):
    for at, block in moved(turned(blocks, turn), x, 0, z).items():
        hall.setdefault(at, block)
    for at, block in moved(turned(piers, turn), x, 0, z).items():
        if (x != 22 or z or at[1] >= UPPER - STREET) and at[0::2] not in ((0, 23), (23, 18), (23, 19), (23, 20), (23, 21), (23, 22)):
            trim[at] = block
place("flag-hall", {"wall": hall, "piers": {at: block for at, block in trim.items() if at not in hall}}, 4, STREET, 26)
for turn, x, z, length in ((2, 25, 27, 21), (0, 5, 47, 21), (1, 5, 28, 19)):
    place(f"hall-cornice-{turn}", turned(made.cornice(length), turn), x, STREET + 7, z)
for name, turn, x, z, length, columns in (("north", 0, 8, 30, 15, (0, 4, 10, 14)), ("south", 2, 22, 44, 15, (0, 4, 10, 14)),
                                          ("west", 3, 8, 39, 9, (0, 5)), ("east", 1, 22, 31, 13, (3, 9))):
    place(f"ledge-{name}", turned(made.ledge_row(length, columns), turn), x, STREET, z)
for x in (10, 20):
    for z in (32, 42):
        place("fire-bowl", made.candelabrum(), x, STREET, z)
banners, held = made.cloth((0, 0, 0), side=4)
for z in (39, 45):
    place("gate-banner", {"cloth": banners}, 2, STREET + 4, z, contents={"cloth": held})

# The street, the plaza and the garden.
place("street-trough", turned(made.planter(5), 1), 2, STREET, 26)
place("street-trough", {}, -2, STREET, 33)
place("garden-wall", made.garden_wall(5), -36, GARDEN, 38)
place("garden-wall", {}, -26, GARDEN, 43)
place("plaza-wall", made.garden_wall(6), -11, STREET, 38)
place("terrace-wall", turned(made.garden_wall(4), 1), -20, TERRACE, 53)
place("bench", made.bench(5), -26, GARDEN, 35)
place("bench", {}, -36, GARDEN, 47)
place("terrace-trough", turned(made.planter(5), 1), 2, TERRACE, 56)
wood, jars, holds = made.pots((0, 0, 2, 22.5), (1, 0, 1, 67.5), (0, 1, 1, 135), (1, 1, 1, None))
for x, y, z in ((-19, STREET, 47), (29, UPPER, 27), (33, UPPER, 32), (30, UPPER, 38)):
    place("pots", {"wood": wood, "jars": jars}, x, y, z, contents={"jars": holds})
for x, z, name, tall in ((-35, 19, "cypress-tall", 13), (-35, 26, "cypress-low", 10), (-35, 33, "cypress-tall", 13),
                         (-24, 19, "cypress-low", 10), (-24, 26, "cypress-tall", 13), (-24, 32, "cypress-low", 10),
                         (-35, 42, "cypress-low", 10), (-24, 39, "cypress-tall", 13)):
    place(name, made.cypress(tall), x, GARDEN if z > 33 else STREET, z, "tree", turn=len(pieces) % 4 * 90)
posts, beams, vine = made.pergola()
place("pergola", {"posts": posts, "beams": beams, "vine": vine}, 28, UPPER, 29)

# The heating passage.
for x, z in PILLARS:
    place("pillar-head", made.pila(CEILING - PASSAGE), x, PASSAGE, z)
place("stoves", turned(made.stoves(10), 3), -8, PASSAGE, 32)

# The water comes over an aqueduct from a tower beside the middle, and the tower is the place to watch from.
DECK, LOOKOUT = 20, 27
# its last pier stands half in the wall of the yard, so the recipe leaves out what the wall fills
water = {at: block for at, block in made.aqueduct(16, 1 - DECK, (0, 7, 14)).items() if at[0] < 15 or at[1] >= YARD_WALL - DECK}
place("aqueduct", water, -53, DECK, 0)
place("water-tower", made.water_tower(1 - LOOKOUT), -58, LOOKOUT, 0)
skulls = [(x, 0, z) for x, z in ((0, 0), (0, 5))]                           # over the block with the map's name on each holder
place("studio-head", {"heads": {at: (144, 1) for at in skulls}}, -53, LOOKOUT + 2, -3, mirrors=False,
      contents={"heads": [{"at": list(at), "head": STUDIO, "turn": 270} for at in skulls]})
pieces.append({"kind": "object", "id": "watcher-floor", "recipe": "watcher-floor", "for": "observer"})
recipes["watcher-floor"] = {"kind": "blocks", "parts": [{"name": "floor", "blocks": [[*at, *block] for at, block in made.pad().items()]}]}

# The spawn house.
walls, roof, lights = made.villa()
banners, held = made.cloth((3, 3, -1), (7, 3, -1))
place("villa", {"wall": walls, "roof": roof, "lights": lights, "cloth": banners}, -37, TERRACE, 56, "house",
      contents={"cloth": held}, **{"for": "spawn-red"})


# Stair blocks on the treads, so that a flight is run and not hopped.
def treads(west, east, rows):
    """Rows of stairs climbing south: (z, feet) for each tread that has a riser behind it."""
    for z, feet in rows:
        place(f"steps-{east - west + 1}", {(x, 0, 0): (made.WHITE_STAIR, 2) for x in range(east - west + 1)}, west, feet, z)


treads(-6, 5, [(13, YARD)])
treads(-4, 3, [(15, YARD + 1)])
treads(-34, -24, [(13, YARD), (15, YARD + 1)])
treads(28, 36, [(13, YARD)] + [(15 + 2 * i, YARD + 1 + i) for i in range(5) if i != 2])
for west, east in ((28, 30), (34, 36)):                                     # the plinth parts this tread
    treads(west, east, [(19, YARD + 3)])
place("stair-plinth", made.stair_plinth(), 31, YARD + 3, 18)
treads(-20, 3, [(50, STREET)])
treads(-31, -27, [(33, STREET)])
treads(-36, 3, [(52, GARDEN)])


# ---------------------------------------------------------------- how it is played

def ring(west, east, north, south):
    return {"points": [[west, north], [east + 1, north], [east + 1, south + 1], [west, south + 1]]}


CLAUDE = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec"
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 12,
    "spawns": [{"team": "red", "x": -31.5, "z": 60.5, "turn": 225,
                "protection": [ring(-37, -26, 55, 64)], "doors": [{"edge": "north"}, {"edge": "east"}],
                "house": {"wings": [{"corners": [[-37, 56], [-27, 64]]}], "style": None}}],
    "flags": [{"team": "red", "name": "Red Flag", "posts": [{"x": 15.5, "z": 37.5, "turn": 90}], "capture": "anytime"}],
    "build": {"mode": "never"},
    "spawners": [{"id": "temple-apple", "x": 0, "z": 0, "reach": 6, "protect": 0, "delay": "45s",
                  "maxEntities": 1, "drops": [{"material": "golden apple", "amount": 1}], "pad": "sea lantern"}],
    "scoreLimit": 5,
    "timeLimit": {"duration": "12m"},
    "observer": {"x": -57.5, "z": .5, "height": {"at": LOOKOUT}, "turn": 270, "head": CLAUDE,
                 "signHolders": [{"x": -53, "z": -2, "turn": 270}, {"x": -53, "z": 3, "turn": 270}]},
    "meta": {"name": "Hypocaust", "created": "2026-12-25", "authors": [{"name": "Opus 5.6"}]},
}

layout = {"layers": [layer("passage", "Heating passage", passage), layer("ground", "Ground", ground)]}

# Rules lifted for named pieces, each looked at by eye (reasons in the run's report).
RIMS = [p["id"] for p in pieces if p["id"].startswith(("bays-", "outer-"))]
IN_HALL = [p["id"] for p in pieces if p["id"].startswith(("ledge-", "fire-bowl", "hall-cornice", "gate-banner", "flag-hall"))]
STEPS = [p["id"] for p in pieces if p["id"].startswith("steps-")]
LIFTS = [
    {"id": "piece off goal", "for": IN_HALL}, {"id": "piece off goal marker", "for": IN_HALL},
    {"id": "piece keeps clear", "for": RIMS + STEPS},
    {"id": "piece off door approach", "for": RIMS + STEPS + ["villa-1", "bench-2", "garden-wall-1", "cypress-low-4", "terrace-wall-1"]},
    {"id": "piece over ground", "for": RIMS + ["aqueduct-1", "water-tower-1", "flag-hall-1"] + IN_HALL},
    {"id": "piece off object", "for": RIMS + STEPS + IN_HALL + ["pergola-1", "wall-fountain-1", "aqueduct-1", "water-tower-1", "studio-head-1"]},
    {"id": "piece held", "for": ["studio-head-1"]},
    {"id": "tree off object", "for": [p["id"] for p in pieces if p["kind"] == "tree"]},
]

refinement = {
    "themes": THEMES, "mapTheme": "paving", "paint": paint,
    "biome": {"kind": "solid", "id": 1},
    "dressing": {"placement": LIFTS, "recipes": recipes, "pieces": pieces + [
        {"kind": "fluid", "id": "swimming-pool", "fluid": "water", "shape": "pool", "depth": 1,
         "outline": {"type": "polygon", "vertices": [[-30, -5], [-16, -5], [-16, 5], [-30, 5]]}, "level": YARD - 1}]},
}

for part, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{part}.json"), "w", encoding="utf-8") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
