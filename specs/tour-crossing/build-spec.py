#!/usr/bin/env python3
"""Writes tour-crossing's layout and intent: a four-team control-point board under rot_90, built to state the
features a quarter-turned board and floating ground carry.

Each team holds a snowy island on one side of the board with its spawn at the back. A central island holds the
King point, a square held to capture. Between each two teams a floating corner island hangs on a layer of its own,
its underside tapering to a point, with a disc point captured by touch. The centre carries a carved obelisk drawn as
a thing on its own layer and seated on the ground, each team island a beacon thing, and the void between is bridged
by build areas.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tour-crossing "Tour Crossing" --override

Drawn quarter: the north island and the north-east corner island, red.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tour-suite"))
from tour import *  # noqa: E402,F401,F403

SLUG, NAME = "tour-crossing", "Tour Crossing"
TOP, CORNER_TOP, CENTRE_TOP = 14, 15, 12

FROST = noise(71, 3, cell(72, 2, SNOW, solid(78)), GRASS, solid(3, 2), GRASS)
ICE_ROCK = noise(73, 2, STONE, DIORITE, solid(174), STONE)
SNOWFIELD = theme(slope_finish(FROST, COARSE, ICE_ROCK), ICE_ROCK, rim_edges="void",
                  snow={"above": 12, "depth": 3, "reach": 2}, patch_floor=6)
CENTRE = theme({"kind": "checker", "size": 3, "even": QUARTZ, "odd": SMOOTH_STONE}, solid(155, 2), rim_edges="void",
               surface_depth=1)
SKY = theme(slope_finish(GRASS, COARSE, ICE_ROCK, cut=(25, 15, 50)), ICE_ROCK, rim_edges="void",
            snow={"depth": 1})
THEMES = {"snowfield": SNOWFIELD, "centre": CENTRE, "sky": SKY}


def team_island():
    """The north island: the team's whole ground, a spawn shelf at its back, a ridge of rock along the rim."""
    return [
        {"id": "north-island", "type": "polygon", "operation": "add", "floor": 0, "height": TOP, "theme": "snowfield",
         "vertices": [[-20, -82], [20, -82], [24, -60], [14, -42], [-14, -42], [-24, -60]],
         "controls": {"1": {"out": [26, -72]}, "5": {"out": [-26, -72]}}},
        {"id": "spawn-shelf", "type": "rectangle", "operation": "add", "min_x": -7, "min_z": -80, "max_x": 7,
         "max_z": -68, "floor": 0, "height": TOP + 2, "relief_scope": "hold", "theme": "snowfield"},
        {"id": "shelf-ramp", "type": "polyline", "operation": "add", "vertices": [[0, -68], [0, -62]], "radius": 2,
         "floor": 0, "height": TOP, "anchor_heights": [TOP + 2, TOP], "relief_scope": "hold", "stroke_edge": "solid",
         "material": STONE_BRICK},
        {"id": "north-path", "type": "polyline", "operation": "add", "vertices": [[0, -44], [0, -36]], "radius": 2,
         "floor": 0, "height": TOP, "relief_scope": "follow", "theme": "snowfield"},
    ]


def centre():
    return [{"id": "centre-island", "type": "circle", "operation": "add", "center_x": 0, "center_z": 0, "radius": 15,
             "floor": 0, "height": CENTRE_TOP, "theme": "centre", "relief_scope": "hold"}]


def corner_layer():
    """The north-east corner island on a layer of its own, floating, its underside hanging to a point."""
    shape = {"id": "corner-island", "type": "lasso", "operation": "add", "floor": 0, "height": 4, "theme": "sky",
             "vertices": [[30, -48], [44, -52], [52, -42], [48, -30], [36, -28], [28, -36]],
             "relief_scope": "ride"}
    return {"id": "sky", "name": "Floating corners", "base_y": CORNER_TOP - 4,
            "underside": {"edge": 3, "taper": 0.8, "rough": 1.5, "seed": 11, "sheer": []},
            "layout": {"shapes": [shape], "groups": [{"id": "corner", "name": "Corner island", "mirrors": True,
                                                       "shapeIds": ["corner-island"]}]}}


def obelisk_layer():
    """The centre's obelisk, a schematic thing seated on the centre island."""
    foot = [
        {"id": "obelisk-foot", "type": "rectangle", "operation": "add", "min_x": 8, "min_z": -2, "max_x": 10,
         "max_z": 0, "floor": CENTRE_TOP, "height": 2, "material": STONE_BRICK}]
    shaft = [
        {"id": "obelisk-shaft", "type": "rectangle", "operation": "add", "min_x": 9, "min_z": -1, "max_x": 10,
         "max_z": 0, "floor": CENTRE_TOP + 2, "height": 9,
         "material": {"kind": "wallRun", "runs": [{"material": QUARTZ, "length": 1}, {"material": solid(155, 1),
                                                                                      "length": 1}]}},
    ]
    return [{"id": f"obelisk-{part}", "name": f"Obelisk {part}", "base_y": 0, "thing": "obelisk", "seat": "ground",
             "layout": {"shapes": shapes, "groups": [{"id": f"obelisk-{part}-g", "name": "Obelisk", "mirrors": True,
                                                       "shapeIds": [s["id"] for s in shapes]}]}}
            for part, shapes in (("foot", foot), ("shaft", shaft))]


def beacon_layer():
    """A beacon on each team island: a prop thing seated on the island's ground beside the path."""
    shapes = [{"id": "beacon-base", "type": "rectangle", "operation": "add", "min_x": 9, "min_z": -54, "max_x": 11,
               "max_z": -52, "floor": TOP, "height": 3, "material": {"kind": "logChecker", "size": 1, "id": 17,
                                                                     "data": 1}}]
    return {"id": "beacons", "name": "Beacons", "base_y": 0, "thing": "beacon", "seat": "ground",
            "layout": {"shapes": shapes, "groups": [{"id": "beacon-g", "name": "Beacon", "mirrors": True,
                                                      "shapeIds": [s["id"] for s in shapes]}]}}


def dressing():
    styles = tree_styles(["tall-spruce-4", "tiny-spruce-2", "large-pine-2"])
    styles["erratic"] = {"kind": "boulder", "form": "outcrop", "size": 3, "width": 1.3, "height": 0.8, "mossy": False,
                         "rock": noise(94, 2, DIORITE, STONE)}
    props = [
        {"id": "pine-1", "kind": "tree", "seed": 601, "x": -16, "z": -62, "style": "large-pine-2"},
        {"id": "spruce-1", "kind": "tree", "seed": 602, "x": 15, "z": -66, "style": "tall-spruce-4"},
        {"id": "erratic-1", "kind": "boulder", "seed": 604, "x": -12, "z": -54, "style": "erratic"},
        {"id": "heap-cloud", "kind": "cloud", "seed": 605, "x": 0, "z": -100, "height": {"at": 46}, "form": "heap",
         "size": 7},
        {"id": "cluster-cloud", "kind": "cloud", "seed": 606, "x": 60, "z": -70, "height": {"at": 52},
         "form": "cluster", "size": 6},
    ]
    return {"styles": styles, "props": props}


def layout():
    ground = team_island()
    return {
        "setup": {"mirror_mode": "rot_90", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -100, "max_x": 100, "min_z": -100, "max_z": 100}},
        "things": [{"id": "obelisk", "kind": "schematic", "name": "Obelisk"},
                   {"id": "beacon", "kind": "shape", "name": "Beacon"}],
        "layers": [
            {"id": "ground", "name": "Ground", "base_y": 0, "layout": {
                "shapes": ground + centre(),
                "groups": [{"id": "north", "name": "North team", "mirrors": True, "shapeIds": [s["id"] for s in ground]},
                           {"id": "middle", "name": "Centre", "mirrors": False, "shapeIds": ["centre-island"]}]}},
            corner_layer(), *obelisk_layer(), beacon_layer()],
        "themes": THEMES, "mapTheme": "snowfield", "paint": [], "rooms": {},
        "modifiers": [
            {"id": "north-roll", "op": "noise", "seed": 12, "mask": {"mirror": True, "areas": [
                poly([(-22, -80), (22, -80), (22, -44), (-22, -44)])]},
             "sizes": [{"cell": 10, "octaves": 2, "rise": 1.5}]},
            {"id": "north-west-knoll", "op": "mound", "rise": 4, "soft": 0.5, "mask": {
                "mirror": False, "areas": [ellipse((-15, -55), 5, 4)]}},
            {"id": "north-east-knoll", "op": "mound", "rise": 4, "soft": 0.5, "mask": {
                "mirror": False, "areas": [ellipse((15, -55), 5, 4)]}},
        ],
        "roomStyles": {"spawn": library_style("spruce-mountain-chalet"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 12},
    }


def pieces(drive):
    add = piece_adder(drive, SLUG)
    add(kind="spawn", minX=-5, minZ=-79, maxX=5, maxZ=-70, team="red")
    king = add(kind="controlPoint", minX=0, minZ=0, maxX=1, maxZ=1)
    setting(drive, SLUG, king["id"], "shape", text="square")
    setting(drive, SLUG, king["id"], "captureMode", text="hold")
    setting(drive, SLUG, king["id"], "captureTime", number=20)
    setting(drive, SLUG, king["id"], "name", text="King")
    corner = add(kind="controlPoint", minX=40, minZ=-40, maxX=41, maxZ=-39)
    setting(drive, SLUG, corner["id"], "shape", text="disc")
    setting(drive, SLUG, corner["id"], "captureMode", text="touch")
    setting(drive, SLUG, corner["id"], "name", text="Corner")
    add(kind="buildArea", minX=-8, minZ=-44, maxX=8, maxZ=-13)
    add(kind="buildArea", minX=12, minZ=-48, maxX=32, maxZ=-30)
    add(kind="observer", minX=0, minZ=0, maxX=1, maxZ=1)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    stored["scoreLimit"] = 300
    stored["observer"] = {"point": {"x": 0, "y": 50, "z": 0}, "yaw": 0}
    for point in stored["controlPoints"]:
        if point["name"] == "" and point["id"] != king["id"]:
            point["name"] = {1: "East Corner", 2: "South Corner", 3: "West Corner"}[int(point["id"].split("-")[1]) - 2]
        elif point["id"] == corner["id"]:
            point["name"] = "North Corner"
    stored["timeLimit"] = {"duration": "15m", "result": "score"}
    stored["build"]["mode"] = "void"
    for spawn in stored["spawns"]:
        spawn["iron"] = spawn.get("iron") or []
    return stored


def main():
    import drive
    lay = layout()
    four = teams(("red", "red"), ("blue", "blue"), ("green", "green"), ("yellow", "yellow"))
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay,
                                              "intent": empty_intent(NAME, four, 40, gamemodes=["koth"]),
                                              "note": "the ground, for the pieces"})
    stored = pieces(drive)
    write(HERE, SLUG, intent=stored, layout=lay)


if __name__ == "__main__":
    main()
