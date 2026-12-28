#!/usr/bin/env python3
"""sonnet55-tarrow-cleft -- Tarrow Cleft, a capture-the-flag crag board, mirror_z.

Identity: two teams hold sunken halls on the high plateaus at the ends of one rectangular crag; a sheer cliff drops
each plateau to a basin where its flag stands, a chasm splits the middle and a plank bridge is the short way across.

Writes sonnet55-tarrow-cleft.layout.json and .intent.json. Pilot map 1 of the 18 Dec wave (seed 1218).

    PGM_STUDIO_API=http://localhost:7894/api tools/drive.py specs/sonnet55-tarrow-cleft "Tarrow Cleft" --override
"""
import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG, NAME = "sonnet55-tarrow-cleft", "Tarrow Cleft"

FIELD, PLATEAU, HALL = 14, 36, 31   # standing heights: the basins, the team plateaus, the sunken hall's floor
W, L = 32, 64                       # half width and half length of the crag


def rect(sid, x0, z0, x1, z1, height, **more):
    return {"id": sid, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
            "floor": 0, "height": height, **more}


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def banded(axis, bands, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"ending": ending, "bands": [
        {"material": material, "thickness": thickness} for thickness, material in bands]}}


def theme(surface, wall, fill):
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "void",
            "rim": {"enabled": False, "depth": 1, "material": solid(1)},
            "wallEnabled": True, "wallOnTerrainFaces": True, "wall": wall, "fill": fill,
            "surface": {"enabled": True, "depth": 3, "material": surface, "soil": None}}


def patch(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 2, "palette": list(blocks), "rise": 0}


def layered(top, under):
    """A surface of three courses: `top` on the first, `under` on the next two."""
    return banded("depth", [(1, top), (2, under)])


# Two themes, both stated on the height axis. The scarp is rock for the plateaus; the basin is grass over sand.
THEMES = {
    "basin": theme(banded("height", [
        (16, layered(patch(3, 5, solid(2), solid(2), solid(3, 1)), solid(3))),    # the basin floor: turf over dirt
        (8, layered(patch(4, 4, solid(3, 1), solid(13), solid(12, 1)), solid(12, 1))),   # the lower slopes: gravel and sand
        (12, layered(patch(5, 6, solid(179), solid(24), solid(12, 1)), solid(24))),      # red sandstone bands
        (40, layered(patch(6, 5, solid(1), solid(1, 5), solid(4)), solid(1)))]),         # rock above
        solid(179), solid(1)),
    "scarp": theme(banded("height", [
        (26, layered(patch(7, 5, solid(172), solid(159, 1), solid(179)), solid(172))),
        (14, layered(patch(8, 6, solid(179), solid(1, 5), solid(172)), solid(172))),
        (40, layered(patch(9, 7, solid(1), solid(1, 6), solid(98, 0)), solid(1)))]),
        solid(172), solid(1)),
}


def rock_stroke(sid, seed, points, radius, style):
    return {"id": sid, "kind": "stroke", "seed": seed, "radius": radius, "style": style, "coverage": 1.0,
            "claimsGround": False, "pave": patch(seed, 3, solid(13), solid(3, 1), solid(1, 5)), "points": points}


# ---- ground ---------------------------------------------------------------------------------------------
land = rect("crag", -W, -L, W, L, FIELD)
chasm = dict(id="chasm", type="rectangle", operation="subtract", min_x=-W, min_z=-6, max_x=12, max_z=6)
plateau = rect("plateau", -W, -L, W, -42, PLATEAU, theme="scarp")
cliff = {"id": "cliff", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 1.5, "floor": 0,
         "vertices": [[-30, -40], [-12, -39], [8, -40], [30, -40]], "anchor_heights": [PLATEAU] * 4,
         "stroke_seed": 5, "theme": "scarp",
         "sides": {"right": {"setback": [3, 5], "rise": [-22, -20], "dramatic": True}}}
ramp = {"id": "ramp", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 2.5, "floor": 0,
        "vertices": [[28, -47], [28, -39], [16, -36], [8, -33], [4, -28]],
        "anchor_heights": [PLATEAU, PLATEAU - 3, FIELD + 11, FIELD + 3, FIELD], "stroke_seed": 9}
# four standing places beside the sunken halls: two a side, each a flat raised well over the basin
ledges = [rect("ledge-a", -30, -33, -22, -27, FIELD + 12, relief_scope="hold"),
          rect("ledge-b", 8, -21, 16, -15, FIELD + 10, relief_scope="hold")]
hall_stair = {"id": "hall-stair", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 3, "floor": 0,
              "vertices": [[0.5, -47], [0.5, -38]], "anchor_heights": [HALL, PLATEAU], "stroke_seed": 3}

ground_shapes = [land, chasm]
team_shapes = [plateau, cliff, ramp, hall_stair] + ledges

# a second layer over part of the ground: the bridge, one course thick, landing four blocks on each bank
bridge = rect("bridge-deck", -10, -10, -6, 10, 1, floor=FIELD)

# an underground room: the spawn hall stands at its own height, sunk below the plateau round it
ROOMS = {"spawn-red": {"floor": 0, "height": HALL, "height_authored": True, "relief_scope": "hold"},
         "spawn-blue": {"floor": 0, "height": HALL, "height_authored": True, "relief_scope": "hold"}}

MODIFIERS = [
    {"id": "back-ridge", "op": "ridge", "rise": 12, "wander": 2,
     "mask": {"areas": [{"kind": "line", "points": [[-28, -56], [-4, -52], [24, -56]], "width": 8}], "mirror": True}},
    {"id": "terraces", "op": "profile", "floor": FIELD,
     "steps": [{"start": 4, "end": 6, "rise": 3}, {"start": 7, "end": 9, "rise": 6}],
     "mask": {"areas": [{"kind": "line", "points": [[-28, -22], [-18, -21], [-4, -20]], "width": 20}], "mirror": True,
              "leaves": ["bridge-deck"]}},
    {"id": "needle", "op": "spire", "top": 58, "taper": 1.0, "jag": 0.15,
     "mask": {"areas": [{"kind": "ellipse", "at": [-24, -10], "rx": 5, "rz": 5}], "mirror": True}},
    {"id": "well-shaft", "op": "shaft", "floor": 3, "ladder": True,
     "mask": {"areas": [{"kind": "ellipse", "at": [-26, -50], "rx": 2.5, "rz": 2.5}], "mirror": True}},
    {"id": "well-chamber", "op": "chamber", "floor": 2, "height": 9, "cover": 3,
     "mask": {"areas": [{"kind": "ellipse", "at": [-26, -50], "rx": 8, "rz": 8}], "mirror": True}},
]

# ---- dressing (one half; the studio fans it across mirror_z) -----------------------------------------------
WATCH = [(x, y, z, 98, 0) for y in range(0, 3) for x in (0, 1, 2) for z in (0, 1, 2) if not (x == 1 and z == 1)]
WATCH += [(x, 3, z, 44, 5) for x in (0, 1, 2) for z in (0, 1, 2)]
WATCH += [(1, y, 1, 98, 1) for y in range(0, 3)] + [(1, 4, 1, 50, 5)]
WATCH = list({(x, y, z): (x, y, z, block, data) for x, y, z, block, data in WATCH}.values())
DRESSING = {
    "styles": {
        "oak-9": {"kind": "tree", "species": "oak", "height": 9},
        "spruce-13": {"kind": "tree", "species": "spruce", "height": 13},
        "angular-5": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 5, "rock": patch(11, 3, solid(179), solid(24), solid(172))},
        "watch-post": {"kind": "recipe", "label": "object", "parts": [{"name": "body", "blocks": [list(b) for b in WATCH]}], "builder": "Sonnet 5.5"},
    },
    "props": [
        rock_stroke("scree-lane", 21, [[2, -34], [4, -30], [0, -26], [6, -22]], 2, "rough"),
        rock_stroke("scree-rim", 22, [[-28, -26], [-22, -24], [-14, -22]], 2, "rough"),
        {"id": "oak-1", "kind": "tree", "seed": 31, "x": -20, "z": -8, "style": "oak-9"},
        {"id": "oak-2", "kind": "tree", "seed": 32, "x": -24, "z": -18, "style": "oak-9"},
        {"id": "spruce-1", "kind": "tree", "seed": 33, "x": -12, "z": -10, "style": "spruce-13"},
        {"id": "spruce-2", "kind": "tree", "seed": 34, "x": 28, "z": -14, "style": "spruce-13"},
        {"id": "rock-1", "kind": "boulder", "seed": 41, "x": 8, "z": -18, "style": "angular-5"},
        {"id": "rock-2", "kind": "boulder", "seed": 42, "x": 20, "z": -8, "style": "angular-5"},
        {"id": "watch-1", "kind": "recipe", "seed": 51, "x": -3, "z": -12, "style": "watch-post"},
        {"id": "chest-1", "kind": "chest", "seed": 61, "x": -24, "z": -45, "turn": 180,
         "items": [{"item": "apple", "count": 6}, {"item": "bread", "count": 4}]},
        {"id": "chest-2", "kind": "chest", "seed": 62, "x": -22, "z": -48, "turn": 90,
         "items": [{"item": "arrow", "count": 16}]},
    ],
}


def spawn(team, z, yaw, image):
    z0 = int(z - 8)
    return {"id": f"spawn-{team}", "layer": None, "stamp": {"kind": "spawn", "unit": "spawn-1", "image": image},
            "reflected": image == 1, "team": team, "point": {"x": 0.5, "y": HALL, "z": z}, "yaw": yaw,
            "protection": [{"points": [[-10, z0], [10, z0], [10, z0 + 16], [-10, z0 + 16]]}], "doors": [], "house": None, "iron": []}


# approach walls: bedrock across each basin's mouth, one a team, three high over the ground
WALLS = [{"points": [[14, -27], [22, -27]], "topY": FIELD + 3}, {"points": [[14, 27], [22, 27]], "topY": FIELD + 3}]

layout = {
    "setup": {"bbox": {"min_x": -W - 6, "max_x": W + 6, "min_z": -L - 6, "max_z": L + 6}},
    "layers": [
        {"id": "ground", "name": "Ground", "base_y": 0,
         "layout": {"shapes": ground_shapes + team_shapes,
                    "groups": [{"id": "crag", "name": "Crag", "mirrors": False, "shapeIds": [s["id"] for s in ground_shapes]},
                               {"id": "team", "name": "Team half", "mirrors": True, "shapeIds": [s["id"] for s in team_shapes]}]}},
        {"id": "bridge", "name": "Bridge", "base_y": 0,
         "layout": {"shapes": [bridge], "groups": [{"id": "plank", "name": "Plank bridge", "mirrors": False, "shapeIds": ["bridge-deck"]}]}},
    ],
    "themes": THEMES, "mapTheme": "basin", "paint": cave_rules(), "modifiers": MODIFIERS, "rooms": ROOMS,
    "roomStyles": {"spawn": {"library": "stone-timber-minehead"}},
    "dressing": DRESSING,
}

intent = {
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 36,
    "spawns": [spawn("red", -55.5, 0, 0), spawn("blue", 55.5, 180, 1)],
    "observer": {"point": {"x": 0, "y": 70, "z": 0}, "yaw": 0},
    "build": {"maxHeight": None, "areas": [{"points": [[-32, -6], [12, -6], [12, 6], [-32, 6]]}], "holes": []},
    "flags": [
        {"name": "Red flag", "team": "red", "posts": [{"at": {"x": -12.5, "y": FIELD, "z": -24.5}}]},
        {"name": "Blue flag", "team": "blue", "posts": [{"at": {"x": -12.5, "y": FIELD, "z": 24.5}}]},
    ],
    "structures": {"walls": [{**w, "stamp": {"kind": "wall", "unit": "wall-1", "image": i}} for i, w in enumerate(WALLS)]},
    "gamemodes": ["ctf"],
    "symmetry": {"mode": "mirror_z", "centerX": 0, "centerZ": 0},
    "meta": {"name": NAME, "created": "2026-12-18", "authors": [{"name": "Sonnet 5.5"}], "contributors": []},
    "islandTeams": {},
}

if __name__ == "__main__":
    for suffix, doc in (("layout", layout), ("intent", intent)):
        with open(os.path.join(HERE, f"{SLUG}.{suffix}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)
