#!/usr/bin/env python3
"""Writes opus55j-lianwold's layout and intent: a destroy-the-monument jungle under a mirror across x = 0. Each
team's half is a jungle valley: a spawn hall seated under a jungle hill at the back, a stream rising from a
spring pool beside it and running east to fall into the gorge, the Canopy monument in a clearing north of the
stream with the jungle crowding its north flank, and the Terrace monument on a raised shelf to the south above
a sunk pond. The two valleys face each other across a void gorge spanned by the build zone.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55j-lianwold "Lianwold"

Drawn half: x < 0, red, looking east at blue. Every shape, modifier and prop is stated once on the red half and
fanned by the mirror. The trees are the author's own jungle set from the studio library, jungle-1 to jungle-6.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55j-lianwold", "Lianwold"

# ── the arrangement, in blocks ─────────────────────────────────────────────────────────────────
SPAWN = (-86, 0)              # the spawn hall's middle, under the back hill
CANOPY = (-50, -27)           # the north monument, in a clearing with the jungle on its north flank
TERRACE = (-50, 27)           # the south monument, on a shelf above the pond
POND = (-35, 37)              # the sunk pond in front of the terrace
SPRING = (-74, -13)           # where the stream rises
FRONT = -14                   # where the land ends at the gorge
GROUND = 20                   # the valley floor's top


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def depth(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


GRASS, DIRT, COARSE, PODZOL = solid(2), solid(3), solid(3, 1), solid(3, 2)
STONE, ANDESITE, COBBLE, MOSSY = solid(1), solid(1, 5), solid(4), solid(48)
GRAVEL, CLAY, SAND = solid(13), solid(82), solid(12)
JUNGLE_PLANKS = solid(5, 3)

SOIL = cell(31, 2, DIRT, COARSE)                                  # worn jungle floor, half and half
ROCK = noise(32, 2, COBBLE, STONE, ANDESITE, STONE, ANDESITE, MOSSY)  # stone and andesite, cobble and a little moss at the ends
FLOOR = noise(33, 2, SOIL, GRASS, GRASS, GRASS)                   # grass with five-block patches of worn soil at one end

JUNGLE = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": ROCK, "fill": depth((DIRT, 2), (noise(34, 3, STONE, ANDESITE, STONE), 1)),
    "rim": {"enabled": False, "depth": 1, "material": STONE},
    "surface": {"enabled": True, "depth": 3, "material": {"kind": "banded", "axis": "slope", "stack": {
        "ending": "hold", "bands": [
            {"material": depth((FLOOR, 1), (DIRT, 2)), "thickness": 34},
            {"material": depth((SOIL, 1), (DIRT, 2)), "thickness": 14},
            {"material": ROCK, "thickness": 42}]}}},
}

TRACK = cell(41, 3, DIRT, COARSE, JUNGLE_PLANKS)                  # the soft paths, a third each
RIVERBED = cell(42, 2, GRAVEL, CLAY, SAND)


def land():
    """The red half: one polygon from the gorge back to the west edge, its back corners cut. The front runs
    straight along x = -14 where the build zone meets it."""
    ring = [[FRONT, -46], [FRONT, 46], [-24, 52], [-50, 56], [-78, 54], [-98, 46], [-106, 28], [-108, 0],
            [-106, -28], [-98, -46], [-78, -54], [-50, -56], [-24, -52]]
    return {"id": "valley", "type": "polygon", "operation": "add", "floor": 0, "height": GROUND,
            "vertices": ring, "theme": "jungle"}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def modifiers():
    return [
        # the jungle hill at the back the spawn hall sits under, half of it over the void
        {"id": "back-hill", "op": "mound", "rise": 16, "power": 1.4, "soft": 0.5, "join": 2,
         "mask": mask(ellipse((-108, -10), 13, 22, 10), ellipse((-104, 26), 10, 14, -20))},
        # the long jungle ridge on the north edge, behind the canopy monument
        {"id": "north-ridge", "op": "ridge", "rise": 9, "wander": 2, "seed": 5,
         "mask": mask(line([(-96, -48), (-72, -54), (-44, -55), (-24, -52)], 14))},
        # the valley's broad roll
        {"id": "roll", "op": "noise", "seed": 6, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 26, "octaves": 2, "rise": 2.5}, {"cell": 8, "octaves": 1, "rise": 0.5}]},
        # the spawn hall's yard and the clearing round the canopy monument stand level
        {"id": "spawn-yard", "op": "level", "top": GROUND + 2, "inner": 0.7, "outer": 1.5,
         "mask": mask(ellipse((SPAWN[0] + 2, SPAWN[1]), 11, 12))},
        {"id": "clearing", "op": "level", "top": GROUND + 1, "inner": 0.6, "outer": 1.4,
         "mask": mask(ellipse(CANOPY, 10, 9))},
        # the shelf the terrace monument stands on, five over the valley
        {"id": "terrace", "op": "butte", "top": GROUND + 6, "cliff": 2, "talus": 5, "apron": 0.4, "jag": 0.12, "seed": 8,
         "mask": mask(ellipse(TERRACE, 11, 9, 15))},
        # the pond sunk in front of the terrace: a way in from below
        {"id": "pond", "op": "lake", "depth": 5, "shore": 3, "seed": 9, "bed_material": RIVERBED,
         "mask": mask(ellipse(POND, 9, 7, -20))},
        # the stream from the spring pool to the gorge, shallow enough to wade
        {"id": "spring", "op": "lake", "depth": 3, "shore": 2, "seed": 10, "bed_material": RIVERBED,
         "mask": mask(ellipse(SPRING, 5, 4))},
        {"id": "stream", "op": "river", "depth": 2, "water": 1, "bank": 3, "seed": 11, "bed_material": RIVERBED,
         "mask": mask(line([SPRING, (-64, -9), (-52, -12), (-38, -8), (-26, -10), (FRONT - 1, -7)], 5))},
    ]


# ── what stands on it ──────────────────────────────────────────────────────────────────────────
def library_style(name):
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"])


def house(sid, x0, z0, x1, z1, style, front):
    return {"id": sid, "kind": "house", "seed": sum(map(ord, sid)) % 997, "wings": [{"corners": [[x0, z0], [x1, z1]]}],
            "front": front, "style": style}


def tree(tid, x, z, style):
    return {"id": tid, "kind": "tree", "seed": sum(map(ord, tid)) % 991, "x": x, "z": z, "style": style}


def path(pid, points, wander=2, radius=1.5):
    return {"id": pid, "kind": "stroke", "seed": sum(map(ord, pid)) % 983, "points": [list(p) for p in points],
            "radius": radius, "style": "solid", "claimsGround": True, "pave": TRACK, "wander": wander,
            "wanderLength": 14, "ends": "round"}


# where the jungle stands, and why: a belt on the north ridge behind the canopy monument (cover to within a
# few blocks of it), trees on the back hill framing the spawn, a few along the stream's banks, and a fringe
# round the pond's far side. Nothing on the front brink, nothing on the open ground in front of a monument.
TREES = [
    # the north belt
    (-76, -40, 3), (-62, -46, 1), (-42, -48, 4), (-28, -43, 6),
    # the back hill
    (-98, -26, 6), (-96, 18, 3), (-94, -42, 2),
    # the stream banks
    (-60, -3, 5), (-34, -20, 1),
    # the far side of the pond, and the south edge
    (-26, 44, 2), (-42, 48, 4), (-66, 44, 1),
    # the jungle thickening: a second row on the north ridge, the south edge's belt, the back corners
    (-54, -38, 6), (-80, 34, 6), (-104, -12, 4),
]

TREE_SETS = ["jungle-%d" % k for k in range(1, 7)]


def dressing(trees_wanted=TREES):
    import showcase
    library = showcase.trees()
    styles = {f"jungle-{k}": library[f"jungle-{k}"]["style"] for k in range(1, 7)}
    styles["stilt"] = {"kind": "house", "shell": {"library": "jungle-trimmed-stilt-house"}}
    styles["lodge"] = {"kind": "house", "shell": {"library": "jungle-framed-cottage"}}
    styles["mossy-lodge"] = {"kind": "house", "shell": {"library": "jungle-mossy-lodge"}}
    styles["mossrock"] = {"kind": "boulder", "form": "round", "size": 3, "width": 1, "height": 0.8, "mossy": True,
                          "rock": noise(91, 2, ANDESITE, STONE, STONE, COBBLE)}
    sx, sz = SPAWN
    cx, cz = CANOPY
    tx, tz = TERRACE
    props = [
        # a stilt house on the stream bank and a lodge on the way to the terrace: the valley's two dwellings
        house("stilt-house", -70, -27, -63, -21, "stilt", "south"),
        house("lodge", -81, 15, -74, 21, "lodge", "east"),
        # the hamlet's meeting house, on the way to the front, between the two monuments' paths
        house("meeting-house", -64, 8, -55, 15, "mossy-lodge", "north"),
        # the paths: spawn door to each monument and to the front, and one along the stream to the stilt house
        path("to-canopy", [(sx + 7, sz - 3), (-74, -6), (-64, -14), (cx - 6, cz + 5)]),
        path("to-terrace", [(sx + 7, sz + 3), (-74, 8), (-64, 22), (tx - 8, tz)]),
        path("to-front", [(sx + 7, sz), (-62, 4), (-44, 2), (-28, 3), (FRONT - 2, 2)], wander=3),
        path("stilt-lane", [(-74, -6), (-68, -16), (-67, -20)], wander=1, radius=1),
        {"id": "boulder-1", "kind": "boulder", "seed": 61, "x": -46, "z": -6, "turn": 0, "style": "mossrock"},
        {"id": "boulder-2", "kind": "boulder", "seed": 62, "x": -24, "z": 22, "turn": 0, "style": "mossrock"},
        {"id": "ground-cover", "kind": "flora", "seed": 65,
         "points": [[FRONT, -56], [FRONT, 56], [-110, 56], [-110, -56]],
         "coverage": 0.16, "scale": 9, "octaves": 2, "fernShare": 0.6, "flowerShare": 0.03, "flowerScale": 16,
         "tallShare": 0.04},
    ]
    for k, (x, z, n) in enumerate(trees_wanted):
        props.append(tree(f"jungle-tree-{k}", x, z, f"jungle-{n}"))
    return {"styles": styles, "props": props}


def layout():
    return {
        "setup": {"mirror_mode": "mirror_x", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -120, "max_x": 120, "min_z": -64, "max_z": 64}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": [land()],
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": ["valley"]}]}}],
        "themes": {"jungle": JUNGLE}, "mapTheme": "jungle", "paint": [], "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": library_style("jungle-roofed-banded-stone-hall"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 21},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 52, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 56, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtm"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 5, minZ=sz - 6, maxX=sx + 5, maxZ=sz + 6, team="red")
    names = {"canopy": "Canopy Monument", "terrace": "Terrace Monument"}
    for key, (x, z) in (("canopy", CANOPY), ("terrace", TERRACE)):
        made = add(kind="destroyable", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{made['id']}/settings", {"key": "name", "text": names[key]})
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["destroyables"]:
        if goal["owner"] != "red":
            north = goal["anchor"]["z"] < 0
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{goal['id']}/settings",
                       {"key": "name", "text": names["canopy" if north else "terrace"], "alone": True})
    add(kind="buildArea", minX=FRONT - 1, minZ=-46, maxX=-FRONT + 1, maxZ=46)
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
