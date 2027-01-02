#!/usr/bin/env python3
"""Jadewater: destroy the monument between two farming valleys, half turned about 0, 0.

A flooded karst basin parts the sides: shallow water with limestone towers in it, a beach under each side's cliff, and over the
cliff the rice terraces, a bamboo hill with a pagoda, and the temple where a team starts. `land.py` states the heights,
`made.py` what stands on them.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "../../tools/write")]

import land
import made
from paint_rules import theme_rules
from spec_helpers import bands, cell, kinds, line, oval, piece, road, solid
from tree_families import family

CLAUDE = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec"
STEP = int(os.environ.get("STEP", 9))            # how far the build goes: 1 ground, 2 paint, 3 rock, 4 and up every piece

AIR, WATER, GRASS, DIRT, COARSE = solid(0), solid(9), solid(2), solid(3), solid(3, 1)
STONE, ANDESITE, COBBLE, GRAVEL, SAND, CLAY = solid(1), solid(1, 5), solid(4), solid(13), solid(12), solid(82)

ground = land.heights()
shapes = [{"id": name, "type": "polygon", "operation": "add", "floor": 0, "height": level, "vertices": [list(at) for at in ring]}
          for name, level, ring in land.contours(ground)]

# ── the cave ──────────────────────────────────────────────────────────────────────────────────────────────
# From the beach under the west monument to a hall with a lake, on through a narrow passage under the east monument, and up
# through the pagoda's hill to a mouth beside the temple.

FLOOR = 3
HALL, ROOM = (-29, 52), land.GOALS[1]


def way(radius, seed, *points):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .15, "seed": seed},
            "vertices": [[x + .5, z + .5, y] for x, z, y in points]}


def tunnel(name, cover, mouth, outline):
    return {"id": name, "op": "tunnel", "brush": "boulder", "cover": cover, "mouth": mouth, "seed": 4, "mask": {"areas": [outline]}}


HALL_SHAPE, ROOM_SHAPE = oval(*HALL, 12, 8, rough={"cell": 6, "share": .15, "seed": 3}), oval(*ROOM, 6, 5, rough={"cell": 5, "share": .15, "seed": 5})
modifiers = [tunnel("cave-beach", 3, 0, way(1.5, 2, (-28, 30, 4.4), (-28, 34, 4), (-27, 40, FLOOR), (-28, 47, FLOOR))),
             {"id": "cave-hall", "op": "chamber", "floor": FLOOR, "height": 6, "cover": 4, "mask": {"areas": [HALL_SHAPE]}},
             tunnel("cave-passage", 3, 0, way(1.7, 6, (-20, 53, FLOOR), (-9, 58, 4), (5, 60, 4), (18, 57, FLOOR), (26, 55, FLOOR))),
             {"id": "cave-room", "op": "chamber", "floor": FLOOR, "height": 5, "cover": 4, "mask": {"areas": [ROOM_SHAPE]}},
             tunnel("cave-hill", 1, 0, way(1.9, 8, (30, 57, FLOOR), (35, 64, 7), (34, 72, 10.5), (29, 79, 14), (22, 79, 17), (14, 78, 18)))]

# ── paint ─────────────────────────────────────────────────────────────────────────────────────────────────

ROCK = cell(5, 4, STONE, STONE, ANDESITE, STONE, rise=3)
THEMES = {"valley": theme_rules(ROCK, ROCK, GRASS, 1)}


def blocks(*names, **rest):
    return {"kind": "blocks", "blocks": list(names), **rest}


def of(what, **rest):
    return {"kind": "blocks", "of": what, **rest}


TOP = {"kind": "depth", "to": 1}


def ring(*points):
    return {"type": "polygon", "vertices": [list(at) for at in points]}


def box(x0, z0, x1, z1):
    return {"type": "rectangle", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1}


def noise(scale, low, seed=1, **rest):
    return {"kind": "noise", "scale": scale, "from": low, "seed": seed, **rest}


FACE = cell(25, 4, STONE, STONE, ANDESITE, STONE, COBBLE, solid(48), rise=3)     # the risers of the fields: dry stone with moss
STRIP = box(-70, 22, 70, 46)
paint = [
    # The cliff is rock to its brink, and the rock breaks through the turf in patches.
    {"id": "cliff", "material": ROCK, "outline": STRIP, "masks": [{"kind": "depth", "from": 2}]},
    {"id": "brink", "material": ROCK, "outline": STRIP, "masks": [TOP, blocks("air", side="beside", within=1.5), noise(5, .5, 3)]},
    # The basin: what lies under water, the beach, and gravel in tongues under the cliff.
    {"id": "basin", "material": SAND, "masks": [{"kind": "height", "to": 4}, {"kind": "depth", "to": 2}]},
    {"id": "basin-jade", "material": solid(168), "masks": [{"kind": "height", "to": 2}, {"kind": "depth", "to": 2}, noise(10, .4, 6)]},
    {"id": "basin-gravel", "material": GRAVEL, "masks": [{"kind": "height", "to": 4}, {"kind": "depth", "to": 2}, noise(9, .58, 4)]},
    {"id": "beach", "material": SAND, "masks": [{"kind": "height", "from": 3, "to": 5}, {"kind": "depth", "to": 2}, {"kind": "slope", "to": 50}]},
    {"id": "beach-gravel", "material": GRAVEL, "masks": [{"kind": "height", "from": 4, "to": 5}, TOP, noise(9, .6, 5)]},
]

# The ways: laid stone from the temple to the stair, worn earth to everything else.
EARTH = cell(27, 3, COARSE, GRAVEL, COARSE, rise=0)
LAID = cell(28, 3, solid(98), solid(98), solid(98), solid(98, 1), rise=0)
WAYS = {**{name: [at[:2] for at in points] for name, points in land.WORN.items()},
        "gully-west": [(-29, 56), (-38, 53), (-43, 48), (-45, 41), (-40, 35), (-37, 27)],
        "gully-east": [(28, 55), (37, 53), (42, 48), (43, 41), (37, 35), (33, 27)],
        "field": [(0, 73), (-12, 72), (-22, 69), (-30, 75), (-38, 73), (-45, 76)]}
paint += [road(f"way-{name}", EARTH, line(1.5, *points)) for name, points in WAYS.items()]
paint += [road("temple-way", LAID, line(2, (0, 45), (0, 87)))]
# The paddies. A terrace floods from its riser to the bund at its lip: water on the top course, two blocks off every edge
# where the ground falls, and the seams of a voronoi part one field from the next.
SLOPE = ring((-62, 58), (-12, 58), (-12.5, 85), (-34, 87), (-36, 102), (-62, 102))
GROWN = {"front-east": (2, 4), "valley-east": (6, 7)}              # the fields with rice on them, and how ripe it stands
FLATS = {"front-west": ring((-24, 50), (-20, 41), (-7, 46), (-7, 60), (-13, 64), (-22, 66)),
         "front-east": ring((7, 44), (17, 44), (20, 52), (17, 62), (7, 64)),
         "valley-west": ring((-24, 63), (-8, 63), (-7, 71), (-14, 71), (-24, 69)),
         "valley-east": ring((8, 66), (22, 64), (20, 68), (16, 72), (8, 72))}
LIP = blocks("air", side="beside", within=1) | {"not": True}
NO_WAY = of("path") | {"not": True}
OFF_WAYS = of("path", side="across", within=1) | {"not": True}
OFF_HUT = of("hut", side="across", within=1) | {"not": True}
OFF_GOALS = of("goal", side="across", within=6) | {"not": True}
paddies = []
for name, outline in {"slope": SLOPE, **FLATS}.items():
    size = 11 if name == "slope" else 8
    seams = {"kind": "voronoi", "cellSize": size, "seed": 31, "from": .7}
    paddies.append({"id": f"bund-{name}", "material": GRASS, "outline": outline, "masks": [TOP, NO_WAY]})
    paddies.append({"id": f"riser-{name}", "material": FACE, "outline": outline, "masks": [{"kind": "depth", "from": 2, "to": 3}, NO_WAY]})
    paddies.append({"id": f"paddy-{name}", "material": solid(60, 7) if name in GROWN else WATER, "outline": outline, "patchFloor": 8, "masks": [TOP, LIP, seams, OFF_WAYS, OFF_GOALS, OFF_HUT]})
paint += paddies
paint += [{"id": f"rice-{name}", "material": cell(26, 3, *(solid(59, age) for age in range(low, high + 1)), rise=0), "outline": FLATS[name],
           "masks": [blocks("air"), blocks("farmland", side="below")]} for name, (low, high) in GROWN.items()]

# More colour in every face of rock: cobblestone in patches, and small nests of ore where a player sees them.
FACING = blocks("air", side="around", within=1)
paint += [{"id": "cobble", "material": COBBLE, "masks": [blocks("stone"), noise(5, .6, 51, rise=4)]}]
paint += [{"id": name, "material": solid(block), "masks": [blocks("stone"), FACING, {"kind": "depth", "from": 2},
           {"kind": "cell", "seed": seed, "cellSize": 2, "jitter": 60, "rise": 2, "to": share}]}
          for name, block, seed, share in (("coal", 16, 61, .03), ("iron", 15, 62, .018), ("lapis", 21, 63, .012))]
# Under the turf lie none, one or two blocks of earth; one draw per column settles which.
paint += [{"id": f"earth-{deep}", "material": DIRT, "masks": [{"kind": "depth", "from": deep + 1, "to": deep + 1},
           blocks("grass block", side="above", within=deep), {"kind": "cell", "seed": 52, "from": low}]} for deep, low in ((1, .33), (2, .67))]
# The cave: grass and a little gravel underfoot, the sand of the beach up to the lake, moss and hanging leaves, and the lake, a course of water in its floor over a bed that glows in places.
LAKE_SHAPE = line(4.3, (-35, 54), (-30, 56), (-26, 54), rough={"cell": 5, "share": .15, "seed": 9})
UNDERFOOT = of("carve", side="above")
paint += [{"id": "cave-floor", "material": cell(71, 3, GRAVEL, solid(48), STONE, rise=0), "masks": [UNDERFOOT, {"kind": "height", "to": 17}]},
          {"id": "cave-turf", "material": GRASS, "masks": [UNDERFOOT, {"kind": "height", "to": 18}, noise(6, .4, 74)]},
          *({"id": f"cave-sand-{name}", "material": SAND, "outline": line(3.4, (-28, 29), (-28, 38), (-27, 46), (-29, 51), rough={"cell": 4, "share": .3, "seed": 11}),
             "masks": [{"kind": "height", "from": 2, "to": 4}, where]} for name, where in (("in", UNDERFOOT), ("out", {"kind": "depth", "to": 2}))),
          {"id": "cave-moss", "material": solid(48), "masks": [of("carve", side="beside"), noise(5, .47, 72, rise=3)]},
          {"id": "cave-bed", "material": solid(168), "outline": LAKE_SHAPE, "masks": [{"kind": "height", "from": 1, "to": 1}]},
          {"id": "cave-glow", "material": solid(169), "outline": LAKE_SHAPE, "masks": [{"kind": "height", "from": 1, "to": 1}, {"kind": "cell", "seed": 73, "to": .09}]},
          {"id": "cave-lake", "material": WATER, "outline": LAKE_SHAPE, "masks": [{"kind": "height", "from": 2, "to": 2}, UNDERFOOT]}]

# The floors of the buildings.
paint += [{"id": f"court-{i}", "material": LAID, "outline": box(x - 5, z - 5, x + 6, z + 6), "masks": [TOP, {"kind": "height", "from": 12}]} for i, (x, z) in enumerate(land.GOALS)]
paint += [{"id": "pagoda-floor", "material": LAID, "outline": box(30, 71, 41, 82), "masks": [TOP]},
          {"id": "temple-plinth", "material": LAID, "outline": box(-9, 86, 10, 99), "masks": [TOP]},
          {"id": "temple-floor", "material": solid(5, 5), "outline": box(-7, 88, 8, 97), "masks": [TOP]},
          {"id": "temple-inlay", "material": solid(5, 1), "outline": box(-5, 90, 6, 95), "masks": [TOP]}]

# The green of the cave: leaves that hang from its roof where a player passes under them, ivy on its walls and round its mouths.
LEAF, IN_CAVE, AIR_AT = solid(18, 7), of("carve"), blocks("air")
HEADROOM = of("ground", side="below", within=3) | {"not": True}
MOUTHS = {"beach": box(-37, 28, -19, 37), "hill": box(12, 73, 24, 85)}
paint += [{"id": "hang-1", "material": LEAF, "masks": [AIR_AT, IN_CAVE, of("ground", side="above"), HEADROOM, noise(4, .63, 81)]},
          *({"id": f"hang-{n}", "material": LEAF, "masks": [AIR_AT, IN_CAVE, of(f"hang-{n - 1}", side="above"), HEADROOM,
             {"kind": "cell", "seed": 82, "to": share}]} for n, share in ((2, .4), (3, .2))),
          {"id": "ivy", "material": LEAF, "masks": [AIR_AT, IN_CAVE, of("ground", side="beside"), HEADROOM, noise(4, .66, 83, rise=3)]},
          *({"id": f"ivy-{name}", "material": LEAF, "outline": outline, "masks": [AIR_AT, blocks("stone", "cobblestone", "dirt", side="beside"), HEADROOM,
             noise(3, .63, 84, rise=3)]} for name, outline in MOUTHS.items())]
# What grows: grass in drifts, fern under the bamboo, flowers by the willows, cane and lilies at the water.
SOIL = blocks("grass block", side="below")
DRY = blocks("water", side="around", within=1.5) | {"not": True}
GROVE = oval(36, 78, 21, 20)
paint += [{"id": "grass", "material": solid(31, 1), "masks": [blocks("air"), SOIL, noise(11, .5, 41), {"kind": "cell", "seed": 42, "to": .4}]},
          {"id": "fern", "material": solid(31, 2), "outline": GROVE, "masks": [blocks("air"), SOIL, {"kind": "cell", "seed": 43, "to": .5}]},
          {"id": "cave-plants", "material": cell(85, 1, solid(31, 1), solid(31, 2), solid(31, 2), solid(31, 1), solid(38, 1), rise=0),
           "masks": [AIR_AT, IN_CAVE, SOIL, {"kind": "cell", "seed": 86, "to": .5}]},
          {"id": "lilies", "material": solid(111), "masks": [blocks("air"), blocks("water", side="below"), noise(7, .64, 44), {"kind": "cell", "seed": 45, "to": .5}]}]
WET = blocks("water", side="around", within=1.5)
EARTHY = blocks("grass block", "dirt", "sand", side="below")
paint += [{"id": f"cane-{n}", "material": solid(83), "masks": [blocks("air"), EARTHY if n == 1 else blocks("sugar cane", side="below"),
           *([WET] if n == 1 else []), noise(6, low, 12)]} for n, low in ((1, .6), (2, .63), (3, .68))]

layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "side", "name": "One side", "mirrors": True, "shapeIds": [s["id"] for s in shapes]}]}}]}

recipes, paints, placement = {}, {}, []
pieces = [{"kind": "fluid", "id": "lake", "shape": "basin", "fluid": "water", "level": land.WATER, "outline": box(-56, -32, 56, 32)}]


def lift(rule, ids, **rest):
    """A placement line that silences `rule` for the pieces `ids`."""
    placement.append({"id": rule, "for": list(ids), **rest})


def set_in(name, style, x, z, turn=0, sunk=None, **rest):
    """A piece sunk into the ground to the lowest column under it, so that its foot runs out into the land on a slope too."""
    spots = {(bx, bz) for part in recipes[style]["parts"] for bx, y, bz, *_ in part["blocks"] if y == 0}
    for _ in range(turn // 90):
        spots = {(-bz, bx) for bx, bz in spots}
    lows = [ground[x + bx, z + bz] if z + bz >= 0 else ground.get((-1 - x - bx, -1 - z - bz), 0)
            for bx, bz in spots if (x + bx, z + bz) in ground or (-1 - x - bx, -1 - z - bz) in ground]
    pieces.append(piece(name, x, z, style, turn=turn, height={"at": min(lows) - 1 if sunk is None else sunk}, **rest))


recipes.update(made.recipes())
recipes.update({f"willow-{h}": family("willow", h, seed=h) for h in (11, 14, 17)})
ROCKS = [("karst-needle", "needle", -31, 10, 0), ("karst-hump", "hump", 50, 12, 90), ("karst-wall", "wall", -52, 17, 90),
         ("karst-back", "wall", 30, 95, 0), ("karst-temple", "twins", -24, 97, 180),
         ("karst-foot-west", "stub", -16, 29, 0), ("karst-foot-east", "stub", 19, 29, 180),
         ("stone-1", "stone", 9, 31, 0), ("stone-3", "stone", 27, 21, 180),
         ("stone-5", "stone", 47, 58, 90), ("stone-6", "stone", -16, 84, 0)]
set_in("karst-arch", "arch", 0, 0, sunk=1, mirrors=False)
for rock in ROCKS:
    set_in(*rock)
lift("object stands whole", ["karst-arch"] + [rock[0] for rock in ROCKS])

BUILDINGS = [piece("temple", 0, 92, "spawn-temple", **{"for": "spawn-red"}), piece("pagoda", *land.PAGODA),
             piece("stair", 0, 38, height={"at": land.BEACH}), piece("gate", 0, 49), piece("iron-house", 6, 81), piece("hut", *land.HUT, "field-hut", turn=90)]
BUILDINGS += [piece(f"bell-house-{i}", x, z, "bell-house") for i, (x, z) in enumerate(land.GOALS)]
LIFE = [piece("buffalo", -17, 66, turn=90, height={"over": 0}), piece("sampan", 12, 13, turn=90, height={"at": land.WATER}),
        piece("jetty", 12, 19, height={"at": land.WATER})]
BUSHES = [(-38, 50, 3), (-21, 45, 3), (-36, 58, 3), (33, 57, 3), (18, 75, 18), (18, 82, 18), (24, 52, 3)]
CAVE = [piece("table", -30, 56, height={"at": FLOOR})]
CAVE += [piece(f"cave-lamp-{i}", x, z, "cave-lamp", height={"at": y}) for i, (x, z, y) in enumerate(
    ((-36, 47, FLOOR), (-20, 48, FLOOR), (-23, 57, FLOOR), (31, 52, FLOOR), (25, 58, FLOOR), (-4, 60, 4), (9, 60, 4), (35, 70, 9), (27, 79, 14)))]
CAVE += [piece(f"bush-at-{i}", x, z, f"bush-{i % 3}", height={"at": y}) for i, (x, z, y) in enumerate(BUSHES)]
TREES = [piece(name, x, z, style, turn=turn) for name, x, z, style, turn in (
    ("willow-knoll", -15, 43, "willow-17", 0), ("willow-east", 22, 42, "willow-14", 90), ("willow-temple", -15, 78, "willow-14", 180),
    ("willow-well", 14, 84, "willow-11", 0), ("willow-field", -47, 60, "willow-11", 90))]
GROVES = [(47, 68), (48, 75), (46, 83), (40, 88), (31, 87), (25, 85), (41, 64), (-7, 103), (1, 103), (8, 103)]
BAMBOO = [piece(f"bamboo-{i}", x, z, f"bamboo-{i % 4}", turn=i * 90 % 360) for i, (x, z) in enumerate(GROVES)]
pieces += [*BUILDINGS, *LIFE, *CAVE, *TREES, *BAMBOO]
kinds(pieces, recipes)
pieces += [{"id": name, "kind": "object", "recipe": style, "for": what, **paint} for name, style, what, paint in (
    ("pad", "pad", "spawn point", {"paint": "team"}), ("marker", "lotus", "goal marker", {"paint": "team"}), ("perch", "perch", "observer", {}))]
TINT = {"kind": "teamTint", "blockId": 35, "neutral": {"kind": "solid", "id": 35}}
paints["team"] = [{"id": "team colour", "masks": [{"kind": "blocks", "blocks": ["wool"]}], "material": TINT}]
paint.append({"id": "gate cloth", "material": TINT, "masks": [of("gate", parts=["cloth"])]})
recipes["bell"] = made.bell()
lift("object stands whole", ["stair", "gate", "buffalo", "sampan", "jetty", "hut"] + [b["id"] for b in BAMBOO])      # each reaches into the ground or the water on purpose
lift("piece back from road", ["bell-house-0", "bell-house-1", "stair", "gate", "hut", "buffalo", "iron-house", "stone-5"])        # the way leads through the first two and up to the others
lift("piece off goal", ["bell-house-0", "bell-house-1"])                                          # the roof that the monument hangs under
lift("piece off goal marker", ["bell-house-0", "bell-house-1"])
lift("piece off door approach", ["iron-house"])
UNDER = [b["id"] for b in CAVE]                                                                  # they stand in the cave, under what stands on the ground
for rule in ("piece off object", "piece off goal marker", "piece off goal", "piece back from road", "piece keeps clear", "piece off tree"):
    lift(rule, UNDER)
lift("object stands whole", UNDER)
lift("piece over ground", UNDER)
lift("piece off object", ["jetty", "sampan"] + [b["id"] for b in BAMBOO])                                               # the crowns of a grove grow into each other
lift("piece meets by face", ["hut", "sampan", "jetty", "karst-hump", "karst-needle"])
lift("road ends at place", ["path"])       # at the beach, the hut, and the stair
lift("path level across", ["path"])                                   # a gully has a flank on each side
lift("goal under no roof", ["goal"])                                                             # the bell hangs in its bell house, and is reached from under it
lift("piece off tree", ["karst-foot-east"])                                                       # its pine stands under the edge of the willow
lift("piece held", ["karst-arch"])                                                                # a way leads through it
lift("piece keeps clear", ["iron-house", "karst-back", "bamboo-7", "bamboo-8", "bamboo-9"])      # behind the temple and beside its way out
lift("floor not sunk", ["karst-hump", "karst-needle", "karst-wall", "karst-foot-east", "buffalo", "stair"])                              # a rock has no floor
lift("observer floor level", ["observer"])

KIT = {"id": "spawn-kit", "items": [
    {"slot": 0, "material": "iron sword", "unbreakable": True}, {"slot": 1, "material": "bow", "unbreakable": True, "enchantments": [{"name": "infinity"}]},
    {"slot": 2, "material": "iron pickaxe", "unbreakable": True, "enchantments": [{"name": "efficiency"}]},
    {"slot": 3, "material": "iron axe", "unbreakable": True, "enchantments": [{"name": "efficiency"}]}, {"slot": 4, "material": "wood", "amount": 64},
    {"slot": 5, "material": "stained clay", "amount": 32, "teamColor": True}, {"slot": 7, "material": "water bucket"}, {"slot": 8, "material": "golden apple"},
    {"slot": 28, "material": "arrow"}, {"slot": 29, "material": "shears", "unbreakable": True}, {"slot": 30, "material": "iron spade", "unbreakable": True}],
    **{part: {"material": material, "unbreakable": True, "enchantments": [{"name": "projectile_protection"}], **({"teamColor": True} if "leather" in material else {})}
       for part, material in (("helmet", "leather helmet"), ("chestplate", "leather chestplate"), ("leggings", "chainmail leggings"), ("boots", "leather boots"))},
    "effects": [{"type": "damage resistance", "duration": "5s", "amplifier": 100}]}                 # the studio's kit, with a pickaxe of iron
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"id": "spawn-red", "team": "red", "x": .5, "z": 92.5, "turn": 180, "doors": [{"edge": "north"}],
                "house": {"wings": [{"corners": [[-7, 88], [7, 96]]}], "style": None}, "iron": [{"minX": 5, "minZ": 80, "renew": True}],
                "protection": [{"points": [[-9, 79], [10, 79], [10, 99], [-9, 99]]}]}],
    "destroyables": [{"owner": "red", "name": name, "x": x, "z": z, "recipe": "bell", "materials": "coal block", "height": {"over": 4}} for name, (x, z) in zip(("West", "East"), land.GOALS)],
    "kits": [KIT],
    "build": {"maxHeight": 42},
    "observer": {"x": -81, "z": 0, "height": {"at": 33}, "turn": 270, "head": CLAUDE,
                 "signHolders": [{"x": -75, "z": -2, "turn": 270}, {"x": -75, "z": 3, "turn": 270}]},
    "meta": {"name": "Jadewater"}, "gamemodes": ["dtm"],
}
refinement = {"themes": THEMES, "mapTheme": "valley", "biome": {"kind": "solid", "id": 4}, "modifiers": modifiers, "paint": paint if STEP > 1 else [],
              "dressing": {"recipes": recipes, "paints": paints, "pieces": pieces, "placement": placement},
              "authors": ["Opus 5.6"], "created": "2026-12-25"}

for part, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{part}.json"), "w", encoding="utf-8") as out:
        json.dump(document, out, separators=(",", ":") if part != "intent" else None, indent=1 if part == "intent" else None)
        out.write("\n")
