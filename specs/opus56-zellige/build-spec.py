#!/usr/bin/env python3
"""Zellige: let the lava run out of the other side's lantern, two courts of tiles half turned about 0, 0.

Red holds the south. The land is laid of patches, 4 by 4, 4 by 8 and 8 by 8 blocks, and every lane is 12 blocks wide. A lantern full of lava hangs over a
hole in the middle of the court; the spawn lies beside it, and two terraces with holes of their own lead round to the front.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import made  # noqa: E402
from paint_rules import theme_rules  # noqa: E402
from spec_helpers import bands, kinds, piece, solid, tile  # noqa: E402

CELL, CEILING = 4, 35                                                                       # the side of the smallest patch, the build height
SPAWN, CORE = (38, 66), (2, 42)


# ---------------------------------------------------------------- the patches

# A row is three cells across the lane and one or two along it, and its patches are (across, along, width, length, raised).
ROWS = {"A": (2, ((0, 0, 2, 2, 0), (2, 0, 1, 2, 1))), "B": (2, ((0, 0, 1, 2, 1), (1, 0, 2, 2, 0))), "C": (1, ((0, 0, 2, 1, 0), (2, 0, 1, 1, 2))), "D": (1, ((0, 0, 1, 1, 2), (1, 0, 2, 1, 0))),
        "E": (1, ((0, 0, 1, 1, 0), (1, 0, 1, 1, 0), (2, 0, 1, 1, 0))), "F": (3, tuple((a, b, 1, 1, 0) for a in range(3) for b in range(3)))}
# A lane is (corner cell x, corner cell z, the axis it runs along, its rows, the top course of each row).
LANES = {"front": (-11, 3, "x", "AEBEAEBAEBEAEB", (12,) * 14), "west": (-11, 6, "z", "BCAE", (13, 13, 14, 14)), "join": (-8, 9, "x", "EAE", (13, 13, 12)), "east": (8, 6, "z", "AEBD", (13, 13, 14, 14)),
         "way": (5, 12, "x", "EAEB", (13, 13, 14, 14)), "stub": (8, 15, "z", "F", (14,))}
COURT = (-4, 6)                                                                             # nine cells square, the three by three in the middle a hole


def patches():
    out = []
    for name, (cx, cz, axis, rows, tops) in LANES.items():
        along = 0
        for row, top in zip(rows, tops):
            length, laid = ROWS[row]
            for a, b, wide, long, up in laid:
                x, z, w, d = (cx + along + b, cz + a, long, wide) if axis == "x" else (cx + a, cz + along + b, wide, long)
                out.append((x * CELL, z * CELL, w * CELL, d * CELL, top + up))
            along += length
    cx, cz = COURT
    for east in (0, 1):                                                                     # a corner of the court: a raised square outside, two strips, a small square inside
        for south in (0, 1):
            for a, b, w, d, up in ((0, 0, 2, 2, 1), (2, 0, 1, 2, 0), (0, 2, 2, 1, 0), (2, 2, 1, 1, 0)):
                out.append(((cx + (9 - a - w if east else a)) * CELL, (cz + (9 - b - d if south else b)) * CELL, w * CELL, d * CELL, 12 + up))
    out += [((cx + a) * CELL, (cz + b) * CELL, CELL, CELL, 12) for a in range(9) for b in range(9) if (a // 3 == 1) != (b // 3 == 1)]
    return out


PATCHES = patches()
LAND = {(x + u, z + v): (n, u, v) for n, (x, z, w, d, _) in enumerate(PATCHES) for u in range(w) for v in range(d)}
BRINK = {(x, z) for x, z in LAND if any((x + a, z + b) not in LAND for a in (-1, 0, 1) for b in (-1, 0, 1))}
land = [{"id": f"patch-{n}", "type": "rectangle", "operation": "add", "min_x": x, "max_x": x + w, "min_z": z, "max_z": z + d, "floor": 0, "height": top + 1, "theme": "tiles"} for n, (x, z, w, d, top) in enumerate(PATCHES)]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": land, "groups": [{"id": "court", "name": "Court", "mirrors": True, "shapeIds": [shape["id"] for shape in land]}]}}]}


# ---------------------------------------------------------------- the tiles

PLASTER, LAPIS, TEAL, MUSTARD, CLAY, SMOOTH, RUST = solid(155), solid(22), solid(168, 1), solid(159, 4), solid(172), solid(24, 2), solid(159, 1)


def small(u, v, heart):
    """Four blocks square: one colour, a white square in the middle."""
    return "white" if abs(u - 1.5) < 1 and abs(v - 1.5) < 1 else heart


def strip(u, v, w, d, heart):
    """Four by eight blocks: one colour, a white lozenge along it."""
    a, b = (abs(u - 3.5), abs(v - 1.5)) if w > d else (abs(v - 3.5), abs(u - 1.5))
    return "white" if b < 1 and a < 3 or a < 1 else heart


def star(u, v, heart):
    """Eight blocks square: a star of eight points, a square laid over a square on its corner."""
    a, b = abs(u - 3.5), abs(v - 3.5)
    if a + b > 5.5:
        return "teal"
    if max(a, b) < 1:
        return "mustard"
    if a + b < 2.5:
        return "white"
    return heart if a + b < 4.5 or max(a, b) < 3 else "white"


def court(x, z):
    """The court is one picture round the hole: a star of eight points eighteen blocks wide in two lines, on white with a small square at every fourth block."""
    a, b = abs(x - CORE[0] + .5), abs(z - CORE[1] + .5)
    inside = lambda side: max(a, b) < side or a + b < side * 1.42
    if inside(9):
        return "lapis" if not inside(7.6) else "mustard" if a + b < 11 and min(a, b) < 1 else "teal"
    if inside(10):
        return "white"
    if inside(11):
        return "rust"
    return "teal" if x % 4 in (0, 3) and z % 4 in (0, 3) else "white"


colours = {}
for (x, z), (n, u, v) in LAND.items():
    px, pz, w, d, _ = PATCHES[n]
    in_court = 0 <= px // CELL - COURT[0] < 9 and 0 <= pz // CELL - COURT[1] < 9
    if w == d == 8:
        name = star(u, v, "lapis")
    elif in_court:
        name = court(x, z)
    else:
        name = small(u, v, "teal") if w == d else strip(u, v, w, d, ("rust", "mustard")[(px + pz) // 8 % 2])
    colours.setdefault(name, set()).add((x, z))
TOP = [{"kind": "depth", "to": 1}]
TEAMED, SHADED = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, {"kind": "teamTint", "blockId": 159, "neutral": solid(159)}
paint = [{"id": f"tile-{name}", "material": {"white": PLASTER, "lapis": LAPIS, "teal": TEAL, "mustard": MUSTARD, "rust": RUST}[name], "outline": tile(blocks), "masks": TOP} for name, blocks in colours.items()]
paint += [{"id": "kerb", "material": SHADED, "outline": tile(BRINK), "masks": TOP}]
COURSES = bands("height", (CLAY, 2), (SMOOTH, 1), (RUST, 3), (SMOOTH, 1), (CLAY, 2), (LAPIS, 1), (PLASTER, 40))
THEMES = {"tiles": theme_rules(SMOOTH, COURSES, PLASTER, 1)}


# ---------------------------------------------------------------- what stands on it

pieces = [
    piece("pavilion", *SPAWN, **{"for": "spawn-red"}),
    piece("gate-west", -38, 46, "gate"), piece("gate-east", 38, 34, "gate"), piece("gate-front-west", -34, 18, "gate", turn=90), piece("gate-front-east", 34, 18, "gate", turn=90),
    piece("fountain", -12, 56), piece("orange-west", -12, 28, "orange-tree"), piece("orange-east", 16, 28, "orange-tree"), piece("orange-way", 30, 50, "orange-tree"),
    piece("stall-west", -18, 18, "stall"), piece("stall-east", 22, 18, "stall"),
    piece("cypress-one", -6, 18, "cypress"), piece("cypress-two", 10, 18, "cypress"), piece("cypress-west", -34, 34, "cypress"), piece("cypress-east", 42, 30, "cypress"),
    *[piece(f"lamp-{n}", x, z, "lamp") for n, (x, z) in enumerate(((-42, 13), (41, 13), (-42, 27), (-26, 46), (18, 50), (41, 26)))],
    {"id": "stand-carpet", "kind": "object", "recipe": "carpet", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "marker", "for": "goal marker", "paint": "colour"},
    {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "colour"},
]
styles = made.ALL
placement = [{"id": "observer floor level", "for": ["observer"]}]


# ---------------------------------------------------------------- how it is played

def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


sx, sz = SPAWN
WORN = {"unbreakable": True, "enchantments": [{"name": "projectile protection", "level": 1}]}
KIT = {"id": "spawn-kit", "clear": True, "items": [
    {"slot": 0, "material": "iron sword", "unbreakable": True}, {"slot": 1, "material": "bow", "unbreakable": True, "enchantments": [{"name": "infinity", "level": 1}]},
    {"slot": 2, "material": "diamond pickaxe", "unbreakable": True, "enchantments": [{"name": "efficiency", "level": 1}]}, {"slot": 3, "material": "iron axe", "unbreakable": True},
    {"slot": 4, "material": "wood", "amount": 64}, {"slot": 5, "material": "stained clay", "amount": 64, "teamColor": True}, {"slot": 7, "material": "shears", "unbreakable": True}, {"slot": 8, "material": "golden apple"}, {"slot": 28, "material": "arrow"}],
    "helmet": {"material": "leather helmet", "teamColor": True, **WORN}, "chestplate": {"material": "iron chestplate", **WORN}, "leggings": {"material": "leather leggings", "teamColor": True, **WORN},
    "boots": {"material": "iron boots", **WORN}, "effects": [{"type": "damage resistance", "duration": "5s", "amplifier": 100}]}
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "kits": [KIT], "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 180, "protection": [box(sx - 6, sz - 6, sx + 6, sz + 6)], "house": {"wings": [{"corners": [[sx - 5, sz - 5], [sx + 4, sz + 4]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "cores": [{"owner": "red", "name": "Lantern", "x": CORE[0], "z": CORE[1], "recipe": "lantern", "height": {"at": 17}}],
    "build": {"maxHeight": CEILING, "areas": [box(-44, -12, 44, 12), box(-4, 36, 8, 48)]},
    "observer": {"x": 0, "z": 0, "height": {"at": 40}, "turn": 90, "head": made.CLAUDE, "signHolders": [{"x": -5, "z": -3, "turn": 90}, {"x": -5, "z": 3, "turn": 90}]},
    "gamemodes": ["dtc"], "meta": {"name": "Zellige"},
}
paint += [{"id": f"{part}-{name}", "material": material, "masks": [{"kind": "blocks", "of": name, "parts": [part]}]}
          for name, part, material in (("pavilion", "shade", SHADED), *((f"gate-{at}", "shade", SHADED) for at in ("west", "east", "front-west", "front-east")), ("stall-west", "cloth", TEAMED), ("stall-east", "cloth", TEAMED))]
refinement = {
    "themes": THEMES, "mapTheme": "tiles", "biome": {"kind": "solid", "id": 1}, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"colour": [{"id": "cloth in colour", "material": TEAMED, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": kinds([{"kind": None, **entry} for entry in pieces], styles), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-31",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
