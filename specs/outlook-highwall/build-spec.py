#!/usr/bin/env python3
"""Highwall: destroy both monuments on the floor of a granite quarry, half turned about 0, 0.

Red holds the south. The floor is flat, and tables of rock pushed into each other stand round it as its walls. A gorge 21 blocks deep parts the two
sides. A railway bridge crosses it at the height of the floor, and a mine lies under the floor: an adit from the quarry's west side and a shaft under
the winding tower lead to a hall, and two galleries open from there on the gorge, where a hanging bridge and a path along the bottom go across.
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

FLOOR, MINE, BOTTOM = 26, 13, 5                                                             # top course of the quarry and the gorge; first open course of the mine
WEST, EAST, SPAWN = (-19, 50), (19, 50), (0, 84)
CEILING = 50

rim = [(50, -1), (52, 14), (49, 28), (53, 42), (50, 56), (53, 70), (50, 84), (46, 98), (32, 106), (14, 103), (0, 107), (-16, 103), (-33, 106), (-47, 97), (-51, 82), (-49, 66), (-53, 50), (-50, 34), (-53, 18), (-50, -1)]
shapes = [{"id": "quarry", "type": "polygon", "operation": "add", "floor": 0, "height": FLOOR + 1, "theme": "granite", "vertices": [list(at) for at in rim]}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": ["quarry"]}]}}]}


def oval(x, z, r, deep=None, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep or r, "turn": turn, **rest}


def way(radius, *points, seed=1, share=.18):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": share, "seed": seed}, "vertices": [list(at) for at in points]}


# the tables of rock: middle, half width and half length, top; low ones stand before high ones, so that each wall climbs in two or three benches
TABLES = [(47, 24, 10, 11, 47), (39, 33, 7, 8, 36), (48, 42, 11, 10, 52), (40, 54, 8, 9, 40), (49, 64, 11, 12, 48), (39, 73, 7, 8, 34), (45, 84, 11, 11, 54), (35, 92, 9, 8, 41), (29, 101, 12, 8, 49), (13, 101, 9, 6, 38), (-1, 104, 10, 7, 51),
          (-14, 101, 8, 6, 36), (-28, 102, 12, 8, 47), (-36, 91, 8, 9, 38), (-46, 85, 11, 12, 52), (-40, 73, 7, 8, 43), (-49, 64, 9, 9, 35), (-48, 48, 11, 9, 50), (-39, 40, 6, 7, 37), (-48, 28, 11, 12, 45), (-41, 21, 7, 6, 33)]
HALL = (0, 35)
modifiers = [
    *[{"id": f"table-{n}", "op": "butte", "top": top + 1, "cliff": 2, "talus": 2.5, "apron": .25, "seed": n, "mask": {"areas": [oval(x, z, wide, deep, (n * 37) % 60 - 30, rough={"cell": 7, "share": .2, "seed": n})]}}
      for n, (x, z, wide, deep, top) in enumerate(TABLES)],
    {"id": "stack", "op": "butte", "top": FLOOR + 11, "cliff": 1.5, "talus": 3, "apron": .3, "seed": 41, "mask": {"areas": [oval(3, 62, 6, 4.5, 20, rough={"cell": 5, "share": .2, "seed": 5})]}},
    {"id": "gorge", "op": "canyon", "depth": FLOOR - BOTTOM, "bed": .55, "wall": 1.4, "ledges": 5, "mask": {"mirror": False, "areas": [
        {"type": "polyline", "radius": 14, "vertices": [[-66, 5], [-42, 4], [-22, -2], [0, 0], [22, 2], [42, -4], [66, -5]]}]}},
    {"id": "hall", "op": "chamber", "floor": MINE, "height": 7, "cover": 4, "mask": {"areas": [oval(*HALL, 11, 6.5, rough={"cell": 6, "share": .15, "seed": 3})]}},
    {"id": "gallery-west", "op": "tunnel", "brush": "boulder", "cover": 3, "seed": 4, "mask": {"areas": [way(2.4, (-15, 7, MINE), (-14, 18, MINE), (-7, 28, MINE), (-3, 34, MINE))]}},
    {"id": "gallery-east", "op": "tunnel", "brush": "boulder", "cover": 3, "seed": 5, "mask": {"areas": [way(2.4, (19, 9, MINE), (18, 20, MINE), (9, 30, MINE), (4, 35, MINE), seed=2)]}},
    {"id": "adit", "op": "tunnel", "brush": "tube", "cover": 1, "seed": 6, "mask": {"areas": [way(2.4, (-7, 36, MINE), (-14, 38, MINE), (-21, 41, 15), (-28, 47, 18.5), (-31, 55, 22), (-31, 62, 25), (-31, 67, FLOOR + 1), seed=3, share=.05)]}},
    {"id": "shaft", "op": "shaft", "floor": MINE, "ladder": True, "mask": {"areas": [{"type": "rectangle", "min_x": -1, "max_x": 2, "min_z": 39, "max_z": 42}]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


GRANITE, POLISHED, STONE, ANDESITE, GRAVEL, GRASS, DIRT, COARSE = solid(1, 1), solid(1, 2), solid(1), solid(1, 5), solid(13), solid(2), solid(3), solid(3, 1)
YELLOW, BLACK, PINK, SLAB, SMOOTH = solid(159, 4), solid(159, 15), solid(159, 6), solid(43), solid(1, 6)
ROSE = cell(6, 5, GRANITE, GRANITE, GRANITE, POLISHED)
STRATA = bands("height", (cell(4, 4, ANDESITE, STONE), 9), (ROSE, 6), (ANDESITE, 1), (ROSE, 5), (STONE, 1), (ROSE, 6), (ANDESITE, 2), (ROSE, 7), (STONE, 1), (ANDESITE, 1), (ROSE, 6), (STONE, 1), (ROSE, 60))
TURF = bands("slope", (bands("depth", (GRASS, 1), (DIRT, 3)), 34), (STRATA, 60))
GROUND = bands("slope", (cell(31, 6, GRAVEL, STONE, GRAVEL, ANDESITE), 34), (STRATA, 60))
THEMES = {"granite": theme_rules(STRATA, STRATA, bands("height", (GROUND, 31), (TURF, 60)), 3)}
AIR = {"kind": "blocks", "blocks": ["air"]}
FLAT = {"kind": "slope", "to": 30}
LEVEL = {"kind": "height", "from": FLOOR, "to": FLOOR}


def box(x0, z0, x1, z1, n=0):
    return {"type": "rectangle", "min_x": x0 + n, "min_z": z0 + n, "max_x": x1 + 1 - n, "max_z": z1 + 1 - n}


def road(name, radius, *points, material=None):
    return {"id": name, "label": "path", "material": material or cell(21, 3, COARSE, COARSE, GRAVEL), "masks": [LEVEL],
            "outline": {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], "rough": {"cell": 8, "share": .12, "seed": len(name)}}}


def pad(name, x, z, r):
    """A square of concrete slabs with a striped kerb."""
    return [{"id": f"{name}-kerb", "material": {"kind": "checker", "size": 1, "even": YELLOW, "odd": BLACK}, "outline": box(x - r, z - r, x + r, z + r), "masks": [LEVEL]},
            {"id": name, "material": {"kind": "checker", "size": 3, "even": SMOOTH, "odd": STONE}, "outline": box(x - r, z - r, x + r, z + r, 1), "masks": [LEVEL]}]


sx, sz = SPAWN
CAVES = ("adit", "gallery-west", "gallery-east", "hall", "shaft")
plant = lambda name, block, data, seed, share: {"id": name, "material": solid(block, data), "masks": [AIR, {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "cell", "seed": seed, "cellSize": 1, "jitter": 0, "rise": 1, "to": share}]}
paint = [
    {"id": "scrape", "material": COARSE, "masks": [LEVEL, {"kind": "noise", "seed": 5, "scale": 12, "from": .64}]},
    {"id": "sprout", "material": GRASS, "masks": [LEVEL, {"kind": "noise", "seed": 15, "scale": 8, "from": .76}]},
    *pad("pad-west", *WEST, 5), *pad("pad-east", *EAST, 5),
    {"id": "yard-kerb", "material": {"kind": "checker", "size": 1, "even": YELLOW, "odd": BLACK}, "outline": box(-12, 74, 12, 92), "masks": [LEVEL]}, {"id": "yard", "material": {"kind": "checker", "size": 3, "even": SMOOTH, "odd": STONE}, "outline": box(-12, 74, 12, 92, 1), "masks": [LEVEL]},
    road("haul-west", 2.6, (-4, 74), (-10, 64), (-13, 54), (-13, 40), (-7, 27), (-1, 17)), road("haul-east", 2.6, (4, 74), (12, 66), (13, 54), (12, 40), (7, 27), (0, 17)), road("adit-way", 2, (-10, 66), (-20, 68), (-29, 68)),
    {"id": "carve-floor", "material": cell(9, 3, GRAVEL, ANDESITE, COARSE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "carve", "side": "above"}]},
    *[{"id": f"ore-{name}", "material": solid(block), "masks": [{"kind": "blocks", "of": "carve", "side": "beside"}, {"kind": "cell", "seed": seed, "cellSize": 2, "jitter": 1, "rise": 2, "to": share}]} for name, block, seed, share in (("coal", 16, 3, .22), ("gold", 14, 8, .14))],
    {"id": "moss", "material": GRASS, "masks": [{"kind": "height", "from": BOTTOM - 1, "to": BOTTOM + 2}, FLAT, {"kind": "noise", "seed": 3, "scale": 7, "from": .5}]},
    *[plant(*row) for row in (("grass-tall", 31, 1, 3, .3), ("fern", 31, 2, 5, .08), ("poppy", 38, 0, 8, .012), ("daisy", 38, 8, 9, .015))],
    {"id": "cloth", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": "works", "parts": ["cloth"]}]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


CROSSINGS = [recipe("trestle", 0, 0, height={"at": FLOOR}, mirrors=False), recipe("hanging", -15, 8, height={"at": MINE - 1}), recipe("stage", 20, 13, height={"at": MINE - 1})]
WORKS = [recipe("works", *SPAWN, room="spawn-red"), recipe("headframe", 0, 40), recipe("crusher", 29, 67, turn=90), recipe("crane", -24, 26, turn=270), recipe("cabins", -32, 35, turn=270), recipe("cabins-1", -22, 84, "cabins-red", turn=90), recipe("tank", -34, 74, turn=90)]
MACHINES = [recipe("excavator", 30, 26), recipe("hauler", -23, 77, turn=90), recipe("hauler-1", 17, 28, "hauler", turn=180), recipe("loader", 20, 79, turn=270), recipe("drill", -31, 22), recipe("excavator-1", -15, 24, "excavator", turn=180)]
SMALL = [recipe("portal", -31, 65), *row("slabs", ("slabs", "slabs-low"), ((-8, 52), (6, 52), (9, 20))), *row("drums", "drums", ((-16, 68), (16, 88), (-20, 17), (5, 46))),
         *row("light", "light-mast", ((-20, 62), (20, 38), (24, 18), (21, 63))), *row("lamp", "lamp", ((-15, 72), (14, 73), (-6, 18), (5, 18), (-5, 46), (5, 47))), *row("cones", "cones", ((-12, 18), (13, 17)))]
UNDER = [*row("frame", "mine-frame", ((-14, 13), (-14, 19), (19, 14), (18, 20)), height={"at": MINE}), *row("cart", ("ore-cart", "coal-cart"), ((-7, 33), (7, 34, 90)), height={"at": MINE})]
PINES = row("pine", ("pine", "pine-low", "pine-tall"), ((47, 24), (49, 44), (45, 88), (26, 101), (-1, 103), (-26, 102), (-46, 88), (-49, 49), (-48, 30), (49, 64), (45, 79), (45, 37), (-35, 101), (-46, 80), (34, 101)))
props = [*CROSSINGS, *WORKS, *MACHINES, *SMALL, *UNDER, *PINES, recipe("perch", 74, 0, height={"at": 44}, mirrors=False)]
CLOSE = [thing["id"] for thing in props if thing["id"] not in ("works", "perch")]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road")]
styles = {**made.ALL, "hanging": made.rope_bridge(-4, -17, 1)}


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 32,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": sx + .5, "y": FLOOR + 1, "z": sz + .5}, "yaw": 180, "protection": [{"points": [[sx - 11, sz - 9], [sx + 11, sz - 9], [sx + 11, sz + 8], [sx - 11, sz + 8]]}],
                "house": {"wings": [{"corners": [[sx - 8, sz - 6], [sx + 8, sz + 6]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "destroyables": [{"owner": "red", "name": f"Red {name} Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": x, "y": FLOOR + 1, "z": z}, "height": {"over": 3}} for name, (x, z) in (("West", WEST), ("East", EAST))],
    "build": {"maxHeight": CEILING, "areas": []},
    "observer": {"point": {"x": 71, "y": 45, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 70, "y": 46, "z": -3}, "facing": "south"}, {"point": {"x": 70, "y": 46, "z": 3}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "granite", "biome": {"kind": "solid", "id": 1}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
