#!/usr/bin/env python3
"""opus55r-saltreach: Saltreach, a wool, core and monument desert archipelago under a half turn.

Identity: two sandstone home islands face each other down a long strait. Each holds a terracotta hamlet round a
sunk market square, a spawn yard with no house, and a wool room in its back corner behind an approach wall; two
necks run forward to a core sunk in its court and a monument on its own sandstone shelf. Between the teams a dune
hill rises from the middle island with a crater at its crown, and a tunnel runs through the hill under the crater
from one shore to the other; ruined arches and a broken spire stand on the two side islets.

Drawn half: z < 0, red, looking south. Feature draw seed 1219, map 2 of 3.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55r-saltreach "Saltreach" --override
"""
import json
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55r-saltreach", "Saltreach"

HOME, ISLE, CENTRE = 14, 12, 12      # standing heights of the home islands, the islets and the middle island's rim
SPAWN = (0, -78)
CORE = (-22, -37)
MONUMENT = (25, -39)
WOOL = (40, -91)                     # the wool room's middle, in the home island's back east corner
MARKET = (-23, -76)
WEST_ISLE = (-46, 2)


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


def banded(axis, bands, ending="hold", **more):
    return {"kind": "banded", "axis": axis, **more, "stack": {"ending": ending, "bands": [
        {"material": m, "thickness": t} for m, t in bands]}}


SAND, SANDSTONE, SMOOTH, CHISELED = solid(12), solid(24), solid(24, 2), solid(24, 1)
ORANGE_CLAY, CLAY = solid(159, 1), solid(172)
# the dune ground: sand with small patches of sandstone at the ends of the field
DUNE = noise(21, 2, SANDSTONE, SAND, SAND, SAND)
# the strata every cut face shows: sandstone beds with a thin orange line, following the ground
STRATA = banded("height", [(SANDSTONE, 3), (SMOOTH, 2), (SANDSTONE, 2), (ORANGE_CLAY, 1), (SANDSTONE, 2), (CHISELED, 1),
                           (SMOOTH, 2), (CLAY, 1)], ending="cycle", follow=100, reach=14)
DESERT = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": STRATA, "fill": STRATA,
    "rim": {"enabled": False, "depth": 1, "material": SANDSTONE},
    "surface": {"enabled": True, "depth": 3, "material": banded("slope", [
        (banded("depth", [(DUNE, 1), (SAND, 1), (SANDSTONE, 1)]), 28),
        (banded("depth", [(cell(22, 2, SANDSTONE, SMOOTH, SAND), 1), (SANDSTONE, 2)]), 14),
        (STRATA, 48)])},
}
SOIL = banded("depth", [(cell(24, 2, solid(2), solid(2), solid(3, 1)), 1), (solid(3), 2)])
TREE_SITES = [(-21, -68, HOME), (-38, -57, HOME), (12, -90, HOME), (-49, 5, ISLE)]
SQUARE = cell(23, 3, solid(24, 2), solid(1, 4), solid(1, 3), solid(24, 2))   # the market's paving: smooth sandstone, polished granite


# ── the ground ─────────────────────────────────────────────────────────────────────────────────
def poly(pid, ring, height, kind="polygon", **more):
    return {"id": pid, "type": kind, "operation": "add", "floor": 0, "height": height,
            "vertices": [[round(x, 1), round(z, 1)] for x, z in ring], **more}


def blob(cx, cz, rx, rz, seed, count=11, wobble=0.18):
    rng = random.Random(seed)
    out = []
    for k in range(count):
        a = k * math.tau / count
        f = 1 + rng.uniform(-wobble, wobble)
        out.append((cx + rx * f * math.cos(a), cz + rz * f * math.sin(a)))
    return out


def rect(rid, x0, z0, x1, z1, height, **more):
    return {"id": rid, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
            "floor": 0, "height": height, **more}


def team_ground():
    home = poly("home", [(-36, -50), (36, -50), (44, -58), (44, -95), (-36, -95), (-44, -87), (-44, -58)],
                HOME)
    core_neck = rect("core-neck", -26, -51, -18, -44, HOME)
    core_isle = poly("core-isle", blob(CORE[0], CORE[1], 11, 9, 31), HOME, kind="lasso")
    mon_neck = rect("monument-neck", 20, -51, 28, -42, HOME)
    mon_shelf = poly("monument-shelf", [(MONUMENT[0] + 9 * math.cos(k * math.tau / 8 + math.pi / 8),
                                         MONUMENT[1] + 9 * math.sin(k * math.tau / 8 + math.pi / 8)) for k in range(8)],
                     HOME + 1, height_mode="level", relief_scope="hold")
    # the two sunk places: the market square in the hamlet, the court the core stands in
    market = rect("market", MARKET[0] - 5, MARKET[1] - 4, MARKET[0] + 5, MARKET[1] + 4, HOME - 2,
                  height_mode="level", relief_scope="hold", override=True, material=SQUARE)
    court = poly("core-court", blob(CORE[0], CORE[1], 5.5, 5, 32, count=9, wobble=0.08), HOME - 3, kind="lasso",
                 height_mode="level", relief_scope="hold", override=True)
    soil = [poly(f"soil-{k}", blob(x, z, 3.2, 3.2, 90 + k, count=8, wobble=0.15), h, kind="lasso",
                 override=True, height_mode="level", relief_scope="hold", material=SOIL)
            for k, (x, z, h) in enumerate(TREE_SITES)]
    west = poly("west-isle", blob(WEST_ISLE[0], WEST_ISLE[1], 9, 11, 33), ISLE, kind="lasso")
    return [home, core_neck, core_isle, mon_neck, mon_shelf, market, court, west] + soil


def centre_island():
    """The middle island: a dune hill meshed over a ring, its rim at the shore and its crown stated by points."""
    ring = blob(0, 0, 21, 16, 41, count=14, wobble=0.12)
    ring = ring[:7] + [(-x, -z) for x, z in ring[:7]]                       # its own image under the half turn
    half = [(-12, -5, 21), (-7, 5, 23), (6, -6, 24), (13, 3, 20), (-16, 6, 17), (15, -8, 16), (0, -11, 19), (-3, 10, 20), (-9, 0, 23)]
    points = []
    for x, z, h in half:
        points.append([x, z, h])
        points.append([-x, -z, h])
    for k in range(16):                                                     # the shore, just past the outline
        a = k * math.tau / 16
        points.append([round(24 * math.cos(a), 1), round(19 * math.sin(a), 1), CENTRE])
    return poly("dune", ring, 1, kind="polygon", points=points)


def ruins():
    """The west islet's ruins, every block stated at its own height so a lintel sits on the pillars' tops."""
    x, z = WEST_ISLE
    def box(bid, x0, z0, x1, z1, floor, height, material):
        return {"id": bid, "type": "box", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
                "floor": floor, "height": height, "material": material}
    worn = cell(51, 2, SANDSTONE, SMOOTH, CHISELED, SANDSTONE)
    sunk = ISLE - 3
    shapes = [
        # the arch: two pillars sunk three into the islet, the lintel laid on their tops
        box("arch-west", x - 5, z - 1, x - 3, z + 1, sunk, 11, worn),
        box("arch-east", x + 2, z - 1, x + 4, z + 1, sunk, 11, worn),
        box("arch-lintel", x - 5, z - 1, x + 4, z + 1, sunk + 11, 2, worn),
        # a fallen wall's stump, and the broken spire
        box("wall-stump", x - 4, z + 6, x + 3, z + 7, sunk, 6, worn),
        {"id": "spire", "type": "cylinder", "operation": "add", "center_x": x + 0.5, "center_z": z - 7.5, "radius": 1.8,
         "floor": sunk, "height": 15, "material": worn},
    ]
    return {"id": "ruins", "name": "Ruins", "base_y": 0, "thing": "ruins",
            "layout": {"shapes": shapes, "groups": [{"id": "ruins-g", "name": "Ruins", "mirrors": True,
                                                    "shapeIds": [s["id"] for s in shapes]}]}}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def modifiers():
    return [
        # the crater at the dune hill's crown
        {"id": "crown-crater", "op": "crater", "floor": 16, "slope": 0.8, "flat": 2, "melt": 2,
         "mask": mask(ellipse((0, 0), 7, 6), mirror=False)},
        # the tunnel through the hill under the crater, shore to shore, drawn whole on the centre line
        {"id": "dune-tunnel", "op": "tunnel", "cover": 3, "mouth": 0, "sag": 0, "brush": "tube", "weave": 1,
         "mask": mask({"kind": "line", "points": [[-22, 0, CENTRE], [0, 0, CENTRE], [21, -1, CENTRE]], "width": 5},
                      mirror=False)},
    ]


# ── what stands on it ──────────────────────────────────────────────────────────────────────────
def house(sid, x0, z0, x1, z1, front, storeys=None):
    style = {"kind": "house", "shell": {"library": "brick-roofed-terracotta-and-oak-house"}}
    return {"id": sid, "kind": "house", "seed": sum(map(ord, sid)) % 997, "wings": [{"corners": [[x0, z0], [x1, z1]]}],
            "front": front, "style": "hamlet"}


def library_style(name):
    """A room style as the stamper reads it, from the studio's library."""
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"])


def dressing():
    import showcase
    trees = showcase.trees()
    styles = {
        "hamlet": {"kind": "house", "shell": library_style("brick-roofed-terracotta-and-oak-house")},
        "acacia": trees["acacia-3"]["style"], "olive": trees["small-olive-2"]["style"],
        "cairn": {"kind": "boulder", "form": "cairn", "size": 1.6, "width": 1, "height": 1,
                  "rock": cell(71, 2, solid(1), solid(1, 5), solid(4))},
    }
    mx, mz = MARKET
    props = [
        # the hamlet round its sunk square: three houses of one style, one of them taller
        {"id": "house-west", "kind": "house", "seed": 11, "wings": [{"corners": [[-34, -85], [-28, -79]]}],
         "front": "east", "style": "hamlet"},
        {"id": "house-south", "kind": "house", "seed": 12, "wings": [{"corners": [[-17, -85], [-11, -79]]}],
         "front": "north", "style": "hamlet"},
        {"id": "house-north", "kind": "house", "seed": 13, "wings": [{"corners": [[-34, -69], [-28, -63]]}],
         "front": "east", "style": "hamlet"},
        {"id": "olive-square", "kind": "recipe", "seed": 21, "x": mx + 2, "z": mz + 8, "style": "olive"},
        {"id": "acacia-neck", "kind": "recipe", "seed": 22, "x": -38, "z": -57, "style": "acacia"},
        {"id": "acacia-back", "kind": "recipe", "seed": 23, "x": 12, "z": -90, "style": "acacia"},
        {"id": "olive-isle", "kind": "recipe", "seed": 24, "x": -49, "z": 5, "style": "olive"},
        # cairns: one marking each neck where it leaves the home island, one on the dune's shore
        {"id": "cairn-core", "kind": "boulder", "seed": 31, "x": -12, "z": -58, "turn": 0, "style": "cairn"},
        {"id": "cairn-monument", "kind": "boulder", "seed": 32, "x": 8, "z": -56, "turn": 90, "style": "cairn"},
        {"id": "cairn-dune", "kind": "boulder", "seed": 33, "x": -10, "z": -8, "turn": 0, "style": "cairn"},
        # chests: the market's stall, and the ruin's cache under the arch
        {"id": "chest-market", "kind": "chest", "seed": 41, "x": mx - 4, "z": mz + 3, "turn": 0,
         "items": [{"item": "bread", "count": 8}, {"item": "arrow", "count": 16}]},
        {"id": "chest-ruin", "kind": "chest", "seed": 42, "x": WEST_ISLE[0], "z": WEST_ISLE[1] + 4, "turn": 180,
         "items": [{"item": "golden_apple", "count": 1}, {"item": "arrow", "count": 8}]},
    ]
    return {"styles": styles, "props": props}


def layout():
    team = team_ground()
    return {
        "setup": {"bbox": {"min_x": -60, "max_x": 60, "min_z": -94, "max_z": 94}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": team + [centre_island()],
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": [s["id"] for s in team]},
                       {"id": "middle", "name": "Dune island", "mirrors": False, "shapeIds": ["dune"]}]}},
                   ruins()],
        "things": [{"id": "ruins", "kind": "shape", "name": "Ruined arch and spire"}],
        "themes": {"desert": DESERT}, "mapTheme": "desert", "paint": cave_rules(), "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": None, "wool": library_style("brick-roofed-terracotta-and-oak-house")},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 2},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 36, "spawns": [], "observer": {"point": {"x": 0, "y": 40, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 40, "areas": [], "holes": [], "mode": "void", "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["ctw", "dtc", "dtm"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0}, "islandTeams": {}, "structures": None,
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
    spawn = add(kind="spawn", minX=sx - 7, minZ=sz - 6, maxX=sx + 7, maxZ=sz + 6, team="red")
    drive.call("PUT", f"/map/{SLUG}/intent/pieces/{spawn['id']}/house",
               {"house": {"wings": [{"corners": [[sx - 4, sz - 3], [sx + 3, sz + 3]]}], "style": None}})
    drive.call("PUT", f"/map/{SLUG}/intent/pieces/{spawn['id']}/doors", {"doors": [{"edge": "south"}]})
    wx, wz = WOOL
    add(kind="woolRoom", minX=wx - 4, minZ=wz - 4, maxX=wx + 4, maxZ=wz + 4, team="red")
    core = add(kind="core", minX=CORE[0], minZ=CORE[1], maxX=CORE[0] + 1, maxZ=CORE[1] + 1, team="red")
    patch(core["id"], "name", "Court Core")
    mon = add(kind="destroyable", minX=MONUMENT[0], minZ=MONUMENT[1], maxX=MONUMENT[0] + 1, maxZ=MONUMENT[1] + 1,
              team="red")
    patch(mon["id"], "name", "Shelf Monument")
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["cores"]:
        patch(goal["id"], "name", "Court Core", alone=True)
    for goal in listed["destroyables"]:
        patch(goal["id"], "name", "Shelf Monument", alone=True)
    # the approach wall: across the east lane between the spawn yard and the coast, in front of the wool room
    add(kind="wall", points=[[24, -74], [44, -74]], team="red")
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    colours = {"red": "orange", "blue": "light_blue"}
    for wool in listed["wools"]:
        patch(wool["id"], "color", colours.get(wool.get("owner") or wool.get("team"), "orange"), alone=True)
    add(kind="buildArea", minX=-56, minZ=-36, maxX=56, maxZ=36)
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
