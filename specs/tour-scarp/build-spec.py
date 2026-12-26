#!/usr/bin/env python3
"""Writes tour-scarp's layout and intent: a destroy-the-core badland under a mirror across z = 0, built to state the
landform modifiers, a lofted shape, a mesa standing out of the stack, a deck over a canyon and an enclosed gallery.

Each half is a red-rock plateau. The spawn stands on a mesa at the back, a ridge runs behind it, a spire marks the
west corner, a scarp lifts the east flank, a canyon cuts across the west half with a plank deck over it, a river
runs from the back to the board's edge and falls into the void, and a road is graded from the spawn down to the
core's plateau. At the front a gallery under a roof gives a covered way across, the land raised over it and each mouth a block's step up onto flat ground.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tour-scarp "Tour Scarp" --override

Drawn half: z < 0, red.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tour-suite"))
from tour import *  # noqa: E402,F401,F403

SLUG, NAME = "tour-scarp", "Tour Scarp"
TOP = 16


def ellipse(centre, radius, radius_z=None, turn=0):
    area = {"type": "ellipse", "center_x": centre[0], "center_z": centre[1], "radius": radius, "turn": turn}
    return area if radius_z is None else {**area, "radius_z": radius_z}


def line(points, width):
    return {"type": "polyline", "vertices": [list(p) for p in points], "radius": width / 2}


def board():
    return {"type": "board"}


def polygon(points):
    return {"type": "polygon", "vertices": [list(p) for p in points]}

CLAYS = [solid(159, 1), solid(159, 4), HARD_CLAY, solid(159, 0), solid(159, 14), solid(159, 12)]
STRATA = {"kind": "banded", "axis": "height", "from": 0, "stack": {"ending": "cycle", "bands": [
    {"material": c, "thickness": t} for c, t in zip(CLAYS, (2, 1, 3, 1, 2, 2))]}}
SCRUB = noise(81, 3, RED_SAND, cell(82, 2, COARSE, RED_SAND), RED_SAND, solid(3, 1))
BADLAND = theme(slope_finish(SCRUB, RED_SAND, STRATA, cut=(25, 10, 55)), STRATA, rim_edges="drop",
                fill=depth((RED_SAND, 2), (STRATA, 1)))
MESA = theme(depth((SCRUB, 1), (RED_SAND, 2)), STRATA, rim_edges="drop")
DECK = theme({"kind": "checker", "size": 1, "even": SPRUCE, "odd": DARK_OAK},
             {"kind": "laidLog", "id": 17, "data": 1}, rim_edges="void", surface_depth=1)
THEMES = {"badland": BADLAND, "mesa": MESA, "deck": DECK}


def ground():
    land = {"id": "plateau", "type": "polygon", "operation": "add", "floor": 0, "height": TOP, "theme": "badland",
            "vertices": [[-70, -100], [70, -100], [72, -40], [60, -10], [-60, -10], [-72, -40]]}
    mesa = {"id": "spawn-mesa", "type": "polygon", "operation": "add", "floor": 0, "height": TOP + 6,
            "height_mode": "level", "skirt": 3, "theme": "mesa",
            "vertices": [[-12, -96], [12, -96], [14, -80], [-14, -80]]}
    knoll = {"id": "front-knoll", "type": "polygon", "operation": "add", "floor": 0, "height": TOP + 1,
             "theme": "badland", "vertices": [[30, -34], [44, -34], [44, -22], [30, -22]], "anchor_heights": [TOP + 1] * 4,
             "frames": [[[33, -31, 3], [41, -31, 3], [41, -25, 3], [33, -25, 3]],
                        [[36, -29, 6], [38, -29, 6], [38, -27, 6], [36, -27, 6]]]}
    core_shelf = {"id": "core-shelf", "type": "ellipse", "operation": "add", "center_x": -40, "center_z": -66,
                  "radius": 8, "floor": 0, "height": TOP + 2, "relief_scope": "hold", "theme": "mesa"}
    gallery = {"id": "gallery", "type": "polygon", "operation": "enclose", "floor": 0, "height": TOP,
               "vertices": [[-8, -40], [8, -40], [8, -14], [-8, -14]], "clearance": 6, "cover": 1,
               "theme": "badland",
               "entries": [{"edge": 0, "width": 5, "rise": 1, "place": 12},
                           {"edge": 2, "width": 5, "rise": 1, "place": 10}],
               "openings": [[[8, -30], [14, -30], [14, -26], [8, -26]]],
               "cores": [[[-2, -28], [1, -28], [1, -25], [-2, -25]]],
               "added_void": [[[-14, -24], [-8, -24], [-8, -18], [-14, -18]]],
               "no_void": [[[-14, -38], [-8, -38], [-8, -32], [-14, -32]]]}
    return [land, mesa, knoll, core_shelf, gallery]


def deck_layer():
    deck = {"id": "canyon-deck", "type": "rectangle", "operation": "add", "min_x": -58, "min_z": -52, "max_x": -52,
            "max_z": -30, "floor": 0, "height": 1, "theme": "deck"}
    return {"id": "deck", "name": "Canyon deck", "base_y": TOP + 1, "layout": {
        "shapes": [deck], "groups": [{"id": "deck-g", "name": "Deck", "mirrors": True, "shapeIds": ["canyon-deck"]}]}}


def terraform():
    mirrored = {"mirror": True}
    return [
        {"id": "back-ridge", "op": "ridge", "rise": 8, "wander": 3, "seed": 21,
         "mask": {**mirrored, "areas": [line([(-60, -96), (-20, -98), (20, -98), (60, -96)], 10)]}},
        {"id": "west-spire", "op": "spire", "top": TOP + 24, "taper": 1.8, "jag": 0.2, "seed": 22,
         "mask": {**mirrored, "areas": [ellipse((-62, -90), 5, 5)]}},
        {"id": "east-scarp", "op": "scarp", "height": 7, "side": 1, "cliff": 2, "talus": 5, "apron": 0.3,
         "mask": {**mirrored, "areas": [line([(44, -92), (50, -60), (46, -30)], 24)]}},
        {"id": "west-canyon", "op": "canyon", "depth": 10, "bed": 0.35, "wall": 2.5, "ledges": 3,
         "mask": {**mirrored, "areas": [line([(-70, -40), (-55, -42), (-40, -46), (-26, -44)], 14)]}},
        {"id": "back-river", "op": "river", "depth": 2, "water": 1, "bank": 3,
         "bed_material": cell(83, 2, GRAVEL, CLAY),
         "mask": {**mirrored, "areas": [line([(20, -80), (26, -60), (24, -40), (30, -20), (40, -12)], 6)]}},
        {"id": "core-road", "op": "road", "grade": 0.25, "shoulder": 4,
         "mask": {**mirrored, "areas": [line([(-10, -82), (-24, -76), (-34, -70)], 5)]}},
        {"id": "butte-east", "op": "butte", "top": TOP + 10, "cliff": 2, "talus": 5, "apron": 0.4, "jag": 0.12,
         "seed": 23, "mask": {**mirrored, "areas": [ellipse((58, -78), 6, 5, 20)]}},
        {"id": "centre-dip", "op": "crater", "floor": TOP - 2, "flat": 1, "slope": 0.6, "melt": 2,
         "mask": {"mirror": False, "areas": [ellipse((0, -12), 6, 2)], "leaves": ["gallery"]}},
        {"id": "scrub-roll", "op": "noise", "seed": 24,
         "mask": {**mirrored, "areas": [board()], "leaves": ["spawn-mesa", "core-shelf"]},
         "sizes": [{"cell": 14, "octaves": 2, "rise": 1.5}]},
        # the land raised round and over the gallery, so that no side of its bedrock shows
        {"id": "gallery-hill", "op": "level", "top": TOP + 8, "inner": 1.1, "outer": 1.9,
         "mask": {**mirrored, "areas": [polygon([(-15, -44), (15, -44), (15, -11), (-18, -11), (-18, -33),
                                                 (-15, -33)])], "leaves": ["gallery"]}},
    ]


def dressing():
    styles = tree_styles(["acacia-3", "acacia-5", "olive-4", "small-olive-2"])
    styles["sandrock"] = {"kind": "boulder", "form": "outcrop", "size": 3, "width": 1.4, "height": 0.8,
                          "rock": noise(95, 2, solid(24), RED_SAND, solid(179))}
    props = [
        {"id": "acacia-1", "kind": "recipe", "seed": 701, "x": -24, "z": -88, "style": "acacia-3"},
        {"id": "acacia-2", "kind": "recipe", "seed": 702, "x": 30, "z": -88, "style": "acacia-5"},
        {"id": "olive-1", "kind": "recipe", "seed": 703, "x": -50, "z": -20, "style": "olive-4"},
        {"id": "olive-2", "kind": "recipe", "seed": 704, "x": 54, "z": -48, "style": "small-olive-2"},
        {"id": "rock-1", "kind": "boulder", "seed": 705, "x": -26, "z": -30, "style": "sandrock"},
        {"id": "rock-2", "kind": "boulder", "seed": 706, "x": 20, "z": -50, "style": "sandrock"},
        {"id": "trail", "kind": "stroke", "seed": 707, "style": "worn", "coverage": 0.7,
         "points": [[0, -80], [0, -60], [0, -42]], "radius": 1.5, "pave": cell(84, 2, GRAVEL, solid(12, 1))},
    ]
    return {"styles": styles, "props": props}


def layout():
    shapes = ground()
    return {
        "setup": {"bbox": {"min_x": -80, "max_x": 80, "min_z": -110, "max_z": 110}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": shapes, "groups": [{"id": "red-half", "name": "Red half", "mirrors": True,
                                          "shapeIds": [s["id"] for s in shapes]}]}}, deck_layer()],
        "themes": THEMES, "mapTheme": "badland", "rooms": {},
        "paint": [{"id": "sand-drift", "name": "Sand drifting on the flat", "material": SAND, "depth": 1,
                   "slope": [None, 8], "noise": {"seed": 31, "cell": 10, "above": 0.7}},
                  {"id": "canyon-gravel", "name": "Gravel near the canyon", "material": GRAVEL,
                   "near": {"modifier": "west-canyon", "width": 2}}],
        "modifiers": terraform(),
        "roomStyles": {"spawn": library_style("brick-roofed-sandstone-house"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 37},
    }


def pieces(drive):
    add = piece_adder(drive, SLUG)
    add(kind="spawn", minX=-5, minZ=-94, maxX=5, maxZ=-84, team="red")
    core = add(kind="core", minX=-40, minZ=-66, maxX=-39, maxZ=-65, team="red")
    setting(drive, SLUG, core["id"], "name", text="Red Core")
    setting(drive, SLUG, core["id"], "lava", number=3)
    setting(drive, SLUG, core["id"], "leak", number=6)
    setting(drive, SLUG, core["id"], "openTop", flag=True)
    add(kind="buildArea", minX=-60, minZ=-12, maxX=60, maxZ=12)
    add(kind="observer", minX=0, minZ=0, maxX=1, maxZ=1)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    for c in stored["cores"]:
        if c["owner"] == "blue":
            c["name"] = "Blue Core"
    stored["modes"] = [{"after": "10m", "material": "gold_block", "name": "Gold Core"}]
    stored["observer"] = {"point": {"x": 0, "y": 52, "z": 0}, "yaw": 90}
    stored["build"]["mode"] = "void"
    return stored


def main():
    import drive
    lay = layout()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": empty_intent(
        NAME, teams(("red", "red"), ("blue", "blue")), 24, "mirror_z", gamemodes=["dtc"]), "note": "the ground, for the pieces"})
    stored = pieces(drive)
    write(HERE, SLUG, intent=stored, layout=lay)


if __name__ == "__main__":
    main()
