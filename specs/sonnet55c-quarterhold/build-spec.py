#!/usr/bin/env python3
"""Quarterhold: four teams on rot_90, capture the wool.

Four home islands, each with a lane to a hollowed middle and a wool hall under a bedrock roof off the lane's side;
the build zones bridge the gaps. Writes layout, intent and refinement, driving the studio it is given so the play
pieces arrive with every image the symmetry draws."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(HERE))
from pilotc_common import *  # noqa: E402,F401,F403
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

SLUG = os.path.basename(HERE)
Y = 12

# ── ground ────────────────────────────────────────────────────────────────────────────────────────────────
UNIT = [
    poly("home", [[-34, 74], [-12, 66], [14, 68], [34, 76], [38, 98], [20, 112], [-18, 112], [-38, 96]], Y,
         kind="lasso"),
    rect("lane", -9, 30, 9, 76, Y),
    rect("strip", 9, 44, 27, 51, Y - 1),
    rect("yard", -31, 38, -9, 54, Y),
    spire("needle", -16, 104, 2.2, Y, 13, sunk=2),
    spire("stump", 27, 80, 3, Y, 6, sunk=1),
    box("ruin-a", 14, 84, 15, 90, Y, 5, sunk=1),
    box("ruin-b", 14, 84, 20, 85, Y, 4, sunk=1),
    box("ruin-c", 19, 84, 20, 90, Y, 3, sunk=1, turn=0),
]
CENTRE = [circle("centre", 0, 0, 17, Y + 1)]
HALL = [dict(id="hall", type="polygon", operation="enclose", floor=0, height=Y - 2,
             vertices=[[27, 34], [57, 34], [57, 62], [27, 62]], clearance=13, cover=2,
             entries=[{"edge": 3, "width": 7, "rise": 1}])]
# edge 3 is the left side (x = 27) from vertex 3 to vertex 0: it runs along z, as an entry needs

layout = {
    "layers": [
        {"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": UNIT + CENTRE,
            "groups": [{"id": "unit", "name": "Team unit", "mirrors": True, "shapeIds": [s["id"] for s in UNIT]},
                       {"id": "mid", "name": "Middle", "mirrors": False, "shapeIds": [s["id"] for s in CENTRE]}]}},
        {"id": "hall", "name": "Wool hall", "base_y": 0, "layout": {
            "shapes": HALL,
            "groups": [{"id": "halls", "name": "Hall", "mirrors": True, "shapeIds": ["hall"]}]}},
    ],
}

# ── paint: one theme, finished by the ground's angle ──────────────────────────────────────────────────────
GRASS_SET = depth_stack(noise(3, 9, [COARSE, GRASS, GRASS, GRASS, PODZOL]), DIRT)
SOIL_SET = depth_stack(cell(5, 3, [DIRT, COARSE, SPRUCE]), DIRT)
ROCK_SET = depth_stack(cell(7, 3, [STONE, ANDESITE, COBBLE]), STONE)
moor = theme(
    fill=STONE, wall=cell(9, 3, [STONE, ANDESITE, GRANITE], rise=1),
    surface=banded("slope", [(26, GRASS_SET), (14, SOIL_SET), (50, ROCK_SET)]),
    rim=ANDESITE)

# ── terraform ─────────────────────────────────────────────────────────────────────────────────────────────
modifiers = [
    {"id": "gullies", "op": "gullies", "mask": mask(ellipse(-24, 96, 13, 13)), "count": 5, "depth": 3,
     "wander": 0.7, "sharpness": 3},
    {"id": "spine", "op": "road", "mask": mask(line([[0, 88], [0, 70], [0, 44], [0, 30]], 6)), "grade": 0.25,
     "shoulder": 4},
    {"id": "dish", "op": "crater", "mask": mask(ellipse(0, 0, 8, 8)), "floor": 10, "flat": 2, "slope": 1, "melt": 2},
    # a tunnel network under each home island: three tunnels that meet at one junction
    {"id": "under-a", "op": "tunnel", "mask": mask(line([[-36, 100, 12], [-22, 84, 7]], 4)), "sag": 1,
     "max_climb": 0.5, "cover": 3, "mouth": 3},
    {"id": "under-b", "op": "tunnel", "mask": mask(line([[-22, 84, 7], [-9, 71, 12]], 4)), "sag": 1,
     "max_climb": 0.5, "cover": 3, "mouth": 3},
    {"id": "under-c", "op": "tunnel", "mask": mask(line([[-22, 84, 7], [-32, 72, 12]], 4)), "sag": 1,
     "max_climb": 0.5, "cover": 3, "mouth": 3},
]

# ── dressing ──────────────────────────────────────────────────────────────────────────────────────────────
dressing = {
    "styles": {
        "birch": {"library": "birch-3"},
        "oak": {"library": "oak-3"},
        "round-rock": {"kind": "boulder", "form": "round", "size": 2.6, "rock": cell(11, 3, [STONE, ANDESITE, COBBLE])},
        "waystone": {"kind": "recipe", "label": "object", "parts": [{"name": "body", "blocks": (
            [[0, 0, 0, 1, 0], [1, 0, 0, 1, 0], [0, 0, 1, 1, 0], [1, 0, 1, 1, 0]]
            + [[0, 1, 0, 98, 1], [1, 1, 0, 98, 0], [0, 1, 1, 98, 0], [1, 1, 1, 98, 1]]
            + [[0, 2, 0, 98, 0], [1, 2, 1, 98, 0], [0, 3, 0, 44, 5], [1, 3, 1, 44, 5], [0, 3, 1, 98, 3]])}], "builder": "Sonnet 5.5"},
    },
    "props": [
        {"kind": "fluid", "id": "brook", "shape": "channel", "form": "natural", "fluid": "water",
         "points": [[-33, 70], [-29, 78], [-31, 88], [-33, 100]], "radius": 2, "depth": 2, "seed": 4},
        {"kind": "recipe", "id": "tree-1", "x": 30, "z": 86, "style": "birch", "seed": 1},
        {"kind": "recipe", "id": "tree-2", "x": -17, "z": 92, "style": "oak", "seed": 2},
        {"kind": "recipe", "id": "tree-3", "x": -24, "z": 98, "style": "birch", "seed": 3},
        {"kind": "boulder", "id": "rock-1", "x": 28, "z": 92, "style": "round-rock", "seed": 1},
        {"kind": "boulder", "id": "rock-2", "x": -14, "z": 86, "style": "round-rock", "seed": 2},
        {"kind": "recipe", "id": "waystone-1", "x": 14, "z": 92, "style": "waystone"},
        {"kind": "chest", "id": "chest-1", "x": 10, "z": 96, "turn": 0, "items": []},
        {"kind": "chest", "id": "chest-2", "x": -10, "z": 96, "turn": 0, "items": []},
    ],
}

# the spawn is a hand-set house: stone brick walls banded with dark oak, a gabled roof
spawn_house = {
    "foundation": {"plate": {"extent": 1, "stack": {"ending": "hold", "bands": [{"material": COBBLE, "thickness": 1}]}},
                   "footing": None},
    "roof": {"form": "gable", "pitch": 1, "overhang": 1, "ridgeCap": False, "hole": False,
             "body": {"kind": "solid", "id": 5, "data": 5}, "verge": {"kind": "solid", "id": 5, "data": 5},
             "gable": STONEBRICK},
    "wall": {"extent": 7, "stack": {"ending": "cycle", "bands": [
        {"material": STONEBRICK, "thickness": 2}, {"material": cell(13, 3, [STONEBRICK, MOSSBRICK, STONE]), "thickness": 3}]}},
    "post": None, "head": None,
    "windows": {"form": "none"}, "storeys": [], "porch": None, "front": None,
    "beams": {"block": -1, "data": 0, "reach": 1, "any": False},
    "doorway": {"door": "air", "height": 3},
}
wool_hall = {
    "wall": {"extent": 6, "stack": {"ending": "hold", "bands": [
        {"material": cell(15, 3, [STONEBRICK, STONE, ANDESITE], rise=1), "thickness": 3},
        {"material": {"kind": "teamTint", "blockId": 35, "neutral": STONEBRICK}, "thickness": 1},
        {"material": cell(15, 3, [STONEBRICK, STONE, ANDESITE], rise=1), "thickness": 2}]}},
    "foundation": {"plate": {"extent": 1, "stack": {"ending": "hold", "bands": [{"material": STONE, "thickness": 1}]}},
                   "footing": None},
    "roof": {"form": "flat", "overhang": 0, "hole": False, "body": STONEBRICK, "verge": STONEBRICK},
    "post": None, "head": None, "windows": {"form": "none"}, "storeys": [], "porch": None, "front": None,
    "beams": {"block": -1, "data": 0, "reach": 1, "any": False},
    "doorway": {"door": "stainedGlassPane", "height": 3},
}

refinement = {
    "created": "2026-12-18", "authors": ["Sonnet 5.5"],
    "themes": {"moor": moor}, "mapTheme": "moor",
    "roomStyles": {"spawn": spawn_house, "wool": wool_hall},
    "paint": cave_rules(), "modifiers": modifiers, "dressing": dressing,
}

BASE_INTENT = {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"},
                         {"id": "green", "name": "Green", "color": "green"},
                         {"id": "yellow", "name": "Yellow", "color": "yellow"}],
               "maxPlayers": 32, "gamemodes": ["ctw"],
               "symmetry": {"mode": "rot_90", "centerX": 0, "centerZ": 0},
               "meta": {"name": "Quarterhold", "created": "2026-12-18", "authors": [{"name": "Sonnet 5.5"}]}}

PIECES = [
    dict(kind="spawn", minX=-7, minZ=90, maxX=7, maxZ=104, team="red"),
    dict(kind="woolRoom", minX=40, minZ=41, maxX=54, maxZ=55, team="red"),
    dict(kind="buildArea", minX=-9, minZ=17, maxX=9, maxZ=30),
    dict(kind="wall", points=[[-9, 60], [1, 60]], team="red"),
]

if __name__ == "__main__":
    write(HERE, SLUG, "layout", layout)
    write(HERE, SLUG, "refinement", refinement)
    held = store_and_place(SLUG, layout, BASE_INTENT, refinement, PIECES)
    for wool in held["wools"]:
        wool["layer"] = "enclosure hall"
    write(HERE, SLUG, "intent", held)
