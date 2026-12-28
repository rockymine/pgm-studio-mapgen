#!/usr/bin/env python3
"""Madderholm: a dyers' works on an island in a river, in dry grassland.

Two teams come down from their villages to the river. The dye hall stands on the island in the middle and pays two a
second; the two vat yards stand on the outer banks where the villages meet and pay one. The middle is reached over water:
an arched brick bridge from each village and a covered timber bridge from each yard.

Half turn about 0, 0, so block b has its image at -b-1. Red is north. The ground stands at y 13, the river at y 12.
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "sculpt"))
import showcase  # noqa: E402
from layers import compile_layers  # noqa: E402

BASE = os.path.basename(HERE)
GROUND = 13                     # the y of the top block of level ground
WATER = 12                      # the y of the top block of water


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(size, seed, *palette, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(palette), "rise": rise}


def bands(axis, *pairs, ending="hold"):
    return {"kind": "banded", "axis": axis,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in pairs], "ending": ending}}


GRASS, DIRT, COARSE = solid(2), solid(3), solid(3, 1)
SAND, SANDSTONE, SMOOTH = solid(12), solid(24), solid(24, 2)
CLAY, ORANGE, BROWN = solid(172), solid(159, 1), solid(159, 12)
BRICK, DARK_LOG, DARK_PLANK, SPRUCE = solid(45), solid(162, 1), solid(5, 5), solid(5, 1)
STONE, ANDESITE, COBBLE = solid(1), solid(1, 5), solid(4)

# ---------------------------------------------------------------- paint
SOIL = cell(3, 11, DIRT, COARSE, DIRT)
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
ROCK = {"kind": "banded", "axis": "height", "from": 0, "follow": 60, "reach": 16,
        "stack": {"bands": [{"material": CLAY, "thickness": 4}, {"material": ORANGE, "thickness": 2},
                            {"material": CLAY, "thickness": 3}, {"material": BROWN, "thickness": 1},
                            {"material": ORANGE, "thickness": 2}], "ending": "cycle"}}
WORKS = cell(3, 23, CLAY, solid(1, 1), CLAY, solid(159, 8), rise=2)
NO_RIM = {"enabled": False}
THEMES = {
    "savanna": {"surface": {"material": bands("slope", (TURF, 34), (SOIL, 14), (ROCK, 42)), "depth": 3},
                "wall": ROCK, "fill": ROCK, "rim": NO_RIM},
    "works": {"surface": {"material": WORKS, "depth": 2}, "wall": ROCK, "fill": ROCK, "rim": NO_RIM},
    "field": {"surface": {"material": bands("depth", (solid(60, 7), 1), (DIRT, 2)), "depth": 3}, "wall": ROCK, "fill": ROCK,
              "rim": NO_RIM},
}
PAINT = [
    {"id": "trodden", "name": "Worn soil in the grass", "material": SOIL, "depth": 1, "slope": [None, 30],
     "noise": {"cell": 9, "above": 0.66, "seed": 5}},
]
ROAD = cell(3, 31, SANDSTONE, SMOOTH, SAND)

# ---------------------------------------------------------------- ground
NORTH_COAST = [[-64, 0], [-64, -12], [-59, -18], [-60, -26], [-65, -32], [-64, -39], [-57, -45], [-49, -52], [-40, -57], [-29, -61], [-17, -68],
               [-4, -75], [10, -77], [22, -73], [32, -64], [42, -59], [52, -50], [60, -42], [62, -34], [58, -27], [58, -19], [64, -13], [64, 0]]
WORKS_FLOOR = [[-29, 0], [-29, -7], [-24, -7], [-24, -12], [-13, -12], [-13, -16], [0, -16], [0, -13], [15, -13],
               [15, -11], [23, -11], [23, -6], [29, -6], [29, 0]]
YARD_FLOOR = [[-63, -10], [-59, -13], [-46, -13], [-46, -8], [-43, -8], [-43, 8], [-46, 8], [-46, 13], [-59, 13], [-63, 10]]


FIELD = [[-47, -50], [-36, -53], [-34, -44], [-44, -41]]


def ground_shape(name, ring, theme):
    return {"id": name, "type": "polygon", "operation": "add", "vertices": ring, "floor": 0, "height": GROUND + 1,
            "theme": theme}


RIVER = [[-36, 0], [-36, -8], [-32, -16], [-24, -22], [-14, -25], [-6, -25], [5, -26], [16, -24], [27, -20], [34, -11], [36, 0]]


def ellipse(x, z, rx, rz, angle=0):
    return {"kind": "ellipse", "at": [x, z], "rx": rx, "rz": rz, "angle": angle}


MODIFIERS = [
    {"id": "spawn-hill", "name": "Hill behind the village", "op": "mound", "rise": 10, "power": 1.1, "join": 2,
     "mask": {"areas": [ellipse(26, -73, 21, 13, 28), ellipse(-23, -72, 21, 13, -28)]}},
    {"id": "west-hill", "op": "mound", "rise": 7, "power": 1.0, "mask": {"areas": [ellipse(-58, -51, 15, 10, -40)]}},
    {"id": "east-hill", "op": "mound", "rise": 6, "power": 1.0, "mask": {"areas": [ellipse(56, -52, 15, 11, 42)]}},
    {"id": "swells", "op": "mound", "rise": 2, "power": 0.8, "soft": 0.6,
     "mask": {"areas": [ellipse(-15, -58, 9, 7), ellipse(43, -24, 8, 6), ellipse(17, -32, 8, 4)]}},
    # a modifier and not a fluid prop: the prop dug the bridge's piers and the stepping stones out again
    {"id": "river", "name": "The river", "op": "river", "depth": 5, "water": 4, "bank": 2,
     "bed_material": cell(3, 17, SAND, SANDSTONE, SAND, rise=2),
     "mask": {"areas": [{"kind": "line", "points": RIVER, "width": 13}]}},
]

# ---------------------------------------------------------------- things made of blocks
MATERIALS = {"brick": BRICK, "sandstone": SANDSTONE, "smooth": SMOOTH, "slab": solid(44, 1), "brickslab": solid(44, 4),
             "log": DARK_LOG, "plank": DARK_PLANK, "spruce": SPRUCE, "roof": solid(159, 9), "white": solid(159, 0),
             "red": solid(35, 14), "yellow": solid(35, 4), "blue": solid(35, 11), "fence": solid(191),
             "logx": solid(162, 5), "logz": solid(162, 9), "cap": solid(126, 5), "clay": CLAY, "andesite": ANDESITE,
             "dye-red": solid(159, 14), "dye-blue": solid(159, 11)}


def made(voxels, thing, mirrors=True, seat=None):
    """The voxels as layers of one thing, each shape made of its block."""
    drawn = compile_layers(voxels, prefix=f"{thing}-", layer_prefix=f"{thing}-", mirrors=mirrors, thing=thing,
                           group_name=thing, seat=seat)
    for layer in drawn:
        for shape in layer["layout"]["shapes"]:
            shape["material"] = MATERIALS[shape.pop("theme")]
    return drawn


def brick_bridge():
    """An arched bridge: the deck climbs two blocks in half steps, over one wide arch and two piers."""
    v, mid = {}, -25
    for z in range(mid - 9, mid + 10):
        d = abs(z - mid)
        half = min(4, (11 - d) // 2)                     # half blocks the deck stands over the bank
        full, slab = half // 2, half % 2
        for x in range(-10, -2):
            rail = x in (-10, -3)
            for y in range(GROUND, GROUND + full + 1):
                v[x, y, z] = "brick" if rail else "sandstone"
            if d <= 2:
                v.pop((x, GROUND, z), None)              # the crown of the arch
            if slab:
                v[x, GROUND + full + 1, z] = "brick" if rail else "slab"
            if rail:
                top = GROUND + full + slab + 1
                v[x, top, z] = "brick"
                if d in (0, 4, 9):
                    v[x, top + 1, z] = "sandstone"
            if d in (5, 6):
                for y in range(7, GROUND):
                    v[x, y, z] = "brick"
    return v


def covered_bridge():
    """A timber bridge level with both banks, under a low gabled roof."""
    v = {}
    for x in range(-46, -26):
        for z in range(-4, 4):
            v[x, GROUND, z] = "logx" if z in (-4, 3) else "spruce"
            edge = min(z + 5, 4 - z)                     # 0 at the eaves, 4 at the ridge
            if -45 <= x <= -28:
                v[x, GROUND + 5 + (edge + 1) // 2, z] = "roof" if edge > 1 else "plank"
                if edge == 3:
                    v[x, GROUND + 6, z] = "roof"         # the riser, so the courses meet by faces
        for z in (-4, 3):
            if (x + 46) % 4 == 1:
                for y in range(GROUND + 1, GROUND + 6):
                    v[x, y, z] = "log"
                for y in range(8, GROUND):
                    v[x, y, z] = "log"
            elif -45 <= x <= -28:
                v[x, GROUND + 1, z] = "fence"
                v[x, GROUND + 5, z] = "logx"
    return v


def dye_hall():
    """An open drying hall over the middle point. Four ways in, turned like a pinwheel, so none looks through another."""
    v = {}
    north, west = range(-9, -3), range(1, 7)            # the openings; their images are the other two
    for x in range(-12, 12):
        for z in range(-10, 10):
            ex, ez = min(x + 12, 11 - x), min(z + 10, 9 - z)
            wall = ex == 0 or ez == 0
            opening = (z == -10 and x in north) or (x == -12 and z in west) or \
                      (z == 9 and -x - 1 in north) or (x == 11 and -z - 1 in west)
            corner = ex == 0 and ez == 0
            jamb = (z == -10 and x in (-10, -3)) or (x == -12 and z in (0, 7)) or \
                   (z == 9 and -x - 1 in (-10, -3)) or (x == 11 and -z - 1 in (0, 7))
            if corner or jamb:
                for y in range(GROUND + 1, GROUND + 8):
                    v[x, y, z] = "log"
            elif wall and not opening:
                v[x, GROUND + 1, z] = "brick"
                for y in range(GROUND + 2, GROUND + 5):
                    v[x, y, z] = "white"
            if wall:
                v[x, GROUND + 8, z] = "plank"
            # the roof climbs from both long sides and leaves the smoke hole open over the point
            if not wall and ez <= 5:
                v[x, GROUND + 8 + (ez + 1) // 2, z] = "roof"
                if ez % 2:
                    v[x, GROUND + 7 + (ez + 1) // 2, z] = "plank" if ez == 1 else "roof"
            elif not wall and (abs(x + 0.5) > 6):
                v[x, GROUND + 11, z] = "roof"
            elif ex and ez == 6 and abs(x + 0.5) < 6:
                v[x, GROUND + 11, z] = "plank"
    # gable ends over the short walls
    for x in (-12, 11):
        for z in range(-9, 9):
            ez = min(z + 10, 9 - z)
            for y in range(GROUND + 9, GROUND + 8 + min(3, (ez + 1) // 2) + 1):
                v[x, y, z] = "white"
    # lines of dyed cloth under the roof, over head height
    for z, dye in ((-7, "red"), (-5, "yellow")):
        for x in range(-11, 11):
            v[x, GROUND + 8, z] = "plank"
            if (x + 12) % 5 not in (0, 4):
                v[x, GROUND + 7, z] = dye
                v[x, GROUND + 6, z] = dye
    for (x, y, z), m in list(v.items()):
        if m in ("red", "yellow", "plank"):
            v.setdefault((-x - 1, y, -z - 1), "blue" if m == "red" else m)
    return v


def yard_wall():
    """The wall at the outer side of a vat yard: it shuts the yard on one side and gives its two corners cover."""
    v = {}
    for z in range(-9, 9):
        for y in range(GROUND + 1, GROUND + 4):
            v[-62, y, z] = "brick" if y == GROUND + 1 else "white"
        v[-62, GROUND + 4, z] = "roof"
    for x in range(-61, -57):
        for z in (-9, 8):
            for y in range(GROUND + 1, GROUND + 4):
                v[x, y, z] = "brick" if y == GROUND + 1 else "white"
            v[x, GROUND + 4, z] = "roof"
    for x, z in ((-62, -9), (-62, 8), (-57, -9), (-57, 8)):
        for y in range(GROUND + 1, GROUND + 6):
            v[x, y, z] = "log"
    return v


def yard_vats():
    """Two vats between a yard and its bridge, on layers since a prop keeps 10 blocks from a goal."""
    v = {}
    for mid, dye in ((-10, "dye-blue"), (9, "dye-red")):
        for x in range(-2, 3):
            for z in range(-2, 3):
                if abs(x) == 2 and abs(z) == 2:
                    continue
                side = abs(x) == 2 or abs(z) == 2
                for y in range(3):
                    v[x - 45, GROUND + 1 + y, z + mid] = "plank" if side else dye
    return v


def stepping_stones():
    """A third way over the water: four flat stones, a stride apart, east of the brick bridge."""
    v = {}
    for x, z in ((22, -27), (23, -23), (22, -19), (23, -15)):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for y in range(7, GROUND + 1):
                    if y < GROUND or not (dx == 1 and dz == (1 if x == 22 else -1)):
                        v[x + dx, y, z + dz] = "andesite"
    return v


def entry_floors():
    """The hall's floor at its four doors, one block high, as ground of its own that names no thing."""
    def door(name, x0, z0, x1, z1):
        return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
                "floor": GROUND, "height": 1, "keepClear": True, "material": cell(3, 41, SPRUCE, DARK_PLANK, SPRUCE, rise=2)}
    shapes = [door("entry-north", -9, -11, -3, -8), door("entry-west", -13, 1, -10, 7)]
    return {"id": "entry", "name": "Entry floors", "base_y": 0, "seat": "ground",
            "layout": {"shapes": shapes, "groups": [{"id": "entry-doors", "name": "entry", "mirrors": True,
                                                     "shapeIds": [s["id"] for s in shapes]}]}}


# ---------------------------------------------------------------- stated recipes
def vat(dye):
    """A dyer's vat: a tub of planks with a rim of slabs, brim full of dye. Cover three blocks high."""
    rows = []
    for x in range(-2, 3):
        for z in range(-2, 3):
            corner = abs(x) == 2 and abs(z) == 2
            if corner:
                continue
            side = abs(x) == 2 or abs(z) == 2
            for y in range(3):
                rows.append([x, y, z, 5, 5] if side else [x, y, z, 159, dye])
    return {"kind": "recipe", "label": "object", "parts": [{"name": "tub", "blocks": rows}]}


def drying_rack(*dyes):
    """Cloth hung on a rail between posts, three blocks high and seven long."""
    posts, cloth = [], []
    for x in (0, 3, 6):
        posts += [[x, y, 0, 162, 1] for y in range(4)]
    for x in (1, 2, 4, 5):
        posts.append([x, 3, 0, 5, 5])
        cloth += [[x, y, 0, 35, dyes[x // 3]] for y in (1, 2)]
    return {"kind": "recipe", "label": "object", "parts": [{"name": "frame", "blocks": posts}, {"name": "cloth", "blocks": cloth}]}


OAK, SPRUCE_LEAF, BIRCH, JUNGLE = 0, 1, 2, 3


def tinted(style):
    """The tree with its birch leaves as oak and its spruce leaves as jungle, which the biome colours."""
    tree = copy.deepcopy(style)
    for part in tree["parts"]:
        for row in part["blocks"]:
            if row[3] == 18:
                row[4] = (row[4] & 12) | {BIRCH: OAK, SPRUCE_LEAF: JUNGLE}.get(row[4] & 3, row[4] & 3)
    return tree


TREES = showcase.trees()
STYLES = {name: tinted(TREES[name]["style"]) for name in ("acacia-1", "acacia-4", "acacia-7", "baobab-1")}
STYLES.update({
    "cottage": {"kind": "house", "library": "cyan-roofed-white-clay-cottage"},
    "store": {"kind": "house", "library": "cyan-roofed-white-clay-house"},
    "vat-red": vat(14), "vat-yellow": vat(4), "vat-blue": vat(11),
    "rack-warm": drying_rack(14, 4), "rack-cool": drying_rack(11, 4),
    "kopje": {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 2.6, "rock": cell(2, 7, STONE, ANDESITE, STONE, COBBLE, rise=2)},
    "stone": {"kind": "boulder", "form": "round", "size": 2.2, "rock": cell(2, 7, STONE, ANDESITE, STONE, COBBLE, rise=2)},
})


# ---------------------------------------------------------------- props, all stated on red's half
def road(name, points, radius=2.5, wander=0):
    return {"id": name, "kind": "stroke", "points": points, "radius": radius, "style": "solid", "ends": "square",
            "claimsGround": True, "wander": wander, "wanderLength": 16, "pave": ROAD}


def house(name, style, x0, z0, x1, z1, front):
    return {"id": name, "kind": "house", "style": style, "front": front, "wings": [{"corners": [[x0, z0], [x1, z1]]}]}


def recipe(name, style, x, z, turn=0):
    return {"id": name, "kind": "recipe", "style": style, "x": x, "z": z, "turn": turn}


def boulder(name, style, x, z, turn=0):
    return {"id": name, "kind": "boulder", "style": style, "x": x, "z": z, "turn": turn}


PROPS = [
    # the street passes the bridge at its foot, since a bridge drawn on layers has no door for a road to end at
    road("street-west", [[-6, -36.5], [-18, -40], [-32, -37], [-43, -30], [-50, -20], [-52, -4]]),
    road("street-east", [[-6, -36.5], [6, -39.5], [19, -40], [34, -37], [45, -31], [51, -18], [52, -4]]),
    road("spawn-road", [[0, -58], [3, -48], [6, -39.5]]),
    road("store-lane", [[-24.5, -45], [-24.5, -39.5]], 1.5),
    road("cottage-lane", [[27.5, -44], [27.5, -38.5]], 1.5),
    road("fuller-lane", [[-52, -33.5], [-46, -33], [-39, -33]], 1.5),
    house("store", "store", -30, -54, -20, -46, "south"),
    house("cottage", "cottage", 22, -52, 32, -45, "south"),
    house("fuller", "cottage", -61, -38, -53, -30, "east"),
    # the works on the island
    recipe("vat-hall-a", "vat-red", -20, -8),
    recipe("vat-hall-b", "vat-yellow", 18, -7),
    recipe("rack-hall", "rack-warm", 2, -13),
    # cover on the banks
    recipe("rack-bank-w", "rack-cool", -29, -33),
    recipe("rack-bank-e", "rack-warm", 6, -34),
    boulder("rock-street", "kopje", 41, -45),
    boulder("rock-bank", "stone", 32, -29, 90),
    boulder("rock-store", "stone", -14, -48),
    boulder("rock-shore", "kopje", -42, -19, 180),
    recipe("baobab", "baobab-1", 17, -60),
    recipe("acacia-b", "acacia-4", 44, -54),
    recipe("acacia-c", "acacia-7", 54, -39, 90),
    recipe("acacia-d", "acacia-1", -36, -57, 90),
    recipe("acacia-e", "acacia-7", -16, -67),
    {"id": "grass", "kind": "flora", "points": [[-72, -82], [72, -82], [72, 0], [-72, 0]],
     "spec": {"coverage": 0.22, "scale": 9, "octaves": 2, "fernShare": 0, "flowerShare": 0.02, "flowerScale": 9,
              "tallShare": 0.06, "deadBushShare": 0.35}},
    {"id": "madder", "kind": "flora", "points": FIELD, "spec": {"coverage": 0, "scale": 12, "octaves": 1, "cropShare": 1,
                                                               "crops": ["carrots"], "ripeness": 0.8}},
]

# ---------------------------------------------------------------- the documents
SHAPES = [ground_shape("land", NORTH_COAST, "savanna"), ground_shape("works-floor", WORKS_FLOOR, "works"),
          ground_shape("yard-floor", YARD_FLOOR, "works"),
          ground_shape("madder-field", FIELD, "field")]
LAYERS = [{"id": "ground", "name": "Ground", "base_y": 0,
           "layout": {"shapes": SHAPES, "groups": [{"id": "land", "name": "Land", "mirrors": True,
                                                    "shapeIds": [s["id"] for s in SHAPES]}]}},
          entry_floors()]
LAYERS += made(brick_bridge(), "brick-bridge") + made(covered_bridge(), "covered-bridge")
LAYERS += made(dye_hall(), "dye-hall", mirrors=False) + made(yard_wall(), "yard-wall")
LAYERS += made(yard_vats(), "yard-vats") + made(stepping_stones(), "stepping-stones")

LAYOUT = {"setup": {"bbox": {"min_x": -80, "max_x": 80, "min_z": -90, "max_z": 90}}, "layers": LAYERS,
          "things": [{"id": t, "kind": "object"} for t in ("brick-bridge", "covered-bridge", "dye-hall", "yard-wall", "yard-vats", "stepping-stones")],
          "paint": PAINT}

INTENT = {
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "spawns": [{"id": "spawn-red", "team": "red", "layer": "ground", "point": {"x": 0, "y": GROUND + 1, "z": -64}, "yaw": 0,
                "protection": [{"points": [[-8, -72], [8, -72], [8, -53], [-8, -53]]}],
                "doors": [{"edge": "south"}],
                "house": {"wings": [{"corners": [[-6, -69], [5, -59]]}]}}],
    "observer": {"point": {"x": 0, "y": 44, "z": 0}, "yaw": 0},
    "build": {"maxHeight": 34},
    "controlPoints": [
        {"id": "hall", "name": "Middle Dye Hall", "layer": "ground", "anchor": {"x": -1, "y": 0, "z": -1}, "size": 8, "points": 2,
         "captureTime": "8s", "captureMode": "hold"},
        {"id": "madder", "name": "West Vat Yard", "layer": "ground", "anchor": {"x": -53, "y": 0, "z": -1}, "size": 8,
         "points": 1, "captureTime": "6s", "captureMode": "hold"},
        {"id": "woad", "name": "East Vat Yard", "layer": "ground", "anchor": {"x": 51, "y": 0, "z": -1}, "size": 8,
         "points": 1, "captureTime": "6s", "captureMode": "hold"}],
    "scoreLimit": 750,
    "meta": {"name": "Madderholm", "created": "2026-12-24", "authors": ["Opus 5.6"]},
}

REFINEMENT = {
    "themes": THEMES, "mapTheme": "savanna", "modifiers": MODIFIERS, "biome": {"kind": "solid", "id": 35},
    "bendShapes": {"land": {"wander": 2, "step": 8, "seed": 3, "side": "both", "edges": list(range(len(NORTH_COAST) - 1))}},
    "roomStyles": {"spawn": {"library": "cyan-roofed-white-clay-cottage"}, "wool": {"library": "cyan-roofed-white-clay-cottage"}},
    "dressing": {"styles": STYLES, "props": PROPS},
    "authors": ["Opus 5.6"], "created": "2026-12-24",
}

for kind, document in (("layout", LAYOUT), ("intent", INTENT), ("refinement", REFINEMENT)):
    with open(os.path.join(HERE, f"{BASE}.{kind}.json"), "w") as handle:
        json.dump(document, handle, indent=1)
        handle.write("\n")
