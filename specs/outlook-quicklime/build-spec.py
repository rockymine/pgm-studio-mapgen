#!/usr/bin/env python3
"""Quicklime: destroy the monument at a plaster works on white rock, half turned about 0, 0.

Red holds the west. A gorge full of lava cuts each side in two; a brick bridge of three arches crosses it, and a path goes down either wall to a ledge
above the fire. The monument stands behind the gorge in the open. North of it lies the burners' yard with its bottle kilns, south of it a white mesa
with a hall of crystals under it, which opens on the gorge and behind the mesa.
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

LEVEL, FRONT, DOCK, LEDGE, FIRE, BED, TABLE = 20, 18, 19, 11, 8, 5, 31                              # top courses
MONUMENT, SPAWN, MESA = (-72, -2), (-100, 32), (-80, -36)
WORKS = 23                                                                                 # the works stand on a terrace of brick, three over the land
CEILING = 48


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def middle(z):
    """Where the gorge runs at a z."""
    return -46 + 4 * math.sin(z / 12)


def mesa(x, z, base):
    away, turn = math.dist((x, z), MESA), math.atan2(z - MESA[1], x - MESA[0])
    edge = 13 + 1.6 * math.sin(3 * turn + 1) + 1.1 * math.sin(5 * turn)
    wall = between(away, [(edge, TABLE), (edge + 2.5, base + 3), (edge + 6, base)])
    ramp = between(away, [(edge, TABLE), (edge + 19, base)])                               # the way up comes from the west
    lean = abs((turn - math.radians(158) + math.pi) % math.tau - math.pi)
    return max(wall, ramp) if lean < .3 else wall


def ground(x, z):
    base = between(x, [(-34, LEVEL), (-22, FRONT)])
    if -31 < x < -17 and 27 < z < 42:                                                      # the dock and its store stand level
        base = DOCK
    face = min(1 - (x + 21) / 3, 1 - (z + 30) / 3)                                          # a quarry in benches of two that climb toward the corner
    if x > -40 and z < -27 and face > 0:
        base = max(base, FRONT + 1 + 2 * min(3, math.floor(face)))
    base = max(base, mesa(x, z, base))
    off, along = x - middle(z), abs(z - 1)
    open_ = between(along, [(27, 1), (37, 0)])                                             # the gorge closes toward the coasts
    if open_ <= 0 or abs(off) > 14:
        return base
    ledge = between(-z if off < 0 else z, [(6, LEDGE), (34, LEVEL)])                       # down from the south in the west, from the north in the east
    cut = between(abs(off), [(6.2, BED), (7, ledge), (9.6, ledge), (11, base)])
    if abs(off) < 6.6 and along > 27:
        cut = BED if abs(off) < 6.2 * open_ else ledge
    return min(base, cut)


COAST = [(-19, -40), (-20, -24), (-17, -10), (-21, 4), (-18, 18), (-20, 32), (-19, 42), (-34, 47), (-48, 45), (-62, 49), (-80, 47), (-96, 50), (-110, 44), (-114, 28), (-110, 10), (-113, -8), (-106, -24), (-98, -44),
         (-84, -51), (-68, -50), (-52, -45), (-36, -47)]


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


points = [[x, z, round(ground(x, z) + 1, 2)] for x in range(-120, -13, 2) for z in range(-54, 55, 2) if any(inside(x + a, z + b) for a, b in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3)))]


def rock(name, cx, cz, wide, deep, top, seed):
    """An island: a rough round of ground, a little higher in its middle."""
    rim = [(cx + wide * (1 + .16 * math.sin(3 * a + seed)) * math.cos(a), cz + deep * (1 + .16 * math.sin(3 * a + seed)) * math.sin(a)) for a in (math.tau * k / 16 for k in range(16))]
    inner = [[round(cx + (x - cx) * share, 2), round(cz + (z - cz) * share, 2), top + 1 + high] for share, high in ((.45, 2), (1, 0), (1.3, 0)) for x, z in rim]
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "theme": "gypsum", "vertices": [[round(x, 2), round(z, 2)] for x, z in rim], "points": [[cx, cz, top + 3], *inner]}


shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "gypsum", "vertices": [list(at) for at in COAST], "points": points},
          rock("isle", 0, 0, 6, 12, 16, 0), rock("isle-far", -1, 35, 6, 7, 15, 2)]
TERRACE = [(-114, 19), (-60, 19), (-60, 50), (-64, 52), (-80, 50), (-96, 53), (-110, 48), (-116, 40), (-117, 28)]
works = [{"id": "terrace", "type": "polygon", "operation": "add", "relief_scope": "hold", "floor": 0, "height": WORKS + 1, "theme": "works", "vertices": [list(at) for at in TERRACE]}]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}},
                     {"id": "works", "name": "Works", "base_y": 0, "layout": {"shapes": works, "groups": [{"id": "works", "name": "Works", "mirrors": True, "shapeIds": ["terrace"]}]}}]}


def oval(x, z, r, deep=None, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep or r, "turn": turn, **rest}


def way(radius, *points, seed=1):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .2, "seed": seed}, "vertices": [list(at) for at in points]}


HALL = (-76, -31)
modifiers = [
    {"id": "adit", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 4, "mask": {"areas": [way(2.3, (round(middle(-10)) - 8, -10, 13), (-59, -16, 12), (-66, -24, 11), (*HALL, 11))]}},
    {"id": "hall", "op": "chamber", "floor": 11, "height": 11, "cover": 3, "mask": {"areas": [oval(*HALL, 10, 7, 20, rough={"cell": 6, "share": .15, "seed": 3})]}},
    {"id": "vein", "op": "chamber", "floor": 10, "height": 4, "cover": 3, "mask": {"areas": [oval(HALL[0] + 1, HALL[1] - 3, 5, 2, 20)]}},
    {"id": "back-way", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 7, "mask": {"areas": [way(2.2, (HALL[0] - 5, HALL[1] + 3, 11), (-90, -20, 13), (-97, -10, 17), (-97, 1, 21), seed=3)]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


WHITE, PALE, SAND, SANDSTONE, CLAY = solid(155), solid(159), solid(12), solid(24, 2), solid(172)
EMBER, RUST, SOOT, UMBER, COAL, STONE, ANDESITE, GRAVEL = solid(159, 1), solid(159, 14), solid(159, 15), solid(159, 12), solid(173), solid(1), solid(1, 5), solid(13)
# burnt black at the fire, then red, then clay, and clean white gypsum in beds above
STRATA = bands("height", (cell(6, 3, SOOT, COAL), 9), (cell(7, 3, SOOT, UMBER), 2), (UMBER, 2), (RUST, 1), (EMBER, 1), (CLAY, 2), (PALE, 2), (WHITE, 3), (SANDSTONE, 1), (WHITE, 3), (PALE, 1), (WHITE, 2), (SANDSTONE, 1), (WHITE, 40))
FLOOR = cell(31, 7, WHITE, WHITE, WHITE, PALE)
RETAINING = bands("height", (cell(6, 3, SOOT, COAL), 9), (cell(7, 3, SOOT, UMBER), 2), (UMBER, 2), (RUST, 1), (EMBER, 1), (CLAY, 2), (solid(98), 2), (solid(45), 3), (solid(98), 40))
PAVING = {"kind": "checker", "size": 3, "even": solid(98), "odd": solid(1, 6)}
THEMES = {"gypsum": theme_rules(STRATA, STRATA, bands("slope", (FLOOR, 40), (STRATA, 60)), 2), "works": theme_rules(RETAINING, RETAINING, PAVING, 1)}
AIR = {"kind": "blocks", "blocks": ["air"]}
FLAT = {"kind": "slope", "to": 38}
HIGH = {"kind": "height", "from": 16}
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, radius, *points):
    return {"id": name, "label": "path", "material": cell(21, 3, SANDSTONE, SANDSTONE, SAND), "outline": line(radius, *points, rough={"cell": 7, "share": .15, "seed": len(name)}), "masks": []}


mx, mz = MONUMENT
sx, sz = SPAWN
CAVES = ("adit", "hall", "back-way")
paint = [
    {"id": "sand", "material": SAND, "masks": [FLAT, HIGH, NOISE(11, .62, 4), {"kind": "blocks", "of": "terrace", "not": True}]},
    road("home", 1.8, (-100, 16), (-97, 11), (-84, 2), (-81, -1)), road("out", 1.8, (-63, -2), (-58, -2)), road("front", 1.8, (-34, -2), (-27, 2), (-20, 2)),
    *[{"id": f"brick-{n}", "label": "path", "material": solid(45), "outline": line(1.6, *points), "masks": [{"kind": "blocks", "of": "terrace"}]} for n, points in enumerate((((-100, 20), (-100, 25)), ((-66, 20), (-66, 34), (-62, 43)), ((-66, 34), (-92, 34))))],
    road("yard-way", 1.6, (-66, 16), (-68, 6)), road("round-north", 1.6, (-57, 40), (-46, 42), (-34, 42), (-30, 30), (-27, 18), (-27, 2)), road("round-south", 1.6, (-57, -39), (-50, -43), (-40, -42), (-33, -35), (-31, -24), (-28, -12), (-27, 2)),
    road("mesa-way", 1.6, (-97, 11), (-104, -2), (-105, -19), (-97, -29), (-90, -32)),
    *[{"id": f"{name}-floor", "material": cell(9, 3, UMBER, solid(159, 9), UMBER), "masks": [{"kind": "blocks", "blocks": ["air"], "of": name, "side": "above"}]} for name in CAVES],
    *[{"id": f"{name}-walls", "material": cell(10, 4, SOOT, UMBER, COAL, UMBER), "masks": [{"kind": "blocks", "of": name, "side": side}]} for name in CAVES for side in ("beside", "below")],
    {"id": "vein-lava", "material": solid(11), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "vein", "side": "above"}, {"kind": "height", "to": 9}]},
    {"id": "needles", "material": WHITE, "masks": [AIR, {"kind": "blocks", "of": "hall"}, {"kind": "blocks", "of": "ground", "side": "above"}, {"kind": "cell", "seed": 11, "cellSize": 1, "jitter": 0, "rise": 1, "to": .12}]},
    {"id": "needle-tips", "material": solid(95), "masks": [AIR, {"kind": "blocks", "of": "hall"}, {"kind": "blocks", "of": "needles", "side": "above"}]},
    {"id": "hot-edge", "material": cell(12, 2, EMBER, RUST, SOOT), "masks": [{"kind": "blocks", "blocks": ["lava"], "side": "around", "within": 1.5}]},
    {"id": "cloth-hall", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": "burners", "parts": ["cloth"]}]},
    {"id": "scrub", "material": solid(32), "masks": [AIR, {"kind": "blocks", "blocks": ["sand"], "side": "below"}, {"kind": "cell", "to": .06}]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


FLOORED, UP = {"at": LEVEL + 1}, {"at": WORKS + 1}
BRIDGE = [recipe("bridge", round(middle(-2)), -2, height={"at": LEVEL})]
STEPS = [recipe(f"stone-{n}", x, z, "stone", height={"at": BED + 1}) for n, (x, z) in enumerate(((-47, 9), (-45, 11), (-43, 9), (-40, 10)))]
RIM = [(x, 19) for x in range(-114, -60)] + [(-61, z) for z in range(20, 50)]
OPEN = {(x, 19) for x in (*range(-104, -95), *range(-68, -63))} | {(-61, z) for z in range(41, 46)}
YARD = [recipe("burners", *SPAWN, "hall", **{"for": "spawn-red"}), *row("kiln", ("kiln-tall", "kiln"), ((-86, 40), (-71, 40)), height=UP), recipe("shed", -77, 27, turn=90, height=UP), recipe("trestle", 0, 0, height={"at": 1}),
        recipe("stair-home", -100, 18, "flight-wide", height=FLOORED), recipe("stair-yard", -66, 18, "flight", height=FLOORED), recipe("stair-east", -60, 43, "flight", turn=90, height=FLOORED), recipe("rim", 0, 0, height=UP),
        recipe("dais", mx, mz, height=FLOORED),
        recipe("store", -26, 35, "house", height={"at": DOCK + 1}),
        *row("crane", "crane", ((-61, 11), (-34, -28))), recipe("crane-dock", -19, 31, "crane", turn=270, height={"at": DOCK + 1}), *row("rack", "rack", ((-88, 10),)), *row("cart", "cart", ((-75, 12, 90), (-23, -14))),
        *row("blocks", ("blocks", "sacks"), ((-29, 41), (-27, -25))), *row("yard", ("blocks", "cordwood", "cordwood"), ((-65, 26), (-63, 38, 90), (-97, 45)), height=UP),
        *row("lamp", "lamp", ((-93, 14), (-61, 14), (-24, 7), (-100, -16), (-38, -36), (-40, 38), (-22, 27)))]
CRYSTALS = [*row("crystal", ("crystal-tall", "crystal", "crystal-low"), ((-82, -40), (-64, -44), (-22, 14), (-109, -4), (-23, -20), (-100, -34))),
            *[recipe(f"deep-{n}", x, z, "crystal-cave", turn=turn, height={"at": 11}) for n, (x, z, turn) in enumerate(((-80, -33, 0), (-71, -29, 180)))]]
MID = [recipe("mid-crystal", -1, 3, "crystal-low"), recipe("far-crystal", -2, 35, "crystal")]
props = [*BRIDGE, *STEPS, *YARD, *CRYSTALS, *MID, {"kind": "fluid", "id": "fire", "shape": "basin", "level": FIRE, "fluid": "lava", "outline": {"type": "rectangle", "min_x": -60, "max_x": -32, "min_z": -38, "max_z": 40}},
         {"id": "drift", "kind": "object", "recipe": "drift", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "flame", "for": "goal marker", "paint": "colour"},
         {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "colour"}]
CLOSE = [thing["id"] for thing in (*STEPS, *YARD, *CRYSTALS, *MID) if thing["id"] != "burners"]
placement = [{"id": "piece keeps clear", "for": ["dais", "stair-home", "rim", "burners", "trestle", "kiln-0"], "masks": []}, {"id": "piece off goal", "for": ["dais"], "masks": []}, {"id": "piece off goal marker", "for": ["dais"], "masks": []}, {"id": "piece off door approach", "for": ["stair-home", "rim"], "masks": []},
             *({"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road"))]
styles = {**made.ALL, "trestle": made.trestle(-86, -24, 33, TABLE, lambda x, z: WORKS if z >= 19 else round(ground(x, z))), "rim": made.parapet(RIM, OPEN), "stone": made.recipe("object", rock={(x, y, z): made.SOOT if (x + z + y) % 3 else made.COAL for x in (0, 1) for z in (0, 1) for y in range(5)})}


# ---------------------------------------------------------------- how it is played

TEAMED = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}
WORN = {"unbreakable": True, "enchantments": [{"name": "projectile protection", "level": 1}]}
QUICK = [{"name": "efficiency", "level": 1}]
KIT = {"id": "spawn-kit", "clear": True, "items": [                                          # a stone pickaxe makes the monument last
    {"slot": 0, "material": "stone sword", "unbreakable": True}, {"slot": 1, "material": "bow", "unbreakable": True, "enchantments": [{"name": "infinity", "level": 1}]},
    {"slot": 2, "material": "stone pickaxe", "unbreakable": True, "enchantments": QUICK}, {"slot": 3, "material": "wood", "amount": 64}, {"slot": 4, "material": "stained clay", "amount": 48, "teamColor": True},
    {"slot": 7, "material": "water bucket"}, {"slot": 8, "material": "golden apple"}, {"slot": 28, "material": "arrow"}],
    "helmet": {"material": "iron helmet", **WORN}, "chestplate": {"material": "leather chestplate", "teamColor": True, **WORN}, "leggings": {"material": "chainmail leggings", **WORN},
    "boots": {"material": "leather boots", "teamColor": True, **WORN}, "effects": [{"type": "damage resistance", "duration": "5s", "amplifier": 100}]}
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "kits": [KIT], "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 180, "layer": "works", "protection": [{"points": [[sx - 7, sz - 8], [sx + 8, sz - 8], [sx + 8, sz + 8], [sx - 7, sz + 8]]}],
                "house": {"wings": [{"corners": [[sx - 6, sz - 6], [sx + 6, sz + 6]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "destroyables": [{"owner": "red", "name": "Monument", "recipe": "limelight", "materials": "gold block", "x": mx, "z": mz, "height": {"at": LEVEL + 5}}],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-22, -44], [22, -44], [22, 44], [-22, 44]]}]},
    "observer": {"x": 0, "z": 78, "height": {"at": 40}, "turn": 180, "head": made.CLAUDE, "signHolders": [{"x": -2, "z": 74, "turn": 180}, {"x": 3, "z": 74, "turn": 180}]},
    "gamemodes": ["dtm"], "meta": {"name": "Quicklime"},
}
refinement = {
    "themes": THEMES, "mapTheme": "gypsum", "biome": {"kind": "solid", "id": 2}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"colour": [{"id": "cloth in colour", "material": TEAMED, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
