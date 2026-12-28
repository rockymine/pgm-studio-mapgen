#!/usr/bin/env python3
"""Writes tour-fell's layout, intent, places and take-over: a destroy-the-monument jungle fell under a mirror across
x = 0, built to state the features the studio lays from places and carves under ground.

Each half is a fell side: a high back crest along the north edge, the North Monument on a shelf under it, the South
Monument in a dell low on the south side beside a pond, the spawn on a flat between them with a hamlet behind it, a
forecourt at the front. Under the north shoulder a cavern, reached by a tube tunnel from the spawn road and a
boulder-brushed tunnel from the forecourt, with a shaft dropping into it from the crest. A stream runs off the
crest into the pond, a lava basin sits in a hollow behind the crest, and the dell is grown with the author's jungle
tree set.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tour-fell "Tour Fell" --override

Drawn half: x < 0, red.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tour-suite"))
from tour import *  # noqa: E402,F401,F403
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

SLUG, NAME = "tour-fell", "Tour Fell"
LAYER, GROUP = "ground", "red-side"

FRONT = -12
SPAWN = (-82, 0, 22)
NORTH = (-50, -30, 30)
SOUTH = (-48, 33, 13)

LAND = [[FRONT, -48], [FRONT, 48], [-30, 54], [-60, 56], [-90, 52], [-100, 30], [-102, 0], [-100, -30], [-90, -52],
        [-60, -56], [-30, -54]]

KNOTS = [(-96, -48, 34), (-70, -50, 36), (-40, -50, 32), (-18, -46, 24), (-96, 0, 24), (-66, -16, 28), (-36, -18, 24),
         (-18, -20, 20), (-96, 44, 18), (-70, 46, 14), (-40, 48, 13), (-18, 42, 14), (-66, 18, 18), (-30, 16, 17),
         (-20, 0, 18)]

FLATS = {
    "spawn-flat": ("Spawn flat", rect(-90, -9, -74, 9), SPAWN[2]),
    "north-shelf": ("North Monument shelf", rect(-56, -36, -44, -24), NORTH[2]),
    "south-dell": ("South Monument dell", rect(-54, 27, -42, 39), SOUTH[2]),
    "forecourt": ("Forecourt at the front", rect(-26, -8, -14, 8), 18),
    "hamlet": ("Hamlet behind the spawn", rect(-99, 12, -86, 24), 21),
}

ROADS = {
    "dell-road": ("Spawn down to the dell", [(-80, 10, 22), (-72, 15, 19), (-63, 20, 16), (-55, 25, 14), (-51, 29, 13)]),
    "front-road": ("Spawn out to the forecourt", [(-74, -2, 22), (-60, -4, 21), (-44, -3, 19), (-27, 0, 18)]),
    "shelf-road": ("Spawn up to the North shelf", [(-78, -10, 22), (-71, -18, 25), (-63, -25, 28), (-57, -29, 30)]),
}

DELL_PATH = [(-88, 22, 20), (-76, 30, 16), (-62, 38, 14)]
CRESTS = {
    "back-crest": ("The north crest from the board's back corner", [(-98, -50, 36), (-80, -48, 37), (-62, -46, 35),
                                                                   (-44, -44, 34), (-28, -46, 28)]),
}


def places():
    listed = [
        {"id": "spawn", "name": "The spawn", "shape": "point", "points": [at(SPAWN[0], SPAWN[1]) + [SPAWN[2]]]},
        {"id": "north-monument", "name": "North Monument", "shape": "point",
         "points": [at(NORTH[0], NORTH[1]) + [NORTH[2]]]},
        {"id": "south-monument", "name": "South Monument", "shape": "point",
         "points": [at(SOUTH[0], SOUTH[1]) + [SOUTH[2]]]},
    ]
    for pid, (name, ring, floor) in FLATS.items():
        listed.append({"id": pid, "name": name, "shape": "polygon", "kind": "flat", "floor": floor, "points": ring})
    for pid, (name, knots) in ROADS.items():
        listed.append({"id": pid, "name": name, "shape": "polyline", "kind": "road",
                       "points": [at(x, z) + [y] for x, z, y in knots]})
    for pid, (name, knots) in CRESTS.items():
        listed.append({"id": pid, "name": name, "shape": "polyline", "kind": "crest",
                       "points": [at(x, z) + [y] for x, z, y in knots]})
    listed.append({"id": "dell-path", "name": "Footpath from the hamlet into the jungle", "shape": "polyline",
                   "kind": "path", "points": [at(x, z) + [y] for x, z, y in DELL_PATH]})
    return {"verdict": "approved", "area": [-110, -60, 110, 60], "places": listed}


SOIL = cell(31, 2, DIRT, COARSE, PODZOL)
ROCK = noise(32, 2, COBBLE, STONE, ANDESITE, STONE, ANDESITE, MOSSY)
MEADOW = noise(33, 2, SOIL, GRASS, GRASS, GRASS)
FELL = theme(slope_finish(MEADOW, SOIL, ROCK), ROCK)
TRACK = cell(41, 3, GRAVEL, COARSE, ANDESITE)
THEMES = {"fell": FELL, "track": {**FELL, "surface": {"enabled": True, "depth": 1, "material": TRACK}}}


def underground():
    """The cavern, its two tunnels (one a tube, one boulder-brushed), and a shaft from the crest into the cavern."""
    return [
        {"id": "cavern", "op": "chamber", "floor": 15, "height": 7, "cover": 4, "jag": 0.2,
         "mask": {"mirror": True, "areas": [ellipse((-58, -14), 9, 6, 20)]}},
        {"id": "cavern-west", "op": "tunnel", "brush": "tube", "cover": 3, "mouth": 3, "wander": 0.15,
         "mask": {"mirror": True, "areas": [line([(-70, -6), (-63, -10, 18), (-60, -13, 16)], 4)]}},
        {"id": "cavern-east", "op": "tunnel", "brush": "boulder", "cover": 4, "mouth": 3, "wander": 0.2,
         "mask": {"mirror": True, "areas": [line([(-51, -13, 16), (-40, -11, 17), (-27, -9)], 4)]}},
        {"id": "crest-shaft", "op": "shaft", "depth": 14, "ladder": True,
         "mask": {"mirror": True, "areas": [ellipse((-60, -18), 2, 2)]}},
    ]


def terraform():
    return [
        {"id": "roll", "op": "noise", "seed": 6, "mask": {"mirror": True, "areas": [board()]},
         "sizes": [{"cell": 18, "octaves": 2, "rise": 2}, {"cell": 6, "octaves": 1, "rise": 0.6}]},
        {"id": "dell-pond", "op": "lake", "depth": 3, "shore": 2, "seed": 9,
         "bed_material": cell(42, 2, GRAVEL, CLAY, SAND),
         "mask": {"mirror": True, "areas": [ellipse((-64, 44), 6, 4)]}},
        {"id": "lava-hollow", "op": "crater", "depth": 3, "soft": 0.6,
         "mask": {"mirror": True, "areas": [ellipse((-88, -38), 5, 4)]}},
        {"id": "crest-swell", "op": "mound", "rise": 3, "mode": "lift", "soft": 0.5,
         "mask": {"mirror": True, "areas": [poly([(-96, -54), (-30, -54), (-30, -44), (-96, -44)])]}},
        {"id": "front-trim", "op": "level", "top": 18, "inner": 0.5, "outer": 1.4, "off": True,
         "mask": {"mirror": True, "areas": [ellipse((-20, 0), 8, 10)]}},
    ] + underground()


def land():
    return {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "vertices": LAND, "theme": "fell",
            "points": [at(x, z) + [y + 1] for x, z, y in KNOTS]}


JUNGLE = [(-66, 30, "jungle-1"), (-52, 50, "jungle-2"), (-36, 46, "jungle-3"), (-26, 34, "jungle-4"),
          (-82, 46, "jungle-5"), (-18, 44, "jungle-6")]
OTHERS = [(-96, -30, "tall-spruce-2"), (-76, -40, "tall-spruce-6"), (-94, 34, "dense-oak-4")]


def dressing():
    styles = tree_styles(sorted({n for *_, n in JUNGLE + OTHERS}))
    styles["crag"] = {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 3, "width": 1.2, "height": 1.0,
                      "rock": noise(91, 2, ANDESITE, STONE, STONE, COBBLE)}
    props = [{"id": f"tree-{k}", "kind": "recipe", "seed": 400 + k, "x": x, "z": z, "style": n}
             for k, (x, z, n) in enumerate(JUNGLE + OTHERS)]
    props += [
        {"id": "crag-1", "kind": "boulder", "seed": 61, "x": -36, "z": -36, "turn": 0, "style": "crag"},
        {"id": "hamlet-house", "kind": "house", "seed": 71, "front": "east", "style": library_style("spruce-roofed-stone-cottage"),
         "wings": [{"corners": [[-97, 12], [-92, 19]]},
                   {"corners": [[-91, 14], [-87, 17]], "spec": {"storeysHigh": 1, "form": "flat"}}]},
        {"id": "hamlet-chest", "kind": "chest", "seed": 72, "x": -87, "z": 22,
         "items": [{"item": "cooked_beef", "count": 16}, {"item": "arrow", "count": 32}]},
        {"id": "crest-stream", "kind": "fluid", "seed": 81, "shape": "channel", "fluid": "water", "form": "stream",
         "points": [[-98, 27], [-87, 32], [-76, 37], [-69, 42]], "radius": 1, "depth": 2, "edge": 1,
         "shore": 1, "bank": cell(43, 2, GRAVEL, SAND)},
        {"id": "dell-pool", "kind": "fluid", "seed": 82, "shape": "pool", "fluid": "water", "form": "natural",
         "points": [[-96, -24], [-90, -26], [-88, -20], [-94, -18]], "radius": 2, "depth": 2, "shore": 2,
         "shoreWander": True, "bank": SAND},
        {"id": "lava-basin", "kind": "fluid", "seed": 83, "shape": "basin", "fluid": "lava", "form": "canal",
         "points": [[-91, -41], [-85, -41], [-85, -35], [-91, -35]], "depth": 2, "level": 25, "bank": cell(44, 2, NETHERRACK,
                                                                                                COBBLE)},
        {"id": "dell-path", "kind": "stroke", "seed": 66, "style": "worn", "coverage": 0.7, "radius": 1,
         "points": [[x, z] for x, z, _ in DELL_PATH], "pave": TRACK},
        {"id": "ground-cover", "kind": "flora", "seed": 65,
         "points": [[-14, 20], [-14, 56], [-90, 56], [-90, 20]],
         "spec": {"coverage": 0.2, "scale": 9, "octaves": 2, "fernShare": 0.5, "flowerShare": 0.05,
                  "flowerScale": 16, "tallShare": 0.08}},
    ]
    return {"styles": styles, "props": props}


def layout(shapes):
    return {
        "setup": {"bbox": {"min_x": -110, "max_x": 110, "min_z": -60, "max_z": 60}},
        "layers": [{"id": LAYER, "name": "Ground", "base_y": 0, "layout": {
            "shapes": shapes, "groups": [{"id": GROUP, "name": "Red side", "mirrors": True,
                                          "shapeIds": [s["id"] for s in shapes]}]}}],
        "themes": THEMES, "mapTheme": "fell", "paint": cave_rules(), "modifiers": terraform(), "rooms": {},
        "roomStyles": {"spawn": library_style("spruce-roofed-stone-cottage"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "cell", "seed": 5, "cellSize": 48, "jitter": 12,
                                          "palette": [21, 23, 4]},
    }


def pieces(drive):
    add = piece_adder(drive, SLUG)
    sx, sz, _ = SPAWN
    add(kind="spawn", minX=sx - 5, minZ=sz - 6, maxX=sx + 5, maxZ=sz + 6, team="red")
    names = {"north": "North Monument", "south": "South Monument"}
    for key, (x, z, _) in (("north", NORTH), ("south", SOUTH)):
        made = add(kind="destroyable", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        setting(drive, SLUG, made["id"], "name", text=names[key])
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["destroyables"]:
        if goal["owner"] != "red":
            setting(drive, SLUG, goal["id"], "name", alone=True,
                    text=names["north" if goal["anchor"]["z"] < 0 else "south"])
    add(kind="buildArea", minX=FRONT - 1, minZ=-48, maxX=-FRONT + 1, maxZ=48)
    add(kind="observer", minX=0, minZ=0, maxX=1, maxZ=1)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in stored["destroyables"]:
        if goal["anchor"]["z"] > 0:
            goal["repairable"] = True
    return stored


def takeover():
    take = [{"place": pid, "floor": 0, "layer": LAYER, "group": GROUP} for pid in FLATS]
    take += [{"place": pid, "floor": 0, "layer": LAYER, "group": GROUP, "radius": 2} for pid in ROADS]
    take += [{"place": pid, "floor": 0, "layer": LAYER, "group": GROUP, "radius": 0.5} for pid in CRESTS]
    sides = {"left": {"setback": [3, 6], "rise": [2, 5]}, "right": {"setback": [3, 6], "rise": [1, 4], "shelf": True}}
    edits = [{"method": "PATCH", "route": f"sketch/shapes/{rid}",
              "body": {"id": rid, "theme": "track", "stroke_seed": 11, "sides": sides}} for rid in ROADS]
    edits += [
        {"method": "PATCH", "route": "sketch/shapes/hamlet", "body": {"id": "hamlet", "relief_scope": "hold"}},
        {"method": "PATCH", "route": "sketch/shapes/land/vertices/6", "body": {"x": -106, "z": 0}},
        {"method": "POST", "route": "sketch/shapes/land/vertices", "body": {"after": 8}},
        {"method": "POST", "route": "sketch/shapes/land/bend",
         "body": {"edges": [10], "side": "out", "wander": 2.5, "step": 6, "seed": 5}},
    ]
    return {"takeOver": take, "edits": edits}


def main():
    import drive
    lay = layout([land()])
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": empty_intent(
        NAME, teams(("red", "red"), ("blue", "blue")), 24, "mirror_x", gamemodes=["dtm"]), "note": "the ground, for the pieces"})
    stored = pieces(drive)
    write(HERE, SLUG, intent=stored, layout=lay, places=places(), takeover=takeover())


if __name__ == "__main__":
    main()
