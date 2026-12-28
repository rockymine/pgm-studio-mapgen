#!/usr/bin/env python3
"""Ochregate: destroy the monument in a town on both walls of an ochre gorge, half turned about 0, 0.

A river runs to the middle with a quay on each side. The town stands on two terraces of different height, the moor lies
over them. Three bridges cross at three heights. One mesh is all the ground: `top` says how high it is anywhere, and the
mesh takes its points along the edges of the terraces. Red is north, z < 0.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import showcase  # noqa: E402

import made  # noqa: E402

QUAY, WEST, EAST, HEAD, MOOR_WEST, MOOR_EAST, WATER = 10, 18, 23, 26, 34, 38, 8      # top courses
CENTRE = [(-120, 0), (-88, 0), (-80, -2), (-72, -4), (-64, -2), (-56, 2), (-48, 2), (-40, -2), (-32, -3), (-24, 0), (-16, 2), (-8, 2)]      # where the river runs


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
    """The cut across the gorge at z: rows of distance from the river and top course."""
    west, east = between(z, [(-94, HEAD), (-76, WEST)]), between(z, [(-94, HEAD), (-84, EAST)])
    moor_west, moor_east = between(z, [(-46, MOOR_WEST), (-18, WEST + 5)]), between(z, [(-46, MOOR_EAST), (-18, EAST + 4)])
    wide = between(z, [(-106, 22), (-88, 37)])                                        # the terraces narrow round the spawn
    floor = between(z, [(-86, HEAD), (-84, 5), (-17, 5), (-14, 9)])                    # the head cliff, the bed, the sill
    row_west, row_east = between(z, [(-91, HEAD), (-86, WEST)]), between(z, [(-91, HEAD), (-86, EAST)])      # level under the houses
    quay = between(z, [(-86, HEAD), (-84, QUAY)])
    return [(-66, moor_west + 2), (-wide - 12, moor_west + 1), (-wide - 2, moor_west), (-wide, row_west), (-wide * .72, row_west), (-20.5, west), (-14.5, west), (-13, quay),
            (-5, quay), (-4, floor), (0, floor), (4, floor), (5, quay), (13, quay), (14.5, east), (20.5, east), (wide * .72, row_east), (wide, row_east),
            (wide + 2, moor_east), (wide + 12, moor_east + 1), (66, moor_east + 2)]


def top(x, z):
    height = between(x - middle(z), section(z))
    return max(height, between(z, [(-122, 37), (-114, HEAD)])) if z < -114 else height   # the ridge behind the spawn


COAST = [(-58, -140), (-44, -158), (-20, -168), (6, -166), (30, -168), (52, -154), (64, -134), (62, -112), (64, -90), (66, -72), (68, -58), (68, -44), (64, -32), (54, -21), (42, -15),
         (20, -13), (-20, -13), (-40, -15), (-56, -21), (-66, -36), (-65, -52), (-68, -70), (-63, -92), (-60, -112)]
LAND = [[x, z] for x, z in COAST]


def past_the_coast(every=6, out=3):
    """Points outside the coast, all the way round, at the height the coast has beside them."""
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        length = math.dist((ax, az), (bx, bz))
        for step in range(max(1, round(length / every))):
            share = step / max(1, round(length / every))
            x, z = ax + (bx - ax) * share, az + (bz - az) * share
            away = math.hypot(x, z + 66)
            yield x + out * x / away, z + out * (z + 66) / away, top(x, z)


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def knots():
    """Points along every edge of the cut, one row of them every four blocks."""
    for z in [-120, -117, -114, -111, -108, -104, -100, -96, -92, -89, -86, -84, *range(-80, -16, 4), -14]:
        for away, height in section(z):
            x = middle(z) + away
            if inside(x, z) and abs(away) < 60:
                yield x, z, top(x, z)


def behind():
    """Points of the land behind the spawn, under the buttes."""
    for z in range(-162, -121, 8):
        for x in range(-56, 65, 12):
            if inside(x, z):
                yield x, z, top(x, z)


def at(z, away):
    """A place so far from the river."""
    return round(middle(z) + away, 1), z


def climb(name, radius, *points):
    """A way at stated heights, held out of the modifiers: [x, z, top course]."""
    return {"id": name, "type": "polyline", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "radius": radius,
            "theme": "way", "vertices": [[x, z] for x, z, _ in points], "anchor_heights": [y + 1 for _, _, y in points]}


CLIMBS = [
    climb("west-stair", 2, (*at(-82, -17), 20), (*at(-62, -17), QUAY), (*at(-60, -9.5), QUAY)),
    climb("east-stair", 2, (*at(-87, 17), 24), (*at(-61, 17), QUAY), (*at(-60, 9.5), QUAY)),
    climb("goat-way", 1.5, (-49, -76, MOOR_WEST), (-52, -90, 36), (-50, -106, 39), (-42, -117, 42), (-32, -124, 46), (-24, -130, 50), (-17, -135, 54), (-13, -139, 56), (-13, -144, 56)),
    climb("west-ramp", 2.5, (-13, -93, HEAD), (-24, -93, HEAD), (-45, -82, MOOR_WEST), (-50, -76, MOOR_WEST)),
    climb("east-ramp", 2.5, (13, -93, HEAD), (20, -93, HEAD), (43, -80, MOOR_EAST - 1), (47, -73, MOOR_EAST)),
]
UPPER = (-47, -62)                                                                     # the west monument, on the hill before the farm
# where the houses stand: name, style, z, distance from the river, turn, top course of the ground
SEATS = [("west-0", "jetty", -78, -31, 270, WEST), ("west-1", "low", -67, -31, 270, WEST), ("west-2", "eaves", -59, -32, 270, WEST), ("west-3", "hall", -31, -31, 270, WEST),
         ("east-0", "eaves", -78, 31, 90, EAST), ("east-1", "jetty", -60, 31, 90, EAST), ("east-2", "balcony", -27, 31, 90, EAST),
         ("river-mill", "mill", -75, 9, 0, QUAY), ("warehouse", "store", -75, -9, 0, QUAY), ("moor-farm", "farm", -64, -59, 270, MOOR_WEST + 1)]


def yard(name, style, z, away, turn, course):
    """Level ground under a house and a block round it."""
    wide, deep = (5 if style in ("hall", "balcony", "farm") else 4), 4
    x, (half_x, half_z) = round(middle(z) + away), (deep, wide) if turn else (wide, deep)
    return {"id": f"yard-{name}", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": course + 1, "theme": "gorge",
            "min_x": x - half_x, "max_x": x + half_x + 1, "min_z": z - half_z, "max_z": z + half_z + 1}


shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "gorge", "vertices": LAND,
           "points": [[round(x + .5, 1), round(z + .5, 1), round(y + 1, 2)] for x, z, y in [*knots(), *behind(), *past_the_coast()]]},
          *(yard(*seat) for seat in SEATS), *CLIMBS,
          {"id": "upper-square", "type": "ellipse", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": MOOR_WEST + 1, "theme": "gorge",
           "center_x": UPPER[0] + .5, "center_z": UPPER[1] + .5, "radius": 7, "radius_z": 9}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "side", "name": "One side", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}

# the wall of rock behind the spawn: name, x, z, half its size, top course. Later ones grow out of earlier ones.
BUTTES = [("apron-west", -34, -138, 21, 15, 46), ("apron-east", 34, -139, 22, 16, 48), ("apron-middle", 0, -150, 24, 12, 52),
          ("west", -40, -140, 12, 10, 63), ("west-crown", -36, -148, 8, 9, 77), ("fin", -13, -147, 13, 6, 70), ("middle", 8, -154, 12, 8, 62), ("tower", 13, -152, 8, 8, 80),
          ("east", 38, -144, 13, 11, 66), ("east-crown", 34, -150, 8, 7, 80), ("shoulder", 53, -128, 8, 9, 57), ("outpost", -51, -124, 7, 8, 54)]


def butte(name, x, z, wide, deep, height):
    """A flat topped rock whose outline bulges and draws in by turns."""
    ring = [(x + wide * (1 + .16 * math.cos(3 * n + x)) * math.cos(n * math.pi / 7), z + deep * (1 + .16 * math.sin(2 * n + z)) * math.sin(n * math.pi / 7)) for n in range(14)]
    apron = name.startswith("apron")
    return {"id": f"butte-{name}", "op": "butte", "top": height, "cliff": 2 if apron else 1.5, "talus": 7 if apron else 3, "apron": .45 if apron else .25,
            "mask": {"areas": [{"type": "polygon", "vertices": [[round(a, 1), round(b, 1)] for a, b in ring]}]}}


def cave(name, radius, seed, *points):
    """A natural passage through stated floors."""
    return {"id": name, "op": "tunnel", "brush": "boulder", "cover": 2, "dress": False, "seed": seed, "mask": {"areas": [
        {"type": "polyline", "radius": radius, "rough": {"cell": 10, "share": .22, "seed": seed}, "vertices": [list(point) for point in points]}]}}


# wet ground where the hidden hall comes out
MIRE = {"type": "ellipse", "center_x": 36, "center_z": -112, "radius": 12, "radius_z": 9}
modifiers = [*[butte(*rock) for rock in BUTTES],
    {"id": "hoodoo-a", "op": "spire", "top": 58, "taper": 1.6, "mask": {"areas": [{"type": "ellipse", "center_x": -8, "center_z": -128, "radius": 4, "radius_z": 4}]}},
    {"id": "hoodoo-b", "op": "spire", "top": 52, "taper": 1.6, "mask": {"areas": [{"type": "ellipse", "center_x": 14, "center_z": -133, "radius": 4, "radius_z": 3}]}},
    {"id": "window", "op": "tunnel", "brush": "tube", "cover": 5, "dress": False, "mask": {"areas": [
        {"type": "polyline", "radius": 5, "vertices": [[-13, -128, 56], [-13, -147, 56], [-13, -166, 56]]}]}},
    # behind the window: a passage west to a room with a ladder to the crown, and one that sinks east under the rock to a hidden hall
    cave("crown-way", 2.5, 11, (-15, -148, 56), (-24, -148, 55), (-33, -148, 54)),
    {"id": "crown-room", "op": "chamber", "floor": 54, "height": 6, "cover": 4, "dress": False, "mask": {"areas": [{"type": "ellipse", "center_x": -36, "center_z": -147, "radius": 6, "radius_z": 5}]}},
    {"id": "crown-shaft", "op": "shaft", "floor": 54, "ladder": True, "mask": {"areas": [{"type": "ellipse", "center_x": -35, "center_z": -143, "radius": 1.5, "radius_z": 1.5}]}},
    cave("deep-way", 2.5, 12, (-40, -147, 54), (-46, -140, 49), (-39, -134, 44), (-30, -138, 39), (-18, -144, 38), (-4, -150, 39), (8, -150, 40)),
    {"id": "hidden-hall", "op": "chamber", "floor": 40, "height": 9, "cover": 4, "dress": False, "mask": {"areas": [
        {"type": "ellipse", "center_x": 14, "center_z": -148, "radius": 12, "radius_z": 8, "rough": {"cell": 5, "share": .15, "seed": 3}}]}},
    cave("hall-way", 2.5, 13, (22, -146, 40), (32, -140, 41), (36, -128, 40), (35, -119, 37)),
    {"id": "roll", "op": "noise", "seed": 6, "sizes": [{"cell": 16, "octaves": 2, "rise": 3}], "mask": {"areas": [
    {"type": "polygon", "vertices": [[-72, -126], [-24, -126], [-47, -84], [-46, -40], [-46, -10], [-72, -10]]},
    {"type": "polygon", "vertices": [[72, -126], [24, -126], [46, -84], [47, -40], [46, -10], [72, -10]]}]}},
    {"id": "mire", "op": "crater", "floor": 35, "flat": 6, "slope": 0.5, "mask": {"areas": [MIRE | {"radius": 10, "radius_z": 8}]}},
    {"id": "smugglers", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 5, "mouth": 3, "mask": {"areas": [
        {"type": "polyline", "radius": 2.5, "vertices": [[-10, -23, 10], [-20, -22, 10], [-42, -23, 13], [-52, -29, 20], [-60, -42, 30]]}]}}]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


GRASS, DIRT, COARSE, GRAVEL = solid(2), solid(3), solid(3, 1), solid(13)
CLAY, ORANGE, YELLOW, BROWN, WHITE, RED = solid(172), solid(159, 1), solid(159, 4), solid(159, 12), solid(159), solid(159, 14)
# one block to a bed, and every bed rises and falls with the land over it
ROCK = bands("height", (CLAY, 4), (ORANGE, 3), (YELLOW, 1), (CLAY, 3), (WHITE, 1), (ORANGE, 2), (CLAY, 3), (RED, 1), (ORANGE, 3), (YELLOW, 1), (CLAY, 4),
             (WHITE, 1), (CLAY, 3), (BROWN, 1), (ORANGE, 3)) | {"follow": 60, "reach": 24}
ROCK["stack"]["ending"] = "cycle"
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
SAND = cell(17, 3, solid(24, 2), solid(24, 2), solid(24), rise=1)                      # the squares round the monuments
PAVING = cell(18, 3, solid(98), solid(98), solid(98), solid(98, 2), rise=1)            # the quays, as the bridge over them
WAY = cell(21, 3, COARSE, COARSE, DIRT)
THEMES = {
    "gorge": {"surface": {"material": bands("slope", (TURF, 34), (cell(3, 3, COARSE, DIRT), 8), (ROCK, 48)), "depth": 3},
              "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
    "way": {"surface": {"material": WAY, "depth": 1}, "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[round(x + .5, 1), round(z + .5, 1)] for x, z in points], **rest}


def road(name, radius, *points, material=WAY):
    return {"id": name, "label": "path", "material": material, "outline": line(radius, *points)}


def along(first, last, *rows):
    """A road that keeps a stated distance from the river, one point every four blocks: rows of z and distance."""
    return [at(z, between(z, rows)) for z in range(first, last + 1, 4)]


GOALS = {"West": (*UPPER, MOOR_WEST), "East": (*at(-45, 27), EAST)}
CROSSINGS = {"covered-bridge": (-52, WEST, 0), "stone-bridge": (-30, QUAY, 0)}     # z, course, aside
FLAT = {"kind": "slope", "to": 24}
# what breaks the beds on every bare face: blocks of rock that slipped, so their beds lie two courses off, and pockets of one colour
FACE = [{"kind": "blocks", "blocks": ["air"], "side": "beside"}, {"kind": "blocks", "blocks": ["grass block", "dirt", "coarse dirt"], "not": True}]
SLIPPED = ROCK | {"stack": {"bands": ROCK["stack"]["bands"][5:] + ROCK["stack"]["bands"][:5], "ending": "cycle"}}
MUD = cell(61, 3, solid(3, 2), solid(3, 2), solid(3, 2), COARSE, BROWN)
paint = [
    {"id": "slipped", "material": SLIPPED, "masks": [*FACE, {"kind": "cell", "seed": 5, "cellSize": 14, "warp": 2, "rise": 9, "from": .75}]},
    *[{"id": f"pocket-{name}", "material": material, "masks": [*FACE, {"kind": "noise", "seed": 23, "scale": 11, "octaves": 1, "rise": 6, "from": share}]}
      for name, material, share in (("rim", ORANGE, .68), ("core", RED, .78))],
    {"id": "mire-edge", "material": MUD, "outline": MIRE | {"radius": 14, "radius_z": 11}, "masks": [FLAT, {"kind": "noise", "seed": 9, "scale": 6, "from": .4}]},
    {"id": "mire-mud", "material": MUD, "outline": MIRE | {"radius": 11, "radius_z": 8}},
    {"id": "mire-bed", "material": cell(62, 2, solid(82), BROWN, COARSE), "outline": MIRE, "masks": [{"kind": "blocks", "blocks": ["water"], "side": "above"}]},
    {"id": "quays", "material": PAVING, "masks": [FLAT, {"kind": "height", "from": 9, "to": 11}], "outline": {
        "type": "polygon", "vertices": [*(list(at(z, -13.5)) for z in (-85, -74, -54, -36, -20, -13)),
                                        *(list(at(z, 13.5)) for z in (-13, -20, -36, -54, -74, -85))]}},
    *[{"id": f"plaza-{side.lower()}{ring}", "material": material, "masks": [FLAT, *masks],
       "outline": {"type": "ellipse", "center_x": x + .5, "center_z": z + .5, "radius": r, "radius_z": r + 2}} for side, (x, z, _) in {**GOALS, "Old": (*at(-45, -27), WEST)}.items()
      for ring, material, r, masks in (("-worn", COARSE, 10, [{"kind": "noise", "seed": 12, "scale": 3, "from": .5}]),
                                       ("-edge", SAND, 8, [{"kind": "noise", "seed": 31, "scale": 3, "from": .5}]), ("", SAND, 4, []))],
    *[{"id": f"{name}-floor", "material": cell(9, 3, COARSE, DIRT, CLAY), "masks": [{"kind": "blocks", "blocks": ["air"], "of": name, "side": "above"}]}
      for name in ("crown-way", "crown-room", "deep-way", "hidden-hall", "hall-way")],
    {"id": "passage", "material": cell(9, 2, GRAVEL, CLAY, COARSE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "smugglers", "side": "above"}]},
    road("covered-way", 2, at(-52, -22), at(-52, 23)),
    road("stone-way", 2, at(-30, -9.5), at(-30, 9.5)),
    road("west-down", 1.5, at(-83, -22), at(-81, -17), at(-62, -17), at(-60, -9.5)),
    road("east-down", 1.5, at(-88, 23), at(-86, 17), at(-61, 17), at(-60, 9.5)),
    road("west-quay", 1.5, *along(-61, -13, (0, -10.5)), material=PAVING),
    road("east-quay", 1.5, *along(-61, -13, (0, 9)), material=PAVING),
    road("goat-path", 1, (-49, -78), (-52, -90), (-50, -106), (-42, -117), (-32, -124), (-24, -130), (-17, -135), (-13, -139), (-13, -144)),
    road("west-moor", 2.5, (-13, -93), (-24, -93), (-45, -82), (-50, -76), (-49, -60), (-46, -44), (-44, -28), (-40, -16)),
    road("east-moor", 2.5, (13, -93), (20, -93), (43, -80), (47, -73), (47, -60), (47, -44), (47, -28), (40, -16)),
    road("west-street", 2, (0, -102), (0, -92), (-12, -92), *along(-86, -13, (-86, -24), (-60, -24), (-50, -21), (-34, -22), (-13, -22))),
    road("east-street", 2, (0, -92), (12, -92), *along(-90, -13, (-90, 24), (-60, 24), (-50, 20), (-13, 20))),
    # plants: dead bushes in the mire, dry grass over the land
    *[{"id": name, "material": material, "outline": MIRE, "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["dirt", "coarse dirt", "clay"], "side": "below"}, {"kind": "noise", "scale": 4, "from": start}, {"kind": "cell", "to": share}]}
      for name, material, start, share in (("mire-scrub", solid(32), .5, .2),)],
    *[{"id": name, "material": material, "outline": {"type": "polygon", "vertices": LAND}, "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "noise", "scale": 10, "from": start}, {"kind": "cell", "to": share}]}
      for name, material, start, share in (("grass", solid(31, 1), .45, .3),)],
]

# ---------------------------------------------------------------- what stands on it


def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": round(x), "z": z, **rest}


def beside(name, style, z, away, **rest):
    """A thing on a terrace that looks at the river."""
    return recipe(name, middle(z) + away, z, style, turn=270 if away < 0 else 90, **rest)


HOUSES = [recipe(name, middle(z) + away, z, f"house-{style}", turn=turn, height={"at": course + 1}) for name, style, z, away, turn, course in SEATS]
GOODS = [beside(f"goods-{n}", style, z, away) for n, (style, z, away) in enumerate((
    ("crates", -72, -30), ("wood", -62, -31), ("hay", -25, -30), ("crates", -72, 30), ("wood", -67, 30), ("hay", -34, 30), ("crates", -20, 31),
    ("crates", -68, -9), ("crates", -68, 9), ("wood", -36, -6), ("crates", -23, 6)))] + [recipe("goods-farm", -57, -73, "hay"), recipe("goods-wind", 53, -47, "crates")]
FENCES = [recipe(f"fence-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate((
    ("fence-lamp", *at(-68, -19), 90), ("fence", *at(-33, -18), 90), ("fence-short", *at(-60, 19), 90), ("fence-lamp", *at(-36, 17), 90), ("fence", *at(-19, 17), 90),
    ("fence", -54, -84, 90), ("fence-lamp", -50, -38, 90), ("fence", 51, -64, 90), ("fence-short", 43, -52, 90), ("fence-lamp", 51, -38, 90),
    ("fence", -20, -98, 0), ("fence-short", -6, -88, 0)))]

TREES = showcase.trees()
styles = {**{name: made.ALL[name] for name in made.ALL}, "acacia": TREES["acacia-2"]["style"], "wide-acacia": TREES["acacia-5"]["style"], "olive": TREES["small-olive-1"]["style"],
          "rock": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 2.4, "rock": cell(51, 2, CLAY, ORANGE)}}
RIVER = (-85, -74, -54, -36, -20, -14)
props = [
    recipe("outpost", 82, 0, height={"at": 48}, mirrors=False),                         # where those who watch stand
    {"id": "river", "kind": "fluid", "fluid": "water", "shape": "basin", "level": WATER, "outline": {
        "type": "polygon", "vertices": [*(list(at(z, -6)) for z in RIVER), *(list(at(z, 6)) for z in reversed(RIVER))]}},
    *[{"id": name, "kind": "fluid", "fluid": "water", "shape": "pool", "level": 34, "depth": 1, "outline": {
        "type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep, "rough": {"cell": 3, "share": .3, "seed": 8 + n}}}
      for n, (name, x, z, wide, deep) in enumerate((("pool-west", 31.5, -111.5, 3, 4), ("pool-east", 40.5, -112.5, 3.5, 3), ("pool-mid", 36, -108.5, 2.5, 2)))],
    *[recipe(name, middle(z), z, height={"at": course}) for name, (z, course, _) in CROSSINGS.items()],
    *HOUSES,
    {"id": "town-hall", "kind": "recipe", "style": "house-spawn", "x": 0, "z": -108, "room": "spawn-red"},
    recipe("windmill", 59, -53),
    recipe("wheel", middle(-75), -75, height={"at": WATER - 2}),
    recipe("crane", *at(-44, -5.5)), recipe("boat", *at(-40, 1), height={"at": WATER}), recipe("boat-2", *at(-62, -1), style="boat", height={"at": WATER}),
    beside("stall-red", "stall-red", -22, -27), beside("stall-3", "stall-blue", -16, -26), beside("stall-blue", "stall-blue", -18, 27),
    *GOODS, *FENCES,
    recipe("waterfall", 0, -83, height={"at": WATER + 1}),
]
for n, (style, x, z) in enumerate((("acacia", -60, -80), ("wide-acacia", -59, -48), ("acacia", -56, -26), ("wide-acacia", 57, -84), ("acacia", 58, -34),
                                   ("acacia", 58, -100), ("wide-acacia", -38, -106))):
    props.append(recipe(f"acacia-{n}", x, z, style, turn=90 * (n % 4)))
# on the plateaus: trees, a camp before the window, old bones, and a lookout at the end of the rope bridge
for n, (style, x, z) in enumerate((("acacia", -47, -139), ("olive", -36, -127), ("acacia", 41, -139), ("olive", 29, -132), ("olive", 53, -129), ("olive", -52, -125),
                                   ("olive", 34, -151), ("olive", -37, -154))):
    props.append(recipe(f"high-{n}", x, z, style, turn=90 * (n % 4)))
props += [recipe("rope-bridge", -11, -150, height={"at": 76}), recipe("camp", -27, -124, turn=90), recipe("bones", 12, -146, turn=90, height={"at": 40}),
          *[recipe(f"cave-lamp-{n}", x, z, "ember", height={"at": y}) for n, (x, z, y) in enumerate(
              ((5, -152, 40), (22, -148, 40), (24, -151, 40), (-37, -146, 54), (-22, -149, 55), (-8, -149, 39), (-31, -137, 39)))],
          recipe("hoard", 11, -153, "crates", height={"at": 40}), recipe("lookout", 14, -153)]
for n, (z, away) in enumerate(((-68, 34), (-20, -35))):
    props.append(recipe(f"olive-{n}", *at(z, away), "olive", turn=90 * (n % 4)))
for n, (x, z) in enumerate(((-57, -98), (50, -98), (-46, -101), (57, -70))):
    props.append({"id": f"rock-{n}", "kind": "boulder", "style": "rock", "x": x, "z": z, "turn": 90 * (n % 4)})
props += [recipe("willow-0", 29, -104, "willow"), recipe("willow-1", 46, -110, "willow", turn=90), recipe("willow-2", 41, -119, "willow-low", turn=180),
          recipe("boardwalk", 35, -119, height={"at": 35})]

# goods lean on the houses, fences stand on the edge of a way, a stall is served from it
CLOSE = [thing["id"] for thing in (*HOUSES, *GOODS, *FENCES)] + ["crane", "stall-red", "stall-3", "stall-blue"]
placement = [{"id": "prop back from house", "for": CLOSE, "masks": []},
             {"id": "prop back from road", "for": CLOSE, "masks": [{"kind": "blocks", "of": "path", "side": "across", "within": 0, "not": True}]}]

# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"team": "red", "point": {"x": 0.5, "y": HEAD + 1, "z": -107.5}, "yaw": 0,
                "protection": [{"points": [[-7, -115], [12, -115], [12, -96], [-7, -96]]}],
                "house": {"wings": [{"corners": [[-4, -112], [4, -104]]}], "style": None}, "doors": [{"edge": "south"}],
                "iron": [{"x": 8.5, "y": HEAD + 1, "z": -100.5}]}],
    "destroyables": [{"owner": "red", "name": f"{side} Monument", "style": "pillar-3", "materials": "obsidian",
                      "anchor": {"x": round(x), "y": y + 1, "z": z}, "height": {"over": 4}} for side, (x, z, y) in GOALS.items()],
    "build": {"areas": [{"points": [[-44, -17], [44, -17], [44, 17], [-44, 17]]}]},
    "spawners": [{"id": f"hidden-gold-{n}", "at": {"x": x, "y": 41, "z": z}, "pad": "gold block", "delay": "45s", "maxEntities": 2,
                  "drops": [{"material": "golden apple", "amount": 1}]} for n, (x, z) in enumerate(((17.5, -152.5), (-17.5, 152.5)))],
    "observer": {"point": {"x": 82, "y": 48, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 82, "y": 49, "z": -3}, "facing": "south"}, {"point": {"x": 82, "y": 49, "z": 3}, "facing": "north"}]},
}
placement.append({"id": "plazas stay open", "for": ["tree", "boulder", "object", "chest"],
                  "masks": [{"kind": "blocks", "of": f"plaza-{side}", "not": True} for side in ("west", "east", "old")]})
refinement = {
    "themes": THEMES, "mapTheme": "gorge", "biome": {"kind": "solid", "id": 35}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement},
    "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
if "--count" in sys.argv:
    print(len(shapes[0]["points"]), "mesh points")
