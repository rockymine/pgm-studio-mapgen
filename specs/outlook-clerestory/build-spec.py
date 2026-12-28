#!/usr/bin/env python3
"""Clerestory: four teams in a church without a roof, a quarter turned about 0, 0.

Red holds the south east. Its quarter is a ring round a hole: the chapel the team spawns in on the outer corner, a garden to each side, and the
chapel of the wool on the inner corner, which is reached from the gardens alone. Four naves lie on the axes and lead to the crossing in the
middle. Between the wool and everything it faces hangs a corner of church windows over the void, taller than anyone may build.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE]
import made  # noqa: E402

GROUND, CHOIR, MIDDLE = 12, 14, 15                                                         # top courses: gardens and naves, the wool, the crossing
CEILING = 34


# ---------------------------------------------------------------- the ground

def slab(name, x0, x1, z0, z1, theme, height=GROUND, points=None):
    """A piece of ground from x0 to x1 and z0 to z1, the last ones past its edge; `points` tilts it."""
    corners = [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]
    if points:
        return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "theme": theme, "vertices": corners, "points": [[x, z, y + 1] for x, z, y in points]}
    return {"id": name, "type": "rectangle", "operation": "add", "floor": 0, "theme": theme, "min_x": x0, "max_x": x1, "min_z": z0, "max_z": z1, "height": height + 1}


shapes = [
    slab("court", 45, 66, 45, 66, "garth"),
    slab("garden-east", 45, 63, 18, 45, "garth"), slab("garden-south", 18, 45, 45, 63, "garth"),
    *[slab(f"step-east-{n}", x, end, 20, 33, "tiled", CHOIR - n) for n, (x, end) in enumerate(((32, 36), (36, 40), (40, 45)))], *[slab(f"step-south-{n}", 20, 33, z, end, "tiled", CHOIR - n) for n, (z, end) in enumerate(((32, 36), (36, 40), (40, 45)))],
    slab("choir", 18, 32, 18, 32, "tiled", CHOIR),
    slab("nave", 30, 66, -8, 8, "garth"),
    *[slab(f"apron-{n}", x, end, -8, 8, "tiled", MIDDLE - 1 - n) for n, (x, end) in enumerate(((11, 13), (13, 16), (16, 19)))],
]
centre = [slab("crossing", -11, 11, -11, 11, "tiled", MIDDLE)]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [*shapes, *centre], "groups": [
    {"id": "quarter", "name": "Quarter", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}, {"id": "middle", "name": "Middle", "mirrors": False, "shapeIds": ["crossing"]}]}}]}
modifiers = []


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


STONE, ANDESITE, GRASS, DIRT, BRICK, CARVED = solid(1), solid(1, 5), solid(2), solid(3), solid(98), solid(98, 3)
CLAY, BROWN, CREAM, COBBLE = solid(172), solid(159, 12), solid(159, 0), solid(4)
FOOT = bands("height", (STONE, 5), (COBBLE, 1), (ANDESITE, 4), (COBBLE, 1), (STONE, 40))
OFF = {"enabled": False}
THEMES = {
    "garth": {"surface": {"material": bands("depth", (GRASS, 1), (DIRT, 2)), "depth": 3}, "wall": FOOT, "fill": FOOT, "rim": OFF},
    "tiled": {"surface": {"material": CLAY, "depth": 1}, "wall": FOOT, "fill": FOOT, "rim": OFF},
}
TILE = {"kind": "checker", "size": 1, "even": CLAY, "odd": BROWN}


def box(x0, x1, z0, z1):
    """A rectangle whose last column is x1 and whose last row is z1."""
    return {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def field(name, x0, x1, z0, z1, inner=TILE, frame=BROWN, line=CREAM, path=False):
    """A floor in square rings: a frame, a line and a field, so that no pattern runs over its edge."""
    label = {"label": "path"} if path else {}
    return [{"id": f"{name}-frame", "material": frame, "outline": box(x0, x1, z0, z1), **label}, {"id": f"{name}-line", "material": line, "outline": box(x0 + 1, x1 - 1, z0 + 1, z1 - 1), **label},
            {"id": f"{name}-field", "material": inner, "outline": box(x0 + 2, x1 - 2, z0 + 2, z1 - 2), **label}]


def leaves(name, r, material):
    """Four round leaves about the middle of the crossing."""
    outline = [[math.cos(a) * r * (1 + .42 * abs(math.cos(2 * a)) ** .7), math.sin(a) * r * (1 + .42 * abs(math.cos(2 * a)) ** .7)] for a in (math.tau * k / 64 for k in range(64))]
    return {"id": name, "material": material, "outline": {"type": "polygon", "vertices": outline}, "mirror": False}


AIR = {"kind": "blocks", "blocks": ["air"]}
ON = lambda *blocks: [AIR, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}
SHARE = lambda part: {"kind": "cell", "to": part}
FLAT = {"kind": "slope", "to": 34}
TINT = lambda block: {"kind": "teamTint", "blockId": block, "neutral": solid(block)}
paint = [
    *field("court-walk", 45, 62, 45, 62, inner=CLAY),
    *field("walk-east", 51, 56, 19, 44), *field("walk-south", 19, 44, 51, 56),
    *field("choir-floor", 18, 31, 18, 31), *field("nave-walk", 30, 65, -3, 2, path=True),
    *[{"id": f"tread-east-{n}", "material": solid(108, 1), "outline": box(x, x, 20, 32)} for n, x in enumerate((35, 39))], *[{"id": f"tread-south-{n}", "material": solid(108, 3), "outline": box(20, 32, z, z)} for n, z in enumerate((35, 39))],
    {"id": "crossing-frame", "material": BROWN, "outline": box(-11, 10, -11, 10)}, {"id": "crossing-line", "material": CREAM, "outline": box(-10, 9, -10, 9)}, {"id": "crossing-field", "material": CLAY, "outline": box(-9, 8, -9, 8)},
    *[{key: value for key, value in leaves(name, r, material).items() if key != "mirror"} for name, r, material in (("leaf-frame", 6.2, CREAM), ("leaf-field", 5.3, BROWN), ("leaf-heart", 3.1, CREAM), ("leaf-eye", 2.2, CLAY))],
    *[{"id": f"glass-{name}", "material": TINT(95), "masks": [{"kind": "blocks", "of": name, "parts": ["pane"]}]} for name in ("window", "chapel", "choir-chapel")],
    *[{"id": f"cloth-{name}", "material": TINT(35), "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in ("chapel", "choir-chapel")],
    {"id": "tall-grass", "material": solid(31, 1), "masks": [*ON("grass block"), NOISE(5, .5, 2), SHARE(.3)]},
    {"id": "blooms", "material": {"kind": "cell", "seed": 3, "cellSize": 1, "jitter": 0, "palette": [solid(38, 8), solid(38, 3), solid(38, 6)]}, "masks": [*ON("grass block"), NOISE(6, .6, 9), SHARE(.4)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


styles = made.ALL
SPAWN, WOOL = (56, 56), (25, 25)
BUILT = [recipe("chapel", *SPAWN, "chapel-spawn", room="spawn-red"), recipe("choir-chapel", *WOOL, "chapel-wool", room="wool-red"), recipe("window", 14, 14, height={"at": 3}), recipe("vault", 0, 0, "crossing", height={"at": MIDDLE + 1}, mirrors=False)]
STEPS = [recipe(f"apron-{n}", x, -8, "tread-nave", height={"at": y}) for n, (x, y) in enumerate(((11, 15), (13, 14), (16, 13)))]
GARDEN = [*row("tree", ("cypress", "cypress-low"), ((60, 21), (47, 39), (21, 60), (39, 47), (47, 21, 90), (21, 47, 90), (63, 6, 180), (63, -7, 180))),
          *row("roses", "roses", ((48, 24, 90), (24, 48))), *STEPS]
NAVE = [recipe("tomb-0", 33, 5, "tomb"), recipe("tomb-1", 49, -7, "tomb"), recipe("screen-0", 48, 6, "screen"), recipe("screen-1", 34, -6, "screen")]
LAMPS = row("candle", "candle", ((50, 19), (57, 19), (19, 50), (19, 57), (45, 6), (45, -7), (31, 6), (31, -7)))
props = [*BUILT, *GARDEN, *NAVE, *LAMPS, recipe("rose", 0, 0, height={"at": 46}, mirrors=False)]
CLOSE = [thing["id"] for thing in props if thing["id"] not in ("chapel", "choir-chapel", "rose")]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("prop back from house", "prop off object", "prop back from road")]


# ---------------------------------------------------------------- how it is played

def region(x0, z0, x1, z1):
    return [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}]


def zone(x0, z0, x1, z1):
    """A build area and its three turned copies."""
    corners = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for _ in range(4):
        yield {"points": [list(at) for at in corners]}
        corners = [(-z, x) for x, z in corners]


TEAMS = (("red", "Red"), ("blue", "Blue"), ("yellow", "Yellow"), ("green", "Green"))
intent = {
    "symmetry": {"mode": "rot_90", "centerX": 0, "centerZ": 0},
    "teams": [{"id": name, "name": label, "color": name} for name, label in TEAMS], "maxPlayers": 8,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": 56.5, "y": GROUND + 1, "z": 56.5}, "yaw": 135, "protection": region(45, 45, 65, 65), "house": {"wings": [{"corners": [[50, 50], [62, 62]]}], "style": None, "monuments": [[10, 3], [10, 10], [3, 10]]},
                "doors": [{"edge": "north"}, {"edge": "west"}], "iron": [{"x": 46.5, "y": GROUND + 1, "z": 62.5}]}],
    "wools": [{"id": "wool-red", "owner": "red", "color": "red", "spawn": {"x": 25.5, "y": CHOIR + 1, "z": 25.5}, "protection": region(18, 18, 32, 32), "house": {"wings": [{"corners": [[20, 20], [30, 30]]}], "style": None, "chests": [[3, 1], [9, 1], [1, 3], [1, 9]]}, "doors": [{"edge": "south"}, {"edge": "east"}]}],
    "build": {"maxHeight": CEILING, "areas": [*zone(45, -18, 63, 18), *zone(18, -8, 31, 8)]},
    "observer": {"point": {"x": 0, "y": 47, "z": 0}, "yaw": 135, "signHolders": [{"point": {"x": 0, "y": 48, "z": -5}, "facing": "south"}, {"point": {"x": 0, "y": 48, "z": 5}, "facing": "north"}]},
    "gamemodes": ["ctw"],
}
refinement = {
    "themes": THEMES, "mapTheme": "garth", "biome": {"kind": "solid", "id": 1}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
