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
from paint_rules import theme_rules  # noqa: E402

LEVEL, FRONT, MIDDLE = 20, 17, 15                                                         # top courses
BED, LAKE, SHELF, LEDGE, RIM = 5, 8, 11, 22, 34                                           # in the great crater
PEAK, BORE = (-18, 64), (31, 66)                                                          # the two monuments
WELL, BORE_DECK = 13, 21                                                                  # the lava under the rig, and its deck
SPOUTS = ((-43, 31, 5), (21, 39, 4))                                        # small craters: a place and the reach of their lava
SPAWN = (4, 114)
YARD = 25                                                                                 # the top of the plant's terrace, five over the land
TERRACE = ((-47, 106, -14, 122), (-14, 102, 14, 124), (14, 91, 56, 124))                  # its three parts: observatory, spawn, plant; x0, z0, x1, z1
PLATE = [(-47, 106), (-14, 106), (-14, 102), (14, 102), (14, 91), (56, 91), (56, 124), (-14, 124), (-14, 122), (-47, 122)]
FLIGHTS = ((0, 8, 102), (17, 21, 91))                                                     # the stairs down from it: first and last column, and the terrace's edge
GATES = (math.radians(74), math.radians(-52))                                             # where the wall is cut: toward the spawn, toward the front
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
    return max(max(0., min(1., (.44 - abs((angle - at + math.pi) % math.tau - math.pi)) / .14)) for at in GATES)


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


def off_plate(x, z):
    """How far a place lies outside the made ground of the plant."""
    out = lambda x0, z0, x1, z1: math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))
    return min(out(*part) for part in TERRACE)


def ground(x, z):
    """The land, easing down to the plate where the mountain comes near it."""
    high = wild(x, z)
    return LEVEL + (high - LEVEL) * max(0., min(1., (off_plate(x, z) - 8) / 12))


def wild(x, z):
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


COAST = [(-40, 19), (-22, 22), (-4, 19), (14, 22), (32, 19), (46, 25), (54, 38), (53, 54), (58, 70), (60, 86), (58, 104), (53, 120), (26, 121), (6, 121), (-16, 120), (-34, 119), (-50, 113), (-59, 94), (-63, 70),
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


def level(name, height, theme, **outline):
    return {"id": name, "operation": "add", "relief_scope": "hold", "floor": 0, "height": height + 1, "theme": theme, **outline}


works = [level("plate", YARD, "plate", type="polygon", vertices=[list(at) for at in PLATE])]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}},
    {"id": "works", "name": "Works", "base_y": 0, "layout": {"shapes": works, "groups": [{"id": "works", "name": "Works", "mirrors": True, "shapeIds": ["plate"]}]}}]}


def oval(x, z, r, deep=None, turn=0, **rest):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": r, "radius_z": deep or r, "turn": turn, **rest}


def way(radius, *points, seed=1):
    return {"type": "polyline", "radius": radius, "rough": {"cell": 9, "share": .2, "seed": seed}, "vertices": [list(at) for at in points]}


px, pz = PEAK
CAVE = (18, 80)
modifiers = [
    *[{"id": f"{name}-bed", "op": "road", "grade": .4, "shoulder": 3, "mask": {"areas": [{"type": "polyline", "radius": 2.4, "vertices": [list(at) for at in points]}]}} for name, points in (("up", ((4, 92), (-4, 89), (-13, 86), (-18, 82))), ("east", ((19, 80), (18, 74), (19, 67))), ("cross", ((5, 91), (12, 85), (15, 80), (19, 79))))],
    {"id": "clinker", "op": "noise", "seed": 9, "sizes": [{"cell": 11, "octaves": 2, "rise": 3}], "mask": {"areas": [oval(-52, 98, 8, 12), oval(50, 40, 7, 13), oval(20, 114, 14, 5)]}},
    {"id": "tube", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 4, "mask": {"areas": [way(2.3, (-12, 24, 18), (-13, 33, 14), (-15, 42, 12), (px, pz - 13, 12))]}},
    {"id": "gut", "op": "tunnel", "brush": "boulder", "cover": 2, "seed": 5, "mask": {"areas": [way(2.3, (px + 13, pz + 1, 12), (px + 21, pz + 5, 11), (10, 73, 10), (CAVE[0], CAVE[1] - 4, 9), seed=2)]}},
    {"id": "hall", "op": "chamber", "floor": 9, "height": 7, "cover": 3, "mask": {"areas": [oval(*CAVE, 9, 7, rough={"cell": 6, "share": .15, "seed": 3})]}},
    {"id": "pool", "op": "chamber", "floor": 8, "height": 3, "cover": 3, "mask": {"areas": [oval(CAVE[0] - 1, CAVE[1] + 1, 6, 3.4)]}},
    {"id": "back-tube", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 7, "mask": {"areas": [way(2.2, (25, 81, 9), (36, 85, 10), (46, 84, 13), (53, 78, 20), seed=3)]}},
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
THEMES = {"ash": theme_rules(STRATA, STRATA, bands("slope", (DUST, 40), (CRUST, 56), (STRATA, 40)), 2),
          "plate": {"paint": [{"id": "fill", "material": STRATA}, {"id": "wall", "material": solid(98), "masks": [{"kind": "height", "from": 14}, {"kind": "blocks", "blocks": ["air"], "side": "beside"}]},
                              {"id": "surface", "material": solid(43), "masks": [{"kind": "depth", "to": 1}]}]}}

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


def lane(name, x0, z0, x1, z1):
    """A lane over the plate, for feet and tracks."""
    return {"id": name, "material": ANDESITE, "outline": {"type": "rectangle", "min_x": x0, "min_z": z0, "max_x": x1 + 1, "max_z": z1 + 1}, "masks": [{"kind": "blocks", "of": "plate"}, {"kind": "depth", "to": 1}]}


paint = [
    {"id": "crest", "material": cell(8, 4, RUST, UMBER, COPPER), "outline": oval(px, pz, 27), "masks": [{"kind": "height", "from": 30}, {"kind": "depth", "to": 2}]},
    {"id": "ledge", "material": CRUST, "outline": oval(px, pz, 20.6), "masks": [FLAT]},
    {"id": "shelf", "material": cell(9, 3, RUST, SOOT, SOOT), "outline": oval(px, pz, 15.4), "masks": [FLAT, {"kind": "height", "to": 13}]},
    {"id": "bore-lip", "material": cell(8, 4, RUST, UMBER), "outline": oval(*BORE, 12.5), "masks": [FLAT]},
    *[{"id": f"spout-{n}", "material": cell(8, 3, RUST, UMBER), "outline": oval(a, b, r + 3.4)} for n, (a, b, r) in enumerate(SPOUTS)],
    *flow("flow-west", 3.4, (-44, 60), (-52, 56), (-62, 53)), *flow("flow-front", 3.2, (-26, 38), (-29, 30), (-27, 19)), *flow("flow-back", 3, (-44, 84), (-52, 94), (-57, 104)),
    {"id": "kerb", "material": STEEL, "masks": [{"kind": "blocks", "of": "plate"}, {"kind": "depth", "to": 1}, {"kind": "blocks", "of": "plate", "side": "across", "within": 1, "not": True}]},
    lane("lane-front", 11, 98, 14, 123), lane("lane-north", 15, 92, 23, 99), lane("lane-hall", -13, 103, 14, 106), lane("lane-back", 15, 119, 55, 121), lane("lane-watch", -20, 112, -14, 114),
    road("up", 1.8, (4, 92), (-4, 89), (-13, 86), (-18, 82)), road("east", 1.8, (19, 80), (18, 74), (19, 67)), road("cross", 1.8, (5, 91), (12, 85), (15, 80), (19, 79)), road("front-peak", 1.8, (-6, 49), (2, 34), (4, 22)),
    road("front-bore", 1.8, (43, 66), (47, 60), (45, 52), (34, 40), (34, 21)), road("link", 1.6, (4, 28), (14, 28), (34, 28)),
    {"id": "spawn-floor", "material": solid(43), "outline": {"type": "rectangle", "min_x": SPAWN[0] - 5, "min_z": SPAWN[1] - 6, "max_x": SPAWN[0] + 6, "max_z": SPAWN[1] + 6}, "masks": [{"kind": "height", "from": YARD, "to": YARD + 1}, {"kind": "blocks", "of": "house", "not": True}]},
    *[{"id": f"{name}-floor", "material": cell(9, 3, SOOT, ASH), "masks": [{"kind": "blocks", "blocks": ["air"], "of": name, "side": "above"}]} for name in ("tube", "gut", "hall", "pool", "back-tube")],
    *[{"id": f"{name}-walls", "material": STRATA, "masks": [{"kind": "blocks", "of": name, "side": "beside"}]} for name in ("tube", "gut", "hall", "pool", "back-tube")],
    {"id": "ribs", "material": solid(159, 15), "masks": [AIR, {"kind": "blocks", "of": "hall"}, {"kind": "blocks", "of": "ground", "side": "above"}, {"kind": "cell", "seed": 11, "cellSize": 1, "jitter": 0, "rise": 1, "to": .09}]},
    {"id": "tips", "material": solid(139), "masks": [AIR, {"kind": "blocks", "of": "hall"}, {"kind": "blocks", "of": "ribs", "side": "above"}]},
    {"id": "cave-lava", "material": solid(11), "masks": [{"kind": "blocks", "blocks": ["air"], "of": "pool", "side": "above"}, {"kind": "height", "to": 7}]},
    {"id": "hot-edge", "material": cell(12, 2, EMBER, RUST, SOOT), "masks": [{"kind": "blocks", "blocks": ["lava"], "side": "around", "within": 1.5}]},
    *[{"id": f"sulphur-{n}", "material": SULPHUR, "outline": oval(x, z, r, r * .7, 30 * n), "masks": [FLAT, NOISE(3, .3, n)]} for n, (x, z, r) in enumerate(((-50, 78, 5), (51, 60, 5), (10, 48, 5), (-46, 45, 4)))],
    {"id": "scrub", "material": solid(32), "outline": {"type": "rectangle", "min_x": -62, "max_x": 62, "min_z": 18, "max_z": 122},
     "masks": [AIR, {"kind": "blocks", "blocks": ["stained clay"], "side": "below"}, {"kind": "blocks", "blocks": ["gravel"], "side": "around", "within": 2}, {"kind": "cell", "to": .03}]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style if isinstance(style, str) else style[n % len(style)], turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


def lava(name, level, outline):
    return {"kind": "fluid", "id": name, "shape": "basin", "level": level, "fluid": "lava", "outline": outline}


foot = lambda x, z: round(ground(x, z))
cells = {(x, z) for x0, z0, x1, z1 in TERRACE for x in range(x0, x1) for z in range(z0, z1)}
made.ALL |= {"main-west": made.main_west(foot), "main-east": made.main_east(foot), "links": made.links(), "flight-hall": made.flight(*FLIGHTS[0], LEVEL, YARD), "flight-rig": made.flight(*FLIGHTS[1], LEVEL, YARD),
             "bastion": made.bastion(cells, FLIGHTS, YARD, lambda x, z: foot(x, z) + 1 if inside(x, z) else 10)}
WELLS = [recipe("platform", *PEAK, height={"at": LEDGE}), recipe("rig", *BORE, height={"at": BORE_DECK})]
MAINS = [*[recipe(name, 0, 0, height={"at": 1}) for name in ("flight-hall", "flight-rig", "bastion", "main-west", "main-east")], recipe("links", 0, 6, height={"at": YARD + 1})]
PLANT = [recipe("control", *SPAWN, "control-hall", **{"for": "spawn-red"}), recipe("turbines", 32, 109, "turbine-hall"), *row("drum", "separator", ((28, 95), (36, 95))), *row("tower", "tower", ((48, 104), (48, 115))),
         *row("transformer", "transformer", ((17, 104), (17, 111))), recipe("gantry", 15, 109), recipe("crane", -10, 109), recipe("dish", -39, 114), recipe("dome", -28, 114, "observatory"),
         recipe("crawler-0", -10, 117, "crawler"), recipe("crawler-1", 48, 95, "crawler", turn=90), recipe("cores", -21, 117)]


def scatter():
    """The burnt wood, the vents and the basalt: each on ground level over its whole foot, clear of the plant, the roads, the craters and the coast."""
    ways = [[(at[0], at[1]) for at in rule["outline"]["vertices"]] for rule in paint if rule.get("label") == "path"]
    def to_way(x, z):
        best = 99
        for points in ways:
            for (ax, az), (bx, bz) in zip(points, points[1:]):
                t = max(0, min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / max(1, (bx - ax) ** 2 + (bz - az) ** 2)))
                best = min(best, math.dist((x, z), (ax + t * (bx - ax), az + t * (bz - az))))
        return best
    spots, rows = [], []
    for n, (x, z) in enumerate(sorted(((x, z) for x in range(-58, 60) for z in range(20, 120)), key=lambda at: (at[0] * 7919 + at[1] * 104729) % 9973)):
        road, plate = to_way(x, z), off_plate(x, z)
        if min(math.dist((x, z), PEAK) - 24, math.dist((x, z), BORE) - 18, *(math.dist((x, z), at[:2]) - at[2] - 6 for at in SPOUTS)) < 1 or any(math.dist((x, z), at) < 7 for at in spots) or plate < 6 or 12 < x < 26 and z > 76:
            continue
        for k in range(len(SCENE)):
            style, foot, apart = SCENE[(len(rows) + k) % len(SCENE)]
            around = {round(ground(x + a, z + b)) for a in range(-foot, foot + 1) for b in range(-foot, foot + 1)}
            if (len(around) == 1 and plate >= foot + 3 and road >= foot + 5 and all(math.dist((x, z), at) >= apart for at in spots)
                    and all(inside(x + a, z + b) for a in (-foot - 2, foot + 2) for b in (-foot - 2, foot + 2)) and not (abs(x - SPAWN[0]) < 14 and z > 88)):
                spots.append((x, z))
                rows.append(recipe(f"{style}-{len(rows)}", x, z, style, turn=90 * (n % 4)))
                break
    return rows


made.ALL |= {f"burnt-{n}": made.burnt(tall, n) for n, tall in enumerate((8, 10, 14))}
SCENE = [("burnt-1", 2, 11), ("burnt-0", 1, 10), ("vent", 3, 9), ("burnt-2", 2, 13), ("columns-low", 3, 8), ("burnt-0", 1, 10), ("clot", 3, 9), ("fallen", 4, 8), ("vent-small", 2, 9)]
WILD = [thing for thing in scatter() if math.dist((thing["x"], thing["z"]), (33, 87)) > 5]                      # clear of the east main
LAMPS = row("lamp", "lamp", ((-18, 108), (-44, 109), (13, 121), (23, 121), (42, 121), (53, 99), (24, 93), (-22, 83), (24, 73), (7, 38), (47, 64), (30, 33)))
MID = [recipe("mid-low", 13, -5, "columns-low"), recipe("mid-clot", 14, 4, "clot-small")]
CAVES = [*[recipe(f"ember-{n}", x, z, "ember", height={"at": 9}) for n, (x, z) in enumerate(((12, 78), (19, 85), (15, 75)))], recipe("cave-crates", 23, 82, "crates-b", height={"at": 9})]
LAVAS = [lava("lake", LAKE, oval(px, pz, 12)), lava("well", WELL, oval(*BORE, 9)), *[lava(f"spout-lava-{n}", (LEVEL if b > 40 else round(flat_ground(a, b))) + 1, oval(a, b, r + 1)) for n, (a, b, r) in enumerate(SPOUTS)]]
props = [*WELLS, *MAINS, *PLANT, *WILD, *LAMPS, *MID, *CAVES, *LAVAS, recipe("lookout", 80, 0, height={"at": 40}, mirrors=False),
         {"id": "marker", "kind": "object", "recipe": "valve", "for": "goal marker", "paint": "team"}, {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "team"}]
CLOSE = [thing["id"] for thing in (*WELLS, *MAINS, *PLANT, *WILD, *LAMPS, *MID, *CAVES) if thing["id"] != "control"]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road", "piece off goal marker", "piece over ground")] + [{"id": "piece off goal", "for": ["platform", "rig", "main-east"], "masks": []}, {"id": "piece keeps clear", "for": ["crane", "crawler-0", "gantry"], "masks": []}, {"id": "piece meets by face", "for": ["dish", "dome"], "masks": []}, {"id": "tree on soil", "for": ["tree"], "masks": []}, {"id": "observer floor level", "for": ["observer"], "masks": []},
              {"id": "piece off door approach", "for": ["flight-hall"], "masks": []}]


# ---------------------------------------------------------------- how it is played

sx, sz = SPAWN
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 180, "protection": [{"points": [[-3, 107], [11, 107], [11, 121], [-3, 121]]}, {"points": [[-11, 107], [-6, 107], [-6, 112], [-11, 112]]}],
                "house": {"wings": [{"corners": [[sx - 6, sz - 6], [sx + 6, sz + 6]]}], "style": None}, "doors": [{"edge": "north"}], "iron": [{"minX": -11, "minZ": 108, "renew": True}]}],
    "destroyables": [{"owner": "red", "name": f"{name} Monument", "recipe": "wellhead", "materials": "emerald block", "x": x, "z": z, "height": {"at": y}}
                     for name, (x, z), y in (("West", PEAK, LEDGE + 1), ("East", BORE, BORE_DECK + 1))],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-48, -26], [48, -26], [48, 26], [-48, 26]]}]},
    "observer": {"x": 80, "z": 0, "height": {"at": 41}, "turn": 90, "signHolders": [{"x": 75, "z": -3, "height": {"at": 42}, "turn": 0}, {"x": 75, "z": 3, "height": {"at": 42}, "turn": 180}]},
    "meta": {"name": "Fumarole"},
    "gamemodes": ["dtm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "ash", "biome": {"kind": "solid", "id": 2}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": made.ALL, "paints": {"team": [{"id": "team colour", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, made.ALL), "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
