#!/usr/bin/env python3
"""Ballast: capture the wool on two harbours for airships, half turned about 0, 0.

Red holds the south. The land follows a layout Michael drew: a wide field with a hole in it, a long arm behind it and one small island beside it. The
field is a raised deck of concrete with turf between the taxiways. An airship lies at its mast over the hole. The hangar at the end of the arm keeps one
wool and the gasholder on the island the other. A wool is ballast: it hangs on the scale before the terminal of the crew that takes it.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import made  # noqa: E402
from paint_rules import AIR, theme_rules  # noqa: E402
from spec_helpers import bands, between, cell, kinds, line, oval, piece, solid  # noqa: E402

FRONT, LEVEL, ARM, ISLE = 12, 14, 16, 16                                                    # top courses: the front, the field, the arm, the small island
HANGAR, GAS, SPAWN, MAST = (42, 125), (64, 82), (-22, 83), (-4, 27)
WALL, CEILING = 20, 40


# ---------------------------------------------------------------- the ground

FIELD = [(17, 53), (36, 53), (35, 73), (26, 89), (13, 87), (10, 106), (15, 109), (26, 109), (38, 113), (55, 115), (53, 139), (31, 137), (26, 132), (15, 132), (6, 128), (-16, 118), (-13, 98), (-32, 90), (-27, 71),
         (-39, 50), (-28, 33), (-4, 14), (27, 22)]
HOLE = [(-13, 55), (1, 57), (1, 66), (-11, 67)]
ISLAND = [(54, 75), (50, 89), (71, 95), (78, 76), (67, 68)]
BANK = ((-31, 50), (-25, 40))


def from_line(x, z, a, b):
    t = max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))
    return math.dist((x, z), (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))


def ground(x, z):
    top = between(z, [(36, FRONT), (42, LEVEL), (97, LEVEL), (105, ARM)])
    return max(top, between(from_line(x, z, *BANK), [(1.5, 17), (5, FRONT)]))


points = [[x, z, round(ground(x, z) + 1, 2)] for x in range(-42, 61, 3) for z in range(12, 144, 3)]
corners = lambda ring: [list(at) for at in ring]
land = [{"id": "field", "type": "polygon", "operation": "add", "floor": 0, "theme": "deck", "points": points, "vertices": corners(FIELD)},
        {"id": "hole", "type": "polygon", "operation": "subtract", "vertices": corners(HOLE)},
        {"id": "isle", "type": "polygon", "operation": "add", "floor": 0, "height": ISLE + 1, "theme": "deck", "vertices": corners(ISLAND)}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": land, "groups": [{"id": "side", "name": "Side", "mirrors": True, "shapeIds": [shape["id"] for shape in land]}]}}]}


# ---------------------------------------------------------------- paint

GRASS, STONE, SLAB, SMOOTH, DEEP, WHITE, YELLOW, BLACK = solid(2), solid(98), solid(43, 8), solid(1, 6), solid(168, 2), solid(155), solid(159, 4), solid(159, 15)
FACE = bands("height", (DEEP, 2), (SMOOTH, 4), (SLAB, 1), (SMOOTH, 3), (DEEP, 1), (WHITE, 40))
THEMES = {"deck": theme_rules(solid(1), FACE, bands("depth", (GRASS, 1), (solid(3), 2)), 3, rim=WHITE)}
TOP = {"kind": "depth", "to": 1}
FLAGS = {"kind": "checker", "size": 5, "even": SLAB, "odd": SMOOTH}
HAZARD = {"kind": "checker", "size": 1, "even": YELLOW, "odd": BLACK}


def laid(name, material, outline, *masks, **rest):
    return {"id": name, "material": material, "outline": outline, "masks": [TOP, *masks], **rest}


def patch(name, material, *ring):
    return laid(name, material, {"type": "polygon", "vertices": corners(ring)})


INNER = {**AIR, "within": 1.5, "not": True}
paint = [
    laid("clover", solid(3, 1), {"type": "rectangle", "min_x": -45, "max_x": 85, "min_z": 10, "max_z": 142}, {"kind": "cell", "seed": 9, "cellSize": 4, "jitter": 1, "warp": 1, "rise": 0, "to": .12}, INNER),
    patch("apron", FLAGS, (-19, 34), (12, 34), (12, 55), (32, 56), (32, 70), (24, 76), (11, 76), (8, 102), (16, 112), (32, 116), (32, 134), (24, 129), (15, 129), (-6, 118), (-9, 94), (-16, 92), (-16, 74), (-18, 68), (-20, 58), (-21, 46)),
    laid("bank", GRASS, line(5.5, *BANK), {"kind": "blocks", "of": "field"}), laid("bank-clover", solid(3, 1), line(4, *BANK), {"kind": "cell", "seed": 4, "cellSize": 3, "jitter": 1, "warp": 1, "rise": 0, "to": .2}),
    laid("berth", FLAGS, oval(*MAST, 12), INNER), laid("berth-ring", WHITE, oval(*MAST, 10.5), INNER), laid("berth-inner", FLAGS, oval(*MAST, 9)),
    laid("isle-floor", FLAGS, oval(*GAS, 10.5), INNER), laid("isle-step", FLAGS, {"type": "rectangle", "min_x": 52, "max_x": 58, "min_z": 78, "max_z": 87}, INNER),
    laid("line-main", YELLOW, line(.5, (6, 36), (6, 80), (0, 104), (16, 121), (31, 125))), laid("line-home", YELLOW, line(.5, (-13, 83), (5, 83))), laid("line-east", YELLOW, line(.5, (6, 63), (17, 63))),
    laid("line-west", YELLOW, line(.5, (-4, 38), (-17, 46), (-18, 70), (-8, 83))),
    laid("brink", HAZARD, {"type": "polygon", "vertices": [[-17, 51], [5, 53], [5, 70], [-15, 71]]}, {**AIR, "within": 1.5}),
    laid("hangar-floor", {"kind": "checker", "size": 2, "even": solid(43, 8), "odd": solid(98)}, {"type": "rectangle", "min_x": HANGAR[0] - 11, "max_x": HANGAR[0] + 11, "min_z": HANGAR[1] - 9, "max_z": HANGAR[1] + 10}),
    laid("gas-floor", {"kind": "checker", "size": 1, "even": solid(168, 1), "odd": solid(168, 2)}, oval(*GAS, 8)),
    laid("hall-floor", {"kind": "checker", "size": 1, "even": WHITE, "odd": solid(168, 1)}, {"type": "rectangle", "min_x": SPAWN[0] - 5, "max_x": SPAWN[0] + 9, "min_z": SPAWN[1] - 7, "max_z": SPAWN[1] + 8}),
]


# ---------------------------------------------------------------- what stands on it

pieces = [
    piece("hangar", *HANGAR, turn=270, **{"for": "wool-red-orange"}), piece("gasholder", *GAS, turn=270, **{"for": "wool-red-cyan"}), piece("terminal", *SPAWN, turn=90, **{"for": "spawn-red"}),
    piece("mast", *MAST), piece("airship", MAST[0], MAST[1] + 41, height={"at": 45}),
    piece("winch-front", -4, 42, "winch"), piece("winch-back", -4, 73, "winch", turn=180),
    piece("scale-one", -20, 71, "scale", height={"at": LEVEL + 1}), piece("scale-two", -12, 93, "scale", height={"at": LEVEL + 1}),
    piece("plane", 26, 62, "biplane", turn=270), piece("shed", 19, 82), piece("tanker", 12, 71, turn=0), piece("cart", -24, 65), piece("cart-hangar", 13, 111, "cart", turn=90),
    piece("windsock", 22, 28), piece("light-one", 14, 24, "searchlight"), piece("light-two", -20, 32, "searchlight"),
    *[piece(f"bags-{n}", x, z, kind, turn=turn) for n, (x, z, kind, turn) in enumerate(((-14, 45, "bags", 0), (10, 45, "bags-long", 0), (-22, 54, "bags", 90), (12, 52, "bags", 90), (2, 96, "bags", 0), (-10, 108, "bags", 0), (8, 118, "bags", 90), (14, 124, "bags", 90)))],
    *[piece(f"drums-{n}", x, z, "drums") for n, (x, z) in enumerate(((27, 78), (8, 90)))],
    *[piece(f"lamp-{n}", x, z, "lamp") for n, (x, z) in enumerate(((13, 50), (-21, 47), (9, 100), (-12, 100)))],
    *[piece(f"poplar-{n}", x, z, "poplar" if n % 2 else "poplar-low", turn=(n * 3 + n // 4) % 4 * 90) for n, (x, z) in enumerate(((-31, 50), (-28, 45), (-25, 40), (-12, 114), (-4, 119), (4, 124), (17, 42), (20, 34)))],
    *[piece(f"cloud-{n}", x, z, f"cloud-{n % 3}", turn=turn, height={"at": y}) for n, (x, z, y, turn) in enumerate(((-74, 62, 6, 0), (-58, 118, 14, 90), (92, 34, 4, 0), (92, 128, 10, 90), (20, 162, 7, 0)))],
    {"id": "stand-plane", "kind": "object", "recipe": "watch-plane", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "buoy", "for": "goal marker", "paint": "colour"},
    {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "colour"}]
styles = made.ALL
placement = [{"id": rule, "for": [entry["id"] for entry in pieces if entry["id"].startswith("cloud")], "masks": []} for rule in ("piece over ground", "piece held", "piece meets by face")] + [{"id": "piece held", "for": ["airship"], "masks": []}, {"id": "piece meets by face", "for": ["airship", "mast"], "masks": []}, {"id": "piece keeps clear", "for": ["scale-one", "scale-two", "gasholder"], "masks": []},
             {"id": "piece off object", "for": ["airship", "mast", "winch-front", "winch-back"], "masks": []}]


# ---------------------------------------------------------------- how it is played

def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


def room(colour, zone, corners, door, prize, spot, chests):
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [box(*zone)], "spawn": {"x": spot[0], "z": spot[1]},
            "house": {"wings": [{"corners": corners}], "style": None, "chests": chests}, "doors": [{"edge": door}], "monuments": [{"team": "blue", "x": -prize[0] - 1, "z": -prize[1] - 1, "height": {"at": LEVEL + 2}}]}


TEAMED = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}
hx, hz = HANGAR
gx, gz = GAS
sx, sz = SPAWN
WORN = {"unbreakable": True, "enchantments": [{"name": "projectile protection", "level": 1}]}
KIT = {"id": "spawn-kit", "clear": True, "items": [
    {"slot": 0, "material": "stone sword", "unbreakable": True}, {"slot": 1, "material": "bow", "unbreakable": True, "enchantments": [{"name": "infinity", "level": 1}]},
    {"slot": 2, "material": "iron pickaxe", "unbreakable": True}, {"slot": 3, "material": "iron axe", "unbreakable": True}, {"slot": 4, "material": "wood", "amount": 64}, {"slot": 5, "material": "stained clay", "amount": 64, "teamColor": True},
    {"slot": 6, "material": "shears", "unbreakable": True}, {"slot": 8, "material": "golden apple"}, {"slot": 28, "material": "arrow"}],
    "helmet": {"material": "leather helmet", "teamColor": True, **WORN}, "chestplate": {"material": "iron chestplate", **WORN}, "leggings": {"material": "leather leggings", "teamColor": True, **WORN},
    "boots": {"material": "iron boots", **WORN}, "effects": [{"type": "damage resistance", "duration": "5s", "amplifier": 100}]}
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "kits": [KIT], "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx, "z": sz, "turn": 270, "protection": [box(sx - 6, sz - 8, sx + 10, sz + 9)], "house": {"wings": [{"corners": [[sx - 5, sz - 7], [sx + 8, sz + 7]]}], "style": None}, "doors": [{"edge": "east"}]}],
    "wools": [room("orange", (hx - 13, hz - 10, hx + 12, hz + 11), [[hx - 11, hz - 9], [hx + 10, hz + 9]], "west", (-20, 71), (hx + 1, hz), [[19, 6], [19, 12]]),
              room("cyan", (gx - 11, gz - 10, gx + 11, gz + 11), [[gx - 9, gz - 8], [gx + 8, gz + 8]], "west", (-12, 93), (gx + 1, gz), [[15, 5], [15, 11]])],
    "walls": [{"points": [[WALL, 109], [WALL, 132]]}],
    "chests": [{"x": WALL - 2, "z": z, "turn": 270} for z in (113, 128)],
    "build": {"maxHeight": CEILING, "areas": [box(-28, -32, 28, 32), {"points": [[26, 62], [38, 62], [38, 75], [55, 75], [55, 93], [26, 93]]}]},
    "observer": {"x": 74, "z": 0, "height": {"at": 34}, "turn": 90, "head": made.CLAUDE, "signHolders": [{"x": 69, "z": -3, "turn": 90}, {"x": 69, "z": 3, "turn": 90}]},
    "gamemodes": ["ctw"], "meta": {"name": "Ballast"},
}
CLOTHED = ("airship", "mast", "hangar", "gasholder", "terminal", "plane", "shed", "tanker", "windsock")
paint += [{"id": f"cloth-{name}", "material": TEAMED, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in CLOTHED]
refinement = {
    "themes": THEMES, "mapTheme": "deck", "biome": {"kind": "solid", "id": 1}, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"colour": [{"id": "cloth in colour", "material": TEAMED, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": kinds([{"kind": None, **entry} for entry in pieces], styles), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-31",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
