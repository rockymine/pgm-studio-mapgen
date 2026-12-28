"""Hopwater: a capture the wool board in an autumn hop valley. Writes the layout, the intent and the refinement.

Blue holds the +z half and the studio turns it by 180 degrees for red. A height is a thickness over y 0, so a shape
of height 10 has its top block at y 9.
"""
import copy
import json
import math
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import drive  # noqa: E402
import showcase  # noqa: E402

BASE = os.path.basename(HERE)
TREES = showcase.trees()


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(palette, size=3, seed=11, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 2, "warp": 2, "palette": palette, "rise": rise}


def bands(rows, axis="depth", **rest):
    return {"kind": "banded", "axis": axis, **rest,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


# ── paint: cream ragstone under brown turf ──────────────────────────────────────────────────────
GRASS, DIRT, COARSE, PODZOL = solid(2), solid(3), solid(3, 1), solid(3, 2)
SOIL = cell([DIRT, COARSE], 3, 5, 2)
TURF = bands([(GRASS, 1), (SOIL, 2)])
STRATA = bands([(solid(24, 2), 2), (solid(121), 2), (solid(24), 3), (solid(121), 1), (solid(24, 2), 3)],
               "height", follow=100)
STRATA["stack"]["ending"] = "cycle"
ROCK = {"surface": {"material": bands([(TURF, 36), (SOIL, 14), (STRATA, 40)], "slope"), "depth": 3},
        "fill": STRATA, "wall": STRATA, "rim": {"enabled": False, "material": GRASS, "depth": 1}}
LITTER = cell([PODZOL, PODZOL, COARSE], 3, 31)
ROAD = cell([solid(13), solid(1, 5), solid(4)], 3, 7)

# ── the ground ──────────────────────────────────────────────────────────────────────────────────
LAND = [[-30, 13], [30, 13], [39, 20], [43, 31], [50, 40], [54, 48], [86, 48], [86, 68], [52, 68], [46, 76], [36, 78], [24, 76], [16, 73],
        [18, 90], [15, 116], [-15, 116], [-18, 90], [-16, 73], [-34, 70], [-34, 114], [-52, 114], [-52, 68], [-57, 55],
        [-52, 40], [-44, 30], [-39, 20]]
HEIGHTS = [[-30, 13, 10], [0, 13, 10], [30, 13, 10], [-39, 22, 10], [39, 22, 10], [0, 40, 10], [-52, 40, 10],
           [50, 40, 10], [-30, 54, 10], [0, 54, 10], [30, 54, 10], [-56, 54, 11], [52, 52, 12], [-30, 64, 12],
           [0, 63, 12], [30, 62, 12], [56, 50, 12], [56, 66, 12], [86, 48, 12], [86, 68, 12], [-52, 70, 12],
           [-34, 72, 12], [-52, 89, 12], [-34, 89, 12], [-52, 99, 16], [-34, 99, 16], [-52, 114, 16], [-34, 114, 16], [-15, 76, 15], [15, 76, 15], [-15, 116, 15], [15, 116, 15],
           [24, 76, 12], [46, 76, 12]]
DELVE = [[-8, 19], [8, 19], [11, 22], [11, 34], [8, 37], [-8, 37], [-11, 34], [-11, 22]]

layout = {
    "setup": {"bbox": {"min_x": -100, "max_x": 100, "min_z": -130, "max_z": 130}},
    "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
        "shapes": [
            {"id": "land", "type": "polygon", "operation": "add", "vertices": LAND, "floor": 0, "height": 12,
             "points": HEIGHTS, "theme": "valley"},
            {"id": "delve", "type": "polygon", "operation": "subtract", "vertices": DELVE}],
        "groups": [{"id": "side", "name": "Side", "mirrors": True, "shapeIds": ["land", "delve"]}]}}],
    "paint": [
        {"id": "hanger-litter", "name": "Leaf litter under the hanger", "material": LITTER, "depth": 1,
         "slope": [None, 40], "noise": {"cell": 6, "above": 0.45, "seed": 9}, "near": {"modifier": "hanger", "width": 2}},
        {"id": "fallen-leaves", "name": "Fallen leaves", "material": LITTER, "depth": 1,
         "slope": [None, 30], "noise": {"cell": 7, "above": 0.7, "seed": 4}}],
}


def ellipse(x, z, rx, rz):
    return {"areas": [{"kind": "ellipse", "at": [x, z], "rx": rx, "rz": rz}]}


MODIFIERS = [
    {"id": "swell", "op": "noise", "mask": {"areas": [{"kind": "board"}]}, "seed": 6,
     "sizes": [{"cell": 22, "octaves": 1, "rise": 1}]},
    {"id": "hanger", "op": "mound", "mask": ellipse(0, 114, 19, 14), "rise": 8, "power": 1.2},
    {"id": "west-knoll", "op": "mound", "mask": ellipse(-56, 47, 10, 12), "rise": 7, "power": 1.1},
    {"id": "east-knoll", "op": "mound", "mask": ellipse(53, 42, 9, 9), "rise": 6, "power": 1.1},
    {"id": "banks", "op": "level", "top": 10, "inner": 1, "outer": 1.4,
     "mask": {"areas": [{"kind": "line", "points": [[-44, 47], [44, 47]], "width": 18}]}},
    {"id": "oast-yard", "op": "level", "top": 11, "inner": 0.85, "outer": 1.2, "mask": ellipse(36, 67, 16, 11)},
]


# ── things built from blocks ────────────────────────────────────────────────────────────────────
BRICK, STONEBRICK = (45, 0), (98, 0)


class Blocks:
    """Blocks by named part, a later one replacing an earlier one."""

    def __init__(self):
        self.held = {}

    def put(self, part, x, y, z, block):
        self.held[(x, y, z)] = (part, block)

    def clear(self, x, y, z):
        self.held.pop((x, y, z), None)

    def style(self, label="object"):
        parts = {}
        for (x, y, z), (part, block) in sorted(self.held.items(), key=lambda row: (row[0][1], row[0][2], row[0][0])):
            parts.setdefault(part, []).append([x, y, z, *block])
        return {"kind": "recipe", "label": label, "parts": [{"name": n, "blocks": b} for n, b in parts.items()]}


def bridge():
    """A humped brick bridge along z: 5 wide between parapets, 15 long with its end posts, level with both banks. y 0 is the bank's top.

    A recipe never replaces the ground's own blocks, so the road paves the bank up to the first step, the part `door`."""
    b = Blocks()
    deck = {8: 0, 7: 0, 6: 1, 5: 1, 4: 2, 3: 2, 2: 3, 1: 3, 0: 3}
    under = {6: -2, 5: -2, 4: 1, 3: 1, 2: 2, 1: 2, 0: 2}
    for dz in range(-8, 9):
        far = abs(dz)
        top = deck[far]
        for dx in range(-3, 4):
            rail = abs(dx) == 3
            if far >= 7:
                if rail and far == 7:
                    for y in (0, 1, 2):
                        b.put("post", dx, y, dz, STONEBRICK)
                    b.put("post", dx, 3, dz, (44, 5))
                continue
            for y in range(under[far], top):
                b.put("foot" if far >= 5 else "arch", dx, y, dz, BRICK)
            if rail:
                b.put("rail", dx, top, dz, BRICK)
                b.put("rail", dx, top + 1, dz, BRICK)
                b.put("rail", dx, top + 2, dz, (44, 5))
            elif far in (6, 4, 2):
                b.put("door" if far == 6 else "deck", dx, top, dz, (109, 2 if dz < 0 else 3))
            else:
                b.put("deck", dx, top, dz, STONEBRICK if (dx + dz) % 3 else (4, 0))
    return b.style()


def oast():
    """An oast house: a timber stowage with a brick kiln at its back, a tiled cone and a white cowl over it.

    The door is in the wall at -z. y 0 is the floor, which replaces the top course of the ground."""
    b = Blocks()
    dark, spruce, log = (5, 5), (5, 1), (17, 1)
    # the stowage: x -4..4, z -7..3
    for x in range(-4, 5):
        for z in range(-7, 4):
            b.put("floor", x, 0, z, spruce)
            edge = x in (-4, 4) or z in (-7, 3)
            corner = x in (-4, 4) and z in (-7, -2, 3)
            for y in range(1, 7):
                if corner:
                    b.put("frame", x, y, z, log)
                elif edge:
                    b.put("wall", x, y, z, BRICK if y <= 3 else (5, 0))
    for step in range(0, 6):                                     # the gable roof, its ridge along z
        for z in range(-8, 4):
            for side in (-1, 1):
                x = side * (5 - step)
                if x == 0:
                    b.put("roof", 0, 6 + step, z, BRICK)
                else:
                    b.put("roof", x, 6 + step, z, (108, 0 if side < 0 else 1))
                    if step and abs(x) < 5:
                        b.put("roof", x, 5 + step, z, BRICK) if abs(x) < 5 and step > 1 else None
    for z in (-7, 3):                                           # the gables
        for step in range(1, 6):
            for x in range(-(4 - step), 5 - step):
                b.put("gable", x, 6 + step - 1, z, (5, 0))
        for x in range(-4, 5):
            b.put("gable", x, 6, z, (5, 0))
    for x in (-4, 4):
        for z in (-5, -4, 0, 1):
            for y in (2, 3):
                b.put("window", x, y, z, (102, 0))
    for x in (-1, 0, 1):
        b.put("window", x, 6, -7, (102, 0))
        for y in (1, 2, 3):
            b.clear(x, y, -7)
        b.put("door", x, 0, -7, STONEBRICK)
        b.put("door", x, 0, -8, STONEBRICK)
    # the kiln: a drum of radius 4 round (0, 8), open to the stowage through its wall
    def within(x, z, r):
        return x * x + (z - 8) * (z - 8) <= r * r + r * 0.6
    for x in range(-6, 7):
        for z in range(2, 15):
            if within(x, z, 5) and z >= 4:
                b.put("floor", x, 0, z, STONEBRICK)
                if not within(x, z, 4):
                    for y in range(1, 9):
                        b.put("kiln", x, y, z, BRICK if y != 8 else STONEBRICK)
    for y in range(1, 9):
        for x in range(-2, 3):
            b.put("kiln", x, y, 3, BRICK)
            if y > 3:
                b.put("kiln", x, y, 4, BRICK)
    for x in (-1, 0, 1):
        for y in (1, 2, 3):
            b.clear(x, y, 3)
            b.clear(x, y, 4)
    cone = [5, 5, 4, 4, 3, 3, 2, 2, 1, 1]
    for i, r in enumerate(cone):
        for x in range(-6, 7):
            for z in range(2, 15):
                if within(x, z, r) and (r <= 1 or not within(x, z, r - 2)):
                    b.put("cone", x, 9 + i, z, BRICK)
    for y, cells in ((19, ((-1, 0), (0, -1), (1, 0), (0, 1), (0, 0))), (20, ((0, 0), (0, 1), (-1, 0), (1, 0))),
                     (21, ((0, 0), (0, 1))), (22, ((0, 1), (0, 0)))):
        for x, z in cells:
            b.put("cowl", x, y, 8 + z, (155, 0))
    b.put("cowl", 0, 21, 10, (155, 0))
    b.put("cowl", 0, 21, 11, (85, 0))                           # the vane
    for x, z, y in ((-3, 0, 1), (-3, 1, 1), (-3, 1, 2), (3, 1, 1), (3, 0, 1), (3, 1, 2)):   # pressed hops
        b.put("pocket", x, y, z, (170, 0))
    for x, z in ((-2, 9), (2, 9)):
        b.put("fire", x, 1, z, (45, 0))
        b.put("fire", x, 2, z, (89, 0))
    return b.style()


def hops(length):
    """One row of a hop garden: poles with a wire over them and bines climbing each, in leaves that stay green."""
    b = Blocks()
    leaf = (18, 6)
    for i in range(0, length):
        pole = i % 4 == 0
        b.put("wire", i, 5, 0, (188, 0))
        if pole:
            for y in range(0, 5):
                b.put("pole", i, y, 0, (188, 0))
        elif i % 4 == 2:
            for y in range(0, 5):
                b.put("bine", i, y, 0, leaf)
            b.put("bine", i, 5, 0, leaf)
            b.put("bine", i - 1, 4, 0, leaf)
            b.put("bine", i + 1, 3, 0, leaf)
            b.put("bine", i, 3, 1, leaf)
            b.put("bine", i, 2, -1, leaf)
    return b.style()


OAK, SPRUCE, BIRCH, JUNGLE = 0, 1, 2, 3


def tinted(name):
    """The library's tree with its birch leaves as oak, which the biome colours."""
    tree = copy.deepcopy(TREES[name]["style"])
    for part in tree["parts"]:
        for row in part["blocks"]:
            if row[3] == 18:
                kind = {BIRCH: OAK, SPRUCE: JUNGLE}.get(row[4] & 3, row[4] & 3)
                row[4] = (row[4] & 12) | kind
    return tree


# ── houses ──────────────────────────────────────────────────────────────────────────────────────
with urllib.request.urlopen(drive.endpoint() + "/room-styles") as answer:
    LIBRARY = {row["name"]: json.loads(row["style"]) for row in json.load(answer)}
COTTAGE = LIBRARY["brick-roofed-spruce-house"]
ROOM = copy.deepcopy(COTTAGE)
ROOM["storeys"] = ROOM["storeys"][:1]


def house(uid, x0, z0, x1, z1, front, storeys=0):
    return {"id": uid, "kind": "house", "style": "cottage", "front": front,
            "wings": [{"corners": [[x0, z0], [x1, z1]], "spec": {"storeysHigh": storeys}}]}


def road(uid, points, radius=2.5, wander=0, length=14, claims=True):
    return {"id": uid, "kind": "stroke", "points": points, "radius": radius, "style": "solid", "pave": ROAD,
            "claimsGround": claims, "wander": wander, "wanderLength": length}


def recipe(uid, style, x, z, turn=0, height=None, **rest):
    row = {"id": uid, "kind": "recipe", "style": style, "x": x, "z": z, "turn": turn, **rest}
    if height:
        row["height"] = height
    return row


HUB = [0.5, 62.5]
PROPS = [
    {"id": "bourne", "kind": "fluid", "fluid": "water", "shape": "channel", "points": [[-47, 47], [-20, 47], [20, 47], [46, 47]],
     "radius": 3.5, "depth": 3, "level": 8, "form": "stream", "ends": "round", "edge": 1, "shore": 1,
     "bank": cell([solid(24), solid(12), solid(13)], 3, 3)},
    recipe("west-bridge", "bridge", -22, 47, height={"at": 9}, routeStandoff=0),
    recipe("east-bridge", "bridge", 24, 47, height={"at": 9}, routeStandoff=0),
    road("spawn-road", [[0.5, 85.5], [0.5, 74.5], HUB], wander=1),
    road("west-street", [HUB, [-12.5, 60.5], [-24.5, 59.5], [-34.5, 62.5], [-43.5, 68.5], [-46.5, 77.5], [-46.5, 101.5]], wander=1),
    road("east-street", [HUB, [14.5, 59.5], [30.5, 58.5], [44.5, 57.5], [56.5, 60.5], [73.5, 62.5]], wander=1),
    road("west-bridge-road", [[-21.5, 59.5], [-21.5, 53.5]], claims=False),
    road("east-bridge-road", [[24.5, 58.5], [24.5, 53.5]], claims=False),
    road("west-front-road", [[-21.5, 40.5], [-23.5, 28.5], [-19.5, 13.5]], wander=2, claims=False),
    road("east-front-road", [[24.5, 40.5], [21.5, 27.5], [19.5, 13.5]], wander=2, claims=False),
    road("oast-lane", [[20.5, 59.5], [21.5, 64.5], [25.5, 68.5]], radius=1.5, claims=False),
    road("corner-path", [[-11.5, 60.5], [-11.5, 64.5]], radius=1.5, claims=False),
    road("green-path", [[10.5, 60.5], [10.5, 65.5]], radius=1.5, claims=False),
    road("west-path", [[-41.5, 66.5], [-41.5, 59.5]], radius=1.5, claims=False),
    recipe("oast", "oast", 34, 68, turn=270, height={"at": 10}, routeStandoff=0),
    house("cottage-west", -46, 53, -38, 58, "south"),
    house("cottage-green", 6, 66, 14, 72, "north", 1),
    house("cottage-corner", -16, 65, -8, 71, "north"),
    {"id": "ford-rock", "kind": "boulder", "style": "rock", "x": -33, "z": 38, "turn": 90},
    {"id": "bend-rock", "kind": "boulder", "style": "rock", "x": 38, "z": 38, "turn": 0},
    {"id": "lane-rock", "kind": "boulder", "style": "rock", "x": 64, "z": 53, "turn": 180},
    recipe("hops-west-1", "hop-row", -40, 21), recipe("hops-west-2", "hop-row", -40, 25),
    recipe("hops-west-3", "hop-row", -40, 29),
    recipe("hops-east-1", "hop-row", 27, 21), recipe("hops-east-2", "hop-row", 27, 25),
    recipe("hops-east-3", "hop-row", 27, 29),
    recipe("hanger-oak", "oak", -8, 108, 0),
    recipe("hanger-oak-east", "broad-oak", 9, 107, 90),
    recipe("green-oak", "great-oak", 1, 54, 180),
    recipe("lane-oak", "broad-oak", -38, 76, 270),
    recipe("knoll-oak", "oak", 49, 40, 180),
    recipe("spring-oak", "oak", -53, 47, 270),
    {"id": "cover", "kind": "flora", "points": [[-60, 12], [88, 12], [88, 118], [-60, 118]],
     "spec": {"coverage": 0.16, "scale": 9, "octaves": 2, "fernShare": 0.25, "flowerShare": 0.0, "tallShare": 0.08,
              "deadBushShare": 0.05, "mushroomShare": 0.1}},
]

refinement = {
    "themes": {"valley": ROCK}, "mapTheme": "valley", "modifiers": MODIFIERS,
    "bendShapes": {"land": {"wander": 2, "step": 7, "seed": 12, "side": "out",
                            "edges": [2, 3, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24]}},
    "addLayers": [{"id": "oast-floor", "name": "Oast floor", "base_y": 10, "seat": "ground", "shapes": [
        {"id": "stowage-floor", "type": "rectangle", "operation": "add", "min_x": 27, "max_x": 38, "min_z": 64, "max_z": 73,
         "floor": 0, "height": 1, "material": solid(5, 1)},
        {"id": "oast-sill", "type": "rectangle", "operation": "add", "min_x": 26, "max_x": 27, "min_z": 67, "max_z": 70,
         "floor": 0, "height": 1, "material": solid(98)},
        {"id": "kiln-floor", "type": "circle", "operation": "add", "center_x": 42.5, "center_z": 68.5, "radius": 5,
         "floor": 0, "height": 1, "material": solid(98)}],
        "groups": [{"id": "oast-floor", "name": "Oast floor", "mirrors": True,
                    "shapeIds": ["stowage-floor", "oast-sill", "kiln-floor"]}]}],
    "biome": {"kind": "solid", "id": 37},
    "roomStyles": {"wool": ROOM, "spawn": COTTAGE},
    "dressing": {
        "styles": {
            "bridge": bridge(), "oast": oast(), "hop-row": hops(13),
            "oak": tinted("oak-6"), "broad-oak": tinted("oak-8"), "great-oak": tinted("oak-10"),
            "cottage": {"kind": "house", "shell": COTTAGE},
            "rock": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 2,
                     "rock": cell([solid(1), solid(1, 5), solid(1), solid(4)], 2, 13, 2)}},
        "props": PROPS},
    "authors": ["Opus 5.6"], "created": "2026-12-24",
}


def box(x0, z0, x1, z1):
    return [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}]


intent = {
    "teams": [{"id": "blue", "name": "Blue", "color": "blue"}, {"id": "red", "name": "Red", "color": "red"}],
    "maxPlayers": 12,
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "spawns": [{"id": "spawn-blue", "team": "blue", "point": {"x": 0, "y": 15, "z": 92}, "protection": box(-8, 78, 8, 100),
                "yaw": 180, "doors": [{"edge": "north"}], "iron": [{"x": 5.5, "y": 15, "z": 81.5}],
                "house": {"wings": [{"corners": [[-6, 87], [5, 97]]}]}}],
    "wools": [
        {"id": "wool-west", "owner": "blue", "color": "yellow", "protection": box(-52, 100, -36, 114),
         "spawn": {"x": -46.5, "y": 12, "z": 108.5}, "doors": [{"edge": "north"}],
         "house": {"wings": [{"corners": [[-51, 102], [-41, 112]]}]}},
        {"id": "wool-east", "owner": "blue", "color": "cyan", "protection": box(72, 52, 86, 68),
         "spawn": {"x": 80.5, "y": 12, "z": 62.5}, "doors": [{"edge": "west"}],
         "house": {"wings": [{"corners": [[74, 57], [84, 66]]}]}}],
    "build": {"areas": [{"id": "strait", "points": [[-30, -13], [30, -13], [30, 13], [-30, 13]]}]},
    "observer": {"point": {"x": 0, "y": 40, "z": 0}, "yaw": 0},
    "structures": {
        "walls": [{"id": "west-wall", "points": [[-52, 86], [-34, 86]], "topY": 14},
                  {"id": "east-wall", "points": [[57, 48], [57, 68]], "topY": 14}],
        "chests": [{"id": "west-chest-1", "x": -50, "z": 83, "facing": "-z"},
                   {"id": "west-chest-2", "x": -37, "z": 83, "facing": "-z"},
                   {"id": "east-chest-1", "x": 54, "z": 53, "facing": "-x"},
                   {"id": "east-chest-2", "x": 54, "z": 64, "facing": "-x"}]},
    "meta": {"name": "Hopwater", "created": "2026-12-24", "authors": ["Opus 5.6"]},
}

for suffix, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{suffix}.json"), "w") as handle:
        json.dump(document, handle, indent=1)
        handle.write("\n")
