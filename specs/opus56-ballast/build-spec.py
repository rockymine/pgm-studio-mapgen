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
from spec_helpers import both_teams, bands, between, cell, kinds, line, oval, piece, solid  # noqa: E402

FRONT, LEVEL, ARM, ISLE = 12, 14, 16, 16                                                    # top courses: the front, the field, the arm, the small island
HANGAR, GAS, SPAWN, MAST = (43, 124), (68, 76), (-22, 83), (-4, 27)
WALL, CEILING = 17, 40


# ---------------------------------------------------------------- the ground

FIELD = [(17, 53), (34, 62), (34, 91), (13, 88), (10, 106), (11, 115), (54, 115), (54, 134), (10, 134), (4, 128), (-16, 118), (-13, 98), (-32, 90), (-27, 71),
         (-39, 50), (-28, 23), (28, 8)]
HOLE = [(-13, 55), (1, 57), (1, 66), (-11, 67)]
ISLAND = [(52, 62), (57, 62), (57, 67), (78, 67), (78, 86), (57, 86), (57, 91), (52, 91)]
MIDDLE = [(-28, 23), (28, 8), (28, -23), (-28, -8)]                                         # the zone between the fronts: its corners are the corners of the two front lines
STRAIT = [(34, 62), (52, 62), (52, 91), (34, 91)]                                           # the zone to the small island, from edge to edge
BANK = ((-31, 50), (-25, 40))


def from_line(x, z, a, b):
    t = max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))
    return math.dist((x, z), (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))


def ground(x, z):
    top = between(z, [(36, FRONT), (42, LEVEL), (97, LEVEL), (105, ARM)])
    return max(top, between(from_line(x, z, *BANK), [(1.5, 17), (7, FRONT)]))


points = [[x, z, round(ground(x, z) + 1, 2)] for x in range(-42, 61, 3) for z in range(3, 144, 3)]
corners = lambda ring: [list(at) for at in ring]
land = [{"id": "field", "type": "polygon", "operation": "add", "floor": 0, "theme": "deck", "points": points, "vertices": corners(FIELD)},
        {"id": "hole", "type": "polygon", "operation": "subtract", "vertices": corners(HOLE)},
        {"id": "isle", "type": "polygon", "operation": "add", "floor": 0, "height": ISLE + 1, "theme": "deck", "vertices": corners(ISLAND)}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": land, "groups": [{"id": "side", "name": "Side", "mirrors": True, "shapeIds": [shape["id"] for shape in land]}]}}]}


# ---------------------------------------------------------------- paint

GRASS, STONE, SLAB, SMOOTH, DEEP, WHITE, YELLOW, BLACK = solid(2), solid(98), solid(43, 8), solid(1, 6), solid(168, 2), solid(155), solid(159, 4), solid(159, 15)
FACE = bands("height", (DEEP, 2), (SMOOTH, 4), (SLAB, 1), (SMOOTH, 3), (DEEP, 1), (WHITE, 40))


def kerbed(material):
    """`material` behind a kerb: one white block along every brink, and none on a step inside the land."""
    return bands("inward", (WHITE, 1), (material, 200))


THEMES = {"deck": theme_rules(solid(1), FACE, kerbed(GRASS), 1)}
TOP = {"kind": "depth", "to": 1}
ROAD = cell(7, 3, solid(1, 5), solid(1, 5), solid(13), solid(1), solid(1, 6))
SOME = lambda seed, share, size=4: {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": 0, "to": share}


def laid(name, material, outline, *masks):
    return {"id": name, "material": material, "outline": outline, "masks": [TOP, *masks]}


def way(name, radius, *points, seed=1):
    """A worn road through the turf: its edge wanders."""
    return laid(name, kerbed(ROAD), line(radius, *points, rough={"cell": 6, "share": .22, "seed": seed}))


def yard(name, x, z, r, seed=1):
    ring = [(math.tau * k / 32, 1 + .13 * math.sin(3 * math.tau * k / 32 + seed) + .08 * math.sin(5 * math.tau * k / 32 + seed)) for k in range(32)]
    return laid(name, kerbed(ROAD), {"type": "polygon", "vertices": [[round(x + .5 + r * f * math.cos(a), 2), round(z + .5 + r * f * math.sin(a), 2)] for a, f in ring]})


def floor(name, material, x0, z0, x1, z1):
    return laid(name, material, {"type": "rectangle", "min_x": x0, "max_x": x1, "min_z": z0, "max_z": z1})


paint = [
    laid("clover", kerbed(solid(3, 1)), {"type": "rectangle", "min_x": -45, "max_x": 85, "min_z": 3, "max_z": 142}, SOME(9, .14)),
    laid("bank", kerbed(GRASS), line(7, *BANK), {"kind": "blocks", "of": "field"}),
    way("road-main", 3, (13, 14), (10, 28), (8, 42), (9, 57), (6, 74), (3, 90), (-1, 104), (3, 116), (12, 123), (31, 124)),
    way("road-home", 2.6, (-17, 22), (-15, 36), (-18, 50), (-17, 64), (-12, 76), (-11, 84), (4, 86), seed=2), way("road-front", 2.4, (-18, 24), (-4, 17), (12, 14), seed=3),
    way("road-strait", 2.4, (6, 77), (18, 77), (33, 76), seed=4), way("road-plane", 2, (9, 58), (16, 65), seed=5),
    yard("berth", *MAST, 9, 2), yard("forecourt", -10, 83, 6.5, 4), yard("bend", 1, 112, 6, 1), yard("dock", 54, 76, 6.5, 3),
    floor("hangar-floor", SLAB, HANGAR[0] - 11, HANGAR[1] - 9, HANGAR[0] + 11, HANGAR[1] + 10), laid("gas-floor", DEEP, oval(*GAS, 8)), floor("hall-floor", solid(5, 2), SPAWN[0] - 5, SPAWN[1] - 7, SPAWN[0] + 9, SPAWN[1] + 8),
]


# ---------------------------------------------------------------- what stands on it

pieces = [
    piece("hangar", *HANGAR, turn=270, **{"for": "wool-red-orange"}), piece("gasholder", *GAS, turn=270, **{"for": "wool-red-cyan"}), piece("terminal", *SPAWN, turn=90, **{"for": "spawn-red"}),
    piece("mast", *MAST), piece("airship", MAST[0], MAST[1] + 41, height={"at": 45}),
    piece("winch-front", -4, 42, "winch"), piece("winch-back", -4, 73, "winch", turn=180),
    piece("scale-one", -20, 71, "scale", height={"at": LEVEL + 1}), piece("scale-two", -12, 93, "scale", height={"at": LEVEL + 1}),
    piece("plane", 24, 67, "biplane", turn=270), piece("shed", 22, 85), piece("tanker", 3, 71), piece("cart", -24, 65), piece("cart-hangar", 5, 107, "cart", turn=90),
    piece("windsock", 20, 16), piece("light-one", 5, 16, "searchlight"), piece("light-two", -21, 32, "searchlight"),
    *[piece(f"bags-{n}", x, z, kind, turn=turn) for n, (x, z, kind, turn) in enumerate(((-11, 45, "bags", 0), (12, 44, "bags", 0), (-23, 54, "bags", 90), (4, 50, "bags", 90), (7, 95, "bags", 0), (-9, 106, "bags", 0), (6, 121, "bags", 90)))],
    *[piece(f"drums-{n}", x, z, "drums") for n, (x, z) in enumerate(((30, 82), (11, 131), (-5, 100)))],
    *[piece(f"lamp-{n}", x, z, "lamp") for n, (x, z) in enumerate(((14, 50), (-22, 45), (8, 100), (-11, 100), (13, 29), (54, 64), (54, 88)))],
    *[piece(f"poplar-{n}", x, z, "poplar" if n % 2 else "poplar-low", turn=(n * 3 + n // 4) % 4 * 90) for n, (x, z) in enumerate(((-31, 50), (-28, 45), (-25, 40), (-12, 114), (-5, 120), (2, 124), (15, 41), (17, 34)))],
    *[piece(f"cloud-{n}", x, z, f"cloud-{n % 3}", turn=turn, height={"at": y}) for n, (x, z, y, turn) in enumerate(((-74, 62, 6, 0), (-58, 118, 14, 90), (96, 34, 4, 0), (96, 124, 10, 90), (20, 162, 7, 0)))],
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
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 270, "protection": [box(sx - 6, sz - 8, sx + 10, sz + 9)], "house": {"wings": [{"corners": [[sx - 5, sz - 7], [sx + 8, sz + 7]]}], "style": None}, "doors": [{"edge": "east"}]}],
    "wools": both_teams([room("orange", (hx - 14, hz - 9, hx + 11, hz + 10), [[hx - 11, hz - 9], [hx + 10, hz + 9]], "west", (-20, 71), (hx + 1, hz), [[19, 6], [19, 12]]),
              room("cyan", (gx - 11, gz - 9, gx + 10, gz + 10), [[gx - 9, gz - 8], [gx + 8, gz + 8]], "west", (-12, 93), (gx + 1, gz), [[15, 5], [15, 11]])], ("lime", "magenta")),
    "walls": [{"points": [[WALL, 115], [WALL, 134]]}],
    "chests": [{"x": WALL - 2, "z": z, "turn": 270} for z in (118, 130)],
    "build": {"maxHeight": CEILING, "areas": [{"points": corners(MIDDLE)}, {"points": corners(STRAIT)}]},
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
