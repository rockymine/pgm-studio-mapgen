#!/usr/bin/env python3
"""sonnet55-ashwick-sound -- Ashwick Sound, a destroy-the-monument board, mirror_d1.

Identity: three scorched islands in a void, a team's on each side of a small central isle; a river cuts across each
team island between its raised spawn and the monument it defends, a lava pool and a ruined village sit beside it, and
the teams meet only over the build zone between the islands.

Writes sonnet55-ashwick-sound.layout.json and .intent.json. Pilot map 2 of the 18 Dec wave (seed 1218).

    PGM_STUDIO_API=http://localhost:7894/api tools/drive.py specs/sonnet55-ashwick-sound "Ashwick Sound"
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG, NAME = "sonnet55-ashwick-sound", "Ashwick Sound"

BASE = 20                      # the islands' standing height
CX, CZ, RADIUS = 64, -64, 42   # the north-east team island


def image(point):
    """The mirror_d1 image of a point: x and z swap."""
    return [point[1], point[0]] + list(point[2:])


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def patch(seed, size, *blocks, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 2, "palette": list(blocks), "rise": rise}


def banded(axis, bands, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"ending": ending, "bands": [
        {"material": material, "thickness": thickness} for thickness, material in bands]}}


# One theme, on the depth axis: scorched ground over stone. The top course is a patchwork of coarse dirt, podzol,
# gravel and andesite; two courses of dirt and then stone lie under it.
THEME = {"bedrock": {"relative": False, "value": 1}, "rimEdges": "void",
         "rim": {"enabled": False, "depth": 1, "material": solid(1)},
         "wallEnabled": True, "wallOnTerrainFaces": True, "wall": patch(5, 6, solid(1), solid(1, 5), solid(173), rise=3),
         "fill": solid(1),
         "surface": {"enabled": True, "depth": 3, "soil": None, "material": banded("depth", [
             (1, patch(7, 5, solid(3, 2), solid(3, 2), solid(3, 1), solid(3, 1), solid(13), solid(1, 5))),
             (2, patch(8, 4, solid(3, 0), solid(3, 1), solid(1, 5)))])}}


# ---- ground: three land masses ---------------------------------------------------------------------------------
def island(sid, cx, cz, radius, seed, count=16, **more):
    """An organic lasso round (cx, cz): a ring of points whose radius wanders."""
    rng = random.Random(seed)
    ring = []
    for k in range(count):
        angle = 2 * math.pi * k / count
        reach = radius * (1 + 0.16 * math.sin(3 * angle + seed) + rng.uniform(-0.07, 0.07))
        ring.append([round(cx + reach * math.cos(angle)), round(cz + reach * math.sin(angle))])
    return {"id": sid, "type": "lasso", "operation": "add", "floor": 0, "height": BASE, "vertices": ring, **more}


def central_isle(radius=20, count=24):
    """A ring symmetric under x <-> z: its radius depends only on the angle from the diagonal."""
    ring = []
    for k in range(count):
        angle = 2 * math.pi * k / count
        t = angle - math.pi / 4
        reach = radius * (1 + 0.18 * math.cos(4 * t) + 0.08 * math.cos(2 * t))
        ring.append([round(reach * math.cos(angle)), round(reach * math.sin(angle))])
    return {"id": "central-isle", "type": "lasso", "operation": "add", "floor": 0, "height": BASE, "vertices": ring}


team_island = island("team-island", CX, CZ, RADIUS, 4)

# loft: a knoll beside the monument, lofted through two frames
KNOLL = (36, -78)
def ring_at(cx, cz, radius, height, count=10, wobble=0.0, seed=0):
    rng = random.Random(seed)
    return [[round(cx + radius * (1 + rng.uniform(-wobble, wobble)) * math.cos(2 * math.pi * k / count), 1),
             round(cz + radius * (1 + rng.uniform(-wobble, wobble)) * math.sin(2 * math.pi * k / count), 1), height]
            for k in range(count)]

knoll_foot = ring_at(KNOLL[0], KNOLL[1], 11, BASE, wobble=0.12, seed=2)
knoll = {"id": "knoll", "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0, "height": BASE,
         "vertices": [p[:2] for p in knoll_foot], "anchor_heights": [BASE] * len(knoll_foot),
         "frames": [ring_at(KNOLL[0], KNOLL[1], 7.5, BASE + 8, 8, 0.1, 3), ring_at(KNOLL[0], KNOLL[1], 3.5, BASE + 12, 6, 0.1, 4)]}

# override: a quarry pad sunk into the ground, taking the ground under it
quarry = {"id": "quarry", "type": "polygon", "operation": "add", "override": True, "height_mode": "sink", "floor": 0,
          "height": 4, "skirt": 2, "relief_scope": "hold",
          "vertices": [[p[0], p[1]] for p in ring_at(84, -44, 6.5, 0, 9, 0.15, 5)]}

# crest: a sunken lane along the island, one line sunk three blocks into the ground it crosses
crest = {"id": "crest", "type": "polyline", "operation": "add", "height_mode": "sink", "radius": 2.5, "floor": 0,
         "height": 3, "vertices": [[60, -92], [62, -82], [70, -74], [80, -70]], "stroke_seed": 6, "stroke_edge": "tapered"}

# solids stuck into the terrain: two spires, a ruined wall and an arch, each bedded into the ground
def spire(sid, x, z, radius, height):
    return {"id": sid, "type": "cylinder", "operation": "add", "center_x": x, "center_z": z, "radius": radius,
            "floor": BASE, "height": height, "sunk": 3, "relief_scope": "hold"}

def box(sid, x0, z0, x1, z1, floor, height, sunk=0, **more):
    return {"id": sid, "type": "box", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
            "floor": floor, "height": height, "sunk": sunk, "relief_scope": "hold", **more}

solids = [spire("spire-a", 28, -64, 2.5, 16), spire("spire-b", 98, -52, 2, 12),
          box("ruin-wall-a", 66, -102, 78, -101, BASE, 5, sunk=1), box("ruin-wall-b", 66, -102, 67, -96, BASE, 4, sunk=1),
          box("arch-left", 44, -94, 46, -92, BASE, 7, sunk=2), box("arch-right", 50, -94, 52, -92, BASE, 7, sunk=2),
          box("arch-lintel", 44, -94, 52, -92, BASE + 7, 2)]

# the stair out of the raised spawn room: five blocks of rise over seven of run, south of its door
spawn_stair = {"id": "spawn-stair", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 3, "floor": 0,
               "vertices": [[82.5, -73], [82.5, -65]], "anchor_heights": [BASE + 5, BASE], "stroke_seed": 2}
team_shapes = [team_island, knoll, quarry, crest, spawn_stair] + solids
centre_shapes = [central_isle()]

MODIFIERS = [
    {"id": "foothills", "op": "scarp", "height": 7, "side": 1, "cliff": 3, "talus": 6, "apron": 0.3,
     "mask": {"areas": [{"kind": "line", "points": [[26, -52], [30, -40], [36, -30]], "width": 12}], "mirror": True}},
    {"id": "sound", "op": "river", "depth": 3, "water": 1, "bank": 4,
     "mask": {"areas": [{"kind": "line", "points": [[96, -78], [78, -64], [64, -56], [50, -52], [40, -40]], "width": 7}], "mirror": True}},
    {"id": "bay", "op": "coast", "level": BASE - 3, "shelf": 6, "depth": 4, "slope": 0.4,
     "mask": {"areas": [{"kind": "ellipse", "at": [90, -30], "rx": 10, "rz": 8, "angle": 20}], "mirror": True}},
]

# ---- dressing (one half; fanned across mirror_d1) -------------------------------------------------------------------
# Forest of one kind, in the north-west pocket, where the studio's tree seats lie (`sketch/seats?kind=tree`).
FOREST_AT = [(38, -95), (43, -90), (30, -80), (32, -91), (42, -80), (26, -87), (24, -80), (36, -84)]
FOREST = [{"id": f"pine-{i + 1}", "kind": "tree", "seed": 100 + i, "x": x, "z": z, "style": "spruce-14"}
          for i, (x, z) in enumerate(FOREST_AT)]

HOUSES = [("rubble-and-spruce-house", [[52, -49], [58, -43]], "north"),
          ("stone-and-spruce-barn", [[68, -50], [76, -44]], "north"),
          ("spruce-roofed-stone-cottage", [[52, -36], [58, -31]], "south"),
          ("granite-hipped-house", [[68, -36], [75, -30]], "south")]

DRESSING = {
    "styles": {
        "spruce-14": {"kind": "tree", "form": "template", "species": "spruce", "height": 14},
        **{style: {"kind": "house", "library": style} for style, _, _ in HOUSES},
        "outcrop-6": {"kind": "boulder", "form": "outcrop", "size": 6, "rock": patch(12, 3, solid(1, 5), solid(1), solid(4))},
    },
    "props": FOREST + [
        {"id": "outcrop-1", "kind": "boulder", "seed": 41, "x": 66, "z": -68, "style": "outcrop-6"},
        {"id": "outcrop-2", "kind": "boulder", "seed": 42, "x": 99, "z": -74, "style": "outcrop-6"},
        {"id": "outcrop-3", "kind": "boulder", "seed": 43, "x": 90, "z": -40, "style": "outcrop-6"},
        {"id": "ashpath", "kind": "stroke", "seed": 21, "radius": 3, "style": "tapered", "coverage": 1.0, "claimsGround": True,
         "pave": patch(21, 3, solid(13), solid(3, 1), solid(1, 5)), "points": [[78, -78], [70, -72], [60, -66], [52, -62]]},
        {"id": "lava-pool", "kind": "fluid", "shape": "pool", "fluid": "lava", "form": "natural", "seed": 90, "radius": 3, "depth": 3,
         "shore": 2, "edge": 1.2, "level": BASE - 1,
         "points": [[84, -58], [89, -56], [91, -51], [87, -48], [82, -50], [80, -54]]},
    ] + [{"id": f"house-{i + 1}", "kind": "house", "seed": 700 + i, "front": front, "style": style,
          "wings": [{"corners": corners, "spec": {"ridge": "alongX", "storeysHigh": 1}}]}
         for i, (style, corners, front) in enumerate(HOUSES)] + [
        {"id": "cloud-1", "kind": "cloud", "seed": 801, "x": 60, "z": -60, "form": "heap", "size": 12, "height": {"at": 88}},
        {"id": "cloud-2", "kind": "cloud", "seed": 802, "x": 30, "z": -20, "form": "bank", "size": 10, "height": {"at": 96}},
        {"id": "cloud-3", "kind": "cloud", "seed": 803, "x": 100, "z": -100, "form": "twin", "size": 9, "height": {"at": 92}},
    ],
}

# the raised room: red's spawn room stands five blocks over the ground it was drawn on
ROOMS = {"spawn-red": {"floor": 0, "height": BASE + 5, "height_authored": True, "relief_scope": "hold"},
         "spawn-blue": {"floor": 0, "height": BASE + 5, "height_authored": True, "relief_scope": "hold"}}

layout = {
    "setup": {"bbox": {"min_x": -112, "max_x": 112, "min_z": -112, "max_z": 112}},
    "layers": [{"id": "ground", "name": "Ground", "base_y": 0,
                "layout": {"shapes": centre_shapes + team_shapes,
                           "groups": [{"id": "centre", "name": "Central isle", "mirrors": False, "shapeIds": ["central-isle"]},
                                      {"id": "team", "name": "Team island", "mirrors": True,
                                       "shapeIds": [s["id"] for s in team_shapes]}]}}],
    "themes": {"ashfall": THEME}, "mapTheme": "ashfall", "paint": [], "modifiers": MODIFIERS, "rooms": ROOMS,
}

# The dressing is stated in the refinement, where a house names its library row.
refinement = {"dressing": DRESSING}


def spawn(team, at, yaw, image_no, iron):
    x, z = at
    return {"id": f"spawn-{team}", "layer": None, "stamp": {"kind": "spawn", "unit": "spawn-1", "image": image_no},
            "reflected": image_no == 1, "team": team, "point": {"x": x, "y": BASE + 5, "z": z}, "yaw": yaw,
            "protection": [{"points": [[int(x - 10), int(z - 10)], [int(x + 10), int(z - 10)], [int(x + 10), int(z + 10)], [int(x - 10), int(z + 10)]]}],
            "doors": [{"edge": "south" if image_no == 0 else "east"}], "house": None, "iron": [{"x": iron[0], "y": BASE + 5, "z": iron[1]}]}


def monument(team, at, image_no):
    return {"id": f"monument-{team}", "layer": None, "stamp": {"kind": "destroyable", "unit": "destroyable-1", "image": image_no},
            "owner": team, "name": "The Ash Beacon", "style": "pillar-3", "materials": "obsidian", "repairable": False,
            "anchor": {"x": at[0], "y": BASE, "z": at[1]}, "float": 4}


SPAWN_RED, SPAWN_BLUE = (82.5, -82.5), (-82.5, 82.5)
MONUMENT_RED = (48.5, -60.5)
GAP_RED = {"points": [[16, -44], [44, -44], [44, -16], [16, -16]]}
GAP_BLUE = {"points": [[-44, 16], [-16, 16], [-16, 44], [-44, 44]]}
GAP_MID = {"points": [[-16, -16], [16, -16], [16, 16], [-16, 16]]}

intent = {
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 64,
    "spawns": [spawn("red", SPAWN_RED, 225, 0, (75.5, -88.5)), spawn("blue", SPAWN_BLUE, 45, 1, (-88.5, 75.5))],
    "observer": {"point": {"x": 0, "y": 70, "z": 0}, "yaw": 0},
    "build": {"maxHeight": 64, "areas": [GAP_RED, GAP_MID, GAP_BLUE], "holes": []},
    "destroyables": [monument("red", MONUMENT_RED, 0), monument("blue", image(MONUMENT_RED), 1)],
    "gamemodes": ["dtm"],
    "symmetry": {"mode": "mirror_d1", "centerX": 0, "centerZ": 0},
    "meta": {"name": NAME, "created": "2026-12-18", "authors": [{"name": "Sonnet 5.5"}], "contributors": []},
    "islandTeams": {},
}

if __name__ == "__main__":
    for suffix, doc in (("layout", layout), ("intent", intent), ("refinement", refinement)):
        with open(os.path.join(HERE, f"{SLUG}.{suffix}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)
