#!/usr/bin/env python3
"""Candyfloss: capture the wool on two halves of a fair, half turned about 0, 0.

Red holds the south. The ground is a cake cut open: sponge, jam and cream under a green turf. The midway runs along the front, with the big wheel on an
island before it. A hole splits the way into the west, and a roller coaster rides round it. The big top at the end of the west lane keeps one wool, the
haunted house out in the east the other, and the showman's wagon between them is the spawn.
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
from spec_helpers import both_teams, bands, between, cell, inside, kinds, line, piece, solid  # noqa: E402

LEVEL, HIGH, FRONT = 14, 17, 12                                                            # top courses: the midway, the terraces behind it, the front edge
TENT, GHOST, SPAWN = (-44, 97), (77, 56), (13, 86)
WEST_WALL, EAST_WALL = 73, 54
CEILING = 40


# ---------------------------------------------------------------- the ground

COAST = [(-48, 26), (-38, 23), (-20, 24), (0, 23), (22, 24), (32, 24), (42, 34), (45, 48), (62, 48), (64, 44), (76, 43), (88, 44), (89, 56), (88, 68), (76, 69), (64, 68), (62, 62), (45, 62), (43, 70), (36, 75), (35, 97), (16, 99), (-3, 97), (-4, 74),
         (-20, 69), (-36, 66), (-36, 82), (-31, 84), (-30, 97), (-31, 110), (-44, 111), (-57, 110), (-58, 97), (-57, 84), (-52, 82), (-52, 56), (-52, 40)]
HOLE = [(-36, 39), (-12, 39), (-12, 57), (-36, 57)]
STILL = {(-36, 66), (-36, 82), (-52, 82), (-52, 56), (45, 48), (62, 48), (62, 62), (45, 62), *HOLE}   # the necks before the walls and the hole keep straight sides


def worn(ring, reach=1.1):
    """The outline with a wandering edge, drawn every four blocks; a side between two still corners stays straight."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        steps = 1 if a in STILL and b in STILL else max(1, round(math.dist(a, b) / 4))
        for k in range(steps):
            x, z = a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps
            if k:
                x, z = x + reach * math.sin(z * .7 + x * .3), z + reach * math.sin(x * .6 - z * .2)
            out.append([round(x, 2), round(z, 2)])
    return out


def ground(x, z):
    top = between(z, [(22, FRONT), (25, LEVEL)])
    top = max(top, between(z, [(70, LEVEL), (77, HIGH)])) if x < 38 else top                # up to the tent and the wagon
    top = max(top, between(x, [(48, LEVEL), (62, HIGH)]))                                  # and to the haunted house
    hill = math.dist((x, z), (30, 37))
    return max(top, between(hill, [(7, 16), (10, LEVEL)]) if hill < 10 else 0)


def on_land(x, z):
    return inside(x + .5, z + .5, COAST) and not inside(x + .5, z + .5, HOLE)


points = [[x, z, round(ground(x, z) + 1, 2)] for x in range(-64, 97, 3) for z in range(18, 118, 3)]


def island(name, cx, cz, r, deep, top, waves):
    rim = [(cx + r * (1 + .04 * math.sin(waves * a)) * math.cos(a), cz + deep * (1 + .04 * math.sin(waves * a)) * math.sin(a)) for a in (math.tau * k / 24 for k in range(24))]
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "height": top + 1, "theme": "cake", "vertices": [[round(x, 2), round(z, 2)] for x, z in rim]}


land = [{"id": "fair", "type": "polygon", "operation": "add", "floor": 0, "theme": "cake", "points": points, "vertices": worn(COAST)},
        {"id": "hole", "type": "polygon", "operation": "subtract", "vertices": worn(HOLE)}, island("islet", 38, -2, 10, 10, FRONT, 3)]
middle = [island("round", 0, 0, 14, 11, FRONT, 4)]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": land + middle, "groups": [
    {"id": "side", "name": "Side", "mirrors": True, "shapeIds": [shape["id"] for shape in land]}, {"id": "middle", "name": "Middle", "mirrors": False, "shapeIds": ["round"]}]}}]}


# ---------------------------------------------------------------- paint

GRASS, SPONGE, CRUMB, CREAM, JAM, CHOCOLATE, GANACHE = solid(2), solid(24, 2), solid(5, 2), solid(155), solid(159, 6), solid(159, 12), solid(159, 7)
PLANK, OAK, SAWDUST, GRAVEL, ROSE, MINT = solid(5, 1), solid(5), solid(12), solid(13), solid(35, 6), solid(35, 5)
BAKED = cell(5, 3, SPONGE, SPONGE, CRUMB)
CAKE = bands("height", (cell(3, 3, CHOCOLATE, GANACHE), 3), (BAKED, 3), (JAM, 1), (CREAM, 1), (BAKED, 3), (JAM, 1), (CREAM, 1), (BAKED, 3), (JAM, 1), (CREAM, 30), fold=1)
ICED = bands("depth", (GRASS, 1), (solid(3), 1), (CREAM, 1), (JAM, 1))
THEMES = {"cake": theme_rules(CAKE, CAKE, bands("inward", (cell(4, 3, CREAM, CREAM, GRASS), 1), (GRASS, 200)), 1)}
TOP = {"kind": "depth", "to": 1}
SOME = lambda seed, share, size=4: {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": 0, "to": share}
BOARDS = {"kind": "checker", "size": 1, "even": PLANK, "odd": OAK}


def way(name, radius, *points, material=SAWDUST, seed=1, share=.2):
    return {"id": name, "label": "path", "material": material, "outline": line(radius, *points, rough={"cell": 6, "share": share, "seed": seed}), "masks": [TOP]}


def blot(name, material, x, z, r, share=None, seed=1):
    ring = [(math.tau * k / 32, 1 + .1 * math.sin(3 * math.tau * k / 32 + seed) + .07 * math.sin(5 * math.tau * k / 32 + seed)) for k in range(32)]
    return {"id": name, "material": material, "outline": {"type": "polygon", "vertices": [[round(x + .5 + r * f * math.cos(a), 2), round(z + .5 + r * f * math.sin(a), 2)] for a, f in ring]}, "masks": [TOP] + ([SOME(seed, share)] if share else [])}


def tint(name, blocks=("wool",)):
    return {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}


WORN_GROUND = cell(7, 4, SAWDUST, SAWDUST, GRAVEL, solid(3, 1))
paint = [
    {"id": "clover", "material": solid(3, 1), "masks": [TOP, SOME(9, .12, 5), {"kind": "blocks", "of": "fair"}]},
    way("midway", 3.4, (-47, 31), (-30, 30), (0, 31), (22, 30), material=WORN_GROUND), way("west", 2.8, (-46, 32), (-45, 50), (-44, 66), (-44, 83), material=WORN_GROUND, seed=2),
    way("back", 2.8, (-44, 62), (-24, 62), (-4, 62), (14, 58), (34, 55), (48, 55), (67, 56), material=WORN_GROUND, seed=3), way("home", 2.4, (13, 80), (13, 70), (12, 58), (-3, 50), (-3, 31), material=WORN_GROUND, seed=4), way("tower", 2, (22, 31), (30, 32)),
    blot("ring", WORN_GROUND, 8, 45, 12, seed=2), blot("stand", WORN_GROUND, 13, 80, 8, .8, seed=5), blot("forecourt", SAWDUST, -44, 82, 6, seed=3), blot("graves", solid(3, 2), 70, 56, 10, .6, seed=6), blot("under-wheel", BOARDS, 0, 0, 10),
    blot("tent-floor", cell(4, 3, SAWDUST, SAWDUST, SPONGE), *TENT, 11.5), blot("tent-ring", solid(35, 14), *TENT, 5.6), blot("tent-star", solid(35, 4), *TENT, 2.2),
    {"id": "haunted-floor", "material": {"kind": "checker", "size": 1, "even": solid(35, 15), "odd": solid(35, 7)}, "masks": [TOP], "outline": {"type": "rectangle", "min_x": GHOST[0] - 8, "max_x": GHOST[0] + 9, "min_z": GHOST[1] - 9, "max_z": GHOST[1] + 10}},
    {"id": "wagon-floor", "material": BOARDS, "masks": [TOP], "outline": {"type": "rectangle", "min_x": SPAWN[0] - 7, "max_x": SPAWN[0] + 8, "min_z": SPAWN[1] - 4, "max_z": SPAWN[1] + 5}},
    {"id": "wheel-edge", "material": CREAM, "masks": [TOP, {"kind": "blocks", "of": "round"}, {"kind": "blocks", "blocks": ["air"], "side": "beside", "within": 1.5}]},
]


# ---------------------------------------------------------------- what stands on it

track = []
for k in range(150):                                                                       # round the hole, two hills and two dips
    a = math.tau * k / 150
    track.append((-24 + 19.5 * math.cos(a), 25.5 + 5.6 * math.sin(2 * a + .6) + 1.4 * math.sin(3 * a), 47.5 + 15.5 * math.sin(a)))

WAYS = [entry["outline"]["vertices"] for entry in paint if entry.get("label") == "path"]


def clear_of_ways(x, z):
    """Whether a post of the coaster may stand here: beside every way and off the cups."""
    def apart(a, b):
        (ax, az), (bx, bz) = a, b
        t = max(0, min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
        return math.dist((x, z), (ax + t * (bx - ax), az + t * (bz - az)))
    return math.dist((x, z), (-31, 32)) > 9.5 and all(apart(a, b) > 2.4 for ring in WAYS for a, b in zip(ring, ring[1:]))


pieces = [
    piece("tent", *TENT, "big-top", **{"for": "wool-red-cyan"}), piece("haunted", *GHOST, "ghost-house", turn=270, **{"for": "wool-red-purple"}), piece("wagon", *SPAWN, "caravan", **{"for": "spawn-red"}),
    piece("wheel", 0, 0, mirrors=False), piece("coaster", 0, 0, height={"at": 1}), piece("carousel", 8, 45), piece("cups", -31, 32, height={"at": 15}), piece("slide", 30, 37, height={"at": 17}), piece("cups-out", 38, -2, "cups"),
    piece("floss", -3, 65), piece("ducks", 28, 65), piece("target", 39, 65),
    piece("prize-one", -1, 79, "prizes", height={"at": HIGH + 1}), piece("prize-two", 27, 79, "prizes", height={"at": HIGH + 1}),
    *[piece(f"lights-{n}", x, z, kind, turn=turn) for n, (kind, x, z, turn) in enumerate((("lights", 1, 33, 0), ("lights", 9, 26, 0), ("lights-short", 34, 51, 0)))],
    piece("bench-one", -8, 58, "bench"), piece("bench-two", 20, 58, "bench"), piece("bunch", 21, 48, "balloons"),
    *[piece(f"tree-{n}", x, z, "sugar-tree") for n, (x, z) in enumerate(((-49, 58), (-1, 93), (30, 92)))],
    {"id": "stand-balloon", "kind": "object", "recipe": "balloon", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "lolly", "for": "goal marker", "paint": "colour"},
    {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "colour"}]
styles = {**made.ALL, "coaster": made.recipe("bridge", **{part["name"]: {(x, y - 1, z): tuple(block) for x, y, z, *block in part["blocks"]}
                                                          for part in made.coaster(track, lambda x, z: round(ground(x, z)) if on_land(x, z) and clear_of_ways(x, z) else None)["parts"]})}
FREE = [entry["id"] for entry in pieces if "for" not in entry]
placement = [{"id": rule, "for": FREE, "masks": []} for rule in ("piece back from house", "piece off object", "piece back from road")] + [
    {"id": "piece over ground", "for": ["coaster"], "masks": []}, {"id": "piece keeps clear", "for": ["prize-one", "prize-two"], "masks": []}, {"id": "piece held", "for": ["coaster", "bunch", "wheel"], "masks": []}]


# ---------------------------------------------------------------- how it is played

def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


def room(colour, at, zone, corners, door, prize, spot, chests):
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [box(*zone)], "spawn": {"x": spot[0], "z": spot[1]},
            "house": {"wings": [{"corners": corners}], "style": None, "chests": chests}, "doors": [{"edge": door}], "monuments": [{"team": "blue", "x": -prize[0] - 1, "z": -prize[1] - 1, "height": {"at": HIGH + 2}}]}


TEAMED = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}
tx, tz = TENT
gx, gz = GHOST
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
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx, "z": sz, "turn": 180, "protection": [box(sx - 7, sz - 4, sx + 8, sz + 5)], "house": {"wings": [{"corners": [[sx - 7, sz - 4], [sx + 7, sz + 4]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "wools": both_teams([room("cyan", TENT, (tx - 13, tz - 15, tx + 14, tz + 14), [[tx - 12, tz - 12], [tx + 12, tz + 12]], "north", (-1, 79), (tx, tz), [[5, 12], [19, 12]]),
              room("purple", GHOST, (gx - 12, gz - 11, gx + 11, gz + 12), [[gx - 8, gz - 9], [gx + 8, gz + 9]], "west", (27, 79), (gx + 2, gz), [[8, 3], [8, 15]])], ("green", "brown")),
    "walls": [{"points": [[-52, WEST_WALL], [-36, WEST_WALL]]}, {"points": [[EAST_WALL, 48], [EAST_WALL, 62]]}],
    "chests": [{"x": x, "z": WEST_WALL - 2, "turn": 0} for x in (-49, -40)] + [{"x": EAST_WALL - 2, "z": z, "turn": 270} for z in (50, 59)],
    "build": {"maxHeight": CEILING, "areas": [box(-48, -24, 48, 24)]},
    "observer": {"x": 74, "z": 0, "height": {"at": 30}, "turn": 90, "head": made.CLAUDE, "signHolders": [{"x": 69, "z": -3, "turn": 90}, {"x": 69, "z": 3, "turn": 90}]},
    "gamemodes": ["ctw"], "meta": {"name": "Candyfloss"},
}
paint += [{"id": f"cloth-{name}", "material": TEAMED, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in ("tent", "wagon", "carousel", "slide")]
refinement = {
    "themes": THEMES, "mapTheme": "cake", "biome": {"kind": "solid", "id": 1}, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"colour": [{"id": "cloth in colour", "material": TEAMED, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": kinds([{"kind": None, **entry} for entry in pieces], styles), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-31",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
