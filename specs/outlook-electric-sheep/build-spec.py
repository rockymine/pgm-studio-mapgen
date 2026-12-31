#!/usr/bin/env python3
"""Electric Sheep: two floating pastures, each with a huge machine in a coat of wool that the other team shears off.

The board is its own half turn about 0, 0. Everything is written for the red team, whose pasture lies at z > 0.
"""
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import made  # noqa: E402
import showcase  # noqa: E402
from paint_rules import theme_rules  # noqa: E402

GROUND = 44                                                                             # the top course of the level land
SHEEP, SPAWN, WORKSHOP, WINDMILL, PADDOCK, BATTERY = (-4, 50), (-14, 91), (34, 87), (-43, 72), (43, 62), (10, 76)
FLATS = [(*at, a, b, GROUND + up) for at, a, b, up in ((SHEEP, 24, 14, 0), (SPAWN, 9, 10, 1), (WORKSHOP, 10, 8, 1), (WINDMILL, 5, 5, 3), (PADDOCK, 9, 7, 1), (BATTERY, 5, 5, 0))]


def smooth(low, high, value):
    t = max(0, min(1, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def height(x, z):
    """The top course of the pasture: it rolls, climbs a little to the back, and lies level where something stands."""
    ground = GROUND + 1.2 + 1.5 * math.sin(x / 11 + .6) * math.cos(z / 10) + 3.2 * smooth(70, 104, z) * smooth(8, 45, abs(x)) + 1.0 * math.sin((x + z) / 17)
    ground -= 1.8 * smooth(36, 26, z)
    pull = [smooth(1.55, 1, math.hypot((x - a) / wide, (z - b) / far)) for a, b, wide, far, _ in FLATS]
    most = max(pull)
    if most:
        ground += (sum(part * flat[4] for part, flat in zip(pull, FLATS)) / sum(pull) - ground) * most
    return ground


def outline(at, wide, far, seed, points=64, square=2.4):
    out = []
    for n in range(points):
        turn = math.tau * n / points
        c, s = math.cos(turn), math.sin(turn)
        reach = (abs(c) ** square + abs(s) ** square) ** (-1 / square) * (1 + .035 * math.sin(3 * turn + seed) + .025 * math.sin(7 * turn + 2 * seed))
        out.append([round(at[0] + wide * reach * c, 1), round(at[1] + far * reach * s, 1)])
    return out


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}}


GRASS, DIRT, COARSE, STONE, ANDESITE, DIORITE, SMOOTH = solid(2), solid(3), solid(3, 1), solid(1), solid(1, 5), solid(1, 3), solid(1, 6)
BLACK, AMBER = solid(159, 15), solid(159, 1)
TEAM_WOOL = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}
TEAM_CLAY = {"kind": "teamTint", "blockId": 159, "neutral": solid(159)}


def rock(name, at, wide, far, seed, top):
    """A stepping rock: a small pasture that falls a little at its rim."""
    points = [[x, z, round(5.5 - 1.2 * min(1.4, math.hypot((x - at[0]) / wide, (z - at[1]) / far)) ** 2, 2)]
              for x in range(at[0] - wide - 4, at[0] + wide + 5, 2) for z in range(at[1] - far - 4, at[1] + far + 5, 2)]
    return {"id": name, "type": "polygon", "operation": "add", "floor": top - 4, "theme": "pasture", "vertices": outline(at, wide, far, seed, 32, 2), "points": points}


def box(name, x0, z0, x1, z1, floor, high, material):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": high, "material": material}


FLOOR = 38
land = {"id": "pasture", "type": "polygon", "operation": "add", "floor": FLOOR, "theme": "pasture", "vertices": outline((0, 65), 58, 40, 1),
        "points": [[x, z, round(height(x, z) + 1 - FLOOR, 2)] for x in range(-66, 67, 2) for z in range(18, 113, 2)]}
rocks = [land, rock("middle-rock", (0, 0), 19, 11, 2, GROUND - 1), rock("east-rock", (45, 13), 9, 8, 4, GROUND - 1), rock("west-rock", (-40, 13), 9, 8, 6, GROUND - 1)]


def blanket():
    """The blanket in the colour of the team, laid as boxes over the back: one for each run of columns that are alike."""
    columns, out = {}, []
    for x, y, z in made.blanket():
        columns.setdefault((z, x), []).append(y)
    run = None
    for (z, x), ys in sorted(columns.items()):
        low, high = min(ys), max(ys)
        if run and run[0] == z and run[2] == x and run[3:] == [low, high]:
            run[2] = x + 1
            continue
        if run:
            out.append(run)
        run = [z, x, x + 1, low, high]
    out.append(run)
    return [box(f"blanket-{n}", SHEEP[0] + x0, SHEEP[1] + z, SHEEP[0] + x1, SHEEP[1] + z + 1, GROUND + 1 + low, high - low + 1, TEAM_WOOL) for n, (z, x0, x1, low, high) in enumerate(out)]


sx, sz = SPAWN
colours = [box("band-back", sx - 5, sz + 6, sx + 5, sz + 7, GROUND + 5, 2, TEAM_CLAY), box("sill-west", sx - 4, sz - 7, sx - 2, sz - 6, GROUND + 5, 2, TEAM_CLAY), box("sill-east", sx + 2, sz - 7, sx + 4, sz - 6, GROUND + 5, 2, TEAM_CLAY)]


def things(name, shapes):
    return {"id": name, "name": name.capitalize(), "base_y": 0, "piece": name, "layout": {"shapes": shapes, "groups": [{"id": f"{name}-all", "name": "All", "mirrors": True, "shapeIds": [s["id"] for s in shapes]}]}}


layout = {"pieces": [{"id": "blanket", "name": "Blanket", "kind": "object"}, {"id": "colours", "name": "Colours", "kind": "object"}], "layers": [
    {"id": "land", "name": "Land", "base_y": 0, "underside": {"edge": 4, "taper": .55, "undulation": 2, "seed": 5}, "layout": {"shapes": rocks, "groups": [{"id": "land-all", "name": "All", "mirrors": True, "shapeIds": [s["id"] for s in rocks]}]}},
    things("blanket", blanket()), things("colours", colours)]}

CLIFF = cell(4, 7, STONE, ANDESITE, STONE, DIORITE, rise=3)
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
THEMES = {"pasture": theme_rules(CLIFF, CLIFF, bands("slope", (TURF, 42), (cell(3, 3, COARSE, DIRT), 10), (CLIFF, 40)), 3)}


def line(radius, *points, share=.25, seed=2):
    return {"type": "polyline", "radius": radius, "ends": "round", "rough": {"cell": 8, "share": share, "seed": seed}, "vertices": [list(at) for at in points]}


FLAT = {"kind": "slope", "to": 44}
CABLE = [(WINDMILL[0] + 3, WINDMILL[1] - 1), (-34, 68), (-22, 70), (-4, 73), BATTERY, (9, 66), (3, 58), (SHEEP[0], SHEEP[1])]
WAYS = [[(sx, sz - 8), (-13, 74), (-7, 62), (-5, 40), (0, 28)], [(sx, sz - 9), (0, 88), (18, 85), (WORKSHOP[0], WORKSHOP[1] - 8)], [(-5, 40), (18, 33), (36, 34), (43, 30)], [(-5, 40), (-22, 33), (-38, 31)],
        [(WORKSHOP[0], WORKSHOP[1] - 8), (34, 72), (30, 62), (32, 50), (36, 34)]]
paint = [
    {"id": "worn", "material": cell(21, 2, COARSE, DIRT, COARSE), "outline": {"type": "ellipse", "center_x": SHEEP[0], "center_z": SHEEP[1], "radius": 26, "radius_z": 16}, "masks": [FLAT, {"kind": "noise", "seed": 8, "scale": 7, "from": .56}]},
    *[{"id": f"way-{n}", "label": "path", "material": cell(22 + n, 2, COARSE, solid(13), COARSE), "outline": line(1.8, *way, seed=3 + n), "masks": [FLAT]} for n, way in enumerate(WAYS)],
    {"id": "shop-floor", "material": SMOOTH, "outline": {"type": "rectangle", "min_x": WORKSHOP[0] - 7, "min_z": WORKSHOP[1] - 5, "max_x": WORKSHOP[0] + 8, "max_z": WORKSHOP[1] + 6}, "masks": []},
    {"id": "cable", "material": BLACK, "outline": {"type": "polyline", "radius": .8, "ends": "round", "vertices": [list(at) for at in CABLE]}, "masks": []},
    {"id": "stand-edge", "material": cell(9, 2, solid(159, 4), BLACK), "outline": {"type": "ellipse", "center_x": SHEEP[0], "center_z": SHEEP[1], "radius": 7}, "masks": []},
    {"id": "stand", "material": SMOOTH, "outline": {"type": "ellipse", "center_x": SHEEP[0], "center_z": SHEEP[1], "radius": 6}, "masks": []},
    {"id": "scar", "material": cell(31, 2, COARSE, DIRT, STONE), "outline": {"type": "ellipse", "center_x": 0, "center_z": 0, "radius": 11, "radius_z": 5}, "masks": [{"kind": "noise", "seed": 4, "scale": 4, "from": .4}]},
    # plants: flowers in drifts and grass between them
    *[{"id": name, "material": material, "outline": {"type": "rectangle", "min_x": -62, "max_x": 62, "min_z": -14, "max_z": 108}, "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "noise", "scale": 9, "from": start}, {"kind": "cell", "to": share}]}
      for name, material, start, share in (("blooms", {"kind": "cell", "seed": 3, "cellSize": 1, "jitter": 0, "palette": [solid(37), solid(38, 8), solid(38, 3)]}, .6, .15), ("grass", solid(31, 1), .4, .25))],
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def flat(n, over=1):
    return {"at": FLATS[n][4] + over}


def stacks(*rows):
    """The stacks of a chest: a name, how many in a stack, how many stacks, and a damage value."""
    return [{"item": item, "count": count, "damage": data} for item, count, times, data in rows for _ in range(times)]


SHEARING = stacks(("shears", 1, 4, 0), ("ladder", 64, 2, 0), ("golden_apple", 2, 2, 0), ("planks", 64, 4, 1), ("arrow", 32, 2, 0))
TIMBER = stacks(("planks", 64, 9, 1), ("ladder", 64, 3, 0), ("fence", 64, 2, 0), ("torch", 32, 1, 0))
ENGINE = stacks(("golden_apple", 3, 3, 0), ("arrow", 64, 3, 0), ("iron_ingot", 12, 2, 0), ("stone", 64, 4, 0))
bx, bz = SHEEP
CHESTS = [("wool", WORKSHOP[0] - 5, WORKSHOP[1] + 2, 90, SHEARING), ("timber", WORKSHOP[0] + 1, WORKSHOP[1] + 4, 180, TIMBER), ("spares", WORKSHOP[0] - 2, WORKSHOP[1] + 4, 180, ENGINE), ("shears", WORKSHOP[0] + 6, WORKSHOP[1] - 2, 270, SHEARING)]
chests = [{"id": f"chest-{name}", "kind": "chest", "x": x, "z": z, "turn": turn, "height": flat(2), "items": items} for name, x, z, turn, items in CHESTS]


def file_of(side, at, low):
    """Five sheep in one long leap over a fence on a cloud: `a` runs along z, `b` along x."""
    out = [recipe(f"hurdle-{side}", at[0], at[1], height={"at": low}), recipe(f"foot-{side}", at[0], at[1], "cloud-2" if side == "b" else "cloud-2-turned", height={"at": low - 9})]
    for n, (far, up, _) in enumerate(made.JUMP):
        x, z = (at[0], at[1] + far) if side == "a" else (at[0] + far, at[1])
        out.append(recipe(f"leaper-{side}-{n}", x, z, height={"at": low + 9 + up + 2}))
    for n, far in enumerate((-88, 88)):
        x, z = (at[0], at[1] + far) if side == "a" else (at[0] + far, at[1])
        out.append(recipe(f"foot-{side}-{n}", x, z, "cloud-1", height={"at": low - 40}))
    return out


FILES = [*file_of("a", (-122, 20), 72), *file_of("b", (20, 172), 78)]


def clouds():
    """The clouds all round, none under ground a player falls from."""
    taken = [((p["x"], p["height"]["at"], p["z"]), 34 if "foot" in p["id"] else 22) for p in FILES] + [((MOON[0], MOON[1], MOON[2]), 30)]
    taken += [((-x, y, -z), reach) for (x, y, z), reach in taken]
    out = []
    for n in range(6000):
        if len(out) == 26:
            break
        size = 3 if len(out) < 6 else 2 if len(out) < 13 else 1 if len(out) < 20 else 0
        reach = (18, 26, 33, 42)[size]
        turn, far = math.tau * made.grain(n, 1, 3), 105 + 120 * math.sqrt(made.grain(n, 2, 3))
        at = (round(far * math.cos(turn)), round(8 + 125 * made.grain(n, 3, 3)), round(far * math.sin(turn)))
        if abs(at[0]) < 66 + reach and abs(at[2]) < 112 + reach:
            continue
        both = [at, (-at[0], at[1], -at[2])]
        if any(math.hypot(one[0] - o[0], (one[1] - o[1]) * 1.8, one[2] - o[2]) < reach + r + 4 for one in both for o, r in taken) or math.dist(*both) < 2 * reach:
            continue
        taken += [(one, reach) for one in both]
        out.append(recipe(f"cloud-{len(out)}", at[0], at[2], f"cloud-{size}", turn=90 * (n % 4), height={"at": at[1]}))
    return out


MOON = (112, 128, 118)
TREES = showcase.trees()
OAKS = [("dense-oak-2", -50, 88), ("dense-oak-5", -30, 97), ("dense-oak-7", 7, 99), ("dense-oak-2", 48, 81), ("dense-oak-5", -53, 56), ("tiny-oak-3", 19, 63), ("tiny-oak-6", -28, 82), ("tiny-oak-3", 48, 45), ("tiny-oak-6", -47, 41), ("tiny-oak-3", 47, 14), ("tiny-oak-6", -43, 15)]
LAMBS = [("lamb", 38, 61, 90), ("lamb", 40, 50, 0), ("shorn-lamb", 45, 60, 90), ("lamb", -34, 40, 90), ("lamb", 42, 40, 180), ("shorn-lamb", 24, 74, 90), ("lamb", -34, 88, 0), ("lamb", 12, 5, 0), ("lamb", -27, 66, 270)]
props = [
    recipe("dream", 0, 0, height={"at": 114}, mirrors=False),                          # where those who watch stand
    recipe("barn", *SPAWN, room="spawn-red", height=flat(1)), recipe("sheep", *SHEEP, height={"at": GROUND + 1}), recipe("workshop", *WORKSHOP, height=flat(2, 0)), recipe("windmill", *WINDMILL, height=flat(3)),
    recipe("paddock", *PADDOCK, height=flat(4)), recipe("shears", 0, 0, height={"at": GROUND - 1}),
    *[recipe(f"pylon-{n}", x, z, "pylon") for n, (x, z) in enumerate(((-32, 71), (-23, 73)))], *[recipe(f"bales-{n}", x, z, "bales", turn=turn) for n, (x, z, turn) in enumerate(((-3, 95, 0), (17, 97, 90), (-26, 90, 90), (24, 66, 0)))],
    *[recipe(f"flock-{n}", x, z, style, turn=turn) for n, (style, x, z, turn) in enumerate(LAMBS)],
    *[recipe(f"tree-{n}", x, z, style) for n, (style, x, z) in enumerate(OAKS)],
    *[{"id": f"rock-{n}", "kind": "boulder", "recipe": "boulder", "x": x, "z": z, "turn": 90 * (n % 4)} for n, (x, z) in enumerate(((24, 36), (-30, 47), (26, 53), (-35, 82)))],
    *chests, *FILES, recipe("moon", MOON[0], MOON[2], height={"at": MOON[1]}), *clouds(),
]
turned = made.Recipe("object", [{"name": p["name"], "blocks": [[z, y, x, *block] for x, y, z, *block in p["blocks"]]} for p in made.ALL["cloud-2"]["parts"]])
styles = {**made.ALL, "cloud-2-turned": turned, **{name: TREES[name]["style"] for name, _, _ in OAKS},
          "boulder": {"kind": "boulder", "form": "round", "size": 3, "width": .7, "height": .7, "rough": {"share": .05}, "rock": cell(51, 3, STONE, ANDESITE, STONE)}}
own = [p["id"] for p in props if p["kind"] is None or p["kind"] == "chest"]
placement = [{"id": "piece off drawn object", "for": own, "masks": []}, {"id": "piece off object", "for": ["sheep", *(c["id"] for c in chests), *(f"flock-{n}" for n in range(3)), "paddock"], "masks": []},
             {"id": "piece off chest", "for": ["sheep", "workshop"], "masks": []}, {"id": "piece back from road", "for": ["sheep", "workshop", "paddock"], "masks": []}]
HOME = [[sx - 8, sz - 9], [sx + 8, sz - 9], [sx + 8, sz + 8], [sx - 8, sz + 8]]
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}], "maxPlayers": 16,
    "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": sx, "y": GROUND + 2, "z": sz}, "yaw": 180, "doors": [{"edge": "north"}],
                "protection": [{"points": HOME}], "house": {"wings": [{"corners": [[sx - 6, sz - 6], [sx + 5, sz + 5]]}], "style": None}}],
    # the battery that charges the sheep holds the goal's place until match.py makes the whole coat the goal
    "destroyables": [{"owner": "red", "name": "Sheep", "style": "block", "size": {"width": 3, "height": 3, "depth": 3}, "materials": "gold block", "anchor": {"x": BATTERY[0], "z": BATTERY[1]}, "height": {"at": GROUND + 1}}],
    "modes": [],
    "build": {"maxHeight": GROUND + 50, "areas": [{"points": [[-64, -110], [64, -110], [64, 110], [-64, 110]]}], "holes": [{"points": HOME}]},
    "observer": {"point": {"x": 0, "y": 114, "z": 0}, "yaw": 180, "signHolders": [{"point": {"x": 0, "y": 115, "z": -3}, "facing": "south"}, {"point": {"x": 0, "y": 115, "z": 3}, "facing": "north"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "pasture", "biome": {"kind": "solid", "id": 1}, "modifiers": [], "paint": paint,
    "dressing": {"recipes": styles, "pieces": made.kinds(props, styles), "placement": placement}, "roomStyles": {"spawn": None}, "authors": ["Opus 5.6"], "created": "2026-12-27",
    "kits": [{"library": "shearing", "id": "spawn-kit"}],
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        out.write(re.sub(r"\[\s+(-?[\d.]+(?:,\s+-?[\d.]+)*)\s+\]", lambda row: "[" + re.sub(r"\s+", " ", row[1]) + "]", json.dumps(document, indent=1)))
        out.write("\n")
