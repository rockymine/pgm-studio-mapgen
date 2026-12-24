#!/usr/bin/env python3
"""Amphora Scar, a destroy the core board: two potters' villages on clay mesas across a dry gorge.

Red is drawn at negative z and faces +z; blue is its image under a half turn (block x,z -> -x-1,-z-1).
"""
import json
import math
import urllib.request
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLUG = HERE.name
API = os.environ.get("PGM_STUDIO_API", "http://localhost:7894/api").rstrip("/")

GROUND = 14  # top block is GROUND - 1


def get(path):
    with urllib.request.urlopen(API + path) as answer:
        return json.load(answer)


def image_block(x, z):
    return -x - 1, -z - 1


# ---- ground -----------------------------------------------------------------
COAST = [
    [-30, -104], [-12, -101], [10, -106], [30, -98], [40, -80], [37, -60], [42, -42],
    [40, -24], [38, -18], [20, -16], [8, -23], [-8, -22], [-20, -17], [-38, -18],
    [-40, -24], [-40, -44], [-35, -58], [-41, -77], [-36, -95],
]
GROVE_BACK = [[-40, -96], [-24, -102], [-14, -94], [-18, -82], [-34, -80], [-42, -86]]
GROVE_FRONT = [[6, -46], [16, -48], [20, -34], [14, -24], [2, -28], [0, -38]]
GROVE_WEST = [[-40, -52], [-33, -52], [-32, -42], [-36, -38], [-40, -42]]


def polygon(shape_id, ring, theme, top=GROUND, floor=0, **extra):
    shape = {"id": shape_id, "type": "polygon", "operation": "add", "floor": floor,
             "height": top, "vertices": ring, "theme": theme}
    shape.update(extra)
    return shape


shapes = [
    polygon("isle", COAST, "clay"),
    polygon("grove-back", GROVE_BACK, "grove"),
    polygon("grove-front", GROVE_FRONT, "grove"),
    polygon("grove-west", GROVE_WEST, "grove"),
]

layout = {
    "setup": {"bbox": {"min_x": -60, "max_x": 60, "min_z": -120, "max_z": 120}},
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "layers": [{
        "id": "ground", "name": "Ground", "base_y": 0,
        "layout": {"shapes": shapes,
                   "groups": [{"id": "red-isle", "name": "Red isle", "mirrors": True,
                               "shapeIds": [shape["id"] for shape in shapes]}]},
    }],
}


def ellipse(x, z, rx, rz):
    return {"areas": [{"kind": "ellipse", "at": [x, z], "rx": rx, "rz": rz}]}


modifiers = [
    # The land behind the spawn and the clay hill the mine runs through.
    {"id": "back-hill", "op": "mound", "mask": ellipse(4, -103, 26, 11), "rise": 9},
    {"id": "mine-hill", "op": "mound", "mask": ellipse(29, -56, 15, 20), "rise": 12, "flat": 0.3},
    {"id": "west-hill", "op": "mound", "mask": ellipse(-43, -66, 9, 14), "rise": 7},
    {"id": "clay-pit", "op": "crater", "mask": ellipse(-31, -29, 8, 7), "floor": 11, "slope": 1},
    {"id": "rough", "op": "noise", "mask": {"areas": [{"kind": "board"}]}, "amount": 0.9, "cell": 12, "seed": 7},
    {"id": "spawn-flat", "op": "level", "mask": ellipse(0, -86, 11, 9), "level": GROUND - 1},
    {"id": "core-flat", "op": "level", "mask": ellipse(-20, -50, 13, 13), "level": GROUND - 1},
    {"id": "kiln-flat", "op": "level", "mask": ellipse(18, -62, 9, 8), "level": GROUND - 1},
    {"id": "mine", "op": "tunnel", "mask": {"areas": [{"kind": "line", "points": [[29, -80], [32, -56], [27, -33]], "width": 4}]},
     "brush": "tube", "cover": 4, "floor": GROUND - 1, "height": 5, "level_mouths": True, "mouth": 3, "dress": False, "seed": 3},
]


# ---- paint ------------------------------------------------------------------
def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cells(seed, size, *materials):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 60, "warp": 2, "palette": list(materials)}


def bands(axis, *pairs):
    return {"kind": "banded", "axis": axis,
            "stack": {"bands": [{"material": material, "thickness": thickness} for material, thickness in pairs],
                      "ending": "hold"}}


STRATA = bands("height", (solid(159, 12), 4), (solid(172), 3), (solid(159, 1), 2), (solid(172), 2),
               (solid(159, 4), 1), (solid(159, 14), 2), (solid(172), 3), (solid(159, 1), 4))
STRATA["from"] = 0

RED_SAND = cells(11, 5, solid(12, 1), solid(12, 1), solid(12, 1), solid(3, 1))
themes = {
    "clay": {
        "surface": {"depth": 2, "material": bands("slope", (RED_SAND, 22), (cells(12, 3, solid(3, 1), solid(172)), 18), (STRATA, 50))},
        "wall": STRATA, "wallEnabled": True, "fill": STRATA, "rim": {"enabled": False, "material": STRATA},
    },
    "grove": {
        "surface": {"depth": 1, "material": bands("slope", (cells(13, 5, solid(2), solid(2), solid(3, 1)), 28), (solid(3, 1), 16), (STRATA, 46))},
        "wall": STRATA, "wallEnabled": True, "fill": STRATA, "rim": {"enabled": False, "material": STRATA},
    },
}


# ---- recipes: the bottle kiln and the stacks of jars ------------------------
def disc(radius):
    reach = int(radius) + 1
    return {(x, z) for x in range(-reach, reach + 1) for z in range(-reach, reach + 1)
            if math.hypot(x, z) <= radius + 0.25}


def ring(radius):
    cells_in = disc(radius)
    return {(x, z) for x, z in cells_in
            if any((x + a, z + b) not in cells_in for a in (-1, 0, 1) for b in (-1, 0, 1))}


def kiln_parts():
    """A bottle kiln: a brick drum with a doorway, a shoulder drawn in, and a tall neck with a dark lip."""
    radius_by_course = [4, 4, 4, 4, 4, 4, 3.5, 3, 2.5, 2, 2, 2, 2, 2]
    body, lip = [], []
    previous = radius_by_course[0]
    for y, radius in enumerate(radius_by_course):
        course = ring(radius)
        if radius < previous:
            course |= ring(previous) if radius + 1 < previous else (ring(previous) & disc(previous)) - disc(radius - 1)
        for x, z in sorted(course):
            if y < 3 and x == 0 and z < 0:
                continue  # the doorway, on the low-z side
            body.append([x, y, z, 45, 0])
        previous = radius
    top = len(radius_by_course)
    for x, z in sorted(ring(2)):
        lip.append([x, top, z, 159, 15])
    hearth = [[x, 0, z, 159, 14] for x, z in sorted(disc(2.5))]
    return [{"name": "drum", "blocks": body}, {"name": "lip", "blocks": lip}, {"name": "hearth", "blocks": hearth}]


def jar(x0, z0, colour, height):
    """One storage jar standing with its foot at x0, z0: foot, belly, neck and a flared rim."""
    blocks = [[x0, 0, z0, 172, 0]]
    for y in range(1, height):
        blocks.append([x0, y, z0, 159, colour])
        blocks += [[x0 + a, y, z0 + b, 159, colour] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    blocks.append([x0, height, z0, 159, colour])
    blocks += [[x0 + a, height + 1, z0 + b, 172, 0] for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    return blocks


def jar_parts():
    return [{"name": "tall", "blocks": jar(0, 0, 11, 4)}, {"name": "squat", "blocks": jar(4, 1, 9, 3)},
            {"name": "small", "blocks": jar(1, 4, 4, 2)}]


OLIVES = (52, 54, 57)
styles = {
    "kiln": {"kind": "recipe", "label": "object", "parts": kiln_parts()},
    "jars": {"kind": "recipe", "label": "object", "parts": jar_parts()},
    "shed": {"kind": "house", "shell": {"library": "log-roofed-clay-hut"}},
    "store": {"kind": "house", "shell": {"library": "brick-roofed-sandstone-house"}},
}
for number in OLIVES:
    styles[f"olive-{number}"] = json.loads(get(f"/tree-styles/{number}/json")["styleJson"])
for name, house in (("shed", "log-roofed-clay-hut"), ("store", "brick-roofed-sandstone-house")):
    styles[name] = {"library": house, "kind": "house"}


def recipe(prop_id, style, x, z, turn=0):
    return {"id": prop_id, "kind": "recipe", "style": style, "x": x, "z": z, "turn": turn, "height": {"over": 0}}


def house(prop_id, style, corner_a, corner_b, front):
    return {"id": prop_id, "kind": "house", "style": style, "front": front,
            "wings": [{"corners": [corner_a, corner_b]}]}


def path(prop_id, points, radius=1.5):
    return {"id": prop_id, "kind": "stroke", "points": points, "radius": radius, "style": "solid",
            "claimsGround": True, "wander": 2, "wanderLength": 14,
            "pave": cells(21, 2, solid(3, 1), solid(5, 1), solid(3, 0))}


props = [
    recipe("kiln-great", "kiln", 19, -62, 0),
    recipe("jars-door", "jars", -13, -80, 0),
    recipe("jars-yard", "jars", -15, -71, 90),
    house("drying-shed", "shed", [14, -86], [21, -80], "west"),
    house("glaze-store", "store", [-33, -74], [-26, -66], "east"),
    path("to-core", [[0.5, -77.5], [-5.5, -66.5], [-13.5, -58.5], [-17.5, -52.5], [-19.5, -49.5]]),
    path("to-front", [[0.5, -77.5], [1.5, -60.5], [-3.5, -46.5], [-9.5, -32.5], [-12.5, -20.5]]),
    path("to-east", [[0.5, -77.5], [9.5, -70.5], [8.5, -52.5], [20.5, -38.5], [28.5, -17.5]]),
]
for index, (x, z, number) in enumerate([
        (-36, -93, 52), (-22, -90, 54), (3, -34, 54), (15, -28, 57), (-36, -46, 57)]):
    props.append(recipe(f"olive-{index}", f"olive-{number}", x, z, (index % 4) * 90))
props += [
    {"id": "scrub", "kind": "flora", "points": [[-44, -102], [44, -102], [46, -18], [-44, -18]],
     "spec": {"coverage": 0.12, "scale": 10, "octaves": 2, "tallShare": 0.05, "fernShare": 0.05,
              "flowerShare": 0.06, "flowerScale": 8, "deadBushShare": 0.7}},
    {"id": "cloud-high", "kind": "cloud", "x": -34, "z": -68, "form": "bank", "size": 1.3, "height": {"at": 44}},
    {"id": "cloud-low", "kind": "cloud", "x": 24, "z": -24, "form": "heap", "size": 1.0, "height": {"at": 40}},
]


# ---- intent -----------------------------------------------------------------
def square(x, z, half):
    return {"points": [[x - half, z - half], [x + half + 1, z - half], [x + half + 1, z + half + 1], [x - half, z + half + 1]]}


def pt(x, z, y=0):
    return {"x": x, "y": y, "z": z}


red_core = (-20, -50)
blue_core = image_block(*red_core)
intent = {
    "meta": {"name": "Amphora Scar", "authors": ["Sonnet 5.6"], "created": "2026-12-24"},
    "symmetry": layout["symmetry"],
    "teams": [{"id": "red", "name": "Red", "color": "dark red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [
        {"team": "red", "point": pt(0.5, -84.5, GROUND), "yaw": 0, "protection": [square(0, -85, 6)]},
        {"team": "blue", "point": pt(-0.5, 84.5, GROUND), "yaw": 180, "protection": [square(-1, 84, 6)]},
    ],
    "observer": {"point": pt(0.5, 0.5, 40), "yaw": 0},
    "build": {"mode": "void", "maxHeight": 32,
              "areas": [{"id": "gorge", "points": [[-40, -24], [40, -24], [40, 24], [-40, 24]]}]},
    "cores": [
        {"owner": "red", "name": "Red Kiln", "anchor": pt(red_core[0], red_core[1]), "float": 7, "stampsOff": ["floatCheck"]},
        {"owner": "blue", "name": "Blue Kiln", "anchor": pt(blue_core[0], blue_core[1]), "float": 7, "stampsOff": ["floatCheck"]},
    ],
}

refinement = {
    "themes": themes,
    "mapTheme": "clay",
    "biome": {"kind": "solid", "id": 35},
    "modifiers": modifiers,
    "roomStyles": {"spawn": {"library": "brick-roofed-terracotta-and-oak-house"}},
    "dressing": {"styles": styles, "props": props},
    "authors": ["Sonnet 5.6"],
    "created": "2026-12-24",
}

for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    (HERE / f"{SLUG}.{name}.json").write_text(json.dumps(document, indent=1) + "\n")
print("wrote", SLUG)
