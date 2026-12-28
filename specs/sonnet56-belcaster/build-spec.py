"""Belcaster: a destroy-the-core board. A bell founders' village on a green upland, each side's crucible in its casting yard."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import showcase  # noqa: E402

TREES = showcase.trees()

GROUND = 14


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cells(seed, size, *materials):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 70, "warp": 3, "palette": list(materials)}


def banded(axis, *bands):
    return {"kind": "banded", "axis": axis,
            "stack": {"bands": [{"material": material, "thickness": thickness} for material, thickness in bands],
                      "ending": "hold"}}


def theme(surface, wall, fill, depth=3):
    return {"surface": {"material": surface, "depth": depth}, "wall": wall, "fill": fill,
            "rim": {"material": solid(1), "depth": 1, "enabled": False}}


rock = cells(11, 5, solid(1), solid(1, 5), solid(4))
turf = banded("depth", (solid(2), 1), (solid(3), 2))
heath = theme(
    banded("slope", (turf, 34), (cells(3, 3, solid(3, 1), solid(3)), 10), (rock, 46)),
    dict(cells(7, 4, solid(1), solid(1, 5), solid(1)), rise=3), solid(1))
yard = theme(cells(21, 2, solid(4), solid(13), solid(1, 5)), solid(98), solid(1))

# One half, drawn north of the middle; the board is its own half turn.
land = [[-30, -97], [-10, -94], [8, -100], [34, -94], [41, -76], [35, -60], [45, -44], [40, -24],
        [24, -14], [-22, -14], [-34, -23], [-45, -44], [-39, -66], [-41, -86]]

shapes = [
    {"id": "land", "type": "polygon", "operation": "add", "vertices": land, "floor": 0, "height": GROUND,
     "theme": "heath"},
    {"id": "casting-yard", "type": "polygon", "operation": "add", "floor": 0, "height": GROUND, "theme": "yard",
     "vertices": [[1, -56], [14, -57], [18, -51], [17, -41], [11, -38], [2, -39], [-2, -46]]},
]

layout = {
    "setup": {"bbox": {"min_x": -60, "max_x": 60, "min_z": -124, "max_z": 124}},
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
        "shapes": shapes,
        "groups": [{"id": "north-half", "name": "North half", "mirrors": True,
                    "shapeIds": [shape["id"] for shape in shapes]}]}}],
}

intent = {
    "teams": [{"id": "red", "name": "Red", "color": "dark red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "spawns": [{
        "id": "red-spawn", "team": "red", "point": {"x": -10, "y": GROUND + 2, "z": -84}, "yaw": 0,
        "protection": [{"points": [[-17, -91], [-2, -91], [-2, -72], [-17, -72]]}],
        "house": {"wings": [{"corners": [[-15, -89], [-6, -81]]}]},
        "doors": [{"edge": "south", "x": -10, "z": -79}],
        "iron": [{"x": -5, "y": GROUND + 2, "z": -76}],
    }],
    "cores": [{"owner": "red", "name": "Crucible", "anchor": {"x": 7, "y": GROUND, "z": -50}}],
    "build": {"maxHeight": 42, "areas": [{"id": "crossing", "points": [[-22, -16], [22, -16], [22, 16], [-22, 16]]}]},
    "observer": {"point": {"x": 0, "y": 36, "z": 0}, "yaw": 90},
}

modifiers = [
    {"id": "back-ridge", "op": "mound", "mask": {"areas": [{"kind": "ellipse", "at": [-2, -110], "rx": 44, "rz": 20}]},
     "rise": 12},
    {"id": "west-hill", "op": "mound", "mask": {"areas": [{"kind": "ellipse", "at": [-37, -50], "rx": 19, "rz": 23}]},
     "rise": 11},
    {"id": "east-knoll", "op": "mound", "mask": {"areas": [{"kind": "ellipse", "at": [42, -70], "rx": 13, "rz": 16}]},
     "rise": 6},
    {"id": "yard-level", "op": "level", "mask": {"areas": [{"kind": "ellipse", "at": [8, -48], "rx": 17, "rz": 17}]},
     "top": GROUND, "inner": 1, "outer": 1.5},
    {"id": "bell-level", "op": "level", "mask": {"areas": [{"kind": "ellipse", "at": [-20, -59], "rx": 7, "rz": 8}]},
     "top": GROUND, "inner": 1, "outer": 1.5},
    {"id": "spawn-level", "op": "level", "mask": {"areas": [{"kind": "ellipse", "at": [-10, -83], "rx": 14, "rz": 13}]},
     "top": GROUND + 2, "inner": 1, "outer": 1.5},
    {"id": "cottage-level", "op": "level", "mask": {"areas": [{"kind": "ellipse", "at": [-27, -78], "rx": 9, "rz": 8}]},
     "top": GROUND, "inner": 1, "outer": 1.6},
    {"id": "hill-way", "op": "tunnel", "brush": "tube", "dress": False, "cover": 3, "mouth": 4,
     "mask": {"areas": [{"kind": "line", "width": 5, "points": [[-27, -26], [-38, -45], [-33, -68]]}]}},
]

road = cells(31, 2, solid(3, 1), solid(3), solid(5, 1))
dressing = {
    "styles": {
        "cottage": {"library": "dark-oak-roofed-stone-cottage", "kind": "house", "shell": {}},
        "foundry": {"library": "dark-oak-roofed-stone-brick-house", "kind": "house", "shell": {}},
        "rock": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 2.4,
                 "rock": cells(51, 2, solid(1), solid(1, 5), solid(4))},
        "grandfather": {"kind": "recipe", "label": "tree", "parts": TREES["dense-oak-3"]["style"]["parts"]},
        "oak": TREES["oak-3"]["style"], "oak-wide": TREES["oak-1"]["style"], "sapling": TREES["tiny-oak-2"]["style"],
        "bell-frame": {"kind": "recipe", "label": "object", "parts": [
            {"name": "plinth", "blocks": [[x, 0, z, 98, 0] for x in range(-4, 5) for z in range(-2, 3)]},
            {"name": "posts", "blocks": [[x, y, 0, 162, 1] for x in (-4, 4) for y in range(1, 11)]},
            {"name": "headstock", "blocks": [[x, 10, 0, 162, 5] for x in range(-3, 4)]},
            {"name": "crown", "blocks": [[0, 9, 0, 41, 0]]},
            {"name": "shoulder", "blocks": [[x, 8, z, 41, 0] for x in (-1, 0, 1) for z in (-1, 0, 1)
                                            if abs(x) + abs(z) < 2]},
            {"name": "waist", "blocks": [[x, y, z, 41, 0] for y in (6, 7) for x in (-1, 0, 1) for z in (-1, 0, 1)
                                         if abs(x) + abs(z) > 0]},
            {"name": "lip", "blocks": [[x, 5, z, 41, 0] for x in range(-2, 3) for z in range(-2, 3)
                                       if max(abs(x), abs(z)) == 2 and min(abs(x), abs(z)) < 2
                                       or (abs(x), abs(z)) == (1, 1) or (abs(x), abs(z)) in ((1, 0), (0, 1))]},
            {"name": "clapper", "blocks": [[0, y, 0, 101, 0] for y in (5, 6, 7)]},
        ]},
    },
    "props": [
        {"id": "foundry-hall", "kind": "house", "style": "foundry", "front": "west",
         "wings": [{"corners": [[24, -63], [33, -52]]}]},
        {"id": "west-cottage", "kind": "house", "style": "cottage", "front": "east",
         "wings": [{"corners": [[-34, -82], [-27, -75]]}]},
        {"id": "east-cottage", "kind": "house", "style": "cottage", "front": "west",
         "wings": [{"corners": [[20, -88], [28, -81]]}]},
        {"id": "quench-pond", "kind": "fluid", "fluid": "water", "shape": "pool", "radius": 2, "depth": 3, "shore": 2,
         "bank": cells(41, 2, solid(13), solid(3, 1)),
         "points": [[23, -43], [33, -43], [37, -34], [29, -27], [21, -33]]},
        {"id": "green", "kind": "flora", "points": land,
         "spec": {"coverage": 0.13, "scale": 14, "octaves": 2, "fernShare": 0.1, "flowerShare": 0.16,
                  "flowerScale": 9, "tallShare": 0.0}},
        {"id": "brink-rock", "kind": "boulder", "style": "rock", "x": 15, "z": -27},
        {"id": "foot-rock", "kind": "boulder", "style": "rock", "x": -11, "z": -23, "turn": 90},
        {"id": "tree-b", "kind": "recipe", "style": "oak-wide", "x": -34, "z": -29, "turn": 90},
        {"id": "tree-c", "kind": "recipe", "style": "sapling", "x": -24, "z": -92},
        {"id": "tree-d", "kind": "recipe", "style": "oak", "x": 13, "z": -77, "turn": 180},
        {"id": "tree-e", "kind": "recipe", "style": "sapling", "x": 12, "z": -92, "turn": 90},
        {"id": "bell", "kind": "recipe", "style": "bell-frame", "x": -20, "z": -59, "turn": 90},
        {"id": "spawn-road", "kind": "stroke", "radius": 2.5, "style": "solid", "pave": road, "wander": 2,
         "points": [[-9.5, -79.5], [-8.5, -68.5], [-4.5, -55.5], [-2.5, -40.5], [-1.5, -28.5], [0.5, -15.5]]},
        {"id": "foundry-road", "kind": "stroke", "radius": 1.5, "style": "solid", "pave": road, "wander": 1,
         "points": [[-4.5, -55.5], [8.5, -65.5], [17.5, -59.5], [23.5, -57.5]]},
        {"id": "cottage-road", "kind": "stroke", "radius": 1.5, "style": "solid", "pave": road, "wander": 1,
         "points": [[-8.5, -68.5], [-17.5, -74.5], [-26.5, -78.5]]},
    ],
}

refinement = {
    "themes": {"heath": heath, "yard": yard},
    "mapTheme": "heath",
    "modifiers": modifiers,
    "dressing": dressing,
    "biome": {"kind": "solid", "id": 1},
    "roomStyles": {"spawn": {"library": "dark-oak-roofed-stone-brick-house"}, "wool": None},
    "authors": ["Sonnet 5.6"],
    "created": "2026-12-24",
}

for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
