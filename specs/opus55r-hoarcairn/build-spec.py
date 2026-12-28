#!/usr/bin/env python3
"""opus55r-hoarcairn: Hoarcairn, a capture-the-flag snow fell under a mirror across x = 0.

Identity: two snowbound fells face each other over a frozen tarn island. Each team's spawn chalet stands on a
high terrace behind a broken cliff, a road winds down a gap in the cliff to the fell where the flag stands on its
knoll, and an old adit runs inside the cliff from the fell back up to the terrace, the way a flag thief climbs
home unseen. A carved waystone on a spur above the terrace watches over the strait.

Drawn half: x < 0, red, looking east. Feature draw seed 1219, map 1 of 3.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55r-hoarcairn "Hoarcairn" --override
"""
import json
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402
from snow_rules import snow_rules  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
SLUG, NAME = "opus55r-hoarcairn", "Hoarcairn"

FELL, TERRACE, SPUR, TARN = 22, 38, 47, 16    # standing heights: the fell, the spawn terrace, the waystone spur, the island
SPAWN = (-84, 0)
FLAG = (-55, -22)
SPUR_AT = (-84, 36)


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


def banded(axis, bands, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"ending": ending, "bands": [
        {"material": m, "thickness": t} for m, t in bands]}}


STONE, ANDESITE, COBBLE, GRAVEL = solid(1), solid(1, 5), solid(4), solid(13)
GRASS, DIRT, COARSE = solid(2), solid(3), solid(3, 1)
SNOW_BLOCK, PACKED_ICE = solid(80), solid(174)
ROCK = cell(11, 2, STONE, STONE, ANDESITE, COBBLE)              # stone and andesite, cobble a quarter
SOIL = banded("depth", [(GRASS, 1), (DIRT, 2)])
SCREE = cell(12, 2, GRAVEL, ANDESITE, STONE)
ROCKFACE = banded("depth", [(ROCK, 3)])

# the fell: turf on the flat under the snow, scree on the shoulder, rock on the face; the coast's first
# blocks inward are rock where the snow blew off the edge
FELL_SLOPE = banded("slope", [(SOIL, 30), (banded("depth", [(SCREE, 1), (ROCK, 2)]), 14), (ROCKFACE, 46)])
FELL_THEME = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": ROCK, "fill": cell(13, 3, STONE, STONE, ANDESITE),
    "rim": {"enabled": False, "depth": 1, "material": STONE},
    "surface": {"enabled": True, "depth": 3, "material": banded("inward", [(ROCKFACE, 2), (FELL_SLOPE, 200)])},
}
# the tarn island: a shingle shore and packed snow over ice in its middle
TARN_THEME = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": ROCK, "fill": cell(14, 3, STONE, STONE, ANDESITE),
    "rim": {"enabled": False, "depth": 1, "material": STONE},
    "surface": {"enabled": True, "depth": 3, "material": banded("inward", [
        (banded("depth", [(SCREE, 1), (ROCK, 2)]), 3),
        (banded("depth", [(noise(15, 2, PACKED_ICE, SNOW_BLOCK, SNOW_BLOCK), 1), (SNOW_BLOCK, 2)]), 200)])},
}


# ── the ground ─────────────────────────────────────────────────────────────────────────────────
def ring(points, seed, wobble):
    rng = random.Random(seed)
    return [[round(x + rng.uniform(-wobble, wobble), 1), round(z + rng.uniform(-wobble, wobble), 1)] for x, z in points]


def fell():
    """The red fell, coast on the east toward the strait, its back on the west edge."""
    pts = [(-30, -40), (-27, -24), (-29, -8), (-26, 6), (-28, 22), (-31, 38), (-40, 50), (-58, 55), (-76, 54),
           (-94, 50), (-101, 36), (-103, 16), (-102, -4), (-103, -24), (-98, -42), (-84, -52), (-64, -54), (-46, -50)]
    return {"id": "fell", "type": "lasso", "operation": "add", "floor": 0, "height": FELL,
            "vertices": ring(pts, 1, 1.5)}


def terrace():
    """The high terrace the spawn chalet stands on, from the back edge to the cliff's top."""
    pts = [(-70, -44), (-68, -24), (-71, -10), (-69, 10), (-70, 26), (-72, 44), (-86, 52), (-102, 46), (-106, 20),
           (-106, -6), (-106, -28), (-99, -46), (-82, -51)]
    return {"id": "terrace", "type": "lasso", "operation": "add", "floor": 0, "height": TERRACE,
            "vertices": ring(pts, 2, 1.0)}


def spur():
    """The waystone spur: a crag above the terrace's south corner, the board's high point."""
    cx, cz = SPUR_AT
    pts = [(cx + 7 * math.cos(a), cz + 6 * math.sin(a)) for a in [k * math.tau / 9 for k in range(9)]]
    return {"id": "spur", "type": "lasso", "operation": "add", "floor": 0, "height": SPUR, "height_mode": "level",
            "relief_scope": "hold", "vertices": ring(pts, 3, 0.6)}


def knoll():
    """The flag's knoll: a level shelf two blocks over the fell."""
    fx, fz = FLAG
    pts = [(fx + 7 * math.cos(a), fz + 6 * math.sin(a)) for a in [k * math.tau / 10 for k in range(10)]]
    return {"id": "knoll", "type": "lasso", "operation": "add", "floor": 0, "height": FELL + 2, "height_mode": "level",
            "relief_scope": "hold", "vertices": ring(pts, 4, 0.5)}


def spur_stair():
    """The stair from the terrace up onto the spur, stated as a road standing level."""
    return {"id": "spur-stair", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 1.5,
            "floor": 0, "vertices": [[-94, 18], [-95, 24], [-92, 29], [-88, 31]],
            "anchor_heights": [TERRACE, TERRACE + 3, TERRACE + 6, SPUR], "stroke_seed": 21}


def road():
    """The road from the chalet door down the gap in the cliff to the fell, switching back once, its sides graded
    into a notch so the gap reads as a way cut down the cliff."""
    return {"id": "road", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 2,
            "floor": 0, "vertices": [[-77, 0], [-71, -3], [-66, -8], [-62, -3], [-60, 4], [-55, 5], [-50, 3]],
            "anchor_heights": [TERRACE + 1, TERRACE - 2, TERRACE - 5, FELL + 8, FELL + 4, FELL + 2, FELL],
            "stroke_seed": 22,
            "sides": {"left": {"setback": [4, 6], "rise": [0, 1]}, "right": {"setback": [4, 6], "rise": [0, 1]}}}


def cliff(cid, vertices, seed):
    """A stretch of the broken cliff: its foot on the fell, its face rising west to the terrace's rim."""
    return {"id": cid, "type": "polyline", "operation": "add", "radius": 0, "floor": 0, "stroke_seed": seed,
            "vertices": vertices,
            "sides": {"right": {"setback": [3, 6], "rise": [13, 16], "dramatic": True, "shelf": True}}}


def tarn_island():
    """The middle island, across the axis: a ring of shingle round a hollow the tarn lies in."""
    pts = [(-13, -30), (-15, -16), (-12, 0), (-15, 16), (-12, 30), (0, 34), (12, 30), (15, 16), (12, 0), (15, -16),
           (13, -30), (0, -34)]
    half = ring(pts[:6], 5, 1.2)
    full = []
    for x, z in pts:
        full.append([x, z])
    # keep the island its own mirror image: west points wobbled, east points their images
    west = {(-13, -30): half[0], (-15, -16): half[1], (-12, 0): half[2], (-15, 16): half[3], (-12, 30): half[4]}
    out = []
    for x, z in pts:
        if (x, z) in west:
            out.append(west[(x, z)])
        elif x > 0 and (-x, z) in west:
            wx, wz = west[(-x, z)]
            out.append([round(-wx, 1), wz])
        else:
            out.append([x, z])
    return {"id": "tarn-isle", "type": "lasso", "operation": "add", "floor": 0, "height": TARN, "theme": "tarn",
            "vertices": out}


def tarn_hollow():
    """The tarn's hollow, three blocks under the island's top, filled by the basin."""
    pts = [(-8, -14), (-9, 0), (-8, 14), (0, 17), (8, 14), (9, 0), (8, -14), (0, -17)]
    return {"id": "tarn-hollow", "type": "lasso", "operation": "add", "override": True, "floor": 0,
            "height": TARN - 3, "height_mode": "level", "theme": "tarn", "vertices": [list(p) for p in pts]}


def own_pine(pid, x, z, base):
    """A frost pine of the board's own: a spruce log trunk and three tiers of spruce leaves, narrowing upward."""
    trunk = {"id": f"{pid}-trunk", "type": "cylinder", "operation": "add", "center_x": x + 0.5, "center_z": z + 0.5, "radius": 0.8,
             "floor": 0, "height": 10, "material": solid(17, 1)}
    tiers = []
    for k, (radius, floor, height) in enumerate([(3.4, 3, 2), (2.6, 5, 2), (1.8, 7, 2), (0.9, 9, 2)]):
        tiers.append({"id": f"{pid}-tier{k}", "type": "cylinder", "operation": "add", "center_x": x + 0.5, "center_z": z + 0.5,
                      "radius": radius, "floor": floor, "height": height, "material": solid(18, 1)})
    return [{"id": f"{pid}-trunk", "name": "Pine trunk", "base_y": base, "thing": pid,
             "layout": {"shapes": [trunk], "groups": [{"id": f"{pid}-t", "name": "Trunk", "mirrors": True,
                                                       "shapeIds": [trunk["id"]]}]}},
            {"id": f"{pid}-crown", "name": "Pine crown", "base_y": base, "thing": pid,
             "layout": {"shapes": tiers, "groups": [{"id": f"{pid}-c", "name": "Crown", "mirrors": True,
                                                     "shapeIds": [t["id"] for t in tiers]}]}}]


def bridge():
    """The causeway across the tarn, the meeting point of the board: a stone-brick dam the water stands either side
    of; on the axis, so it is drawn whole."""
    return {"id": "tarn-causeway", "type": "rectangle", "operation": "add", "override": True, "min_x": -10,
            "min_z": -2, "max_x": 9, "max_z": 1, "floor": 0, "height": TARN, "height_mode": "level",
            "material": cell(16, 2, solid(98), solid(98), solid(1, 6), solid(1, 5))}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def modifiers():
    return [
        # the fell's broad roll, so its turf rises and falls between the coast and the cliff
        {"id": "roll", "op": "noise", "seed": 30, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 24, "octaves": 2, "rise": 3}, {"cell": 7, "octaves": 1, "rise": 0.7}]},
        # the fell's flanks north and south of the knoll, scored by meltwater gullies
        {"id": "north-gullies", "op": "gullies", "count": 5, "depth": 3, "wander": 0.8, "sharpness": 2.5, "seed": 31,
         "mask": mask(ellipse((-46, 38), 16, 12, 20))},
        {"id": "south-gullies", "op": "gullies", "count": 4, "depth": 2, "wander": 0.7, "sharpness": 2.5, "seed": 32,
         "mask": mask(ellipse((-42, -40), 13, 10, -15))},
        # the adit: from the cliff's foot north of the road, level into the rock under the terrace
        {"id": "adit", "op": "tunnel", "cover": 3, "mouth": 0, "sag": 0, "wander": 0.25, "weave": 1.5,
         "undulation": 1, "brush": "tube",
         "mask": mask({"kind": "line", "points": [[-61, 30, FELL], [-70, 31, FELL], [-80, 29, FELL]], "width": 5})},
        # the adit's hall under the terrace, and the ladder shaft from it up to the terrace beside the pines
        {"id": "adit-hall", "op": "chamber", "floor": FELL, "height": 7, "cover": 5, "jag": 0.2,
         "mask": mask(ellipse((-84, 29), 6, 5))},
        {"id": "adit-shaft", "op": "shaft", "floor": FELL, "ladder": True,
         "mask": mask(ellipse((-87, 29), 1.6, 1.6))},
    ]


# ── what stands on it ──────────────────────────────────────────────────────────────────────────
def waystone():
    """A carved waystone, 13 high: a stepped plinth, a tapering shaft banded in chiselled stone, a capstone."""
    body = {}
    def put(x, y, z, block, data=0):
        body[(x, y, z)] = (block, data)
    for x in range(-2, 3):
        for z in range(-2, 3):
            put(x, 0, z, 98)                                   # plinth, stone bricks
    for x in range(-1, 2):
        for z in range(-1, 2):
            put(x, 1, z, 98, 0 if (x, z) != (0, 0) else 3)
            for y in range(2, 8):
                put(x, y, z, 1, 6 if y in (4, 7) else 0)       # shaft, polished andesite bands at 4 and 7
    for y in range(8, 12):
        put(0, y, 0, 98, 3 if y == 9 else 0)                    # the needle, a chiselled band in it
    put(0, 12, 0, 44, 5)                                        # capstone, a stone brick slab
    for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        put(x, 1, z, 109, 0)                                    # stair corners on the plinth
    return [[x, y, z, b, d] for (x, y, z), (b, d) in sorted(body.items())]


def stroke(sid, points, radius, style, pave, claims=False, wander=0):
    return {"id": sid, "kind": "stroke", "seed": sum(map(ord, sid)) % 983, "points": [list(p) for p in points],
            "radius": radius, "style": style, "claimsGround": claims, "pave": pave, "wander": wander,
            "wanderLength": 14, "ends": "round"}


PATH = cell(41, 3, GRAVEL, ANDESITE, COBBLE)


def dressing():
    outcrop = {"kind": "boulder", "form": "outcrop", "size": 5, "width": 1, "height": 1,
               "rock": cell(42, 2, STONE, ANDESITE, ANDESITE, COBBLE)}
    styles = {"outcrop": outcrop, "waystone": {"kind": "recipe", "label": "object", "parts": [{"name": "body", "blocks": waystone()}], "builder": "Opus 5.5"}}
    props = [
        # the paths: from the road's foot to the knoll, and on to the coast where the strait is bridged
        stroke("to-knoll", [(-50, 2), (-52, -8), (-54, -16)], 1.5, "solid", PATH, claims=True, wander=2),
        stroke("to-coast", [(-50, 2), (-42, 4), (-34, 2)], 1.5, "solid", PATH, claims=True, wander=2),
        stroke("to-adit", [(-50, 2), (-54, 14), (-57, 28)], 1.5, "solid", PATH, claims=True, wander=2),
        # scree tongues tapering out from the cliff's foot
        stroke("scree-north", [(-64, 16), (-58, 18), (-53, 21)], 3, "tapered", SCREE),
        stroke("scree-south", [(-64, -34), (-59, -37), (-53, -36)], 3, "tapered", SCREE),
        stroke("scree-spur", [(-76, 42), (-70, 46), (-64, 47)], 2.5, "tapered", SCREE),
        {"id": "waystone", "kind": "recipe", "seed": 51, "x": SPUR_AT[0], "z": SPUR_AT[1], "turn": 0,
         "style": "waystone"},
        {"id": "outcrop-2", "kind": "boulder", "seed": 62, "x": -44, "z": 26, "turn": 90, "style": "outcrop"},
        {"id": "outcrop-3", "kind": "boulder", "seed": 63, "x": -88, "z": -36, "turn": 270, "style": "outcrop"},
        # the tarn: a basin filling the island's hollow to a block under its rim
        {"id": "tarn", "kind": "fluid", "seed": 71, "shape": "basin", "fluid": "water", "level": TARN - 1, "bank": SCREE,
         "points": [[-9, -15], [-10, 0], [-9, 15], [0, 18], [9, 15], [10, 0], [9, -15], [0, -18]]},
        {"id": "cloud-1", "kind": "cloud", "seed": 81, "x": -44, "z": -58, "form": "heap", "size": 10,
         "height": {"at": 84}},
        {"id": "cloud-2", "kind": "cloud", "seed": 82, "x": -70, "z": 58, "form": "bank", "size": 9,
         "height": {"at": 90}},
    ]
    return {"styles": styles, "props": props}


def library_style(name):
    """A room style as the stamper reads it, from the studio's library."""
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"])


def layout():
    team = [terrace(), spur(), knoll(), spur_stair(), road(),
            cliff("cliff-north", [[-66, 48], [-64, 34], [-67, 20], [-66, 8]], 23),
            cliff("cliff-south", [[-66, -6], [-64, -18], [-66, -32], [-64, -46]], 24)]
    ground = [fell()] + team
    layers = [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
        "shapes": ground + [tarn_island(), tarn_hollow(), bridge()],
        "groups": [{"id": "red-side", "name": "Red fell", "mirrors": True, "shapeIds": [s["id"] for s in ground]},
                   {"id": "middle", "name": "Tarn island", "mirrors": False, "shapeIds": ["tarn-isle", "tarn-hollow", "tarn-causeway"]}]}}]
    layers += own_pine("pine-a", -92, -14, TERRACE) + own_pine("pine-b", -96, 8, TERRACE)
    return {
        "setup": {"bbox": {"min_x": -110, "max_x": 110, "min_z": -66, "max_z": 66}},
        "layers": layers,
        "things": [{"id": "pine-a", "kind": "tree", "name": "Frost pine"}, {"id": "pine-b", "kind": "tree", "name": "Frost pine"}],
        "themes": {"fell": FELL_THEME, "tarn": TARN_THEME}, "mapTheme": "fell", "paint": cave_rules() + snow_rules(1, above=27)[-1:],
        "modifiers": modifiers(),
        "rooms": {"spawn-red": {"floor": 0, "height": TERRACE + 1, "height_authored": True, "relief_scope": "hold"},
                  "spawn-blue": {"floor": 0, "height": TERRACE + 1, "height_authored": True, "relief_scope": "hold"}},
        "roomStyles": {"spawn": library_style("spruce-mountain-chalet"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 3},
    }


def spawn(team, image):
    """A spawn on the terrace: the chalet a wing inside its protection, the iron cube in the yard beside it."""
    sx, sz = SPAWN
    def mx(x):
        return x if image == 0 else -x - 1
    def box(x0, x1):
        a, b = mx(x0), mx(x1)
        return min(a, b), max(a, b)
    px0, px1 = box(sx - 8, sx + 8)
    hx0, hx1 = box(sx - 5, sx + 4)
    return {"id": f"spawn-{team}", "layer": None, "stamp": {"kind": "spawn", "unit": "spawn-1", "image": image},
            "reflected": image == 1, "team": team,
            "point": {"x": (sx + 0.5) if image == 0 else -(sx + 0.5), "y": TERRACE + 1, "z": sz + 0.5},
            "yaw": -90 if image == 0 else 90,
            "protection": [{"points": [[px0, sz - 10], [px1, sz - 10], [px1, sz + 10], [px0, sz + 10]]}],
            "doors": [{"edge": "east" if image == 0 else "west"}],
            "house": {"wings": [{"corners": [[hx0, sz - 5], [hx1, sz + 5]]}]},
            "iron": [{"x": mx(sx - 3), "y": TERRACE + 1, "z": sz - 8}]}


def intent():
    fx, fz = FLAG
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 56, "spawns": [spawn("red", 0), spawn("blue", 1)],
        "observer": {"point": {"x": 0, "y": 64, "z": 0}, "yaw": 90},
        "build": {"maxHeight": 64, "mode": "void", "materials": [], "holes": [],
                  "areas": [{"id": "build-1", "points": [[-32, -40], [32, -40], [32, 40], [-32, 40]]}]},
        "flags": [{"name": "Red Flag", "team": "red", "posts": [{"at": {"x": fx + 0.5, "y": FELL + 2, "z": fz + 0.5},
                                                                 "yaw": 90}]}],
        "gamemodes": ["ctf"],
        "symmetry": {"mode": "mirror_x", "centerX": 0, "centerZ": 0},
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "islandTeams": {},
    }


if __name__ == "__main__":
    for suffix, doc in (("layout", layout()), ("intent", intent())):
        with open(os.path.join(HERE, f"{SLUG}.{suffix}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)
