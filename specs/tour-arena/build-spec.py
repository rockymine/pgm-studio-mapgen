#!/usr/bin/env python3
"""Writes tour-arena's layout and intent: a team deathmatch arena with no symmetry, every piece drawn by hand for
both teams, built to state the board that folds nothing.

One oval island. Red spawns in a birch wood on the west, blue on a rocky rise on the east, the two halves drawn
differently and weighed to play alike: each spawn is the same walk from the middle. Across the north runs a
lofted causeway whose sides are raised from the line, in the middle a sunk ring, and south of it a hand-built
well stands as a schematic. Kills pay, the match runs to a score or the clock, and blocks may be placed only in
the build areas round the ring.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tour-arena "Tour Arena" --override
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tour-suite"))
from tour import *  # noqa: E402,F401,F403

SLUG, NAME = "tour-arena", "Tour Arena"
TOP = 10

MEADOW = noise(111, 3, cell(112, 2, GRASS, COARSE), GRASS, GRASS)
ROCKS = noise(113, 2, STONE, ANDESITE, COBBLE, STONE)
FIELD = theme(slope_finish(MEADOW, COARSE, ROCKS), ROCKS, rim_edges="void")
RING = theme(depth((cell(114, 2, GRAVEL, COBBLE, ANDESITE), 1), (STONE, 2)), STONE_BRICK, rim_edges="void")
THEMES = {"field": FIELD, "ring": RING}


def ground():
    island = {"id": "island", "type": "polygon", "operation": "add", "floor": 0, "height": TOP, "theme": "field",
              "vertices": [[-50, -10], [-40, -30], [-14, -38], [14, -38], [40, -30], [50, -10], [50, 10], [40, 30],
                           [14, 38], [-14, 38], [-40, 30], [-50, 10]],
              "controls": {"0": {"out": [-48, -22]}, "6": {"out": [48, 22]}}}
    ring = {"id": "sunk-ring", "type": "circle", "operation": "add", "center_x": 0, "center_z": 0, "radius": 9,
            "floor": 0, "height": 3, "height_mode": "sink", "skirt": 2, "theme": "ring"}
    causeway = {"id": "north-causeway", "type": "polyline", "operation": "add",
                "vertices": [[-30, -26], [-10, -30], [10, -30], [30, -26]], "radius": 2, "floor": 0,
                "height": TOP + 2, "theme": "ring",
                "sides": {"left": {"setback": [3, 5], "rise": [1, 3]},
                          "right": {"setback": [2, 4], "rise": [-2, -1], "dramatic": True}}}
    east_rise = {"id": "east-rise", "type": "polygon", "operation": "add", "floor": 0, "height": TOP + 3,
                 "theme": "field", "vertices": [[30, -12], [44, -10], [44, 10], [30, 12]],
                 "anchor_heights": [TOP + 3, TOP + 3, TOP + 3, TOP + 3]}
    return [island, ring, causeway, east_rise]


WELL = [[x, y, z, 98, 0] for y in range(0, 2) for x in range(0, 4) for z in range(0, 4)
        if x in (0, 3) or z in (0, 3)]
WELL += [[x, 2, z, 85, 0] for x, z in ((0, 0), (3, 0), (0, 3), (3, 3))]
WELL += [[x, 3, z, 44, 5] for x in range(0, 4) for z in range(0, 4)]
WELL += [[x, 0, z, 9, 0] for x in (1, 2) for z in (1, 2)]


def dressing():
    styles = tree_styles(["birch-2", "birch-7", "birch-9", "tiny-oak-5"])
    styles["well"] = {"kind": "schematic", "body": WELL, "builder": "Opus 5.5"}
    styles["rise-rock"] = {"kind": "boulder", "form": "angular", "size": 3, "width": 1.2, "height": 1.0,
                           "mossy": False, "rock": ROCKS}
    props = [
        {"id": "birch-a", "kind": "tree", "seed": 901, "x": -38, "z": -14, "style": "birch-2"},
        {"id": "birch-b", "kind": "tree", "seed": 902, "x": -30, "z": 16, "style": "birch-7"},
        {"id": "birch-c", "kind": "tree", "seed": 903, "x": -20, "z": -18, "style": "birch-9"},
        {"id": "oak-a", "kind": "tree", "seed": 904, "x": -16, "z": 30, "style": "tiny-oak-5"},
        {"id": "rock-a", "kind": "boulder", "seed": 905, "x": 26, "z": -18, "style": "rise-rock"},
        {"id": "rock-b", "kind": "boulder", "seed": 906, "x": 24, "z": 20, "style": "rise-rock"},
        {"id": "rock-c", "kind": "boulder", "seed": 907, "x": 8, "z": 26, "style": "rise-rock"},
        {"id": "well", "kind": "schematic", "seed": 908, "x": -2, "z": 20, "style": "well"},
    ]
    return {"styles": styles, "props": props}


def layout():
    shapes = ground()
    return {
        "setup": {"mirror_mode": "none", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -60, "max_x": 60, "min_z": -48, "max_z": 48}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": shapes, "groups": [{"id": "arena", "name": "Arena", "mirrors": False,
                                          "shapeIds": [s["id"] for s in shapes]}]}}],
        "themes": THEMES, "mapTheme": "field", "paint": [], "rooms": {},
        "modifiers": [{"id": "west-roll", "op": "noise", "seed": 51,
                       "mask": {"mirror": False, "areas": [poly([(-48, -28), (-12, -28), (-12, 28), (-48, 28)])]},
                       "sizes": [{"cell": 10, "octaves": 2, "rise": 1.5}]}],
        "roomStyles": {"spawn": library_style("oak-framed-rubble-house"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 27},
    }


def main():
    import drive
    lay = layout()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": empty_intent(
        NAME, teams(("red", "red"), ("blue", "blue")), 16), "note": "the ground, for the pieces"})
    add = piece_adder(drive, SLUG)
    add(kind="spawn", minX=-46, minZ=-5, maxX=-36, maxZ=5, team="red")
    add(kind="spawn", minX=34, minZ=-5, maxX=44, maxZ=5, team="blue")
    add(kind="observer", minX=0, minZ=-44, maxX=1, maxZ=-43)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    stored["killPoints"] = 1
    stored["scoreLimit"] = 40
    stored["timeLimit"] = {"duration": "10m", "result": "score"}
    stored["killHeight"] = 2
    stored["respawn"] = {"delay": "5s", "auto": False, "spectate": True}
    stored["build"]["mode"] = "only"
    stored["build"]["areas"] = [{"points": [[-12, -12], [12, -12], [12, 12], [-12, 12]], "id": "ring-build",
                                 "stampsOff": None}]
    stored["observer"] = {"point": {"x": 0, "y": 36, "z": -46}, "yaw": 0}
    write(HERE, SLUG, intent=stored, layout=lay)


if __name__ == "__main__":
    main()
