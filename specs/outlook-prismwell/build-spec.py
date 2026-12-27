#!/usr/bin/env python3
"""Prismwell: king of the hill for four teams on an abstract board, turned by quarters about 0, 0.

A white slab hangs in the void with a square well stepped into its middle, one colour to every ring. A gallery hangs over
the well with four boards to drop from. Four courts stand on the diagonals, each a point walled on two sides. Everything is
a rectangle. The north arm is stated, red's, and the quarter turn lays the rest.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)

PLATE, COURT, WALK, SPAWN, GALLERY, BOTTOM = 40, 41, 42, 44, 45, 34      # top courses


def slab(name, x0, x1, z0, z1, top, thick=1, theme="white", **rest):
    """A rectangle of blocks from x0 to before x1, `thick` courses down from `top`."""
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "max_x": x1, "min_z": z0, "max_z": z1,
            "floor": top - thick + 1, "height": thick, "theme": theme, **rest}


def side(name, half, wide, top, **rest):
    """The north side of a square ring, which the quarter turn closes."""
    return slab(name, -half, half - wide, -half, -half + wide, top, **rest)


# ---------------------------------------------------------------- the board
RINGS = [(22, 39), (19, 38), (16, 37), (13, 36), (10, 35)]                 # half the side of a step of the well, its top course
ground = [
    side("plate", 30, 8, PLATE),
    *[side(f"ring-{top}", half, 3, top, theme=f"ring-{top}") for half, top in RINGS],
    slab("bottom", -7, 7, -7, 7, BOTTOM, theme="ring-34"),
    slab("arm", -5, 5, -42, -30, PLATE + 1),
    slab("walk", -34, 34, -54, -42, WALK),
    slab("corner", 30, 34, -42, -30, PLATE), slab("corner-fill", 34, 42, -34, -30, PLATE), slab("corner-east", 26, 30, -42, -30, PLATE),
    slab("court", 34, 58, -58, -34, COURT),
    slab("porch", -14, 14, -58, -54, SPAWN - 1),
    slab("home", -16, 16, -86, -58, SPAWN),
    # what a player stands behind
    slab("baffle", -7, 7, -48, -46, WALK + 3, 4, "dark"),
    slab("court-wall-north", 34, 58, -58, -56, COURT + 3, 4, "dark"), slab("court-wall-east", 56, 58, -56, -34, COURT + 3, 4, "dark"),
    slab("court-block-a", 38, 41, -43, -40, COURT + 2, 3, "dark"), slab("court-block-b", 50, 53, -52, -49, COURT + 2, 3, "dark"),
    slab("walk-block-a", -22, -19, -50, -46, WALK + 2, 3, "dark"), slab("walk-block-b", 19, 22, -50, -46, WALK + 2, 3, "dark"),
    slab("plate-block", -18, -12, -27, -25, PLATE + 2, 3, "dark"),
]
stair = [slab(f"step-{n}", 5 + 3 * n, 8 + 3 * n, -28, -24, PLATE + 1 + n, 1 + (n > 0), "way") for n in range(5)]
# what holds the way up and the gallery: square posts down to the ring or the plate under them
posts = [
    *[slab(f"post-{n}", x, x + 2, z, z + 2, GALLERY - 1, GALLERY - 1 - foot, theme="way") for n, (x, z, foot) in enumerate(
        ((-20, -20, 38), (-7, -19, 38), (5, -19, 38), (23, -28, PLATE), (23, -18, PLATE)))],
    slab("post-stair", 14, 16, -27, -25, GALLERY - 3, GALLERY - 3 - PLATE, theme="way"),
]
gallery = [
    *stair,
    slab("landing", 20, 25, -28, -16, GALLERY, theme="way"),
    side("gallery", 20, 4, GALLERY, theme="way"),
    slab("board", -2, 2, -16, -9, GALLERY, theme="way"),
]


# the team's own colour: a frame let into its deck and four pylons, a thing so that every quarter wears its own
colours = [
    *[slab(f"tile-{n}", x, x + 4, z, z + 4, SPAWN, theme="team") for n, (x, z) in enumerate(
        (x, z) for x in range(-16, 16, 4) for z in range(-86, -58, 4) if (x + z + 2) // 4 % 2 == 0)],
]
pylons = [
    *[slab(f"pylon-{n}", x, x + 2, z, z + 2, SPAWN + tall, tall, theme="team") for n, (x, z, tall) in enumerate(
        (x, z, tall) for z, tall in ((-86, 12), (-79, 9), (-72, 6), (-65, 3)) for x in (-16, 14))],
]


def layer(name, shapes, **rest):
    return {"id": name, "name": name.capitalize(), "base_y": 0, **rest, "layout": {"shapes": shapes, "groups": [
        {"id": f"{name}-arm", "name": "One arm", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}


layout = {"layers": [layer("ground", ground, underside={"edge": 2, "taper": 1, "undulation": 0, "seed": 1}), layer("gallery", gallery), layer("posts", posts), layer("colours", colours, thing="colours"), layer("pylons", pylons, thing="pylons")],
          "things": [{"id": "colours", "kind": "object"}, {"id": "pylons", "kind": "object"}]}


# ---------------------------------------------------------------- its colours

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


QUARTZ, DIORITE, BLACK, GREY = solid(155), solid(1, 4), solid(159, 15), solid(159, 9)
TINT = {"kind": "teamTint", "blockId": 159, "neutral": GREY}
SUNSET = {39: solid(159, 1), 38: solid(172), 37: solid(159, 6), 36: solid(159, 2), 35: solid(159, 10), 34: BLACK}     # no team's colour
UNDER = bands("depth", (QUARTZ, 2), (GREY, 1), (BLACK, 60))
WAY = solid(168, 2)                                                                   # every way up, one block
THEMES = {
    "way": {"surface": {"material": WAY, "depth": 1}, "wall": WAY, "fill": WAY, "rim": {"enabled": False}},
    "white": {"surface": {"material": QUARTZ, "depth": 1}, "wall": UNDER, "fill": UNDER, "rim": {"enabled": False}},
    "team": {"surface": {"material": TINT, "depth": 1}, "wall": TINT, "fill": TINT, "rim": {"enabled": False}},
    "dark": {"surface": {"material": GREY, "depth": 1}, "wall": BLACK, "fill": BLACK, "rim": {"enabled": False}},
}
THEMES |= {f"ring-{top}": {"surface": {"material": colour, "depth": 1}, "wall": UNDER, "fill": UNDER, "rim": {"enabled": False}}
           for top, colour in SUNSET.items()}


def panel(name, x0, x1, z0, z1, top):
    """A rectangle of the floor in square rings from its edge: quartz, a dark line, diorite, and in a wide one a second frame."""
    rings, inset = [(QUARTZ, 1), (GREY, 1), (DIORITE, 2), (QUARTZ, 1), (GREY, 1), (DIORITE, 2), (QUARTZ, 1), (GREY, 1), (DIORITE, 99)], 0
    for n, (material, wide) in enumerate(rings):
        a, b, c, d = x0 + inset, x1 - inset, z0 + inset, z1 - inset
        if min(b - a, d - c) < 1 or n % 3 == 0 and n and min(b - a, d - c) < 4:
            return
        yield {"id": f"{name}-{n}", "material": material, "outline": {"type": "rectangle", "min_x": a, "max_x": b, "min_z": c, "max_z": d},
               "masks": [{"kind": "height", "from": top, "to": top}, {"kind": "blocks", "blocks": ["air"], "side": "above"}]}
        inset += wide


# the flat parts, cut into rectangles that meet edge to edge
FLOOR = [("plate-corner", -30, -22, -30, -22, PLATE), ("plate-west", -22, -6, -30, -22, PLATE), ("plate-middle", -6, 6, -30, -22, PLATE), ("plate-east", 6, 22, -30, -22, PLATE),
         ("arm", -5, 5, -42, -30, PLATE + 1), ("walk-west", -34, -14, -54, -42, WALK), ("walk-middle", -14, 14, -54, -42, WALK), ("walk-east", 14, 34, -54, -42, WALK),
         ("corner", 26, 34, -42, -30, PLATE), ("corner-east", 34, 42, -34, -30, PLATE), ("court", 34, 58, -58, -34, COURT), ("porch", -14, 14, -58, -54, SPAWN - 1)]
paint = [rule for part in FLOOR for rule in panel(*part)]


# ---------------------------------------------------------------- what hangs over it

def cube(half, block):
    """The twelve edges of a cube of an even side about the middle of the board."""
    low, high = -half, half - 1
    return {(x, y, z): block for x in range(low, half) for y in range(low, half) for z in range(low, half)
            if sum(v in (low, high) for v in (x, y, z)) >= 2}


def prism():
    parts = {"outer": cube(11, (155, 0)), "middle": cube(7, (159, 1)), "inner": cube(4, (159, 2)),
             "stand": {**{(x, y, z): (155, 2) for x in (-1, 0) for y in range(2, 10) for z in (-1, 0)},
                       **{(x, 10, z): (155, 0) for x in range(-4, 4) for z in range(-4, 4)}},
             "ties": {}, "core": {(x, y, z): (89, 0) for x in range(-2, 2) for y in range(-2, 2) for z in range(-2, 2)}}
    for half, last in ((11, 7), (7, 4), (4, 2)):                               # a tie from corner to corner holds each cube in the next
        for step in range(last - 1, half):
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1):
                        x, y, z = (step if s > 0 else -step - 1 for s in (sx, sy, sz))
                        for block in ((x, y, z), (x - sx, y, z), (x - sx, y - sy, z)):
                            parts["ties"].setdefault(block, (155, 0))
    seen, rows = set(), []
    for name in ("core", "outer", "middle", "inner", "ties", "stand"):
        blocks = {at: block for at, block in parts[name].items() if at not in seen}
        seen |= set(blocks)
        rows.append({"name": name, "blocks": [[*at, *block] for at, block in sorted(blocks.items())]})
    return {"kind": "recipe", "label": "object", "parts": rows}


styles = {"prism": prism()}
props = [{"id": "prism", "kind": "recipe", "style": "prism", "x": 0, "z": 0, "height": {"at": 70}, "mirrors": False}]

# ---------------------------------------------------------------- how it is played
TEAMS = ("red", "blue", "green", "yellow")
intent = {
    "symmetry": {"mode": "rot_90", "centerX": 0, "centerZ": 0},
    "teams": [{"id": team, "name": team.capitalize(), "color": team} for team in TEAMS],
    "maxPlayers": 12,
    "spawns": [{"team": "red", "point": {"x": 0, "y": SPAWN + 1, "z": -74}, "yaw": 0,
                "protection": [{"points": [[-9, -82], [9, -82], [9, -64], [-9, -64]]}],
                "house": {"wings": [{"corners": [[-6, -80], [5, -69]]}]}, "doors": [{"edge": "south"}]}],
    "controlPoints": [
        {"id": "well", "name": "Middle Well", "anchor": {"x": -1, "z": -1}, "size": 8, "points": 2, "captureTime": "8s"},
        *[{"id": f"court-{n}", "name": f"{name} Court", "anchor": {"x": x, "z": z}, "size": 6, "points": 1, "captureTime": "5s"}
          for n, (name, x, z) in enumerate((("North East", 46, -46), ("South East", 44, 46), ("South West", -48, 44), ("North West", -46, -48)))],
    ],
    "scoreLimit": 900,
    "observer": {"point": {"x": 0, "y": 80, "z": 0}, "yaw": 0,
                 "signHolders": [{"point": {"x": 0, "y": 81, "z": z}, "facing": facing} for z, facing in ((-3, "south"), (3, "north"))]},
}
refinement = {
    "themes": THEMES, "mapTheme": "white", "biome": {"kind": "solid", "id": 1}, "modifiers": [], "paint": paint,
    "dressing": {"styles": styles, "props": props}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Claude"], "created": "2026-12-27",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
