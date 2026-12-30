#!/usr/bin/env python3
"""Overburden: destroy the monument between a quarry and the stone circle its stones are cut for, half turned about 0, 0.

Red holds the south. In the west a round pit goes 12 blocks down, a haul road winds once round its wall, and one monument stands on its floor.
In the east a low mound carries a circle of standing stones round the other. An adit runs from the front into the pit, a gallery from the pit
under the road to the foot of the mound. In the middle lies an old working that has filled with water.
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

LEVEL, FRONT, FLOOR, MIDDLE, KNOLL, RIDGE = 20, 15, 8, 14, 23, 28                           # top courses
PIT, CIRCLE = (-26, 64), (29, 62)                                                         # the two monuments
START = .2                                                                               # the angle at which the haul road leaves the rim
CEILING = 44


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def warp(angle):
    """How far the pit reaches at an angle, as a share of its mean."""
    return 1 + .07 * math.sin(2 * angle + 1) + .04 * math.sin(3 * angle + 2)


def road_at(angle):
    """The course of the haul road at an angle: once round, from the rim to the floor."""
    return LEVEL - (LEVEL - FLOOR) * min(1, ((START - angle) / math.tau % 1) / .92)


def pit(reach, angle):
    road = road_at(angle)
    return between(reach, [(10.4, FLOOR), (11.6, road), (17.4, road), (18.6, LEVEL)])


def open_ground(x, z):
    away = math.dist((x, z), CIRCLE)
    level = between(z, [(26, FRONT), (44, LEVEL), (110, LEVEL), (118, RIDGE), (130, RIDGE + 1)])
    return max(level, between(away, [(16, KNOLL), (24, LEVEL)])) if away < 24 else level


COAST = [(-38, 21), (-20, 19), (0, 21), (20, 19), (38, 21), (48, 32), (49, 46), (55, 60), (52, 76), (56, 92), (47, 104), (34, 114), (16, 119), (-6, 120), (-26, 117), (-42, 109), (-52, 98), (-51, 82),
         (-55, 64), (-50, 46), (-48, 32)]
ISLAND = [(-20, -6), (-8, -8), (10, -8), (22, -5), (20, 6), (8, 8), (-10, 8), (-22, 5)]


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def knots():
    turns = [START + math.tau * k / 44 for k in range(44)]
    for angle in (*turns, START + .03):
        for reach in (5, 10.4, 11.6, 14.5, 17.4, 18.6):
            wide = reach * warp(angle)
            yield PIT[0] + wide * math.cos(angle), PIT[1] + wide * math.sin(angle), pit(reach, angle)
    yield *PIT, FLOOR
    for reach in (0, 8, 16, 20, 24):
        for k in range(20 if reach else 1):
            x, z = CIRCLE[0] + reach * math.cos(math.tau * k / 20), CIRCLE[1] + reach * math.sin(math.tau * k / 20)
            if inside(x, z):
                yield x, z, open_ground(x, z)
    for x in range(-55, 56, 5):
        for z in (*range(21, 110, 5), 110, 114, 118, 120):
            angle = math.atan2(z - PIT[1], x - PIT[0])
            if inside(x, z) and math.dist((x, z), PIT) > 20 * warp(angle) and math.dist((x, z), CIRCLE) > 25:
                yield x, z, open_ground(x, z)


def past_the_coast(every=5, out=3):
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        steps = max(1, round(math.dist((ax, az), (bx, bz)) / every))
        for step in range(steps):
            x, z = ax + (bx - ax) * step / steps, az + (bz - az) * step / steps
            away = math.hypot(x, z - 72)
            yield x + out * x / away, z + out * (z - 72) / away, open_ground(x, z)


def island():
    """The middle: level, with a pool four deep in its heart."""
    rings = ((0, 0, MIDDLE - 3), (3.6, 1.8, MIDDLE - 3), (5.6, 3.6, MIDDLE), (8, 5.4, MIDDLE))
    pool = [[round(a * math.cos(math.tau * k / 16), 2), round(b * math.sin(math.tau * k / 16), 2), y + 1] for a, b, y in rings for k in range(16 if a else 1)]
    return pool + [[round(x * share, 2), round(z * share, 2), MIDDLE + 1] for x, z in ISLAND for share in (1, 1.2)]


shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "moor", "vertices": [list(at) for at in COAST],
           "points": [[round(x, 2), round(z, 2), round(y + 1, 2)] for x, z, y in (*knots(), *past_the_coast())]},
          {"id": "island", "type": "polygon", "operation": "add", "floor": 0, "theme": "moor", "vertices": [list(at) for at in ISLAND], "points": island()}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def oval(x, z, r, deep, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep, "turn": turn, **rest}


def way(radius, *points, seed=1):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .2, "seed": seed}, "vertices": [list(at) for at in points]}


modifiers = [
    {"id": "tussocks", "op": "noise", "seed": 9, "sizes": [{"cell": 12, "octaves": 2, "rise": 3}], "mask": {"areas": [oval(0, 119, 40, 6), oval(-48, 98, 7, 14), oval(52, 88, 6, 14)]}},
    {"id": "adit", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 4, "mouth": 3, "mask": {"areas": [way(2.1, (-30, 30, 16), (-31, 39, 11), (-29, 46, 9), (-27, 54, 8), (-26, 61, 8))]}},
    {"id": "gallery", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 5, "mouth": 3, "mask": {"areas": [way(2.2, (-17, 68, 8), (-8, 71, 9), (2, 66, 10), (6, 54, 12), (9, 45, 15), (11, 38, 18), seed=2)]}},
    {"id": "winding-shaft", "op": "shaft", "floor": 10, "ladder": True, "mask": {"areas": [{"type": "rectangle", "min_x": 2, "max_x": 5, "min_z": 67, "max_z": 70}]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


STONE, ANDESITE, DIORITE, GRASS, DIRT, COARSE = solid(1), solid(1, 5), solid(1, 3), solid(2), solid(3), solid(3, 1)
GRAVEL, COBBLE, CLAY, BROWN = solid(13), solid(4), solid(172), solid(159, 12)
# from the top: the brown earth that has to come off, then the good stone in beds
STRATA = bands("height", (STONE, 9), (DIORITE, 2), (ANDESITE, 2), (DIORITE, 1), (STONE, 2), (DIORITE, 1), (cell(6, 4, BROWN, COARSE), 40))
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
THEMES = {"moor": theme_rules(STRATA, STRATA, bands("slope", (TURF, 38), (STRATA, 52)), 3)}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, radius, *points, material=None):
    return {"id": name, "label": "path", "material": material or TRACK, "outline": line(radius, *points, rough={"cell": 7, "share": .2, "seed": len(name)})}


def round_pit(reach, count=40):
    turns = [math.tau * k / count for k in range(count)]
    return {"type": "polygon", "vertices": [[PIT[0] + reach * warp(a) * math.cos(a), PIT[1] + reach * warp(a) * math.sin(a)] for a in turns]}


TRACK = cell(21, 3, COARSE, COARSE, GRAVEL)
AIR = {"kind": "blocks", "blocks": ["air"]}
ON = lambda *blocks: [AIR, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}
SHARE = lambda part: {"kind": "cell", "to": part}
FLAT = {"kind": "slope", "to": 34}
cx, cz = CIRCLE[0] + .5, CIRCLE[1] + .5
paint = [
    # the pit: bare rock everywhere, gravel where carts go, a dressed floor round the monument
    {"id": "pit-rock", "material": STRATA, "outline": round_pit(19), "masks": [{"kind": "depth", "to": 4}, {"kind": "height", "to": LEVEL - 1}]},
    {"id": "pit-road", "material": cell(5, 3, COARSE, COARSE, GRAVEL), "outline": round_pit(17.6), "masks": [{"kind": "slope", "to": 36}]},
    {"id": "pit-floor", "material": cell(8, 4, STONE, ANDESITE), "outline": round_pit(10.2)},
    {"id": "pit-ring", "material": COBBLE, "outline": oval(PIT[0] + .5, PIT[1] + .5, 6.6, 6.6)},
    {"id": "pit-stage", "material": {"kind": "checker", "size": 1, "even": STONE, "odd": ANDESITE}, "outline": oval(PIT[0] + .5, PIT[1] + .5, 5.6, 5.6)},
    # the circle: a ring of gravel the stones stand in, worn turf inside, a round of cobble in the middle
    {"id": "ring", "material": GRAVEL, "outline": oval(cx, cz, 15.6, 15.6)}, {"id": "ring-turf", "material": TURF, "outline": oval(cx, cz, 11.6, 11.6), "masks": [{"kind": "depth", "to": 2}]},
    {"id": "ring-inner", "material": COBBLE, "outline": oval(cx, cz, 4.6, 4.6)}, {"id": "ring-heart", "material": ANDESITE, "outline": oval(cx, cz, 3.4, 3.4)},
    road("down", 1.9, (0, 95), (-3, 86), (-4, 76), (-9, 63)), road("over", 1.9, (-3, 86), (8, 80), (18, 74), (22, 70)), road("front-east", 1.8, (29, 46), (26, 38), (20, 28), (17, 21)),
    road("hub", 1.7, (-5, 77), (-4, 60), (-4, 46), (-8, 34), (-12, 21)), road("works", 1.6, (-5, 88), (-14, 87), (-28, 87)), road("homes", 1.5, (-3, 90), (18, 91), (30, 89)),
    *[{"id": f"{name}-floor", "material": cell(9, 3, STONE, GRAVEL), "masks": [{"kind": "blocks", "blocks": ["air"], "of": name, "side": "above"}]} for name in ("adit", "gallery", "winding-shaft")],
    {"id": "island-shore", "material": GRAVEL, "outline": oval(0, 0, 7.5, 5.2), "masks": [{"kind": "depth", "to": 2}, NOISE(3, .35)]},
    *[{"id": f"{name}-walls", "material": STRATA, "masks": [{"kind": "blocks", "of": name, "side": "beside"}]} for name in ("adit", "gallery")],
    {"id": "shore", "material": GRAVEL, "masks": [{"kind": "blocks", "blocks": ["water"], "side": "around", "within": 1}, {"kind": "height", "to": MIDDLE}]},
    {"id": "cloth-lodge", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": "lodge", "parts": ["cloth"]}]},
    {"id": "tall-grass", "material": solid(31, 1), "masks": [*ON("grass block"), NOISE(6, .35, 2), SHARE(.4)]},
    {"id": "fern", "material": solid(31, 2), "masks": [*ON("grass block"), NOISE(8, .62, 5), SHARE(.4)]},
    {"id": "heather", "material": {"kind": "cell", "seed": 3, "cellSize": 1, "jitter": 0, "palette": [solid(38, 2), solid(38, 2), solid(38, 7)]}, "masks": [*ON("grass block"), NOISE(9, .6, 11), SHARE(.55)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


styles = {**made.ALL, "rock": {"kind": "boulder", "form": "round", "rough": {"share": .25}, "size": 2.4, "rock": cell(51, 3, STONE, ANDESITE)},
          "stone": {"kind": "boulder", "form": "round", "rough": {"share": .25}, "size": 1.7, "rock": cell(52, 3, STONE, ANDESITE)}}
AT = {"at": LEVEL + 1}
# a circle of twelve: four gates of three stones and eight single ones between them
RING = [recipe(f"gate-{n}", CIRCLE[0] + x, CIRCLE[1] + z, "trilithon", turn=turn, height={"at": KNOLL + 1}) for n, (x, z, turn) in enumerate(((0, -13, 0), (13, 0, 90), (0, 13, 0), (-13, 0, 90)))]
RING += [recipe(f"single-{n}", CIRCLE[0] + round(13.6 * math.cos(math.tau * k / 12)), CIRCLE[1] + round(13.6 * math.sin(math.tau * k / 12)), ("menhir", "menhir-tall", "menhir")[n % 3], turn=90 if k in (1, 5, 7, 11) else 0, height={"at": KNOLL + 1})
         for n, k in enumerate((1, 2, 4, 5, 7, 8, 10, 11))]
# rows of stones on the front, as cover on the way in
ROWS = row("row", ("menhir", "menhir-low", "menhir-tall"), ((-40, 28), (-20, 28), (-4, 28), (4, 25), (28, 27), (39, 36), (-41, 40), (-18, 38), (2, 38), (17, 37), (-14, 44)))
WORKS = [recipe("derrick", -27, 86, turn=270, height=AT), recipe("headframe", 3, 68, height=AT), recipe("shed", -22, 95, height=AT), recipe("tram", -45, 89, height=AT), recipe("powder-house", -43, 98, height=AT),
         recipe("haul", 13, 85, height=AT), recipe("raising", 30, 33, turn=0), *row("blocks", ("cut-blocks", "cut-blocks-high"), ((-41, 94), (-14, 82), (-40, 45), (-50, 74, 90)), height=AT), recipe("portal-adit", -31, 40, "portal", height={"at": 11}), recipe("portal-gallery", 9, 44, "portal", height={"at": 16}), *row("powder", "powder", ((-12, 83), (-33, 93)), height=AT)]
HOMES = [recipe("lodge", 0, 102, room="spawn-red"), recipe("croft-0", 24, 98, "croft", height=AT), recipe("croft-1", 37, 93, "croft", turn=90, height=AT), recipe("croft-2", -34, 103, "croft", turn=0, height=AT)]
LAMPS = row("lamp", "lamp", ((-8, 80), (7, 74), (30, 92), (-7, 58), (-23, 44), (18, 82), (-28, 90)))
TREES = row("thorn", ("thorn", "thorn-tall"), ((-14, 110), (20, 113), (33, 106), (45, 101), (-44, 105), (49, 82), (-22, 109, 90)))
BUSHES = row("gorse", ("gorse", "gorse-wide", "gorse-low"), ((-46, 36), (-12, 30), (10, 21), (36, 24), (44, 44), (20, 105), (31, 102), (-15, 102), (-49, 84), (12, 44), (-26, 40), (46, 88), (28, 111), (-16, 114), (-34, 22), (21, 92), (47, 77), (-10, 50)))
ROCKS = [{"id": f"rock-{n}", "kind": "boulder", "recipe": style, "x": x, "z": z, "turn": 90 * (n % 4)} for n, (style, x, z) in enumerate((("rock", -48, 52), ("stone", 34, 40), ("stone", -24, 22), ("stone", 44, 84), ("stone", 8, 48), ("stone", -24, 104)))]
ISLE = [recipe("dolmen", 13, -1)]
POND = oval(0, 0, 7, 5)
props = [*HOMES, *WORKS, *RING, *ROWS, *ISLE, *LAMPS, *ROCKS, *TREES, *BUSHES, {"kind": "fluid", "id": "pond", "shape": "basin", "level": MIDDLE, "fluid": "water", "outline": POND}, recipe("capstone", 74, 0, height={"at": 42}, mirrors=False)]
CLOSE = [thing["id"] for thing in (*HOMES, *WORKS, *RING, *ROWS, *ISLE, *LAMPS, *BUSHES) if thing["id"] != "lodge"]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road")]


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": .5, "y": LEVEL + 1, "z": 102.5}, "yaw": 180, "protection": [{"points": [[-10, 93], [16, 93], [16, 110], [-10, 110]]}],
                "house": {"wings": [{"corners": [[-7, 97], [7, 107]]}], "style": None}, "doors": [{"edge": "north"}], "iron": [{"x": 12.5, "y": LEVEL + 1, "z": 102.5}]}],
    "destroyables": [{"owner": "red", "name": f"{name} Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": x, "y": y + 1, "z": z}, "height": {"over": 2}}
                     for name, (x, z), y in (("Quarry", PIT, FLOOR), ("Circle", CIRCLE, KNOLL))],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-38, -21], [38, -21], [38, 21], [-38, 21]]}]},
    "observer": {"point": {"x": 74, "y": 43, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 70, "y": 44, "z": -2}, "facing": "south"}, {"point": {"x": 70, "y": 44, "z": 2}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "moor", "biome": {"kind": "solid", "id": 1}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
