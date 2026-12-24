#!/usr/bin/env python3
"""Olive Ford: capture the flag, two teams, rot_180. Writes the layout, intent and refinement."""
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import drive  # noqa: E402
import showcase  # noqa: E402

SLUG = os.path.basename(HERE)


def get(path):
    request = urllib.request.Request(drive.endpoint() + path, headers=drive.signed({}))
    with urllib.request.urlopen(request, timeout=120) as answer:
        return json.load(answer)


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(size, *palette, seed=3):
    return {"kind": "cell", "seed": seed, "cellSize": size, "palette": list(palette)}


def band(material, thickness):
    return {"material": material, "thickness": thickness}


def banded(axis, *bands, **more):
    return {"kind": "banded", "axis": axis, "stack": {"bands": list(bands), "ending": "hold"}, **more}


def rect(shape_id, x0, z0, x1, z1, floor, height, material=None, operation="add"):
    shape = {"id": shape_id, "type": "rectangle", "operation": operation,
             "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": height}
    if material:
        shape["material"] = material
    return shape


def layer(layer_id, shapes, **more):
    group = {"id": layer_id + "-group", "name": layer_id, "mirrors": True, "shapeIds": [s["id"] for s in shapes]}
    return {"id": layer_id, "name": layer_id, "base_y": 0, "layout": {"shapes": shapes, "groups": [group]}, **more}


GRASS, DIRT, COARSE = solid(2), solid(3), solid(3, 1)
ROCK = cell(3, solid(1), solid(1, 5), solid(4))
CLAY = solid(172)

theme = {
    "surface": {"material": banded("slope",
                                   band(banded("depth", band(GRASS, 1), band(DIRT, 2)), 32),
                                   band(cell(2, DIRT, COARSE), 14),
                                   band(ROCK, 44)), "depth": 3},
    "wall": banded("height", band(solid(24), 3), band(CLAY, 2), band(solid(159, 1), 1), band(solid(24), 2),
                   band(CLAY, 3)),
    "fill": {**ROCK, "rise": 2},
    "rim": {"enabled": False},
}

# The north team's half. The other half is the half turn.
ISLAND = [[-34, -84], [-12, -86], [6, -83], [30, -85], [36, -72], [34, -58], [36, -44], [33, -28],
          [36, -16], [-36, -16], [-34, -34], [-36, -52], [-33, -68]]
ground = [{"id": "land", "type": "polygon", "operation": "add", "vertices": ISLAND, "floor": 0, "height": 12}]


# The bridge: deck level with both banks, fence rails with end posts, stone piers in the river.
DECK = solid(5, 1)
FENCE = solid(188)
PIER = solid(98)
deck = [rect("bridge-deck", -3, -63, 3, -50, 11, 1, DECK)]
rails = [rect("rail-w", -3, -63, -2, -50, 12, 1, FENCE), rect("rail-e", 2, -63, 3, -50, 12, 1, FENCE)]
for name, x, z in (("a", -3, -63), ("b", 2, -63), ("c", -3, -51), ("d", 2, -51)):
    rails.append(rect("post-" + name, x, z, x + 1, z + 1, 12, 2, FENCE))
piers = [rect("pier-" + str(i), x, z, x + 1, z + 1, 8, 3, PIER)
         for i, (x, z) in enumerate(((-3, -59), (2, -59), (-3, -54), (2, -54)))]

# The olive press: a three-walled shed open to the road, seated on the ground, with a floor of its own.
SAND = solid(24, 2)
walls = [rect("press-north", 19, -46, 28, -45, 0, 6, SAND), rect("press-south", 19, -38, 28, -37, 0, 6, SAND),
         rect("press-post-ne", 27, -46, 28, -45, 0, 6, solid(17)), rect("press-post-se", 27, -38, 28, -37, 0, 6, solid(17)),
         rect("press-post-n", 19, -46, 20, -45, 0, 6, solid(17)), rect("press-post-s", 19, -38, 20, -37, 0, 6, solid(17)),
         rect("millstone", 23, -45, 25, -44, 0, 3, solid(1, 6))]
roof = [rect("press-roof", 19, -46, 28, -37, 6, 1, solid(5, 4))]
floor = [rect("press-floor", 18, -45, 27, -38, 0, 1, solid(98))]

things = [{"id": "bridge", "kind": "object", "name": "ford bridge"},
          {"id": "press", "kind": "object", "name": "olive press"}]
layers = [layer("ground", ground),
          layer("bridge-deck", deck, thing="bridge"),
          layer("bridge-rails", rails, thing="bridge"),
          layer("bridge-piers", piers, thing="bridge"),
          layer("press-walls", walls, thing="press", seat="ground"),
          layer("press-roof", roof, thing="press"),
          layer("press-floor", floor, seat="ground")]

ROAD = cell(2, DIRT, COARSE, CLAY, seed=9)


def road(road_id, radius, *points, wander=1, pave=ROAD):
    return {"kind": "stroke", "id": road_id, "points": [list(p) for p in points], "radius": radius,
            "style": "solid", "pave": pave, "claimsGround": True, "wander": wander, "wanderLength": 14}


def house(house_id, x0, z0, x1, z1, front):
    return {"kind": "house", "id": house_id, "wings": [{"corners": [[x0, z0], [x1, z1]]}],
            "front": front, "style": "townhouse"}


def tree(tree_id, x, z, style, turn=0):
    return {"kind": "recipe", "id": tree_id, "x": x, "z": z, "turn": turn, "style": style}


rows = {r["name"]: r for r in get("/room-styles")}
townhouse = json.loads(rows["dark-oak-roofed-orange-clay-cottage"]["style"])
boulders = {r["name"]: r["id"] for r in get("/boulder-styles")}
erratic = json.loads(get("/boulder-styles/%d/json" % boulders["cairn"])["styleJson"])
library = showcase.trees()

styles = {"townhouse": {"kind": "house", "shell": townhouse},
          "erratic": erratic,
          "olive": library["olive-1"]["style"],
          "olive-small": library["olive-4"]["style"],
          "willow": library["willow-2"]["style"]}

props = [
    {"kind": "fluid", "id": "river", "layer": "ground", "fluid": "water", "shape": "channel",
     "points": [[-27, -56], [-12, -57], [0, -57], [14, -55], [27, -56]], "radius": 4, "depth": 2, "level": 10,
     "form": "natural", "ends": "round", "edge": 1, "shore": 2, "bank": cell(2, solid(12), DIRT)},
    road("road-door", 2.0, (4.5, -74.5), (1.5, -71.5), (0.5, -63.5), wander=0),
    road("road-bridge", 2.0, (0.5, -63.5), (0.5, -49.5), wander=0, pave=DECK),
    road("road-home", 2.0, (0.5, -49.5), (-4.5, -45.5), wander=0),
    road("road-flag", 2.0, (-4.5, -45.5), (-13.5, -41.5)),
    road("road-front", 2.0, (-13.5, -41.5), (-9.5, -30.5)),
    road("road-cross", 2.0, (-9.5, -30.5), (0.5, -23.5), (0.5, -16.5)),
    road("road-press", 1.5, (-4.5, -45.5), (8.5, -41.5), (23.5, -41.5), (32.5, -41.5), (31.5, -32.5), (10.5, -29.5), (-9.5, -30.5)),
    road("road-mill", 1.5, (0.5, -63.5), (-8.5, -67.5), (-16.5, -71.5), wander=0),
    road("road-loft", 1.5, (0.5, -63.5), (10.5, -64.5), (20.5, -68.5)),
    house("house-mill", -25, -76, -17, -66, "east"),
    house("house-loft", 21, -73, 29, -65, "west"),
    {"kind": "boulder", "id": "rock-bridge", "x": 11, "z": -48, "turn": 90, "style": "erratic"},
    tree("willow-west", -26, -46, "willow"),
    tree("olive-a", -26, -27, "olive", 0),
    tree("olive-b", -17, -26, "olive-small", 90),
    tree("olive-c", 27, -22, "olive", 90),
    tree("olive-d", -28, -79, "olive-small", 270),
    tree("olive-e", -30, -66, "olive", 180),
    {"kind": "flora", "id": "scrub", "points": ISLAND,
     "spec": {"coverage": 0.1, "scale": 12, "fernShare": 0.0, "flowerShare": 0.15, "tallShare": 0.05,
              "deadBushShare": 0.0}},
]

layout = {
    "setup": {"bbox": {"min_x": -60, "max_x": 60, "min_z": -100, "max_z": 100}},
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "layers": layers,
    "things": things,
    "themes": {"savanna": theme},
    "mapTheme": "savanna",
    "biome": {"kind": "solid", "id": 35},
    "paint": [
        {"id": "sun-baked", "name": "sun-baked patches", "material": cell(2, COARSE, DIRT, seed=5),
         "slope": [-1, 30], "noise": {"cell": 9, "above": 0.6, "seed": 4}},
    ],
    "modifiers": [
        {"id": "flank-knoll", "op": "mound", "mask": {"areas": [{"kind": "ellipse", "at": [-27, -30], "rx": 11, "rz": 13}]},
         "rise": 5},
        {"id": "rough", "op": "noise", "mask": {"areas": [{"kind": "ellipse", "at": [-22, -76], "rx": 0, "rz": 0}]}},
    ],
    "roomStyles": {"spawn": townhouse},
    "dressing": {"styles": styles, "props": props},
}
del layout["modifiers"][1]

intent = {
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "spawns": [{"team": "red", "point": {"x": 9.5, "y": 12, "z": -74.5}, "yaw": 90,
                "protection": [{"points": [[-2, -81], [16, -81], [16, -66], [-2, -66]]}],
                "doors": [{"edge": "west"}], "house": {"wings": [{"corners": [[5, -79], [14, -70]]}]},
                "iron": [{"x": 0, "y": 12, "z": -79}]}],
    "flags": [{"team": "red", "name": "Red Flag", "posts": [{"name": "post", "at": {"x": -14, "y": 12, "z": -42}, "yaw": 0}]}],
    "observer": {"point": {"x": 0, "y": 30, "z": 0}, "yaw": 90},
    "build": {"mode": "void", "areas": [{"id": "crossing", "points": [[-36, -16], [36, -16], [36, 16], [-36, 16]]}]},
    "meta": {"name": "Olive Ford"},
}

refinement = {"authors": ["Sonnet 5.6"], "created": "2026-12-24"}

for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as handle:
        json.dump(document, handle, indent=1)
        handle.write("\n")
