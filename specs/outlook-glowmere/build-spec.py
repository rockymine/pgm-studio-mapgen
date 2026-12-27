#!/usr/bin/env python3
"""Glowmere: capture the wool in two caves of glowing mushrooms, each under a lid of rock with a meadow on it.

Half turned about 0, 0. `floor` is one mesh, a bowl whose sides climb to the lid; `lid` hangs over it with holes for the
light and for the way up. One wool lies in the cave, the other on the meadow. Red is north, z < 0.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import showcase  # noqa: E402

FLOOR, MEADOW, WATER = 14, 46, 11                                # top courses
LAKE, PILLARS = (-4, -58, 13), ((-20, -40, 4), (12, -34, 4), (11, -72, 3))     # x, z, radius


# ---------------------------------------------------------------- the cave

def ease(value, low, high):
    share = min(1, max(0, (value - low) / (high - low)))
    return share * share * (3 - 2 * share)


CAVE = [(-46, -14), (-20, -12), (4, -14), (26, -12), (45, -15), (50, -34), (47, -56), (52, -78), (44, -100), (24, -113), (-4, -116), (-28, -112),
        (-46, -99), (-51, -76), (-48, -52), (-52, -32)]


def depth_in(x, z, ring):
    """How far inside a ring a place lies, below nought outside it."""
    held, near = False, 1e9
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
        length = (bx - ax) ** 2 + (bz - az) ** 2
        share = min(1, max(0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / length))
        near = min(near, math.hypot(x - ax - share * (bx - ax), z - az - share * (bz - az)))
    return near if held else -near


SIDES = [(49, 30), *[p for p in CAVE if p[1] < -20], (-49, 30)]                  # the bowl is open to the front


def top(x, z):
    """The cave's floor: a bowl with a lake, whose sides and pillars climb to the lid."""
    height = FLOOR + 1.6 * math.sin(x / 9) + 1.4 * math.cos(z / 11)
    lake = math.hypot(x - LAKE[0], (z - LAKE[1]) * 1.2)
    height = 6 + (height - 6) * ease(lake, LAKE[2] - 6, LAKE[2] + 1)
    height = 15 + (height - 15) * ease(math.hypot(x, z + 95), 13, 19)                    # level under the spawn
    for px, pz, radius in PILLARS:
        height += (MEADOW - 4 - height) * (1 - ease(math.hypot(x - px, z - pz), radius - 1, radius + 4))
    return height + (MEADOW - 4 - height) * (1 - ease(depth_in(x, z, SIDES), 1, 9))


def way(name, radius, theme, *points):
    """A way at stated heights: [x, z, top course]."""
    return {"id": name, "type": "polyline", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "radius": radius,
            "theme": theme, "vertices": [[x, z] for x, z, _ in points], "anchor_heights": [y + 1 for *_, y in points]}


def trail(name, radius, *points):
    """A path on the cave's floor, at the height the floor has there."""
    return way(name, radius, "trail", *((x, z, round(top(x, z), 1)) for x, z in points))


grid = [(x, z) for x in range(-54, 55, 4) for z in range(-120, -7, 4)]
points = [(x, z, top(x, z)) for x, z in grid if depth_in(x, z, CAVE) > -4]
floor = [
    {"id": "cave", "type": "polygon", "operation": "add", "floor": 0, "theme": "cave", "vertices": [list(p) for p in CAVE],
     "points": [[x + .5, z + .5, round(y + 1, 2)] for x, z, y in points]},
    trail("trail-west", 2, (0, -89), (-14, -84), (-25, -72), (-27, -56), (-31, -42), (-27, -28), (-22, -15)),
    trail("trail-east", 2, (0, -89), (13, -87), (21, -76), (22, -62), (31, -52), (30, -38), (20, -26), (18, -15)),
    way("rise", 2.5, "trail", (-12, -90, 15), (-26, -95, 18), (-39, -88, 24), (-42, -74, 31), (-40, -60, 38), (-41, -45, MEADOW), (-38, -40, MEADOW)),
]

# ---------------------------------------------------------------- the meadow over it
LID = [(-50, -22), (-30, -25), (-8, -21), (14, -25), (34, -21), (50, -24), (54, -40), (51, -58), (56, -78), (48, -103), (26, -117), (-4, -120),
       (-30, -116), (-50, -102), (-55, -76), (-52, -54), (-56, -36)]
lid = [
    {"id": "meadow", "type": "polygon", "operation": "add", "floor": MEADOW, "height": 1, "theme": "meadow", "vertices": [list(p) for p in LID]},
    {"id": "well", "type": "ellipse", "operation": "subtract", "center_x": -4, "center_z": -58, "radius": 9, "radius_z": 7, "floor": 0, "height": 60},
    {"id": "gap", "type": "ellipse", "operation": "subtract", "center_x": 27, "center_z": -40, "radius": 6, "radius_z": 5, "floor": 0, "height": 60},
    {"id": "hatch", "type": "polygon", "operation": "subtract", "floor": 0, "height": 60,
     "vertices": [[-46, -74], [-37, -74], [-36, -44], [-45, -43]]},
]


def layer(name, shapes, **rest):
    return {"id": name, "name": name.capitalize(), "base_y": 0, **rest, "layout": {"shapes": shapes, "groups": [
        {"id": f"{name}-side", "name": "One side", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}


layout = {"layers": [layer("floor", floor), layer("lid", lid, underside={"edge": 4, "taper": 0.1, "undulation": 4, "seed": 3})]}


# ---------------------------------------------------------------- what it is made of

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


STONE, ANDESITE, COBBLE, GRAVEL = solid(1), solid(1, 5), solid(4), solid(13)
GRASS, DIRT, COARSE, MYCELIUM, PODZOL = solid(2), solid(3), solid(3, 1), solid(110), solid(3, 2)
ROCK = cell(4, 5, STONE, ANDESITE, STONE, rise=1)
SOIL = bands("depth", (cell(8, 5, MYCELIUM, MYCELIUM, PODZOL), 1), (DIRT, 2))
THEMES = {
    "cave": {"surface": {"material": bands("slope", (SOIL, 34), (cell(6, 3, GRAVEL, ANDESITE), 10), (ROCK, 46)), "depth": 3},
             "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
    "trail": {"surface": {"material": cell(11, 2, GRAVEL, COARSE, COBBLE), "depth": 1}, "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
    "meadow": {"surface": {"material": bands("depth", (GRASS, 1), (DIRT, 2)), "depth": 3}, "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
}


# ---------------------------------------------------------------- the mushrooms

def mushroom(tall, reach, cap, light=(169, 0), droop=2):
    """A mushroom whose cap is a flat dome with a lit underside; its stem stands on y 0."""
    stem, dome, glow = {}, {}, {}
    thick = 1 if tall > 9 else 0
    for y in range(tall):
        for x in range(-thick, thick + 1):
            for z in range(-thick, thick + 1):
                if abs(x) + abs(z) <= thick or y < 2:
                    stem[x, y, z] = (99, 15)
    for x in range(-reach, reach + 1):
        for z in range(-reach, reach + 1):
            away = math.hypot(x, z)
            if away <= reach + .3:
                y = tall + round(droop * (1 - (away / reach) ** 2) * 1.4) - (1 if away > reach - 1 else 0)
                for down in range(3 if away > reach - 2 else 1):
                    dome[x, y - down, z] = cap
                if away < reach - 1.2:
                    for fill in range(tall - 1, y):
                        dome[x, fill, z] = light if (x + 2 * z) % 5 == 0 and fill == tall - 1 else cap
                        if dome[x, fill, z] == light:
                            glow[x, fill, z] = light
    dome = {at: block for at, block in dome.items() if at not in glow}
    stem = {at: block for at, block in stem.items() if at not in glow and at not in dome}
    return {"kind": "recipe", "label": "object", "parts": [{"name": name, "blocks": [[*at, *block] for at, block in sorted(blocks.items())]}
                                                           for name, blocks in (("stem", stem), ("cap", dome), ("light", glow))]}


TREES = showcase.trees()
styles = {"giant": mushroom(17, 8, (100, 14), droop=3), "tall": mushroom(13, 6, (99, 14)), "squat": mushroom(6, 4, (100, 14)),
          "small": mushroom(4, 3, (99, 14), droop=1),
          "rock": {"kind": "boulder", "form": "angular", "size": 2.2, "rock": cell(51, 2, STONE, ANDESITE)}}
props = [{"id": "mere", "kind": "fluid", "fluid": "water", "shape": "basin", "level": WATER, "layer": "floor",
          "outline": {"type": "ellipse", "center_x": LAKE[0], "center_z": LAKE[1], "radius": 16, "radius_z": 14}}]
GROVE = [("giant", -16, -68), ("giant", 18, -44), ("tall", -36, -66), ("tall", 27, -90), ("tall", -4, -34), ("tall", -36, -32), ("tall", 37, -44),
         ("squat", -20, -58), ("squat", 14, -62), ("squat", -12, -24), ("squat", 26, -24), ("small", -10, -38), ("small", 13, -80), ("small", 34, -82),
         ("small", -27, -84), ("small", 10, -28)]
props += [{"id": f"{style}-{n}", "kind": "recipe", "style": style, "x": x, "z": z, "turn": 90 * (n % 4), "layer": "floor"} for n, (style, x, z) in enumerate(GROVE)]
props += [{"id": f"rock-{n}", "kind": "boulder", "style": "rock", "x": x, "z": z, "turn": 90 * (n % 4), "layer": "lid"}
          for n, (x, z) in enumerate(((-24, -34), (10, -40), (40, -92)))]
props.append({"id": "grass", "kind": "flora", "layer": "lid", "outline": {"type": "polygon", "vertices": [list(p) for p in LID]},
              "spec": {"coverage": 0.2, "scale": 9, "fernShare": 0.1, "flowerShare": 0.12}})

# ---------------------------------------------------------------- how it is played


def ring(x0, z0, x1, z1):
    return [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}]


intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"team": "red", "layer": "floor", "point": {"x": 0.5, "y": 16, "z": -96.5}, "yaw": 0, "protection": ring(-8, -103, 9, -87),
                "house": {"wings": [{"corners": [[-4, -101], [4, -93]]}]}, "doors": [{"edge": "south"}]}],
    "wools": [
        {"owner": "red", "color": "orange", "layer": "floor", "spawn": {"x": 34.5, "y": 16, "z": -67.5}, "protection": ring(29, -73, 40, -62)},
        {"owner": "red", "color": "magenta", "layer": "lid", "spawn": {"x": -13.5, "y": 48, "z": -87.5}, "protection": ring(-20, -94, -7, -81)},
    ],
    "build": {"areas": ring(-44, -26, 44, 26)},
    "observer": {"point": {"x": 72, "y": 60, "z": 0}, "yaw": 90},
}
refinement = {
    "themes": THEMES, "mapTheme": "cave", "biome": {"kind": "solid", "id": 29}, "modifiers": [], "paint": [],
    "dressing": {"styles": styles, "props": props},
    "roomStyles": {"spawn": {"library": "spruce-roofed-white-clay-cottage"}, "wool": {"library": "dark-oak-quay-warehouse"}},
    "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
if "--count" in sys.argv:
    print(len(points), "mesh points")
