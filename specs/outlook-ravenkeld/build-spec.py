#!/usr/bin/env python3
"""Ravenkeld: destroy the monument on a hill farm under rose crags, half turned about 0, 0.

The places say where a player goes and how high: flats, roads and a crest, each taken over as a shape. The land between
them is one mesh, which meets every place at its height. Modifiers then lay what a place cannot: a bowl of crags round a
tarn on the west, a crag over a cavern on the east. No house has level ground made for it. Red is north, z < 0.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "write"))
import made  # noqa: E402
import showcase  # noqa: E402
from paint_rules import cave_rules  # noqa: E402
from paint_rules import theme_rules  # noqa: E402
from paint_rules import clear_of, drawn, plant  # noqa: E402

SPAWN, FRONT, SHORE, MOOR = 24, 16, 18, 26      # the top course of the four flats

# ---------------------------------------------------------------- the places


def flat(name, title, floor, ring):
    return {"id": name, "name": title, "kind": "flat", "floor": floor, "outline": {"type": "polygon", "vertices": ring}}


def way(name, title, kind, radius, *points):
    return {"id": name, "name": title, "kind": kind,
            "outline": {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5, y] for x, z, y in points]}}


def mark(name, title, x, z, y):
    return {"id": name, "name": title, "outline": {"type": "point", "vertices": [[x, z, y]]}, "reach": 3}


FLATS = [
    flat("spawn-flat", "The farm", SPAWN, [[-13, -123], [12, -123], [15, -112], [11, -100], [-11, -100], [-15, -111]]),
    flat("shore", "Under the tarn", SHORE, [[-40, -73], [-29, -76], [-22, -68], [-23, -58], [-33, -54], [-41, -61]]),
    flat("moor", "Over the cliff", MOOR, [[25, -73], [36, -75], [42, -66], [40, -56], [29, -54], [23, -62]]),
    flat("front-field", "Front field", FRONT, [[-12, -36], [11, -37], [15, -28], [8, -22], [-9, -22], [-15, -29]]),
]
ROADS = [
    way("farm-road", "Farm to the front", "road", 2.5, (0, -100, 24), (2, -93, 22), (-1, -87, 21), (-3, -72, 19), (1, -54, 17), (0, -36, 16)),
    way("tarn-road", "Down to the tarn", "road", 2, (-1, -87, 21), (-11, -80, 20), (-20, -72, 19), (-25, -67, 18)),
    way("moor-road", "Up on the moor", "road", 2, (-1, -87, 21), (9, -85, 22), (18, -78, 24), (26, -69, 26)),
]
CREST = way("back-crest", "The fell behind the farm", "crest", .5, (-38, -126, 38), (-20, -130, 35), (0, -132, 32), (18, -130, 34), (36, -125, 38))
MARKS = [mark("tarn", "The tarn", -50, -88, 17), mark("cavern", "Cavern in the east crag", 52, -80, 18)]
places = {"verdict": "approved", "area": [-70, -146, 70, 146], "places": [*FLATS, *ROADS, CREST, *MARKS]}

BANKS = {"left": {"setback": [3, 5], "rise": [1, 3]}, "right": {"setback": [3, 5], "rise": [0, 2]}}
takeover = {
    "takeOver": [{"place": place["id"], "floor": 0, "layer": "ground", "group": "side"} for place in [*FLATS, *ROADS, CREST]],
    "edits": [{"method": "PATCH", "route": f"sketch/shapes/{road['id']}", "body": {"id": road["id"], "seed": 11, "sides": BANKS}}
              for road in ROADS]
    + [{"method": "POST", "route": "sketch/shapes/land/bend",
        "body": {"edges": [4, 5, 6, 7, 8, 16, 17, 18, 19], "side": "out", "wander": 2, "step": 6, "seed": 5}}],
}

# ---------------------------------------------------------------- the land between them

# The coast as [x, z, height]. Without a point past its outline a mesh runs down to one block at the edge, so every corner
# states one three blocks further out.
COAST = [(-42, -129, 37), (-22, -134, 34), (0, -136, 31), (20, -134, 33), (40, -128, 37), (54, -112, 32), (64, -98, 28), (64, -78, 27),
         (67, -58, 25), (58, -48, 16), (54, -39, 15), (38, -28, 14), (20, -20, 14), (2, -18, 14), (-18, -20, 14), (-36, -27, 14),
         (-54, -38, 16), (-64, -56, 19), (-63, -76, 21), (-66, -96, 26), (-56, -114, 34)]
LAND = [[x, z] for x, z, _ in COAST]


def past(x, z):
    """The point three blocks further from the middle of the side."""
    away = math.hypot(x, z + 76)
    return x + 3 * x / away, z + 3 * (z + 76) / away


KNOTS = [(-34, -112, 30), (-52, -112, 33), (32, -112, 30), (48, -110, 31), (24, -100, 26), (44, -98, 28), (58, -92, 27),
         (-26, -100, 23), (-44, -100, 21), (-56, -70, 20), (-54, -48, 17), (-30, -40, 16), (-12, -54, 18), (-60, -88, 24),
         (16, -58, 21), (52, -66, 26), (62, -70, 25),
         (18, -50, 19), (30, -50, 25), (44, -51, 26), (58, -54, 25),      # the top of the cliff
         (22, -46, 16), (32, -46, 16), (46, -47, 17), (58, -50, 17),      # its foot
         (34, -36, 15), (52, -44, 16)]
shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "fell", "vertices": LAND,
           "points": [[x + .5, z + .5, y + 1] for x, z, y in [*KNOTS, *((*past(x, z), y) for x, z, y in COAST)]]}]
stack = [{"id": "stack", "type": "polygon", "operation": "add", "floor": 0, "height": 15, "theme": "fell",
          "vertices": [[-8, -3], [-3, -7], [4, -7], [8, -2], [8, 3], [3, 7], [-4, 7], [-8, 2]]}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [*shapes, *stack], "groups": [
    {"id": "side", "name": "One side", "mirrors": True, "shapeIds": ["land"]},
    {"id": "middle", "name": "The stack in the middle", "mirrors": False, "shapeIds": ["stack"]}]}}]}

# ---------------------------------------------------------------- what a place cannot say


def round_of(x, z, radius, radius_z=None, turn=0, seed=1):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": radius, "radius_z": radius_z or radius, "turn": turn,
            "rough": {"cell": 6, "share": 0.25, "seed": seed}}


def line(radius, *points):
    return {"type": "polyline", "radius": radius, "vertices": [list(p) for p in points]}


def butte(name, top, area, talus=5, **rest):
    return {"id": name, "op": "butte", "top": top, "cliff": 4, "talus": talus, "apron": 0.35, "mask": {"areas": [area]}, **rest}


modifiers = [
    # the bowl: three crags of different heights, each partly over the next, and the hollow between them
    butte("crag-north", 47, round_of(-50, -108, 12, 7, 10, seed=3)),
    butte("crag-west", 39, round_of(-63, -94, 6, 11, 0, seed=5)),
    butte("crag-spur", 31, round_of(-36, -102, 6, 5, 30, seed=7), talus=4),
    {"id": "tarn-bowl", "op": "crater", "floor": 12, "flat": 6, "slope": 1.1, "melt": 2, "mask": {"areas": [{"type": "ellipse", "center_x": -49, "center_z": -87, "radius": 11, "radius_z": 10}]}},
    # the east crag, whose inside is hollow
    butte("crag-east", 45, round_of(52, -82, 11, 14, 0, seed=11), talus=6),
    butte("crag-shoulder", 33, round_of(48, -98, 9, 6, 20, seed=13)),
    {"id": "roll", "op": "noise", "seed": 6, "sizes": [{"cell": 18, "octaves": 2, "rise": 3}], "mask": {"areas": [{"type": "board"}]}},
    {"id": "cavern", "op": "tunnel", "brush": "boulder", "cover": 3, "seed": 4, "mask": {"areas": [
        line(5, (53, -73, 18), (52, -80, 18), (49, -88, 19))]}},
    {"id": "low-way", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 5, "mask": {"areas": [
        line(2.5, (45, -44, 17), (49, -56, 17), (53, -72, 18))]}},
    {"id": "high-way", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 8, "mask": {"areas": [
        line(2.5, (50, -85, 18), (44, -86, 19), (38, -84, 22), (32, -81, 25))]}},
]

# ---------------------------------------------------------------- paint


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


GRASS, DIRT, COARSE, GRANITE, ROSE, SAND, GRAVEL = solid(2), solid(3), solid(3, 1), solid(1, 1), solid(159, 14), solid(12), solid(13)
FACE, PALE = cell(5, 4, GRANITE, solid(1, 2), GRANITE, rise=3), cell(6, 3, ROSE, solid(159), solid(172))
ROCK = bands("height", (FACE, 10), (PALE, 2), (FACE, 9), (PALE, 1), (FACE, 7), (PALE, 3), (FACE, 5), (PALE, 1), (FACE, 40))
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
THEMES = {"fell": theme_rules(ROCK, ROCK, bands("slope", (TURF, 38), (cell(3, 3, COARSE, DIRT), 10), (ROCK, 42)), 3)}
TRACK = cell(21, 2, GRAVEL, COARSE, DIRT)
paint = [
    *cave_rules(),
    {"id": "wet", "material": cell(8, 2, SAND, GRAVEL), "masks": [
        {"kind": "blocks", "blocks": ["air", "water"], "side": "above"},
        {"kind": "blocks", "blocks": ["water"], "of": "tarn-water", "side": "around", "within": 2}]},
    *[{"id": f"floor-{cave}", "material": cell(9, 2, GRAVEL, GRANITE, COARSE), "masks": [
        {"kind": "blocks", "blocks": ["air"], "of": cave, "side": "above"}]} for cave in ("cavern", "low-way", "high-way")],
    *[{"id": f"track-{road['id']}", "label": "path", "material": TRACK, "outline": {"of": road["id"]}} for road in ROADS],
]

# ---------------------------------------------------------------- what stands on it

TREES = showcase.trees()
styles = {
    **made.ALL,
    "farm": {"library": "spruce-roofed-white-clay-cottage", "kind": "house", "shell": {}},
    "spruce": TREES["tall-spruce-4"]["style"], "small-spruce": TREES["tiny-spruce-2"]["style"] if "tiny-spruce-2" in TREES else TREES["tall-spruce-4"]["style"],
    "rock": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 2.6, "rock": cell(51, 2, GRANITE, solid(1, 2))},
}
HOUSES = {"farmhouse": ((15, -99), (25, -91), "west"), "byre": ((-26, -97), (-18, -86), "west"), "bothy": ((-24, -47), (-14, -40), "west"),
          "shieling": ((-16, -66), (-9, -58), "west")}
props = [
    {"id": "roost", "kind": None, "recipe": "roost", "x": 84, "z": 0, "height": {"at": 44}, "mirrors": False},                # where those who watch stand
    {"id": "tarn-water", "kind": "fluid", "fluid": "water", "shape": "basin", "level": 17,
     "outline": {"type": "ellipse", "center_x": -49, "center_z": -87, "radius": 17, "radius_z": 15}},
    *[{"id": name, "kind": "house", "recipe": "farm", "paint": "farm", "front": front, "wings": [{"corners": [list(a), list(b)]}]}
      for name, (a, b, front) in HOUSES.items()],
]
for n, (x, z) in enumerate(((-30, -86), (-46, -70), (-56, -62), (-30, -112), (30, -108), (24, -118), (40, -40), (-44, -46), (-36, -36), (42, -116), (-16, -122))):
    props.append({"id": f"spruce-{n}", "kind": None, "recipe": "spruce", "x": x, "z": z, "turn": 90 * (n % 4)})
for n, (x, z) in enumerate(((22, -44), (48, -42), (-32, -80), (-54, -72), (36, -34))):
    props.append({"id": f"rock-{n}", "kind": "boulder", "recipe": "rock", "x": x, "z": z, "turn": 90 * (n % 4)})

# ---------------------------------------------------------------- how it is played

FLOWERS = {"kind": "cell", "seed": 88, "cellSize": 1, "jitter": 0, "warp": 0, "palette": [solid(38), solid(37), solid(38, 1), solid(38, 8)]}
COVER = {"type": "polygon", "vertices": LAND}
OPEN = [drawn(17, .13776), clear_of("tree"), clear_of("house"), clear_of("boulder"), clear_of("path", "below", 1)]
paint += [
    plant("grass-flowers", FLOWERS, COVER, drawn(33, .0009), *OPEN),
    plant("grass-ferns", solid(31, 2), COVER, drawn(21, .4), *OPEN),
    plant("grass-grass", solid(31, 1), COVER, *OPEN),
]

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 20,
    "spawns": [{"team": "red", "point": {"x": 0.5, "y": SPAWN + 1, "z": -112.5}, "yaw": 0,
                "protection": [{"points": [[-7, -120], [12, -120], [12, -100], [-7, -100]]}],
                "house": {"wings": [{"corners": [[-4, -117], [4, -108]]}]}, "doors": [{"edge": "south"}],
                "iron": [{"x": 8.5, "y": SPAWN + 1, "z": -105.5}]}],
    "destroyables": [{"owner": "red", "name": f"{side} Monument", "style": "pillar-3", "materials": "obsidian",
                      "anchor": {"x": x, "y": y + 1, "z": z}, "height": {"over": 4}}
                     for side, x, z, y in (("West", -30, -62, SHORE), ("East", 31, -61, MOOR))],
    "build": {"areas": [{"points": [[-28, -24], [28, -24], [28, 24], [-28, 24]]}]},
    "observer": {"point": {"x": 84, "y": 44, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 84, "y": 45, "z": -3}, "facing": "south"}, {"point": {"x": 84, "y": 45, "z": 3}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "fell", "biome": {"kind": "solid", "id": 3}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"farm": {"library": "spruce-roofed-white-clay-cottage"}}, "pieces": made.kinds(props, styles)},
    "roomStyles": {"spawn": {"style": {"library": "spruce-roofed-white-clay-cottage"}, "paint": {"library": "spruce-roofed-white-clay-cottage"}}, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-26",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement), ("places", places), ("takeover", takeover)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
