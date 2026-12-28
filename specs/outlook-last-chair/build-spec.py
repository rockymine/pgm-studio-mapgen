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
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
import made  # noqa: E402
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
SEATS = [("lake-1", "chalet-long", 27, 27, 0, 12, 5, 8), ("lake-2", "shop", -13, 21, 90, 12, 7, 5), ("lake-3", "chalet-low", 38, 33, 270, 13, 6, 4),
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


CLIMBS = [climb("cliff-way", 2, (-19, 31, 13), (-37, 31, 14), (-39, 36, 18), (-38, 45, 23), (-34, 50, PLATEAU)),
          climb("stair-way", 2.6, (-3, 56, 18), (-9, 63, 21), (-14, 69, 25), (-20, 73, 29), (-25, 75, SHELF - 1)),
          climb("lodge-way", 2, (-3, 99, LODGE), (-14, 95, 29), (-24, 91, SHELF), (-32, 91, SHELF + 1))]
shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "snow", "vertices": [list(at) for at in COAST],
           "points": [[round(x + .5, 1), round(z + .5, 1), round(y + 1, 2)] for x, z, y in [*knots(), *past_the_coast()]]},
          disc("church-square", *GOALS["Church"], 9, 8), disc("summit-square", *GOALS["Summit"], 8, 8), disc("lodge-yard", 0, 105, LODGE, 17, 13),
          {"id": "groomer-stand", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 2, "floor": 0, "height": SHELF + 1, "theme": "snow", "min_x": -41, "max_x": LIFT - 5, "min_z": 77, "max_z": 90},
          {"id": "station-floor", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": 14, "theme": "snow", "min_x": LIFT - 6, "max_x": LIFT + 7, "min_z": 15, "max_z": 29},
          {"id": "top-floor", "type": "rectangle", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "height": SHELF + 1, "theme": "snow", "min_x": LIFT - 6, "max_x": LIFT + 7, "min_z": 78, "max_z": 91},
          *(yard(*seat) for seat in SEATS), *CLIMBS]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "side", "name": "One side", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def oval(x, z, r, deep, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep, "turn": turn, **rest}


PEAKS = [("back-west", -36, 126, 20, 14, 15), ("back-east", 30, 126, 20, 13, 18), ("back-middle", -4, 134, 14, 8, 9), ("west", -52, 58, 9, 20, 10), ("west-far", -53, 96, 10, 14, 12), ("east", 52, 52, 9, 16, 9),
         ("east-far", 53, 88, 10, 16, 12), ("west-low", -51, 14, 8, 12, 6), ("east-low", 51, 16, 8, 12, 6)]
CAVE = [(-29, 29, 13), (-29, 38, 13), (-25, 45, 14), (-17, 47, 14), (-6, 45, 16)]
modifiers = [*[{"id": f"peak-{name}", "op": "mound", "rise": rise, "power": 1.4, "mask": {"areas": [oval(x, z, r, deep)]}} for name, x, z, r, deep, rise in PEAKS],
             {"id": "crags", "op": "noise", "seed": 77, "sizes": [{"cell": 9, "octaves": 3, "rise": 5}], "mask": {"areas": [oval(x, z, r, deep) for _, x, z, r, deep, _ in PEAKS]}},
             {"id": "ice-cave", "op": "tunnel", "brush": "boulder", "cover": 2, "dress": False, "seed": 4, "mouth": 3, "mask": {"areas": [
                 {"type": "polyline", "radius": 2.8, "rough": {"cell": 10, "share": .2, "seed": 4}, "vertices": [list(at) for at in CAVE]}]}},
             {"id": "ice-hall", "op": "chamber", "floor": 14, "height": 7, "cover": 3, "dress": False, "mask": {"areas": [oval(-25, 47, 8, 6, rough={"cell": 5, "share": .15, "seed": 3})]}}]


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
OFF = {"enabled": False}
FLAGS = cell(12, 2, STONE, COBBLE, ANDESITE, GRAVEL)
THEMES = {
    "snow": {"surface": {"material": bands("slope", (FIELD, 48), (cell(3, 3, SNOW, ANDESITE, STONE), 7), (ROCK, 35)), "depth": 3}, "wall": ROCK, "fill": ROCK, "rim": OFF},
    "way": {"surface": {"material": FLAGS, "depth": 1}, "wall": ROCK, "fill": ROCK, "rim": OFF},
}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, radius, *points, material=FLAGS):
    return {"id": name, "label": "path", "material": material, "outline": line(radius, *points, rough={"cell": 7, "share": .2, "seed": len(name)})}


AIR = {"kind": "blocks", "blocks": ["air"]}
ON = lambda *blocks: [AIR, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
NOISE = lambda scale, start: {"kind": "noise", "scale": scale, "from": start}
SHARE = lambda part: {"kind": "cell", "to": part}
FLAT = {"kind": "slope", "to": 26}
UNDER = {"kind": "blocks", "of": "tree", "parts": ["crown"], "side": "above", "within": 14}
LAKE = {"type": "rectangle", "min_x": -46, "max_x": 47, "min_z": -22, "max_z": 23}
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
    road("main-road", 2.2, (0, 0), (0, 17), (-2, 22), (-5, 30), (-3, 40), (3, 50), (2, 60), (-3, 70), (-7, 80), (-5, 90), (0, 98)),
    road("church-way", 1.8, (2, 60), (6, 64), (12, 65)), road("terrace-way", 1.8, (12, 65), (18, 58), (22, 50), (24, 42), (20, 34), (12, 28), (-3, 25)),
    road("church-walk", 2, (12, 65), (20, 65)), road("upper-lane", 1.6, (12, 65), (12, 73), (9, 82), (2, 90), (-4, 91)), road("lift-way", 1.8, (-4, 29), (-12, 30), (-20, 31)),
    road("cliff-road", 1.6, (-19, 31), (-37, 31), (-39, 36), (-38, 45), (-34, 50), (-27, 57)), road("stair-road", 1.2, (2, 55), (-3, 56), (-9, 63), (-14, 69), (-20, 73), (-25, 75), (-26, 79)),
    road("plateau-way", 1.6, (-27, 57), (-33, 64), (-33, 72), (-25, 76)), road("lodge-road", 1.8, (-1, 98), (-3, 99), (-14, 95), (-24, 91), (-33, 90)),
    {"id": "cave-ice", "material": cell(17, 3, PACKED, PACKED, BLUE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-cave", "side": "around", "within": 1}, {"kind": "height", "from": 11, "to": 23}]},
    {"id": "hall-ice", "material": cell(18, 3, PACKED, BLUE, PACKED), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-hall", "side": "around", "within": 1}, {"kind": "height", "from": 11, "to": 23}]},
    {"id": "cave-floor", "material": cell(19, 2, SNOW, GRAVEL, ANDESITE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-cave", "side": "above"}]},
    {"id": "hall-floor", "material": cell(19, 2, SNOW, GRAVEL, ANDESITE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "ice-hall", "side": "above"}]},
    {"id": "needles", "material": cell(15, 2, PODZOL, PODZOL, COARSE), "masks": [UNDER, NOISE(6, .32), {"kind": "blocks", "of": "path", "not": True}]},
    *[{"id": f"cloth-{name}", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]}
      for name in ("hotel", "cable", "station", "station-top", "lake-1", "lake-2", "terrace-1", "terrace-2", "hut", *(f"goods-{n}" for n in (10, 11, 12)))],
    {"id": "crown-snow", "material": solid(78, 1), "masks": [AIR, {"kind": "blocks", "of": "tree", "parts": ["crown"], "side": "below"}, NOISE(5, .5)]},
    # half the snow has slid off the roofs
    *[{"id": f"bare-{name}", "material": solid(5, 5), "masks": [{"kind": "blocks", "of": name, "parts": ["roof"]}, NOISE(6, .55)]} for name in ("hotel", "church", "station", "station-top", "lake-1", "lake-2", "lake-3", "terrace-1", "terrace-2", "terrace-3", "hut")],
    {"id": "ferns", "material": solid(31, 2), "masks": [*ON("podzol", "coarse dirt"), SHARE(.3)]},
    {"id": "tufts", "material": solid(31, 1), "masks": [*ON("grass block"), SHARE(.3)]},
    {"id": "rime", "material": solid(78, 0), "masks": [*ON("grass block", "podzol"), NOISE(5, .62)]},
    {"id": "drift-2", "material": solid(78, 2), "masks": [*ON("snow block"), NOISE(8, .7)]},
    {"id": "drift-1", "material": solid(78, 0), "masks": [*ON("snow block"), NOISE(8, .56)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


HOUSES = [recipe(name, x, z, style, turn=turn, height={"at": course + 1}) for name, style, x, z, turn, course, _, _ in SEATS]
WORKS = [recipe("station", LIFT, 22), recipe("station-top", LIFT, 84), recipe("cable", LIFT, 0, height={"at": 1}), recipe("pylon", LIFT, 41, "pylon", height={"at": 26}), recipe("pylon-2", LIFT, 69, "pylon-low", height={"at": 28})]
LAKE_THINGS = [recipe("bridge", 0, 0, height={"at": SHORE}, mirrors=False), recipe("sledge-lake", 22, 5, "sledge", turn=90), recipe("fishing", 27, -5), recipe("fishing-2", 12, 9, "fishing"), recipe("snowman-lake", -29, 5, "snowman")]
GOODS = [recipe(f"goods-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate((
    ("wood", 33, 41, 0), ("wood", 27, 72, 0), ("rack", -13, 34, 0), ("rack", 20, 91, 0), ("rack", 18, 97, 0), ("sledge", 12, 36, 0), ("sledge", 8, 41, 90),
    ("snowman", 20, 45, 0), ("snowman", 19, 111, 0), ("snowman", 24, 74, 0), ("gate", -21, 68, 0), ("gate", -16, 51, 0), ("gate", -20, 45, 0), ("wood", 41, 63, 90)))] + [recipe("groomer", -39, 80, height={"at": SHELF + 1})]
LAMPS = [recipe(f"lamp-{n}", x, z, "lamp", turn=turn) for n, (x, z, turn) in enumerate(((4, 24, 0), (-9, 36, 0), (-5, 47, 90), (24, 58, 0), (-7, 70, 90), (-13, 83, 90), (1, 76, 0), (24, 72, 0), (17, 40, 90), (13, 87, 0), (-16, 88, 0), (-22, 40, 0)))]
DEEP = [recipe(f"crystals-{n}", x, z, style, height={"at": y}, turn=90 * n) for n, (style, x, z, y) in enumerate((("crystals", -31, 41, 14), ("crystals-2", -20, 44, 14), ("crystals-2", -29, 46, 14)))]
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


FOREST = [recipe(f"tree-{n}", x, z, kind, turn=90 * (n % 4)) for n, (x, z, kind) in enumerate(woods()) if n not in (8, 21, 23)]
ROCKS = [{"id": f"rock-{n}", "kind": "boulder", "style": "rock", "x": x, "z": z, "turn": 90 * (n % 4)} for n, (x, z) in enumerate(((-37, 6), (35, 10), (13, -4), (-22, 8), (6, 33), (9, 50)))]
props = [*WORKS, *HOUSES, recipe("hotel", 0, 108, room="spawn-red"), *LAKE_THINGS, *GOODS, *LAMPS, *DEEP, *FOREST, *ROCKS, recipe("refuge", 80, 0, height={"at": 44}, mirrors=False)]
CLOSE = [thing["id"] for thing in (*HOUSES, *GOODS, *LAMPS, *WORKS, *LAKE_THINGS[1:], *DEEP)]
placement = [{"id": "prop back from house", "for": CLOSE, "masks": []}, {"id": "prop off object", "for": CLOSE, "masks": []},
             {"id": "prop back from road", "for": CLOSE, "masks": [{"kind": "blocks", "of": "path", "side": "across", "within": 0, "not": True}]}]


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": .5, "y": LODGE + 1, "z": 108.5}, "yaw": 180, "protection": [{"points": [[-14, 92], [15, 92], [15, 116], [-14, 116]]}],
                "house": {"wings": [{"corners": [[-12, 100], [12, 113]]}], "style": None}, "doors": [{"edge": "north"}], "iron": [{"x": 7.5, "y": LODGE + 1, "z": 95.5}]}],
    "destroyables": [{"owner": "red", "name": f"{name} Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": x, "y": y + 1, "z": z}, "height": {"over": 3}} for name, (x, z, y) in GOALS.items()],
    "observer": {"point": {"x": 76, "y": 44, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 76, "y": 45, "z": -3}, "facing": "south"}, {"point": {"x": 76, "y": 45, "z": 3}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "snow", "biome": {"kind": "solid", "id": 5}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
