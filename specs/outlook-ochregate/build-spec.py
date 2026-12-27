#!/usr/bin/env python3
"""Ochregate: destroy the monument in a town on both walls of an ochre gorge, half turned about 0, 0.

A river runs to the middle with a quay on each side. The town stands on two terraces of different height, the moor lies
over them. Three bridges cross at three heights. One mesh is all the ground: `top` says how high it is anywhere, and the
mesh takes its points along the edges of the terraces. Red is north, z < 0.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import showcase  # noqa: E402

import made  # noqa: E402

QUAY, WEST, EAST, HEAD, MOOR_WEST, MOOR_EAST, WATER = 10, 18, 23, 26, 34, 38, 8      # top courses
CENTRE = [(-120, 0), (-88, 0), (-80, -2), (-72, -4), (-64, -2), (-56, 2), (-48, 2), (-40, -2), (-32, -3), (-24, 0), (-16, 2), (-8, 2)]      # where the river runs


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def middle(z):
    return between(z, CENTRE)


def section(z):
    """The cut across the gorge at z: rows of distance from the river and top course."""
    west, east = between(z, [(-94, HEAD), (-76, WEST)]), between(z, [(-94, HEAD), (-84, EAST)])
    moor_west, moor_east = between(z, [(-46, MOOR_WEST), (-18, WEST + 5)]), between(z, [(-46, MOOR_EAST), (-18, EAST + 4)])
    wide = between(z, [(-106, 22), (-88, 37)])                                        # the terraces narrow round the spawn
    floor = between(z, [(-86, HEAD), (-84, 5), (-17, 5), (-14, 9)])                    # the head cliff, the bed, the sill
    quay = between(z, [(-86, HEAD), (-84, QUAY)])
    return [(-66, moor_west + 2), (-wide - 12, moor_west + 1), (-wide - 2, moor_west), (-wide, west), (-wide * .75, west), (-20.5, west), (-14.5, west), (-13, quay),
            (-5, quay), (-4, floor), (0, floor), (4, floor), (5, quay), (13, quay), (14.5, east), (20.5, east), (wide * .75, east), (wide, east),
            (wide + 2, moor_east), (wide + 12, moor_east + 1), (66, moor_east + 2)]


def top(x, z):
    height = between(x - middle(z), section(z))
    return max(height, between(z, [(-122, 37), (-114, HEAD)])) if z < -114 else height   # the ridge behind the spawn


COAST = [(-32, -122), (-12, -126), (10, -125), (34, -121), (54, -108), (64, -90), (66, -72), (68, -58), (68, -44), (64, -32), (54, -21), (42, -15),
         (20, -13), (-20, -13), (-40, -15), (-56, -21), (-66, -36), (-65, -52), (-68, -70), (-63, -92), (-52, -109)]
LAND = [[x, z] for x, z in COAST]


def past_the_coast(every=6, out=3):
    """Points outside the coast, all the way round, at the height the coast has beside them."""
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        length = math.dist((ax, az), (bx, bz))
        for step in range(max(1, round(length / every))):
            share = step / max(1, round(length / every))
            x, z = ax + (bx - ax) * share, az + (bz - az) * share
            away = math.hypot(x, z + 66)
            yield x + out * x / away, z + out * (z + 66) / away, top(x, z)


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def knots():
    """Points along every edge of the cut, one row of them every four blocks."""
    for z in [-120, -117, -114, -111, -108, -104, -100, -96, -92, -89, -86, -84, *range(-80, -16, 4), -14]:
        for away, height in section(z):
            x = middle(z) + away
            if inside(x, z) and abs(away) < 60:
                yield x, z, top(x, z)


def at(z, away):
    """A place so far from the river."""
    return round(middle(z) + away, 1), z


def climb(name, radius, *points):
    """A way at stated heights, held out of the modifiers: [x, z, top course]."""
    return {"id": name, "type": "polyline", "operation": "add", "height_mode": "level", "skirt": 0, "floor": 0, "radius": radius,
            "theme": "town", "vertices": [[x, z] for x, z, _ in points], "anchor_heights": [y + 1 for _, _, y in points]}


CLIMBS = [
    climb("west-stair", 2, (*at(-82, -17), 20), (*at(-62, -17), QUAY), (*at(-60, -9.5), QUAY)),
    climb("east-stair", 2, (*at(-87, 17), 24), (*at(-61, 17), QUAY), (*at(-60, 9.5), QUAY)),
    climb("west-ramp", 2.5, (-13, -93, HEAD), (-24, -93, HEAD), (-45, -82, MOOR_WEST), (-50, -76, MOOR_WEST)),
    climb("east-ramp", 2.5, (13, -93, HEAD), (20, -93, HEAD), (43, -80, MOOR_EAST - 1), (47, -73, MOOR_EAST)),
]
shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "gorge", "vertices": LAND,
           "points": [[round(x + .5, 1), round(z + .5, 1), round(y + 1, 2)] for x, z, y in [*knots(), *past_the_coast()]]}, *CLIMBS]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [
    {"id": "side", "name": "One side", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}

modifiers = [{"id": "roll", "op": "noise", "seed": 6, "sizes": [{"cell": 16, "octaves": 2, "rise": 3}], "mask": {"areas": [
    {"type": "polygon", "vertices": [[-72, -126], [-24, -126], [-47, -84], [-46, -40], [-46, -10], [-72, -10]]},
    {"type": "polygon", "vertices": [[72, -126], [24, -126], [46, -84], [47, -40], [46, -10], [72, -10]]}]}},
    {"id": "smugglers", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 5, "mouth": 3, "mask": {"areas": [
        {"type": "polyline", "radius": 2.5, "vertices": [[-10, -23, 10], [-20, -22, 10], [-42, -23, 13], [-52, -29, 20], [-60, -42, 30]]}]}}]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


GRASS, DIRT, COARSE, GRAVEL = solid(2), solid(3), solid(3, 1), solid(13)
CLAY, ORANGE, YELLOW, BROWN, WHITE, RED = solid(172), solid(159, 1), solid(159, 4), solid(159, 12), solid(159), solid(159, 14)
OCHRE = cell(5, 4, CLAY, ORANGE, CLAY, rise=2)
ROCK = bands("height", (OCHRE, 7), (YELLOW, 1), (CLAY, 3), (WHITE, 1), (OCHRE, 5), (RED, 1), (ORANGE, 3), (YELLOW, 2), (OCHRE, 4),
             (WHITE, 1), (CLAY, 3), (BROWN, 1), (OCHRE, 60))
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
FLAGS = cell(17, 2, solid(24, 2), solid(24), CLAY, solid(24, 2), rise=1)
THEMES = {
    "gorge": {"surface": {"material": bands("slope", (TURF, 34), (cell(3, 3, COARSE, DIRT), 8), (ROCK, 48)), "depth": 3},
              "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
    "town": {"surface": {"material": FLAGS, "depth": 1}, "wall": ROCK, "fill": ROCK, "rim": {"enabled": False}},
}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[round(x + .5, 1), round(z + .5, 1)] for x, z in points], **rest}


WAY = cell(21, 2, COARSE, CLAY, DIRT)


def road(name, radius, *points):
    return {"id": name, "label": "path", "material": WAY, "outline": line(radius, *points)}


def along(first, last, *rows):
    """A road that keeps a stated distance from the river, one point every four blocks: rows of z and distance."""
    return [at(z, between(z, rows)) for z in range(first, last + 1, 4)]


GOALS = {"West": (*at(-45, -27), WEST), "East": (*at(-45, 27), EAST)}
CROSSINGS = {"covered-bridge": (-52, WEST, 0), "stone-bridge": (-30, QUAY, 0), "rope-bridge": (-70, MOOR_WEST, 0)}     # z, course, aside
FLAT = {"kind": "slope", "to": 24}
paint = [
    {"id": "quays", "material": FLAGS, "masks": [FLAT, {"kind": "height", "from": 9, "to": 11}], "outline": {
        "type": "polygon", "vertices": [*(list(at(z, -13.5)) for z in (-85, -74, -54, -36, -20, -13)),
                                        *(list(at(z, 13.5)) for z in (-13, -20, -36, -54, -74, -85))]}},
    *[{"id": f"plaza-{side.lower()}", "material": FLAGS, "keepClear": True, "masks": [FLAT],
       "outline": {"type": "ellipse", "center_x": x + .5, "center_z": z + .5, "radius": 7, "radius_z": 9}} for side, (x, z, _) in GOALS.items()],
    {"id": "passage", "material": cell(9, 2, GRAVEL, CLAY, COARSE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "smugglers", "side": "above"}]},
    road("covered-way", 2, at(-52, -22), at(-52, 23)),
    road("stone-way", 2, at(-30, -9.5), at(-30, 9.5)),
    road("west-down", 1.5, at(-83, -22), at(-81, -17), at(-62, -17), at(-60, -9.5)),
    road("east-down", 1.5, at(-88, 23), at(-86, 17), at(-61, 17), at(-60, 9.5)),
    road("west-quay", 1.5, *along(-61, -13, (0, -10))),
    road("east-quay", 1.5, *along(-61, -13, (0, 9))),
    road("west-moor", 2.5, (-13, -93), (-24, -93), (-45, -82), (-50, -76), (-49, -60), (-46, -44), (-44, -28), (-40, -16)),
    road("east-moor", 2.5, (13, -93), (20, -93), (43, -80), (47, -73), (47, -60), (47, -44), (47, -28), (40, -16)),
    road("west-street", 2.5, (0, -102), (0, -92), (-12, -92), *along(-86, -13, (-86, -23), (-60, -23), (-50, -21), (-34, -22), (-13, -22))),
    road("east-street", 2.5, (0, -92), (12, -92), *along(-90, -13, (-90, 23), (-60, 23), (-50, 20), (-13, 20))),
]

# ---------------------------------------------------------------- what stands on it


def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": "recipe", "style": style or name, "x": round(x), "z": z, **rest}


def house(name, z, away, deep, front, style="town-house"):
    """A house whose side to the river lies `away` from it, over the z of its two ends."""
    (z0, z1), side = z, 1 if away > 0 else -1
    near = round(middle((z0 + z1) / 2) + away)
    x0, x1 = sorted((near, near + side * (deep - 1)))
    return {"id": name, "kind": "house", "style": style, "front": front, "wings": [{"corners": [[x0, z0], [x1, z1]]}]}


TREES = showcase.trees()
styles = {**{name: made.ALL[name] for name in made.ALL}, "town-house": {"library": "cyan-roofed-white-clay-house", "kind": "house", "shell": {}},
          "acacia": TREES["acacia-2"]["style"], "wide-acacia": TREES["acacia-5"]["style"], "olive": TREES["small-olive-1"]["style"],
          "rock": {"kind": "boulder", "form": "angular", "size": 2.4, "rock": cell(51, 2, CLAY, ORANGE)}}
RIVER = (-85, -74, -54, -36, -20, -14)
props = [
    {"id": "river", "kind": "fluid", "fluid": "water", "shape": "basin", "level": WATER, "outline": {
        "type": "polygon", "vertices": [*(list(at(z, -6)) for z in RIVER), *(list(at(z, 6)) for z in reversed(RIVER))]}},
    *[recipe(name, middle(z), z, height={"at": course}) for name, (z, course, _) in CROSSINGS.items()],
    *[house(f"west-{n}", z, -28, 7, "east") for n, z in enumerate(((-81, -75), (-71, -65), (-61, -56), (-34, -27)))],
    *[house(f"east-{n}", z, 28, 7, "west") for n, z in enumerate(((-81, -75), (-71, -65), (-61, -56), (-31, -22)))],
    house("river-mill", (-78, -72), 7, 6, "south"), house("warehouse", (-78, -72), -7, 6, "south"),
    house("moor-farm", (-68, -59), -57, 8, "east"),
    recipe("windmill", 59, -53),
    recipe("wheel", middle(-75) + 1, -75, height={"at": WATER - 2}),
    recipe("crane", *at(-44, -6)), recipe("boat", *at(-40, 1), height={"at": WATER}), recipe("boat-2", *at(-62, -1), style="boat", height={"at": WATER}),
    recipe("stall-red", *at(-22, -16), turn=270), recipe("stall-blue", *at(-22, 16), turn=90), recipe("stall-3", *at(-28, -16), style="stall-blue", turn=270),
    recipe("waterfall", 0, -83, height={"at": WATER + 1}),
]
for n, (style, x, z) in enumerate((("acacia", -60, -80), ("wide-acacia", -59, -48), ("acacia", -56, -26), ("wide-acacia", 57, -84), ("acacia", 58, -34),
                                   ("acacia", 38, -106), ("wide-acacia", -38, -106), ("acacia", 20, -115))):
    props.append(recipe(f"acacia-{n}", x, z, style, turn=90 * (n % 4)))
for n, (z, away) in enumerate(((-17, 30), (-22, -30))):
    props.append(recipe(f"olive-{n}", *at(z, away), "olive", turn=90 * (n % 4)))
for n, (x, z) in enumerate(((-55, -94), (50, -98), (-46, -101), (57, -70))):
    props.append({"id": f"rock-{n}", "kind": "boulder", "style": "rock", "x": x, "z": z, "turn": 90 * (n % 4)})
props.append({"id": "grass", "kind": "flora", "outline": {"type": "polygon", "vertices": LAND},
              "spec": {"coverage": 0.16, "scale": 10, "fernShare": 0.02, "flowerShare": 0.05}})

# a crane works beside the quay street, and a stall is served from the road
placement = [{"id": "prop back from house", "for": ["rope-bridge"], "masks": []},               # it hangs over the roofs
             {"id": "prop back from road", "for": ["crane", "stall-red", "stall-blue"],
              "masks": [{"kind": "blocks", "of": "path", "side": "across", "within": 0, "not": True}]}]

# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"team": "red", "point": {"x": 0.5, "y": HEAD + 1, "z": -107.5}, "yaw": 0,
                "protection": [{"points": [[-7, -115], [12, -115], [12, -96], [-7, -96]]}],
                "house": {"wings": [{"corners": [[-4, -112], [4, -104]]}]}, "doors": [{"edge": "south"}],
                "iron": [{"x": 8.5, "y": HEAD + 1, "z": -100.5}]}],
    "destroyables": [{"owner": "red", "name": f"{side} Monument", "style": "pillar-3", "materials": "obsidian",
                      "anchor": {"x": round(x), "y": y + 1, "z": z}, "height": {"over": 4}} for side, (x, z, y) in GOALS.items()],
    "build": {"areas": [{"points": [[-44, -17], [44, -17], [44, 17], [-44, 17]]}]},
    "observer": {"point": {"x": 82, "y": 44, "z": 0}, "yaw": 90},
}
refinement = {
    "themes": THEMES, "mapTheme": "gorge", "biome": {"kind": "solid", "id": 35}, "modifiers": modifiers, "paint": paint,
    "dressing": {"styles": styles, "props": props, "placement": placement},
    "roomStyles": {"spawn": {"library": "cyan-roofed-white-clay-house"}, "wool": None},
    "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
if "--count" in sys.argv:
    print(len(shapes[0]["points"]), "mesh points")
