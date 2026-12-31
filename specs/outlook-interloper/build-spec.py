#!/usr/bin/env python3
"""Interloper: a core and a monument a side on two long asteroids, with loose rocks to cross on and a belt of rocks and planets all round.

The map is its own half turn about 0, 0. Everything is written for the red team, whose rock lies at z > 0. The rock is a long lens that climbs
from its west end to its east end, and what hangs under it is the studio's underside.
"""
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path.insert(0, HERE)
import made  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "write"))
from paint_rules import theme_rules  # noqa: E402

MIDDLE, LONG, WIDE, LEAN = (0, 63), 78, 26, math.radians(13)                            # the long rock: its centre, its two reaches and the way it lies
LEVEL, CLIMB = 44, 13                                                                   # the top course at its centre, and what an end adds or takes


def on_rock(u, v):
    """The block a place along the long rock and across it lies in."""
    return round(MIDDLE[0] + u * math.cos(LEAN) - v * math.sin(LEAN)), round(MIDDLE[1] + u * math.sin(LEAN) + v * math.cos(LEAN))


MONUMENT, CORE, SPAWN, STATION, POWER, GREENHOUSE, DRILL = on_rock(-38, -4), (29, 58), (-5, 75), (54, 76), (22, 76), on_rock(-25, 11), on_rock(-62, 1)
TOWER, FLOOR = (56, 76), 53                                                             # where the dish stands, and the course of the deck
CRATERS = ((*MONUMENT, 13, 4), (12, 48, 7, 3), (-19, 45, 7, 3), (46, 60, 6, 2.5), (-10, 92, 5, 2), (-44, 76, 6, 2.5), (68, 66, 4, 1.5), (-70, 47, 4, 1.5), (14, 65, 3.5, 1.2), (-22, 80, 3, 1))


def smooth(low, high, value):
    t = max(0, min(1, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def along(x, z):
    """A place measured along the long rock and across it."""
    a, b = x - MIDDLE[0], z - MIDDLE[1]
    return a * math.cos(LEAN) + b * math.sin(LEAN), -a * math.sin(LEAN) + b * math.cos(LEAN)


def body(x, z):
    """The top course of the long rock before anything is pressed into it."""
    u, v = along(x, z)
    ground = LEVEL + CLIMB * u / LONG - 8 * (1 - math.sqrt(max(0, 1 - min(1, (u / LONG) ** 2 + (v / WIDE) ** 2) * .96)))
    return ground + .8 * math.sin(x / 9 + 1) * math.cos(z / 8)


FLATS = [(*at, reach, round(body(*at)) - sunk) for at, reach, sunk in ((MONUMENT, 5, 4), (CORE, 7, 0), (SPAWN, 11, 0), (STATION, 13, 0), ((8, 76), 3, 0), ((5, 58), 6, 0), (GREENHOUSE, 6, 0), (DRILL, 4, 0))]


def height(x, z):
    """The top course of the long rock: it leans, falls off at its flanks and is pitted, and lies level where a goal or a building stands."""
    ground = body(x, z)
    for a, b, reach, deep in CRATERS:
        far = math.hypot(x - a, z - b) / reach
        ground += -deep * max(0, 1 - far ** 2) * 1.2 + deep * .45 * math.exp(-((far - 1.1) / .22) ** 2)
    pull = [smooth(reach + 7, reach, math.hypot(x - a, z - b)) for a, b, reach, _ in FLATS]
    most = max(pull)
    if most:
        ground += (sum(part * flat[3] for part, flat in zip(pull, FLATS)) / sum(pull) - ground) * most
    return ground


def outline(at, long, wide, lean, seed, points=72):
    """The rim of a rock: an ellipse whose reach wanders."""
    out = []
    for n in range(points):
        turn = math.tau * n / points
        reach = 1 + .04 * math.sin(3 * turn + seed) + .02 * math.sin(5 * turn + 2 * seed)
        a, b = long * reach * math.cos(turn), wide * reach * math.sin(turn)
        out.append([round(at[0] + a * math.cos(lean) - b * math.sin(lean), 1), round(at[1] + a * math.sin(lean) + b * math.cos(lean), 1)])
    return out


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}}


DUST, RUST, BROWN, UMBER, SLATE, PINK = solid(159, 8), solid(172), solid(159, 12), solid(159, 7), solid(159, 9), solid(159, 0)
STONE, ANDESITE = solid(1), solid(1, 5)

def slice_of(rim, low, high):
    """The part of an outline between two values of x."""
    for bound, side in ((low, 1), (high, -1)):
        kept = []
        for a, b in zip(rim, rim[1:] + rim[:1]):
            into, out_of = side * (a[0] - bound) >= 0, side * (b[0] - bound) >= 0
            if into:
                kept.append(a)
            if into != out_of:
                kept.append([bound, round(a[1] + (b[1] - a[1]) * (bound - a[0]) / (b[0] - a[0]), 2)])
        rim = kept
    return rim


def long_rock():
    """The long rock in slices along x. A shape has one floor, and what hangs under it hangs only where that floor is near its top.

    A mesh is drawn down to the floor of a mesh beside it, so a strip one block wide stands between two slices at the height of the ground."""
    rim, out = outline(MIDDLE, LONG, WIDE, LEAN, 2), []
    for n, low in enumerate(range(-90, 90, 10)):
        part = slice_of(rim, low + 1, low + 10)
        if len(part) >= 3:
            floor = math.floor(min(height(x, z) for x, z in part)) - 1
            out.append({"id": f"long-rock-{n}", "type": "polygon", "operation": "add", "floor": floor, "theme": "rust", "vertices": part,
                        "points": [[x, z, round(max(1, height(x, z) + 1 - floor), 2)] for x in range(low - 3, low + 15, 2) for z in range(16, 122, 2)]})
        cut = [z for x, z in slice_of(rim, low, low + 1)]
        if len(cut) < 3:
            continue
        run = []
        for z in range(math.ceil(min(cut)), math.floor(max(cut)) + 1):
            top = round(height(low + .5, z + .5)) if z < math.floor(max(cut)) else None
            if run and run[2] != top:
                out.append({"id": f"seam-{n}-{len(out)}", "type": "rectangle", "operation": "add", "floor": run[2] - 2, "height": 3, "theme": "rust",
                            "min_x": low, "max_x": low + 1, "min_z": run[0], "max_z": z})
                run = []
            run = run or [z, z, top]
    return out


def step(name, at, long, wide, lean, top, seed, climb=0, craters=()):
    """A loose rock players cross on. `climb` is what its far end rises by, and a crater is its place, its reach and its depth."""
    points = []
    for x in range(round(at[0] - long) - 4, round(at[0] + long) + 5, 2):
        for z in range(round(at[1] - long) - 4, round(at[1] + long) + 5, 2):
            a, b = x - at[0], z - at[1]
            far = min(1, ((a * math.cos(lean) + b * math.sin(lean)) / long) ** 2 + ((-a * math.sin(lean) + b * math.cos(lean)) / wide) ** 2)
            ahead = max(-1, min(1, (a * math.cos(lean) + b * math.sin(lean)) / long))
            dent = 0
            for c, d, reach, deep in craters:
                off = math.hypot(x - c, z - d) / reach
                dent += -deep * max(0, 1 - off ** 2) * 1.2 + deep * .4 * math.exp(-((off - 1.1) / .22) ** 2)
            points.append([x, z, round(max(2, 7 + abs(climb) + climb * ahead - 4 * far ** 2 + dent), 2)])
    return {"id": name, "type": "polygon", "operation": "add", "floor": top - 6, "theme": "slate", "vertices": outline(at, long, wide, lean, seed, 36), "points": points}


TINT = {"kind": "teamTint", "blockId": 159, "neutral": solid(159)}
CABIN = FLATS[2][3]                                                                     # the course the cabin's floor lies in


def slab(name, x0, z0, x1, z1, floor, high, material):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": high, "material": material}


def ground(name, shapes, **underside):
    return {"id": name, "name": name.capitalize(), "base_y": 0, **({"underside": underside} if underside else {}), "layout": {"shapes": shapes, "groups": [{"id": f"{name}-all", "name": "All", "mirrors": True, "shapeIds": [s["id"] for s in shapes]}]}}


PITS = {"middle": ((11, -6, 5, 3), (-11, 6, 5, 3)), "near": ((-49, 6, 5, 3),), "far": ((50, 21, 5, 3),)}

sx, sz = SPAWN
x0, z0, x1, z1 = made.DECK
PLATE, SEAM, KERB, INNER = solid(43, 8), solid(1, 6), solid(159, 15), solid(155)
deck = [slab("deck", x0, z0, x1 + 1, z1 + 1, FLOOR - 1, 2, PLATE), slab("kerb-north", x0, z0, x1 + 1, z0 + 1, FLOOR - 1, 2, KERB), slab("kerb-south", x0, z1, x1 + 1, z1 + 1, FLOOR - 1, 2, KERB),
        slab("kerb-west", x0, z0, x0 + 1, z1 + 1, FLOOR - 1, 2, KERB), slab("kerb-east", x1, z0, x1 + 1, z1 + 1, FLOOR - 1, 2, KERB),
        *[slab(f"seam-{x}", x, z0 + 1, x + 1, z1, FLOOR - 1, 2, SEAM) for x in (22, 33, 45, 56, 63)],
        *[slab(f"floor-{n}", a, b, c + 1, d + 1, FLOOR - 1, 2, SEAM) for n, (a, b, c, d) in enumerate(((17, 72, 27, 80), (38, 72, 52, 80), (52, 71, 60, 81), (60, 73, 66, 79), (28, 74, 37, 78)))],
        *[slab(f"inlay-{n}", a, b, c + 1, d + 1, FLOOR - 1, 2, INNER) for n, (a, b, c, d) in enumerate(((19, 74, 25, 78), (40, 74, 50, 78), (54, 73, 58, 79), (62, 75, 64, 77), (28, 76, 37, 76)))]]
deck = [{**shape, "relief_scope": "hold"} for shape in deck]
asteroids = [*long_rock(), step("middle-rock", (0, 0), 25, 10, -.55, 39, 1, craters=PITS["middle"]), step("near-rock", (-48, 7), 17, 8, .7, 34, 4, 3, PITS["near"]), step("far-rock", (50, 21), 16, 7, 2.3, 40, 6, -3, PITS["far"])]
layout = {"layers": [
    ground("asteroids", asteroids, edge=4, taper=.9, undulation=1.5, seed=7),
    ground("deck", deck),
]}

DEEP = cell(12, 7, UMBER, BROWN, UMBER, BROWN, rise=4)
THEMES = {
    "rust": theme_rules(DEEP, DEEP, bands("slope", (cell(3, 11, DUST, DUST, RUST, DUST), 42), (cell(4, 8, BROWN, RUST), 14), (DEEP, 40)), 2),
    "slate": theme_rules(cell(7, 5, SLATE, ANDESITE, SLATE, rise=3), cell(7, 5, SLATE, ANDESITE, SLATE, rise=3), cell(6, 4, ANDESITE, STONE, SLATE), 2),
}


def round_(x, z, wide, deep=None):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": wide, "radius_z": deep or wide}


def line(radius, *points, seed=2, share=.25):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": 8, "share": share, "seed": seed}, "vertices": [[x, z] for x, z in points]}


HEARTS = [("long", MIDDLE, LONG - 14, WIDE - 11, LEAN, 8, 10), ("long-core", MIDDLE, LONG - 24, 7, LEAN, 8, 13),
          ("middle", (0, 0), 16, 4, -.55, 6, 7), ("near", (-48, 7), 9, 2.5, .7, 5, 5), ("far", (50, 21), 7, 2, 2.3, 5, 5)]
GENTLE = {"kind": "slope", "to": 46}
paint = [
    {"id": "pale-dust", "material": PINK, "outline": {"type": "polygon", "vertices": outline(MIDDLE, LONG, WIDE, LEAN, 2)}, "masks": [GENTLE, {"kind": "noise", "seed": 5, "scale": 18, "from": .64}]},
    *[{"id": f"rays-{n}", "material": PINK, "outline": round_(a, b, reach * 1.7), "masks": [GENTLE, {"kind": "noise", "seed": 60 + n, "scale": 3, "from": .68}]} for n, (a, b, reach, _) in enumerate(CRATERS)],
    *[{"id": f"crater-{n}", "material": cell(42, 4, BROWN, UMBER, BROWN), "outline": round_(a, b, reach * .8), "masks": []} for n, (a, b, reach, _) in enumerate(CRATERS)],
    *[{"id": f"track-{n}", "material": cell(43, 2, RUST, DUST, RUST), "outline": line(1.6, *way, seed=3 + n), "masks": [{"kind": "slope", "to": 50}]} for n, way in enumerate((
        ((sx, sz - 10), on_rock(-16, 0), on_rock(-28, -3), MONUMENT, on_rock(-56, -1)), ((sx, sz - 10), on_rock(10, -3), on_rock(18, -6), CORE, on_rock(38, -3), on_rock(45, -7)), (on_rock(18, -6), on_rock(21, 5))))],
    *[{"id": f"pit-{name}-{n}", "material": cell(46, 3, solid(159, 15), UMBER, solid(159, 15)), "outline": round_(a, b, reach * .75), "masks": []} for name, pits in PITS.items() for n, (a, b, reach, _) in enumerate(pits)],
    {"id": "ore", "material": solid(15), "outline": {"type": "polygon", "vertices": [[-90, -20], [90, -20], [90, 110], [-90, 110]]}, "masks": [{"kind": "noise", "seed": 21, "scale": 14, "rise": 14, "from": .56}, {"kind": "electric", "seed": 22, "scale": 9, "rise": 9, "from": .86}]},
    *[{"id": f"heart-{name}", "material": solid(7), "outline": {"type": "ellipse", "center_x": at[0], "center_z": at[1], "radius": long, "radius_z": wide, "turn": round(math.degrees(lean), 1)},
       "masks": [{"kind": "depth", "from": low, "to": high}]} for name, at, long, wide, lean, low, high in HEARTS],              # what no TNT takes away
    *[{"id": f"pad-{n}", "material": stuff, "outline": round_(sx + .5, sz + .5, reach), "masks": [GENTLE]} for n, (stuff, reach) in enumerate(((solid(159, 15), 10.4), (solid(43, 8), 9.4), (solid(1, 6), 7.4), (solid(43, 8), 6.4)))],
    *[{"id": f"laid-{shape['id']}", "material": shape["material"], "outline": {"type": "rectangle", **{side: shape[side] for side in ("min_x", "min_z", "max_x", "max_z")}},
       "masks": [{"kind": "blocks", "of": shape["id"]}]} for shape in deck],                                        # no dust and no ore on the deck
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def top(at, over=1):
    """The course a building's lowest blocks lie in. With `over` 0 its floor is the ground itself, so a chest stands on ground."""
    return {"at": next(flat[3] for flat in FLATS if flat[:2] == at) + over}


def stacks(*rows):
    """The stacks of a chest: a name, how many in a stack, how many stacks, and a damage value."""
    return [{"item": item, "count": count, "damage": data} for item, count, times, data in rows for _ in range(times)]


POWDER = stacks(("tnt", 64, 27, 0))
SPARKS = stacks(("redstone", 64, 6, 0), ("redstone_torch", 64, 4, 0), ("repeater", 64, 4, 0), ("comparator", 64, 1, 0), ("lever", 64, 2, 0), ("stone_button", 64, 2, 0), ("stone_pressure_plate", 64, 2, 0),
                ("sticky_piston", 64, 1, 0), ("piston", 64, 1, 0), ("redstone_block", 64, 2, 0), ("flint_and_steel", 1, 2, 0))
CASING = stacks(("stonebrick", 64, 8, 0), ("stone_slab", 64, 4, 0), ("cobblestone_wall", 64, 1, 0), ("ladder", 64, 2, 0), ("fence", 64, 1, 0), ("trapdoor", 64, 1, 0), ("dispenser", 64, 2, 0), ("water_bucket", 1, 8, 0))
# where a chest stands in a building: its place from the building's own, the way it looks, and what is in it
DEPOTS = {"power": ((18, 73, 180, POWDER), (26, 73, 180, POWDER), (18, 79, 0, POWDER), (26, 79, 0, POWDER), (20, 79, 0, SPARKS), (24, 79, 0, CASING)),
          "store": ((65, 74, 270, POWDER), (65, 76, 270, POWDER), (65, 78, 270, POWDER), (62, 74, 180, SPARKS), (62, 78, 0, CASING))}
chests = [{"id": f"{name}-chest-{n}", "kind": "chest", "x": x, "z": z, "turn": turn, "height": {"at": FLOOR + 1}, "items": items}
          for name, places in DEPOTS.items() for n, (x, z, turn, items) in enumerate(places)]


DRIFTS = {}


def drift(name, laid):
    """Many floating bodies as one piece round the map's middle, so the studio judges them once and not body by body."""
    low = min(at[1] for _, at, _ in laid)
    DRIFTS[name] = made.together([(made.ALL[style], (x, y - low, z), turn) for style, (x, y, z), turn in laid])
    return [recipe(name, 0, 0, height={"at": low})]


def belt():
    """The rocks of the belt, each as far from its neighbours, the planets, the rocket and the beam as its size asks. The other half is their half turn."""
    taken = [(at, reach) for _, at, reach in HEAVENS]
    held = [(TOWER[0] + a, FLOOR + b, TOWER[1] + c) for a, b, c in (made.ahead(far) for far in range(0, 80, 8))]
    taken += [(at, 12) for at in held]
    names, out = [*made.FAR] * 6 + [*made.NEAR] * 8, []                                      # the large ones first
    missed = 0
    for n in range(40000):
        if not names:
            break
        if missed > 1500:                                                                   # no room for one this large
            names, missed = [name for name in names if name != names[0]], 0
            continue
        missed += 1
        turn, far = math.pi * made.grain(n, 1, 7), 60 + 140 * math.sqrt(made.grain(n, 2, 7))
        name = names[0]
        size = {**made.FAR, **made.NEAR}[name][0]
        at = (round(far * math.cos(turn)), round(size + 4 + (150 - size) * made.grain(n, 3, 7)), round(far * math.sin(turn)))
        if abs(at[0]) < 92 + size and at[2] < 108 + size and not (at[1] > 92 + size and name in made.NEAR):    # the fight is left free
            continue
        both = [at, (-at[0], at[1], -at[2])]
        if any(math.dist(one, other) < size + reach + 5 for one in both for other, reach in taken):
            continue
        taken += [(one, size) for one in both]
        names.pop(0)
        missed = 0
        out.append((name, at, n % 4))
    return drift("belt", out)


HEAVENS = [("giant", (0, 128, 0), 33), ("rocket", (112, 74, 20), 48), ("blue", (-150, 120, 70), 20), ("moon", (-112, 142, 92), 11), ("ember", (90, 150, 130), 14), ("violet", (150, 60, 120), 25)]
HEAVENS += [(name, (-x, y, -z), reach) for name, (x, y, z), reach in HEAVENS[1:]]
def scattered():
    """Clouds of small fragments round the rocks and far below them, clear of the ways across."""
    out, taken = [], []
    for n in range(4000):
        if len(out) == 34:
            break
        x, z, y = round(-105 + 210 * made.grain(n, 1, 3)), round(118 * made.grain(n, 2, 3)), round(4 + 74 * made.grain(n, 3, 3) ** 1.6)
        u, v = along(x, z)
        over = (u / (LONG + 9)) ** 2 + (v / (WIDE + 11)) ** 2 < 1
        if over and y > 8 or abs(x) < 80 and z < 48 and y > 14 or z < 12 or -4 < x < 48 and z > 78 and 40 < y < 78 or any(math.dist((x, y, z), other) < 24 for other in taken):
            continue
        taken.append((x, y, z))
        out.append((f"bits-{n % 6}", (x, y, z), n % 4))
    return drift("fragments", out)


UNDER = {(x, z): FLOOR - 2 - round(height(x + .5, z + .5)) for x, z in made.LEGS}
BUILT = {"base": made.base(UNDER)}


def lying(name, x, z, style=None, sunk=0, **rest):
    """A piece on the ground at a place, its lowest course over the ground there."""
    return recipe(name, x, z, style, height={"at": round(height(x + .5, z + .5)) + 1 - sunk}, **rest)


props = [
    {"id": "landing", "kind": "object", "recipe": "landing", "for": "observer"},                         # where those who watch stand
    recipe("lander", *SPAWN, **{"for": "spawn-red"}, height={"at": CABIN}), recipe("greenhouse", *GREENHOUSE, turn=90, height=top(GREENHOUSE, 0)), recipe("drill", *DRILL, height=top(DRILL)),
    recipe("base", *made.BASE, height={"at": FLOOR}), recipe("beam", *TOWER, height={"at": FLOOR}), recipe("satellite", *TOWER, height={"at": FLOOR}),
    recipe("way-up", 13, 76, "flight", height={"at": FLOOR}), recipe("way-north", 45, 67, "steps", turn=90, height={"at": FLOOR}), recipe("cradle", *CORE, height={"at": next(f[3] for f in FLATS if f[:2] == CORE) + 1}),
    lying("rover", 5, 60, turn=180), recipe("crates-a", -22, 57, "crates", height={"at": 41}), lying("crates-b", 56, 63, "crates"),
    lying("meteorite", 12, 48), lying("shards-a", -19, 45, "shards"), lying("probe", 46, 60), lying("shards-b", -44, 76, "shards", turn=90),
    {"id": "marker", "kind": "object", "recipe": "comet", "for": "goal marker", "paint": "team"}, {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "team"},
    *[recipe(name, at[0], at[2], height={"at": at[1]}) for name, at, _ in HEAVENS[:6]], *chests, *scattered(), *belt(),
]
RECIPES = {**{name: how for name, how in made.ALL.items() if name not in {**made.FAR, **made.NEAR} and not name.startswith("bits-")}, **BUILT, **DRIFTS}
TINTED = [piece["id"] for piece in props if piece.get("recipe") and "for" not in piece or piece["id"] == "lander"]
TINTED = [name for name in TINTED if any(part["name"] == "team" for part in RECIPES[next(piece["recipe"] for piece in props if piece["id"] == name)]["parts"])]      # what has blocks in its team's colour
SOLID = [piece["id"] for piece in props if piece["id"] not in ("marker", "pad")]
placement = [{"id": rule, "for": ["cradle"], "masks": []} for rule in ("piece off goal", "piece off goal marker")] + [{"id": rule, "for": SOLID, "masks": []} for rule in ("piece off drawn object", "piece off object", "piece off chest", "piece keeps clear", "piece off kept clear")]
HOME = [[sx - 6, sz - 6], [sx + 7, sz - 6], [sx + 7, sz + 7], [sx - 6, sz + 7]]
GUARD = [{"name": "projectile_protection", "level": 1}]
QUICK, WORN = [{"name": "efficiency", "level": 1}], {"unbreakable": True, "enchantments": GUARD}
KIT = {"id": "spawn-kit", "clear": True, "items": [
    {"slot": 0, "material": "iron sword", "unbreakable": True}, {"slot": 1, "material": "bow", "unbreakable": True, "enchantments": [{"name": "infinity", "level": 1}]},
    {"slot": 2, "material": "diamond pickaxe", "unbreakable": True, "enchantments": QUICK}, {"slot": 3, "material": "iron axe", "unbreakable": True, "enchantments": QUICK},
    {"slot": 4, "material": "wood", "amount": 64}, {"slot": 5, "material": "stained clay", "amount": 32, "teamColor": True}, {"slot": 7, "material": "water bucket"}, {"slot": 8, "material": "golden apple"},
    {"slot": 28, "material": "arrow"}, {"slot": 29, "material": "shears", "unbreakable": True}, {"slot": 30, "material": "iron spade", "unbreakable": True}],
    "helmet": {"material": "leather helmet", "teamColor": True, **WORN}, "chestplate": {"material": "leather chestplate", "teamColor": True, **WORN}, "leggings": {"material": "chainmail leggings", **WORN},
    "boots": {"material": "leather boots", "teamColor": True, **WORN}, "effects": [{"type": "damage resistance", "duration": "5s", "amplifier": 100}, {"type": "night vision"}]}
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "kits": [KIT], "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}], "maxPlayers": 16,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 180, "doors": [{"edge": "north"}],
                "protection": [{"points": HOME}], "house": {"wings": [{"corners": [[sx - 6, sz - 6], [sx + 5, sz + 5]]}], "style": None}}],
    "cores": [{"owner": "red", "name": "Core", "x": CORE[0], "z": CORE[1], "recipe": "reactor", "height": {"over": 6}}],
    "destroyables": [{"owner": "red", "name": "Monument", "recipe": "crystal", "materials": "emerald block", "x": MONUMENT[0], "z": MONUMENT[1], "height": {"over": 4}}],
    "build": {"maxHeight": 72, "areas": [{"points": [[-90, -116], [90, -116], [90, 116], [-90, 116]]}],          # over the rocks too: PGM reads ground with nothing at y 0 as void
              "holes": [{"points": HOME}]},
    "observer": {"x": 0, "z": 0, "height": {"at": 147}, "turn": 180, "head": made.CLAUDE, "signHolders": [{"x": 0, "z": -3, "turn": 180}, {"x": 0, "z": 4, "turn": 0}]},
    "meta": {"name": "Interloper"}, "gamemodes": ["dtcm"],
}
refinement = {
    "themes": THEMES, "mapTheme": "rust", "biome": {"kind": "solid", "id": 1}, "modifiers": [], "paint": paint + [{"id": f"team-{name}", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": name, "parts": ["team"]}]} for name in TINTED],
    "dressing": {"recipes": RECIPES, "paints": {"team": [{"id": "team colour", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, RECIPES), "placement": placement}, "roomStyles": {"spawn": None}, "authors": ["Opus 5.6"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        out.write(re.sub(r"\[\s+(-?[\d.]+(?:,\s+-?[\d.]+)*)\s+\]", lambda row: "[" + re.sub(r"\s+", " ", row[1]) + "]", json.dumps(document, indent=1)))
        out.write("\n")
