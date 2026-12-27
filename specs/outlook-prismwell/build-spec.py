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
    slab("court-wall-north", 34, 60, -60, -58, COURT + 3, 6, "dark"), slab("court-wall-east", 58, 60, -58, -34, COURT + 3, 6, "dark"),
]
# let into the well: under each board a pier that keeps the height of the second ring
inset = [
    slab("pier", -3, 3, -19, -8, 38, 5, "pier"),
    # square posts under the gallery, their outer face flush with it
    *[slab(f"post-{n}", x, x + 2, -20, -18, GALLERY - 1, GALLERY - 39, theme="way") for n, x in enumerate((-20, -7, 5))],
]
# four blocks of two by two, each a sprinting jump from the one before, and the gallery is the fifth
hops = [slab(f"hop-{n}", 6 + 4 * n, 8 + 4 * n, -24, -22, PLATE + 1 + n, 1 + n, "hop") for n in range(4)]
gallery = [
    side("gallery", 20, 4, GALLERY, theme="way"),
    slab("board", -2, 2, -16, -5, GALLERY, theme="way"),
    slab("perch", -3, 0, -3, 0, GALLERY, 2, "way"),                                    # hangs over the middle, two blocks from every board
]


def corner(name, x, z, sx, sz, near, far, top):
    """Two walls in an L that hold one corner of a square round (x, z): `near` and `far` say where an arm ends and where the walls stand."""
    def across(middle, sign, a, b):
        return tuple(sorted((middle + sign * a, middle + sign * b)))
    yield (f"{name}-a", *across(x, sx, near, far), *across(z, sz, far - 1, far), top)
    yield (f"{name}-b", *across(x, sx, far - 1, far), *across(z, sz, near, far - 1), top)


# What a player stands behind: three high, the middle course grey glass between solid ends, to look through and not to shoot through.
# Name, rectangle, top course of the floor. The first hold the four corners round a point, two blocks from it.
COVERS = [
    *[arm for n, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))) for arm in corner(f"court-{n}", 46, -46, sx, sz, 2, 6, COURT)],
    *corner("well", 0, 0, -1, -1, 3, 7, BOTTOM),
    ("ring-a", -12, -8, -15, -14, 37), ("ring-b", 8, 12, -15, -14, 37),
    ("spawn-wall", -8, 8, -60, -58, SPAWN), ("baffle", -7, 7, -49, -47, WALK), ("plate", -17, -11, -27, -25, PLATE),
    ("walk-a", -25, -23, -51, -45, WALK), ("walk-b", 23, 25, -51, -45, WALK),
]
cover_foot, cover_glass, cover_top = [], [], []
for name, x0, x1, z0, z1, floor in COVERS:
    cover_foot.append(slab(f"{name}-foot", x0, x1, z0, z1, floor + 1, 1, "dark"))
    cover_top.append(slab(f"{name}-top", x0, x1, z0, z1, floor + 3, 1, "dark"))
    if x1 - x0 >= z1 - z0:
        parts = (("end-a", x0, x0 + 1, z0, z1, "dark"), ("glass", x0 + 1, x1 - 1, z0, z1, "glass"), ("end-b", x1 - 1, x1, z0, z1, "dark"))
    else:
        parts = (("end-a", x0, x1, z0, z0 + 1, "dark"), ("glass", x0, x1, z0 + 1, z1 - 1, "glass"), ("end-b", x0, x1, z1 - 1, z1, "dark"))
    cover_glass += [slab(f"{name}-{part}", *box, floor + 2, 1, theme) for part, *box, theme in parts]


# the team's own colour: a frame let into its deck and four pylons, a thing so that every quarter wears its own
colours = [
    *[slab(f"tile-{n}", x, x + 4, z, z + 4, SPAWN, theme="team") for n, (x, z) in enumerate(
        (x, z) for x in range(-16, 16, 4) for z in range(-86, -58, 4) if (x + z + 2) // 4 % 2 == 0)],
]
SIDE = ((-86, 12), (-79, 10), (-72, 8), (-65, 6), (-60, 4))                              # where a pylon stands along the deck, how tall
BACK = ((-6, 14), (4, 14))
pylons = [
    *[slab(f"pylon-{n}", x, x + 2, z, z + 2, SPAWN + tall, tall, theme="team") for n, (x, z, tall) in enumerate(
        [(x, z, tall) for z, tall in SIDE for x in (-16, 14)] + [(x, -86, tall) for x, tall in BACK])],
]
# panes between the pylons from the second course up, so nobody walks off the deck
panes = [
    *[slab(f"pane-{n}", x, x + 1, z + 2, end, SPAWN + 3, 2, theme="pane") for n, (x, z, end) in enumerate(
        (x, z, end) for (z, _), (end, _) in zip(SIDE, SIDE[1:]) for x in (-16, 15))],
    *[slab(f"pane-back-{n}", x, end, -86, -85, SPAWN + 3, 2, theme="pane") for n, (x, end) in enumerate(((-14, -6), (-4, 4), (6, 14)))],
]


def layer(name, shapes, **rest):
    return {"id": name, "name": name.capitalize(), "base_y": 0, **rest, "layout": {"shapes": shapes, "groups": [
        {"id": f"{name}-arm", "name": "One arm", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}


layout = {"layers": [layer("ground", ground, underside={"edge": 2, "taper": 1, "undulation": 0, "seed": 1}), layer("gallery", gallery), layer("inset", inset), layer("hops", hops), layer("colours", colours, thing="colours"), layer("pylons", pylons, thing="pylons"), layer("panes", panes, thing="pylons"),
                     layer("cover-foot", cover_foot, thing="covers"), layer("cover-glass", cover_glass, thing="covers"), layer("cover-top", cover_top, thing="covers")],
          "things": [{"id": "colours", "kind": "object"}, {"id": "pylons", "kind": "object"}, {"id": "covers", "kind": "object"}]}


# ---------------------------------------------------------------- its colours

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


QUARTZ, DIORITE, BLACK, GREY = solid(155), solid(1, 4), solid(159, 15), solid(159, 9)
TINT = {"kind": "teamTint", "blockId": 159, "neutral": GREY}
PANE = {"kind": "teamTint", "blockId": 160, "neutral": solid(160, 9)}
GLASS = solid(95, 7)
SUNSET = {39: solid(159, 1), 38: solid(172), 37: solid(159, 6), 36: solid(159, 2), 35: solid(159, 10), 34: BLACK}     # no team's colour
UNDER = bands("depth", (QUARTZ, 2), (GREY, 1), (BLACK, 60))
WAY = solid(168, 2)                                                                   # every way up, one block
THEMES = {
    "way": {"surface": {"material": WAY, "depth": 1}, "wall": WAY, "fill": WAY, "rim": {"enabled": False}},
    "white": {"surface": {"material": QUARTZ, "depth": 1}, "wall": UNDER, "fill": UNDER, "rim": {"enabled": False}},
    "team": {"surface": {"material": TINT, "depth": 1}, "wall": TINT, "fill": TINT, "rim": {"enabled": False}},
    "pane": {part: {"material": PANE, "depth": 1} if part == "surface" else PANE for part in ("surface", "wall", "fill")} | {"rim": {"enabled": False}},
    "glass": {"surface": {"material": GLASS, "depth": 1}, "wall": GLASS, "fill": GLASS, "rim": {"enabled": False}},
    "pier": {"surface": {"material": QUARTZ, "depth": 1}, "wall": BLACK, "fill": BLACK, "rim": {"enabled": False}},
    "hop": {"surface": {"material": WAY, "depth": 1}, "wall": BLACK, "fill": BLACK, "rim": {"enabled": False}},
    "dark": {"surface": {"material": GREY, "depth": 1}, "wall": BLACK, "fill": BLACK, "rim": {"enabled": False}},
}
THEMES |= {f"ring-{top}": {"surface": {"material": colour, "depth": 1}, "wall": UNDER, "fill": UNDER, "rim": {"enabled": False}}
           for top, colour in SUNSET.items()}


def panel(name, x0, x1, z0, z1, top, rings=None):
    """A rectangle of the floor in square rings from its edge: quartz, a dark line, diorite, and in a wide one a second frame."""
    rings, inset = rings or [(QUARTZ, 1), (GREY, 1), (DIORITE, 2), (QUARTZ, 1), (GREY, 1), (DIORITE, 2), (QUARTZ, 1), (GREY, 1), (DIORITE, 99)], 0
    for n, (material, wide) in enumerate(rings):
        a, b, c, d = x0 + inset, x1 - inset, z0 + inset, z1 - inset
        if min(b - a, d - c) < 1 or n % 3 == 0 and n and min(b - a, d - c) < 4:
            return
        yield {"id": f"{name}-{n}", "material": material, "outline": {"type": "rectangle", "min_x": a, "max_x": b, "min_z": c, "max_z": d},
               "masks": [{"kind": "height", "from": top, "to": top}, {"kind": "blocks", "blocks": ["air"], "side": "above"}]}
        inset += wide


# the rings of a court close on its point, six wide
COURT_RINGS = [(QUARTZ, 1), (GREY, 1), (DIORITE, 3), (QUARTZ, 1), (GREY, 1), (DIORITE, 1), (QUARTZ, 1), (GREY, 99)]


# the flat parts, cut into rectangles that meet edge to edge
FLOOR = [("plate-corner", -30, -22, -30, -22, PLATE), ("plate-west", -22, -6, -30, -22, PLATE), ("plate-middle", -6, 6, -30, -22, PLATE), ("plate-east", 6, 22, -30, -22, PLATE),
         ("arm", -5, 5, -42, -30, PLATE + 1), ("walk-west", -34, -14, -54, -42, WALK), ("walk-middle", -14, 14, -54, -42, WALK), ("walk-east", 14, 34, -54, -42, WALK),
         ("corner", 26, 34, -42, -30, PLATE), ("corner-east", 34, 42, -34, -30, PLATE), ("court", 34, 58, -58, -34, COURT, COURT_RINGS), ("porch", -14, 14, -58, -54, SPAWN - 1)]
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
             "ties": {}, "core": {(x, y, z): (169, 0) for x in range(-2, 2) for y in range(-2, 2) for z in range(-2, 2)}}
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


LADDER = {"kind": "recipe", "label": "object", "parts": [{"name": "rungs", "blocks": [[x, y, 0, 65, 2] for x in (0, 1) for y in range(6)]}]}
styles = {"prism": prism(), "ladder": LADDER}
props = [{"id": "prism", "kind": "recipe", "style": "prism", "x": 0, "z": 0, "height": {"at": 70}, "mirrors": False},
         *[{"id": f"ladder-{n}", "kind": "recipe", "style": "ladder", "x": x, "z": -21, "height": {"at": 40}} for n, x in enumerate((-20, -7))]]

# ---------------------------------------------------------------- how it is played
GOODS = (("golden apple", 1, 2), ("arrow", 16, 1), ("wood", 32, 1), ("ender pearl", 1, 4), ("iron sword", 1, 5), ("bow", 1, 5), ("iron chestplate", 1, 8),
         ("diamond chestplate", 1, 16))
TEAMS = ("red", "blue", "green", "yellow")
intent = {
    "symmetry": {"mode": "rot_90", "centerX": 0, "centerZ": 0},
    "teams": [{"id": team, "name": team.capitalize(), "color": team} for team in TEAMS],
    "maxPlayers": 12,
    "spawns": [{"team": "red", "point": {"x": 0, "y": SPAWN + 1, "z": -74}, "yaw": 0,
                "protection": [{"points": [[-9, -82], [9, -82], [9, -64], [-9, -64]]}],
                "house": {"wings": [{"corners": [[-6, -80], [5, -69]]}]}, "doors": [{"edge": "south"}]}],
    "controlPoints": [
        {"id": "well", "name": "Middle Well", "layer": "ground", "anchor": {"x": -1, "z": -1}, "size": 8, "points": 2, "captureTime": "8s"},
        *[{"id": f"court-{n}", "name": f"{name} Court", "anchor": {"x": x, "z": z}, "size": 6, "points": 1, "captureTime": "5s"}
          for n, (name, x, z) in enumerate((("North East", 45, -47), ("South East", 45, 45), ("South West", -47, 45), ("North West", -47, -47)))],
    ],
    # the perch over the well pays best, a court a little, and the shop at each spawn takes it
    "spawners": [{"id": "perch-emerald", "at": {"x": 0, "y": GALLERY + 1, "z": 0}, "pad": "emerald block", "delay": "6s", "maxEntities": 6,
                  "drops": [{"material": "emerald", "amount": 1}]},
                 *[{"id": f"court-emerald-{n}", "at": {"x": x, "y": COURT + 1, "z": z}, "pad": "emerald block", "delay": "20s", "maxEntities": 3,
                    "drops": [{"material": "emerald", "amount": 1}]} for n, (x, z) in enumerate(((55, -55), (55, 55), (-55, 55), (-55, -55)))]],
    "shops": [{"id": "prism-shop", "name": "Prism Trader", "keeper": {"name": "Prism Trader", "mob": "Villager"}, "categories": [
        {"id": "supplies", "material": "golden apple", "name": "Supplies", "items": [
            {"material": material, "amount": amount, "payments": [{"price": price, "currency": "emerald"}]} for material, amount, price in GOODS]}]}],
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
