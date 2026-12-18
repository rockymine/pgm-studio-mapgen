#!/usr/bin/env python3
"""Writes opus55d-kettlemoor's layout and intent: a destroy-the-monument moor under a half turn, two monuments a
team, one beside a mill pond and one under a knoll, a hamlet on the green between them and a wooded edge at the
spawn's back.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55d-kettlemoor "Kettlemoor"

Drawn half: z < 0, red, looking south at blue across a strait the build zone spans. Every shape, modifier and
prop is stated once on the red half and fanned by the half turn about (0, 0).
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55d-kettlemoor", "Kettlemoor"

# ── the arrangement, in blocks ─────────────────────────────────────────────────────────────────
SPAWN = (0, -84)            # the spawn hall's middle, under the ridge
GOALS = {"west": (-27, -55), "east": (27, -55)}
POND = (-42, -51)           # the mill pond, west of the west monument
WOOD = (-44, -72)           # the rise the west wood stands on
KNOLL = (42, -36)           # the knoll, south-east of the east monument
GREEN = (0, -40)            # the hamlet's green
FRONT = -13                 # where the land ends at the strait, about


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def depth(*bands):
    """A depth stack: each band a material and a thickness, read down from the top course."""
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


GRASS, DIRT, COARSE, STONE, ANDESITE, COBBLE, GRAVEL = (solid(2), solid(3), solid(3, 1), solid(1), solid(1, 5),
                                                        solid(4), solid(13))
ROCK = noise(31, 2, ANDESITE, STONE, STONE, COBBLE)                 # stone and andesite, cobble at the end
SOIL = cell(32, 2, DIRT, COARSE)                                     # dirt and coarse dirt, half and half

MOOR = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": ROCK, "fill": noise(33, 3, ANDESITE, STONE, STONE, STONE),
    "rim": {"enabled": False, "depth": 1, "material": STONE},
    "surface": {"enabled": True, "depth": 4, "material": {"kind": "banded", "axis": "slope", "stack": {
        "ending": "hold", "bands": [
            {"material": depth((GRASS, 1), (DIRT, 2), (ROCK, 1)), "thickness": 40},
            {"material": depth((SOIL, 1), (DIRT, 1), (ROCK, 2)), "thickness": 8},
            {"material": ROCK, "thickness": 42}]}}},
}

# The green and the hamlet's yard: the same moor, its flat a worn turf of grass and coarse dirt patches.
TRACK = cell(41, 3, DIRT, COARSE, solid(5, 1))                      # dirt, coarse dirt, spruce planks
STEP = cell(42, 3, GRAVEL, ANDESITE, COBBLE)                         # the hard path by the monuments

# ── the ground ─────────────────────────────────────────────────────────────────────────────────
def land():
    """The red half: one polygon from the strait to the back edge, higher at the back than at the front, its
    back corners cut away where no journey goes."""
    rng = random.Random(55)
    ring, heights = [], []
    # the front, west to east, the coast wandering a few blocks either side of FRONT
    for x in range(-52, 53, 13):
        ring.append([x, FRONT - rng.uniform(-2, 2.5)])
        heights.append(18)
    # the east side, front to back, drawn in where the corner is cut
    for x, z, h in ((55, -34, 20), (56, -56, 22), (52, -76, 24), (40, -92, 26)):
        ring.append([x + rng.uniform(-1.5, 1.5), z])
        heights.append(h)
    # the back, east to west
    for x in (24, 8, -8, -24):
        ring.append([x, -99 + rng.uniform(-1.5, 1.5)])
        heights.append(26)
    for x, z, h in ((-40, -92, 26), (-52, -76, 24), (-56, -56, 22), (-55, -34, 20)):
        ring.append([x + rng.uniform(-1.5, 1.5), z])
        heights.append(h)
    ring = [[round(x, 1), round(z, 1)] for x, z in ring]
    return {"id": "moor", "type": "polygon", "operation": "add", "floor": 0, "height": 22,
            "vertices": ring, "anchor_heights": heights, "theme": "moor"}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def modifiers():
    gx, gz = GOALS["west"]
    ex, ez = GOALS["east"]
    return [
        # the wooded edge at the back: a long ridge with a saddle behind the spawn
        {"id": "back-ridge", "op": "ridge", "rise": 11, "wander": 4, "seed": 5,
         "mask": mask(line([(-58, -80), (-34, -94), (-9, -102)], 36), line([(9, -102), (34, -94), (58, -80)], 36))},
        # the rise the west wood stands on, behind the pond
        {"id": "wood-rise", "op": "mound", "rise": 6, "power": 1.3, "seed": 9,
         "mask": mask(ellipse(WOOD, 13, 16, -20))},
        # the knoll an attacker climbs to bridge onto the east monument from above
        {"id": "knoll", "op": "mound", "rise": 10, "power": 2.2, "seed": 6, "mask": mask(ellipse(KNOLL, 15, 12, 25))},
        # the hummocks of the open front
        {"id": "hummocks", "op": "lumps", "count": 7, "across": [8, 15], "heights": [1, 3], "seed": 10,
         "mask": mask({"kind": "polygon", "points": [[-30, FRONT - 6], [30, FRONT - 6], [30, -36], [-30, -36]]})},
        # the moor's own roll
        {"id": "roll", "op": "noise", "seed": 8, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 30, "octaves": 2, "rise": 4.5}, {"cell": 9, "octaves": 1, "rise": 0.8}]},
        # the hamlet stands on a low swell over the moor
        {"id": "green-swell", "op": "mound", "rise": 3, "power": 1.2, "seed": 11, "mask": mask(ellipse(GREEN, 24, 16))},
        # the spawn's yard, the two monument shelves and the hamlet's green stand level
        {"id": "spawn-yard", "op": "level", "top": 25, "inner": 0.75, "outer": 1.5,
         "mask": mask(ellipse((SPAWN[0], SPAWN[1] + 2), 13, 9))},
        {"id": "west-shelf", "op": "level", "top": 21, "inner": 0.6, "outer": 1.4, "mask": mask(ellipse((gx, gz), 8, 7))},
        {"id": "east-shelf", "op": "level", "top": 21, "inner": 0.6, "outer": 1.4, "mask": mask(ellipse((ex, ez), 8, 7))},
        {"id": "green", "op": "level", "top": 21, "inner": 0.7, "outer": 1.4, "mask": mask(ellipse(GREEN, 14, 9))},
        # the mill pond and the beck that leaves it for the strait
        {"id": "pond", "op": "lake", "depth": 3, "shore": 3, "mask": mask(ellipse(POND, 8, 7, -15)),
         "bed_material": cell(51, 2, GRAVEL, solid(12), COARSE)},
        {"id": "beck", "op": "river", "depth": 2, "water": 1, "bank": 3,
         "mask": mask(line([(POND[0] - 1, POND[1] + 6), (-45, -40), (-41, -31), (-46, -23), (-47, FRONT + 5)], 4)),
         "bed_material": cell(52, 2, GRAVEL, COARSE, solid(12))},
    ]


# ── what stands on it ──────────────────────────────────────────────────────────────────────────
def library_style(name):
    """A room style as the stamper reads it, from the studio's library."""
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"]) if row.get("style") else drive.call("GET", f"/room-styles/{row['id']}/json")[1]


def house(sid, x0, z0, x1, z1, style, front):
    return {"id": sid, "kind": "house", "seed": sum(map(ord, sid)) % 997, "wings": [{"corners": [[x0, z0], [x1, z1]]}],
            "front": front, "style": style}


def tree(tid, x, z, style):
    return {"id": tid, "kind": "tree", "seed": sum(map(ord, tid)) % 991, "x": x, "z": z, "style": style}


def path(pid, points, wander=3, radius=1.5, pave=TRACK):
    return {"id": pid, "kind": "stroke", "seed": sum(map(ord, pid)) % 983, "points": [list(p) for p in points],
            "radius": radius, "style": "solid", "claimsGround": True, "pave": pave, "wander": wander,
            "wanderLength": 14, "ends": "round"}


# The trees: oak with birch among it. The west wood stands on its rise behind the pond, and the ridge behind
# the spawn is planted on its gentler flanks so whoever climbs it finds a wood.
TREES = [(-38, -89, "oak-a"), (-48, -67, "oak-b"), (-53, -58, "birch-b"), (-30, -77, "oak-a"),
         (-24, -97, "oak-b"), (-14, -94, "birch-b"), (24, -93, "oak-a"), (36, -88, "birch-a"), (42, -75, "oak-b"),
         (KNOLL[0] + 3, KNOLL[1] + 2, "oak-a")]       # the one tree on the knoll's crown


def dressing():
    import showcase
    trees = showcase.trees()
    styles = {
        "cottage": {"kind": "house", "shell": {"library": "spruce-roofed-oak-cottage"}},
        "timbered": {"kind": "house", "shell": {"library": "oak-and-spruce-timbered-house"}},
        "barn": {"kind": "house", "shell": {"library": "hay-gambrel-barn"}},
        "oak-a": trees["oak-6"]["style"], "oak-b": trees["oak-8"]["style"],
        "birch-a": trees["birch-4"]["style"], "birch-b": trees["birch-7"]["style"],
        "cairn": {"kind": "boulder", "form": "cairn", "size": 3, "width": 1, "height": 1.2, "mossy": True,
                  "rock": noise(61, 2, ANDESITE, STONE, STONE, COBBLE)},
        "erratic": {"kind": "boulder", "form": "angular", "size": 4, "width": 0.9, "height": 0.8, "mossy": True,
                    "rock": noise(62, 2, ANDESITE, STONE, STONE, COBBLE)},
    }
    props = [
        # the hamlet, all on the west of its green so the knoll monument is seen across it: a cottage on the
        # north side, a timbered house on the west and a barn on the south-west
        house("cottage", -9, -56, -2, -50, "cottage", "south"),
        house("timbered", -21, -45, -14, -37, "timbered", "east"),
        house("barn", -17, -31, -9, -25, "barn", "north"),
        # the paths: the spawn door to each monument and on to the strait, and down through the green
        # every road starts at the spawn door or on another road and runs out to the brink of the strait
        path("through-green", [(0, -81), (0, -60), (0, -46), (4, -35), (9, -25), (7, -16)], wander=2),
        path("to-west", [(-2, -81), (-6, -72), (-16, -65), (-21, -59), (-28, -45), (-32, -29), (-30, -14)]),
        path("to-east", [(2, -81), (6, -72), (16, -65), (21, -59), (30, -46), (28, -30), (21, -14)]),
    ]
    for k, (x, z, style) in enumerate(TREES):
        props.append(tree(f"tree-{k}", x, z, style))
    props += [
        {"id": "knoll-cairn", "kind": "boulder", "seed": 71, "x": KNOLL[0] - 4, "z": KNOLL[1] - 3, "turn": 0,
         "style": "cairn"},
        {"id": "erratic-1", "kind": "boulder", "seed": 72, "x": 48, "z": -60, "turn": 0, "style": "erratic"},
        {"id": "erratic-2", "kind": "boulder", "seed": 73, "x": 42, "z": -20, "turn": 0, "style": "erratic"},
        {"id": "ground-cover", "kind": "flora", "seed": 74,
         "points": [[-58, FRONT], [58, FRONT], [58, -100], [-58, -100]],
         "coverage": 0.22, "scale": 10, "octaves": 2, "fernShare": 0.25, "flowerShare": 0.08, "flowerScale": 18,
         "tallShare": 0.04},
    ]
    return {"styles": styles, "props": props}


def layout():
    return {
        "setup": {"mirror_mode": "rot_180", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -80, "max_x": 80, "min_z": -110, "max_z": 110}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": [land()],
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": ["moor"]}]}}],
        "themes": {"moor": MOOR}, "mapTheme": "moor", "paint": [], "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": library_style("spruce-mountain-chalet"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 3},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 50, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 52, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtm"],
        "meta": {"name": NAME, "created": "2026-12-18", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        status, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 6, minZ=sz - 5, maxX=sx + 6, maxZ=sz + 5, team="red")
    names = {"west": "Pond Monument", "east": "Knoll Monument"}
    for side, (x, z) in GOALS.items():
        made = add(kind="destroyable", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        piece = made.get("id")
        for key, text in (("name", names[side]), ("style", "pillar-3"), ("materials", "obsidian")):
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{piece}/settings", {"key": key, "text": text})
    add(kind="buildArea", minX=-52, minZ=-15, maxX=52, maxZ=15)
    # every image of a monument carries its unit's name: the half turn takes the pond's west to blue's east
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["destroyables"]:
        if goal["owner"] != "red":
            east = goal["anchor"]["x"] > 0
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{goal['id']}/settings",
                       {"key": "name", "text": names["west" if east else "east"], "alone": True})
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
