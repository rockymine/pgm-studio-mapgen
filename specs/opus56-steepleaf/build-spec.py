"""Steepleaf: a rock tea valley between red cliffs. Writes the layout, the intent and the refinement beside itself.

Every shape and prop is stated for the north team, and the half turn about 0, 0 lays the south team's.
"""
import json
import os
import random
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BASE = os.path.basename(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

GARDEN = 24   # thickness of the lower garden, whose top block is y 23
BENCH = 28    # the upper bench, four blocks over the garden
TREAD = {"kind": "solid", "id": 24, "data": 2}
TEA = {"kind": "solid", "id": 18, "data": 4}

# --- the land -----------------------------------------------------------------------------------------------------

WEST = [(-10, -36), (-16, -42), (-24, -47), (-34, -52), (-44, -51), (-54, -53), (-64, -49), (-72, -45), (-82, -40),
        (-90, -37), (-98, -30), (-105, -23), (-110, -14), (-113, -5)]
EAST = [(-10, 36), (-15, 41), (-24, 46), (-32, 49), (-43, 47), (-52, 45), (-62, 43), (-72, 38), (-82, 38), (-91, 36),
        (-98, 30), (-105, 17), (-111, 8)]


def roughen(shore, seed):
    """The shore with a point every four blocks, each but the stated ones pushed in or out by up to two blocks."""
    draw, points = random.Random(seed), []
    for (z0, x0), (z1, x1) in zip(shore, shore[1:]):
        points.append((z0, x0))
        steps = (z0 - z1) // 4
        for i in range(1, steps):
            t = i / steps
            points.append((round(z0 + (z1 - z0) * t), round(x0 + (x1 - x0) * t) + draw.choice([-2, -1, 1, 2])))
    return [*points, shore[-1]]


WEST, EAST = roughen(WEST, 2), roughen(EAST, 7)
LAND = [[x, z] for z, x in WEST] + [[x, z] for z, x in reversed(EAST)]


def coast(z):
    """The west shore's x at a z between two of its points."""
    for (z0, x0), (z1, x1) in zip(WEST, WEST[1:]):
        if z1 <= z <= z0:
            return x0 + (x1 - x0) * (z0 - z) / (z0 - z1)
    raise ValueError(z)


# --- the tea terraces: four steps of two blocks, narrowing toward both ends of the hill ----------------------------

TERRACE_ROWS = [-24, -30, -36, -42, -48, -54, -60, -65]
TERRACE_WIDTHS = [
    [5, 13, 18, 20, 20, 20, 13, 5],
    [0, 8, 13, 16, 16, 16, 9, 0],
    [0, 0, 8, 12, 11, 12, 5, 0],
    [0, 0, 4, 9, 9, 7, 0, 0],
]


def terrace(step):
    rows = [(z, w) for z, w in zip(TERRACE_ROWS, TERRACE_WIDTHS[step])]
    inner = [[round(coast(z) + w), z] for z, w in rows if w]
    shore = [[x, z] for z, x in WEST if inner[-1][1] < z < inner[0][1]]
    ends = [[round(coast(z)), z] for z in (inner[0][1], inner[-1][1])]
    return [ends[0], *inner, ends[1], *reversed(shore)]


def level(name, points, height, **more):
    return {"id": name, "type": "polygon", "operation": "add", "vertices": points, "floor": 0, "height": height,
            "height_mode": "level", "skirt": 0, **more}


def stair(name, foot, head, low, high):
    """A flight from its two foot corners to its two head corners."""
    return {"id": name, "type": "polygon", "operation": "add", "override": True, "vertices": [*foot, *head],
            "floor": 0, "height": high, "anchor_heights": [low, low, high, high], "height_mode": "level", "skirt": 0,
            "keepClear": True, "material": TREAD}


BENCH_EDGE = [[-45, -74], [-39, -73], [-31, -71], [-22, -74], [-14, -72], [-10, -68], [2, -68], [7, -66], [9, -55],
              [14, -49], [31, -48], [36, -52], [44, -53]]
LEDGE_EDGE = [[-46, -70], [-39, -69], [-31, -67], [-21, -70], [-14, -68], [-10, -64], [2, -64], [4, -65], [5, -55],
              [11, -46], [32, -44], [38, -48], [45, -49]]
UPLAND = [[x, z] for z, x in EAST if z < -53] + [[x, z] for z, x in reversed(WEST) if z < -74]
MIDDLE = [[x, z] for z, x in EAST if z < -49] + [[x, z] for z, x in reversed(WEST) if z < -70]


def court(name, x, z, height):
    """A paved floor of 13 by 13 blocks with cut corners, its middle block at x, z."""
    ring = [(-6, -3), (-3, -6), (4, -6), (7, -3), (7, 4), (4, 7), (-3, 7), (-6, 4)]
    return level(name, [[x + a, z + b] for a, b in ring], height, theme="court")


def hedge(name, points, radius=1):
    """A row of tea, one block high, laid over whatever ground it runs on."""
    return {"id": name, "type": "polyline", "operation": "add", "vertices": points, "radius": radius, "floor": 0,
            "height": 1, "height_mode": "drape", "material": TEA, "keepClear": True}


def terrace_hedges(step):
    """The tea of one terrace, three blocks in from its wall and open where the pickers' stair climbs."""
    rows = [(z, round(coast(z) + w) - 3) for z, w in zip(TERRACE_ROWS, TERRACE_WIDTHS[step]) if w > 4]
    south = [[x, z] for z, x in rows if z >= -36]
    north = [[x, z] for z, x in rows if z <= -48]
    if step:
        south += [[x, -39] for z, x in rows if z == -42]
    return [hedge(f"tea-row-{step + 1}{side}", row) for side, row in (("a", south), ("b", north)) if len(row) > 1]


LEDGE_TEA = [[[-28, -70], [-22, -72], [-15, -70]], [[4, -67], [6, -64], [7, -55], [11, -49], [17, -47]],
             [[27, -46], [32, -46], [37, -50], [42, -51]]]


def lamp(name, x, z):
    """A post in the team's colour, three blocks high."""
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x, "min_z": z, "max_x": x + 1, "max_z": z + 1,
            "floor": 0, "height": 3, "height_mode": "drape", "keepClear": True,
            "material": {"kind": "teamTint", "blockId": 159, "neutral": {"kind": "solid", "id": 159, "data": 0}}}


LAMPS = [(-9, -58), (0, -58), (17, -39), (26, -39), (-38, -59), (-29, -59), (-26, -12), (-18, -12), (13, -12), (21, -12)]

shapes = [
    {"id": "land", "type": "polygon", "operation": "add", "vertices": LAND, "floor": 0, "height": GARDEN},
    {"id": "ledge", "type": "polygon", "operation": "add", "vertices": LEDGE_EDGE + MIDDLE, "floor": 0,
     "height": BENCH - 2, "theme": "terrace"},
    {"id": "bench", "type": "polygon", "operation": "add", "vertices": BENCH_EDGE + UPLAND, "floor": 0,
     "height": BENCH, "theme": "upland"},
    {"id": "bench-kerb", "type": "polygon", "operation": "add", "floor": 0, "height": BENCH, "theme": "terrace",
     "vertices": BENCH_EDGE[1:-1] + [[x + 2, z - 3] for x, z in reversed(BENCH_EDGE[1:-1])]},
    *[level(f"tea-{i + 1}", terrace(i), GARDEN + 2 * (i + 1), theme="terrace") for i in range(4)],
    stair("main-stair", [[-1, -59], [-7, -59]], [[-7, -69], [-1, -69]], GARDEN, BENCH),
    stair("court-stair", [[25, -40], [19, -40]], [[19, -50], [25, -50]], GARDEN, BENCH),
    stair("west-stair", [[-36, -60], [-30, -60]], [[-30, -73], [-36, -73]], GARDEN, BENCH),
    stair("pickers-stair", [[-28, -46], [-28, -42]], [[-44, -42], [-44, -46]], GARDEN, GARDEN + 8),
    court("withering-floor", -22, -53, GARDEN),
    court("firing-floor", 22, -61, BENCH),
    *[row for step in range(4) for row in terrace_hedges(step)],
    *[hedge(f"nursery-{i + 1}", [[-35, -87 + 4 * i], [-24, -87 + 4 * i]]) for i in range(3)],
    *[hedge(f"ledge-tea-{i + 1}", points, 0.5) for i, points in enumerate(LEDGE_TEA)],
    *[lamp(f"lamp-{i + 1}", x, z) for i, (x, z) in enumerate(LAMPS)],
]
layout = {
    "setup": {"bbox": {"min_x": -80, "max_x": 80, "min_z": -130, "max_z": 130}},
    "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
        "shapes": shapes, "groups": [{"id": "north", "name": "North", "mirrors": True,
                                      "shapeIds": [s["id"] for s in shapes]}]}}],
}

# --- the play -----------------------------------------------------------------------------------------------------

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 20,
    "spawns": [{"id": "spawn", "team": "red", "point": {"x": -4, "y": BENCH, "z": -95}, "yaw": 0,
                "protection": [{"points": [[-14, -102], [6, -102], [6, -78], [-14, -78]]}],
                "doors": [{"edge": "south"}],
                "house": {"wings": [{"corners": [[-12, -100], [3, -89]]}]},
                "iron": [{"x": -11, "y": BENCH, "z": -82}]}],
    "observer": {"point": {"x": 0, "y": 53, "z": 0}, "yaw": 90},
    "destroyables": [
        {"id": f"{team}-{name.lower()}-court", "owner": team, "name": f"{team.title()} {name} Court", "style": "pillar-3",
         "materials": "obsidian", "float": 4, "anchor": {"x": x, "y": y, "z": z}}
        for name, x0, y, z0 in (("Withering", -22, GARDEN, -53), ("Firing", 22, BENCH, -61))
        for team, x, z in (("red", x0, z0), ("blue", -x0 - 1, -z0 - 1))
    ],
    "build": {"areas": [{"id": "gorge", "points": [[-36, -10], [36, -10], [36, 10], [-36, 10]]}]},
}

refinement = {"themes": {}, "created": "2026-12-24", "authors": ["Opus 5.6"]}

sys.dont_write_bytecode = True
import drive  # noqa: E402
import dress  # noqa: E402
import showcase  # noqa: E402

with urllib.request.urlopen(drive.endpoint() + "/room-styles") as answer:
    rows = json.load(answer)
refinement["shell"] = json.loads(next(r["style"] for r in rows if r["name"] == "cyan-roofed-white-clay-house"))
trees = showcase.trees()
dress.dress(refinement, lambda name: trees[name]["style"])

for part, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{part}.json"), "w") as handle:
        json.dump(document, handle, indent=1)
        handle.write("\n")
