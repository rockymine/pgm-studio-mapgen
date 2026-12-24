#!/usr/bin/env python3
"""Tenterdown: a chalk down where two dyers' villages, Madder and Woad, dry their cloth.

Writes the layout, the intent, the refinement and the places beside this file. The north half is stated; the half
turn about 0, 0 makes the south half.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import showcase  # noqa: E402

SLUG = "opus56-tenterdown"


def write(name, document):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w", encoding="utf-8") as out:
        json.dump(document, out, indent=1)
        out.write("\n")


# ---------------------------------------------------------------- the ground

# The outline of the north half, on block edges: two fronts with a bay between, two lanes round the chalk pit,
# a neck and a head for each wool room, and the hill behind the spawn.
LAND = [
    (-36, -18), (-12, -18), (-12, -24), (12, -24), (12, -18), (36, -18), (44, -28), (47, -44), (46, -62),
    (66, -62), (66, -56), (90, -56), (90, -84), (66, -84), (66, -76), (46, -76), (45, -92), (24, -96),
    (21, -111), (13, -119), (-13, -119), (-21, -111), (-24, -96), (-45, -92), (-46, -66),
    (-62, -66), (-62, -74), (-88, -74), (-88, -48), (-62, -48), (-62, -52), (-46, -52), (-47, -40), (-44, -28),
]

# The ground's mesh: [x, z, thickness over y 0]. A player stands at the thickness.
KNOTS = [
    [-36, -18, 11], [-12, -18, 11], [-12, -24, 11], [12, -24, 11], [12, -18, 11], [36, -18, 11],
    [44, -28, 12], [47, -44, 13], [46, -62, 15], [46, -76, 15],
    [66, -56, 17], [90, -56, 17], [90, -84, 17], [66, -84, 17], [66, -62, 17], [66, -76, 17], [58, -69, 16],
    [45, -92, 15], [24, -96, 14], [21, -111, 15], [13, -119, 15], [-13, -119, 15], [-21, -111, 14], [-24, -96, 14],
    [0, -97, 14], [16, -97, 14], [-16, -97, 14], [0, -90, 14], [24, -88, 14], [-24, -88, 13],
    [-45, -92, 13], [-46, -66, 12], [-46, -52, 12],
    [-62, -48, 12], [-62, -74, 12], [-88, -74, 12], [-88, -48, 12],
    [-47, -40, 12], [-44, -28, 11], [-30, -40, 12], [30, -40, 12], [-26, -72, 13], [-20, -60, 13], [-14, -72, 14], [20, -70, 14], [0, -70, 14],
]
PIT = [(-11, -40), (11, -40), (16, -45), (16, -57), (11, -62), (-11, -62), (-16, -57), (-16, -45)]
STACK = [(-11, -4), (-7, -6), (7, -6), (11, -4), (11, 4), (7, 6), (-7, 6), (-11, 4)]


def polygon(identity, ring, **fields):
    return {"id": identity, "type": "polygon", "operation": "add", "vertices": [list(p) for p in ring], **fields}


def rectangle(identity, x0, z0, x1, z1, **fields):
    return {"id": identity, "type": "rectangle", "operation": "add",
            "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, **fields}


ground = [
    polygon("down", LAND, floor=0, height=14, points=KNOTS),
    {**polygon("chalk-pit", PIT), "operation": "subtract"},
]
middle = [polygon("stack", STACK, floor=0, height=11)]

layout = {
    "setup": {"bbox": {"min_x": -100, "max_x": 100, "min_z": -130, "max_z": 130}},
    "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
        "shapes": ground + middle,
        "groups": [{"id": "half", "name": "Half", "shapeIds": [s["id"] for s in ground]},
                   {"id": "middle", "name": "Middle", "mirrors": False, "shapeIds": ["stack"]}]}}],
}

# ---------------------------------------------------------------- what it is played for


def image(point):
    """A block's half turn."""
    return [-point[0] - 1, -point[1] - 1]


def box(x0, z0, x1, z1):
    return [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}]


def turned(rectangle_):
    x0, z0, x1, z1 = rectangle_
    return (-x1, -z1, -x0, -z0)


OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}
SPAWN = {"region": (-9, -96, 9, -74), "house": (-7, -94, 6, -84), "point": (0, -90), "door": "south",
         "iron": [(-7, -77), (6, -77)]}
WOOLS = [
    {"id": "fulling", "colors": ("yellow", "cyan"), "region": (-88, -74, -74, -60), "house": (-88, -74, -77, -63),
     "point": (-84, -69), "door": "east", "seat": (5, -85)},
    {"id": "fleece", "colors": ("orange", "green"), "region": (76, -84, 90, -70), "house": (79, -84, 89, -73),
     "point": (84, -80), "door": "south", "seat": (-6, -85)},
]
TEAMS = [("red", "Madder", "blue"), ("blue", "Woad", "red")]


def house(rectangle_, flipped):
    a, b = rectangle_[:2], rectangle_[2:]
    if flipped:
        a, b = image(b), image(a)
    return {"wings": [{"corners": [list(a), list(b)]}]}


spawns, wools = [], []
for index, (team, _, enemy) in enumerate(TEAMS):
    far = index == 1
    place = (lambda p: image(p)) if far else (lambda p: list(p))
    region = (lambda r: turned(r)) if far else (lambda r: r)
    edge = (lambda e: OPPOSITE[e]) if far else (lambda e: e)
    x, z = place(SPAWN["point"])
    spawns.append({
        "id": f"spawn-{team}", "team": team, "point": {"x": x, "y": 14, "z": z}, "yaw": 180 if far else 0,
        "protection": box(*region(SPAWN["region"])), "house": house(SPAWN["house"], far),
        "doors": [{"edge": edge(SPAWN["door"])}],
        "iron": [{"x": place(p)[0], "y": 14, "z": place(p)[1]} for p in SPAWN["iron"]]})
    for wool in WOOLS:
        x, z = place(wool["point"])
        seat = wool["seat"] if far else image(wool["seat"])
        wools.append({
            "id": f"{wool['id']}-{team}", "owner": team, "color": wool["colors"][index],
            "protection": box(*region(wool["region"])), "house": house(wool["house"], far),
            "doors": [{"edge": edge(wool["door"])}], "spawn": {"x": x, "y": 13, "z": z}, "supply": "spawner",
            "monuments": [{"team": enemy, "location": {"x": seat[0], "y": 15, "z": seat[1]}}]})

STRAIT = {"strait": (-36, -18, 36, 18), "bay": (-12, -24, 12, 24)}
WALLS = [("race", [(-60, -66), (-60, -52)], 14), ("drove", [(60, -76), (60, -62)], 18)]
CHESTS = [("race-n", -58, -64, "+x"), ("race-s", -58, -55, "+x"), ("drove-n", 58, -74, "-x"), ("drove-s", 58, -65, "-x")]

intent = {
    "teams": [{"id": team, "name": name, "color": team} for team, name, _ in TEAMS],
    "maxPlayers": 16,
    "spawns": spawns,
    "observer": {"point": {"x": 0, "y": 42, "z": 0}, "yaw": 0},
    "build": {"maxHeight": 42, "areas": [{"id": i, **box(*r)[0]} for i, r in STRAIT.items()]},
    "wools": wools,
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "structures": {
        "walls": [{"id": i, "points": [list(p) for p in points], "topY": top} for i, points, top in WALLS],
        "chests": [{"id": i, "x": x, "z": z, "facing": facing} for i, x, z, facing in CHESTS]},
    "meta": {"name": "Tenterdown"},
}

# ---------------------------------------------------------------- paint


def solid(identity, data=0):
    return {"kind": "solid", "id": identity, "data": data}


def cell(palette, size=2, seed=5, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": palette, "rise": rise}


def stack(axis, bands, ending="hold", **fields):
    return {"kind": "banded", "axis": axis, **fields,
            "stack": {"ending": ending, "bands": [{"material": m, "thickness": t} for m, t in bands]}}


STONE, GRASS, DIRT, COARSE = solid(1), solid(2), solid(3), solid(3, 1)
DIORITE, POLISHED, ANDESITE, COBBLE = solid(1, 3), solid(1, 4), solid(1, 5), solid(4)
QUARTZ, GRAVEL = solid(155), solid(13)

# Chalk is quartz with drifts of polished diorite, and a bed of flint every few courses.
CHALK = {"kind": "noise", "seed": 7, "scale": 3, "octaves": 2, "rise": 3, "stops": [POLISHED, QUARTZ, QUARTZ, QUARTZ]}
FLINT = cell([ANDESITE, STONE, QUARTZ], 2, 9)
CLIFF = stack("height", [(CHALK, 4), (FLINT, 1), (CHALK, 6), (FLINT, 1)], "cycle", **{"from": 1, "follow": 100, "reach": 24})
TURF = stack("depth", [(GRASS, 1), (DIRT, 2)])
TRACK = cell([DIRT, COARSE], 1, 21)
YARD = cell([DIRT, COARSE, GRAVEL], 2, 23)


def theme(surface):
    return {"rim": {"enabled": False, "depth": 1, "material": QUARTZ}, "surface": {"depth": 3, "material": surface},
            "wall": CLIFF, "fill": CLIFF}


themes = {
    "down": theme(stack("slope", [(TURF, 78), (CHALK, 12)])),
}

# ---------------------------------------------------------------- the ram cut in the hill

RAM = """
..####....................
.######...................
##..####..###########.....
##.#.#################....
##.###################..#.
.##..###################.#
..#####################...
......#################...
.......###############....
.......###.......###......
.......##.........##......
.......##.........##......
.......##.........##......
""".split()

figure = []
for row, line in enumerate(RAM):
    start = None
    for column, mark in enumerate(line + "."):
        if mark == "#" and start is None:
            start = column
        elif mark != "#" and start is not None:
            z, x0, x1 = -116 + row, start - 13, column - 13
            figure.append([[x0, z], [x1, z], [x1, z + 1], [x0, z + 1]])
            start = None


def patch(identity, rings, material, depth=1):
    """A marker that moves no ground, and the paint laid inside its outlines."""
    marker = {"id": identity, "op": "mound", "rise": 0,
              "mask": {"areas": [{"kind": "polygon", "points": [list(p) for p in ring]} for ring in rings]}}
    return marker, {"id": f"{identity}-paint", "material": material, "depth": depth,
                    "near": {"modifier": identity, "width": 0}}


patches = [
    patch("ram", figure, QUARTZ, 2),
    patch("vat-yard", [[(13, -79), (31, -80), (34, -73), (30, -66), (14, -66), (11, -72)]], YARD),
    patch("mill-yard", [[(-41, -72), (-30, -72), (-30, -66), (-34, -63), (-42, -65)]], YARD),
]
layout["paint"] = [rule for _, rule in patches]


# ---------------------------------------------------------------- what is built by hand

FENCE, LOG, OAK_SLAB = 191, 162, 126
CLOTH = {"madder": 14, "woad": 11, "weld": 4, "linen": 0, "russet": 1}


def object_style(blocks, door=()):
    parts = [{"name": "body", "blocks": [list(b) for b in blocks]}]
    if door:
        parts.append({"name": "door", "blocks": [list(b) for b in door]})
    return {"kind": "recipe", "label": "object", "parts": parts}


def tenter(colour, panels=3):
    """A drying frame: posts every fourth block, a rail over them and a cloth stretched under the rail."""
    length, blocks = panels * 4 + 1, []
    for x in range(length):
        for y in range(4):
            if x % 4 == 0 or y == 3:
                blocks.append((x - length // 2, y, 0, FENCE, 0))
            elif y > 0:
                blocks.append((x - length // 2, y, 0, 159, CLOTH[colour]))
    return object_style(blocks)


def vat(colour):
    """A dye vat: a stave tub sunk to one course, filled to its rim."""
    blocks = []
    for x in range(-2, 3):
        for z in range(-2, 3):
            if abs(x) == 2 and abs(z) == 2:
                continue
            if abs(x) == 2 or abs(z) == 2:
                blocks.append((x, 0, z, 5, 5))
            else:
                blocks.append((x, 0, z, 159, CLOTH[colour]))
    return object_style(blocks)


def bleaching(width=3, length=9):
    """A web of linen pegged out on the turf."""
    return object_style([(x - width // 2, 0, z - length // 2, 171, 0) for x in range(width) for z in range(length)])


def wheel(radius=4):
    """An undershot wheel in the plane x = 0, its hub `radius` over its lowest paddle."""
    blocks = []
    for y in range(-radius, radius + 1):
        for z in range(-radius, radius + 1):
            distance = (y * y + z * z) ** 0.5
            if radius - 0.9 < distance < radius + 0.5:
                blocks.append((0, y + radius, z, 5, 0))
            elif y == 0 or z == 0:
                blocks.append((0, y + radius, z, 5, 5))
    return blocks + [(-1, y, 0, LOG, 1) for y in range(radius + 1)]


def bridge():
    """A packhorse bridge along x, y 0 the block over the banks: slab steps, a raised deck and parapets."""
    brick, slab, wall, blocks = (98, 0), (44, 5), (139, 0), []
    for z in range(-3, 4):
        side = abs(z) == 3
        for x in range(-5, 6):
            if side:
                blocks.append((x, 0, z, *brick))
                blocks.append((x, 1, z, *(brick if abs(x) < 4 else wall)))
                if abs(x) < 4:
                    blocks.append((x, 2, z, *wall))
            elif abs(x) == 5:
                blocks.append((x, 0, z, *slab))
            elif abs(x) == 4:
                blocks.append((x, 0, z, *brick))
            else:
                blocks += [(x, 0, z, *brick), (x, 1, z, *slab)]
    return blocks


def layers_of(thing, blocks, x0, y0, z0):
    """A block list as the layers of one thing, a layer for each height and block."""
    rows, layers = {}, []
    for x, y, z, identity, data in blocks:
        rows.setdefault((y, identity, data), {}).setdefault(z, set()).add(x)
    for (y, identity, data), lines in sorted(rows.items()):
        shapes = []
        for z, columns in sorted(lines.items()):
            start = None
            for x in range(min(columns), max(columns) + 2):
                if x in columns and start is None:
                    start = x
                elif x not in columns and start is not None:
                    shapes.append(rectangle(f"{thing}-{y}-{identity}-{data}-{z}-{start}", x0 + start, z0 + z, x0 + x,
                                            z0 + z + 1, floor=0, height=1, material=solid(identity, data)))
                    start = None
        name = f"{thing}-{y}-{identity}-{data}"
        layers.append({"id": name, "name": name, "base_y": y0 + y, "thing": thing, "shapes": shapes,
                       "groups": [{"id": name, "name": name, "shapeIds": [q["id"] for q in shapes]}]})
    return layers


def fold(radius=3):
    """A sheepfold: a round drystone wall with a gap to the south, hay inside."""
    blocks, edge = [], set()
    for x in range(-radius, radius + 1):
        for z in range(-radius, radius + 1):
            if radius - 0.7 < (x * x + z * z) ** 0.5 < radius + 0.6 and not (z > 0 and abs(x) < 2):
                edge.add((x, z))
    for x, z in edge:
        blocks += [(x, 0, z, 4, 0), (x, 1, z, 139, 0)]
    blocks += [(-1, 0, -1, 170, 0), (0, 0, -1, 170, 0), (-1, 1, -1, 170, 0)]
    return object_style(blocks)


def bales():
    """Bolts of finished cloth on a low cart bed."""
    blocks = [(x, 0, z, 5, 5) for x in range(-1, 3) for z in range(-1, 2)]
    blocks += [(-1, 1, z, 159, c) for z, c in ((-1, 14), (0, 0), (1, 4))]
    blocks += [(0, 1, z, 159, c) for z, c in ((-1, 14), (0, 0), (1, 4))]
    blocks += [(1, 1, -1, 159, 11), (1, 1, 0, 159, 11), (0, 2, 0, 159, 1), (-1, 2, 0, 159, 1)]
    return object_style(blocks)


# The drying loft on the stack in the middle: a floor over three clear, a roof over four.
def loft_layers():
    base, layers = 11, []

    def layer(name, y, height, boxes, material):
        shapes = [rectangle(f"loft-{name}-{i}", *b, floor=0, height=height, material=material)
                  for i, b in enumerate(boxes)]
        layers.append({"id": f"loft-{name}", "name": f"Loft {name}", "base_y": y, "thing": "loft", "shapes": shapes,
                       "groups": [{"id": f"loft-{name}", "name": name, "mirrors": False,
                                   "shapeIds": [s["id"] for s in shapes]}]})

    legs = [(x, z, x + 1, z + 1) for x in (-7, -3, 2, 6) for z in (-4, 3)]
    layer("legs", base, 3, legs, solid(LOG, 1))
    layer("floor", base + 3, 1, [(-7, -4, 5, -3), (-5, 3, 7, 4), (-7, -3, 7, 3), (-7, 3, -6, 4), (6, -4, 7, -3)], solid(5, 5))
    layer("ladder-n", base, 4, [(5, -4, 6, -3)], solid(65, 5 - 1))
    layer("ladder-s", base, 4, [(-6, 3, -5, 4)], solid(65, 5))
    layer("posts", base + 4, 4, legs, solid(LOG, 1))
    layer("linen", base + 5, 3, [(-2, -4, 2, -3), (-2, 3, 2, 4)], solid(159, 0))
    layer("eaves", base + 8, 1, [(-8, -5, 8, 5)], solid(5, 1))
    layer("roof", base + 9, 1, [(-8, -3, 8, 3)], solid(5, 5))
    layer("ridge", base + 10, 1, [(-8, -1, 8, 1)], solid(5, 5))
    return layers


# ---------------------------------------------------------------- the props

TREES = showcase.trees()
COTTAGE = "dark-oak-roofed-orange-clay-cottage"


def tall_cottage():
    """The village's cottage with its storey stated twice, the upper one clay to the floor and a deck between."""
    ground_storey = {
        "clear": 4, "headroom": 4, "post": solid(LOG, 1), "deck": solid(5, 5),
        "windows": {"form": "pane", "block": 102, "sill": 2, "width": 2, "height": 2, "spacing": 3},
        "wall": {"extent": 4, "stack": {"ending": "hold", "bands": [
            {"material": COBBLE, "thickness": 1}, {"material": solid(159, 1), "thickness": 3}]}}}
    upper = {**ground_storey, "wall": {"extent": 4, "stack": {"ending": "hold", "bands": [
        {"material": solid(159, 1), "thickness": 4}]}}}
    return {"kind": "house", "library": COTTAGE, "shell": {"storeys": [ground_storey, upper]}}


styles = {
    "oak-a": TREES["tiny-oak-1"]["style"], "oak-b": TREES["tiny-oak-4"]["style"], "oak-c": TREES["tiny-oak-7"]["style"],
    "great-oak": TREES["large-oak-1"]["style"], "willow": TREES["willow-3"]["style"],
    "cottage": {"kind": "house", "library": COTTAGE}, "hall": tall_cottage(),
    "sarsen": {"kind": "boulder", "form": "round", "size": 2, "height": 0.9, "rock": cell([STONE, ANDESITE, COBBLE], 2, 33)},
    "fold": fold(), "bales": bales(), "web": bleaching(),
    **{f"tenter-{c}": tenter(c) for c in CLOTH}, **{f"vat-{c}": vat(c) for c in ("madder", "woad", "weld")},
}


def road(identity, points, radius=2.5, wander=2, ends="round"):
    return {"kind": "stroke", "id": identity, "points": [[x + 0.5, z + 0.5] for x, z in points], "radius": radius,
            "style": "solid", "ends": ends, "claimsGround": True, "wander": wander, "wanderLength": 16, "pave": TRACK}


def recipe(identity, style, x, z, turn=0, **fields):
    return {"kind": "recipe", "id": identity, "style": style, "x": x, "z": z, "turn": turn, **fields}


def tree(identity, style, x, z, turn=0):
    return recipe(identity, style, x, z, turn)


def building(identity, x0, z0, x1, z1, front, style="cottage"):
    wing = {"corners": [[x0, z0], [x1, z1]]}
    return {"kind": "house", "id": identity, "style": style, "wings": [wing], "front": front}


WEST, EAST, CROSS = (-33, -57), (33, -57), (0, -68)
props = [
    road("spawn-road", [(-1, -83), CROSS], wander=0),
    road("mill-road", [CROSS, (-10, -68), (-17, -69), (-17, -76)], wander=0, ends="square"),
    road("mill-road-far", [(-34, -72), (-34, -67), WEST], wander=0),
    road("dye-road", [CROSS, (14, -67), (26, -64), EAST]),
    road("west-front", [WEST, (-27, -45), (-22, -34), (-21, -19)], ends="square"),
    road("east-front", [EAST, (28, -45), (22, -34), (21, -19)], ends="square"),
    road("fulling-road", [WEST, (-46, -59), (-60, -59), (-70, -64), (-76, -68)], wander=0),
    road("fleece-road", [EAST, (44, -65), (60, -69), (74, -69), (84, -72)], wander=0),

    {"kind": "fluid", "id": "mill-pond", "shape": "pool", "fluid": "water", "radius": 3, "depth": 3, "level": 12,
     "points": [[-41, -88], [-34, -91], [-24, -91], [-22, -86], [-25, -83], [-33, -84]], "shore": 1, "bank": GRAVEL},
    {"kind": "fluid", "id": "leat", "shape": "channel", "fluid": "water", "radius": 2, "depth": 2, "level": 12, "form": "canal", "shore": 0, "edge": 0,
     "points": [[-25, -86], [-25, -78], [-25, -69], [-23, -63], [-20, -59]], "ends": "round", "bank": GRAVEL},

    building("fulling-mill", -39, -81, -30, -73, "south"),
    building("weaver", -20, -84, -13, -77, "south"),
    building("dyehouse", 15, -90, 26, -82, "south"),
    building("cloth-hall", 33, -88, 41, -78, "west", "hall"),

    recipe("vat-1", "vat-madder", 16, -75), recipe("vat-2", "vat-weld", 22, -75), recipe("vat-3", "vat-woad", 28, -74),
    recipe("bales-yard", "bales", 29, -81), recipe("bales-mill", "bales", -43, -70),

    recipe("tenter-1", "tenter-madder", -34, -25), recipe("tenter-2", "tenter-linen", -35, -30),
    recipe("tenter-3", "tenter-weld", -36, -35), recipe("tenter-4", "tenter-woad", -38, -40),
    recipe("tenter-5", "tenter-russet", 42, -51, 90),
    recipe("web-1", "web", 28, -25), recipe("web-2", "web", 32, -25), recipe("web-3", "web", 36, -27),
    recipe("web-4", "web", -82, -53, 90), recipe("tenter-6", "tenter-linen", -71, -54), recipe("tenter-7", "tenter-madder", -5, -29),
    recipe("tenter-8", "tenter-weld", 6, -33),
    recipe("sheepfold", "fold", 70, -60, 270),

    tree("great-oak", "great-oak", 38, -39),
    tree("oak-1", "oak-a", 85, -62, 90), tree("oak-3", "oak-c", 33, -94, 180),
    tree("oak-4", "oak-a", -42, -50), tree("oak-5", "oak-b", 72, -80), tree("oak-6", "oak-c", -18, -96),
    tree("willow-1", "willow", -45, -83),
    {"kind": "boulder", "id": "sarsen-1", "style": "sarsen", "x": 52, "z": -74},
    {"kind": "boulder", "id": "sarsen-3", "style": "sarsen", "x": 16, "z": -34},
    {"kind": "flora", "id": "turf", "points": [[-90, -118], [92, -118], [92, 0], [-90, 0]],
     "spec": {"coverage": 0.13, "scale": 14, "octaves": 2, "fernShare": 0.05, "flowerShare": 0.12, "flowerScale": 9,
              "tallShare": 0.02}},
]
for seed, prop in enumerate(props):
    prop["seed"] = 100 + seed

refinement = {
    "authors": ["Opus 5.6"], "created": "2026-12-24",
    "themes": themes, "mapTheme": "down", "biome": {"kind": "solid", "id": 1},
    "bendShapes": {"down": {"wander": 2, "step": 9, "seed": 11, "side": "both",
                            "edges": [5, 6, 7, 10, 15, 16, 17, 18, 19, 20, 21, 22, 23, 28, 31, 32, 33]}},
    "modifiers": [{"id": "ram-hill", "op": "ridge", "rise": 23, "wander": 0,
                   "mask": {"areas": [{"kind": "line", "points": [[-10, -121], [10, -121]], "width": 52}]}},
                  {"id": "weaver-site", "op": "level", "top": 14, "inner": 0.8, "outer": 1.2,
                   "mask": {"areas": [{"kind": "polygon", "points": [[-23, -87], [-9, -87], [-9, -73], [-23, -73]]}]}},
                  {"id": "hall-site", "op": "level", "top": 14, "inner": 0.8, "outer": 1.3,
                   "mask": {"areas": [{"kind": "polygon", "points": [[30, -91], [44, -91], [44, -75], [30, -75]]}]}},
                  {"id": "mill-site", "op": "level", "top": 13, "inner": 0.8, "outer": 1.2,
                   "mask": {"areas": [{"kind": "polygon", "points": [[-43, -83], [-29, -83], [-29, -70], [-43, -70]]}]}},
                  {"id": "oak-knoll", "op": "mound", "rise": 3, "power": 0.9,
                   "mask": {"areas": [{"kind": "ellipse", "at": [39, -39], "rx": 13, "rz": 12}]}},
                  {"id": "tenter-knoll", "op": "mound", "rise": 3, "power": 0.9,
                   "mask": {"areas": [{"kind": "ellipse", "at": [-44, -47], "rx": 12, "rz": 14}]}},
                  *(marker for marker, _ in patches)],
    "things": [{"id": "loft", "kind": "object", "name": "Drying loft"},
               {"id": "wheel", "kind": "object", "name": "Mill wheel"},
               {"id": "bridge", "kind": "object", "name": "Packhorse bridge"}],
    "addLayers": loft_layers() + layers_of("wheel", wheel(), -27, 11, -78) + layers_of("bridge", bridge(), -25, 13, -68),
    "roomStyles": {"spawn": {"library": COTTAGE},
                   "wool": {"library": COTTAGE}},
    "dressing": {"styles": styles, "props": props},
}

places = {"verdict": "proposed", "area": [-90, -120, 90, 120], "places": [
    {"id": "tenter-ground", "name": "Tenter ground: frames of drying cloth, the cover before the west lane",
     "shape": "rectangle", "points": [[-44, -44], [-26, -20]]},
    {"id": "bleach-field", "name": "Bleach field under the great oak: open turf before the east lane",
     "shape": "rectangle", "points": [[24, -48], [46, -20]]},
    {"id": "old-chalk-pit", "name": "Chalk pit dug through to the void: every way in goes round it",
     "shape": "rectangle", "points": [[-16, -62], [16, -40]]},
    {"id": "dyers-green", "name": "Dyers' green: spawn hall, dyehouse, cloth hall and vats",
     "shape": "rectangle", "points": [[-20, -96], [42, -65]]},
    {"id": "mill-reach", "name": "Mill reach: pond, wheel, leat and the packhorse bridge the defence crosses",
     "shape": "rectangle", "points": [[-46, -92], [-20, -58]]},
    {"id": "ram-hill", "name": "Ram hill: the chalk ram that names the home side from the middle",
     "shape": "rectangle", "points": [[-24, -119], [24, -97]]},
    {"id": "fulling-head", "name": "Fulling head: wool room in a corner behind the race wall",
     "shape": "rectangle", "points": [[-88, -74], [-62, -48]]},
    {"id": "fleece-head", "name": "Fleece head: wool room in a corner behind the drove wall, a sheepfold before it",
     "shape": "rectangle", "points": [[66, -84], [90, -56]]},
    {"id": "drying-loft", "name": "Drying loft on the stack: a floor to hold over the strait",
     "shape": "rectangle", "points": [[-11, -6], [11, 6]]},
]}

write("layout", layout)
write("intent", intent)
write("refinement", refinement)
write("places", places)
