#!/usr/bin/env python3
"""Clerestory: four teams in a church without a roof, a quarter turned about 0, 0.

Red holds the south east. Its quarter is a ring round a hole: the chapel the team spawns in on the outer corner, a garden to each side, and the
chapel of the wool on the inner corner, which is reached from the gardens alone. Four naves lie on the axes and lead to the crossing in the
middle. Between the wool and everything it faces hangs a corner of church windows over the void, on piers that run down to the floor of the
world. The sides of the ground keep their courses of rock and carry a blind arcade, seven blocks a bay, as the windows do.

Everything of red's quarter is measured from two centres: the spawn chapel's at HOME and the wool chapel's at HALL.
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
from tree_families import family  # noqa: E402

GROUND, CHOIR, MIDDLE = 12, 15, 15                                                         # top courses: gardens and naves, the wool, the crossing
CEILING = 34
HOME, HALL = 62, 31                                                                        # the centre column of the spawn chapel and of the wool's
EDGE, END = 51, 74                                                                         # the first column of the court and gardens, one past the last
NEAR = 24                                                                                  # the first column of the wool's ground
WINDOW = 17


# ---------------------------------------------------------------- the ground

def slab(name, x0, x1, z0, z1, theme, height=GROUND):
    """A piece of ground from x0 to x1 and z0 to z1, the last ones past its edge."""
    return {"id": name, "type": "rectangle", "operation": "add", "floor": 0, "theme": theme, "min_x": x0, "max_x": x1, "min_z": z0, "max_z": z1, "height": height + 1}


shapes = [
    slab("court", EDGE, END, EDGE, END, "garth"),
    slab("garden-east", EDGE, END, NEAR, EDGE, "garth"), slab("garden-south", NEAR, EDGE, EDGE, END, "garth"),
    *[slab(f"step-east-{n}", 39 + 4 * n, 43 + 4 * n, NEAR, 39, "tiled", CHOIR - n) for n in range(3)],
    *[slab(f"step-south-{n}", NEAR, 39, 39 + 4 * n, 43 + 4 * n, "tiled", CHOIR - n) for n in range(3)],
    slab("choir", NEAR, 39, NEAR, 39, "tiled", CHOIR),
    slab("nave", 30, END, -8, 8, "garth"),
    *[slab(f"apron-{n}", x, end, -8, 8, "tiled", MIDDLE - n) for n, (x, end) in enumerate(((11, 12), (12, 14), (14, 17), (17, 19)))],
]
centre = [slab("crossing", -11, 11, -11, 11, "tiled", MIDDLE)]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [*shapes, *centre], "groups": [
    {"id": "quarter", "name": "Quarter", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}, {"id": "middle", "name": "Middle", "mirrors": False, "shapeIds": ["crossing"]}]}}]}
modifiers = []


# ---------------------------------------------------------------- paint

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}, **rest}


STONE, ANDESITE, GRASS, DIRT, BRICK = solid(1), solid(1, 5), solid(2), solid(3), solid(98)
CLAY, BROWN, CREAM, COBBLE, DRESSED, KEY = solid(172), solid(159, 12), solid(159, 0), solid(4), solid(1, 6), solid(98, 3)
FOOT = bands("height", (STONE, 5), (COBBLE, 1), (ANDESITE, 4), (COBBLE, 1), (STONE, 40))
THEMES = {
    "garth": theme_rules(FOOT, FOOT, bands("depth", (GRASS, 1), (DIRT, 2)), 3),
    "tiled": theme_rules(FOOT, FOOT, CLAY, 1),
}
TILE = {"kind": "checker", "size": 1, "even": CLAY, "odd": BROWN}


# ---------------------------------------------------------------- the sides of the ground

def cells():
    """The columns of red's ground and of the crossing, each with the course on top."""
    for shape in [*shapes, *centre]:
        for x in range(shape["min_x"], shape["max_x"]):
            for z in range(shape["min_z"], shape["max_z"]):
                yield (x, z), shape["height"] - 1


def turned(place, quarters):
    x, z = place
    for _ in range(quarters % 4):
        x, z = -z - 1, x                                                                   # a block's quarter turn about the middle
    return x, z


def faces():
    """Every straight run of the ground's sides that faces the void: the way it faces and its columns in order, for red's quarter and the crossing."""
    ground = {}
    for place, top in cells():
        ground[place] = top
    every = {turned(place, q) for place in ground for q in range(4)}
    for step, along in (((1, 0), 1), ((-1, 0), 1), ((0, 1), 0), ((0, -1), 0)):
        rim = sorted((p for p in ground if (p[0] + step[0], p[1] + step[1]) not in every), key=lambda p: (p[1 - along], p[along]))
        run = []
        for p in rim + [None]:
            if run and (p is None or p[1 - along] != run[-1][1 - along] or p[along] != run[-1][along] + 1):
                yield step, run
                run = []
            if p is not None:
                run.append(p)


# stand-ins a face turns into stairs climbing inward
UPRIGHT, TURNED, VOID = {"stair": 0}, {"stair": 4}, solid(0)


def posts(length):
    """The columns of the piers of a face `length` columns long: equal bays counted from both ends, so the face is its own mirror image. What the
    bays leave over thickens the pier in the middle, or both end piers where the bays are odd in number."""
    fits = []
    for wide in (6, 7, 8):
        for bays in range(1, (length - 1) // wide + 1):
            over = length - 1 - bays * wide
            if bays % 2 == 0 or over % 2 == 0:
                fits.append((over, abs(wide - 7), bays, wide))
    if not fits:
        return set(range(length))
    over, _, bays, wide = min(fits)
    lead = over // 2 if bays % 2 else 0
    near = {lead + n * wide for n in range(bays // 2 + 1)}
    stands = near | {length - 1 - u for u in near}
    solid = set(range(lead + 1)) | set(range(length - 1 - lead, length))
    if bays % 2 == 0:
        solid |= set(range(lead + bays // 2 * wide, length - lead - bays // 2 * wide))
    return stands | solid


def arcade(tops):
    """What a face lays at (column, course), `tops` being the course of the ground's surface on each column: a frame along the top, a string course
    under it, and below them a blind arcade with a pointed arch in every bay. The courses of rock show inside the arches and between them."""
    length = len(tops)
    stands = posts(length)
    laid = {}
    for u, top in enumerate(tops):
        for y in range(8, top - 1):
            laid[u, y] = BRICK
        laid[u, top - 1] = BROWN
        laid[u, top] = DRESSED
        laid[u, 0] = DRESSED
        if u in stands:
            for y in range(top - 1):
                laid[u, y] = DRESSED
    ordered = sorted(stands)
    for left, right in zip(ordered, ordered[1:]):
        inner = range(left + 1, right)
        if len(inner) < 4:
            continue
        for u in inner:
            laid[u, 7] = TINT(159)                                                         # the team's line across the whole bay
        for u in inner[1:-1]:
            laid[u, 6] = BROWN                                                             # the brown line under it
            for y in range(1, 6):
                laid[u, y] = BRICK                                                         # the panel
        for u in (inner[0], inner[-1]):
            laid[u, 6] = BRICK                                                             # the corner the arch turns at
            for y in range(1, 6):
                laid[u, y] = BROWN
        for u in inner[2:-2]:                                                              # a hollow in the panel, a lip of stairs under and over
            laid[u, 2], laid[u, 3], laid[u, 4] = UPRIGHT, VOID, TURNED
    return laid


def side_rules():
    """The faces as paint rules: one for every upright stretch of one block, on the columns that carry it."""
    ground = dict(cells())
    every = {turned(place, q): top for place, top in ground.items() for q in range(4)}
    for n, (step, run) in enumerate(faces()):
        laid = arcade([every[place] for place in run])
        ordered = sorted(posts(len(run)))
        inward = {(1, 0): 1, (-1, 0): 0, (0, 1): 3, (0, -1): 2}[step]                        # which way a stair on this face climbs
        for left, right in zip(ordered, ordered[1:]):
            for u in range(left + 2, right - 1):
                if every[run[u]] == GROUND:                                                # two courses of brick: a hollow of two stairs
                    laid[u, 9], laid[u, 10] = UPRIGHT, TURNED
        laid = {at: solid(109, inward + material["stair"]) if "stair" in material else material for at, material in laid.items()}
        spans = {}
        for u, place in enumerate(run):
            y = 0
            while y <= every[place]:
                if (u, y) not in laid:
                    y += 1
                    continue
                last = y
                while laid.get((u, last + 1)) == laid[u, y]:
                    last += 1
                spans.setdefault((y, last, json.dumps(laid[u, y])), []).append(u)
                y = last + 1
        for (low, high, material), columns in spans.items():
            first = columns[0]
            for k, u in enumerate(columns):
                if k + 1 == len(columns) or columns[k + 1] != u + 1:
                    (x0, z0), (x1, z1) = run[first], run[u]
                    yield {"id": f"side-{n}-{low}-{high}-{first}", "material": json.loads(material), "outline": box(min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)),
                           "masks": [{"kind": "height", "from": low, "to": high}, {"kind": "blocks", "blocks": ["air"], "side": "beside"}]}
                    if k + 1 < len(columns):
                        first = columns[k + 1]


def box(x0, x1, z0, z1):
    """A rectangle whose last column is x1 and whose last row is z1."""
    return {"type": "rectangle", "min_x": x0, "max_x": x1 + 1, "min_z": z0, "max_z": z1 + 1}


def field(name, x0, x1, z0, z1, inner=TILE, frame=BROWN, line=CREAM, path=False):
    """A floor in square rings: a frame, a line and a field, so that no pattern runs over its edge."""
    label = {"label": "path"} if path else {}
    return [{"id": f"{name}-frame", "material": frame, "outline": box(x0, x1, z0, z1), **label}, {"id": f"{name}-line", "material": line, "outline": box(x0 + 1, x1 - 1, z0 + 1, z1 - 1), **label},
            {"id": f"{name}-field", "material": inner, "outline": box(x0 + 2, x1 - 2, z0 + 2, z1 - 2), **label}]


def landings():
    """The flat of every step to the wool: a brown panel with a bar of the team's clay along its middle, on both flights."""
    for n, low in enumerate((39, 43, 47)):
        for name, turn in (("east", lambda x0, x1, z0, z1: box(x0, x1, z0, z1)), ("south", lambda x0, x1, z0, z1: box(z0, z1, x0, x1))):
            yield {"id": f"landing-{name}-{n}", "material": BROWN, "outline": turn(low, low + 2, NEAR + 1, 37)}
            yield {"id": f"landing-{name}-{n}-bar", "material": TINT(159), "outline": turn(low + 1, low + 1, NEAR + 3, 35)}


AIR = {"kind": "blocks", "blocks": ["air"]}
ON = lambda *blocks: [AIR, {"kind": "blocks", "blocks": list(blocks), "side": "below"}]
NOISE = lambda scale, start, seed=0: {"kind": "noise", "seed": seed, "scale": scale, "from": start}
SHARE = lambda part: {"kind": "cell", "to": part}
TINT = lambda block: {"kind": "teamTint", "blockId": block, "neutral": solid(block)}
WALK = lambda centre: (centre - 3, centre + 3)                                             # a walk seven wide about a door
paint = [
    *field("court-walk", EDGE + 1, END - 2, EDGE + 1, END - 2, inner=CLAY),
    *field("walk-east", *WALK(HOME), NEAR + 1, EDGE), *field("walk-south", NEAR + 1, EDGE, *WALK(HOME)),
    *field("cross-east", EDGE, HOME - 4, *WALK(HALL)), *field("cross-south", *WALK(HALL), EDGE, HOME - 4),
    *landings(),
    *field("choir-floor", NEAR + 1, 37, NEAR + 1, 37), *field("chapel-floor", HOME - 5, HOME + 5, HOME - 5, HOME + 5, inner=CLAY), *field("wool-floor", HALL - 5, HALL + 5, HALL - 5, HALL + 5, inner=CLAY),
    {"id": "wool-pad-ring", "material": CREAM, "outline": box(HALL - 2, HALL + 1, HALL - 2, HALL + 1)}, {"id": "wool-pad-bed", "material": CLAY, "outline": box(HALL - 1, HALL, HALL - 1, HALL)},
    *field("nave-walk", 30, END - 2, -3, 2, path=True),
    *[{"id": f"tread-east-{n}", "material": solid(108, 1), "outline": box(x, x, NEAR, 38)} for n, x in enumerate((42, 46, 50))],
    *[{"id": f"tread-south-{n}", "material": solid(108, 3), "outline": box(NEAR, 38, z, z)} for n, z in enumerate((42, 46, 50))],
    *[{"id": f"tread-apron-{n}", "material": solid(108, 1), "outline": box(x, x, -8, 7)} for n, x in enumerate((11, 13, 16))],
    *field("crossing", -11, 10, -11, 10, inner=CLAY), *field("crossing-heart", -5, 4, -5, 4, inner=CLAY),
    {"id": "crossing-eye", "material": BROWN, "outline": box(-2, 1, -2, 1)}, {"id": "crossing-pupil", "material": CREAM, "outline": box(-1, 0, -1, 0)},
    *side_rules(),
    *[{"id": f"glass-{name}", "material": TINT(160), "masks": [{"kind": "blocks", "of": name, "parts": ["pane"]}]} for name in ("chapel", "choir-chapel")],
    *[{"id": f"cloth-{name}", "material": TINT(35), "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in ("chapel", "choir-chapel")],
    {"id": "tall-grass", "material": solid(31, 1), "masks": [*ON("grass block"), NOISE(5, .5, 2), SHARE(.25)]},
]


# ---------------------------------------------------------------- what stands on it

def recipe(name, x, z, style=None, **rest):
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def row(name, style, places, **rest):
    return [recipe(f"{name}-{n}", x, z, style, turn=turn[0] if turn else 0, **rest) for n, (x, z, *turn) in enumerate(places)]


def pairs(places):
    """Each place of the east garden with its twin in the south garden, over the diagonal."""
    return [at for x, z in places for at in ((x, z), (z, x))]


# cypresses of the studio's families, the taller behind the spawn alone
styles = {**made.ALL, **{f"cypress-{n}": made.potted(family("cypress", 12, n)) for n in range(4)}, "cypress-tall": made.potted(family("cypress", 16, 7))}
LOADOUTS = os.path.join(HERE, "../../../pgm-studio/src/PgmStudio.Build/Library/loadouts.json")
WEST_ROW, EAST_ROW = HOME - 9, HOME + 9
TREES = [*pairs([(EAST_ROW, 30), (EAST_ROW, 38), (EAST_ROW, 46)]), (68, 5), (68, -6)]
GARDEN = [*[recipe(f"tree-{n}", x, z, "cypress-tall" if (x, z) in pairs([(EAST_ROW, 46)]) else f"cypress-{n % 4}", turn=90 * ((n + (n >= 6)) % 4)) for n, (x, z) in enumerate(TREES)],
          *row("red-bed", "bed-red", pairs([(WEST_ROW, 39)])), *row("pink-bed", "bed-pink", pairs([(WEST_ROW, 46)]))]
NAVE = [recipe("tomb-0", 39, 5, "tomb"), recipe("tomb-1", 39, -8, "tomb"), recipe("screen-0", 30, 6, "screen"), recipe("screen-1", 30, -7, "screen")]
LAMPS = row("candle", "candle", [*pairs([(HOME - 5, 25), (HOME + 5, 25)]), (34, 4), (34, -5), (56, 4), (56, -5)])
BUILT = [recipe("chapel", HOME, HOME, "chapel-spawn", **{"for": "spawn-red"}), recipe("choir-chapel", HALL, HALL, "chapel-wool", **{"for": "wool-red"}),
         
         *[recipe(f"window-{team}", *turned((WINDOW, WINDOW), k), height={"at": 3}, turn=90 * k, mirrors=False) for k, team in enumerate(made.GLASS)],
         recipe("vault", 0, 0, "crossing", height={"at": MIDDLE + 1}, mirrors=False)]
STANDARD = [{"id": "goal-marker", "kind": "object", "recipe": "marker", "for": "goal marker", "paint": "wool"},
            {"id": "spawn-pad", "kind": "object", "recipe": "pad", "for": "spawn point", "paint": "wool"},
            {"id": "observer-floor", "kind": "object", "recipe": "stand", "for": "observer"}]
def chests():
    """The wool chapel's stacks, two on each closed wall and each opening into the room, as the two walls mirror each other."""
    loot = json.load(open(LOADOUTS))
    for n, (dx, dz, turn) in enumerate(((-3, -5, 180), (3, -5, 180), (-5, -3, 90), (-5, 3, 90))):
        for level, role in enumerate(("wool lower", "wool upper")):
            yield {"id": f"chest-{n}-{level}", "kind": "chest", "x": HALL + dx, "z": HALL + dz, "turn": turn, "height": {"at": CHOIR + 1 + level}, "items": loot[role]}


props = [*BUILT, *GARDEN, *NAVE, *LAMPS, *chests()]
WINDOWS = [f"window-{team}" for team in made.GLASS]
CLOSE = [thing["id"] for thing in props if thing["id"] not in ("chapel", "choir-chapel")]
placement = [{"id": kind, "for": CLOSE, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road")]
placement.append({"id": "piece off door approach", "for": ["chapel", "choir-chapel"], "masks": []})   # the buttresses stand at the corners, clear of the doors
placement.append({"id": "piece held", "for": WINDOWS, "masks": []})                      # the piers run down to the floor of the world
placement.append({"id": "observer floor level", "for": ["observer"], "masks": []})         # the stand hangs over the middle of the map


# ---------------------------------------------------------------- how it is played

def region(x0, z0, x1, z1):
    return [{"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}]


def zone(x0, z0, x1, z1):
    """A build area and its three turned copies."""
    corners = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for _ in range(4):
        yield {"points": [list(at) for at in corners]}
        corners = [(-z, x) for x, z in corners]


TEAMS = (("red", "Red"), ("blue", "Blue"), ("yellow", "Yellow"), ("green", "Green"))
intent = {
    "symmetry": {"mode": "rot_90", "centerX": 0, "centerZ": 0},
    "teams": [{"id": name, "name": label, "color": name} for name, label in TEAMS], "maxPlayers": 8,
    "spawns": [{"id": "spawn-red", "team": "red", "x": HOME, "z": HOME, "turn": 135, "protection": region(EDGE, EDGE, EDGE + 20, EDGE + 20),
                "house": {"wings": [{"corners": [[HOME - 6, HOME - 6], [HOME + 6, HOME + 6]]}], "style": None, "monuments": [[1, 4], [2, 2], [4, 1]]},
                "doors": [{"edge": "north"}, {"edge": "west"}], "iron": [{"minX": EDGE, "minZ": EDGE, "renew": True}]}],
    "wools": [{"id": "wool-red", "owner": "red", "color": "red", "spawn": {"x": HALL, "z": HALL, "height": {"at": CHOIR}}, "protection": region(NEAR, NEAR, 39, 39),
               "house": {"wings": [{"corners": [[HALL - 6, HALL - 6], [HALL + 6, HALL + 6]]}], "style": None, "chests": []},
               "doors": [{"edge": "south"}, {"edge": "east"}]}],
    "build": {"maxHeight": CEILING, "areas": [*zone(EDGE, -NEAR, END, NEAR), *zone(18, -8, 31, 8)]},
    "observer": {"x": 0, "z": 0, "height": {"at": 47}, "turn": 135, "signHolders": [{"x": 0, "z": -6, "turn": 180, "height": {"at": 48}}, {"x": 0, "z": 6, "turn": 0, "height": {"at": 48}}]},
    "gamemodes": ["ctw"], "meta": {"name": "Clerestory"},
    "spawners": [{"id": "apple", "x": 0, "z": 0, "delay": "10s", "drops": [{"material": "golden apple", "amount": 1}]}],   # over the eye of the crossing floor
}
refinement = {
    "themes": THEMES, "mapTheme": "garth", "biome": {"kind": "solid", "id": 1}, "modifiers": modifiers, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"wool": [{"id": "team colour", "material": TINT(35), "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": made.kinds(props, styles) + STANDARD, "placement": placement}, "roomStyles": {"spawn": None, "wool": None},
    "authors": ["Opus 5.6", "Sonnet 5.6"], "created": "2026-12-28",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
