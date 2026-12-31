#!/usr/bin/env python3
"""Last Chair: destroy the monument in a snowed-in valley with a chair lift, half turned about 0, 0.

The valley is that of Map Snow R8: a road that winds up from the middle to the spawn, a village terrace on one side of it and a plateau
over a cliff on the other. New are the frozen lake between the sides, the village round its church, the lift up to the plateau and the
ice cave under it. One mesh is all the ground: `top` says how high it is anywhere. Red is south, z > 0.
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
import showcase  # noqa: E402

ICE, SHORE, VILLAGE, PLATEAU, SHELF, LODGE = 10, 12, 19, 25, 31, 28                         # top courses


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


ROAD = [(0, 0), (17, 0), (22, -2), (30, -5), (40, -3), (50, 3), (60, 2), (70, -3), (80, -7), (90, -5), (97, -2), (104, -1)]
CLIMB = [(0, SHORE), (22, SHORE), (30, 14), (40, 15), (50, 17), (60, 19), (70, 21), (80, 23), (90, 27), (94, LODGE), (116, LODGE), (124, 33), (138, 46)]


def section(z):
    """The cut across the valley at z: rows of x and top course."""
    middle, road = between(z, ROAD), between(z, CLIMB)
    west = between(z, [(16, SHORE), (31, 13), (35, PLATEAU), (64, PLATEAU), (72, SHELF), (94, SHELF), (106, 35), (122, 42), (138, 50)])
    east = between(z, [(16, SHORE), (38, 13), (53, VILLAGE), (78, VILLAGE), (92, 26), (104, 30), (122, 40), (138, 48)])
    foot_west, foot_east = between(z, [(0, -41), (20, -42), (104, -42), (122, -34)]), between(z, [(0, 41), (20, 40), (104, 40), (122, 34)])
    rise = between(z, [(0, 9), (30, 12), (60, 15), (138, 16)])
    cliff = 3.5 if west - road > 4 else 12
    return [(-58, west + rise), (foot_west - 6, west + rise * .55), (foot_west, west), (middle - 8 - cliff, west), (middle - 8, road), (middle, road), (middle + 7, road), (middle + 14, east),
            (foot_east, east), (foot_east + 6, east + rise * .55), (58, east + rise)]


def lake(x, z):
    """How far a place lies from the middle of the lake, 1 at its shore."""
    a = math.atan2(z, x)
    return math.hypot(x / 37, z / 14.5) / (1 + .07 * math.cos(4 * a + .6) + .05 * math.cos(6 * a))


def top(x, z):
    height, far = between(x, section(abs(z))), lake(x, z)
    if far < 1.0:
        return ICE
    return min(height, ICE + (far - 1) * 9) if far < 1.35 else height


COAST = [(50, 0), (54, 11), (49, 25), (54, 41), (50, 58), (56, 76), (52, 94), (55, 110), (45, 124), (29, 132), (9, 137), (-10, 133), (-28, 137), (-44, 127), (-55, 111), (-50, 93), (-56, 75), (-51, 57),
         (-55, 40), (-49, 24), (-54, 10), (-50, 0)]


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def knots():
    for z in [0, 3, 6, 9, 11, 13, 15, 17, 19, 22, 26, 29, 31, 33, 35, 38, *range(42, 134, 4)]:
        for x, _ in section(z):
            if inside(x, z + .01):
                yield x, z, top(x, z)
        if z < 24:
            for x in range(-48, 49, 4):
                yield x + .3, z + .2, top(x + .3, z + .2)


def past_the_coast(every=6, out=3):
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:]):
        steps = max(1, round(math.dist((ax, az), (bx, bz)) / every))
        for step in range(steps + 1):
            x, z = ax + (bx - ax) * step / steps, az + (bz - az) * step / steps
            away = math.hypot(x, z - 60)
            yield x + out * x / away, z + out * (z - 60) / away, top(x, z)
    for x in range(-52, 53, 4):
        yield x + .1, -3, top(x + .1, -3)


def climb(name, radius, *points):
    """A way at stated heights, held out of the modifiers: [x, z, top course]."""
    return {"id": name, "type": "polyline", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "radius": radius, "theme": "way",
            "vertices": [[x + .5, z + .5] for x, z, _ in points], "anchor_heights": [y + 1 for _, _, y in points]}


# where the houses stand: name, style, x, z, turn, top course, half its size
SEATS = [("lake-1", "chalet-long", 27, 27, 0, 12, 5, 8), ("lake-2", "shop", -13, 21, 90, 12, 7, 5), ("lake-3", "chalet-low", 40, 34, 270, 13, 6, 4),
         ("terrace-1", "chalet", 32, 50, 270, 18, 7, 5), ("terrace-2", "chalet-long", 20, 81, 180, VILLAGE, 5, 8), ("terrace-3", "chalet-low", 35, 80, 270, VILLAGE, 6, 4),
         ("church", "church", 33, 65, 270, VILLAGE, 11, 5), ("hut", "chalet", -33, 101, 0, SHELF + 1, 5, 7)]
GOALS = {"Church": (12, 65, VILLAGE), "Summit": (-27, 57, PLATEAU)}
LIFT = -27                                                                                  # the lift runs along z over this x


def yard(name, _, x, z, turn, course, wide, deep):
    return {"id": f"yard-{name}", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": course + 1, "theme": "snow",
            "min_x": x - wide, "max_x": x + wide + 1, "min_z": z - deep, "max_z": z + deep + 1}


def disc(name, x, z, course, r, deep):
    return {"id": name, "type": "ellipse", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": course + 1, "theme": "snow", "center_x": x + .5, "center_z": z + .5,
            "radius": r, "radius_z": deep}


CLIMBS = [climb("lift-walk", 1.8, (-7, 30, 14), (-15, 30, 14), (-20, 30, 13)),
          climb("cliff-way", 2, (-19, 31, 13), (-37, 31, 14), (-39, 36, 18), (-38, 45, 23), (-34, 50, PLATEAU)),
          climb("stair-way", 2.6, (-3, 56, 18), (-9, 63, 21), (-14, 69, 25), (-20, 73, 29), (-25, 75, SHELF - 1)),
          climb("lodge-way", 2, (-3, 99, LODGE), (-14, 95, 29), (-24, 91, SHELF), (-32, 91, SHELF + 1))]
shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "snow", "vertices": [list(at) for at in COAST],
           "points": [[round(x + .5, 1), round(z + .5, 1), round(y + 1, 2)] for x, z, y in [*knots(), *past_the_coast()]]},
          disc("church-square", *GOALS["Church"], 9, 8), disc("summit-square", *GOALS["Summit"], 8, 8), disc("lodge-yard", 0, 105, LODGE, 17, 13),
          {"id": "groomer-stand", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": SHELF + 1, "theme": "snow", "min_x": -41, "max_x": LIFT - 5, "min_z": 77, "max_z": 90},
          {"id": "station-floor", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": 14, "theme": "snow", "min_x": LIFT - 6, "max_x": LIFT + 7, "min_z": 15, "max_z": 29},
          {"id": "top-floor", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": SHELF + 1, "theme": "snow", "min_x": LIFT - 6, "max_x": LIFT + 7, "min_z": 78, "max_z": 91},
          {"id": "pylon-foot", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": 21, "theme": "way", "min_x": LIFT - 1, "max_x": LIFT + 2, "min_z": 40, "max_z": 43},
          {"id": "pylon-foot-2", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": 28, "theme": "way", "min_x": LIFT - 1, "max_x": LIFT + 2, "min_z": 68, "max_z": 71},
          *(yard(*seat) for seat in SEATS), *CLIMBS]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "side", "name": "One side", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def oval(x, z, r, deep, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep, "turn": turn, **rest}


PEAKS = [("back-west", -36, 126, 20, 14, 15), ("back-east", 30, 126, 20, 13, 18), ("back-middle", -4, 134, 14, 8, 9), ("west", -52, 58, 9, 20, 10), ("west-far", -53, 96, 10, 14, 12), ("east", 52, 52, 9, 16, 9),
         ("east-far", 53, 88, 10, 16, 12), ("west-low", -51, 14, 8, 12, 6), ("east-low", 51, 16, 8, 12, 6)]
CAVE = [(-19, 31, 14), (-19, 37, 14), (-21, 44, 14), (-24, 51, 14), (-16, 52, 14), (-9, 50, 15), (-4, 48, 16)]   # in from the lake, a hall under the summit, out to the road
modifiers = [*[{"id": f"peak-{name}", "op": "mound", "rise": rise, "power": 1.4, "mask": {"areas": [oval(x, z, r, deep)]}} for name, x, z, r, deep, rise in PEAKS],
             {"id": "crags", "op": "noise", "seed": 77, "sizes": [{"cell": 9, "octaves": 3, "rise": 5}], "mask": {"areas": [oval(x, z, r, deep) for _, x, z, r, deep, _ in PEAKS]}},
             {"id": "ice-cave", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 4, "mouth": 2, "mask": {"areas": [
                 {"type": "polyline", "radius": 2.8, "rough": {"cell": 10, "share": .2, "seed": 4}, "vertices": [list(at) for at in CAVE]}]}},
             {"id": "ice-hall", "op": "chamber", "floor": 14, "height": 7, "cover": 3, "mask": {"areas": [oval(-27, 53, 8, 6, rough={"cell": 5, "share": .15, "seed": 3})]}}]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


SNOW, DIRT, COARSE, PODZOL, GRASS, GRAVEL = solid(80), solid(3), solid(3, 1), solid(3, 2), solid(2), solid(13)
STONE, ANDESITE, COBBLE, SLATE, PACKED, BLUE = solid(1), solid(1, 5), solid(4), solid(159, 9), solid(174), solid(159, 3)
ROCK = bands("height", (cell(7, 5, STONE, STONE, ANDESITE), 5), (cell(8, 4, SLATE, ANDESITE), 2), (cell(9, 5, ANDESITE, STONE), 4), (SLATE, 1), ending="cycle", follow=60, reach=20)
FIELD = bands("depth", (SNOW, 1), (DIRT, 2))
FLAGS = cell(12, 2, STONE, COBBLE, ANDESITE, GRAVEL)
THEMES = {
    "snow": theme_rules(ROCK, ROCK, bands("slope", (FIELD, 48), (bands("depth", (cell(3, 3, SNOW, ANDESITE, STONE), 1), (cell(5, 3, ANDESITE, STONE), 2)), 7), (ROCK, 35)), 3),
    "way": theme_rules(ROCK, ROCK, FLAGS, 1),
}


DRY = [{"kind": "height", "from": ICE + 1}]                                                  # a road stops at the ice


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, radius, *points, material=FLAGS):
    return {"id": name, "label": "path", "material": material, "outline": line(radius, *points, rough={"cell": 7, "share": .2, "seed": len(name)}), "masks": DRY}


AIR = {"kind": "blocks", "blocks": ["air"]}
ON = lambda *blocks: [AIR, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
ICICLE = {"kind": "blocks", "of": "carve"}
NOISE = lambda scale, start: {"kind": "noise", "scale": scale, "from": start}
OPEN = [{"kind": "blocks", "of": kind, "side": "above", "within": 16, "not": True} for kind in ("house", "station", "station-top")]   # nothing falls or grows under a roof
SHARE = lambda part: {"kind": "cell", "to": part}
FLAT = {"kind": "slope", "to": 26}
UNDER = {"kind": "blocks", "of": "tree", "parts": ["crown"], "side": "above", "within": 14}
LAKE = {"type": "rectangle", "min_x": -46, "max_x": 47, "min_z": -22, "max_z": 23}
WATCH = {"kind": "blocks", "of": "refuge", "side": "below", "not": True}
DEEP_AIR = {"kind": "blocks", "of": "carve", "not": True}                                   # no snow in the cave


# ---- floors: a border and an inlay, wherever nothing stands on the ground of a house
INNER = {"chalet": (3, 3), "chalet-long": (3, 5), "chalet-low": (2, 3), "shop": (4, 3)}
CHECKS = lambda one, two: {"kind": "checker", "size": 1, "even": one, "odd": two}


def floor(name, material, x0, z0, x1, z1, under=False):
    """The ground of a box, both corners included; with `under` also beneath what stands there, so no snow or grass shows under a table."""
    return {"id": f"floor-{name}", "material": material, "outline": {"type": "rectangle", "min_x": x0, "min_z": z0, "max_x": x1 + 1, "max_z": z1 + 1},
            "masks": [{"kind": "blocks", "of": "ground"}] + ([] if under else [{"kind": "blocks", "blocks": ["air", "ladder"], "side": "above"}])}


FLOORS = []
for name, style, x, z, turn, *_ in SEATS:
    if style in INNER:
        a, b = INNER[style][::-1] if turn in (90, 270) else INNER[style]
        FLOORS += [floor(f"{name}-border", solid(5, 5), x - a - 1, z - b - 1, x + a + 1, z + b + 1), floor(f"{name}-edge", solid(5, 5), x - a, z - b, x + a, z + b, True),
                   floor(name, solid(5, 1), x - a + 1, z - b + 1, x + a - 1, z + b - 1, True)]
FLOORS += [floor("church-border", solid(98), 26, 61, 42, 69), floor("church", CHECKS(solid(1, 6), solid(98)), 27, 63, 40, 67, True),
           floor("hotel-border", solid(5, 5), -9, 100, 9, 113), floor("hotel", CHECKS(solid(1, 6), solid(1, 4)), -7, 104, 7, 111, True)]
NO_TREAD = {"kind": "blocks", "blocks": ["air"], "side": "above", "not": True}                   # ice lies in the walls and the roof, never where a foot falls
ICE_ONLY = {"kind": "height", "from": ICE - 1, "to": ICE}
paint = [
    {"id": "meadow", "material": GRASS, "masks": [FLAT, NOISE(13, .52)]},                   # grass where the snow has melted
    *[{"id": f"thaw-{name}", "material": GRASS, "outline": oval(x, z, r, deep), "masks": [FLAT, NOISE(6, .36)]} for name, x, z, r, deep in (
        ("village", 14, 70, 22, 24), ("lodge", -2, 100, 26, 10), ("plateau", -27, 58, 12, 12), ("shore", 4, 34, 26, 9))],
    {"id": "scree", "material": cell(14, 2, GRAVEL, ANDESITE), "masks": [{"kind": "slope", "from": 12, "to": 36}, NOISE(9, .68)]},
    {"id": "ice", "material": bands("depth", (PACKED, 2)), "outline": LAKE, "masks": [ICE_ONLY]},
    {"id": "ice-deep", "material": BLUE, "outline": LAKE, "masks": [ICE_ONLY, {"kind": "voronoi", "seed": 8, "cellSize": 13, "to": 1}]},
    {"id": "ice-drift", "material": SNOW, "outline": LAKE, "masks": [ICE_ONLY, NOISE(9, .6)]},
    *[{"id": f"square-{name.lower()}", "material": {"kind": "checker", "size": 1, "even": STONE, "odd": ANDESITE} if ring else cell(16, 2, COBBLE, STONE, GRAVEL), "masks": [FLAT],
       "outline": oval(x + .5, z + .5, 4 if ring else 7, 4 if ring else 7)} for name, (x, z, _) in GOALS.items() for ring in (0, 1)],
    {"id": "piste", "material": solid(155), "outline": line(4, (LIFT + 10, 83), (-17, 78), (-23, 66), (-18, 54), (-17, 44)), "masks": [FLAT, {"kind": "stripes", "cellSize": 3, "to": .4}]},
    road("main-road", 2.2, (0, 17), (-2, 22), (-5, 30), (-3, 40), (3, 50), (2, 60), (-3, 70), (-7, 80), (-5, 90), (0, 98)),
    road("church-way", 1.8, (2, 60), (6, 64), (12, 65), (25, 65)), road("terrace-way", 1.8, (12, 65), (18, 58), (22, 50), (24, 42), (18, 35), (12, 28), (-3, 25)),
    road("upper-lane", 1.6, (12, 65), (12, 73), (9, 82), (2, 90), (-4, 91)), road("lift-way", 1.8, (-4, 28), (-9, 30), (-15, 30), (-20, 29), (-21, 31)),
    road("cliff-road", 1.6, (-19, 31), (-37, 31), (-39, 36), (-38, 45), (-34, 50), (-27, 57)), road("stair-road", 1.2, (2, 55), (-3, 56), (-9, 63), (-14, 69), (-20, 73), (-25, 75), (-26, 79)),
    road("plateau-way", 1.6, (-27, 57), (-33, 64), (-33, 72), (-25, 76)), road("lodge-road", 1.8, (-1, 98), (-3, 99), (-14, 95), (-24, 91), (-33, 91), (-33, 94)),
    {"id": "cave-ice", "material": cell(17, 3, PACKED, PACKED, BLUE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-cave", "side": "around", "within": 1}, NO_TREAD, {"kind": "height", "from": 11, "to": 23}]},
    {"id": "hall-ice", "material": cell(18, 3, PACKED, BLUE, PACKED), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-hall", "side": "around", "within": 1}, NO_TREAD, {"kind": "height", "from": 11, "to": 23}]},
    {"id": "cave-apron", "material": cell(19, 2, GRAVEL, GRAVEL, ANDESITE), "outline": {"type": "rectangle", "min_x": -36, "min_z": 40, "max_x": 4, "max_z": 62},
     "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-cave", "side": "around", "within": 2}, {"kind": "blocks", "blocks": ["air"], "side": "above"}, {"kind": "blocks", "of": "ground"}, {"kind": "height", "from": 12, "to": 17}]},     # the way out runs on without a seam
    {"id": "cave-floor", "material": cell(19, 2, GRAVEL, GRAVEL, ANDESITE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-cave", "side": "above"}]},
    {"id": "hall-floor", "material": cell(19, 2, GRAVEL, GRAVEL, ANDESITE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-hall", "side": "above"}]},
    {"id": "icicles", "material": PACKED, "masks": [AIR, ICICLE, {"kind": "blocks", "of": "ground", "side": "above"}, {"kind": "blocks", "of": "ground", "side": "below", "within": 4, "not": True}, SHARE(.09)]},
    {"id": "icicle-tips", "material": solid(95, 3), "masks": [AIR, ICICLE, {"kind": "blocks", "of": "icicles", "side": "above"}, {"kind": "blocks", "of": "ground", "side": "below", "within": 3, "not": True}, SHARE(.6)]},
    {"id": "needles", "material": cell(15, 2, PODZOL, PODZOL, COARSE), "masks": [UNDER, NOISE(6, .32), {"kind": "blocks", "of": "path", "not": True}, {"kind": "depth", "to": 1}]},
    {"id": "roots", "material": cell(15, 2, PODZOL, COARSE), "masks": [{"kind": "blocks", "of": "tree", "parts": ["foot", "trunk"], "side": "around", "within": 2}, {"kind": "depth", "to": 1}]},
    *FLOORS,
    *[{"id": f"cloth-{kind}", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": kind, "parts": ["cloth"]}]} for kind in ("house", "object")],
    {"id": "crown-snow", "material": solid(78, 1), "masks": [AIR, {"kind": "blocks", "of": "tree", "parts": ["crown"], "side": "below"}, NOISE(5, .5)]},
    {"id": "ferns", "material": solid(31, 2), "masks": [*ON("podzol", "coarse dirt"), *OPEN, SHARE(.3)]},
    {"id": "tufts", "material": solid(31, 1), "masks": [*ON("grass block"), *OPEN, SHARE(.3)]},
    {"id": "rime", "material": solid(78, 0), "masks": [*ON("grass block", "podzol"), *OPEN, NOISE(5, .62)]},
    {"id": "drift-2", "material": solid(78, 2), "masks": [*ON("snow block"), *OPEN, WATCH, DEEP_AIR, NOISE(8, .7)]},
    {"id": "drift-1", "material": solid(78, 0), "masks": [*ON("snow block"), *OPEN, WATCH, DEEP_AIR, NOISE(8, .56)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


HOUSES = [recipe(name, x, z, style, turn=turn, height={"at": course + 1}) for name, style, x, z, turn, course, _, _ in SEATS]
WORKS = [recipe("station", LIFT, 22), recipe("station-top", LIFT, 84), recipe("cable", LIFT, 0, height={"at": 1}), recipe("pylon", LIFT, 41, "pylon", height={"at": 21}), recipe("pylon-2", LIFT, 69, "pylon-low", height={"at": 28})]
LAKE_THINGS = [recipe("bridge", 0, 0, height={"at": SHORE}, mirrors=False), recipe("sledge-lake", 22, 5, "sledge", turn=90), recipe("fishing", 27, -5), recipe("fishing-2", 12, 9, "fishing"), recipe("snowman-lake", -29, 5, "snowman")]
GOODS = [recipe(f"goods-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate((
    ("wood", 37, 71, 0), ("wood", 27, 72, 0), ("rack", -24, 96, 90), ("rack", 17, 92, 0), ("sledge", 28, 59, 90),
    ("snowman", 20, 46, 0), ("snowman", 18, 110, 0), ("gate", -22, 67, 0), ("gate", -16, 50, 0), ("gate", -20, 47, 0)))] + [recipe("groomer", -40, 80, height={"at": SHELF + 1})]
LAMPS = [recipe(f"lamp-{n}", x, z, "lamp", turn=turn) for n, (x, z, turn) in enumerate(((4, 24, 0), (-9, 36, 0), (-5, 42, 90), (18, 51, 0), (-7, 70, 90), (-13, 83, 90), (1, 76, 0), (24, 70, 0), (17, 40, 90), (-16, 88, 0), (-22, 40, 0)))]
DEEP = [recipe(f"crystals-{n}", x, z, style, height={"at": y}, turn=90 * n) for n, (style, x, z, y) in enumerate((("crystals", -33, 50, 14), ("crystals-2", -20, 54, 14), ("crystals-2", -23, 48, 14)))]
TREES = showcase.trees()
KINDS = ("tall-spruce-1", "tall-spruce-3", "tall-spruce-5", "large-pine-1", "tiny-spruce-1", "tiny-spruce-3", "tiny-spruce-5")
styles = {**made.ALL, **{name: TREES[name]["style"] for name in KINDS}, "rock": {"kind": "boulder", "form": "round", "rough": {"share": .4}, "size": 2.6, "rock": cell(51, 3, STONE, ANDESITE, SLATE)}}
SMALL = ("tiny-spruce-1", "tiny-spruce-3", "tiny-spruce-5")


def woods():
    """Spruces on both flanks and behind the hotel: tall ones first, small ones in what they leave."""
    held, rows, seats = [(-36, 81, 8), (-38, 68, 4), (-38, 35, 4), (-38, 42, 4), (-37, 48, 4)], [], [(x, z, 3) for _, _, x, z, *_ in SEATS]
    for tall, tries in ((True, 700), (False, 1500)):
        for n in range(tries):
            x, z = round(-53 + 106 * (n * .7548776662 % 1)), round(17 + 115 * (n * .5698402910 % 1))
            flank = abs(x) > 41 or z > 119 or (z > 86 and abs(x) > 20) or (not tall and (abs(x) > 36))
            wide = 7 if tall else 3.2
            clear = all(math.hypot(x - a, z - b) > wide + c for a, b, c in held) and all(abs(x - a) > wide + 9 or abs(z - b) > wide + 9 for a, b, _ in seats)
            if flank and clear and all(inside(x + a, z + b) for a in (-4, 4) for b in (-4, 4)) and math.hypot(x, z - 106) > 19 + wide and not (abs(x - LIFT) < 9 and 66 < z < 94):
                held.append((x, z, wide))
                rows.append((x, z, KINDS[len(rows) % 4] if tall else SMALL[len(rows) % 3]))
    return rows


MOVED = {0: (0, -3), 2: (2, 0), 4: (0, 4), 5: (0, 2), 6: (0, -2), 7: (3, 0), 9: (0, 1), 10: (2, 0), 11: (-4, 0), 13: (0, 1), 14: (0, -6), 15: (0, 1), 16: (4, 0), 18: (0, 0), 19: (3, 0), 20: (-5, 0)}                                                  # out of the rock their trunks stood in


def turned(trees):
    """Each tree with a turn other than that of the nearest one of its kind."""
    done = []
    for name, x, z, kind in trees:
        near = sorted((math.dist((x, z), other[1:3]), other[4]) for other in done if other[3] == kind)
        done.append((name, x, z, kind, next(turn for turn in (0, 90, 180, 270) if turn not in [turn for _, turn in near[:3]])))
    return done


FOREST = [recipe(name, x, z, kind, turn=turn) for name, x, z, kind, turn in turned([(f"tree-{n}", x + MOVED.get(n, (0, 0))[0], z + MOVED.get(n, (0, 0))[1], kind) for n, (x, z, kind) in enumerate(woods()) if n not in (8, 12, 19, 21, 22, 23, 24)])]
ROCKS = [{"id": f"rock-{n}", "kind": "boulder", "recipe": "rock", "x": x, "z": z, "turn": 90 * (n % 4)} for n, (x, z) in enumerate(((-37, 6), (35, 10), (13, -4), (-22, 8), (6, 33), (9, 50)))]
props = [*WORKS, *HOUSES, recipe("hotel", 0, 108, **{"for": "spawn-red"}), *LAKE_THINGS, *GOODS, *LAMPS, *DEEP, *FOREST, *ROCKS, {"id": "refuge", "kind": "object", "recipe": "refuge", "for": "observer"},
         {"id": "marker", "kind": "object", "recipe": "snowflake", "for": "goal marker", "paint": "team"}, {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "team"}]
CLOSE = [thing["id"] for thing in (*HOUSES, *GOODS, *LAMPS, *WORKS, *LAKE_THINGS[1:], *DEEP)]
placement = [{"id": "piece back from house", "for": CLOSE, "masks": []}, {"id": "piece off object", "for": CLOSE, "masks": []},
             {"id": "piece back from road", "for": CLOSE, "masks": [{"kind": "blocks", "of": "path", "side": "across", "within": 0, "not": True}]},
             {"id": "piece held", "for": ["refuge"], "masks": []}, {"id": "observer floor level", "for": ["observer"], "masks": []},   # the island hangs in the air
             {"id": "piece off goal marker", "for": [piece["id"] for piece in DEEP], "masks": []}]


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "x": .5, "z": 108.5, "turn": 180, "protection": [{"points": [[-12, 94], [13, 94], [13, 115], [-12, 115]]}],
                "house": {"wings": [{"corners": [[-12, 100], [12, 113]]}], "style": None}, "doors": [{"edge": "north"}], "iron": [{"minX": 6, "minZ": 94, "renew": True}]}],
    "destroyables": [{"owner": "red", "name": f"{name} Monument", "recipe": "shrine", "materials": "obsidian", "x": x, "z": z, "height": {"over": 2}} for name, (x, z, y) in GOALS.items()],
    "observer": {"x": 76, "z": 0, "height": {"at": 44}, "turn": 90, "head": made.CLAUDE, "signHolders": [{"x": 72, "z": -2, "turn": 90}, {"x": 72, "z": 3, "turn": 90}]},
    "meta": {"name": "Last Chair"},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "snow", "biome": {"kind": "solid", "id": 5}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"team": [{"id": "team colour", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
