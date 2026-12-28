#!/usr/bin/env python3
"""Writes opus55j-gauntfell's layout, intent and places: a destroy-the-monument fell under a mirror across x = 0,
its ground laid from an approved places document rather than from a modifier stack. Each half is a fell side:
a high back crest along the north edge, the North Monument on a shelf under it, the South Monument in a dell
low on the south side, the spawn on a flat between them, roads laid down to each with banks lofted against
their sides, a forecourt flat at the front, and a cavern under the north shoulder joined by tunnels to the
spawn road and to the forecourt.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55j-gauntfell "Gauntfell"

The chain, in order: the land as one polygon whose knots state its heights (a mesh), then the places document
approved, then every flat, road and crest taken over as a shape through the places route, then the edits the
places document cannot state: the roads' sides, a tilted terrace, a lofted knoll, a vertex pulled and a coast
bent. The script writes the ground, the places and the take-over (`<base>.takeover.json`); `tools/drive.py`
lays the places and makes the edits.
Drawn half: x < 0, red.
"""
import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55j-gauntfell", "Gauntfell"
LAYER, GROUP = "ground", "red-side"

FRONT = -12
SPAWN = (-84, 0, 22)                    # x, z and the top course the spawn flat lies in
NORTH = (-50, -30, 30)                  # the North Monument's shelf under the crest
SOUTH = (-46, 31, 13)                   # the South Monument's dell
FORECOURT = 18


def at(x, z):
    return [x + 0.5, z + 0.5]


def rect(x0, z0, x1, z1):
    """A ring on the lines between blocks: blocks x0..x1 and z0..z1."""
    return [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]


LAND = [[FRONT, -48], [FRONT, 48], [-30, 54], [-60, 56], [-90, 52], [-100, 30], [-102, 0], [-100, -30], [-90, -52],
        [-60, -56], [-30, -54]]

# the mesh's knots, [x, z, top course]: the fell rising from the south dell to the north crest
KNOTS = [(-96, -48, 34), (-70, -50, 36), (-40, -50, 32), (-18, -46, 24), (-96, 0, 24), (-66, -16, 28), (-36, -18, 24),
         (-18, -20, 20), (-96, 44, 18), (-70, 46, 14), (-40, 48, 13), (-18, 42, 14), (-66, 18, 18), (-30, 16, 17),
         (-20, 0, 18)]

FLATS = {
    "spawn-flat": ("Spawn flat", rect(-92, -9, -76, 9), SPAWN[2]),
    "north-shelf": ("North Monument shelf", rect(-56, -36, -44, -24), NORTH[2]),
    "south-dell": ("South Monument dell", rect(-52, 25, -40, 37), SOUTH[2]),
    "forecourt": ("Forecourt at the front", rect(-26, -8, -14, 8), FORECOURT),
    "terrace": ("Terrace over the dell, tilted", rect(-68, 28, -58, 40), 17),
    "knoll": ("Knoll between the dell and the front, lofted", rect(-34, 20, -24, 30), 16),
}

ROADS = {
    # x, z, top course
    "dell-road": ("Spawn down to the dell", [(-82, 10, 22), (-73, 15, 19), (-63, 19, 16), (-55, 23, 14), (-50, 26, 13)]),
    "front-road": ("Spawn out to the forecourt", [(-76, -2, 22), (-62, -4, 21), (-46, -3, 19), (-27, 0, 18)]),
    "fell-road": ("Forecourt up to the North shelf", [(-24, -9, 18), (-30, -15, 20), (-37, -21, 24), (-43, -26, 28),
                                                      (-45, -29, 30)]),
    "shelf-road": ("Spawn up to the North shelf", [(-80, -10, 22), (-72, -18, 25), (-64, -25, 28), (-57, -29, 30)]),
}

CRESTS = {
    "back-crest": ("The north crest from the board's back corner", [(-98, -50, 36), (-80, -48, 37), (-62, -46, 35),
                                                                   (-44, -44, 34), (-28, -46, 28)]),
    "south-rim": ("The south rim over the dell", [(-94, 46, 20), (-74, 48, 18), (-56, 46, 18)]),
}


def places():
    listed = [
        {"id": "spawn", "name": "The spawn", "shape": "point", "points": [at(SPAWN[0], SPAWN[1]) + [SPAWN[2]]]},
        {"id": "north-monument", "name": "North Monument", "shape": "point", "points": [at(NORTH[0], NORTH[1]) + [NORTH[2]]]},
        {"id": "south-monument", "name": "South Monument", "shape": "point", "points": [at(SOUTH[0], SOUTH[1]) + [SOUTH[2]]]},
    ]
    for pid, (name, ring, floor) in FLATS.items():
        listed.append({"id": pid, "name": name, "shape": "polygon", "kind": "flat", "floor": floor, "points": ring})
    for pid, (name, knots) in ROADS.items():
        listed.append({"id": pid, "name": name, "shape": "polyline", "kind": "road",
                       "points": [at(x, z) + [y] for x, z, y in knots]})
    for pid, (name, knots) in CRESTS.items():
        listed.append({"id": pid, "name": name, "shape": "polyline", "kind": "crest",
                       "points": [at(x, z) + [y] for x, z, y in knots]})
    return {"verdict": "approved", "area": [-110, -60, 110, 60], "places": listed}


# ── the ground before the take-over ────────────────────────────────────────────────────────────
def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def depth(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


GRASS, DIRT, COARSE = solid(2), solid(3), solid(3, 1)
STONE, ANDESITE, COBBLE, MOSSY, GRAVEL = solid(1), solid(1, 5), solid(4), solid(48), solid(13)
SOIL = cell(31, 2, DIRT, COARSE)
ROCK = noise(32, 2, COBBLE, STONE, ANDESITE, STONE, ANDESITE, MOSSY)
MEADOW = noise(33, 2, SOIL, GRASS, GRASS, GRASS)
FELL = {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
        "wall": ROCK, "fill": depth((DIRT, 2), (noise(34, 3, STONE, ANDESITE, STONE), 1)),
        "rim": {"enabled": False, "depth": 1, "material": STONE},
        "surface": {"enabled": True, "depth": 3, "material": {"kind": "banded", "axis": "slope", "stack": {
            "ending": "hold", "bands": [
                {"material": depth((MEADOW, 1), (DIRT, 2)), "thickness": 30},
                {"material": depth((SOIL, 1), (DIRT, 2)), "thickness": 14},
                {"material": ROCK, "thickness": 46}]}}}}
TRACK = cell(41, 3, GRAVEL, COARSE, ANDESITE)
THEMES = {"fell": FELL, "track": {**FELL, "surface": {"enabled": True, "depth": 1, "material": TRACK}}}


def ellipse(at_, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at_), "rx": rx, "rz": rz, "angle": angle}


def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def carves():
    """The cavern under the north shoulder and its two tunnels: one from the shelf road's foot, one out to the
    forecourt's north corner. A carve cuts after the paint and keeps the ground over it."""
    return [
        {"id": "cavern", "op": "chamber", "floor": 15, "height": 7, "cover": 4, "jag": 0.2,
         "mask": {"mirror": True, "areas": [ellipse((-58, -14), 9, 6, 20)]}},
        {"id": "cavern-west", "op": "tunnel", "brush": "tube", "cover": 3, "mouth": 3, "wander": 0.15,
         "mask": {"mirror": True, "areas": [line([(-68, -6), (-63, -10, 18), (-60, -13, 16)], 4)]}},
        {"id": "cavern-east", "op": "tunnel", "brush": "tube", "cover": 3, "mouth": 3, "wander": 0.15,
         "mask": {"mirror": True, "areas": [line([(-51, -13, 16), (-40, -11, 17), (-27, -9)], 4)]}},
    ]


def roll():
    return {"id": "roll", "op": "noise", "seed": 6, "mask": {"mirror": True, "areas": [{"kind": "board"}]},
            "sizes": [{"cell": 18, "octaves": 2, "rise": 2}, {"cell": 6, "octaves": 1, "rise": 0.6}]}


def dell_pond():
    return {"id": "dell-pond", "op": "lake", "depth": 3, "shore": 2, "seed": 9,
            "bed_material": cell(42, 2, GRAVEL, solid(82), solid(12)),
            "mask": {"mirror": True, "areas": [ellipse((-62, 44), 5, 4)]}}


def land():
    return {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "vertices": LAND, "theme": "fell",
            "points": [at(x, z) + [y + 1] for x, z, y in KNOTS]}


def library_style(name):
    import drive
    _, rows = drive.call("GET", "/room-styles")
    return json.loads(next(r for r in rows if r["name"] == name)["style"])


TREES = [(-96, -36, "tall-spruce-2"), (-74, -38, "tall-spruce-6"), (-92, 20, "birch-3"), (-84, 34, "dense-oak-4"),
         (-56, 46, "birch-6"), (-30, 40, "dense-oak-7"), (-84, -30, "tall-spruce-3"), (-40, 46, "willow-2")]


def dressing():
    import showcase
    library = showcase.trees()
    styles = {name: library[name]["style"] for name in sorted({n for *_, n in TREES})}
    styles["crag"] = {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 3, "width": 1.2, "height": 1.0,
                      "rock": noise(91, 2, ANDESITE, STONE, STONE, COBBLE)}
    props = [{"id": f"tree-{k}", "kind": "recipe", "seed": 400 + k, "x": x, "z": z, "style": n}
             for k, (x, z, n) in enumerate(TREES)]
    props += [{"id": "crag-1", "kind": "boulder", "seed": 61, "x": -36, "z": -36, "turn": 0, "style": "crag"},
              {"id": "crag-2", "kind": "boulder", "seed": 62, "x": -22, "z": 30, "turn": 0, "style": "crag"},
              {"id": "ground-cover", "kind": "flora", "seed": 65, "points": [[0, -58], [0, 58], [-104, 58], [-104, -58]],
               "coverage": 0.14, "scale": 9, "octaves": 2, "fernShare": 0.4, "flowerShare": 0.05, "flowerScale": 16,
               "tallShare": 0.03}]
    return {"styles": styles, "props": props}


def layout(shapes, modifiers):
    return {
        "setup": {"bbox": {"min_x": -110, "max_x": 110, "min_z": -60, "max_z": 60}},
        "layers": [{"id": LAYER, "name": "Ground", "base_y": 0, "layout": {
            "shapes": shapes, "groups": [{"id": GROUP, "name": "Red side", "mirrors": True,
                                          "shapeIds": [s["id"] for s in shapes]}]}}],
        "themes": THEMES, "mapTheme": "fell", "paint": cave_rules(), "modifiers": modifiers, "rooms": {},
        "roomStyles": {"spawn": library_style("spruce-roofed-stone-cottage"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 3},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 56, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 64, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtm"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": {"mode": "mirror_x", "centerX": 0, "centerZ": 0}, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz, _ = SPAWN
    add(kind="spawn", minX=sx - 5, minZ=sz - 6, maxX=sx + 5, maxZ=sz + 6, team="red")
    names = {"north": "North Monument", "south": "South Monument"}
    for key, (x, z, _) in (("north", NORTH), ("south", SOUTH)):
        made = add(kind="destroyable", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{made['id']}/settings", {"key": "name", "text": names[key]})
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["destroyables"]:
        if goal["owner"] != "red":
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{goal['id']}/settings",
                       {"key": "name", "text": names["north" if goal["anchor"]["z"] < 0 else "south"], "alone": True})
    add(kind="buildArea", minX=FRONT - 1, minZ=-48, maxX=-FRONT + 1, maxZ=48)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


def takeover():
    """What drive.py lays from the places, in order, and the edits it then makes on the shapes they became: the
    roads' sides, the terrace's tilt, the knoll's loft, a vertex pulled and a coast bent on the land."""
    take = [{"place": pid, "floor": 0, "layer": LAYER, "group": GROUP} for pid in FLATS]
    take += [{"place": pid, "floor": 0, "layer": LAYER, "group": GROUP, "radius": 2} for pid in ROADS]
    take += [{"place": pid, "floor": 0, "layer": LAYER, "group": GROUP, "radius": 0.5} for pid in CRESTS]
    sides = {"left": {"setback": [3, 6], "rise": [2, 5]}, "right": {"setback": [3, 6], "rise": [1, 4]}}
    edits = [{"method": "PATCH", "route": f"sketch/shapes/{rid}",
              "body": {"id": rid, "theme": "track", "stroke_seed": 11, "sides": sides}} for rid in ROADS]
    edits += [
        {"method": "PATCH", "route": "sketch/shapes/terrace", "body": {"id": "terrace", "anchor_heights": [18, 15, 15, 18]}},
        {"method": "PATCH", "route": "sketch/shapes/knoll", "body": {"id": "knoll", "anchor_heights": [17, 17, 17, 17],
         "frames": [[[-31.5, 22.5, 19], [-26.5, 22.5, 19], [-26.5, 27.5, 19], [-31.5, 27.5, 19]],
                    [[-29.5, 24.5, 22], [-28.5, 24.5, 22], [-28.5, 25.5, 22], [-29.5, 25.5, 22]]]}},
        {"method": "PATCH", "route": "sketch/shapes/land/vertices/6", "body": {"x": -106, "z": 0}},
        {"method": "POST", "route": "sketch/shapes/land/bend",
         "body": {"edges": [9], "side": "out", "wander": 2.5, "step": 6, "seed": 5}},
    ]
    return {"takeOver": take, "edits": edits}


def main():
    import drive
    # the ground the places are laid on: the land as a mesh over its knots, and the stack over it, the roll
    # fading out 3 to 10 blocks from every shape a place becomes, the pond, the cavern and its two tunnels
    lay = layout([land()], [roll(), dell_pond()] + carves())
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": intent(),
                                              "note": "the ground, for the pieces"})
    stored = pieces(drive)
    for name, doc in (("intent", stored), ("layout", lay), ("places", places()), ("takeover", takeover())):
        with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)


if __name__ == "__main__":
    main()
