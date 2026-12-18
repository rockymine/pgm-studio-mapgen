#!/usr/bin/env python3
"""Writes opus55d-rimefold's layout and intent: a capture-the-wool snowfield under a half turn, two wools a team in
bastions at the back corners, the spawn on a high shelf under a pine ridge, a tor and an esker splitting the field
into three ways, and a frozen tarn under the spawn shelf.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55d-rimefold "Rimefold"

Drawn half: z < 0, red, looking south at blue across a strait the build zone spans. Every shape, modifier and
prop is stated once on the red half and fanned by the half turn about (0, 0).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55d-rimefold", "Rimefold"

# ── the arrangement, in blocks ─────────────────────────────────────────────────────────────────
SPAWN = (0, -90)                                   # the spawn hall's middle, on the shelf under the ridge
WOOLS = {"west": (-57, -71), "east": (57, -71)}    # the two wool bastions' middles
WOOL_HALF = 7                                      # a wool room is 14 blocks square
TOR = (-26, -46)                                   # the rock tor west of the middle way
ESKER = [(20, -30), (28, -44), (34, -58)]          # the gravel ridge east of the middle way
TARN = (16, -72)                                   # the frozen tarn under the spawn shelf
FRONT = -10                                        # where the land ends at the strait


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def depth(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


SNOW, PACKED_ICE, STONE, ANDESITE, COBBLE = solid(80), solid(174), solid(1), solid(1, 5), solid(4)
GRAVEL, DIRT, COARSE, PODZOL = solid(13), solid(3), solid(3, 1), solid(3, 2)
DIORITE, GRANITE = solid(1, 3), solid(1, 1)
# the snowfield: snow over most of it, wind-scoured patches where stone and gravel show, polished diorite in the drifts, and blue ice in hollows
SNOWFIELD = cell(71, 3, SNOW, SNOW, SNOW, solid(1, 4))
SCOUR = cell(72, 2, SNOW, ANDESITE, GRAVEL)
ICE = cell(73, 2, PACKED_ICE, SNOW)
FLATS = noise(74, 2, ICE, SNOWFIELD, SNOWFIELD, SNOWFIELD, SNOWFIELD, SCOUR)
SHOULDER = cell(75, 2, SNOW, ANDESITE, STONE, DIORITE)
ROCK = cell(76, 2, STONE, STONE, ANDESITE, ANDESITE, COBBLE)

RIME = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": ROCK, "fill": STONE,
    "rim": {"enabled": False, "depth": 1, "material": STONE},
    "surface": {"enabled": True, "depth": 3, "material": {"kind": "banded", "axis": "slope", "stack": {
        "ending": "hold", "bands": [
            {"material": depth((FLATS, 1), (DIRT, 2)), "thickness": 30},
            {"material": depth((SHOULDER, 1), (STONE, 2)), "thickness": 14},
            {"material": ROCK, "thickness": 46}]}}},
}

# the paths: trodden snow over gravel, a third of it showing through
TRACK = cell(81, 3, GRAVEL, SNOW, solid(1, 5))


# ── the ground ─────────────────────────────────────────────────────────────────────────────────
def land():
    """The red half: one polygon from the strait back to the ridge, its back corners squared off as wool bastions."""
    ring = [
        # the front, west to east, flat to the strait
        (-34, FRONT, 20), (-12, FRONT, 20), (12, FRONT, 20), (34, FRONT, 20),
        # the east coast pinches in at the waist, then the bay before the east bastion
        (42, -22, 21), (44, -38, 21), (52, -50, 22), (64, -55, 22), (64, -79, 22),
        # the bastion's back, then up to the ridge behind the spawn
        (40, -79, 23), (34, -92, 28), (22, -104, 32), (-22, -104, 32), (-34, -92, 28), (-40, -79, 23),
        # the west bastion, its bay and the west coast back to the front
        (-64, -79, 22), (-64, -55, 22), (-52, -50, 22), (-44, -38, 21), (-42, -22, 21),
    ]
    return {"id": "field", "type": "polygon", "operation": "add", "floor": 0, "height": 20,
            "vertices": [[x, z] for x, z, _ in ring], "anchor_heights": [h for _, _, h in ring], "theme": "rime"}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def modifiers():
    return [
        # the pine ridge at the back, with the spawn shelf cut into its foot
        {"id": "back-ridge", "op": "ridge", "rise": 12, "wander": 3, "seed": 5,
         "mask": mask(line([(-30, -96), (0, -101), (30, -96)], 16))},
        # the tor west of the middle way: a rock an attacker climbs to see both wools
        {"id": "tor", "op": "mound", "rise": 11, "power": 2.0, "seed": 6, "mask": mask(ellipse(TOR, 10, 8, 30))},
        # the esker: a long gravel ridge east of the middle way
        {"id": "esker", "op": "ridge", "rise": 6, "wander": 2, "seed": 7, "mask": mask(line(ESKER, 10))},
        # the snowfield's drifts
        {"id": "drifts", "op": "noise", "seed": 8, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 26, "octaves": 2, "rise": 4}, {"cell": 8, "octaves": 1, "rise": 0.6}]},
        # the spawn shelf, the two bastions and the front stand level
        {"id": "spawn-shelf", "op": "level", "top": 33, "inner": 0.7, "outer": 1.5,
         "mask": mask(ellipse((SPAWN[0], SPAWN[1] + 1), 17, 13))},
        {"id": "west-bastion", "op": "level", "top": 23, "inner": 0.8, "outer": 1.3,
         "mask": mask(ellipse(WOOLS["west"], 11, 11))},
        {"id": "east-bastion", "op": "level", "top": 23, "inner": 0.8, "outer": 1.3,
         "mask": mask(ellipse(WOOLS["east"], 11, 11))},
        {"id": "front", "op": "level", "top": 20, "inner": 0.7, "outer": 1.4,
         "mask": mask(ellipse((0, FRONT - 6), 42, 12))},
        # the frozen tarn under the shelf, iced over
        {"id": "tarn", "op": "lake", "depth": 3, "shore": 3, "mask": mask(ellipse(TARN, 8, 5, 10)),
         "bed_material": cell(51, 2, GRAVEL, STONE)},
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


# the pines: a stand along the ridge and a few round the tor and the bastions
TREES = [(-24, -98, "pine-a"), (14, -101, "pine-b"), (30, -90, "spruce-b"),
         (-36, -86, "spruce-a"), (-34, -52, "spruce-b"), (-18, -40, "spruce-a"),
         (40, -50, "spruce-b")]


def dressing():
    import showcase
    trees = showcase.trees()
    styles = {
        "hut": {"kind": "house", "shell": {"library": "spruce-roofed-stone-cottage"}},
        "longhouse": {"kind": "house", "shell": {"library": "spruce-roofed-stone-longhouse"}},
        "pine-a": trees["large-pine-2"]["style"], "pine-b": trees["large-pine-4"]["style"],
        "spruce-a": trees["tall-spruce-3"]["style"], "spruce-b": trees["tall-spruce-5"]["style"],
        "erratic": {"kind": "boulder", "form": "angular", "size": 3, "width": 1, "height": 0.9, "mossy": False,
                    "rock": cell(91, 2, GRANITE, solid(1, 2))},
        "cairn": {"kind": "boulder", "form": "cairn", "size": 2, "width": 0.8, "height": 1.6, "mossy": False,
                  "rock": cell(92, 2, GRANITE, solid(48))},
    }
    wx, wz = WOOLS["west"]
    ex, ez = WOOLS["east"]
    sx, sz = SPAWN
    props = [
        # a herder's longhouse on the field between the spawn and the tor, a hut by the tarn
        house("longhouse", -24, -74, -14, -66, "longhouse", "east"),
        house("hut", 30, -70, 36, -64, "hut", "west"),
        # the roads: from the spawn door down to each bastion and to the strait
        path("to-west", [(sx - 3, sz + 7), (-12, -78), (-30, -72), (wx + WOOL_HALF + 3, wz)], wander=2),
        path("to-east", [(sx + 3, sz + 7), (12, -79), (36, -76), (ex - WOOL_HALF - 3, ez)], wander=2),
        path("to-front", [(sx, sz + 7), (2, -66), (-4, -40), (2, -20), (0, FRONT - 1)], wander=3),
    ]
    for k, (x, z, style) in enumerate(TREES):
        props.append(tree(f"tree-{k}", x, z, style))
        # a pine in a snowfield stands in a patch of needles over the soil
        props.append({"id": f"tree-{k}-soil", "kind": "stroke", "seed": 70 + k, "points": [[x - 1, z], [x + 1, z]],
                      "radius": 2.5, "style": "rough", "claimsGround": False, "pave": cell(77 + k, 2, PODZOL, COARSE)})
    props += [
        {"id": "cairn-1", "kind": "boulder", "seed": 61, "x": TOR[0] + 1, "z": TOR[1] + 1, "turn": 0, "style": "cairn"},
        {"id": "erratic-1", "kind": "boulder", "seed": 62, "x": 8, "z": -30, "turn": 0, "style": "erratic"},
        {"id": "erratic-2", "kind": "boulder", "seed": 63, "x": -36, "z": -28, "turn": 0, "style": "erratic"},
        {"id": "erratic-3", "kind": "boulder", "seed": 64, "x": 36, "z": -34, "turn": 0, "style": "erratic"},
    ]
    return {"styles": styles, "props": props}


def layout():
    return {
        "setup": {"mirror_mode": "rot_180", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -78, "max_x": 78, "min_z": -116, "max_z": 116}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": [land()],
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": ["field"]}]}}],
        "themes": {"rime": RIME}, "mapTheme": "rime", "paint": [], "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": library_style("spruce-mountain-chalet"),
                       "wool": library_style("spruce-hipped-stone-brick-cottage")},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 30},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 60, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 60, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["ctw"],
        "meta": {"name": NAME, "created": "2026-12-18", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 7, minZ=sz - 7, maxX=sx + 7, maxZ=sz + 7, team="red")
    for side, (x, z) in WOOLS.items():
        add(kind="woolRoom", minX=x - WOOL_HALF, minZ=z - WOOL_HALF, maxX=x + WOOL_HALF, maxZ=z + WOOL_HALF,
            team="red")
    colours = {"wool-red": "yellow", "wool-blue": "cyan"}
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for wool in listed["wools"]:
        if wool["id"] in colours:
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{wool['id']}/settings",
                       {"key": "color", "text": colours[wool["id"]], "alone": True})
    add(kind="buildArea", minX=-34, minZ=FRONT, maxX=34, maxZ=-FRONT)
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
