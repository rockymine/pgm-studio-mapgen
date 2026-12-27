#!/usr/bin/env python3
"""Interloper: destroy the core between two long asteroids, with loose rocks to cross on and a station at either side.

The board is its own half turn about 0, 0. Everything is written for the red team, whose rock lies at z > 0. The rock is a long lens that climbs
from its west end to its east end, and what hangs under it is the studio's underside.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "sculpt")]
import layers as sculpt  # noqa: E402
import made  # noqa: E402

MIDDLE, LONG, WIDE, LEAN = (0, 52), 74, 25, math.radians(8)                             # the long rock: its centre, its two reaches and the way it lies
LEVEL, CLIMB = 42, 9                                                                    # the top course at its centre, and what an end adds or takes
WEST, EAST, SPAWN = (-33, 43), (32, 51), (0, 65)
CRATERS = ((*WEST, 13, 4), (13, 40, 7, 2.5), (-17, 70, 7, 2.5), (-56, 40, 7, 3), (54, 67, 8, 3), (50, 48, 6, 2), (-9, 37, 5, 2))


def smooth(low, high, value):
    t = max(0, min(1, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def along(x, z):
    """A place measured along the long rock and across it."""
    a, b = x - MIDDLE[0], z - MIDDLE[1]
    return a * math.cos(LEAN) + b * math.sin(LEAN), -a * math.sin(LEAN) + b * math.cos(LEAN)


def height(x, z):
    """The top course of the long rock: it leans, falls off at its flanks and is pitted, and lies level where a goal or a cabin stands."""
    u, v = along(x, z)
    ground = LEVEL + CLIMB * u / LONG - 8 * (1 - math.sqrt(max(0, 1 - min(1, (u / LONG) ** 2 + (v / WIDE) ** 2) * .96)))
    ground += 1.1 * math.sin(x / 7 + 1) * math.cos(z / 6) + .7 * math.sin((x - 2 * z) / 9)
    for a, b, reach, deep in CRATERS:
        far = math.hypot(x - a, z - b) / reach
        ground += -deep * max(0, 1 - far ** 2) * 1.2 + deep * .45 * math.exp(-((far - 1.1) / .22) ** 2)
    for (a, b), reach in ((WEST, 5), (EAST, 6), (SPAWN, 11)):
        flat = LEVEL + CLIMB * along(a, b)[0] / LONG - (5 if (a, b) == WEST else 1)
        near = smooth(reach + 6, reach, math.hypot(x - a, z - b))
        ground += (flat - ground) * near
    return ground


def outline(at, long, wide, lean, seed, points=72):
    """The rim of a rock: an ellipse whose reach wanders."""
    out = []
    for n in range(points):
        turn = math.tau * n / points
        reach = 1 + .05 * math.sin(3 * turn + seed) + .035 * math.sin(7 * turn + 2 * seed) + .02 * math.sin(13 * turn + 3 * seed)
        a, b = long * reach * math.cos(turn), wide * reach * math.sin(turn)
        out.append([round(at[0] + a * math.cos(lean) - b * math.sin(lean), 1), round(at[1] + a * math.sin(lean) + b * math.cos(lean), 1)])
    return out


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}}


DUST, RUST, BROWN, UMBER, SLATE, PINK = solid(159, 8), solid(172), solid(159, 12), solid(159, 7), solid(159, 9), solid(159, 0)
STONE, ANDESITE, COAL, IRON_ORE, ICE = solid(1), solid(1, 5), solid(173), solid(15), solid(174)

def slice_of(rim, low, high):
    """The part of an outline between two values of x."""
    for bound, side in ((low, 1), (high, -1)):
        kept = []
        for a, b in zip(rim, rim[1:] + rim[:1]):
            into, out_of = side * (a[0] - bound) >= 0, side * (b[0] - bound) >= 0
            if into:
                kept.append(a)
            if into != out_of:
                kept.append([bound, round(a[1] + (b[1] - a[1]) * (bound - a[0]) / (b[0] - a[0]), 2)])
        rim = kept
    return rim


def long_rock():
    """The long rock in slices along x. A shape has one floor, and what hangs under it hangs only where that floor is near its top.

    A mesh is drawn down to the floor of a mesh beside it, so a strip one block wide stands between two slices at the height of the ground."""
    rim, out = outline(MIDDLE, LONG, WIDE, LEAN, 2), []
    for n, low in enumerate(range(-80, 80, 10)):
        part = slice_of(rim, low + 1, low + 10)
        if len(part) >= 3:
            floor = math.floor(min(height(x, z) for x, z in part)) - 1
            out.append({"id": f"long-rock-{n}", "type": "polygon", "operation": "add", "floor": floor, "theme": "rust", "vertices": part,
                        "points": [[x, z, round(max(1, height(x, z) + 1 - floor), 2)] for x in range(low - 3, low + 15, 2) for z in range(14, 92, 2)]})
        cut = [z for x, z in slice_of(rim, low, low + 1)]
        if len(cut) < 3:
            continue
        run = []
        for z in range(math.ceil(min(cut)), math.floor(max(cut)) + 1):
            top = round(height(low + .5, z + .5)) if z < math.floor(max(cut)) else None
            if run and run[2] != top:
                out.append({"id": f"seam-{n}-{len(out)}", "type": "rectangle", "operation": "add", "floor": run[2] - 2, "height": 3, "theme": "rust",
                            "min_x": low, "max_x": low + 1, "min_z": run[0], "max_z": z})
                run = []
            run = run or [z, z, top]
    return out


def step(name, at, long, wide, lean, top, seed):
    """A loose rock players cross on."""
    points = []
    for x in range(round(at[0] - long) - 4, round(at[0] + long) + 5, 2):
        for z in range(round(at[1] - long) - 4, round(at[1] + long) + 5, 2):
            a, b = x - at[0], z - at[1]
            far = min(1, ((a * math.cos(lean) + b * math.sin(lean)) / long) ** 2 + ((-a * math.sin(lean) + b * math.cos(lean)) / wide) ** 2)
            points.append([x, z, round(5 + 1.2 * math.sin(x / 4 + seed) * math.cos(z / 4) - 4 * far ** 2, 2)])
    return {"id": name, "type": "polygon", "operation": "add", "floor": top - 4, "theme": "slate", "vertices": outline(at, long, wide, lean, seed, 36), "points": points}


# ---------------------------------------------------------------- what flies

LOOSE = [((-70, 47, 6), (9, 6, 7), 3, "rust"), ((-16, 56, 20), (4, 3, 5), 5, "slate"), ((24, 22, 5), (6, 4, 5), 6, "slate"), ((58, 58, 22), (7, 5, 6), 8, "slate"), ((-52, 18, 20), (5, 5, 4), 9, "ice"),
         ((10, 62, 100), (6, 5, 7), 11, "slate"), ((-74, 66, 88), (7, 5, 6), 12, "rust"), ((78, 26, 94), (9, 7, 8), 13, "slate"), ((-98, 34, 52), (7, 6, 8), 14, "ice"), ((96, 74, 62), (6, 5, 6), 15, "rust"),
         ((-30, 14, 104), (7, 5, 6), 16, "slate"), ((36, 74, 40), (4, 3, 4), 18, "ice"), ((-88, 72, 24), (5, 4, 5), 19, "slate"), ((66, 12, 40), (6, 5, 5), 20, "rust"), ((-6, 30, 108), (3, 3, 3), 21, "ice")]
KINDS = {"rust": cell(31, 4, DUST, BROWN, RUST, UMBER, rise=3), "slate": cell(32, 4, ANDESITE, SLATE, STONE, SLATE, rise=3), "ice": cell(33, 4, ICE, solid(80), ICE, solid(159, 3), rise=3),
         "hull": solid(155), "steel": solid(42), "orange": solid(159, 1), "window": solid(95, 11), "lamp": solid(152), "panel": solid(22),
         "cream": solid(24, 2), "amber": solid(172), "sand": solid(121), "steelring": solid(42)}
KINDS["planet-rust"] = solid(159, 1)


def flying(name, voxels, mirrors=True):
    """A model of blocks as layers of one drawn object, each shape in the material its block names."""
    out = sculpt.compile_layers(voxels, prefix=f"{name}-", layer_prefix=f"{name}-", mirrors=mirrors, thing=name)
    for held in out:
        for shape in held["layout"]["shapes"]:
            shape["material"] = KINDS[shape.pop("theme")]
            shape.pop("keepClear")
    return out


rocks = {}
for place in LOOSE:
    rocks.update(made.rock(*place))
giant = {at: "planet-rust" if name == "rust" else name for at, name in made.planet((0, 112, 0)).items()}
station = made.station((118, 50, 0))
TINT = {"kind": "teamTint", "blockId": 159, "neutral": PINK}
CABIN = round(LEVEL + CLIMB * along(*SPAWN)[0] / LONG - 1)                              # the course the cabin's floor lies in


def slab(name, x0, z0, x1, z1, floor, high, material):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": high, "material": material}


def ground(name, shapes, **underside):
    return {"id": name, "name": name.capitalize(), "base_y": 0, "underside": underside, "layout": {"shapes": shapes, "groups": [{"id": f"{name}-all", "name": "All", "mirrors": True, "shapeIds": [s["id"] for s in shapes]}]}}


colours = [slab("band-back", -3, 71, 3, 72, CABIN + 5, 1, TINT), slab("band-west", -7, 62, -6, 68, CABIN + 5, 1, TINT), slab("band-east", 6, 62, 7, 68, CABIN + 5, 1, TINT), slab("mat", -2, 54, 2, 58, CABIN, 1, TINT)]
asteroids = [*long_rock(), step("middle-rock", (0, 0), 17, 12, .5, 37, 1), step("near-rock", (-35, 3), 10, 8, .3, 35, 4), step("far-rock", (39, 14), 9, 8, 1.2, 38, 6)]
layout = {"things": [{"id": name, "name": name.capitalize(), "kind": "object"} for name in ("rocks", "station", "planet", "colours")], "layers": [
    ground("asteroids", asteroids, edge=4, taper=.85, undulation=4, seed=7),
    *flying("rocks", rocks), *flying("station", station), *flying("planet", giant, False),
    {"id": "colours", "name": "Colours", "base_y": 0, "thing": "colours", "layout": {"shapes": colours, "groups": [{"id": "colours-all", "name": "All", "mirrors": True, "shapeIds": [s["id"] for s in colours]}]}},
]}

DEEP = cell(12, 7, UMBER, BROWN, UMBER, BROWN, rise=4)
THEMES = {
    "rust": {"surface": {"material": bands("slope", (cell(3, 7, DUST, DUST, RUST, DUST), 30), (cell(4, 5, BROWN, RUST), 14), (DEEP, 50)), "depth": 2}, "wall": DEEP, "fill": DEEP, "rim": {"enabled": False}},
    "slate": {"surface": {"material": cell(6, 4, ANDESITE, STONE, SLATE), "depth": 2}, "wall": cell(7, 5, SLATE, ANDESITE, SLATE, rise=3), "fill": cell(7, 5, SLATE, ANDESITE, SLATE, rise=3), "rim": {"enabled": False}},
}


def round_(x, z, wide, deep=None):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep or wide}


def line(radius, *points, seed=2, share=.25):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": 8, "share": share, "seed": seed}, "vertices": [[x, z] for x, z in points]}


GENTLE = {"kind": "slope", "to": 34}
paint = [
    {"id": "pale-dust", "material": cell(41, 3, PINK, DUST, PINK), "outline": {"type": "polygon", "vertices": outline(MIDDLE, LONG, WIDE, LEAN, 2)}, "masks": [GENTLE, {"kind": "noise", "seed": 5, "scale": 12, "from": .62}]},
    *[{"id": f"rays-{n}", "material": PINK, "outline": round_(a, b, reach * 1.7), "masks": [GENTLE, {"kind": "noise", "seed": 60 + n, "scale": 3, "from": .68}]} for n, (a, b, reach, _) in enumerate(CRATERS)],
    *[{"id": f"crater-{n}", "material": cell(42, 4, BROWN, UMBER, BROWN), "outline": round_(a, b, reach * .8), "masks": []} for n, (a, b, reach, _) in enumerate(CRATERS)],
    {"id": "track-west", "material": cell(43, 2, RUST, DUST, RUST), "outline": line(1.6, (0, 53), (-12, 48), (-24, 49), (-33, 43), seed=3), "masks": [{"kind": "slope", "to": 50}]},
    {"id": "track-east", "material": cell(43, 2, RUST, DUST, RUST), "outline": line(1.6, (0, 53), (12, 51), (22, 54), (32, 51), seed=5), "masks": [{"kind": "slope", "to": 50}]},
    {"id": "pad-edge", "material": solid(159, 1), "outline": round_(*SPAWN, 11), "masks": [GENTLE]},
    {"id": "pad", "material": cell(44, 4, SLATE, ANDESITE), "outline": round_(*SPAWN, 10), "masks": [GENTLE]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


props = [
    recipe("lander", *SPAWN, room="spawn-red", height={"at": CABIN + 1}), recipe("greenhouse", -20, 58, turn=90), recipe("drill", -54, 48), recipe("dish", 52, 59),
    recipe("panels-a", 18, 70, "panels"), recipe("panels-b", 34, 72, "panels"), recipe("rover", 14, 48, turn=90), recipe("crates-a", -15, 41, "crates"), recipe("crates-b", 43, 44, "crates", turn=90),
    recipe("crystal-a", -46, 57, "crystal-tall"), recipe("crystal-b", 14, 38, "crystal-low"), recipe("crystal-c", -62, 36, "crystal-tall", turn=90), recipe("crystal-d", 63, 56, "crystal-low", turn=180),
    recipe("crystal-e", 5, 4, "crystal-low", turn=90),
]
placement = [{"id": "prop off drawn object", "for": [thing["id"] for thing in props], "masks": []}]
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}], "maxPlayers": 16,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": 0, "y": CABIN + 1, "z": SPAWN[1]}, "yaw": 180, "doors": [{"edge": "north"}],
                "protection": [{"points": [[-8, 57], [8, 57], [8, 73], [-8, 73]]}], "house": {"wings": [{"corners": [[-6, 59], [5, 70]]}], "style": None}}],
    "cores": [{"owner": "red", "name": name, "anchor": {"x": x, "z": z}, "lava": 3, "lavaHeight": 3, "height": {"over": 6}} for name, (x, z) in (("West Core", WEST), ("East Core", EAST))],
    "build": {"maxHeight": 66, "areas": [{"points": [[-82, -84], [82, -84], [82, 84], [-82, 84]]}],              # over the rocks too: PGM reads ground with nothing at y 0 as void
              "holes": [{"points": [[-8, 57], [8, 57], [8, 73], [-8, 73]]}]},
    "observer": {"point": {"x": 0, "y": 123, "z": 0}, "yaw": 180, "signHolders": [{"point": {"x": 0, "y": 123, "z": -3}, "facing": "south"}, {"point": {"x": 0, "y": 123, "z": 3}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "rust", "biome": {"kind": "solid", "id": 1}, "modifiers": [], "paint": paint,
    "dressing": {"styles": dict(made.ALL), "props": props, "placement": placement}, "roomStyles": {"spawn": None}, "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
