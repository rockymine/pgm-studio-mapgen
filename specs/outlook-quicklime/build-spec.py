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

LEVEL, FRONT, LEDGE, FIRE, BED, TABLE = 20, 18, 11, 8, 5, 31                              # top courses
MONUMENT, SPAWN, MESA = (-72, -2), (-100, 32), (-80, -36)
CEILING = 44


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
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


def oval(x, z, r, deep=None, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep or r, "turn": turn, **rest}


def way(radius, *points, seed=1):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .2, "seed": seed}, "vertices": [list(at) for at in points]}


HALL = (-76, -31)
modifiers = [
    {"id": "adit", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 4, "mask": {"areas": [way(2.3, (round(middle(-10)) - 8, -10, 13), (-59, -16, 12), (-66, -24, 11), (*HALL, 11))]}},
    {"id": "hall", "op": "chamber", "floor": 11, "height": 11, "cover": 3, "mask": {"areas": [oval(*HALL, 10, 7, 20, rough={"cell": 6, "share": .15, "seed": 3})]}},
    {"id": "vein", "op": "chamber", "floor": 10, "height": 4, "cover": 3, "mask": {"areas": [oval(HALL[0] + 1, HALL[1] - 3, 5, 2, 20)]}},
    {"id": "back-way", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 7, "mask": {"areas": [way(2.2, (HALL[0] - 5, HALL[1] + 3, 11), (-86, -20, 13), (-92, -10, 17), (-92, 1, 21), seed=3)]}},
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
THEMES = {"gypsum": theme_rules(STRATA, STRATA, bands("slope", (FLOOR, 40), (STRATA, 60)), 2)}
AIR = {"kind": "blocks", "blocks": ["air"]}
FLAT = {"kind": "slope", "to": 38}
HIGH = {"kind": "height", "from": 16}
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, radius, *points):
    return {"id": name, "label": "path", "material": cell(21, 3, SANDSTONE, SANDSTONE, SAND), "outline": line(radius, *points, rough={"cell": 7, "share": .15, "seed": len(name)}), "masks": []}


def yard(name, x0, z0, x1, z1):
    """A paved yard: a kerb of brick, slabs of two greys inside it."""
    box = lambda n: {"type": "rectangle", "min_x": x0 + n, "min_z": z0 + n, "max_x": x1 + 1 - n, "max_z": z1 + 1 - n}
    return [{"id": f"{name}-kerb", "material": solid(45), "outline": box(0), "masks": [FLAT]}, {"id": name, "material": {"kind": "checker", "size": 2, "even": STONE, "odd": ANDESITE}, "outline": box(1), "masks": [FLAT]}]


mx, mz = MONUMENT
sx, sz = SPAWN
CAVES = ("adit", "hall", "back-way")
paint = [
    {"id": "sand", "material": SAND, "masks": [FLAT, HIGH, NOISE(11, .62, 4)]},
    *yard("kilns", -90, 18, -58, 43), *yard("landing", -111, 23, -92, 42),
    {"id": "plaza-edge", "material": solid(45), "outline": oval(mx + .5, mz + .5, 8.6)}, {"id": "plaza", "material": {"kind": "checker", "size": 2, "even": STONE, "odd": ANDESITE}, "outline": oval(mx + .5, mz + .5, 7.6)},
    {"id": "plaza-ring", "material": solid(45), "outline": oval(mx + .5, mz + .5, 4.6)}, {"id": "plaza-heart", "material": WHITE, "outline": oval(mx + .5, mz + .5, 3.6)},
    road("home", 1.8, (-99, 24), (-96, 12), (-84, 2), (-79, -1)), road("out", 1.8, (-65, -2), (-58, -2)), road("front", 1.8, (-34, -2), (-27, 2), (-20, 2)),
    road("yard-way", 1.6, (-74, 18), (-73, 8), (-72, 5)), road("round-north", 1.6, (-57, 40), (-46, 42), (-34, 42), (-30, 30), (-27, 18), (-27, 2)), road("round-south", 1.6, (-57, -39), (-50, -43), (-40, -42), (-33, -35), (-31, -24), (-28, -12), (-27, 2)),
    road("mesa-way", 1.6, (-96, 12), (-104, -2), (-105, -19), (-97, -29), (-90, -32)),
    *[{"id": f"{name}-floor", "material": cell(9, 3, WHITE, WHITE, SANDSTONE), "masks": [{"kind": "blocks", "blocks": ["air"], "of": name, "side": "above"}]} for name in CAVES],
    *[{"id": f"{name}-walls", "material": cell(10, 3, WHITE, PALE, WHITE), "masks": [{"kind": "blocks", "of": name, "side": side}]} for name in CAVES for side in ("beside", "below")],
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


FLOORED = {"at": LEVEL + 1}
BRIDGE = [recipe("bridge", round(middle(-2)), -2, height={"at": LEVEL})]
STEPS = [recipe(f"stone-{n}", x, z, "stone", height={"at": BED + 1}) for n, (x, z) in enumerate(((-49, 9), (-46, 10), (-43, 9), (-40, 10)))]
WORKS = [recipe("burners", *SPAWN, "hall", room="spawn-red"), *row("kiln", ("kiln-tall", "kiln", "kiln-low"), ((-82, 35), (-68, 36), (-62, 24)), height=FLOORED), recipe("shed", -80, 23, height=FLOORED),
         recipe("house-0", -91, -13, "house-long", turn=90), recipe("house-2", -24, 34, "house"), recipe("house-3", -25, -33, "house-long"),
         *row("crane", "crane", ((-60, 6), (-32, -12, 180)), height=FLOORED), *row("rack", "rack", ((-86, 12), (-98, 45), (-58, 13, 90))), *row("cart", "cart", ((-67, 12, 90), (-23, -14))),
         *row("blocks", ("blocks", "sacks"), ((-54, 30), (-86, 28), (-24, 23), (-72, 29), (-37, -44), (-88, 42), (-60, -8))), *row("cordwood", "cordwood", ((-76, 44), (-90, 20), (-107, 4))),
         *row("lamp", "lamp", ((-90, 14), (-80, 10), (-62, -7), (-24, 7), (-60, 30), (-100, -16), (-40, -36), (-40, 36)))]
CRYSTALS = [*row("crystal", ("crystal-tall", "crystal", "crystal-low"), ((-82, -40), (-64, -44), (-22, 14), (-109, -4), (-23, -20), (-100, -34))),
            *[recipe(f"deep-{n}", x, z, "crystal-cave", turn=turn, height={"at": 11}) for n, (x, z, turn) in enumerate(((-81, -34, 0), (-67, -28, 180), (-74, -26, 90)))]]
MID = [recipe("mid-crystal", -2, 5, "crystal-low"), recipe("far-crystal", -2, 35, "crystal")]
props = [*BRIDGE, *STEPS, *WORKS, *CRYSTALS, *MID, {"kind": "fluid", "id": "fire", "shape": "basin", "level": FIRE, "fluid": "lava", "outline": {"type": "rectangle", "min_x": -60, "max_x": -32, "min_z": -38, "max_z": 40}},
         recipe("drift", 0, 78, height={"at": 40}, mirrors=False)]
CLOSE = [thing["id"] for thing in (*STEPS, *WORKS, *CRYSTALS, *MID) if thing["id"] != "burners"]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road")]
styles = {**made.ALL, "stone": made.recipe("object", rock={(x, y, z): made.SOOT if (x + z + y) % 3 else made.COAL for x in (0, 1) for z in (0, 1) for y in range(5)})}


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": sx + .5, "y": LEVEL + 1, "z": sz + .5}, "yaw": 180, "protection": [{"points": [[sx - 11, sz - 9], [sx + 8, sz - 9], [sx + 8, sz + 9], [sx - 11, sz + 9]]}],
                "house": {"wings": [{"corners": [[sx - 6, sz - 6], [sx + 6, sz + 6]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "destroyables": [{"owner": "red", "name": "Red Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": mx, "y": LEVEL + 1, "z": mz}, "height": {"over": 3}}],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-22, -44], [22, -44], [22, 44], [-22, 44]]}]},
    "observer": {"point": {"x": 0, "y": 41, "z": 78}, "yaw": 180, "signHolders": [{"point": {"x": -5, "y": 42, "z": 75}, "facing": "south"}, {"point": {"x": -5, "y": 42, "z": 81}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "gypsum", "biome": {"kind": "solid", "id": 2}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
