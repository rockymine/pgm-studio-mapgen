#!/usr/bin/env python3
"""Deux Rives: two-team rage in Paris. The Seine parts the sides, the Eiffel Tower stands astride it, and jump pads
carry players from the streets to the roofs and the decks of the tower.

The north bank is stated and the half turn makes the south bank. `ground.py` lays the land, `made.py` the buildings,
`pads.py` the jump pads, which it also writes into the exported map.xml.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import ground  # noqa: E402
import made  # noqa: E402
import pads  # noqa: E402
from ground import STREET, WATER  # noqa: E402
from paint_rules import theme_rules  # noqa: E402


# ---------------------------------------------------------------- blocks

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


STONE, ANDESITE, SMOOTH, DIORITE, COBBLE = solid(1), solid(1, 5), solid(1, 6), solid(1, 4), solid(4)
QUARTZ, COARSE = solid(155), solid(3, 1)
BRICK, SLAB, GRASS, DIRT, GRAVEL, TILE, SLATE = solid(98), solid(43), solid(2), solid(3), solid(13), solid(155), solid(159, 9)
BANK = cell(3, 4, STONE, STONE, ANDESITE, BRICK)
SETTS = cell(5, 2, COBBLE, STONE, COBBLE, ANDESITE)              # the small square stones of a Paris street
TURF = bands("depth", (GRASS, 1), (DIRT, 2))


def theme(top, depth=1, wall=BRICK):
    return theme_rules(BANK, wall, top, depth)


THEMES = {
    "street": theme(SETTS), "avenue": theme(SETTS), "place": theme(ANDESITE), "court": theme(SMOOTH), "stair": theme(BRICK),
    "quay": theme(cell(7, 3, STONE, SLAB, STONE, SMOOTH)), "garden": theme(TURF, 3), "wall": theme(BRICK),
    "bed": theme(cell(9, 3, GRAVEL, solid(82), GRAVEL, STONE), 2), "metro": theme(GRAVEL, 1, TILE),
}


# ---------------------------------------------------------------- paint

def rect(x0, z0, x1, z1):
    return {"type": "rectangle", "min_x": x0, "min_z": z0, "max_x": x1 + 1, "max_z": z1 + 1}


def disc(x, z, radius):
    return {"type": "ellipse", "center_x": x, "center_z": z, "radius": radius, "radius_z": radius}


def star(x, z, points, far, near):
    turns = [(math.pi * n / points, far if n % 2 == 0 else near) for n in range(2 * points)]
    return {"type": "polygon", "vertices": [[round(x + r * math.sin(a), 2), round(z + r * math.cos(a), 2)] for a, r in turns]}


TOP = [{"kind": "depth", "to": 1}]
FLOOR = TOP + [{"kind": "height", "from": STREET, "to": STREET}]


def floor(name, material, outline, *masks):
    return {"id": name, "material": material, "outline": outline, "masks": [*FLOOR, *masks]}


def frame(name, x0, z0, x1, z1, edge, field=None):
    """A border one block wide round a field."""
    return [floor(f"{name}-edge", edge, rect(x0, z0, x1, z1)), *([floor(f"{name}-field", field, rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1))] if field else [])]


paint = [
    # the pavements round every block of houses, and the kerb along the quay
    *[floor(f"pavement-{n}", SMOOTH, rect(*box)) for n, box in enumerate((
        (-31, -51, -9, -26), (8, -51, 30, -26), (-34, -80, -13, -52), (12, -80, 32, -52), (-56, -40, -38, -25), (31, -78, 33, -26)))],
    floor("kerb", SLAB, rect(-56, -15, 55, -14)),
    # the avenue: a walk of dark stone between two lines
    *frame("avenue", -7, -50, 6, -27, SLAB, SETTS), *frame("walk", -3, -50, 2, -27, SLATE, ANDESITE),
    # the star of the Étoile inside its ring
    floor("etoile-ring", SLATE, disc(0, -70, 9.5)), floor("etoile-field", ANDESITE, disc(0, -70, 8.5)), floor("etoile-star", DIORITE, star(0, -70, 12, 8.4, 3.6)), floor("etoile-heart", SLATE, disc(0, -70, 2.2)),
    # the court of the Louvre: a grid of pale lines inside a frame
    *frame("court", 33, -67, 48, -28, SLATE),
    # the road along the quay: a white line down it and stripes before each bridge
    *[floor(f"line-{x}", SLAB, rect(x, -21, x + 2, -21)) for x in range(-34, 34, 6) if not -24 < x < 22],
    *[floor(f"stripe-{x}", QUARTZ, rect(x, -19, x, -16)) for x0 in (-43, 37) for x in range(x0, x0 + 6, 2)],
    # tiles, a yellow line and the platform of the Métro
    {"id": "platform", "material": SMOOTH, "masks": [{"kind": "height", "from": 3, "to": 3}, {"kind": "blocks", "blocks": ["air"], "side": "above"}], "outline": rect(-46, -26, -26, 25)},
    # white tiles in the Métro, with a line of green under the vault
    *[{"id": f"tiles-{side}-{part}", "material": material, "outline": rect(*box), "masks": [{"kind": "height", "from": low, "to": high}, {"kind": "blocks", "blocks": ["air"], "side": "beside"}]}
      for side, box in (("west", (-46, -27, -20, 26)), ("east", (19, -27, 45, 26))) for part, material, low, high in (("wall", QUARTZ, 3, 6), ("line", solid(159, 13), 7, 7))],
    # a square of soil round each street tree
    *[{"id": f"soil-{n}", "material": COARSE, "outline": rect(x - 1, z - 1, x + 1, z + 1), "masks": FLOOR} for n, (thing, x, y, z) in enumerate(made.PLACES) if thing.startswith("tree") and y == made.G],
    # the jump pads that lie in the ground
    *[{"id": f"pad-{name}{part}", "material": material, "outline": rect(x - r, z - r, x + r, z + r), "masks": [*TOP, {"kind": "height", "from": y - 1, "to": y - 1}]}
      for name, (x, y, z) in ((name, pad[0]) for name, pad in pads.PADS.items()) for part, material, r in (("-frame", SMOOTH, 2), ("", solid(*made.PAD), 1))],
]


# ---------------------------------------------------------------- how it is played

pieces = [{"id": "seine", "kind": "fluid", "fluid": "water", "shape": "basin", "level": WATER, "outline": rect(-56, -9, 55, 8)}]
CITY = made.city()
standing = [
    made.placed("tower", made.tower(), mirrors=False), made.placed("sacre-coeur", made.sacre_coeur()),
    made.placed("moulin", made.moulin()), *[made.placed(name, model) for name, (model, _) in CITY.items()],
    made.placed("louvre", made.louvre()), made.placed("pyramid", made.pyramid()),
    made.placed("bridge-middle", made.bridge(-4, 3)), made.placed("bridge-west", made.bridge(-44, -37, True)), made.placed("bridge-east", made.bridge(36, 43, True)),
    made.placed("boat", made.boat()), made.placed("train-west", made.train(-25)), made.placed("train-east", made.train(21)),
    made.placed("underground", made.underground()), made.placed("railings", made.railings()),
    *[made.placed(f"metro-{side}", made.metro_mouth(side == "west")) for side in ("west", "east")],
    *[made.placed(f"metro-stair-{side}", made.metro_stair(side == "west")) for side in ("west", "east")],
    made.placed("balloon", made.balloon(), mirrors=False),
]
recipes = {name: recipe for name, recipe, _ in standing}
pieces += [piece for _, _, piece in standing]
street_recipes, street_pieces = made.furniture()
recipes |= street_recipes
pieces += street_pieces
CLOSE = [piece["id"] for piece in pieces if "recipe" in piece]
placement = [{"id": line, "for": CLOSE, "masks": []} for line in ("piece back from house", "piece off object", "piece back from road", "piece off drawn object")]

SPAWNERS = [
    {"id": "apple", "at": {"x": 5.5, "y": 56, "z": -4.5}, "pad": "gold block", "delay": "30s", "maxEntities": 1, "drops": [{"material": "golden apple", "amount": 1}]},
    {"id": "arrows", "at": {"x": -28.5, "y": 4, "z": -13.5}, "pad": "iron block", "delay": "10s", "maxEntities": 2, "drops": [{"material": "arrow", "amount": 1}]},
]
layout = {"pieces": [{"id": "arc", "kind": "object"}], "layers": ground.layers() + made.layered("arc", made.arc())}
intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Rive Droite", "color": "red"}, {"id": "blue", "name": "Rive Gauche", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"id": "etoile", "team": "red", "point": {"x": 0, "y": STREET + 1, "z": -70}, "yaw": 0,
                "protection": [{"points": [[-10, -80], [10, -80], [10, -61], [-10, -61]]}]}],
    "rage": True, "killPoints": 1, "spawners": SPAWNERS, "fallDamage": False, "timeLimit": {"duration": "8m", "result": "score"}, "respawn": {"delay": "2s"}, "killHeight": -4,
    "observer": {"point": {"x": -84, "y": 45, "z": 0}, "yaw": 270, "signHolders": [{"point": {"x": -88, "y": 46, "z": 1}, "facing": "east"}]},
}
refinement = {
    "themes": THEMES, "mapTheme": "street", "biome": {"kind": "solid", "id": 4}, "paint": paint,
    "dressing": {"recipes": recipes, "pieces": pieces, "placement": placement},
    "roomStyles": {"spawn": None}, "authors": ["Opus 5.6"], "created": "2026-12-28",
}
if __name__ == "__main__":
    for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
        with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
            json.dump(document, out, indent=1)
            out.write("\n")
