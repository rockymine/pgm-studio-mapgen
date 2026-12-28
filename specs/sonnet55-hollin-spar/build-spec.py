#!/usr/bin/env python3
"""Writes sonnet55-hollin-spar's layout, intent and places: a capture-the-wool and destroy-the-monument board for
the micro band under a half turn, four slabs of straight-edged land (two a team) in the void.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/sonnet55-hollin-spar "Hollin Spar"

Drawn half: z > 0, red. A home slab holds the spawn, the monument and a cave system under its east end; a forward
slab holds the wool room behind an approach wall and a ruined arch. The void between the two forward slabs and
between a home and its forward slab is the build zone. Heights are where a player stands.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "specs", "terrain-lab"))
import lab  # noqa: E402
from cave_rules import cave_rules  # noqa: E402

SLUG, NAME = "sonnet55-hollin-spar", "Hollin Spar"
HOME_TOP, FWD_TOP = 10, 7          # where a player stands on each slab


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def stack(*bands, ending="hold"):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": ending,
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def theme(surface_bands, wall=1, fill=1, snow=None):
    """A theme whose surface is read inward from the landmass's edge: a rim of rock, a shoulder, then the field."""
    out = {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
           "wallOnTerrainFaces": True, "wall": solid(wall), "fill": solid(fill),
           "rim": {"enabled": False, "depth": 1, "material": solid(1)},
           "surface": {"enabled": True, "depth": 3, "material": {
               "kind": "banded", "axis": "inward", "stack": {"ending": "hold", "bands": [
                   {"material": m, "thickness": t} for m, t in surface_bands]}}}}
    if snow: out["snow"] = snow
    return out


THEMES = {
    "moss": theme([(solid(4), 2), (solid(13), 2), (stack((solid(2), 1), (solid(3), 2), ending="cycle"), 4)]),
    "slate": theme([(solid(1, 5), 2), (solid(4), 3), (stack((solid(1), 1), (solid(1, 5), 1), ending="cycle"), 4)]),
    "rime": theme([(solid(1), 2), (solid(174), 1), (stack((solid(80), 1), (solid(3), 2), ending="cycle"), 4)],
                  snow={"above": 6, "depth": 1, "reach": 40}),
    "ember": theme([(solid(172), 2), (solid(159, 1), 2), (stack((solid(172), 1), (solid(159, 12), 1), ending="cycle"), 4)]),
}


def rect(sid, x0, z0, x1, z1, top, theme_id):
    return {"id": sid, "type": "polygon", "operation": "add", "floor": 0, "height": top, "theme": theme_id,
            "vertices": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


def solids():
    """Shapes stuck into the ground: a spire, a ruined wall and an arch, each a stack of solids."""
    stone, mossy = solid(98, 1), solid(48)
    cyl = lambda sid, x, z, r, floor, h, mat, sunk=1: {"id": sid, "type": "cylinder", "operation": "add",
        "center_x": x, "center_z": z, "radius": r, "floor": floor, "height": h, "sunk": sunk, "material": mat}
    box = lambda sid, x0, z0, x1, z1, floor, h, mat, sunk=0: {"id": sid, "type": "box", "operation": "add",
        "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": h, "sunk": sunk, "material": mat}
    return [
        cyl("spire", -4, 41, 1.6, HOME_TOP, 9, stone),
        box("ruin-west", 2, 12, 3, 18, FWD_TOP, 3, mossy, 1), box("ruin-north", 3, 17, 9, 18, FWD_TOP, 2, mossy, 1),
        box("ruin-stub", 7, 14, 8, 17, FWD_TOP, 4, mossy, 1),
        box("arch-left", 8, 22, 10, 24, FWD_TOP, 5, stone, 1), box("arch-right", 14, 22, 16, 24, FWD_TOP, 5, stone, 1),
        box("arch-lintel", 8, 22, 16, 24, FWD_TOP + 5, 2, stone),
    ]


def shapes():
    out = [rect("home", -42, 38, 6, 66, HOME_TOP, "moss"),
           rect("forward", -6, 6, 40, 32, FWD_TOP, "ember"),
           # a ramp that climbs from the home slab to the deck of the second layer
           {"id": "ramp", "type": "polygon", "operation": "add", "floor": 0, "height": HOME_TOP, "theme": "slate",
            "vertices": [[-10, 48], [-2, 48], [-2, 58], [-10, 58]], "anchor_heights": [HOME_TOP, 13, 13, HOME_TOP],
            "relief_scope": "hold"}]
    out += solids()
    out.append(lab.crest("spine", 0, [[-34, 46, HOME_TOP + 1], [-24, 44, HOME_TOP + 1], [-14, 47, HOME_TOP + 1]], 1.5))
    out[-1]["theme"] = "slate"
    return out


def deck_layer():
    """The second layer: a deck two blocks over the home slab, with an undercroft beneath it."""
    deck = {"id": "deck-slab", "type": "polygon", "operation": "add", "floor": 0, "height": 1, "theme": "ember",
            "vertices": [[-2, 48], [6, 48], [6, 58], [-2, 58]]}
    return {"id": "deck", "name": "Deck", "base_y": 12, "layout": {"shapes": [deck], "groups": [
        {"id": "deck-half", "name": "Deck", "mirrors": True, "shapeIds": ["deck-slab"]}]}}


def tree_layers():
    """A tree of the board's own: a log trunk and a leaf crown, each a solid on a layer of one thing."""
    trunk = {"id": "trunk", "type": "cylinder", "operation": "add", "center_x": -20, "center_z": 56, "radius": 1.2,
             "floor": 0, "height": 7, "material": solid(17, 1)}
    crown = {"id": "crown", "type": "sphere", "operation": "add", "center_x": -20, "center_z": 56, "radius": 3.4,
             "floor": 5, "material": solid(18, 1)}
    return [{"id": "trunk", "name": "Trunk", "base_y": HOME_TOP, "thing": "own-tree", "layout": {"shapes": [trunk], "groups": []}},
            {"id": "crown", "name": "Crown", "base_y": HOME_TOP, "thing": "own-tree", "layout": {"shapes": [crown], "groups": []}}]


def modifiers():
    area = lambda *shape: {"mirror": True, "areas": list(shape)}
    return [
        {"id": "knoll", "op": "mound", "rise": 3, "power": 1.4, "soft": 0.4,
         "mask": area({"kind": "ellipse", "at": [-14, 41], "rx": 6, "rz": 3})},
        {"id": "shards", "op": "shatter", "tilt": 0.25, "gap": 0,
         "mask": area({"kind": "polygon", "points": [[10, 10], [26, 10], [26, 20], [10, 20]]})},
        {"id": "stack-butte", "op": "butte", "top": 17, "cliff": 3, "talus": 3, "jag": 0.2,
         "mask": area({"kind": "ellipse", "at": [0, 63], "rx": 4, "rz": 3})},
        # the cave system under the home slab's west end: a chamber, joined to the open air by two tunnels
        {"id": "cellar", "op": "chamber", "height": 5, "cover": 3,
         "mask": area({"kind": "ellipse", "at": [-26, 46], "rx": 5, "rz": 3.5})},
        {"id": "adit-a", "op": "tunnel", "cover": 3, "mouth": 3,
         "mask": area({"kind": "line", "points": [[-36, 41], [-30, 44], [-26, 46]], "width": 3})},
        {"id": "adit-b", "op": "tunnel", "cover": 3, "mouth": 3,
         "mask": area({"kind": "line", "points": [[-26, 46], [-22, 50], [-20, 53]], "width": 3})},
    ]


SCHEMATIC = [[x, 0, z, 98, 1] for x in (-1, 0, 1) for z in (-1, 0, 1)] + \
            [[0, y, 0, 98, 0] for y in range(1, 6)] + [[0, 6, 0, 169, 0]] + \
            [[dx, 1, dz, 109, d] for dx, dz, d in ((2, 0, 1), (-2, 0, 0), (0, 2, 3), (0, -2, 2))]


def dressing():
    kind = {"kind": "solid"}
    return {
        "styles": {"obelisk": {"kind": "recipe", "label": "object", "parts": [{"name": "body", "blocks": SCHEMATIC}], "builder": "Sonnet 5.5"}},
        "props": [
            # the stones across the void between the two home and forward slabs
            {"id": "stones", "kind": "stroke", "seed": 3, "points": [[-3, 36], [-1, 34], [-3, 32], [-1, 30]],
             "radius": 1.2, "style": "stones", "ends": "round", "claimsGround": True, "coverage": 0.9,
             "pave": solid(98, 1)},
            {"id": "pool", "kind": "fluid", "seed": 5, "shape": "pool", "fluid": "water", "depth": 2, "radius": 2,
             "points": [[22, 26], [30, 26], [30, 29], [22, 29]]},
            {"id": "obelisk-1", "kind": "recipe", "seed": 2, "x": -18, "z": 62, "turn": 0, "style": "obelisk",
             "height": {"over": 0}},
            {"id": "chest-1", "kind": "chest", "seed": 1, "x": 17, "z": 23, "turn": 0, "items": [
                {"slot": 0, "item": "minecraft:bow", "count": 1, "damage": 0,
                 "enchantments": [{"name": "power", "level": 1}]},
                {"slot": 1, "item": "minecraft:arrow", "count": 32, "damage": 0, "enchantments": []}]},
            {"id": "chest-2", "kind": "chest", "seed": 2, "x": -14, "z": 55, "turn": 0, "items": [
                {"slot": 0, "item": "minecraft:stone", "count": 48, "damage": 0, "enchantments": []}]},
        ]}


def layout():
    ground = shapes()
    return {
        "setup": {"bbox": {"min_x": -52, "max_x": 52, "min_z": -72, "max_z": 72}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0,
                    "layout": {"shapes": ground, "groups": [
                        {"id": "half", "name": "Half", "mirrors": True, "shapeIds": [s["id"] for s in ground]}]}},
                   deck_layer()] + tree_layers(),
        "things": [{"id": "own-tree", "kind": "tree", "name": "Own tree"}],
        "themes": THEMES, "mapTheme": "moss", "paint": cave_rules(), "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": None, "wool": {"library": "spruce-mountain-chalet"}},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 30},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 36, "spawns": [], "observer": {"point": {"x": 0, "y": 40, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 40, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": None, "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["ctw", "dtm"],
        "meta": {"name": NAME, "created": "2026-12-18", "authors": [{"name": "Sonnet 5.5"}], "contributors": []},
        "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0}, "islandTeams": {}, "structures": None,
    }


PLACES = {"verdict": "approved", "area": [-52, -72, 52, 72], "places": [
    {"id": "yard", "name": "Yard", "shape": "polygon", "kind": "flat", "floor": FWD_TOP - 1,
     "points": [[30, 8], [38, 8], [38, 16], [30, 16]]},
    {"id": "garth", "name": "Garth", "shape": "polygon", "kind": "flat", "floor": HOME_TOP - 1,
     "points": [[-14, 60], [-6, 60], [-6, 66], [-14, 66]]}]}


def pieces(drive):
    def add(**body):
        return drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
    add(kind="spawn", minX=-38, minZ=54, maxX=-26, maxZ=64, team="red")
    add(kind="woolRoom", minX=31, minZ=22, maxX=39, maxZ=30, team="red")
    add(kind="destroyable", minX=4, minZ=47, maxX=5, maxZ=48, team="red")
    add(kind="buildArea", minX=-8, minZ=-38, maxX=8, maxZ=38)
    add(kind="wall", points=[[20, 20], [20, 32]], team="red")
    add(kind="ironCube", minX=-31, minZ=59, maxX=-30, maxZ=60, team="red")
    add(kind="chest", minX=18, minZ=19, maxX=19, maxZ=20, team="red")
    status, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


if __name__ == "__main__":
    import drive  # noqa: E402
    lay, ite = layout(), intent()
    with open(os.path.join(HERE, f"{SLUG}.layout.json"), "w") as handle: json.dump(lay, handle, indent=1)
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": ite, "note": "the ground"})
    drive.call("PUT", f"/map/{SLUG}/places?note=places", PLACES)
    for place in PLACES["places"]:
        drive.call("POST", f"/map/{SLUG}/places/{place['id']}/shape", {"floor": 0, "group": "half"})
    stored = pieces(drive)
    with open(os.path.join(HERE, f"{SLUG}.intent.json"), "w") as handle: json.dump(stored, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.places.json"), "w") as handle: json.dump(PLACES, handle, indent=1)
    status, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    with open(os.path.join(HERE, f"{SLUG}.layout.json"), "w") as handle: json.dump(sketch, handle, indent=1)
