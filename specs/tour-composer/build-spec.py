#!/usr/bin/env python3
"""Writes tour-composer's layout and intent: a capture-the-wool board under rot_180 that starts as a composed board
(`POST /compose/map`, the descriptor in tour-composer.compose.json) and is taken over by hand.

The composer lays the team unit: a spawn, a hub, a frontline, two wool pieces and a neutral mid stone. The take-over
gives each piece its own height and theme, turns the far wool lane into an enclosure (a hall under a roof whose
entry faces the hub, with the wool room at its end), dresses the hub as a walled court with houses and trees, lays
paths of every stroke style, and states the play pieces the composer leaves out: approach walls, defence chests,
iron cubes, a water lane, build holes, spawn and wool houses, and a paint rule over the steep ground.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tour-composer "Tour Composer" --override

Drawn half: the red team unit, z > 0.
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tour-suite"))
from tour import *  # noqa: E402,F401,F403

SLUG, NAME = "tour-composer", "Tour Composer"
DESCRIPTOR = {"players": 12, "teams": 2, "symmetry": "rot_180", "cell": 4, "seed": 24,
              "composerVersion": "sketch-gated-1", "schema": 1}

HEIGHTS = {"frontline-9": 9, "hub-9": 10, "spawn-9": 12, "wool-a-9": 10, "wool-b-9": 11, "mid-stone-0-9": 9}

TURF = noise(51, 3, cell(52, 2, GRASS, COARSE), GRASS, GRASS, GRASS)
ROCK = {"kind": "turbulence", "seed": 53, "scale": 4, "octaves": 2, "stops": [STONE, ANDESITE, COBBLE, STONE], "rise": 1}
VEINED = {"kind": "electric", "seed": 54, "scale": 6, "octaves": 2, "stops": [STONE, DIORITE, STONE, ANDESITE],
          "rise": 1}
FLAGS = {"kind": "voronoi", "seed": 55, "cellSize": 4, "bands": [{"material": STONE_BRICK, "thickness": 1},
                                                                 {"material": SMOOTH_STONE, "thickness": 4}],
         "rise": 0}
STRIPES = {"kind": "wallRun", "runs": [{"material": STONE_BRICK, "length": 5}, {"material": MOSSY_BRICK, "length": 2}]}
SLANT = {"kind": "wallDiagonal", "slope": 1, "runs": [{"material": BRICKS, "length": 3},
                                                       {"material": HARD_CLAY, "length": 3}]}
FRAMED = {"kind": "wallFrame", "edge": {"kind": "laidLog", "id": 17, "data": 1}, "fill": SPRUCE, "angle": 45,
          "thickness": 1}
COURT = {"kind": "banded", "axis": "inward", "stack": {"ending": "handOver", "bands": [
    {"material": STONE_BRICK, "thickness": 1}, {"material": FLAGS, "thickness": 3},
    {"material": {"kind": "checker", "size": 2, "even": SMOOTH_STONE, "odd": ANDESITE}, "thickness": 2}]}}
TERRACE = {"kind": "banded", "axis": "height", "from": 9, "stack": {"ending": "cycle", "bands": [
    {"material": depth((TURF, 1), (DIRT, 2)), "thickness": 2}, {"material": depth((COARSE, 1), (DIRT, 2)), "thickness": 1}]}}
SPAWN_FLOOR = {"kind": "teamTint", "blockId": 159, "neutral": HARD_CLAY}
TIMBER = {"kind": "logChecker", "size": 2, "id": 17, "data": 1}

THEMES = {
    "green": theme(slope_finish(TURF, COARSE, ROCK), ROCK, rim_edges="void"),
    "court": theme(COURT, STRIPES, rim_edges="boundary", surface_depth=1),
    "front": theme(TERRACE, VEINED, rim_edges="void"),
    "spawn": theme(SPAWN_FLOOR, SLANT, rim_edges="void", surface_depth=1),
    "wool": theme(slope_finish(TURF, COARSE, ROCK), FRAMED, rim_edges="void"),
    "stone": theme(VEINED, TIMBER, rim_edges="void", surface_depth=2),
}
ROOM_HEIGHTS = {"spawn-red": 12, "spawn-blue": 12, "wool-red-red": 10, "wool-blue-blue": 10, "wool-red-orange": 11,
                "wool-blue-light_blue": 11}
SHAPE_THEMES = {"frontline-9": "front", "hub-9": "court", "spawn-9": "spawn", "wool-a-9": "wool", "wool-b-9": "green",
                "mid-stone-0-9": "stone"}


def composed():
    """The composed board as the studio hands it over, read back and its scratch map deleted."""
    import drive
    _, made = drive.call("POST", "/compose/map", DESCRIPTOR)
    slug = made["slug"]
    _, layout = drive.call("GET", f"/map/{slug}/sketch")
    _, intent = drive.call("GET", f"/map/{slug}/intent")
    drive.call("DELETE", f"/map/{slug}", fatal=False)
    return layout, intent


def hall(shape):
    """The far wool lane as an enclosure: its own outline as the hall's floor, one entry on its hub edge."""
    shape["operation"] = "enclose"
    shape["clearance"] = 13
    shape["cover"] = 2
    shape["entries"] = [{"edge": 0, "width": 5, "lip": 2}]
    return shape


def extra_shapes():
    """Shapes the take-over adds to the team unit: a raised dais on the hub, a flight up to the spawn, a sunk
    pit in the wool-b piece, and a rough-edged causeway to the mid stone."""
    return [
        {"id": "hub-dais", "type": "circle", "operation": "add", "center_x": -8, "center_z": 56, "radius": 3,
         "floor": 0, "height": 2, "height_mode": "raise", "skirt": 0, "material": QUARTZ, "keepClear": True},
        {"id": "hub-plaza", "type": "rectangle", "operation": "add", "min_x": -4, "min_z": 66, "max_x": 4, "max_z": 72,
         "floor": 0, "height": 10, "override": True, "relief_scope": "hold", "theme": "court"},
        {"id": "spawn-flight", "type": "polyline", "operation": "add", "vertices": [[14, 62], [18, 62]],
         "radius": 2, "floor": 0, "height": 10, "anchor_heights": [10, 12], "relief_scope": "hold",
         "material": STONE_BRICK, "stroke_ends": "round"},
        {"id": "wool-b-pit", "type": "lasso", "operation": "add",
         "vertices": [[-36, 58], [-30, 57], [-26, 60], [-28, 65], [-35, 65]],
         "floor": 0, "height": 3, "height_mode": "sink", "skirt": 1},
        {"id": "mid-causeway", "type": "polyline", "operation": "add", "vertices": [[0, 20], [3, 14], [0, 8]],
         "radius": 2, "floor": 0, "height": 9, "stroke_edge": "rough", "stroke_seed": 7, "theme": "stone"},
        {"id": "hub-moat", "type": "circle", "operation": "subtract", "center_x": 12, "center_z": 54, "radius": 2},
        {"id": "front-hedge", "type": "polygon", "operation": "add", "floor": 0, "height": 1, "height_mode": "drape",
         "vertices": [[-12, 30], [-6, 30], [-6, 31], [-12, 31]], "material": solid(18, 4),
         "controls": {"0": {"out": [-9, 29]}}},
        {"id": "front-ribbon", "type": "polyline", "operation": "add", "vertices": [[6, 24], [9, 30], [6, 36]],
         "radius": 1.5, "floor": 0, "height": 9, "stroke_edge": "tapered", "theme": "front"},
    ]


def dressing():
    styles = tree_styles(["oak-3", "birch-4", "dense-oak-2", "willow-3"])
    styles["block"] = {"kind": "boulder", "form": "round", "size": 2, "width": 1.0, "height": 0.9, "mossy": False,
                       "rock": noise(92, 2, STONE, ANDESITE)}
    styles["cairn"] = {"kind": "boulder", "form": "cairn", "size": 2, "width": 1.0, "height": 1.2, "mossy": False,
                       "rock": noise(93, 2, COBBLE, MOSSY)}
    house_style = library_style("brick-townhouse")
    props = [
        {"id": "hub-oak", "kind": "tree", "seed": 501, "x": -10, "z": 46, "style": "oak-3"},
        {"id": "hub-birch", "kind": "tree", "seed": 502, "x": 11, "z": 47, "style": "birch-4"},
        {"id": "front-willow", "kind": "tree", "seed": 503, "x": 8, "z": 34, "style": "willow-3", "turn": 90},
        {"id": "wool-b-oak", "kind": "tree", "seed": 504, "x": -36, "z": 64, "style": "dense-oak-2"},
        {"id": "hub-boulder", "kind": "boulder", "seed": 505, "x": -14, "z": 44, "style": "block",
         "restsItsEdgeOnRoutes": True},
        {"id": "mid-cairn", "kind": "boulder", "seed": 506, "x": 4, "z": 2, "style": "cairn"},
        {"id": "hub-house", "kind": "house", "seed": 507, "front": "north", "style": house_style,
         "wings": [{"corners": [[6, 70], [13, 77]]}]},
        {"id": "spawn-road", "kind": "stroke", "seed": 508, "style": "solid", "points": [[14, 62], [4, 62], [0, 52]],
         "radius": 1.5, "claimsGround": True, "pave": cell(61, 2, GRAVEL, ANDESITE)},
        {"id": "hub-track", "kind": "stroke", "seed": 509, "style": "worn", "coverage": 0.6,
         "points": [[0, 52], [-6, 44], [-2, 38]], "radius": 1.5, "pave": COARSE},
        {"id": "wool-a-way", "kind": "stroke", "seed": 510, "style": "stones", "points": [[-4, 62], [-10, 72], [-10, 80]],
         "radius": 1, "pave": COBBLE},
        {"id": "wool-b-way", "kind": "stroke", "seed": 511, "style": "rough", "wander": 2, "wanderLength": 8,
         "points": [[-14, 58], [-22, 54], [-34, 50]], "radius": 1.5, "pave": GRAVEL},
        {"id": "front-taper", "kind": "stroke", "seed": 512, "style": "tapered", "ends": "round",
         "points": [[-2, 38], [-2, 28], [0, 22]], "radius": 1.5, "pave": SAND},
        {"id": "hub-cloud", "kind": "cloud", "seed": 513, "x": 20, "z": 30, "height": {"at": 40}, "form": "bank", "size": 6},
        {"id": "mid-cloud", "kind": "cloud", "seed": 514, "x": -30, "z": 10, "height": {"at": 44}, "form": "twin", "size": 5},
        {"id": "hub-flora", "kind": "flora", "seed": 515, "points": [[-16, 40], [16, 40], [16, 56], [-16, 56]],
         "spec": {"coverage": 0.15, "scale": 8, "fernShare": 0.2, "flowerShare": 0.3}},
    ]
    return {"styles": styles, "props": props}


def take_over(layout):
    layer = layout["layers"][0]
    shapes = layer["layout"]["shapes"]
    for shape in shapes:
        sid = shape["id"]
        if sid in HEIGHTS:
            shape["height"] = HEIGHTS[sid]
            shape["theme"] = SHAPE_THEMES[sid]
        if sid == "wool-a-9":
            hall(shape)
    for sid, room in (layout.get("rooms") or {}).items():
        room["height"] = ROOM_HEIGHTS[sid]
        room["height_authored"] = True
        if sid.startswith("wool-"):
            room["material"] = CLAY
    for shape in shapes:
        if shape.get("role") in ("spawn", "woolRoom"):
            shape["height"] = ROOM_HEIGHTS[shape["id"]]
    added = extra_shapes()
    shapes.extend(added)
    team = next(g for g in layer["layout"]["groups"] if g["id"] == "team")
    team["shapeIds"] = [s for s in team["shapeIds"] if s != "mid-stone-0-9"] + [s["id"] for s in added
                                                                                 if s["id"] != "mid-causeway"]
    layer["layout"]["groups"].append({"id": "mid", "name": "Mid stone", "mirrors": False,
                                      "shapeIds": ["mid-stone-0-9"]})
    team["shapeIds"].append("mid-causeway")
    layout["themes"] = THEMES
    layout["mapTheme"] = "green"
    layout["dressing"] = dressing()
    layout["modifiers"] = [
        {"id": "wool-b-swell", "op": "mound", "rise": 3, "soft": 0.6, "mask": {"mirror": True,
                                                                          "areas": [ellipse((-34, 64), 6, 4)]}},
        {"id": "hub-trim", "op": "noise", "seed": 3, "mode": "cut", "mask": {"mirror": True,
                                                                       "areas": [ellipse((0, 30), 10, 8)]},
         "sizes": [{"cell": 8, "octaves": 1, "rise": 1}]},
    ]
    layout["paint"] = [
        {"id": "steep-gravel", "name": "Gravel on the steep", "material": GRAVEL, "depth": 1, "slope": [40, None]},
        {"id": "high-snow", "name": "Snow over the spawn", "material": SNOW, "depth": 1, "y": [13, None],
         "off": True},
    ]
    layout["roomStyles"] = {"spawn": library_style("spruce-roofed-stone-cottage"),
                            "wool": library_style("latticed-banded-stone-house")}
    layout["loadouts"] = {"defense": [{"item": "stone", "count": 64}, {"item": "planks", "count": 32},
                                   {"item": "cooked_beef", "count": 8}]}
    layout["biome"] = {"kind": "noise", "seed": 9, "scale": 64, "octaves": 2, "stops": [1, 4, 1, 27]}
    return layout


def pieces(drive, intent):
    add = piece_adder(drive, SLUG)
    add(kind="wall", points=[[-24, 56], [-24, 62]], team="red")
    add(kind="chest", minX=-6, minZ=82, maxX=-5, maxZ=83, team="red")
    add(kind="ironCube", minX=22, minZ=58, maxX=23, maxZ=59, team="red")
    add(kind="waterLane", minX=-4, minZ=8, maxX=4, maxZ=20)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    spawn = next(s for s in stored["spawns"] if s["team"] == "red")
    drive.call("PUT", f"/map/{SLUG}/intent/pieces/{spawn['id']}/house", {"house": {
        "wings": [{"corners": [[21, 57], [27, 63]]}, {"corners": [[22, 64], [26, 67]]}],
        "style": library_style("spruce-roofed-stone-cottage")}}, fatal=False)
    wool = next(w for w in stored["wools"] if w["id"] == "wool-red-orange")
    drive.call("PUT", f"/map/{SLUG}/intent/pieces/{wool['id']}/doors", {"doors": [{"edge": "east"}]}, fatal=False)
    drive.call("PUT", f"/map/{SLUG}/intent/pieces/{wool['id']}/house", {"house": {
        "wings": [{"corners": [[-39, 45], [-30, 51]]}], "style": library_style("latticed-banded-stone-house")}},
               fatal=False)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    for w in stored["wools"]:
        if w["id"] in ("wool-red-red", "wool-blue-blue"):
            w["layer"] = "enclosure wool-a-9"
    stored["build"]["mode"] = "void"
    stored["build"]["maxHeight"] = 40
    stored["build"]["holes"] = [{"points": [[-2, -2], [2, -2], [2, 2], [-2, 2]]}]
    stored["meta"] = {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []}
    return stored


def main():
    import drive
    layout, intent = composed()
    layout = take_over(layout)
    intent["meta"] = {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []}
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": intent,
                                              "note": "the composed board taken over, for the pieces"})
    stored = pieces(drive, intent)
    write(HERE, SLUG, intent=stored, layout=layout, compose=DESCRIPTOR)


if __name__ == "__main__":
    main()
