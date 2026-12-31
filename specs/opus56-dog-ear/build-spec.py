#!/usr/bin/env python3
"""Dog Ear: destroy the monument on two open pop-up books, half turned about 0, 0.

Red holds the south. The pages of a book rise from their edge to a hump and fall into the gutter, which runs from the front to the house of the reader's
spawn and hides who walks in it. On the left page a quill writes the tale of a castle and a dragon, and the drop at its nib is one monument. On the right
page an inkwell has tipped over, a paper ship sails on the ink, and the drop on the cork is the other. The front corner of the right page is dog-eared.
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
from spec_helpers import bands, between, cell, kinds, line, piece, solid  # noqa: E402

WIDE, FRONT, BACK = 48, 20, 86                                                             # half the width of the pages, and where they start and end
COVER, GUTTER, HUMP, EDGE = 3, 12, 19, 13                                                  # top courses
QUILL, CORK, SPAWN = (-28, 44), (28, 46), (0, 75)
CASTLE, HOUSE = 16, 18                                                                     # the levels the castle and the house stand on
POOL, INKED = (27, 46, 18, 17), 15                                                        # the spilt ink: its middle, its reach and its level
EAR = 14                                                                                   # the legs of the folded corner
CEILING = 42


# ---------------------------------------------------------------- the ground

def eased(x, z, base, cx, cz, wide, deep, top, over=6):
    """`base`, drawn to the level `top` in a rectangle round cx, cz and over `over` blocks beside it."""
    out = max(abs(x - cx) - wide, abs(z - cz) - deep, 0)
    share = max(0, 1 - out / over)
    share = share * share * (3 - 2 * share)
    return base + (top - base) * share


def page(x, z):
    a = abs(x + .5)
    top = between(a, [(2.4, GUTTER), (5, 14.5), (8, 17.5), (11, HUMP), (17, HUMP), (30, 16.4), (40, 14.4), (WIDE, EDGE)])
    top = eased(x, z, top, 0, 78, 13, 12, HOUSE, 9)                                         # the gutter climbs to the house
    top = eased(x, z, top, -29, 66, 15, 8, CASTLE)
    top = eased(x, z, top, *QUILL, 6, 6, CASTLE)
    pool = max(0, math.hypot((x - POOL[0]) / POOL[2], (z - POOL[1]) / POOL[3]) - 1) * 18 / 7   # ink lies level, whatever the page does
    if pool < 1:
        share = (1 - pool) ** 2 * (1 + 2 * pool)
        top += (INKED - top) * share
    top = eased(x, z, top, -20, 25, 11, 2, 18, 4)
    top = eased(x, z, top, -29, 82, 14, 3, 17, 4)
    top = eased(x, z, top, 14, 57, 7, 1, 18, 4)
    top = eased(x, z, top, 40, 79, 7, 4, 15, 4)
    top = eased(x, z, top, 22, 36, 17, 5, INKED, 4)
    top = eased(x, z, top, 21, 80, 13, 3, 17, 4)
    top = eased(x, z, top, 28, 66, 10, 9, 15)
    fold = (WIDE - x) + (z - FRONT)                                                        # the folded corner lies on the page, highest at the fold
    if EAR <= fold <= 2 * EAR + 2 and x > WIDE - EAR - 1 and z < FRONT + EAR + 1:
        top = max(top, top + 7 * (1 - (fold - EAR) / (EAR + 1)) + 1)
    return top


xs = [*range(-WIDE, WIDE + 1, 2)]
points = [[x, z, round(page(x, z) + 1, 2)] for x in xs for z in range(FRONT, BACK + 1, 2)]

def board(name, *corners):
    """A part of the cover, the board under the leaves; it shows as a rim round the page and under the folded corner."""
    return {"id": name, "type": "polygon", "operation": "add", "floor": 0, "height": COVER + 1, "theme": "cover", "vertices": [list(at) for at in corners]}


SIDE, FOOT, HEAD = WIDE + 2, FRONT - 2, BACK + 2
shapes = [board("cover-west", (-SIDE, FOOT), (-WIDE, FOOT), (-WIDE, HEAD), (-SIDE, HEAD)), board("cover-east", (WIDE, FOOT), (SIDE, FOOT), (SIDE, HEAD), (WIDE, HEAD)),
          board("cover-front", (-WIDE, FOOT), (WIDE, FOOT), (WIDE, FRONT), (-WIDE, FRONT)), board("cover-back", (-WIDE, BACK), (WIDE, BACK), (WIDE, HEAD), (-WIDE, HEAD)),
          board("cover-corner", (WIDE - EAR, FRONT), (WIDE, FRONT), (WIDE, FRONT + EAR)),
          {"id": "page", "type": "polygon", "operation": "add", "floor": 0, "theme": "page", "points": points,
           "vertices": [[-WIDE, FRONT], [WIDE - EAR, FRONT], [WIDE, FRONT + EAR], [WIDE, BACK], [-WIDE, BACK]]}]


def book(name, cx, cz, wide, deep, floor, top, turn, theme):
    """A shut book, its corners turned by `turn` degrees."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return {"id": name, "type": "polygon", "operation": "add", "floor": floor, "height": top + 1 - floor, "theme": theme,
            "vertices": [[round(cx + a * wide * c - b * deep * s, 2), round(cz + a * wide * s + b * deep * c, 2)] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]}


pile = [book("pile-low", 0, 0, 25, 8, 0, 7, 0, "shut-low"), book("pile-mid", 0, 0, 17, 6.5, 0, 12, -8, "shut-mid"), book("pile-top", 0, 0, 9, 6, 0, 16, 12, "shut-top")]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes + pile, "groups": [
    {"id": "book", "name": "Book", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}, {"id": "pile", "name": "Pile", "mirrors": False, "shapeIds": [shape["id"] for shape in pile]}]}}]}


# ---------------------------------------------------------------- paint

CREAM, WHITE, AGED, INK, GREY, LIGHT = solid(24, 2), solid(155), solid(159), solid(35, 15), solid(35, 7), solid(35, 8)
MOSS, LIME, OCHRE, UMBER, TEAL, ROSE, SLATE = solid(159, 5), solid(35, 5), solid(159, 4), solid(159, 12), solid(159, 3), solid(159, 6), solid(159, 9)
LEATHER = {"kind": "teamTint", "blockId": 159, "neutral": UMBER}
BACKING = {"kind": "teamTint", "blockId": 35, "neutral": GREY}
LEAVES = bands("height", *((material, 1) for _ in range(14) for material in (WHITE, AGED, WHITE, CREAM)))
SHEET = cell(5, 9, CREAM, CREAM, CREAM, solid(5, 2), rise=0)


def shut(tone, floor, top):
    """The faces of a shut book: board, leaves, board."""
    return bands("height", (tone, floor + 1), (WHITE, 1), *((material, 1) for _ in range(8) for material in (AGED, WHITE)))


THEMES = {"page": theme_rules(LEAVES, LEAVES, SHEET, 1), "cover": theme_rules(LEATHER, LEATHER, LEATHER, 1),
          "shut-low": theme_rules(LEAVES, LEAVES, SLATE, 1), "shut-mid": theme_rules(LEAVES, LEAVES, solid(159, 14), 1), "shut-top": theme_rules(LEAVES, LEAVES, solid(159, 11), 1)}
TOP = {"kind": "depth", "to": 1}
FLAT = {"kind": "slope", "to": 50}
WORDS = lambda seed: {"kind": "cell", "seed": seed, "cellSize": 3, "jitter": 1, "warp": 0, "rise": 0, "to": .72}
OPEN = lambda seed, share, size=4: {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": 0, "to": share}


def wash(name, material, outline, share=None, seed=1):
    return {"id": name, "material": material, "outline": outline, "masks": [TOP] + ([OPEN(seed, share)] if share else [])}


def rough(x, z, r, deep, seed, share=.12, cells=7):
    """A blot: a round whose edge runs in and out."""
    ring = [(math.tau * k / 40, 1 + share * (math.sin(3 * math.tau * k / 40 + seed) + .7 * math.sin(cells * math.tau * k / 40 + seed * 2))) for k in range(40)]
    return {"type": "polygon", "vertices": [[round(x + .5 + r * far * math.cos(a), 2), round(z + .5 + deep * far * math.sin(a), 2)] for a, far in ring]}


def text(name, x0, x1, z, seed):
    return {"id": name, "material": INK, "outline": {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z, "max_z": z + 1}, "masks": [TOP, WORDS(seed)]}


ROWS = [*(text(f"tale-{n}", -42 if z > 33 else -31, end, z, n + 3) for n, (z, end) in enumerate(((29, -9), (32, -9), (35, -10), (38, -9), (41, -14), (44, -33)))),
        *(text(f"sea-{n}", 9, end, z, n + 20) for n, (z, end) in enumerate(((23, 27), (26, 24), (74, 17), (84, 42)))), *(text(f"end-{n}", -42, -18, z, n + 40) for n, z in enumerate((78,)))]
paint = [
    {"id": "frame", "material": ROSE, "masks": [TOP], "outline": {"type": "polyline", "radius": .5, "vertices": [[-45.5, 23.5], [-6.5, 23.5]]}},
    wash("meadow", solid(159, 5), rough(-29, 65, 18, 12, 4), .8, 6), wash("meadow-light", LIME, rough(-29, 65, 17, 11, 9), .22, 8),
    wash("house-green", MOSS, rough(0, 72, 13, 11, 12), .7, 9), wash("house-light", LIME, rough(0, 72, 12, 10, 14), .2, 3),
    wash("tint", SLATE, rough(27, 46, 19.5, 19.5, 7, .07), .7, 2), wash("tint-dark", GREY, rough(27, 46, 18, 18, 7, .07)), wash("ink", INK, rough(27, 46, 16.6, 16.6, 7, .07)),
    wash("splash", INK, rough(12, 34, 2.2, 2.2, 3)), wash("splash-two", INK, rough(9, 38, 1.3, 1.3, 5)), wash("splash-three", INK, rough(42, 66, 1.6, 1.6, 6)), wash("splash-four", INK, rough(11, 58, 1.8, 1.8, 6)),
    wash("wet", INK, line(.8, (-34, 44), (-31, 44), (-28, 44))),
    {"id": "initial-ground", "material": ROSE, "masks": [TOP], "outline": {"type": "rectangle", "min_x": -43, "max_x": -33, "min_z": 25, "max_z": 34}},
    {"id": "initial", "material": BACKING, "masks": [TOP], "outline": {"type": "ellipse", "center_x": -38, "center_z": 29.5, "radius": 3.6, "radius_z": 3.2}},
    {"id": "initial-eye", "material": ROSE, "masks": [TOP], "outline": {"type": "ellipse", "center_x": -38, "center_z": 29.5, "radius": 1.6, "radius_z": 1.9}},
    {"id": "initial-foot", "material": BACKING, "masks": [TOP], "outline": line(.7, (-38, 30), (-35, 32))},
    {"id": "ear", "material": BACKING, "masks": [TOP], "outline": {"type": "polygon", "vertices": [[WIDE - EAR, FRONT], [WIDE, FRONT + EAR], [WIDE - EAR, FRONT + EAR]]}},
    {"id": "ear-lines", "material": WHITE, "masks": [TOP], "outline": line(.7, (WIDE - EAR, FRONT + 1), (WIDE - EAR, FRONT + EAR - 1), (WIDE - 1, FRONT + EAR - 1))},
    {"id": "thread", "material": LIGHT, "masks": [TOP, {"kind": "cell", "seed": 2, "cellSize": 3, "jitter": 0, "rise": 0, "to": .5}], "outline": line(.5, (-1, 22), (-1, 62))},
    *ROWS,
    {"id": "boards", "material": {"kind": "checker", "size": 1, "even": solid(5, 1), "odd": solid(5)}, "masks": [TOP], "outline": {"type": "rectangle", "min_x": SPAWN[0] - 7, "max_x": SPAWN[0] + 8, "min_z": SPAWN[1] - 6, "max_z": SPAWN[1] + 7}},
    {"id": "low-board", "material": SLATE, "masks": [{"kind": "blocks", "of": "pile-low"}, {"kind": "height", "to": 1}]}, {"id": "low-lid", "material": SLATE, "masks": [{"kind": "blocks", "of": "pile-low"}, {"kind": "height", "from": 7, "to": 7}]},
    {"id": "mid-board", "material": solid(159, 14), "masks": [{"kind": "blocks", "of": "pile-mid"}, {"kind": "height", "from": 8, "to": 8}]}, {"id": "top-board", "material": solid(159, 11), "masks": [{"kind": "blocks", "of": "pile-top"}, {"kind": "height", "from": 13, "to": 13}]},
]


# ---------------------------------------------------------------- what stands on it

FOREST = [("fir", -44, 58), ("tree-tall", -44, 73), ("tree", -11, 66), ("fir", 14, 68), ("tree", -44, 42)]
pieces = [
    piece("home", *SPAWN, "cottage", **{"for": "spawn-red"}),
    piece("castle", -29, 62, height={"at": CASTLE + 1}), piece("dragon", -34, 52, height={"at": CASTLE + 1}),
    piece("quill", QUILL[0], QUILL[1], height={"at": CASTLE + 9}), piece("cork", *CORK, height={"at": 16}), piece("inkwell", 28, 59, height={"at": 16}),
    piece("ship", 22, 36, height={"at": INKED + 1}), piece("serpent", 42, 53, turn=90, height={"at": INKED + 1}), piece("moon", 14, 57, height={"at": 19}),
    piece("range", -29, 82, "hills", height={"at": 18}), piece("range-low", -20, 25, "hills-low", height={"at": 19}),
    piece("pencil", 10, 80, height={"at": 18}), piece("rubber", 37, 77, height={"at": 16}),
    *[piece(f"tree-{n}", x, z, kind) for n, (kind, x, z) in enumerate(FOREST)],
    piece("ribbon", 0, 0, height={"at": 1}), piece("candle", 0, 0, height={"at": 17}, mirrors=False),
    piece("flock", 0, 0, height={"at": 1}, mirrors=False),
    {"id": "stand", "kind": "object", "recipe": "stand", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "crane", "for": "goal marker", "paint": "colour"},
    {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "colour"}]
FLOCK = ((-78, 38, 30, 9, 3), (-92, 22, -20, 13, 0), (84, 26, 46, 11, 2), (60, 44, -62, 8, 1), (-60, 46, -70, 10, 2), (30, 52, 110, 9, 3), (-26, 30, 112, 12, 1), (96, 14, 8, 8, 0), (-84, 10, 74, 7, 1), (18, 40, -114, 11, 0), (-20, 24, -118, 8, 3), (88, 34, -40, 7, 2))
wave = lambda z: round(between(z, [(6, 11.5), (10, 10.2), (14, 12.4), (18, 14), (21, 13), (30, 13)]))
styles = {**made.ALL, "ribbon": made.recipe("bridge", **{part["name"]: {(x, y - 1, z): tuple(block) for x, y, z, *block in part["blocks"]} for part in made.ribbon(16, 24, wave)["parts"]}),
          "flock": made.flock([(x, y - 1, z, size, way) for x, y, z, size, way in FLOCK])}
FREE = [entry["id"] for entry in pieces if "for" not in entry]
placement = [{"id": rule, "for": FREE, "masks": []} for rule in ("piece back from house", "piece off object", "piece back from road")] + [
    {"id": rule, "for": ["quill", "cork", "inkwell", "dragon", "ship"], "masks": []} for rule in ("piece off goal", "piece off goal marker", "piece keeps clear")] + [
    {"id": "piece over ground", "for": ["ribbon", "flock"], "masks": []}, {"id": "piece held", "for": ["quill", "flock", "ribbon"], "masks": []}]


# ---------------------------------------------------------------- how it is played

TEAMED = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}
WORN = {"unbreakable": True, "enchantments": [{"name": "projectile protection", "level": 1}]}
KIT = {"id": "spawn-kit", "clear": True, "items": [
    {"slot": 0, "material": "iron sword", "unbreakable": True}, {"slot": 1, "material": "bow", "unbreakable": True, "enchantments": [{"name": "infinity", "level": 1}]},
    {"slot": 2, "material": "diamond pickaxe", "unbreakable": True, "enchantments": [{"name": "efficiency", "level": 1}]}, {"slot": 3, "material": "iron axe", "unbreakable": True},
    {"slot": 4, "material": "wood", "amount": 64}, {"slot": 5, "material": "stained clay", "amount": 64, "teamColor": True}, {"slot": 7, "material": "shears", "unbreakable": True}, {"slot": 8, "material": "golden apple"}, {"slot": 28, "material": "arrow"}],
    "helmet": {"material": "leather helmet", "teamColor": True, **WORN}, "chestplate": {"material": "iron chestplate", **WORN}, "leggings": {"material": "leather leggings", "teamColor": True, **WORN},
    "boots": {"material": "iron boots", **WORN}, "effects": [{"type": "damage resistance", "duration": "5s", "amplifier": 100}]}
sx, sz = SPAWN
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "kits": [KIT], "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 24,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 180, "protection": [{"points": [[sx - 7, sz - 6], [sx + 8, sz - 6], [sx + 8, sz + 7], [sx - 7, sz + 7]]}],
                "house": {"wings": [{"corners": [[sx - 7, sz - 6], [sx + 7, sz + 6]]}], "style": None}, "doors": [{"edge": "north"}]}],
    "destroyables": [{"owner": "red", "name": "Quill", "recipe": "drop", "materials": "obsidian", "x": QUILL[0], "z": QUILL[1], "height": {"at": CASTLE + 4}},
                     {"owner": "red", "name": "Cork", "recipe": "drop", "materials": "obsidian", "x": CORK[0], "z": CORK[1], "height": {"at": 18}}],
    "build": {"maxHeight": CEILING, "areas": [{"points": [[-50, -20], [50, -20], [50, 20], [-50, 20]]}]},
    "observer": {"x": 72, "z": 0, "height": {"at": 32}, "turn": 90, "head": made.CLAUDE, "signHolders": [{"x": 67, "z": -3, "turn": 90}, {"x": 67, "z": 3, "turn": 90}]},
    "gamemodes": ["dtm"], "meta": {"name": "Dog Ear"},
}
refinement = {
    "themes": THEMES, "mapTheme": "page", "biome": {"kind": "solid", "id": 1}, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"colour": [{"id": "cloth in colour", "material": TEAMED, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": kinds(pieces_ := [{"kind": None, **entry} for entry in pieces], styles), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-31",
}
paint += [{"id": f"cloth-{name}", "material": TEAMED, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in ("home", "castle", "ship", "quill", "ribbon")]
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
