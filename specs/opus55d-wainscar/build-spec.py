#!/usr/bin/env python3
"""Writes opus55d-wainscar's layout and intent: a destroy-the-core badland under a mirror across x = 0, two red
tablelands facing each other over a void ravine, each core sunk in a walled pan forward of a spawn that sits
between two buttes.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55d-wainscar "Wainscar"

Drawn half: x < 0, red, looking east at blue. Every shape, modifier and prop is stated once on the red half and
fanned by the mirror.
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55d-wainscar", "Wainscar"

# ── the arrangement, in blocks ─────────────────────────────────────────────────────────────────
SPAWN = (-82, 4)             # the spawn hall's middle, between the two buttes
CORES = {"pan": (-46, -18), "terrace": (-49, 30)}
PAN = CORES["pan"]           # the sunk pan the north core stands in
TERRACE = (-48, 32)          # the shelf the south core stands on
NORTH_BUTTE = (-86, -26)     # the two buttes at the back
SOUTH_BUTTE = (-90, 36)
PLAZA = (-70, 28)            # the hamlet's plaza, between the spawn and the terrace
FRONT = -14                  # where the land ends at the ravine, about


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def depth(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


RED_SAND, RED_SANDSTONE, ORANGE_CLAY, CLAY = solid(12, 1), solid(179), solid(159, 1), solid(172)
DIRT, COARSE = solid(3), solid(3, 1)
# the orange ground, with patches of dirt ringed in hardened clay, and hardened clay on its own
ORANGE = cell(71, 2, RED_SAND, RED_SANDSTONE, ORANGE_CLAY)
SOIL = cell(72, 2, DIRT, COARSE)
FLATS = noise(73, 2, SOIL, CLAY, ORANGE, ORANGE, ORANGE, CLAY)
# the strata: hardened and stained clay in beds that follow the ground
STRATA = {"kind": "banded", "axis": "height", "follow": 100, "reach": 16, "stack": {"ending": "cycle", "bands": [
    {"material": CLAY, "thickness": 3}, {"material": ORANGE_CLAY, "thickness": 2}, {"material": CLAY, "thickness": 1},
    {"material": solid(159, 4), "thickness": 1}, {"material": CLAY, "thickness": 2}, {"material": solid(159, 12), "thickness": 2},
    {"material": solid(159, 0), "thickness": 1}, {"material": CLAY, "thickness": 2}, {"material": solid(159, 14), "thickness": 1}]}}

BADLAND = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": STRATA, "fill": STRATA,
    "rim": {"enabled": False, "depth": 1, "material": CLAY},
    "surface": {"enabled": True, "depth": 3, "material": {"kind": "banded", "axis": "slope", "stack": {
        "ending": "hold", "bands": [
            {"material": depth((FLATS, 1), (RED_SANDSTONE, 2)), "thickness": 32},
            {"material": depth((cell(74, 2, CLAY, RED_SANDSTONE, ORANGE_CLAY), 1), (CLAY, 2)), "thickness": 12},
            {"material": STRATA, "thickness": 46}]}}},
}

# the paths: hard ground, laid a third each
TRACK = cell(81, 3, solid(13), solid(1, 5), solid(4))        # gravel, andesite, cobblestone


# ── the ground ─────────────────────────────────────────────────────────────────────────────────
def land():
    """The red half: one polygon from the ravine back to the west edge, its corners cut."""
    rng = random.Random(56)
    ring, heights = [], []
    for z in (-42, -30, -18, -6, 6, 18, 30, 42, 48):                           # the front, north to south
        ring.append([FRONT - rng.uniform(-2, 2.5), z])
        heights.append(21)
    for x, z, h in ((-32, 52, 22), (-56, 54, 23), (-80, 52, 25), (-98, 40, 26)):
        ring.append([x, z + rng.uniform(-1.5, 1.5)])
        heights.append(h)
    for z in (24, 0, -24):
        ring.append([-98 + rng.uniform(-1.5, 1.5), z])
        heights.append(26)
    for x, z, h in ((-92, -32, 26), (-78, -44, 25), (-56, -47, 23), (-30, -46, 22)):
        ring.append([x, z + rng.uniform(-1.5, 1.5)])
        heights.append(h)
    ring = [[round(x, 1), round(z, 1)] for x, z in ring]
    return {"id": "mesa", "type": "polygon", "operation": "add", "floor": 0, "height": 22,
            "vertices": ring, "anchor_heights": heights, "theme": "badland"}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def modifiers():
    return [
        # the two buttes the spawn stands between
        {"id": "north-butte", "op": "butte", "top": 42, "cliff": 2, "talus": 6, "apron": 0.35, "jag": 0.15, "seed": 3,
         "mask": mask(ellipse(NORTH_BUTTE, 9, 12, 15))},
        {"id": "south-butte", "op": "butte", "top": 38, "cliff": 2, "talus": 6, "apron": 0.35, "jag": 0.15, "seed": 4,
         "mask": mask(ellipse(SOUTH_BUTTE, 8, 10, -10))},
        # the low ridge north of the pan, which an attacker climbs to drop onto the core from above
        {"id": "pan-rim", "op": "ridge", "rise": 7, "wander": 2, "seed": 5,
         "mask": mask(line([(-64, -37), (-48, -35), (-32, -38)], 12))},
        # the shelf the south core stands on, a step over the gullied flats
        {"id": "terrace", "op": "butte", "top": 30, "cliff": 2, "talus": 4, "apron": 0.4, "jag": 0.1, "seed": 8,
         "mask": mask(ellipse(TERRACE, 9, 8, 20))},
        # the badland's broad roll, and the gullies that score the south flats
        {"id": "roll", "op": "noise", "seed": 6, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 28, "octaves": 2, "rise": 3}, {"cell": 8, "octaves": 1, "rise": 0.6}]},
        {"id": "south-gullies", "op": "gullies", "count": 5, "depth": 3, "wander": 0.8, "sharpness": 3, "seed": 7,
         "mask": mask(ellipse((-28, 42), 12, 8))},
        # the spawn's yard and the hamlet's plaza stand level
        {"id": "spawn-yard", "op": "level", "top": 26, "inner": 0.7, "outer": 1.5,
         "mask": mask(ellipse((SPAWN[0] + 3, SPAWN[1]), 12, 12))},
        {"id": "plaza", "op": "level", "top": 23, "inner": 0.7, "outer": 1.4, "mask": mask(ellipse(PLAZA, 12, 9))},
        # the pan the core is sunk in: ground all round it to catch its lava
        {"id": "core-pan", "op": "level", "top": 15, "inner": 0.55, "outer": 1.25, "mask": mask(ellipse(PAN, 12, 10))},
        # the cut that runs from the ravine's brink down into the pan
        {"id": "cut", "op": "canyon", "depth": 6, "bed": 0.45, "wall": 2.5, "ledges": 0,
         "mask": mask(line([(FRONT + 1, -10), (-24, -13), (-34, -16)], 9))},
    ]


# ── what stands on it ──────────────────────────────────────────────────────────────────────────
def library_style(name):
    """A room style as the stamper reads it, from the studio's library."""
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"])


def house(sid, x0, z0, x1, z1, style, front):
    return {"id": sid, "kind": "house", "seed": sum(map(ord, sid)) % 997, "wings": [{"corners": [[x0, z0], [x1, z1]]}],
            "front": front, "style": style}


def tree(tid, x, z, style):
    return {"id": tid, "kind": "tree", "seed": sum(map(ord, tid)) % 991, "x": x, "z": z, "style": style}


def path(pid, points, wander=3, radius=1.5, pave=TRACK):
    return {"id": pid, "kind": "stroke", "seed": sum(map(ord, pid)) % 983, "points": [list(p) for p in points],
            "radius": radius, "style": "solid", "claimsGround": True, "pave": pave, "wander": wander,
            "wanderLength": 14, "ends": "round"}


TREES = [(-60, 42, "acacia-a"), (-60, 14, "acacia-b"), (-92, -14, "olive-a"), (-32, 26, "olive-a")]


def dressing():
    import showcase
    trees = showcase.trees()
    styles = {
        "townhouse": {"kind": "house", "shell": {"library": "stone-brick-roofed-sandstone-house"}},
        "timbered": {"kind": "house", "shell": {"library": "sandstone-half-timbered-house"}},
        "acacia-a": trees["acacia-3"]["style"], "acacia-b": trees["acacia-6"]["style"],
        "olive-a": trees["small-olive-2"]["style"],
        "outcrop": {"kind": "boulder", "form": "outcrop", "size": 5, "width": 1, "height": 1, "mossy": False,
                    "rock": noise(91, 2, solid(1, 5), solid(1), solid(1), solid(4))},
        "standing": {"kind": "boulder", "form": "round", "size": 2, "width": 0.7, "height": 3, "mossy": False,
                     "rock": noise(92, 2, solid(1, 5), solid(1), solid(1), solid(4))},
    }
    px, pz = PLAZA
    tx, tz = CORES["terrace"]
    nx, nz = CORES["pan"]
    props = [
        # the hamlet round its plaza: a townhouse and a timbered house either side of the street, one more behind
        house("townhouse", -81, 18, -73, 25, "townhouse", "east"),
        house("timbered-1", -67, 19, -60, 26, "timbered", "west"),
        house("timbered-2", -77, 29, -71, 34, "timbered", "east"),
        # the roads, each from the spawn door or another road to a core, the plaza or the ravine's brink
        path("to-pan", [(SPAWN[0] + 2, SPAWN[1] - 4), (-72, -6), (-62, -14), (nx - 7, nz + 2)], wander=2),
        path("to-plaza", [(SPAWN[0] + 2, SPAWN[1] + 4), (-71, 14), (-70, 27)], wander=1),
        # the high way: round the north butte and along the rim, to drop onto the pan core from above
        path("rim-way", [(SPAWN[0] + 1, SPAWN[1] - 6), (-72, -22), (-62, -32), (-50, -33), (nx + 2, nz - 9)], wander=2),
        path("plaza-terrace", [(-70, 27), (-63, 30), (tx - 8, tz + 1)], wander=1),
        path("terrace-front", [(tx - 8, tz + 1), (-52, 20), (-40, 14), (-28, 9), (FRONT - 1, 6)], wander=3),
    ]
    for k, (x, z, style) in enumerate(TREES):
        props.append(tree(f"tree-{k}", x, z, style))
        # a tree in a badland stands in a patch of dirt
        props.append({"id": f"tree-{k}-soil", "kind": "stroke", "seed": 70 + k, "points": [[x - 1, z], [x + 1, z]],
                      "radius": 2.5, "style": "rough", "claimsGround": False, "pave": SOIL})
    props += [
        {"id": "outcrop-1", "kind": "boulder", "seed": 61, "x": -31, "z": 40, "turn": 0, "style": "outcrop"},
        {"id": "outcrop-2", "kind": "boulder", "seed": 62, "x": -70, "z": -31, "turn": 0, "style": "outcrop"},
        {"id": "standing-1", "kind": "boulder", "seed": 63, "x": -24, "z": -34, "turn": 0, "style": "standing"},
        {"id": "standing-2", "kind": "boulder", "seed": 64, "x": -26, "z": 2, "turn": 0, "style": "standing"},
        {"id": "ground-cover", "kind": "flora", "seed": 65,
         "points": [[FRONT, -52], [FRONT, 52], [-100, 52], [-100, -52]],
         "coverage": 0.08, "scale": 12, "octaves": 2, "fernShare": 0.1, "flowerShare": 0.0, "flowerScale": 18,
         "tallShare": 0.0},
    ]
    return {"styles": styles, "props": props}


def layout():
    return {
        "setup": {"mirror_mode": "mirror_x", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -110, "max_x": 110, "min_z": -66, "max_z": 66}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": [land()],
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": ["mesa"]}]}}],
        "themes": {"badland": BADLAND}, "mapTheme": "badland", "paint": [], "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": library_style("brick-roofed-sandstone-house"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 37},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 56, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 56, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtc"],
        "meta": {"name": NAME, "created": "2026-12-18", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 5, minZ=sz - 6, maxX=sx + 5, maxZ=sz + 6, team="red")
    names = {"pan": "Pan Core", "terrace": "Terrace Core"}
    for key, (x, z) in CORES.items():
        made = add(kind="core", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{made['id']}/settings", {"key": "name", "text": names[key]})
    # every image carries its unit's name: the mirror keeps north north
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for core in listed["cores"]:
        if core["owner"] != "red":
            north = core["anchor"]["z"] < 0
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{core['id']}/settings",
                       {"key": "name", "text": names["pan" if north else "terrace"], "alone": True})
    add(kind="buildArea", minX=-16, minZ=-42, maxX=16, maxZ=46)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


if __name__ == "__main__":
    import drive  # noqa: E402
    lay, ite = layout(), intent()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": ite, "note": "the ground"})
    stored = pieces(drive)
    _, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    with open(os.path.join(HERE, f"{SLUG}.intent.json"), "w") as handle:
        json.dump(stored, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.layout.json"), "w") as handle:
        json.dump(sketch, handle, indent=1)
