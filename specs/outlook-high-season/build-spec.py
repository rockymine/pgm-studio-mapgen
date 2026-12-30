#!/usr/bin/env python3
"""High Season: destroy the monument at a beach hotel on a lagoon, mirrored over z 0.

Red holds the south. The hotel stands on the high ground at the back, its lido lies below, and the monument stands in the middle of the pool. Three
ways lead over the lagoon: the sandbanks by the beach bar, the hanging bridges from rock to rock onto the western headland, and the water itself, past
the villas on stilts. The lagoon is closed by a reef, and coral, boulders and a wreck lie on its bed.
"""
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import made  # noqa: E402
from paint_rules import theme_rules  # noqa: E402

SEA, BEACH, LIDO, HIGH, HEAD, STACK, MIDDLE = 12, 13, 15, 20, 27, 23, 25                   # top courses
MONUMENT, SPAWN = (0, 56), (0, 95)
CEILING = 46


# ---------------------------------------------------------------- the ground

def between(value, rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def side(z):
    """How far the board reaches to either side at a z."""
    return 48 + 2.2 * math.sin(z / 8) + 1.3 * math.sin(z / 3.7 + 1) - (max(0, z - 84) / 20) ** 2 * 12


def rock(x, z, at, wide, deep, top, base, seed=0, foot=2.5):
    """A rock with a steep side and a nearly level top."""
    dx, dz = x - at[0], z - at[1]
    turn = math.atan2(dz, dx)
    far = math.hypot(dx / wide, dz / deep) * min(wide, deep) / (1 + .11 * math.sin(3 * turn + seed) + .07 * math.sin(5 * turn + 2 * seed))
    edge = min(wide, deep)
    return between(far, [(edge * .6, top), (edge, top - 1), (edge + foot * .5, base + (top - base) * .45), (edge + foot, base)])


def bank(z):
    """Where the sandbank lies at a z."""
    return 13 * math.sin(min(z, 40) / 40 * math.pi)


STACKS = [((-24, 15), 5, 5.5, STACK, 1), ((-35, 0), 6, 6.5, MIDDLE, 3), ((36, 7), 4.5, 4, 19, 5)]


def ground(x, z):
    shore = z - 2.5 * math.sin(x / 11 + 1)
    h = between(shore, [(0, 4), (12, 3), (25, 4), (30, 8), (33, 11), (36, BEACH), (45, 14), (48, LIDO), (68, LIDO), (80, HIGH)])
    if shore < 40:
        h += .9 * math.sin(x / 5) * math.sin(z / 4) * between(shore, [(26, 1), (33, 0)])
        h = max(h, between(math.hypot(x, z), [(9, BEACH + 1), (11, BEACH), (18, 4)]))      # the bank with the bar
        h = max(h, between(abs(x - bank(z)), [(2.2, BEACH), (7, 4)]) if z > 6 else 0)
        h = max(h, between(side(z) - abs(x), [(3.5, SEA + .6 + .7 * math.sin(z / 3)), (8, 4)]))   # the reef that holds the water
    for at, wide, deep, top, seed in STACKS:
        if math.dist((x, z), at) < 14:
            h = max(h, rock(x, z, at, wide, deep, top, 4, seed))
    head = rock(x, z, (-38, 47), 11, 12, HEAD, min(h, HEAD), 2, 3.5)
    if abs(x + 38) < 4.5 + .4 * math.sin(z) and z > 47:                                    # the way up it, from the gardens
        head = max(head, between(z, [(55, HEAD - 1), (73, LIDO + 2)]))
    h = max(h, head, rock(x, z, (41, 62), 7, 10, 23, min(h, 23), 4, 4))
    for at in ((-37, 97), (38, 98)):
        h = max(h, rock(x, z, at, 9, 6, 31, min(h, 31), at[0], 5))
    dx, dz = x - MONUMENT[0] - .5, z - MONUMENT[1] - .5
    far = math.hypot(dx, dz)
    if 3.6 < far < 9.6 and min(abs(dx), abs(dz)) > 1.6:                                    # the pool, and four ways in to its middle
        h = LIDO - 3
    elif far < 14:
        h = LIDO
    return h


points = []
for x in range(-56, 57):
    for z in range(-4, 110):
        fine = math.dist((x, z), MONUMENT) < 15
        if fine:
            points.append([x + .5, z + .5, round(ground(x + .5, z + .5) + 1, 2)])
        elif x % 2 == 0 and z % 2 == 0 and abs(x) < side(max(z, 0)) + 4:
            points.append([x, z, round(ground(x, max(z, 0)) + 1, 2)])
rim = [(side(z), z) for z in range(0, 101, 4)]
COAST = [*rim, (24, 104), (8, 102), (-10, 104), (-26, 103), *[(-x + 1.4 * math.sin(z / 5), z) for x, z in reversed(rim)]]
shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "coast", "vertices": [[round(x, 2), round(z, 2)] for x, z in COAST], "points": points},
          *[{"id": name, "type": "rectangle", "operation": "add", "floor": 0, "height": LIDO + 1, "height_mode": "level", "skirt": 0, "theme": "coast", "min_x": x0, "max_x": x1, "min_z": z0, "max_z": z1}
            for name, x0, z0, x1, z1 in (("way-long", -1, 45, 2, 68), ("way-across", -11, 55, 12, 58))]]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}]}


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


SAND, SANDSTONE, STONE, ANDESITE, GRASS, DIRT = solid(12), solid(24, 2), solid(1), solid(1, 5), solid(2), solid(3)
SPRUCE, BIRCH, ENDSTONE, PALE = solid(5, 1), solid(5, 2), solid(121), solid(159)
ROCK = bands("height", (cell(3, 4, STONE, ANDESITE), 9), (SANDSTONE, 4), (cell(4, 5, SANDSTONE, SANDSTONE, ENDSTONE), 3), (PALE, 1), (SANDSTONE, 3), (cell(5, 5, ENDSTONE, SANDSTONE), 2), (SANDSTONE, 3), (PALE, 1), (SANDSTONE, 40))
TURF = bands("slope", (bands("depth", (GRASS, 1), (DIRT, 3)), 40), (ROCK, 60))
SHORE = bands("slope", (SAND, 44), (ROCK, 60))
THEMES = {"coast": theme_rules(ROCK, ROCK, bands("height", (SHORE, 15), (TURF, 60)), 3)}
AIR = {"kind": "blocks", "blocks": ["air"]}
FLAT = {"kind": "slope", "to": 38}
WET = {"kind": "height", "to": SEA - 2}
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}


def oval(x, z, r, deep=None):
    return {"type": "ellipse", "center_x": x + .5, "center_z": z + .5, "radius": r, "radius_z": deep or r}


def box(x0, z0, x1, z1, n=0):
    return {"type": "rectangle", "min_x": x0 + n, "min_z": z0 + n, "max_x": x1 + 1 - n, "max_z": z1 + 1 - n}


def road(name, radius, *points, material=None):
    return {"id": name, "label": "path", "material": material or cell(21, 3, SANDSTONE, SANDSTONE, ENDSTONE), "masks": [],
            "outline": {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], "rough": {"cell": 7, "share": .12, "seed": len(name)}}}


mx, mz = MONUMENT
sx, sz = SPAWN
plant = lambda name, block, data, seed, share, **more: {"id": name, "material": solid(block, data), "masks": [AIR, {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "cell", "seed": seed, "cellSize": 1, "jitter": 0, "rise": 1, "to": share}], **more}
paint = [
    {"id": "bed-stone", "material": cell(8, 3, STONE, ANDESITE), "masks": [WET, NOISE(9, .64, 4)]},
    {"id": "bed-pink", "material": cell(9, 2, solid(159, 6), solid(159, 2)), "masks": [WET, NOISE(7, .7, 9)]},
    {"id": "bed-green", "material": cell(10, 2, solid(159, 5), solid(159, 13)), "masks": [WET, NOISE(8, .7, 21)]},
    {"id": "boards", "material": SPRUCE, "outline": box(-24, 41, 30, 43), "masks": [FLAT]},
    {"id": "lido-kerb", "material": SPRUCE, "outline": box(-17, 45, 17, 68), "masks": [FLAT, {"kind": "height", "from": 14}]}, {"id": "lido", "material": {"kind": "checker", "size": 2, "even": SANDSTONE, "odd": BIRCH}, "outline": box(-17, 45, 17, 68, 1), "masks": [FLAT, {"kind": "height", "from": 14}]},
    {"id": "pool-edge", "material": solid(43, 0), "outline": oval(mx, mz, 11.2)}, {"id": "pool", "material": cell(5, 2, solid(159, 3), solid(159, 9), solid(168, 1)), "outline": oval(mx, mz, 9.8), "masks": [{"kind": "height", "to": LIDO - 2}]},
    {"id": "pool-ways", "material": BIRCH, "outline": oval(mx, mz, 9.4), "masks": [{"kind": "height", "from": LIDO}]}, {"id": "pool-heart", "material": solid(43, 0), "outline": oval(mx, mz, 3.7)},
    {"id": "court-kerb", "material": SPRUCE, "outline": box(-15, 78, 15, 100), "masks": [FLAT]}, {"id": "court", "material": {"kind": "checker", "size": 2, "even": SANDSTONE, "odd": BIRCH}, "outline": box(-15, 78, 15, 100, 1), "masks": [FLAT]},
    road("walk-down", 2.4, (0, 78), (0, 73), (0, 68)), road("garden-west", 1.7, (-15, 82), (-20, 75), (-29, 73), (-38, 69), (-38, 60), (-38, 50), (-35, 39)), road("garden-east", 1.7, (15, 82), (21, 74), (27, 66), (28, 54), (27, 44)),
    road("lido-west", 1.7, (-17, 60), (-24, 66), (-29, 73)), road("lido-east", 1.7, (17, 60), (23, 62), (27, 64)),
    *[plant(*row) for row in (("grass-tall", 31, 1, 3, .22), ("fern", 31, 2, 5, .05), ("orchid", 38, 1, 6, .015), ("tulip", 38, 5, 7, .015), ("poppy", 38, 0, 8, .012))],
    {"id": "cloth", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": "hotel", "parts": ["cloth"]}]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


DECK = SEA + 2
HOTEL = [recipe("hotel", *SPAWN, room="spawn-red"), recipe("annex-west", -26, 86, "annex"), recipe("annex-east", 27, 87, "annex-high")]
BRIDGES = [recipe("rope-head", -32, 37, height={"at": STACK + 1}), recipe("rope-mid", -28, 13, height={"at": STACK + 1}), recipe("pier", 23, 38, height={"at": DECK}), *row("villa", "villa", ((31, 24), (40, 24)), height={"at": DECK})]
BEACH_THINGS = [recipe("bar", 0, 0, height={"at": BEACH + 2}, mirrors=False), recipe("lifeguard", -13, 38), recipe("net", 9, 37), recipe("boards-rack", 13, 45, "boards"), recipe("stall-0", -22, 47, "stall"), recipe("stall-1", 23, 47, "stall-green"),
                *row("parasol", ("parasol", "parasol-gold", "parasol-coral"), ((-20, 37), (-6, 38), (3, 41), (17, 40), (-14, 62), (-14, 57), (14, 57), (14, 62), (-14, 48), (14, 49))),
                *row("cabana", ("cabana", "cabana-gold"), ((-22, 57), (24, 51), (-22, 53), (33, 41)))]
GREEN = [*row("palm", ("palm", "palm-tall", "palm-low", "palm-straight"), ((-19, 71), (19, 69), (25, 60), (-31, 66), (33, 71), (-22, 100), (23, 98), (-40, 80), (41, 80), (-43, 51), (41, 58), (-31, 49), (-22, 43), (30, 46), (-9, 7), (-21, 16), (37, 9), (-37, 97), (37, 97), (43, 67), (-40, 87))),
         *row("bed", "bed", ((-31, 78), (24, 79))), *row("lamp", "lamp", ((-18, 45), (18, 46), (-19, 68), (19, 66), (-22, 80), (20, 80), (-33, 72), (30, 60), (-35, 57)))]
BOATS = [recipe("boat", 25, 10, height={"at": SEA}), recipe("boat-red", 1, 25, height={"at": SEA}, turn=90)]
WRECK = [recipe("wreck", -11, 21, turn=90)]


def reef():
    """Coral, weed and boulders over the bed: tried at random places, each kept free of the last ones and of all that stands in the water."""
    dice, out, held = random.Random(12), [], [(-11, 21, 10), (25, 10, 7), (1, 25, 6), (23, 24, 9), (31, 24, 7), (40, 24, 7)]
    kinds = ["brain", "tubes", "fan", "table", "antler", "kelp", "rock", "brain-small", "fan-pink", "kelp", "table-blue", "sponge", "rock-small", "antler", "tubes"]
    for _ in range(5000):
        x, z = dice.randint(-43, 43), dice.randint(3, 33)
        deep = [ground(x + a, z + b) for a in (-2, 0, 2) for b in (-2, 0, 2)]
        if max(deep) > 9 or deep[4] > 7.5 or max(deep) - min(deep) > 3.6 or any(math.dist((x, z), (a, b)) < r for a, b, r in held):
            continue
        out.append(recipe(f"reef-{len(out)}", x, z, kinds[len(out) % len(kinds)], turn=dice.choice((0, 90, 180, 270))))
        held.append((x, z, 4.8))
        if len(out) == 46:
            break
    return out


REEF = reef()
water = lambda name, outline, level: {"kind": "fluid", "id": name, "shape": "basin", "level": level, "fluid": "water", "outline": outline}
props = [*HOTEL, *BRIDGES, *BEACH_THINGS, *GREEN, *BOATS, *WRECK, *REEF, water("lagoon", {"type": "rectangle", "min_x": -56, "max_x": 56, "min_z": 0, "max_z": 41}, SEA), water("pool-water", oval(mx, mz, 10.5), LIDO),
         recipe("lighthouse", 72, 0, height={"at": 26}, mirrors=False)]
CLOSE = [thing["id"] for thing in (*HOTEL[1:], *BRIDGES, *BEACH_THINGS, *GREEN, *BOATS, *WRECK, *REEF)]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road")]
boulder = lambda r: made.brain(r, made.STONE, made.ANDESITE)
styles = {**made.ALL, "rock": boulder(3.2), "rock-small": boulder(2.1), "rope-head": made.rope_bridge(7, -18, 2), "rope-mid": made.rope_bridge(-4, -7, 1)}


# ---------------------------------------------------------------- how it is played

intent = {
    "symmetry": {"mode": "mirror_z", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": sx + .5, "y": HIGH + 1, "z": sz + .5}, "yaw": 180, "protection": [{"points": [[sx - 15, sz - 11], [sx + 15, sz - 11], [sx + 15, sz + 7], [sx - 15, sz + 7]]}],
                "house": {"wings": [{"corners": [[sx - 13, sz - 6], [sx + 13, sz + 6]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "destroyables": [{"owner": "red", "name": "Red Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": mx, "y": LIDO + 1, "z": mz}, "height": {"over": 3}}],
    "build": {"maxHeight": CEILING, "areas": []},
    "observer": {"point": {"x": 69, "y": 27, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 67, "y": 28, "z": -3}, "facing": "south"}, {"point": {"x": 67, "y": 28, "z": 3}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "coast", "biome": {"kind": "solid", "id": 16}, "modifiers": [], "paint": paint,
    "dressing": {"recipes": styles, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
