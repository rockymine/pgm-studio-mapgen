#!/usr/bin/env python3
"""Fumarole: destroy the monument on a mountain that is still alive, half turned about 0, 0.

Red holds the south. In the west stands a volcano with a lake of lava in its crater; a platform on eight legs stands in the lake and carries one
monument level with a ledge half way up the wall. In the east a bore rig straddles a smaller crater and carries the other. Lava tubes run from the
front and from behind into a cave under the mountain and out to a shelf at the lake. Nothing grows here.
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
from sculpt.layers import compile_layers, pieces_of  # noqa: E402
from paint_rules import theme_rules  # noqa: E402

LEVEL, FRONT, MIDDLE = 20, 17, 15                                                         # top courses
BED, LAKE, SHELF, LEDGE, RIM = 5, 8, 11, 22, 34                                           # in the great crater
PEAK, BORE = (-18, 64), (34, 66)                                                          # the two monuments
WELL, BORE_DECK = 13, 21                                                                  # the lava under the rig, and its deck
SPOUTS = ((-43, 31, 5), (45, 102, 5), (21, 39, 4))                                        # small craters: a place and the reach of their lava
SPAWN = (4, 108)
GATES = (math.radians(66), math.radians(-52))                                             # where the wall is cut: toward the spawn, toward the front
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


def warp(angle):
    return 1 + .06 * math.sin(2 * angle + .6) + .05 * math.sin(3 * angle + 2)


def gate(angle):
    """1 in the middle of a cut through the wall, 0 beside it."""
    return max(max(0., min(1., (.36 - abs((angle - at + math.pi) % math.tau - math.pi)) / .14)) for at in GATES)


def mountain(reach, angle, base):
    """The great volcano: lake, shelf, wall, ledge, crest and flank."""
    crest = RIM + 1.6 * math.sin(3 * angle) + 1.1 * math.sin(5 * angle + 1)
    full = between(reach, [(10.6, BED), (11.6, SHELF), (15.2, SHELF), (16.4, LEDGE), (20.2, LEDGE), (21.6, crest - 2), (24, crest), (26, crest - 1), (28.5 + 13 * warp(angle), base)])
    cut = between(reach, [(20.2, LEDGE), (29, LEDGE), (40, base)])
    return full if reach <= 20.2 else full + (min(cut, full) - full) * gate(angle)


def bore(reach, base):
    return between(reach, [(7, WELL - 4), (8.2, BORE_DECK), (11, BORE_DECK), (17, base)])


def flat_ground(x, z):
    return between(z, [(24, FRONT), (42, LEVEL)])


def ground(x, z):
    base = flat_ground(x, z)
    for a, b, r in SPOUTS:
        away = math.dist((x, z), (a, b))
        if away < r + 9:
            base = between(away, [(r, base - 2), (r + 1, base + 3), (r + 2.5, base + 3), (r + 9, base)])
    away = math.dist((x, z), PEAK)
    if away < 46:
        base = max(mountain(away, math.atan2(z - PEAK[1], x - PEAK[0]), base), base) if away > 20.2 else mountain(away, 0, base)
    away = math.dist((x, z), BORE)
    return bore(away, base) if away < 17 else base


COAST = [(-40, 19), (-22, 22), (-4, 19), (14, 22), (32, 19), (46, 25), (54, 38), (53, 54), (58, 70), (54, 88), (56, 104), (44, 114), (24, 117), (6, 121), (-14, 117), (-34, 113), (-50, 103), (-58, 88), (-63, 70),
         (-62, 52), (-55, 38), (-54, 26)]
ISLE = [(-20, -5), (-12, -9), (2, -9), (14, -9), (22, -3), (20, 5), (12, 9), (-2, 9), (-14, 9), (-22, 3)]


def inside(x, z):
    held = False
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


def knots():
    seen = []

    def add(x, z):
        if inside(x, z):
            seen.append((x, z))
    for reach in (10.6, 11.6, 15.2, 16.4, 20.2, 21.6, 24, 26, 30, 35, 40):
        for k in range(48):
            add(PEAK[0] + reach * math.cos(math.tau * k / 48), PEAK[1] + reach * math.sin(math.tau * k / 48))
    for reach in (0, 7, 8.2, 11, 14, 17):
        for k in range(24 if reach else 1):
            add(BORE[0] + reach * math.cos(math.tau * k / 24), BORE[1] + reach * math.sin(math.tau * k / 24))
    for a, b, r in SPOUTS:
        for reach in (0, r, r + 1, r + 2.5, r + 5, r + 9):
            for k in range(16 if reach else 1):
                x, z = a + reach * math.cos(math.tau * k / 16), b + reach * math.sin(math.tau * k / 16)
                if math.dist((x, z), PEAK) > 41 and math.dist((x, z), BORE) > 17.5:
                    add(x, z)
    add(*PEAK)
    for x in range(-62, 60, 5):
        for z in range(20, 121, 5):
            if math.dist((x, z), PEAK) > 43 and math.dist((x, z), BORE) > 19 and all(math.dist((x, z), (a, b)) > r + 10.5 for a, b, r in SPOUTS):
                add(x, z)
    return [(x, z, ground(x, z)) for x, z in seen]


def past_the_coast(every=5, out=3):
    for (ax, az), (bx, bz) in zip(COAST, COAST[1:] + COAST[:1]):
        steps = max(1, round(math.dist((ax, az), (bx, bz)) / every))
        for step in range(steps):
            x, z = ax + (bx - ax) * step / steps, az + (bz - az) * step / steps
            away = math.hypot(x, z - 70)
            yield x + out * x / away, z + out * (z - 70) / away, ground(x, z)


def isle():
    """The middle: the stump of a drowned crater, higher on two sides, hollow in its heart."""
    out = []
    for share, high in ((.42, -2), (.55, 1.5), (.75, 3), (1, 0), (1.2, 0)):
        for x, z in ISLE:
            lift = .5 + .5 * math.cos(2 * math.atan2(z, x) - .8)
            out.append([round(x * share, 2), round(z * share, 2), round(MIDDLE + 1 + high * (lift if high > 0 else 1), 2)])
    return out


shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "ash", "vertices": [list(at) for at in COAST],
           "points": [[round(x, 2), round(z, 2), round(y + 1, 2)] for x, z, y in (*knots(), *past_the_coast())]},
          {"id": "isle", "type": "polygon", "operation": "add", "floor": 0, "theme": "ash", "vertices": [list(at) for at in ISLE], "points": isle()},
          {"id": "throat", "type": "ellipse", "operation": "subtract", "center_x": 0, "center_z": 0, "radius": 8, "radius_z": 3.5}]


def standing(name, at, course):
    """A recipe of `made` as layers of one thing, which may stand at a goal."""
    blocks = {(x + at[0], y + course, z + at[1]): (ident, data) for part in made.ALL[name]["parts"] for x, y, z, ident, data in part["blocks"]}
    layers = compile_layers(blocks, name, name, piece=name)
    for layer in layers:
        for shape in layer["layout"]["shapes"]:
            shape["material"] = dict(zip(("kind", "id", "data"), ("solid", *shape.pop("theme"))))
    return layers


built = standing("platform", PEAK, LEDGE) + standing("rig", BORE, BORE_DECK)
layout = {"pieces": pieces_of(built), "layers": [
    {"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}, *built]}


def oval(x, z, r, deep=None, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep or r, "turn": turn, **rest}


def way(radius, *points, seed=1):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .2, "seed": seed}, "vertices": [list(at) for at in points]}


px, pz = PEAK
CAVE = (18, 80)
modifiers = [
    {"id": "clinker", "op": "noise", "seed": 9, "sizes": [{"cell": 11, "octaves": 2, "rise": 3}], "mask": {"areas": [oval(-52, 98, 8, 12), oval(50, 40, 7, 13), oval(20, 114, 14, 5)]}},
    {"id": "tube", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 4, "mask": {"areas": [way(2.3, (-12, 24, 18), (-13, 33, 14), (-15, 42, 12), (px, pz - 13, 12))]}},
    {"id": "gut", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 5, "mask": {"areas": [way(2.3, (px + 13, pz + 1, 12), (px + 21, pz + 5, 11), (10, 73, 10), (CAVE[0], CAVE[1] - 4, 9), seed=2)]}},
    {"id": "hall", "op": "chamber", "floor": 9, "height": 7, "cover": 3, "mask": {"areas": [oval(*CAVE, 9, 7, rough={"cell": 6, "share": .15, "seed": 3})]}},
    {"id": "pool", "op": "chamber", "floor": 8, "height": 3, "cover": 3, "mask": {"areas": [oval(CAVE[0] - 1, CAVE[1] + 1, 6, 3.4)]}},
    {"id": "back-tube", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 7, "mask": {"areas": [way(2.2, (25, 81, 9), (31, 84, 11), (32, 93, 15), (30, 105, 21), seed=3)]}},
]


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


ASH, SOOT, COAL, EMBER, RUST, COPPER, UMBER, SULPHUR = solid(159, 9), solid(159, 15), solid(173), solid(159, 1), solid(159, 14), solid(172), solid(159, 12), solid(159, 4)
STONE, ANDESITE, GRAVEL, OBSIDIAN, STEEL = solid(1), solid(1, 5), solid(13), solid(49), solid(1, 4)
DUST = cell(31, 6, ASH, ASH, ASH, SOOT)
CRUST = cell(32, 4, SOOT, SOOT, COAL)
# the mountain cut open, from below: black rock, then flows and ash turn about, red where the air got at them
STRATA = bands("height", (cell(6, 4, SOOT, COAL), 7), (RUST, 1), (SOOT, 3), (UMBER, 2), (COPPER, 1), (SOOT, 2), (UMBER, 2), (RUST, 2), (SOOT, 2), (COPPER, 2), (UMBER, 3), (RUST, 3), (COPPER, 2), (RUST, 40))
THEMES = {"ash": theme_rules(STRATA, STRATA, bands("slope", (DUST, 40), (CRUST, 56), (STRATA, 40)), 2)}

AIR = {"kind": "blocks", "blocks": ["air"]}
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}
FLAT = {"kind": "slope", "to": 34}


def line(radius, *points, **rest):
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, radius, *points):
    return {"id": name, "label": "path", "material": cell(21, 3, ANDESITE, ANDESITE, GRAVEL), "outline": line(radius, *points, rough={"cell": 7, "share": .15, "seed": len(name)})}


def flow(name, wide, *points):
    """A tongue of lava gone cold down the flank: a black skin, and cracks in it that still glow."""
    shape = line(wide, *points, rough={"cell": 6, "share": .3, "seed": len(name)}, ends="round")
    return [{"id": name, "material": cell(41, 3, COAL, COAL, OBSIDIAN), "outline": shape},
            {"id": f"{name}-cracks", "material": EMBER, "outline": line(wide * .55, *points, ends="round"), "masks": [{"kind": "voronoi", "seed": 5, "cellSize": 6, "to": 1}]}]


def pad(name, x0, z0, x1, z1):
    """A yard of the plant: a kerb of steel and square slabs inside it."""
    box = lambda n: {"type": "rectangle", "min_x": x0 + n, "min_z": z0 + n, "max_x": x1 + 1 - n, "max_z": z1 + 1 - n}
    return [{"id": f"{name}-kerb", "material": STEEL, "outline": box(0), "masks": [FLAT]}, {"id": name, "material": {"kind": "checker", "size": 2, "even": STONE, "odd": ANDESITE}, "outline": box(1), "masks": [FLAT]}]


paint = [
    {"id": "crest", "material": cell(8, 4, RUST, UMBER, COPPER), "outline": oval(px, pz, 27), "masks": [{"kind": "height", "from": 30}, {"kind": "depth", "to": 2}]},
    {"id": "ledge", "material": CRUST, "outline": oval(px, pz, 20.6), "masks": [FLAT]},
    {"id": "shelf", "material": cell(9, 3, RUST, SOOT, SOOT), "outline": oval(px, pz, 15.4), "masks": [FLAT, {"kind": "height", "to": 13}]},
    {"id": "bore-lip", "material": cell(8, 4, RUST, UMBER), "outline": oval(*BORE, 12.5), "masks": [FLAT]},
    *[{"id": f"spout-{n}", "material": cell(8, 3, RUST, UMBER), "outline": oval(a, b, r + 3.4)} for n, (a, b, r) in enumerate(SPOUTS)],
    *flow("flow-west", 3.4, (-44, 60), (-52, 56), (-62, 53)), *flow("flow-front", 3.2, (-26, 38), (-29, 30), (-27, 19)), *flow("flow-back", 3, (-34, 88), (-38, 97), (-36, 115)),
    *pad("yard", 14, 88, 29, 104), *pad("bay", 36, 84, 53, 93), *pad("landing", -12, 98, 11, 119),
    road("up", 1.8, (4, 101), (-2, 94), (-6, 90), (-9, 84)), road("east", 1.8, (4, 101), (12, 88), (23, 74), (24, 66)), road("front-peak", 1.8, (-6, 49), (2, 34), (4, 22)),
    road("front-bore", 1.8, (35, 80), (47, 72), (45, 54), (34, 40), (34, 21)), road("link", 1.6, (4, 28), (14, 28), (34, 28)), road("works", 1.6, (14, 86), (28, 84), (36, 86)),
    *[{"id": f"{name}-floor", "material": cell(9, 3, SOOT, ASH), "masks": [{"kind": "blocks", "blocks": ["air"], "of": name, "side": "above"}]} for name in ("tube", "gut", "hall", "pool", "back-tube")],
    *[{"id": f"{name}-walls", "material": STRATA, "masks": [{"kind": "blocks", "of": name, "side": "beside"}]} for name in ("tube", "gut", "hall", "pool", "back-tube")],
    {"id": "ribs", "material": solid(159, 15), "masks": [AIR, {"kind": "blocks", "of": "hall"}, {"kind": "blocks", "of": "ground", "side": "above"}, {"kind": "cell", "seed": 11, "cellSize": 1, "jitter": 0, "rise": 1, "to": .09}]},
    {"id": "tips", "material": solid(139), "masks": [AIR, {"kind": "blocks", "of": "hall"}, {"kind": "blocks", "of": "ribs", "side": "above"}]},
    {"id": "cave-lava", "material": solid(11), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "pool", "side": "above"}, {"kind": "height", "to": 7}]},
    {"id": "hot-edge", "material": cell(12, 2, EMBER, RUST, SOOT), "masks": [{"kind": "blocks", "blocks": ["lava"], "side": "around", "within": 1.5}]},
    *[{"id": f"sulphur-{n}", "material": SULPHUR, "outline": oval(x, z, r, r * .7, 30 * n), "masks": [FLAT, NOISE(3, .3, n)]} for n, (x, z, r) in enumerate(((-50, 78, 5), (51, 60, 5), (10, 48, 5), (-28, 104, 5), (-46, 45, 4)))],
    {"id": "cloth-hall", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": "control", "parts": ["cloth"]}]},
    {"id": "scrub", "material": solid(32), "outline": {"type": "rectangle", "min_x": -62, "max_x": 62, "min_z": 18, "max_z": 122},
     "masks": [AIR, {"kind": "blocks", "blocks": ["gravel"], "side": "around", "within": 2}, {"kind": "cell", "to": .03}]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


def lava(name, level, outline):
    return {"kind": "fluid", "id": name, "shape": "basin", "level": level, "fluid": "lava", "outline": outline}


PLANT = [recipe("control", *SPAWN, "control-hall", room="spawn-red"), recipe("turbines", 22, 96, "turbine-house", height={"at": LEVEL + 1}), recipe("cooling", 42, 88, height={"at": LEVEL + 1}), recipe("dome", -24, 107),
         recipe("mast", -34, 104), recipe("cores", 50, 78, turn=90), recipe("main", 28, 90, "pipeline"), *row("crawler", "crawler", ((-20, 112, 90), (31, 45, 90), (48, 47))),
         *row("crates", ("crates", "crates-b"), ((-20, 100), (37, 108), (38, 33), (26, 107), (-3, 27)))]
WILD = [*row("vent", ("vent", "vent-small"), ((-50, 78), (51, 60), (10, 48), (-28, 104), (-46, 45))), *row("columns", ("columns", "columns-low", "columns-high"), ((-6, 23), (22, 23), (-47, 89), (43, 33), (-36, 25), (-49, 37))),
        *row("snag", ("snag", "snag-tall", "snag-low"), ((-46, 103), (-41, 107), (-49, 96), (36, 111), (31, 112), (50, 96), (-34, 40), (14, 34), (40, 46), (18, 58))), *row("log", "fallen", ((-44, 98), (24, 111), (28, 44, 90))),
        *row("clot", ("clot", "clot-small"), ((-22, 30), (-33, 34), (-41, 92), (-30, 95), (28, 34), (12, 24), (41, 28), (-50, 62))), *row("lamp", "lamp", ((-6, 93), (17, 82), (24, 79), (7, 38), (40, 79), (30, 33)))]
MID = [recipe("mid-low", 13, -5, "columns-low"), recipe("mid-clot", 14, 4, "clot-small")]
CAVES = [recipe("cave-vent", 24, 78, "vent-stub", height={"at": 9}), *[recipe(f"ember-{n}", x, z, "ember", height={"at": 9}) for n, (x, z) in enumerate(((12, 78), (23, 85), (15, 74)))], recipe("cave-crates", 23, 82, "crates-b", height={"at": 9})]
LAVAS = [lava("lake", LAKE, oval(px, pz, 12)), lava("well", WELL, oval(*BORE, 9)), *[lava(f"spout-lava-{n}", (LEVEL if b > 40 else round(flat_ground(a, b))) + 1, oval(a, b, r + 1)) for n, (a, b, r) in enumerate(SPOUTS)]]
props = [*PLANT, *WILD, *MID, *CAVES, *LAVAS, recipe("lookout", 80, 0, height={"at": 40}, mirrors=False)]
CLOSE = [thing["id"] for thing in (*PLANT, *WILD, *MID, *CAVES) if thing["id"] != "control"]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road")]


# ---------------------------------------------------------------- how it is played

sx, sz = SPAWN
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": sx + .5, "y": LEVEL + 1, "z": sz + .5}, "yaw": 180, "protection": [{"points": [[sx - 15, sz - 9], [sx + 8, sz - 9], [sx + 8, sz + 8], [sx - 15, sz + 8]]}],
                "house": {"wings": [{"corners": [[sx - 6, sz - 6], [sx + 6, sz + 6]]}], "style": None}, "doors": [{"edge": "north"}], "iron": [{"x": sx - 11.5, "y": LEVEL + 1, "z": sz - .5}]}],
    "destroyables": [{"owner": "red", "name": f"{name} Monument", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": x, "z": z}, "height": {"at": y}}
                     for name, (x, z), y in (("West", PEAK, LEDGE + 3), ("East", BORE, BORE_DECK + 3))],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-46, -24], [46, -24], [46, 24], [-46, 24]]}]},
    "observer": {"point": {"x": 80, "y": 41, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 75, "y": 42, "z": -3}, "facing": "south"}, {"point": {"x": 75, "y": 42, "z": 3}, "facing": "north"}]},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "ash", "biome": {"kind": "solid", "id": 2}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": made.ALL, "pieces": made.kinds(props, made.ALL), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
