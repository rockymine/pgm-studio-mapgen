#!/usr/bin/env python3
"""opus55r-brandholt: Brandholt, a wool and core board on one stepped stone table under a diagonal mirror.

Identity: each team holds a square keep in its corner, 42 high, with two terraces stepping down from it to the
lowland at 10. Under the west terrace lies the wool hall, an enclosure entered from the lowland, and a village of
stone houses stands on the lowland under the terrace's face. A ladder shaft drops from the keep into a cave at the lowland's
level, and beside the cave's mouth the forge race, a lava channel in a stone trench, runs along the foot of an
overhang jutting from the north terrace. Between the teams a butte stands on the mirror with a ridge across its top, a stepped slag
pyramid rises on each side's lowland, and black spires and a gate arch stand in the lanes. A bay fills the
corner on the mirror behind the west lane.

Drawn half: x > z, red, in the corner at +x, -z. The mirror is x = z, a point (x, z) has its image at (z, x).
Feature draw seed 1219, map 3 of 3.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55r-brandholt "Brandholt"
"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55r-brandholt", "Brandholt"

LOW, STEP, KEEP, BUTTE = 10, 28, 40, 26        # the lowland, the terraces, the keep, the butte's top
SPAWN = (64, -64)
CORE = (70, -20)
HALL = (22, -74, 38, -58)                      # the wool hall's floor, x0 z0 x1 z1
WOOL = (30, -68)
PYRAMID = (38, 10)


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


def banded(axis, bands, ending="hold", **more):
    return {"kind": "banded", "axis": axis, **more, "stack": {"ending": ending, "bands": [
        {"material": m, "thickness": t} for m, t in bands]}}


STONE, ANDESITE, POLISHED, COBBLE = solid(1), solid(1, 5), solid(1, 6), solid(4)
GRASS, DIRT, COARSE, GRAVEL = solid(2), solid(3), solid(3, 1), solid(13)
BRICK, MOSSY, CRACKED, CHISELED = solid(98), solid(98, 1), solid(98, 2), solid(98, 3)
NETHERRACK, COAL, OBSIDIAN = solid(87), solid(173), solid(49)

# the table's faces: courses of stone and andesite with a thin cobble seam, read by height
STRATA = banded("height", [(STONE, 3), (ANDESITE, 2), (STONE, 2), (COBBLE, 1), (ANDESITE, 3), (STONE, 1)],
                ending="cycle", follow=100, reach=12)


def theme(top, under, wall):
    """A theme read by depth: one course of `top`, two of `under`, then the table's stone."""
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": wall, "fill": STONE,
            "rim": {"enabled": False, "depth": 1, "material": STONE},
            "surface": {"enabled": True, "depth": 3, "material": banded("depth", [(top, 1), (under, 2)])}}


THEMES = {
    # the keep and its terraces: turf over dirt
    "turf": theme(noise(11, 3, COARSE, GRASS, GRASS, GRASS, GRASS, GRASS), DIRT, STRATA),
    # the lowland round the forge race: gravel and coarse dirt, scorched with netherrack
    "scorch": theme(noise(12, 4, GRAVEL, COARSE, COARSE, COARSE, COARSE, COARSE, STONE), GRAVEL, STRATA),
    # the butte and the slag: andesite and gravel over stone
    "ash": theme(noise(14, 3, GRAVEL, ANDESITE, ANDESITE, STONE, STONE), STONE, STRATA),
}


# ── the ground ─────────────────────────────────────────────────────────────────────────────────
def rect(rid, x0, z0, x1, z1, height, **more):
    return {"id": rid, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
            "floor": 0, "height": height, **more}


def ramp(rid, points, radius=2):
    """A straight ramp standing level through `[x, z, h]` points."""
    return {"id": rid, "type": "polyline", "operation": "add", "height_mode": "level", "radius": radius, "floor": 0,
            "vertices": [[p[0], p[1]] for p in points], "anchor_heights": [p[2] for p in points],
            "stroke_seed": sum(map(ord, rid)) % 97}


def pyramid():
    """The slag pyramid: a square foot on the lowland, lofted in square rings one block up and one in."""
    px, pz = PYRAMID
    half = 8
    def square(h, inset):
        r = half - inset
        return [[px - r, pz - r, h], [px + r, pz - r, h], [px + r, pz + r, h], [px - r, pz + r, h]]
    foot = [p[:2] for p in square(LOW, 0)]
    frames = [square(LOW + k, k * 1.1) for k in range(1, 7)]
    return {"id": "pyramid", "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0,
            "height": LOW, "vertices": foot, "anchor_heights": [LOW] * 4, "frames": frames, "theme": "ash"}


def hall():
    """The wool hall: an enclosure under the west terrace, its mouth on the terrace's lowland face."""
    x0, z0, x1, z1 = HALL
    return {"id": "wool-hall", "type": "polygon", "operation": "enclose", "floor": 0, "height": LOW + 2,
            "vertices": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], "clearance": 13, "cover": 2,
            "entries": [{"edge": 2, "width": 5, "rise": -2}], "theme": "ash"}


def team_ground():
    keep = rect("keep", 46, -82, 82, -46, KEEP, theme="turf")
    north = rect("north-terrace", 54, -46, 82, -14, STEP, theme="turf")
    west = rect("west-terrace", 14, -82, 46, -54, STEP, theme="turf")
    # the forge yard: a square sunk three into the keep round the shaft's head
    yard = rect("forge-yard", 47, -61, 55, -53, KEEP - 3, height_mode="level", relief_scope="hold", override=True,
                material=cell(16, 2, BRICK, CRACKED, ANDESITE, BRICK))
    ramps = [
        ramp("keep-north-ramp", [[79, -46, KEEP], [79, -22, STEP]]),
        ramp("keep-west-ramp", [[46, -79, KEEP], [22, -79, STEP]]),
        ramp("north-glacis", [[54, -18, STEP], [18, -18, LOW]], radius=2.5),
        ramp("butte-stair", [[27, -31, LOW], [8, -10, BUTTE]], radius=2),
        ramp("west-glacis", [[14, -68, STEP], [-26, -68, LOW]], radius=2.5),
    ]
    held = [keep, north, west, pyramid()] + ramps
    for shape in held:
        shape["relief_scope"] = "hold"
    return held + [yard, hall()]


def overhang():
    """The second layer: a shelf of the north terrace jutting out over the forge race, its underside 14 clear."""
    shelf = rect("overhang", 44, -38, 54, -22, 6, theme="turf", relief_scope="hold")
    return {"id": "shelf", "name": "Overhang", "base_y": STEP - 6, "layout": {
        "shapes": [shelf], "groups": [{"id": "shelf-g", "name": "Overhang", "mirrors": True, "shapeIds": ["overhang"]}]}}


def centre():
    """The lowland, one square under the whole board, and the ridge on the butte's top across the mirror."""
    ring = [[-84, -84], [84, -84], [84, -12], [-12, 84], [-84, 84]]
    floor = {"id": "lowland", "type": "polygon", "operation": "add", "floor": 0, "height": LOW, "vertices": ring,
             "theme": "scorch"}
    ridge = {"id": "ridge", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 1.5, "floor": 0,
             "vertices": [[-9, 9], [0, 0], [9, -9]], "anchor_heights": [BUTTE + 1, BUTTE + 4, BUTTE + 1],
             "theme": "ash"}
    return [floor, ridge]


def monuments():
    """The black spires and the gate arch, stuck three blocks into the lowland."""
    sunk = LOW - 3
    def box(bid, x0, z0, x1, z1, floor, height, material):
        return {"id": bid, "type": "box", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
                "floor": floor, "height": height, "material": material}
    dark = cell(61, 3, COAL, COAL, COAL, OBSIDIAN)
    worn = cell(62, 2, BRICK, MOSSY, CRACKED, BRICK)
    shapes = []
    for k, (sx, sz, tall) in enumerate([(2, -52, 14), (60, 6, 18), (-14, -42, 11)]):
        shapes += [box(f"spire-{k}-foot", sx - 1, sz - 1, sx + 3, sz + 3, sunk, 3 + 3, worn),
                   box(f"spire-{k}-shaft", sx, sz, sx + 2, sz + 2, sunk, 3 + tall, dark),
                   box(f"spire-{k}-tip", sx, sz, sx + 1, sz + 1, sunk + 3 + tall, 3, dark)]
    # the gate arch over the west lane where it leaves the glacis
    gx, gz = -32, -68
    shapes += [box("gate-north", gx, gz - 5, gx + 2, gz - 2, sunk, 3 + 8, worn),
               box("gate-south", gx, gz + 3, gx + 2, gz + 6, sunk, 3 + 8, worn),
               box("gate-lintel", gx, gz - 5, gx + 2, gz + 6, sunk + 11, 2, worn)]
    # a broken wall beside the pyramid
    px, pz = PYRAMID
    shapes += [box("ruin-wall", px + 11, pz - 6, px + 12, pz + 3, sunk, 3 + 4, worn),
               box("ruin-stub", px + 11, pz + 6, px + 12, pz + 8, sunk, 3 + 2, worn)]
    return {"id": "spires", "name": "Spires and gate", "base_y": 0, "thing": "spires",
            "layout": {"shapes": shapes, "groups": [{"id": "spires-g", "name": "Spires", "mirrors": True,
                                                     "shapeIds": [s["id"] for s in shapes]}]}}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def modifiers():
    return [
        # the lowland's slow roll; the keep, the terraces, their ramps and the pyramid hold their own tops
        {"id": "roll", "op": "noise", "seed": 30, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 22, "octaves": 2, "rise": 2.5}]},
        # the forge race's bed, held level with the lowland so the lava lies in its trench
        {"id": "race-bed", "op": "level", "top": LOW, "inner": 0.8, "outer": 1.0,
         "mask": mask(ellipse((40, -30), 3.5, 10))},
        # the butte on the mirror between the teams
        {"id": "butte", "op": "butte", "top": BUTTE, "cliff": 1.5, "talus": 5, "apron": 0.35, "jag": 0.12,
         "mask": mask(ellipse((0, 0), 13, 13), mirror=False)},
        # the bay in the corner on the mirror behind the west lanes
        {"id": "bay", "op": "coast", "shelf": 8, "depth": 5, "slope": 0.4,
         "mask": mask({"kind": "polygon", "points": [[-84, -84], [-40, -84], [-84, -40]]}, mirror=False)},
        # the forge cave: a ladder shaft from the forge yard down to a cave at the lowland's level, its mouth north
        {"id": "forge-cave", "op": "chamber", "floor": LOW, "height": 6, "cover": 6, "jag": 0.2,
         "mask": mask(ellipse((51, -53), 4, 4))},
        {"id": "forge-adit", "op": "tunnel", "cover": 4, "mouth": 0, "sag": 0, "weave": 0.5, "brush": "tube",
         "mask": mask({"kind": "line", "points": [[51, -52, LOW], [51, -47, LOW], [51, -42, LOW]], "width": 5})},
        {"id": "forge-shaft", "op": "shaft", "floor": LOW, "ladder": True,
         "mask": mask(ellipse((51, -57), 1.6, 1.6))},
    ]


# ── what stands on it ──────────────────────────────────────────────────────────────────────────
def library_style(name):
    """A room style as the stamper reads it, from the studio's library."""
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"])


# the spawn house, set by hand: a stone brick keep house with andesite courses, a hipped dark oak roof
SPAWN_HOUSE = {
    "foundation": {"plate": {"stack": {"bands": [{"material": POLISHED, "thickness": 1}], "ending": "hold"}, "extent": 1},
                   "surface": {"field": None, "border": None, "borderWidth": 1, "inlay": None, "inlayInset": 2,
                               "isPlain": True},
                   "footing": None},
    "roof": {"form": "hip", "pitch": 1, "slab": -1, "slabData": 0, "stair": 164, "wear": 0, "overhang": 1,
             "ridgeCap": True, "hole": False, "body": solid(5, 5), "verge": solid(5, 5), "gable": BRICK,
             "gableWindows": {"form": "open", "block": 102, "hostBlock": -1, "hostData": 0, "data": 0, "sill": 2,
                              "width": 1, "height": 1, "spacing": 3}},
    "wall": {"stack": {"bands": [{"material": cell(17, 2, BRICK, MOSSY, CRACKED, BRICK), "thickness": 2},
                                 {"material": ANDESITE, "thickness": 1},
                                 {"material": BRICK, "thickness": 3}], "ending": "hold"}, "extent": 6},
    "post": solid(17, 1), "head": None,
    "windows": {"form": "arched", "block": 109, "hostBlock": -1, "hostData": 0, "data": 0, "sill": 3, "width": 1,
                "height": 2, "spacing": 3},
    "storeys": [], "porch": None, "front": None, "beams": {"block": -1, "data": 0, "reach": 1, "any": False},
    "doorway": {"door": "air", "head": {"form": "arched", "block": 109, "fill": "upperSlab", "fillBlock": 44,
                                        "fillData": 5}, "width": None, "height": 3},
}


def stroke(sid, points, radius, pave):
    return {"id": sid, "kind": "stroke", "seed": sum(map(ord, sid)) % 983, "points": [list(p) for p in points],
            "radius": radius, "style": "solid", "claimsGround": True, "pave": pave, "wander": 1,
            "wanderLength": 14, "ends": "round"}


SETTS = cell(41, 2, COBBLE, ANDESITE, GRAVEL, COBBLE)


def dressing():
    styles = {"village": {"kind": "house", "shell": library_style("stone-brick-roofed-yellow-clay-cottage")},
              "longhouse": {"kind": "house", "shell": library_style("spruce-roofed-stone-longhouse")}}
    props = [
        # the village on the lowland under the west terrace's face
        {"id": "house-1", "kind": "house", "seed": 11, "wings": [{"corners": [[-2, -42], [4, -36]]}],
         "front": "north", "style": "village"},
        {"id": "house-2", "kind": "house", "seed": 12, "wings": [{"corners": [[13, -43], [20, -36]]}],
         "front": "north", "style": "longhouse"},
        {"id": "house-3", "kind": "house", "seed": 13, "wings": [{"corners": [[29, -42], [35, -36]]}],
         "front": "north", "style": "village"},
        # the solid lanes: off the west glacis's foot along the beach, and through the village
        stroke("west-lane", [(-26, -68), (-34, -60), (-42, -50)], 2, SETTS),
        stroke("village-lane", [(-2, -28), (20, -27), (40, -29)], 1.5, SETTS),
        # the forge race: lava out of the cave's foot, along the north terrace under the overhang
        {"id": "forge-race", "kind": "fluid", "seed": 3, "shape": "channel", "form": "stream", "fluid": "lava",
         "radius": 1.5, "depth": 2, "points": [[41, -37], [41, -30], [41, -23]]},
    ]
    return {"styles": styles, "props": props}


def layout():
    team = team_ground()
    middle = centre()
    return {
        "setup": {"bbox": {"min_x": -84, "max_x": 84, "min_z": -84, "max_z": 84}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": middle + team,
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": [s["id"] for s in team]},
                       {"id": "middle", "name": "Lowland", "mirrors": False, "shapeIds": [s["id"] for s in middle]}]}},
                   overhang(), monuments()],
        "things": [{"id": "spires", "kind": "shape", "name": "Black spires, gate arch and broken wall"}],
        "themes": THEMES, "mapTheme": "scorch", "paint": cave_rules(), "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": SPAWN_HOUSE, "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 1},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 72, "spawns": [], "observer": {"point": {"x": 0, "y": 64, "z": 0}, "yaw": 45},
        "build": {"maxHeight": 64, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["ctw", "dtc"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": {"mode": "mirror_d1", "centerX": 0, "centerZ": 0}, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    def patch(pid, key, text, alone=False):
        body = {"key": key, "text": text}
        if alone:
            body["alone"] = True
        drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{pid}/settings", body)
    sx, sz = SPAWN
    spawn = add(kind="spawn", minX=sx - 9, minZ=sz - 9, maxX=sx + 9, maxZ=sz + 9, team="red")
    drive.call("PUT", f"/map/{SLUG}/intent/pieces/{spawn['id']}/house",
               {"house": {"wings": [{"corners": [[sx - 4, sz - 4], [sx + 4, sz + 4]]}]}})
    drive.call("PUT", f"/map/{SLUG}/intent/pieces/{spawn['id']}/doors", {"doors": [{"edge": "north"}, {"edge": "west"}]})
    wx, wz = WOOL
    add(kind="woolRoom", minX=wx - 4, minZ=wz - 4, maxX=wx + 4, maxZ=wz + 4, team="red")
    core = add(kind="core", minX=CORE[0], minZ=CORE[1], maxX=CORE[0] + 1, maxZ=CORE[1] + 1, team="red")
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["cores"]:
        patch(goal["id"], "name", "Terrace Core", alone=True)
    colours = {"red": "orange", "blue": "light_blue"}
    for wool in listed["wools"]:
        patch(wool["id"], "color", colours.get(wool.get("owner") or wool.get("team"), "orange"), alone=True)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    for wool in stored["wools"]:
        wool["layer"] = "enclosure wool-hall"
    for goal in stored["cores"]:
        goal["float"] = 3
    drive.call("PUT", f"/map/{SLUG}/intent", stored)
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
