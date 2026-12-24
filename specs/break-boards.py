#!/usr/bin/env python3
"""The breaking boards: one clean base and three copies that carry deliberate faults, so the studio's checks
can be held against faults it was never shown (`specs/break-boards.md` states what each fault expected and what
fired).

    python3 specs/break-base/build-spec.py      # writes the layout, the intent and the refinement of one board
    tools/drive.py specs/break-base "Break Base" --override

Red stands on the negative z side facing +z, blue on the positive side. `FAULTS` names each fault once and says
which board carries it, so a board's faults are read off one table.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = 12          # the land's course: blocks 0..11, a player stands at 12

# What each board carries. A fault is a function below that edits the pieces before they are written.
BOARDS = {
    "break-base": [],
    "break-play": ["spawn-buried", "spawn-faces-wall", "wool-room-sealed", "core-walled", "core-moated", "unpainted"],
    "break-zones": ["zone-traps", "zone-out-of-reach", "zone-gap", "zone-over-goal", "zone-over-spawn",
                    "zone-thin"],
    "break-looks": ["observer-on-hill", "bedrock-houses", "theme-clash", "tree-spam", "lopsided"],
}


def rect(id, x0, z0, x1, z1, height=TOP, floor=0, **more):
    return dict(id=id, type="rectangle", operation="add", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor,
                height=height, **more)


def hole(id, x0, z0, x1, z1):
    return dict(id=id, type="rectangle", operation="subtract", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=0,
                height=TOP)


def ring(prefix, x0, z0, x1, z1, thick, height, floor=0):
    """Four rectangles round the clear space x0..x1, z0..z1, each `thick` blocks, standing `height` high."""
    return [rect(f"{prefix}-n", x0 - thick, z0 - thick, x1 + thick, z0, height, floor),
            rect(f"{prefix}-s", x0 - thick, z1, x1 + thick, z1 + thick, height, floor),
            rect(f"{prefix}-w", x0 - thick, z0, x0, z1, height, floor),
            rect(f"{prefix}-e", x1, z0, x1 + thick, z1, height, floor)]


def moat(prefix, x0, z0, x1, z1, wide):
    """Void `wide` blocks across, round the island x0..x1, z0..z1."""
    return [hole(f"{prefix}-n", x0 - wide, z0 - wide, x1 + wide, z0), hole(f"{prefix}-s", x0 - wide, z1, x1 + wide, z1 + wide),
            hole(f"{prefix}-w", x0 - wide, z0, x0, z1), hole(f"{prefix}-e", x1, z0, x1 + wide, z1)]


def clean():
    """The base: capture the wool and destroy the core on one ground, built houses, one painted theme."""
    ground = [
        rect("body", -26, -62, 26, 62),
        rect("red-spawn", -10, -82, 10, -62),
        rect("blue-spawn", -10, 62, 10, 82),
        rect("red-wool", -44, -52, -24, -28),
        rect("blue-wool", 24, 28, 44, 52),
    ]
    spawns = [
        {"id": "red-spawn", "team": "red", "point": {"x": 0, "y": TOP, "z": -72}, "yaw": 0,
         "protection": [{"points": [[-10, -82], [10, -82], [10, -62], [-10, -62]]}], "doors": [{"edge": "south"}]},
        {"id": "blue-spawn", "team": "blue", "point": {"x": 0, "y": TOP, "z": 72}, "yaw": 180,
         "protection": [{"points": [[-10, 62], [10, 62], [10, 82], [-10, 82]]}], "doors": [{"edge": "north"}]},
    ]
    wools = [
        {"id": "red-wool", "owner": "red", "color": "red", "layer": "ground",
         "protection": [{"points": [[-44, -52], [-24, -52], [-24, -28], [-44, -28]]}],
         "spawn": {"x": -34, "y": TOP, "z": -40},
         "monuments": [{"team": "blue", "location": {"x": -8, "y": TOP + 1, "z": 68}}],
         "house": {"wings": [{"corners": [[-42, -49], [-26, -31]]}]}, "doors": [{"edge": "east"}]},
        {"id": "blue-wool", "owner": "blue", "color": "blue", "layer": "ground",
         "protection": [{"points": [[24, 28], [44, 28], [44, 52], [24, 52]]}],
         "spawn": {"x": 34, "y": TOP, "z": 40},
         "monuments": [{"team": "red", "location": {"x": 7, "y": TOP + 1, "z": -69}}],
         "house": {"wings": [{"corners": [[26, 31], [42, 49]]}]}, "doors": [{"edge": "west"}]},
    ]
    cores = [
        {"id": "red-core", "owner": "red", "name": "Red Core", "layer": "ground", "anchor": {"x": 12, "y": TOP, "z": -28}},
        {"id": "blue-core", "owner": "blue", "name": "Blue Core", "layer": "ground", "anchor": {"x": -12, "y": TOP, "z": 28}},
    ]
    intent = {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 16, "spawns": spawns, "wools": wools, "cores": cores,
        "observer": {"point": {"x": 0, "y": TOP + 24, "z": 0}, "yaw": 0},
        "build": {"areas": [{"points": [[-26, -12], [26, -12], [26, 12], [-26, 12]]}], "holes": []},
        "symmetry": {"mode": "none", "centerX": 0, "centerZ": 0},
        "meta": {"name": "Break Base", "created": "2026-12-18", "authors": [{"name": "Sonnet 5.5"}]},
    }
    grass = {"kind": "cell", "seed": 11, "cellSize": 2, "palette": [{"kind": "solid", "id": 2, "data": 0}] * 3
             + [{"kind": "solid", "id": 3, "data": 2}]}
    rock = {"kind": "cell", "seed": 8, "cellSize": 2, "rise": 2, "palette": [{"kind": "solid", "id": 1, "data": 0},
                                                                            {"kind": "solid", "id": 1, "data": 5}]}
    soil = {"kind": "cell", "seed": 5, "cellSize": 2, "palette": [{"kind": "solid", "id": 3, "data": 0},
                                                                  {"kind": "solid", "id": 3, "data": 1}]}

    def over_soil(top):
        return {"kind": "banded", "stack": {"bands": [
            {"material": top, "thickness": 1}, {"material": soil, "thickness": 2}], "ending": "cycle"}}

    def theme(top):
        return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "void",
                "rim": {"material": {"kind": "solid", "id": 1, "data": 0}, "depth": 1, "enabled": False},
                "wallEnabled": True, "wallOnTerrainFaces": True, "wall": rock, "fill": rock,
                "surface": {"material": over_soil(top), "depth": 3, "enabled": True}}

    sand = {"kind": "cell", "seed": 13, "cellSize": 2, "palette": [{"kind": "solid", "id": 12, "data": 0}] * 3
            + [{"kind": "solid", "id": 24, "data": 0}]}
    refinement = {
        "themes": {"meadow": theme(grass), "dunes": theme(sand)}, "mapTheme": "meadow",
        "roomStyles": {"spawn": {"library": "hay-roofed-stone-and-dark-oak-house"},
                       "wool": {"library": "hay-roofed-stone-and-spruce-house"}},
        "created": "2026-12-18", "authors": ["Sonnet 5.5"],
    }
    return ground, intent, refinement


def spawn(intent, team):
    return next(item for item in intent["spawns"] if item["team"] == team)


def apply(fault, ground, intent, refinement):
    """Edit the pieces for one fault. Each is the smallest change that states it."""
    if fault == "spawn-buried":
        # ground 18 blocks above the pad on every side of the red spawn, so the room is a pit
        ground += ring("buried", -10, -82, 10, -62, 8, TOP + 18)
    elif fault == "spawn-faces-wall":
        # a cliff 8 blocks high, 6 in front of the blue door, wide as the door
        ground.append(rect("wall-before-door", -9, 52, 9, 56, TOP + 8))
    elif fault == "monument-walled":
        ground += ring("monument-wall", -9, 66, -6, 70, 2, TOP + 10)
    elif fault == "monument-buried":
        ground.append(rect("over-monument", 4, -72, 10, -66, TOP + 8))
    elif fault == "wool-room-sealed":
        # the only door of the red wool room opens on its west wall, which looks out on void
        intent["wools"][0]["doors"] = [{"edge": "west"}]
    elif fault == "core-walled":
        ground += ring("core-wall", 8, -32, 16, -24, 2, TOP + 14)
    elif fault == "core-moated":
        ground += moat("core-moat", -16, 24, -8, 32, 4)
    elif fault == "unpainted":
        refinement.pop("themes"); refinement.pop("mapTheme")
    elif fault == "zone-traps":
        # a pit in the red half: its walls are 14 blocks of ground the build holes forbid breaking
        ground += ring("trap", 14, -50, 22, -42, 3, TOP + 14)
        intent["build"]["holes"].append({"points": [[11, -53], [25, -53], [25, -39], [11, -39]]})
    elif fault == "zone-out-of-reach":
        ground.append(rect("islet", 60, -10, 76, 10))
        intent["build"]["areas"].append({"points": [[60, -10], [76, -10], [76, 10], [60, 10]]})
    elif fault == "zone-gap":
        ground += [hole("pit", 10, 18, 22, 30)]
        intent["build"]["areas"].append({"points": [[6, 14], [26, 14], [26, 34], [6, 34]]})
    elif fault == "zone-over-goal":
        intent["build"]["areas"].append({"points": [[6, -34], [24, -34], [24, -22], [6, -22]]})
    elif fault == "zone-over-spawn":
        intent["build"]["areas"].append({"points": [[-12, 54], [12, 54], [12, 72], [-12, 72]]})
    elif fault == "zone-thin":
        intent["build"]["areas"].append({"points": [[-4, -50], [-3, -50], [-3, -20], [-4, -20]]})
    elif fault == "observer-on-hill":
        ground.append(rect("observer-hill", -8, -8, 8, 8, TOP + 20))
        intent["observer"]["point"] = {"x": 0, "y": TOP + 20, "z": 0}
    elif fault == "bedrock-houses":
        refinement.pop("roomStyles")
    elif fault == "theme-clash":
        refinement["themeById"] = {"red-wool": "dunes", "blue-wool": "dunes"}
    elif fault == "tree-spam":
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
        import showcase
        refinement["dressing"] = {"styles": {"oak": showcase.trees()["large-oak-1"]["style"]}, "props": [
            {"kind": "recipe", "id": f"oak-{i}", "seed": 1, "x": x, "z": z, "turn": 90, "style": "oak"}
            for i, (x, z) in enumerate((x, z) for x in (-18, -10, 10, 18) for z in (-56, -44, 44, 56))]}
    elif fault == "lopsided":
        # a trench across the red half leaves one bridge on the east side: blue reaches the red wool by a long way
        ground.append(hole("trench", -26, -20, 16, -14))
    else:
        raise SystemExit(f"unknown fault {fault}")


def write(slug, specdir):
    ground, intent, refinement = clean()
    for fault in BOARDS[slug]:
        apply(fault, ground, intent, refinement)
    intent["meta"]["name"] = slug.replace("-", " ").title()
    layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0,
                          "layout": {"shapes": ground, "groups": []}}]}
    for doc, name in ((layout, "layout"), (intent, "intent"), (refinement, "refinement")):
        with open(os.path.join(specdir, f"{slug}.{name}.json"), "w") as out:
            json.dump(doc, out, indent=1)
