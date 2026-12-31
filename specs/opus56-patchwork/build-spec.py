#!/usr/bin/env python3
"""Patchwork: capture the wool on a quilt, half turned about 0, 0.

Red holds the south. The whole land is laid of patches, 4 by 4, 4 by 8 and 8 by 8 blocks, and every lane is 12 blocks wide. A small ring round a hole is
the home of a team; one wool lies in a ball of yarn on an island in the west, one in a pincushion on an island in the east. Every pattern is drawn block by block.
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
from paint_rules import theme_rules  # noqa: E402
from spec_helpers import both_teams, bands, kinds, piece, solid, tile  # noqa: E402

CELL, CEILING = 4, 35                                                                       # the side of the smallest patch, the build height
BOX, YARN, CUSHION, BOBBINS = (10, 66), (-38, 42), (38, 54), ((2, 57, 16), (17, 57, 16))


# ---------------------------------------------------------------- the patches

# A row is three cells across the lane and one or two along it, and its patches are (across, along, width, length, raised).
ROWS = {"A": (2, ((0, 0, 2, 2, 0), (2, 0, 1, 2, 1))), "B": (2, ((0, 0, 1, 2, 1), (1, 0, 2, 2, 0))), "C": (1, ((0, 0, 2, 1, 0), (2, 0, 1, 1, 2))), "D": (1, ((0, 0, 1, 1, 2), (1, 0, 2, 1, 0))),
        "E": (1, ((0, 0, 1, 1, 0), (1, 0, 1, 1, 0), (2, 0, 1, 1, 0))), "F": (3, tuple((a, b, 1, 1, 0) for a in range(3) for b in range(3)))}
# A lane is (corner cell x, corner cell z, the axis it runs along, its rows, the top course of each row).
LANES = {"front": (-5, 3, "x", "AEBAEB", (12, 12, 12, 12, 12, 12)), "west": (-5, 6, "z", "BCAE", (13, 13, 14, 14)), "east": (2, 6, "z", "AEBD", (13, 13, 14, 14)), "hub": (-5, 12, "x", "AEBBEB", (14,) * 6),
         "stub": (1, 15, "z", "F", (14,)), "yarn-way": (-11, 12, "x", "BE", (14, 14)), "yarn-room": (-11, 9, "z", "F", (14,)),
         "pin-way": (8, 3, "z", "BEACBE", (12, 12, 12, 13, 13, 14)), "pin-room": (8, 12, "z", "F", (14,))}


def patches():
    out = []
    for name, (cx, cz, axis, rows, tops) in LANES.items():
        along = 0
        for row, top in zip(rows, tops):
            length, laid = ROWS[row]
            for a, b, wide, long, up in laid:
                x, z, w, d = (cx + along + b, cz + a, long, wide) if axis == "x" else (cx + a, cz + along + b, wide, long)
                out.append((name, x * CELL, z * CELL, w * CELL, d * CELL, top + up))
            along += length
    return out


PATCHES = [patch[1:] for patch in patches()]
LANE_OF = [patch[0] for patch in patches()]
LAND = {(x + u, z + v): (n, u, v) for n, (x, z, w, d, _) in enumerate(PATCHES) for u in range(w) for v in range(d)}
BRINK = {(x, z) for x, z in LAND if any((x + a, z + b) not in LAND for a in (-1, 0, 1) for b in (-1, 0, 1))}
land = [{"id": f"patch-{n}", "type": "rectangle", "operation": "add", "min_x": x, "max_x": x + w, "min_z": z, "max_z": z + d, "floor": 0, "height": top + 1, "theme": "quilt"} for n, (x, z, w, d, top) in enumerate(PATCHES)]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": land, "groups": [{"id": "quilt", "name": "Quilt", "mirrors": True, "shapeIds": [shape["id"] for shape in land]}]}}]}


# ---------------------------------------------------------------- the patterns

WHITE, SKY, YELLOW, LIME, PINK, CREAM = solid(35), solid(35, 3), solid(35, 4), solid(35, 5), solid(35, 6), solid(24, 2)
FAMILIES = ("pink", "sky", "yellow", "lime")


def rings(u, v, w, d):
    return min(u, v, w - 1 - u, d - 1 - v) % 2


def stripes(u, v, w, d):
    return (u if w >= d else v) % 2


def pinwheel(u, v, w, d):
    """Triangles that turn about the middle of the square."""
    half = w // 2
    p, q = u % half, v % half
    return 0 if ((p > q) if (u < half) == (v < half) else (p + q < half - 1)) else 1


def diamond(u, v, w, d):
    far = abs(u - (w - 1) / 2) + abs(v - (d - 1) / 2)
    return 0 if far < 2 or 3 < far else 1


def nine(u, v, w, d):
    """Nine squares, two blocks to a side, in turns."""
    return (u // 2 + v // 2) % 2


def zigzag(u, v, w, d):
    a, b = (u, v) if w >= d else (v, u)
    return (a // 2 + b) % 2


def patch(u, v, w, d, n):
    """0 for the patch's own colour, 1 for white: a frame of the colour round a motif."""
    if u in (0, w - 1) or v in (0, d - 1):
        return 0
    if w == d == 4:
        return 1
    motif = (pinwheel, diamond, nine, rings)[n % 4] if w == d else (zigzag, stripes, rings)[n % 3]
    return motif(u - 1, v - 1, w - 2, d - 2) if motif is rings else 1 - motif(u - 1, v - 1, w - 2, d - 2)


ROOMS = {"stub": "sky", "yarn-room": "pink", "pin-room": "yellow"}                          # rings two blocks wide, the same on all four sides
colours = {}
for (x, z), (n, u, v) in LAND.items():
    px, pz, w, d, _ = PATCHES[n]
    name, tone = LANE_OF[n], FAMILIES[(px // CELL + 2 * (pz // CELL) + (w * d == 32)) % 4]
    if name in ROOMS:
        cx, cz = LANES[name][0] * CELL, LANES[name][1] * CELL
        a, b = x - cx, z - cz
        tone, white = ROOMS[name], min(a, b, 11 - a, 11 - b) // 2 % 2
    else:
        white = patch(u, v, w, d, n)
    colours.setdefault("white" if white else tone, set()).add((x, z))
TOP = [{"kind": "depth", "to": 1}]
TEAMED = {"kind": "teamTint", "blockId": 35, "neutral": WHITE}
SHADED = {"kind": "teamTint", "blockId": 159, "neutral": solid(159)}
STITCH = {(x, z) for x, z in BRINK if (x + z) % 4 == 0}
paint = [{"id": f"cloth-{name}", "material": {"pink": PINK, "white": WHITE, "yellow": YELLOW, "sky": SKY, "lime": LIME}[name], "outline": tile(blocks), "masks": TOP} for name, blocks in colours.items()]
paint += [{"id": "binding", "material": TEAMED, "outline": tile(BRINK - STITCH), "masks": TOP}, {"id": "stitches", "material": WHITE, "outline": tile(STITCH), "masks": TOP}]
FOLDS = bands("height", (PINK, 2), (WHITE, 1), (SKY, 2), (WHITE, 1), (YELLOW, 2), (WHITE, 1), (LIME, 2), (WHITE, 1), (PINK, 2), (WHITE, 40))
THEMES = {"quilt": theme_rules(CREAM, FOLDS, WHITE, 1)}


# ---------------------------------------------------------------- what stands on it

pieces = [
    piece("sewing-box", *BOX, **{"for": "spawn-red"}), piece("yarn", YARN[0] - 1, YARN[1] - 1, turn=180, **{"for": "wool-red-purple"}), piece("pincushion", *CUSHION, **{"for": "wool-red-orange"}),
    *[piece(f"bobbin-{n}", x, z, "bobbin") for n, (x, z, _) in enumerate(BOBBINS)],
    piece("scissors", 0, 36, height={"at": 3}),
    piece("spool-front", -14, 17, "spool-pink"), piece("spool-hub", -14, 53, "spool-sky"), piece("spool-east", 13, 30, "spool-yellow"), piece("spool-pins", 37, 29, "spool-pink"),
    piece("thimble-front", 6, 17, "thimble"), piece("buttons-west", -15, 39, "buttons"), piece("button-front", -3, 20, "button-yellow"), piece("button-pins", 39, 18, "button-pink"),
    piece("pin-hub", -2, 51, "pin-yellow"), piece("pin-front", 17, 14, "pin-lime"), piece("pin-west", -18, 27, "pin-yellow"), piece("pin-east", 42, 28, "pin-lime"),
    {"id": "stand-cat", "kind": "object", "recipe": "cat", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "marker", "for": "goal marker", "paint": "colour"},
    {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "colour"},
]
styles = made.ALL
placement = [{"id": rule, "for": ["scissors"], "masks": []} for rule in ("piece over ground", "piece held", "piece meets by face", "piece keeps clear")] + [
    {"id": "piece keeps clear", "for": ["bobbin-0", "bobbin-1"], "masks": []}, {"id": "observer floor level", "for": ["observer"]}]


# ---------------------------------------------------------------- how it is played

def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


def room(colour, at, door, prize, chests):
    """A wool room twelve blocks square, its building ten."""
    x, z = at
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [box(x - 6, z - 6, x + 6, z + 6)], "spawn": {"x": x, "z": z},
            "house": {"wings": [{"corners": [[x - 5, z - 5], [x + 4, z + 4]]}], "style": None, "chests": chests}, "doors": [{"edge": door}], "monuments": [{"team": "blue", "x": -prize[0] - 1, "z": -prize[1] - 1, "height": {"at": prize[2]}}]}


sx, sz = BOX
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
    "maxPlayers": 16,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 180, "protection": [box(sx - 6, sz - 6, sx + 6, sz + 6)], "house": {"wings": [{"corners": [[sx - 5, sz - 5], [sx + 4, sz + 4]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "wools": both_teams([room("purple", YARN, "south", BOBBINS[0], [[3, 3], [6, 3]]), room("orange", CUSHION, "north", BOBBINS[1], [[3, 6], [6, 6]])], ("cyan", "green")),
    "chests": [],
    "build": {"maxHeight": CEILING, "areas": [box(-20, -12, 20, 12), box(20, 12, 32, 24), box(20, 28, 32, 40), box(-32, 48, -20, 60)]},
    "observer": {"x": 0, "z": 0, "height": {"at": 40}, "turn": 90, "head": made.CLAUDE, "signHolders": [{"x": -5, "z": -3, "turn": 90}, {"x": -5, "z": 3, "turn": 90}]},
    "gamemodes": ["ctw"], "meta": {"name": "Patchwork"},
}
CLOTHED = ("sewing-box", "yarn", "pincushion")
paint += [{"id": f"{part}-{name}", "material": material, "masks": [{"kind": "blocks", "of": name, "parts": [part]}]} for name in CLOTHED for part, material in (("cloth", TEAMED), ("shade", SHADED)) if (name, part) not in (("sewing-box", "shade"),)]
refinement = {
    "themes": THEMES, "mapTheme": "quilt", "biome": {"kind": "solid", "id": 1}, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"colour": [{"id": "cloth in colour", "material": TEAMED, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": kinds([{"kind": None, **entry} for entry in pieces], styles), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-31",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
