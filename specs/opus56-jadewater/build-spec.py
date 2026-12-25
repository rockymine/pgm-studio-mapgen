#!/usr/bin/env python3
"""Jadewater: destroy the monument on rice terraces round a lake, half turned about 0, 0.

Red's land (z > 0) is stated and the studio turns it onto Blue's. Heights are feet levels: the lake's banks at 4, the
front terrace at 12, one level more at each contour toward the back. A terrace is one polygon: its front is a contour
line and its back the coast, so the next terrace lies on top of it.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.basename(HERE)

SHORE, WATER, FRONT = 4, 3, 12


# ---------------------------------------------------------------- the land

# Red's coast, from the north-east corner round the back to the north-west one.
COAST = [(47, 26), (49, 36), (50, 48), (55, 60), (53, 74), (54, 84), (46, 94), (39, 102), (30, 108), (17, 115), (2, 116),
         (-12, 117), (-25, 111), (-36, 107), (-43, 98), (-50, 90), (-56, 79), (-54, 66), (-57, 54), (-51, 42), (-49, 33),
         (-46, 25)]
FACE = [(-38, 21), (-27, 24), (-16, 27), (-5, 24), (6, 23), (18, 27), (29, 23), (39, 22)]


def inside(x, z, ring):
    hit = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az):
            hit = not hit
    return hit


def smooth(points, closed=True, rounds=2):
    """The corners of a ring cut twice, so that a coast is a curve."""
    for _ in range(rounds):
        cut = []
        pairs = list(zip(points, points[1:] + points[:1])) if closed else list(zip(points, points[1:]))
        for (ax, az), (bx, bz) in pairs:
            cut += [(.75 * ax + .25 * bx, .75 * az + .25 * bz), (.25 * ax + .75 * bx, .25 * az + .75 * bz)]
        points = cut
    return [(round(x, 1), round(z, 1)) for x, z in points]


LAND = smooth(COAST + FACE)

# Level, where its front lies in the middle, how far the flanks come forward, how much it winds.
TERRACES = [(13, 35, 3, 1.6), (14, 45, 5, 1.8), (15, 80, 13, 2.0), (16, 85, 22, 2.0), (17, 90, 32, 1.6), (18, 112, 48, 1.2),
            (19, 116, 48, 1.2), (20, 121, 50, 1.2), (21, 127, 53, 1.0)]


def front(level, x):
    _, middle, flank, wind = next(row for row in TERRACES if row[0] == level)
    return middle - flank * (abs(x) / 54) ** 2.2 + wind * math.sin(x / 7.5 + level * 1.9)


def terrace(level, west=-60, east=60):
    line = [(x / 2, front(level, x / 2)) for x in range(2 * west, 2 * east + 1, 5)]
    line = [(x, z) for x, z in line if inside(x, z, LAND)]
    back = [(x, z) for x, z in LAND if z > front(level, x) and z > 26 and west <= x <= east]
    # LAND runs from the east coast round the back to the west one, and the line runs from west to east.
    start = max(range(len(back)), key=lambda i: math.dist(back[i - 1], back[i]))
    ring = line + back[start:] + back[:start]
    return [[round(x, 1), round(z, 1)] for x, z in ring]


shapes = {"lake": [], "land": [], "middle": []}
upper = []


def polygon(group, name, points, height, theme, **rest):
    shapes[group].append({"id": name, "type": "polygon", "operation": "add", "vertices": [list(p) for p in points],
                          "floor": 0, "height": height, "theme": theme, **rest})


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def blob(cx, cz, rx, rz, seed, corners=11, rough=.13):
    ring = []
    for i in range(corners):
        a = 2 * math.pi * i / corners
        r = 1 + rough * math.sin(seed * 2.3 + i * 2.1) + rough * .6 * math.sin(seed + i * 3.7)
        ring.append((cx + rx * r * math.cos(a), cz + rz * r * math.sin(a)))
    return smooth(ring)


def karst(group, name, cx, cz, radius, top, seed, stretch=1.0):
    """A limestone tower: steep flanks in five uneven lifts, turf on its shoulders."""
    for i, (wide, high) in enumerate(((1, .45), (.88, .68), (.74, .85), (.55, .95), (.32, 1))):
        shift = i * .35
        polygon(group, f"{name}-{i + 1}", blob(cx + shift * math.cos(seed), cz + shift * math.sin(seed), radius * wide * stretch,
                                              radius * wide, seed + i * .6), round(top * high), "karst" if i > 2 else "rock")


# The lake fills the valley between the two sides, a bank round it.
LAKE = smooth([(-52, -30), (-54, -14), (-50, 4), (-52, 20), (-50, 34), (50, 38), (52, 30), (54, 14), (50, -4), (52, -20),
               (50, -34), (-50, -38)])
for side, edge in (("west", [p for p in LAKE if p[0] < 0]), ("east", [p for p in LAKE if p[0] > 0])):
    edge = sorted(edge, key=lambda at: at[1])
    polygon("lake", f"lake-{side}-bank", edge + [(round(x * .95, 1), z) for x, z in reversed(edge)], SHORE, "bank")
polygon("lake", "lake", LAKE, SHORE - 2, "bank")

polygon("land", "front", LAND, FRONT, "terrace")
for level, *_ in TERRACES:
    if level < 18:
        polygon("land", f"terrace-{level}", terrace(level), level, "terrace")
    else:                               # behind the spawn the hill parts into two shoulders
        polygon("land", f"terrace-{level}-west", terrace(level, -60, -15), level, "terrace")
        polygon("land", f"terrace-{level}-east", terrace(level, 15, 60), level, "terrace")

# The gorge: a stair from the lake up to the eastern field.
polygon("land", "gorge-landing", rect(5, 18, 14, 28), SHORE, "stair", height_mode="level", skirt=0, keepClear=True)
polygon("land", "gorge-stair", rect(7, 28, 12, 54), 14, "stair", height_mode="level", skirt=0, keepClear=True,
        anchor_heights=[SHORE, SHORE, 14, 14])

# A second stair, up the western terraces.
polygon("land", "west-landing", rect(-23, 17, -14, 29), SHORE, "stair", height_mode="level", skirt=0, keepClear=True)
polygon("land", "west-stair", rect(-21, 29, -16, 48), 14, "stair", height_mode="level", skirt=0, keepClear=True,
        anchor_heights=[SHORE, SHORE, 14, 14])

# Ripe rice, level with the terrace it stands on.
FIELDS = {"ripe-west": (-13, 58, 12, 7), "ripe-east": (22, 71, 8, 5), "ripe-front": (-12, 51, 9, 5)}
for name, (x, z, wide, deep) in FIELDS.items():
    polygon("land", name, rect(x, z, x + wide, z + deep), 14, "field", height_mode="level", skirt=0)

# A paved round under each monument, level with the terrace.
for name, x, z in (("court-west", -29, 56), ("court-east", 28, 53)):
    polygon("land", name, [(round(x + .5 + 5 * math.cos(a * math.pi / 8), 1), round(z + .5 + 5 * math.sin(a * math.pi / 8), 1))
                           for a in range(16)], 14, "court", height_mode="level", skirt=0)

# Limestone: behind the spawn, on both flanks, and two towers out in the lake.
karst("land", "peak-back-west", -33, 103, 11, 46, 1.0)
karst("land", "peak-back-east", 31, 104, 9, 38, 2.2)
karst("land", "peak-back", 2, 118, 5, 31, 3.1, 1.8)
karst("land", "peak-west", -51, 74, 6, 30, 4.4)
karst("land", "peak-east", 49, 70, 8, 41, 5.2)
karst("land", "peak-front-west", -46, 33, 5, 24, 6.3)

# The middle island and, off each front, an islet to bridge by.
polygon("middle", "island", blob(0, 0, 21, 11, 0.0, 12, 0), 11, "terrace")
shapes["middle"][-1]["vertices"] = [list(p) for p in smooth([(-22, -5), (-15, -11), (-4, -9), (7, -11), (17, -9), (22, 5), (15, 11),
                                                             (4, 9), (-7, 11), (-17, 9)])]
polygon("land", "islet", blob(-38, 6, 8, 7, 2.0), 10, "terrace")
karst("land", "islet-peak", -41, 4, 4.4, 27, 2.6)
polygon("land", "island-landing", rect(-34, -4, -28, 4), SHORE, "stair", height_mode="level", skirt=0, keepClear=True)
polygon("land", "island-stair", rect(-28, -3, -14, 3), 11, "stair", height_mode="level", skirt=0, keepClear=True,
        anchor_heights=[SHORE, 11, 11, SHORE])
karst("land", "island-peak", -10, -6, 4.2, 30, 0.7)

# A footbridge over the gorge, level with the terrace on both sides.
upper.append({"id": "gorge-bridge", "type": "rectangle", "operation": "add", "min_x": 7, "max_x": 12, "min_z": 38, "max_z": 41,
              "floor": 12, "height": 1, "material": {"kind": "solid", "id": 5, "data": 5}})


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(palette, size=3, seed=11, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": palette, "rise": rise}


def stack(axis, *bands):
    return {"kind": "banded", "axis": axis, "stack": {
        "bands": [{"material": material, "thickness": thickness} for material, thickness in bands], "ending": "hold"}}


GRASS, DIRT, COARSE, STONE, ANDESITE, COBBLE = solid(2), solid(3), solid(3, 1), solid(1), solid(1, 5), solid(4)
SAND, CLAY, GRAVEL = solid(12), solid(82), solid(13)
LIMESTONE = cell([STONE, ANDESITE, STONE], 4, 5, 5)
SOIL = cell([DIRT, COARSE, DIRT], 3, 6, 2)
TURF = stack("depth", (GRASS, 1), (DIRT, 2))
CLIFF = stack("height", (LIMESTONE, 8), (cell([STONE, COBBLE, ANDESITE], 3, 8, 2), 1), (LIMESTONE, 60))


def theme(surface, depth=1, fill=None):
    return {"surface": {"material": surface, "depth": depth}, "wall": fill or CLIFF, "fill": fill or CLIFF,
            "rim": {"enabled": False}}


THEMES = {
    "terrace": theme(TURF, 3),
    "karst": theme(TURF, 2, LIMESTONE),
    "rock": theme(cell([STONE, ANDESITE, STONE, COBBLE], 3, 5), 1, LIMESTONE),
    "bank": theme(cell([CLAY, SAND, GRAVEL], 4), 2),
    "field": theme(stack("depth", (solid(60, 7), 1), (DIRT, 2)), 3),
    "court": theme(cell([solid(98), solid(98, 1), solid(98, 2), ANDESITE], 2, 17), 1),
    "stair": theme(cell([COBBLE, ANDESITE, STONE], 2), 1),
}


# ---------------------------------------------------------------- what stands on it

styles, props = {}, []
QUARTZ, DARK, SPRUCE, POST = (155, 0), (5, 5), (5, 1), (17, 1)
SLATE, SLATE_STAIR, SLATE_SLAB = (98, 0), 109, (44, 5)
CLIMBS = {"east": 0, "west": 1, "south": 2, "north": 3}


def place(name, blocks, x, z, label="object", parts=None, **stated):
    rows = lambda some: [[*at, *block] for at, block in sorted(some.items())]
    if name not in styles:
        styles[name] = {"kind": "recipe", "label": label, "parts": [
            {"name": part, "blocks": rows(some)} for part, some in (parts or {"body": blocks}).items()]}
    props.append({"kind": "recipe", "id": f"{name}-{sum(p.get('style') == name for p in props) + 1}", "style": name,
                  "x": x, "z": z, "turn": 0, "height": {"over": 0}, **stated})


# Paddies: water a block deep inside a terrace, a bund two blocks wide left along every edge.
def paddy(name, level, west, east, near, far):
    """The water between the terrace's own contour + `near` and a line `far` behind it, from `west` to `east`."""
    steps = [west + (east - west) * i / 8 for i in range(9)]
    ring = [(x, front(level, x) + near) for x in steps] + [(x, front(level, x) + far) for x in reversed(steps)]
    props.append({"kind": "fluid", "id": name, "fluid": "water", "shape": "pool", "radius": 1, "depth": 1, "shore": 0, "bank": DIRT,
                  "points": [[round(x), round(z)] for x, z in ring], "level": level - 1})
    props.append({"kind": "flora", "id": f"{name}-lilies", "points": [[round(x), round(z)] for x, z in ring],
                  "spec": {"coverage": 0.0, "scale": 4, "lilyShare": 0.22}})


for name, level, west, east, near, far in (
        ("paddy-13-west", 13, -40, -25, 2.5, 8), ("paddy-13-east", 13, 18, 42, 2.5, 8),
        ("paddy-14-far", 14, -50, -40, 4, 13), ("paddy-14-outer", 14, -50, -45, 16, 22), ("paddy-14-east", 14, 38, 47, 5, 16),
        ("paddy-14-mid", 14, -37, -22, 25, 33), ("paddy-14-back", 14, -17, -5, 23, 31), ("paddy-14-hall", 14, 22, 31, 17, 23),
        ("paddy-16-west", 16, -46, -36, 2, 6), ("paddy-16-east", 16, 25, 40, 2, 6)):
    paddy(name, level, west, east, near, far)
props.append({"kind": "fluid", "id": "lake-water", "fluid": "water", "shape": "basin",
              "points": [list(at) for at in LAKE], "level": WATER, "shore": 0, "bank": CLAY})


def roof(blocks, x0, x1, z0, z1, y, rise):
    """A hipped roof of slate stairs over x0..x1, z0..z1, its eave course at y."""
    for step in range(rise):
        for x in range(x0 + step, x1 - step + 1):
            for z in range(z0 + step, z1 - step + 1):
                sides = [s for s, at in (("east", x == x0 + step), ("west", x == x1 - step),
                                         ("south", z == z0 + step), ("north", z == z1 - step)) if at]
                if len(sides) == 1:
                    blocks[x, y + step, z] = (SLATE_STAIR, CLIMBS[sides[0]])
                elif sides:
                    blocks[x, y + step, z] = SLATE
                elif step == rise - 1:
                    blocks[x, y + step, z] = SLATE
                if sides and step:
                    blocks[x, y + step - 1, z] = SLATE


# The pavilion on the middle island: open on all sides, two roofs one over the other.
pavilion = {}
for x in (1, 5, 8, 12):
    for z in (1, 4, 7, 10):
        if x in (1, 12) or z in (1, 10):
            for y in range(5):
                pavilion[x, y, z] = POST
for x in range(1, 13):
    for z in range(1, 11):
        if x in (1, 12) or z in (1, 10):
            pavilion[x, 5, z] = DARK
roof(pavilion, 0, 13, 0, 11, 6, 3)
for x in range(3, 11):
    for z in range(3, 9):
        if x in (3, 10) or z in (3, 8):
            for y in (8, 9, 10):
                pavilion[x, y, z] = POST if x in (3, 10) and z in (3, 8) else QUARTZ if y != 9 else (191, 0)
roof(pavilion, 2, 11, 2, 9, 11, 4)
for x in range(6, 8):
    for y in (15, 16):
        pavilion[x, y, 5] = pavilion[x, y, 6] = SLATE if y == 15 else (41, 0)
for x, z in ((3, 1), (10, 1), (3, 10), (10, 10)):
    pavilion[x, 0, z] = SPRUCE
place("pavilion", pavilion, -7, -6, mirrors=False)


# Where observers join: a deck beside the lake.
deck = {(x, 0, z): DARK if x in (0, 7) or z in (0, 9) else SPRUCE for x in range(8) for z in range(10)}
deck.update({(x, 1, z): (188, 0) for x, _, z in list(deck) if x in (0, 7) or z in (0, 9)})
for down in range(1, 4):
    deck.update({(x, -down, z): SLATE for x in range(down, 8 - down) for z in range(down, 10 - down)})
place("observer-deck", deck, -70, -5, height={"at": 30}, mirrors=False)


def bamboo(seed):
    """A clump: stalks of olive clay, leaves meeting between them at the top."""
    blocks = {}
    for i, (x, z) in enumerate(((0, 0), (2, 1), (1, 3), (4, 2), (3, 4))):
        tall = 8 + (seed + i * 3) % 5
        for y in range(tall):
            blocks[x, y, z] = (159, 5)
        for y in range(tall - 3, tall + 1):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (y + dx + seed) % 2 or y > tall - 2:
                    blocks.setdefault((x + dx, y, z + dz), (18, 7))
        blocks[x, tall, z] = (18, 7)
    for x in range(0, 5):
        for z in range(0, 5):
            if (x, 7, z) not in blocks and abs(x - 2) + abs(z - 2) < 4:
                blocks[x, 7, z] = (18, 7)
    return blocks


for i, (x, z) in enumerate(((-21, 101), (15, 107), (30, 88), (44, 78), (38, 32), (-44, 41),
                            (42, 47), (-43, 63))):
    place(f"bamboo-{i % 3}", bamboo(i % 3), x, z)

for i, (x, z, kind) in enumerate(((-9, 41, 1), (24, 35, 3), (-45, 86, 2), (43, 91, 4))):
    styles[f"willow-{kind}"] = {"library": f"willow-{kind}"}
    props.append({"kind": "recipe", "id": f"willow-{i}", "style": f"willow-{kind}", "x": x, "z": z, "turn": i * 90,
                  "height": {"over": 0}})

# Brush on the limestone.
shrub = {(x, y, z): (18, 7) for x in range(-2, 3) for y in range(1, 4) for z in range(-2, 3)
         if abs(x) + abs(z) + abs(y - 2) * 1.5 < 3.2}
shrub.update({(0, 0, 0): (17, 3), (0, 1, 0): (17, 3)})
for x, z in ((-33, 103), (31, 104), (49, 70), (-51, 74), (-46, 33), (-41, 4), (-10, -6)):
    place("shrub", shrub, x, z)

for name, (x, z, wide, deep) in FIELDS.items():
    place(name, {(i, 0, j): (59, 7) for i in range(wide) for j in range(deep)}, x, z)

SHELL = {
    "foundation": {"plate": {"stack": {"bands": [{"material": COBBLE, "thickness": 1}], "ending": "hold"}, "extent": 1}},
    "roof": {"form": "gable", "pitch": 1, "overhang": 1, "body": solid(98), "verge": solid(5, 5), "gable": solid(5, 1)},
    "post": solid(17, 1),
    "wall": {"stack": {"bands": [{"material": solid(98), "thickness": 1}, {"material": solid(155), "thickness": 4}],
                       "ending": "hold"}, "extent": 5},
    "windows": {"form": "pane", "block": 191, "sill": 2, "width": 2, "height": 2, "spacing": 3},
    "storeys": [{"clear": 4, "post": solid(17, 1),
                 "wall": {"stack": {"bands": [{"material": solid(98), "thickness": 1}, {"material": solid(155), "thickness": 4}],
                                    "ending": "hold"}, "extent": 5},
                 "windows": {"form": "pane", "block": 191, "sill": 2, "width": 2, "height": 2, "spacing": 3}}],
}
styles["hamlet"] = {"kind": "house", "shell": SHELL}
for name, side, wings in (
        ("mill", "north", [[[-33, 82], [-21, 89]]]),
        ("farm", "north", [[[9, 68], [20, 73]], [[9, 74], [14, 81]]]),
        ("store", "west", [[[33, 63], [39, 70]]])):
    props.append({"kind": "house", "id": name, "front": side, "style": "hamlet", "wings": [{"corners": c} for c in wings]})

# Paths: packed earth between the paddies.
EARTH = cell([DIRT, COARSE, GRAVEL], 2, 21)


def path(name, points, radius=1.5, wander=0):
    props.append({"kind": "stroke", "id": name, "points": [[x + .5, z + .5] for x, z in points], "radius": radius,
                  "style": "solid", "pave": EARTH, "wander": wander, "claimsGround": False})


path("road-spawn", [(0, 93), (0, 82), (-1, 70)], 2.5)
path("road-west", [(-1, 70), (-15, 66), (-23, 59)], 2)
path("road-east", [(-1, 70), (12, 62), (22, 53)], 2)
path("road-front", [(-1, 70), (3, 56), (2, 40), (0, 26)], 2)
path("road-mill", [(0, 86), (-14, 82), (-25, 79)], 1.5)

for name, points in (("green", LAND),):
    props.append({"kind": "flora", "id": name, "points": [list(p) for p in points],
                  "spec": {"coverage": 0.16, "scale": 6, "fernShare": 0.35, "flowerShare": 0.05, "tallShare": 0.04}})
props.append({"kind": "flora", "id": "island-green", "points": [[-23, -12], [23, -12], [23, 12], [-23, 12]],
              "spec": {"coverage": 0.14, "scale": 5, "fernShare": 0.4, "flowerShare": 0.05}})


# ---------------------------------------------------------------- how it is played

def ring(west, east, north, south):
    return {"points": [[west, north], [east + 1, north], [east + 1, south + 1], [west, south + 1]]}


intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"team": "red", "point": {"x": 0, "y": 17, "z": 102}, "yaw": 180,
                "protection": [ring(-12, 7, 91, 111)], "doors": [{"edge": "north"}],
                "house": {"wings": [{"corners": [[-5, 97], [5, 105]]}]}, "iron": [{"x": -9.5, "y": 17, "z": 95.5}]}],
    "destroyables": [
        {"owner": "red", "name": "West Monument", "style": "pillar-3", "materials": "obsidian",
         "anchor": {"x": -29, "y": 14, "z": 56}, "float": 4},
        {"owner": "red", "name": "East Monument", "style": "pillar-3", "materials": "obsidian",
         "anchor": {"x": 28, "y": 14, "z": 53}, "float": 4}],
    "build": {"areas": [{"points": [[-46, -27], [46, -27], [46, 27], [-46, 27]]}]},
    "observer": {"point": {"x": -66, "y": 30, "z": 0}, "yaw": -90, "signHolders": [
        {"point": {"x": -66, "y": 31, "z": -3}, "facing": "south"}, {"point": {"x": -66, "y": 31, "z": 3}, "facing": "north"}]},
    "meta": {"name": "Jadewater", "created": "2026-12-25", "authors": [{"name": "Opus 5.6"}]},
}

groups = [{"id": "lake-group", "name": "The lake", "mirrors": False, "shapeIds": [s["id"] for s in shapes["lake"]]},
          {"id": "middle-group", "name": "The middle island", "mirrors": False, "shapeIds": [s["id"] for s in shapes["middle"]]},
          {"id": "land-group", "name": "One side", "mirrors": True, "shapeIds": [s["id"] for s in shapes["land"]]}]
layout = {"layers": [
    {"id": "ground", "name": "Ground", "base_y": 0,
     "layout": {"shapes": shapes["lake"] + shapes["middle"] + shapes["land"], "groups": groups}},
    {"id": "bridges", "name": "Bridges", "base_y": 0, "layout": {"shapes": upper, "groups": [
        {"id": "bridge-group", "name": "Bridges of a side", "mirrors": True, "shapeIds": [s["id"] for s in upper]}]}}]}

refinement = {
    "themes": THEMES, "mapTheme": "terrace",
    "biome": {"kind": "solid", "id": 23},
    "roomStyles": {"spawn": SHELL},
    "dressing": {"styles": styles, "props": props},
    "authors": ["Opus 5.6"], "created": "2026-12-25",
}

for part, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{part}.json"), "w", encoding="utf-8") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
