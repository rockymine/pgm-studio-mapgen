#!/usr/bin/env python3
"""Spillmere: a small destroy the monument board of two banks and one bridge, half turned about 0, 0.

Red holds the south west. A broad pond fills the middle of its bank and spills over a weir into the void in the east. The cottage the team
spawns in stands behind the water, the monument on a round of lawn west of it, and a neck of land leads to the bridge.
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

LEVEL, BED, BACK, LAWN = 14, 9, 17, 15                                                      # top courses
GOAL, POND, SPILL = (-58, 23), (-41, 38), 39                                              # the monument, the middle of the water, the z of the weir
CEILING = 40
ACROSS, ALONG = 30, 18                                                                     # half the build zone, over the void from bank to bank


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


COAST = [(-14, -8), (-26, -13), (-40, -15), (-54, -11), (-62, 0), (-70, 12), (-74, 26), (-73, 42), (-67, 56), (-56, 66), (-42, 69), (-27, 64), (-20, 55), (-19, 46), (-19, 39), (-19, 30), (-21, 21), (-20, 14), (-14, 9)]


def warp(angle):
    """How far the pond reaches at an angle, as a share of its mean."""
    return 1 + .1 * math.sin(2 * angle + .4) + .05 * math.sin(3 * angle)


def open_ground(x, z):
    back = between(z, [(50, LEVEL), (56, BACK), (65, BACK), (70, BACK + 1)])                 # level under the cottage
    return max(back, between(math.dist((x, z), GOAL), [(7, LAWN), (10, LEVEL)]))


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def in_spill(x, z, wide=6):
    return x > POND[0] and abs(z - SPILL) < wide


def knots():
    for reach, y in ((3, BED), (7.5, BED), (11, LEVEL - 1), (12.4, LEVEL), (15, LEVEL)):
        for k in range(28):
            a = math.tau * k / 28
            x, z = POND[0] + reach * warp(a) * math.cos(a), POND[1] + reach * warp(a) * .92 * math.sin(a)
            if not (reach > 9 and in_spill(x, z)):
                yield x, z, y if reach < 13 else open_ground(x, z)
    for x in (-31, -29, -27, -25, -23, -21, -19, -17, -15):                                                # the run to the weir
        for off, y in ((-3.6, LEVEL), (-2.4, LEVEL - 3), (0, LEVEL - 3), (2.4, LEVEL - 3), (3.6, LEVEL), (-5.4, LEVEL), (5.4, LEVEL)):
            if not (-36 < x < -26 and -5 < off < -2):
                yield x, SPILL + off, y
    for x in range(-35, -26, 2):                                                             # the pit the mill wheel turns in
        yield x, 34.1, LEVEL
        yield from ((x, z, LEVEL - 4) for z in (34.9, 36, 37))
    for reach in (0, 7, 10):
        for k in range(14 if reach else 1):
            yield GOAL[0] + reach * math.cos(math.tau * k / 14), GOAL[1] + reach * math.sin(math.tau * k / 14), LAWN if reach < 10 else LEVEL
    for x in range(-72, -12, 5):
        for z in (*range(-14, 50, 5), 50, 54, 57, 62, 67):
            if inside(x, z) and math.dist((x, z), POND) > 17 and math.dist((x, z), GOAL) > 11 and not in_spill(x, z):
                yield x, z, open_ground(x, z)


def past_the_coast(every=5, out=3):
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        steps = max(1, round(math.dist((ax, az), (bx, bz)) / every))
        for step in range(steps):
            x, z = ax + (bx - ax) * step / steps, az + (bz - az) * step / steps
            away = math.dist((x, z), (-46, 28))
            if not in_spill(x, z):
                yield x + out * (x + 46) / away, z + out * (z - 28) / away, open_ground(x, z)


shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "meadow", "vertices": [list(at) for at in COAST],
           "points": [[round(x, 2), round(z, 2), round(y + 1, 2)] for x, z, y in (*knots(), *past_the_coast())]}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def oval(x, z, r, deep, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep, "turn": turn, **rest}


# Hollows whose middle lies out over the void, so that only their flank pulls the edge of the land down: x, z, both reaches, turn, floor
DIPS = [(-73, 1, 11, 14, -35, 5), (-80, 26, 11, 13, 0, 5), (-77, 51, 9, 11, 20, 6), (-35, 74, 13, 10, 0, 10), (-13, 28, 9, 12, 0, 6), (-13, 60, 9, 11, 25, 8), (-46, -21, 15, 11, 5, 5), (-20, -17, 11, 9, 20, 6), (-64, -11, 8, 12, -40, 7)]
CAVE = [[-65, 46], [-63, 52, 9], [-59, 56, 5.5], [-54, 58, 5]]
modifiers = [
    {"id": "tussocks", "op": "noise", "seed": 5, "sizes": [{"cell": 11, "octaves": 2, "rise": 2}], "mask": {"areas": [oval(-66, 48, 5, 10, 12), oval(-42, 66, 20, 4), oval(-42, -11, 14, 4), oval(-68, 10, 5, 6)]}},
    *({"id": f"dip-{n}", "op": "crater", "floor": low, "flat": 1.5, "slope": .9, "melt": 3,
       "mask": {"areas": [oval(x, z, across, along, turn)]}} for n, (x, z, across, along, turn, low) in enumerate(DIPS)),
    # a cave under the back of the bank, from the meadow in the west down to a room beside the cottage
    {"id": "cave-way", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 4, "mask": {"areas": [{"type": "polyline", "radius": 1.6, "vertices": CAVE[:3], "rough": {"cell": 9, "share": .15, "seed": 6}}]}},
    {"id": "cave-room", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 7, "mask": {"areas": [{"type": "polyline", "radius": 2.6, "vertices": CAVE[2:], "rough": {"cell": 9, "share": .2, "seed": 8}}]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


STONE, ANDESITE, GRASS, DIRT, COARSE, GRAVEL, SAND, COBBLE = solid(1), solid(1, 5), solid(2), solid(3), solid(3, 1), solid(13), solid(12), solid(4)
ROCK = {"kind": "noise", "seed": 41, "scale": 4, "octaves": 2, "rise": 5, "stops": [ANDESITE, ANDESITE, STONE, STONE, COBBLE, COBBLE]}
TURF = bands("depth", (GRASS, 1), (cell(4, 2, DIRT, DIRT, COARSE, rise=1), 2))
THEMES = {"meadow": theme_rules(ROCK, ROCK, bands("slope", (TURF, 56), (ROCK, 34)), 3)}
THEMES["meadow"]["paint"].insert(2, {"id": "vein", "material": solid(1, 1), "masks": [{"kind": "voronoi", "seed": 29, "cellSize": 13, "rise": 9, "to": 1}, {"kind": "noise", "seed": 77, "scale": 7, "octaves": 2, "rise": 6, "from": .5}]})   # granite in broken veins


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, radius, *points, material=None):
    return {"id": name, "label": "path", "material": material or TRACK, "outline": line(radius, *points, rough={"cell": 7, "share": .2, "seed": len(name)})}


def floor(name, x0, z0, x1, z1):
    """Planks in the ground of a house, wherever nothing stands on it."""
    return {"id": f"floor-{name}", "material": solid(5, 1), "outline": {"type": "rectangle", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1},
            "masks": [{"kind": "blocks", "of": "ground"}, {"kind": "blocks", "blocks": ["air"], "side": "above"}]}


TRACK = cell(21, 2, COARSE, COARSE, GRAVEL)
AIR = {"kind": "blocks", "blocks": ["air"]}
ON = lambda *blocks: [AIR, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}
SHARE = lambda part: {"kind": "cell", "to": part}
FLAT = {"kind": "slope", "to": 34}
gx, gz = GOAL[0] + .5, GOAL[1] + .5
WET = {"kind": "blocks", "blocks": ["water"], "side": "around", "within": 2}
FLOWERS = {"kind": "cell", "seed": 3, "cellSize": 2, "jitter": 1, "palette": [solid(38, 8), solid(37), solid(38, 3), solid(38, 5)]}
paint = [
    {"id": "bed", "material": cell(7, 3, SAND, GRAVEL, solid(82)), "masks": [{"kind": "blocks", "blocks": ["water"], "side": "above"}]},
    {"id": "cave-walls", "material": ROCK, "masks": [{"kind": "blocks", "of": "carve", "side": "around"}, {"kind": "height", "to": LEVEL - 2}]},
    {"id": "cave-floor", "material": cell(10, 2, GRAVEL, GRAVEL, ANDESITE), "masks": [{"kind": "blocks", "of": "carve", "side": "above", "blocks": ["air"]}]},
    {"id": "beach", "material": SAND, "masks": [WET, {"kind": "height", "from": LEVEL - 1, "to": LEVEL}, NOISE(5, .42, 4)]},
    road("east-bank", 1.7, (-44, 53), (-32, 52), (-24, 47), (-24, 34), (-25, 22), (-26, 8), (-22, 1), (-14, 0)), road("west-bank", 1.7, (-44, 53), (-57, 50), (-62, 42), (-60, 34), (-58, 26)),
    road("to-bridge", 1.7, (-56, 21), (-51, 19), (-42, 12), (-32, 5), (-22, 1)),
    # the lawn round the monument: two rings of stone with a bed of flowers between them
    {"id": "lawn-edge", "material": solid(98), "outline": oval(gx, gz, 6.6, 6.6)}, {"id": "lawn", "material": TURF, "outline": oval(gx, gz, 5.6, 5.6)}, {"id": "lawn-inner", "material": solid(98), "outline": oval(gx, gz, 3.2, 3.2)},
    {"id": "lawn-heart", "material": solid(98, 3), "outline": oval(gx, gz, 1.6, 1.6)},
    {"id": "cloth-cottage", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": "cottage", "parts": ["cloth"]}]},
    # brick, granite and jungle planks in patches; granite has no stair, so a stair under it stays brick
    {"id": "roof-tiles", "material": {"kind": "cell", "seed": 12, "cellSize": 2, "jitter": 1, "warp": 1, "rise": 1, "palette": [solid(45), solid(1, 1), solid(5, 3), solid(1, 1), solid(45), solid(5, 3), solid(1, 1), solid(5, 3)]}, "masks": [{"kind": "blocks", "of": "house", "parts": ["tiles"]}]},
    {"id": "cloth-boat", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": "boat", "parts": ["cloth"]}]},
    *(floor(name, *box) for name, box in (("cottage", (-49, 56, -38, 64)), ("mill", (-33, 26, -27, 33)))),
    {"id": "tall-grass", "material": solid(31, 1), "masks": [*ON("grass block"), NOISE(6, .42, 2), SHARE(.34)]},
    {"id": "blooms", "material": FLOWERS, "masks": [*ON("grass block"), NOISE(7, .6, 11), SHARE(.5)]},
    {"id": "lawn-blooms", "material": {"kind": "cell", "seed": 8, "cellSize": 1, "jitter": 0, "palette": [solid(38, 7), solid(38, 6), solid(38, 4)]}, "outline": oval(gx, gz, 5.6, 5.6), "masks": [*ON("grass block"), SHARE(.6)]},
    {"id": "reeds", "material": solid(31, 2), "masks": [*ON("grass block"), WET, SHARE(.5)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


# A way of pads from the jetty to the shore before the monument, one block of water between two clusters, and a few that lie by the reeds.
HOPS = [(-42, 42), (-41, 42), (-42, 41), (-44, 39), (-43, 39), (-44, 38), (-46, 36), (-45, 36), (-46, 35), (-46, 33), (-45, 33), (-47, 32), (-47, 30), (-46, 30), (-47, 29)]
STRAY = [(-52, 41), (-51, 42), (-51, 41), (-35, 47)]
styles = {**made.ALL, "lilies": made.lilies(*((x - POND[0], z - POND[1]) for x, z in HOPS + STRAY))}
BUILT = [recipe("cottage", -44, 60, "cottage-spawn", **{"for": "spawn-red"}), recipe("bridge", 0, 0, height={"at": LEVEL}), recipe("mill", -31, 29, turn=90, height={"at": LEVEL + 1}), recipe("wheel", -31, 35, height={"at": LEVEL + 3}), recipe("weir", -19, SPILL, height={"at": LEVEL})]
LIFE = [recipe("swan-0", -39, 32, "swan", turn=180, height={"at": LEVEL}), recipe("swan-1", -50, 36, "swan", turn=0, height={"at": LEVEL}), recipe("boat", -35, 40, height={"at": LEVEL}), recipe("jetty", -41, 50, height={"at": LEVEL + 1}), recipe("lilies", *POND, height={"at": LEVEL + 1})]
THINGS = [recipe("garden", -58, 4, height={"at": LEVEL + 1}), recipe("bench", -35, 50), recipe("sill", -44, 55, height={"at": BACK}), recipe("wood", -36, 23), recipe("hoard", -55, 58, height={"at": 5}), *row("lamp", "lamp", ((-54, 50), (-24, 5), (-29, 18), (-65, 36)))]
TREES = [*row("willow", ("willow", "willow-low"), ((-54, 45, 90), (-26, 58), (-45, 22, 180))), *row("apple", ("apple", "apple-low"), ((-55, -5, 90), (-68, 13, 180), (-33, -9)))]
BUSHES = row("bush", ("bush", "bush-round", "bush-wide", "bush-low"), ((-57, 62), (-68, 34), (-32, 62), (-27, -6), (-38, -4), (-49, -6), (-29, 47), (-47, 6), (-69, 19), (-35, 13), (-19, 7), (-58, 40)))
STONES = [recipe(f"stone-{n}", x, z, style) for n, (style, x, z) in enumerate((("obelisk", -46, 0), ("obelisk-low", -41, 2), ("obelisk", -70, 38), ("obelisk-low", -53, 11), ("obelisk-mid", -38, 18)))]
props = [*BUILT, *LIFE, *THINGS, *TREES, *BUSHES, *STONES, {"kind": "fluid", "id": "pond", "shape": "basin", "level": LEVEL, "fluid": "water", "outline": {"type": "polygon", "vertices": [[-56, 24], [-27, 24], [-27, 34], [-18, 34], [-18, 44], [-27, 44], [-27, 52], [-56, 52]]}},
         {"id": "stand", "kind": "object", "recipe": "stand", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "dragonfly", "for": "goal marker", "paint": "team"},
         {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "team"}]
CLOSE = [thing["id"] for thing in (*BUILT, *LIFE, *THINGS, *BUSHES, *STONES) if thing["id"] != "cottage"]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road", "piece off fluid")]
placement += [{"id": "piece off door approach", "for": ["jetty", "lilies", "swan-1", "sill"], "masks": []},     # the way out of the door goes on over the water
              {"id": "object stands whole", "for": ["bridge", "weir", "jetty"], "masks": []}, # all three reach into the ground they join
              {"id": "observer floor level", "for": ["observer"], "masks": []},                # the stand hangs in the air
              {"id": "piece keeps clear", "for": ["sill"], "masks": []}]                      # the beam lies level with the floor behind it


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 12,
    "spawns": [{"id": "spawn-red", "team": "red", "x": -43.5, "z": 60.5, "turn": 180, "protection": [{"points": [[-51, 55], [-36, 55], [-36, 66], [-51, 66]]}],
                "house": {"wings": [{"corners": [[-50, 56], [-38, 64]]}], "style": None}, "doors": [{"edge": "north"}], "iron": []}],
    "destroyables": [{"owner": "red", "name": "Monument", "recipe": "hanging-monument", "materials": "obsidian", "x": GOAL[0], "z": GOAL[1], "height": {"over": 2}}],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-ACROSS, -ALONG], [ACROSS, -ALONG], [ACROSS, ALONG], [-ACROSS, ALONG]]}]},
    "observer": {"x": 60, "z": 44, "height": {"at": 50}, "turn": 135, "signHolders": [{"x": 55, "z": 46, "turn": 90, "height": {"at": 51}}, {"x": 62, "z": 39, "turn": 180, "height": {"at": 51}}]},  # on the middle line, out over the void
    "meta": {"name": "Spillmere"},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "meadow", "biome": {"kind": "solid", "id": 1}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"team": [{"id": "team colour", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
