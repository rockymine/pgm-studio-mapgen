#!/usr/bin/env python3
"""Leatmill: destroy the monument on a mill meadow, half turned about 0, 0.

A pond, the leat that leads its water to a mill, the road that crosses it on a bridge and a pair of oaks where the road meets the void.
Only seven things are drawn: the land, the road, the leat, the pond and three buildings. Everything else is stated by
how it lies to one of them, and the functions under "how things lie" turn that into coordinates. Red is north, z < 0.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import made  # noqa: E402
import showcase  # noqa: E402
from theme_rules import theme_rules  # noqa: E402
from plant_rule import clear_of, drawn, plant  # noqa: E402

GROUND = 14                             # feet stand at y 14 on the meadow


# ---------------------------------------------------------------- what is drawn

LAND = [[-30, -88], [-16, -95], [4, -97], [20, -94], [35, -84], [42, -70], [43, -54], [47, -38], [38, -22], [22, -15],
        [6, -13], [-8, -16], [-24, -14], [-39, -23], [-45, -40], [-43, -56], [-41, -74]]
ROAD = [(0.5, -78.5), (1.5, -61.5), (-1.5, -47.5), (2.5, -31.5), (0.5, -13.5)]
LEAT_Z = -55
LEAT = [(-24, LEAT_Z), (4, LEAT_Z), (24, LEAT_Z)]
POND = {"type": "ellipse", "center_x": -32, "center_z": LEAT_Z, "radius": 10, "radius_z": 7,
        "rough": {"cell": 7, "share": 0.12, "seed": 4}}
MILL, COTTAGE, BARN = ((25, LEAT_Z - 16), (33, LEAT_Z - 7)), ((-41, -45), (-34, -37)), ((-24, -80), (-15, -74))


# ---------------------------------------------------------------- how things lie: written here, for no field says it

ASKED = []                              # each relation once, for the report


def crossing(line, z):
    """Where a line passes z."""
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        if min(az, bz) <= z <= max(az, bz):
            return ax + (bx - ax) * (z - az) / (bz - az)


def along(line, every, aside, start=0.0, end=0.0):
    """Points every so many blocks along a line, `aside` blocks to each side of it."""
    ASKED.append("along a line, to its side, at a spacing")
    lengths = [math.dist(a, b) for a, b in zip(line, line[1:])]
    at = start
    while at <= sum(lengths) - end:
        left = at
        for (a, b), length in zip(zip(line, line[1:]), lengths):
            if left <= length:
                ux, uz = (b[0] - a[0]) / length, (b[1] - a[1]) / length
                x, z = a[0] + ux * left, a[1] + uz * left
                yield (x - uz * aside, z + ux * aside), (x + uz * aside, z - ux * aside)
                break
            left -= length
        at += every


def in_front(house, side, out):
    """The point `out` blocks before the middle of a house's side."""
    ASKED.append("before the middle of a side")
    (x0, z0), (x1, z1) = house
    mx, mz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2
    return {"south": (mx, z1 + 1 + out), "north": (mx, z0 - out), "west": (x0 - out, mz), "east": (x1 + 1 + out, mz)}[side]


def nearest(line, point):
    """The point of a line nearest a place, for a side road to end at."""
    ASKED.append("the nearest point of a line")
    best = None
    for a, b in zip(line, line[1:]):
        length = math.dist(a, b)
        t = max(0, min(1, ((point[0] - a[0]) * (b[0] - a[0]) + (point[1] - a[1]) * (b[1] - a[1])) / length ** 2))
        at = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        if best is None or math.dist(at, point) < math.dist(best, point):
            best = at
    return best


def round_of(at, radius):
    return {"type": "ellipse", "center_x": at[0], "center_z": at[1], "radius": radius}


def seat(name, x, z, radius):
    """Level ground under a thing, at the height it is meant to stand at."""
    ASKED.append("level ground under a thing")
    return {"id": f"seat-{name}", "op": "level", "top": GROUND, "inner": 1, "outer": 1.6,
            "mask": {"areas": [round_of((x, z), radius)]}}


def middle(house):
    (x0, z0), (x1, z1) = house
    return (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2


def line(points, radius, **rest):
    return {"type": "polyline", "vertices": [[round(x, 1), round(z, 1)] for x, z in points], "radius": radius, **rest}


# ---------------------------------------------------------------- places that follow from the drawn ones

ASKED.append("a pair, one either side of a line")
FORK = (crossing(ROAD, LEAT_Z + 7), LEAT_Z + 7)
MONUMENTS = {"West": (round(FORK[0]) - 18, FORK[1]), "East": (round(FORK[0]) + 18, FORK[1])}
ASKED.append("where two lines cross")
BRIDGE_REACH = 6                        # from the middle of the bridge to the end of its steps
BRIDGE_X = round(crossing(ROAD, LEAT[0][1]) - .5)


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


GRASS, DIRT, COARSE, SAND, GRAVEL, CLAY = solid(2), solid(3), solid(3, 1), solid(12), solid(13), solid(82)
RUST = cell(5, 4, solid(172), solid(159, 1), solid(159, 12))
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
MEADOW = theme_rules(RUST, RUST, bands("slope", (TURF, 34), (cell(3, 3, COARSE, DIRT), 12), (RUST, 44)), 3)
EARTH, FLAGS = cell(21, 2, GRAVEL, COARSE, DIRT), cell(17, 2, solid(24), solid(24, 2), solid(12))

HOUSES = {"mill": (MILL, "south"), "cottage": (COTTAGE, "east"), "barn": (BARN, "south")}
paint = [
    {"id": "wet", "material": SAND, "masks": [
        {"kind": "blocks", "blocks": ["air", "water"], "side": "above"},
        {"kind": "blocks", "blocks": ["water"], "of": "pond", "side": "around", "within": 2}]},
    {"id": "bed", "material": CLAY, "masks": [{"kind": "blocks", "blocks": ["water"], "side": "above"}]},
]
for side, at in MONUMENTS.items():
    paint.append({"id": f"court-{side.lower()}", "material": FLAGS,
                  "outline": round_of((at[0] + .5, at[1] + .5), 5.5)})
    paint.append({"id": f"way-{side.lower()}", "label": "path", "material": EARTH, "outline": line([FORK, (at[0] + .5, at[1] + .5)], 1.5)})
YARD = in_front(MILL, "south", 1.5)
paint += [
    {"id": "way-mill", "label": "path", "material": EARTH, "outline": line([in_front(MILL, "south", 0), YARD, (4, LEAT_Z - 5.5), nearest(ROAD[:2], (4, LEAT_Z - 5.5))], 1.5)},
    {"id": "way-cottage", "label": "path", "material": EARTH,
     "outline": line([in_front(COTTAGE, "east", 0), (MONUMENTS["West"][0] + .5, MONUMENTS["West"][1] + .5)], 1.5)},
    {"id": "way-barn", "label": "path", "material": EARTH, "outline": line([in_front(BARN, "south", 0), (-19, -68), nearest(ROAD, (0, -66))], 1.5)},
    {"id": "road-back", "label": "path", "material": EARTH, "outline": line([ROAD[0], (BRIDGE_X + .5, LEAT_Z - BRIDGE_REACH + .5)], 2.5)},
    {"id": "road", "label": "path", "material": EARTH, "outline": line([(BRIDGE_X + .5, LEAT_Z + BRIDGE_REACH + .5), (BRIDGE_X + .5, LEAT_Z + BRIDGE_REACH + 6), *ROAD[3:]], 2.5)},
]


# ---------------------------------------------------------------- the hills

modifiers = [
    {"id": "roll", "op": "noise", "seed": 6, "sizes": [{"cell": 20, "octaves": 2, "rise": 2}], "mask": {"areas": [{"type": "board"}]}},
    {"id": "back", "op": "mound", "rise": 13, "mask": {"areas": [
        {"type": "ellipse", "center_x": -6, "center_z": -110, "radius": 36, "radius_z": 17}]}},
    {"id": "east-hill", "op": "mound", "rise": 8, "mask": {"areas": [round_of((52, -52), 17)]}},
    {"id": "west-hill", "op": "mound", "rise": 7, "mask": {"areas": [round_of((-52, -30), 17)]}},
    {"id": "valley", "op": "level", "top": GROUND, "inner": 1, "outer": 3, "mask": {"areas": [line(LEAT, 5)]}},
    {"id": "pond-shore", "op": "level", "top": GROUND, "inner": 1, "outer": 1.5, "mask": {"areas": [
        {"type": "ellipse", "center_x": POND["center_x"], "center_z": POND["center_z"], "radius": 13, "radius_z": 10}]}},
    seat("spawn", 0, -84, 13),
    *[seat(name, *middle(house), 9) for name, (house, _) in HOUSES.items()],
    *[seat(f"monument-{side.lower()}", *at, 8) for side, at in MONUMENTS.items()],
]


# ---------------------------------------------------------------- what stands on it

TREES = showcase.trees()
BRICK, PLANK, POST, RAIL = (45, 0), (5, 1), (17, 1), (188, 0)


def bridge():
    """Five wide along z, its deck one block over the banks at the middle; y 0 is the banks' top course.

    Its steps are the part `door` and reach three blocks past the rails, for a road keeps that far from an object."""
    ends = [[x, 1, z, 44, 4] for x in range(-2, 3) for z in range(-BRIDGE_REACH, BRIDGE_REACH + 1) if abs(z) > 3]
    body = []
    for z in range(-3, 4):
        up = 2 if abs(z) < 2 else 1
        body += [[x, up, z, *(PLANK if up == 2 else BRICK)] for x in range(-2, 3)]
        for x in (-3, 3):
            body += [[x, y, z, *BRICK] for y in range(0 if abs(z) < 3 else 1, up + 1)]
            body.append([x, up + 1, z, *(POST if z in (-3, 0, 3) else RAIL)])
    return {"kind": "recipe", "label": "object", "parts": [{"name": "door", "blocks": ends}, {"name": "deck", "blocks": body}]}


styles = {
    **made.ALL,
    "bridge": bridge(),
    "house": {"library": "brick-roofed-spruce-house", "kind": "house", "shell": {}},
    "oak": TREES["oak-3"]["style"], "wide-oak": TREES["oak-1"]["style"], "gate": TREES["tiny-oak-2"]["style"],
}
props = [
    {"id": "islet", "kind": "recipe", "style": "islet", "x": 62, "z": 0, "height": {"at": 30}, "mirrors": False},                # where those who watch stand
    {"id": "leat", "kind": "fluid", "fluid": "water", "shape": "channel", "depth": 2, "level": GROUND - 2, "outline": line(LEAT, 2)},
    {"id": "pond", "kind": "fluid", "fluid": "water", "shape": "pool", "depth": 3, "level": GROUND - 2, "shallows": 3, "outline": POND},
    {"id": "bridge", "kind": "recipe", "style": "bridge", "x": BRIDGE_X, "z": LEAT_Z, "height": {"at": GROUND - 1}},
    *[{"id": name, "kind": "house", "style": "house", "paint": "house", "front": front, "wings": [{"corners": [list(c) for c in house]}]}
      for name, (house, front) in HOUSES.items()],
]
for number, pair in enumerate(along(ROAD, 20, 9, start=60)):
    for side, (x, z) in zip("lr", pair):
        props.append({"id": f"gate-{number}{side}", "kind": "recipe", "style": "gate", "x": round(x), "z": round(z), "turn": 0 if side == "l" else 90})
for number, (x, z) in enumerate(((-33, -76), (34, -78), (37, -34), (-33, -28), (18, -84))):
    props.append({"id": f"oak-{number}", "kind": "recipe", "style": ("oak", "wide-oak")[number % 2], "x": x, "z": z, "turn": 90 * (number // 2)})
ASKED.append("over the outline of another thing")


# ---------------------------------------------------------------- how it is played

layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
    "shapes": [{"id": "land", "type": "polygon", "operation": "add", "vertices": LAND, "floor": 0, "height": GROUND, "theme": "meadow"}],
    "groups": [{"id": "side", "name": "One side", "mirrors": True, "shapeIds": ["land"]}]}}]}

FLOWERS = {"kind": "cell", "seed": 88, "cellSize": 1, "jitter": 0, "warp": 0, "palette": [solid(38), solid(37), solid(38, 1), solid(38, 8)]}
COVER = {"type": "polygon", "vertices": LAND}
OPEN = [drawn(17, .1476), clear_of("tree"), clear_of("house"), clear_of("path", "below", 1)]
paint += [
    plant("grass-flowers", FLOWERS, COVER, {"kind": "noise", "seed": 33, "scale": 18, "octaves": 2, "from": .94}, drawn(44, .7), *OPEN),
    plant("grass-ferns", solid(31, 2), COVER, drawn(21, .1), *OPEN),
    plant("grass-grass", solid(31, 1), COVER, *OPEN),
]

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"team": "red", "point": {"x": 0.5, "y": GROUND, "z": -84.5}, "yaw": 0,
                "protection": [{"points": [[-7, -92], [12, -92], [12, -72], [-7, -72]]}],
                "house": {"wings": [{"corners": [[-4, -89], [4, -80]]}]}, "doors": [{"edge": "south"}],
                "iron": [{"x": 8.5, "y": GROUND, "z": -77.5}]}],
    "destroyables": [{"owner": "red", "name": f"{side} Monument", "style": "pillar-3", "materials": "obsidian",
                      "anchor": {"x": x, "y": GROUND, "z": z}, "height": {"over": 4}} for side, (x, z) in MONUMENTS.items()],
    "build": {"areas": [{"points": [[-28, -17], [28, -17], [28, 17], [-28, 17]]}]},
    "observer": {"point": {"x": 62, "y": 30, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 62, "y": 31, "z": -3}, "facing": "south"}, {"point": {"x": 62, "y": 31, "z": 3}, "facing": "north"}]},
}
placement = [{"id": "courts stay open", "for": ["tree", "boulder", "object", "chest"],
              "masks": [{"kind": "blocks", "of": f"court-{side.lower()}", "not": True} for side in MONUMENTS]}]
refinement = {
    "themes": {"meadow": MEADOW}, "mapTheme": "meadow", "biome": {"kind": "solid", "id": 1},
    "modifiers": modifiers, "paint": paint, "dressing": {"styles": styles, "paints": {"house": {"library": "brick-roofed-spruce-house"}}, "props": props, "placement": placement},
    "roomStyles": {"spawn": {"style": {"library": "brick-roofed-spruce-house"}, "paint": {"library": "brick-roofed-spruce-house"}}, "wool": None},
    "authors": ["Claude"], "created": "2026-12-26",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
if __name__ == "__main__" and "--relations" in sys.argv:
    for word in sorted(set(ASKED)):
        print(ASKED.count(word), word)
