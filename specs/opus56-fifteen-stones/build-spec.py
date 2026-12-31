#!/usr/bin/env python3
"""Fifteen Stones: capture the wool in a dry garden. Two teams, two wools each, on courts of white gravel, moss, mats and boards over the void.

The map is its own half turn about 0, 0, and everything is written for the red team at z > 0. A ring of six courts runs round a hole; from the ring one
bridge leads west to a pagoda and one east to a storehouse. Seven stones lie on each side and the fifteenth in the middle."""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import made  # noqa: E402
from courts import Court, Ground  # noqa: E402
from spec_helpers import both_teams, kinds, piece, solid  # noqa: E402

LOW, HIGH, HALL = 12, 15, 18
COURTS = [
    Court("middle", -9, -9, 9, 9, LOW, "raked", "louvre"),
    Court("pond", -30, 20, -12, 38, LOW, "flagged", "plaster"),
    Court("stage", -12, 20, 12, 32, LOW, "boards", "deck", under=(5, 9)),
    Court("moss", 12, 20, 30, 38, LOW, "mossy", "shoji"),
    Court("gravel", -30, 38, -12, 56, HIGH, "raked", "shoji"),
    Court("mats", 12, 38, 30, 56, HIGH, "matted", "louvre"),
    Court("fore", -12, 48, 12, 62, HIGH, "raked", "plaster"),
    Court("hall", -12, 62, 12, 86, HALL, "mossy", "shoji"),
    Court("west-lane", -54, 41, -42, 69, HIGH, "raked", "plaster"),
    Court("west-room", -54, 69, -42, 81, HIGH, "boards", "plaster"),
    Court("east-lane", 42, 41, 66, 53, HIGH, "mossy", "louvre"),
    Court("east-room", 66, 41, 78, 53, HIGH, "flagged", "shoji"),
]
STAIRS = [(-27, 35, -15, 38, LOW, "s"), (15, 35, 27, 38, LOW, "s"), (-8, 59, 8, 62, HIGH, "s")]
POND = (-26, 22, -17, 31, LOW - 2)
PATCHES = [                                                                             # floors of their own inside a court
    Court("hall floor", -8, 68, 8, 78, HALL, "matted", None), Court("hall step", -8, 62, 8, 68, HALL, "flagged", None),
    Court("moss way", 18, 20, 24, 35, LOW, "flagged", None), Court("oculus", 18, 44, 24, 50, HIGH, "mossy", None, edged=False),
    Court("pine bed", -16, 24, -13, 30, LOW, "mossy", None, edged=False), Court("fore way", -4, 48, 4, 59, HIGH, "flagged", None),
    Court("west floor", -53, 70, -43, 80, HIGH, "matted", None), Court("east floor", 67, 42, 77, 52, HIGH, "boards", None),
    Court("east way", 42, 45, 66, 49, HIGH, "flagged", None),
]
# the stones of one side as x, z, the reach of the rake's square and the recipe; the fifteenth lies in the middle
STONES = [(-25, 44, "broad"), (-16, 43, "small"), (-19, 51, "tall"), (15, 26, "small"), (15, 31, "flat"), (-8, 82, "low"), (47, 50, "low")]
BEDS = [(-5, -4, 4, 3), (-27, 42, -23, 45), (-17, 42, -15, 44), (-21, 49, -17, 53), (-9, 52, -7, 54), (6, 52, 8, 54)]
ground = Ground(COURTS, STAIRS, BEDS, [POND], PATCHES)


def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


def slab(name, x0, z0, x1, z1, height, floor=0):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "max_x": x1, "min_z": z0, "max_z": z1, "floor": floor, "height": height}


def around(name, x0, z0, x1, z1, a0, b0, a1, b1, height, floor=0):
    """A rectangle with a rectangular opening, in four."""
    rows = [(x0, z0, x1, b0), (x0, b1, x1, z1), (x0, b0, a0, b1), (a1, b0, x1, b1)]
    return [slab(f"{name}-{n}", *row, height, floor) for n, row in enumerate(rows) if row[0] < row[2] and row[1] < row[3]]


shapes, decks = [], []
for c in COURTS:
    edges = (c.x0, c.z0, c.x1, c.z1)
    if c.under:                                                                         # a floor on posts, open at two corners for the ladders
        shapes.append(slab(c.name + "-foot", *edges, c.under[0]))
        decks += [slab(c.name, c.x0, c.z0, c.x1, 29, 3, c.under[1] + 1), slab(c.name + "-between", c.x0 + 2, 29, c.x1 - 2, 31, 3, c.under[1] + 1),
                  slab(c.name + "-back", c.x0, 31, c.x1, c.z1, 3, c.under[1] + 1)]
    elif c.name == "pond":
        shapes += around(c.name, *edges, *POND[:4], c.top + 1) + [slab("pond-bed", *POND[:4], POND[4] + 1)]
    else:
        shapes.append(slab(c.name, *edges, c.top + 1))
for n, (x0, z0, x1, z1, foot, way) in enumerate(STAIRS):
    shapes += [slab(f"flight-{n}-{step}", x0, z0 + step, x1, z0 + step + 1, foot + 2 + step) for step in range(3)]
layout = {"layers": [{"id": name, "name": name.title(), "base_y": 0, "layout": {"shapes": held, "groups": [
    {"id": name + "-all", "name": "All", "mirrors": True, "shapeIds": [s["id"] for s in held]}]}} for name, held in (("ground", shapes), ("stage", decks))]}

wools = both_teams([
    {"id": "wool-red-purple", "owner": "red", "color": "purple", "protection": [box(-54, 69, -42, 81)], "spawn": {"x": -48, "z": 76}, "doors": [{"edge": "north"}],
     "house": {"wings": [{"corners": [[-53, 70], [-44, 79]]}], "style": None, "chests": [[1, 8], [8, 8]]}, "monuments": [{"team": "blue", "x": 7, "z": -54, "height": {"at": 17}}]},
    {"id": "wool-red-lime", "owner": "red", "color": "lime", "protection": [box(66, 41, 78, 53)], "spawn": {"x": 73, "z": 47}, "doors": [{"edge": "west"}],
     "house": {"wings": [{"corners": [[67, 42], [76, 51]]}], "style": None, "chests": [[8, 1], [8, 8]]}, "monuments": [{"team": "blue", "x": -8, "z": -54, "height": {"at": 17}}]},
], ["yellow", "pink"])
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}], "maxPlayers": 12,
    "spawns": [{"id": "spawn-red", "team": "red", "x": 0, "z": 74, "turn": 180, "doors": [{"edge": "north"}], "protection": [box(-12, 62, 12, 78)],
                "house": {"wings": [{"corners": [[-8, 68], [7, 77]]}], "style": None}, "iron": [{"minX": -11, "minZ": 63, "renew": True}]}],
    "wools": wools,
    "chests": [{"x": -51, "z": 56, "turn": 0}, {"x": -46, "z": 56, "turn": 0}, {"x": 53, "z": 44, "turn": 270}, {"x": 53, "z": 49, "turn": 270}],
    "walls": [{"points": [[-54, 58], [-42, 58]]}, {"points": [[55, 41], [55, 53]]}],
    "build": {"maxHeight": 40, "areas": [box(-30, -20, 30, 20), box(-42, 41, -30, 53), box(30, 41, 42, 53)]},
    "observer": {"x": 0, "z": 0, "height": {"at": 52}, "turn": 180, "head": made.CLAUDE,
                 "signHolders": [{"x": x, "z": z, "turn": 180} for x, z in made.HOLDERS]},
    "meta": {"name": "Fifteen Stones"}, "gamemodes": ["ctw"],
}
RECIPES = {
    "hall": made.hall(), "pavilion": made.pavilion(), "stilts": made.stilts(24, 12, 5), **made.PINES, "lantern": made.lantern(), "screen": made.folding_screen(),
    "gate": made.gate(), "hedge": made.hedge(5, 2), "boards": made.planks_over_pond(), "flag": made.flag(), "pad": made.pad(), "lamp": made.paper_lamp(), "tray": made.tray(),
    "great": made.boulder(10, 8, 5.4, .5, even=True), "broad": made.boulder(6.6, 5, 2.8, .3, .4), "small": made.boulder(3.4, 3.4, 1.7), "tall": made.boulder(5.2, 4.4, 4.2, .8, .2), "low": made.boulder(5, 3, 1.8),
    "flat": made.boulder(5.6, 4.2, 1.7, 0, .3), "pagoda-purple": made.pagoda(10), "pagoda-yellow": made.pagoda(4), "store-lime": made.store(5), "store-pink": made.store(6),
}


def at(y):
    return {"height": {"at": y}}


ALONE = {"mirrors": False}
pieces = [
    piece("spawn-house", -8, 68, "hall", **{"for": "spawn-red"}),
    piece("pagoda-purple", -53, 70, **{"for": "wool-red-purple"}, **ALONE), piece("store-lime", 67, 42, **{"for": "wool-red-lime"}, **ALONE),
    piece("pagoda-yellow", 52, -71, turn=180, **{"for": "wool-blue-yellow"}, **ALONE), piece("store-pink", -68, -43, turn=180, **{"for": "wool-blue-pink"}, **ALONE),
    piece("pavilion", 13, 39), piece("stilts", -12, 20, **at(5)), piece("pond-boards", -24, 22, "boards", **at(LOW)),
    piece("screen-west", -7, 23, "screen"), piece("screen-east", 4, 26, "screen"),
    *[piece(f"gate-{z}", -54, z, "gate") for z in (44, 50)],
    *[piece(f"stone-{n}", x, z, style) for n, (x, z, style) in enumerate(STONES)], piece("fifteenth", 0, 0, "great", **ALONE),
    piece("pine-moss", 26, 26, "pine-a"), piece("pine-oculus", 21, 47, "pine-c"), piece("pine-hall", 7, 82, "pine-b"), piece("pine-front", -15, 27, "pine-c", turn=90),
    *[piece(f"lantern-{n}", x, z, "lantern") for n, (x, z) in enumerate([(-10, 57), (9, 57), (-14, 33), (44, 43)])],
    piece("hedge-hall", -4, 83, "hedge"),
    *[piece(f"flag-{n}", x, 21, "flag") for n, x in enumerate((-29, 27))],
    *[{"id": name, "kind": "object", "recipe": style, "for": word, "paint": "team"} for name, style, word in
      (("spawn-pad", "pad", "spawn point"), ("wool-pad", "pad", "wool spawn"), ("marker", "lamp", "goal marker"))],
    {"id": "tray", "kind": "object", "recipe": "tray", "for": "observer"},
]
water = {"id": "pond-water", "material": solid(9), "outline": {"type": "rectangle", "min_x": POND[0], "min_z": POND[1], "max_x": POND[2], "max_z": POND[3]},
         "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "pond-bed", "side": "below"}]}
swamp = {"id": "still water", "biome": {"kind": "solid", "id": 6}, "outline": water["outline"]}
TINT = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}
cloth = [{"id": f"cloth of {name}", "material": TINT, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in ("spawn-house", "flag-0", "flag-1")]
refinement = {
    "themes": {"garden": {"paint": [{"id": "fill", "material": solid(1)}]}}, "mapTheme": "garden", "biome": {"kind": "solid", "id": 29}, "modifiers": [], "paint": ground.paint() + [water, swamp, *cloth],
    "dressing": {"recipes": RECIPES, "paints": {"team": [{"id": "team colour", "masks": [{"kind": "blocks", "blocks": ["wool"]}], "material": TINT}]}, "pieces": kinds(pieces, RECIPES), "placement": [
        {"id": "observer floor level", "for": ["observer"]},                            # the stand hangs in the air, over the middle
    ]},
    "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-31",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
