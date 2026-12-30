#!/usr/bin/env python3
"""Clampfire: a king of the hill board in a brickworks.

Three points lie on the line between the teams: the court of a ring kiln in the middle, a clay pit in the west and a
loading yard in the east. The half drawn here is z > 0 and the mirror over z = 0 makes the other. Heights of ground
are the level a player's feet stand on, so the top block lies one below."""
import copy
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SLUG = HERE.name
sys.path.insert(0, str(HERE.parents[1] / "tools" / "write"))
from sculpt.layers import compile_layers, rectangles  # noqa: E402

YARD, STEP, SPAWN = 20, 21, 22      # the works, the step up to the offices, the ground of a spawn
FLOOR = 18                          # the floor of the pit and of the kiln court
DRIFT = 16                          # the tunnel between them
DECK = 24                           # the firing floor on top of the kiln
DOCK = 23                           # the loading dock in the east

OUTLINE = [(62, 0), (62, 19), (56, 28), (44, 31), (32, 36), (26, 44), (20, 56), (13, 63), (-13, 63), (-20, 57),
           (-25, 44), (-34, 36), (-46, 33), (-57, 25), (-63, 14), (-63, 0)]


# ── materials ─────────────────────────────────────────────────────────────────────────────────────────────

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, *palette, size=3, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise,
            "palette": list(palette)}


def bands(axis, *rows):
    return {"kind": "banded", "axis": axis,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


BRICK, RED_CLAY, HARD_CLAY = solid(45), solid(159, 14), solid(172)
BLUE_CLAY, PALE_CLAY = solid(82), solid(159, 8)
SLATE = solid(159, 9)
GRAVEL, ANDESITE, COBBLE, STONE = solid(13), solid(1, 5), solid(4), solid(1)
DIRT, COARSE = solid(3), solid(3, 1)
SPRUCE, DARK_OAK = solid(5, 1), solid(5, 5)

BRICKWORK = bands("height", (BRICK, 22), (RED_CLAY, 1), (BRICK, 40))
SOIL = cell(22, DIRT, COARSE)
ROCK = cell(23, STONE, ANDESITE, STONE, COBBLE)
GAULT = cell(24, BLUE_CLAY, BLUE_CLAY, STONE)
# The cut under the works: soil, a bed of blue clay, a red seam, the clay again and rock at the foot.
STRATA = bands("height", (ROCK, 7), (GAULT, 5), (HARD_CLAY, 1), (GAULT, 4), (SOIL, 40))

STRATA_FACE = bands("height", (ROCK, 7), (GAULT, 5), (HARD_CLAY, 1), (GAULT, 13), (HARD_CLAY, 1), (GAULT, 40))

# Blocks of the drawn things, by name.
M = {
    "brick": BRICKWORK, "plain": BRICK, "seam": solid(43, 8), "iron": SLATE, "slate": SLATE,
    "stock": solid(24, 2), "green": solid(159, 8), "timber": solid(17, 1), "plank": SPRUCE, "dark": DARK_OAK,
    "beam_x": solid(17, 5), "beam_z": solid(17, 9), "coal": solid(173), "soot": solid(159, 15), "lamp": solid(89),
    "fire": solid(95, 1), "clay": GAULT, "rail": solid(66, 1), "slab": solid(44, 0), "tile": solid(159, 9),
    "brick_cap": solid(44, 4), "stock_cap": solid(44, 1), "green_cap": solid(126, 1), "smoke": solid(95, 0),
    "grey_smoke": solid(95, 8), "gold": solid(41),
}


def theme(surface, depth=1, fill=None, wall=None, rim=None):
    return {"surface": {"material": surface, "depth": depth}, "fill": fill or STRATA, "wall": wall or STRATA,
            "rim": rim or {"enabled": False}}


TURF = {"kind": "banded", "axis": "depth", "stack": {"bands": [
    {"material": solid(2), "thickness": 1}, {"material": DIRT, "thickness": 2}], "ending": "hold"}}
BRICK_FLOOR = cell(31, HARD_CLAY, RED_CLAY, HARD_CLAY, size=2)
ASHES = cell(37, PALE_CLAY, PALE_CLAY, HARD_CLAY, size=3)
themes = {
    "yard": theme(cell(32, COARSE, DIRT, COARSE, size=4), 2),
    "verge": theme(TURF, 3),
    "way": theme(cell(33, GRAVEL, ANDESITE, COBBLE, size=2), 1),
    "pit": theme(cell(34, BLUE_CLAY, BLUE_CLAY, STONE, size=4), 3, GAULT, GAULT),
    "bank": theme(TURF, 2, STRATA_FACE, STRATA_FACE),
    "court": theme(ASHES, 2, BRICK, BRICK),
    "plaza": theme(cell(35, solid(98), ANDESITE, solid(1, 6), STONE, size=3), 1),
    "drift": theme(GAULT, 2, GAULT, GAULT),
    "stair": theme(cell(36, solid(98), ANDESITE, solid(98), size=2), 1, BRICKWORK, BRICKWORK),
    "deck": theme(BRICK_FLOOR, 1, BRICKWORK, BRICKWORK),
}


# ── the ground ────────────────────────────────────────────────────────────────────────────────────────────

half, axis = [], []                 # shapes the mirror copies, and shapes that lie on it


def both(points):
    """A half outline that starts and ends on z = 0, closed by its own mirror image."""
    return points + [(x, -z) for x, z in reversed(points) if z > 0]


def shape(into, name, points, height, paint, **rest):
    into.append({"id": name, "type": "polygon", "operation": "add", "vertices": [list(p) for p in points],
                 "floor": 0, "height": height, "theme": paint, **rest})


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def cut(into, name, points, height, paint, **rest):
    shape(into, name, points, height, paint, height_mode="level", skirt=0, keepClear=True, **rest)


def stadium(half_length, radius, steps=14):
    """The upper half of a stadium outline, from the east end to the west."""
    right = [(half_length + radius * math.cos(a), radius * math.sin(a))
             for a in (math.pi / 2 * i / steps for i in range(steps + 1))]
    return [(round(x, 2), round(z, 2)) for x, z in right + [(-x, z) for x, z in reversed(right)]]


shape(axis, "works", both(OUTLINE), YARD, "yard")
shape(half, "verge-west", [(-63, 14), (-57, 25), (-46, 33), (-34, 36), (-28, 41), (-24, 34), (-36, 28), (-46, 24),
                           (-53, 17)], YARD, "verge")
shape(half, "verge-east", [(62, 12), (62, 19), (56, 28), (44, 31), (32, 36), (29, 40), (28, 30), (46, 28),
                           (58, 19)], YARD, "verge")
shape(half, "step", [(26, 44), (28, 41), (20, 39.5), (12, 36), (3, 34.5), (-6, 34), (-15, 36), (-22, 39), (-28, 41),
                     (-25, 44), (-20, 57), (0, 60), (20, 56)], STEP, "verge")
shape(half, "offices", [(23.5, 49), (20, 56), (13, 63), (-13, 63), (-20, 57), (-23, 48), (-14, 42), (-4, 40), (6, 40),
                        (15, 42)], SPAWN, "verge")
# The ways: from the door to the kiln, west to the pit and east to the loading yard.
shape(half, "way-door", rect(-3, 40.5, 3, 47), SPAWN, "way")
shape(half, "way-step", rect(-3, 34.7, 3, 40.5), STEP, "way")
shape(half, "way-kiln", rect(-3, 16, 3, 34.7), YARD, "way")
shape(half, "way-round", [(-3, 34.7), (3, 34.7), (11, 30), (11, 26), (3, 21), (-3, 21), (-11, 26), (-11, 30)], YARD, "way")
shape(axis, "kiln-floor", both(stadium(8, 16)), YARD, "court")
shape(half, "way-west", [(-3, 20), (-3, 28), (-26, 29), (-42, 28), (-51, 21), (-51, 13), (-45, 13), (-45, 19), (-39, 23),
                         (-26, 24)], YARD, "way")
shape(half, "way-east", [(3, 24), (3, 29), (12, 25.5), (28, 25), (31, 14), (33, 9), (41, 9), (41, 4), (30, 4),
                         (26, 13), (23, 20), (12, 20.5)], YARD, "way")
shape(axis, "loading-yard", both([(52, 0), (52, 11), (46, 12), (36, 11), (35, 5), (35, 0)]), YARD, "plaza")

# The pit: a floor two under the works, a cart ramp in each north and south face.
PIT = [(-34, 0), (-34, 5), (-36, 10), (-41, 13), (-50, 13), (-55, 10), (-57, 5), (-57, 0)]
cut(axis, "pit", both(PIT), FLOOR, "pit")
cut(half, "pit-ramp", rect(-51, 10, -45, 16), YARD, "way", anchor_heights=[FLOOR, FLOOR, YARD, YARD])

# The face the clay is won from: a bank behind the pit that nobody climbs, in three uneven lifts.
for name, height, points in (
        ("bank-low", 24, [(-56.5, 0), (-56.5, 5), (-54, 11), (-55.5, 17), (-58, 20), (-61, 18.5), (-63, 14), (-63, 0)]),
        ("bank-mid", 29, [(-58, 0), (-57.5, 6), (-56, 11), (-58.5, 16), (-62, 16), (-63, 14), (-63, 0)]),
        ("bank-top", 33, [(-60, 0), (-60.5, 4), (-58.5, 9), (-61, 13), (-63, 13), (-63, 0)])):
    shape(axis, name, both(points), height, "bank", keepClear=True)

# The court of the kiln, ringed by one step.
cut(axis, "court-step", both(stadium(8, 10)), FLOOR + 1, "stair")
cut(axis, "court", both(stadium(8, 8)), FLOOR, "court")

# The drift: down from the pit, a chamber round a pillar of clay, up into the court.
cut(axis, "drift-pit-step", both([(-35, 0), (-35, 3), (-37, 3), (-37, 0)]), FLOOR - 1, "drift")
cut(axis, "drift-west", both([(-29, 0), (-29, 3), (-35, 3), (-35, 0)]), DRIFT, "drift")
cut(half, "drift-chamber", rect(-32, 2, -22, 7), DRIFT, "drift")
cut(axis, "drift-east", both([(-16, 0), (-16, 3), (-27, 3), (-27, 0)]), DRIFT, "drift")
cut(axis, "drift-court-step", both([(-14, 0), (-14, 3), (-16, 3), (-16, 0)]), FLOOR - 1, "drift")

# The stair to the firing floor, and the dock with a ramp at each end.
cut(half, "deck-stair", rect(9, 16, 13, 27), DECK, "stair", anchor_heights=[DECK, DECK, YARD, YARD])
cut(axis, "dock", both([(61, 0), (61, 8), (52, 8), (52, 0)]), DOCK, "stair")
cut(half, "dock-ramp", rect(53, 8, 58, 15), DOCK, "stair", anchor_heights=[DOCK, DOCK, YARD, YARD])


def ground(name, shapes_half, shapes_axis, **rest):
    groups = []
    if shapes_axis:
        groups.append({"id": f"{name}-axis", "name": f"{name} on the line", "mirrors": False,
                       "shapeIds": [s["id"] for s in shapes_axis]})
    if shapes_half:
        groups.append({"id": f"{name}-half", "name": f"{name} of a side", "mirrors": True,
                       "shapeIds": [s["id"] for s in shapes_half]})
    return {"id": name, "name": name, "base_y": 0, **rest,
            "layout": {"shapes": shapes_axis + shapes_half, "groups": groups}}


def from_cells(name, cells, floor, height, paint):
    return [{"id": f"{name}-{i}", "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0,
             "max_x": x1 + 1, "max_z": z1 + 1, "floor": floor, "height": height, **paint}
            for i, (x0, z0, x1, z1) in enumerate(rectangles(cells))]


def ring(x, z):
    """How far the middle of a block lies from the long line through the kiln."""
    px, pz = x + .5, z + .5
    return math.hypot(px - max(-8, min(8, px)), pz)


BLOCKS = [(x, z) for x in range(-64, 64) for z in range(0, 64)]
# The roof over the drift is the ground of the lane and the kiln above it.
roof = {(x, z) for x, z in BLOCKS if -34 <= x < -16 and z < (7 if -32 <= x < -22 else 3)
        and not (-29 <= x < -27 and z < 2) and ring(x, z) > 10}
deck = {(x, z) for x, z in BLOCKS if 10 < ring(x, z) <= 17}
# The clay incline: level from the firing floor over the lane, then down to a tipple over the pit.
incline = {24: {(x, z) for x in range(-29, -24) for z in range(2)} - deck,
           23: {(x, z) for x in range(-34, -29) for z in range(2)},
           22: {(x, z) for x in range(-40, -34) for z in range(2)}}

cover = from_cells("drift-roof", roof, 19, 1, {"material": cell(33, GRAVEL, ANDESITE, COBBLE, size=2)})
upper = from_cells("firing-floor", deck, DECK - 1, 1, {"theme": "deck"})
for top, cells in incline.items():
    upper += from_cells(f"incline-{top}", cells, top - 1, 1, {"material": SPRUCE})


# ── the things of the works ───────────────────────────────────────────────────────────────────────────────

things, models = [], []


def put(model, x0, x1, y0, y1, z0, z1, block):
    """Fill x0..x1, y0..y1, z0..z1, both ends in."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                model[x, y, z] = block


def thing(name, model):
    layers = compile_layers({k: v for k, v in model.items() if k[2] >= 0}, prefix=f"{name}-",
                            layer_prefix=f"{name}-", group_name=name, thing=name)
    for layer in layers:
        for piece in layer["layout"]["shapes"]:
            piece["material"] = M[piece.pop("theme")]
            piece["keepClear"] = True
    things.append({"id": name, "kind": "object", "name": name.replace("-", " ")})
    models.extend(layers)


kiln = {}
for x, z in BLOCKS:
    d = ring(x, z)
    gate = (z < 3 and abs(x + .5) > 8) or (z > 3 and -3 <= x < 3)
    wicket = (z < 3 and x > 0) or (z > 3 and (10 <= x < 14 or -14 <= x < -10))
    if 16 < d <= 17 and not gate:
        put(kiln, x, x, YARD, DECK - 2, z, z, "brick")
    if 10 < d <= 11 and not wicket:
        put(kiln, x, x, YARD, DECK - 2, z, z, "brick")
    stair = 9 <= x < 13 and z > 3
    over_incline = x < -20 and z < 2
    if 16 < d <= 17 and not stair and not over_incline:
        kiln[x, DECK, z] = "seam"
        if (x + z) % 5 < 2:
            kiln[x, DECK + 1, z] = "brick"
    # Pilasters against the outer wall.
    if 17 < d <= 18 and (x % 6 == 0) and not gate and not stair and z > 4 and not -5 <= x < 5:
        put(kiln, x, x, YARD, YARD + 2, z, z, "seam")
    # The firing floor: coal beside the holes it is fed through.
    if 13 < d <= 14 and x % 8 == 4 and z > 3 and not 7 <= x < 15:
        put(kiln, x, x + 1, DECK, DECK + 1, z, z, "coal")
# The fires behind the inner wall.
for x in (-6, 5):
    for y in (YARD, YARD + 1):
        kiln[x, y, 10] = "fire"
thing("ring-kiln", kiln)

chimney = {}
for y in range(YARD, 57):
    r = 4 if y < YARD + 5 else 3 if y < 38 else 2
    for x in range(29, 37):
        for z in range(4):
            dx, dz = abs(x + .5 - 33), z + .5
            if max(dx, dz) < r and not (r > 2 and dx + dz > 2 * r - 1.5):
                chimney[x, y, z] = "seam" if y in (YARD + 5, 37, 54) else "soot" if y == 56 else "brick"
    if y == 55:
        put(chimney, 30, 35, y, y, 0, 2, "seam")
# The smoke the board is seen by, drifting east.
for cx, y, r in ((33, 59, 2.2), (34, 62, 2.8), (35, 66, 3.4), (36, 70, 3.2), (38, 73, 2.2)):
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for h in range(int(y - r), int(y + r) + 1):
            for z in range(0, int(r) + 1):
                if ((x + .5 - cx) / r) ** 2 + ((h + .5 - y) / (r * .75)) ** 2 + ((z + .5) / r) ** 2 <= 1 \
                        and (x, h, z) not in chimney:
                    chimney[x, h, z] = "grey_smoke" if h < y else "smoke"
thing("stack", chimney)


def beehive(name, cx, cz, r, wall, doors):
    """A round down-draught kiln: bands of iron, a dome, a vent on top. The doors go right through."""
    model = {}
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x + .5 - cx, z + .5 - cz)
            if d > r:
                continue
            top = YARD + wall + (r * .75) * math.sqrt(max(0, 1 - (d / r) ** 2))
            for y in range(YARD, int(round(top)) + 1):
                inside = d < r - 1.4 and y < YARD + 3 + (r - 1.4 - d) * .5
                door = any(test(x, z) for test in doors) and y < YARD + 3
                if doors and (door or inside):
                    continue
                model[x, y, z] = "iron" if d > r - 1 and y in (YARD + 1, YARD + wall) else "plain"
            if d < 1.5:
                y = int(round(top))
                put(model, x, x, y, y + 2, z, z, "seam")
                model[x, y + 3, z] = "soot"
    thing(name, model)


beehive("walk-through-kiln", 39.0, 20.0, 6.6, 3,
        [lambda x, z: x < 39 and 18 <= z < 21, lambda x, z: z < 20 and 39 <= x < 42])
beehive("shut-kiln", 54.0, 21.0, 4.6, 3, [])

# The bell wall: it keeps the firing floor from looking into a spawn's door, and the way splits round it.
bell = {}
put(bell, -6, 5, YARD, 25, 28, 29, "plain")
for x in (-6, -2, 1, 5):
    put(bell, x, x, YARD, 25, 28, 29, "seam")
put(bell, -7, 6, 26, 26, 28, 29, "slate")
put(bell, -2, 1, 27, 30, 28, 29, "plain")
put(bell, -2, 1, 31, 31, 28, 29, "slate")
for x in (-1, 0):
    for y in (28, 29):
        for z in (28, 29):
            del bell[x, y, z]
bell[-1, 29, 28] = bell[0, 29, 28] = "gold"
thing("bell-wall", bell)

# The incline's trestle and its rails.
trestle = {}
for top, cells in incline.items():
    for x, z in cells:
        if z == 0 and x > -39:
            trestle[x, top, z] = "rail"
put(trestle, -34, -34, YARD, YARD + 1, 2, 2, "timber")
put(trestle, -39, -39, FLOOR, YARD + 1, 2, 2, "timber")
thing("incline-trestle", trestle)

# A drying shed: open sides, a slate roof on posts, rows of unburnt bricks to fight between.

def drying_shed(name, x0, x1, z0, base, rows):
    """Seven deep from z0, with posts along both long sides and a ridge along x."""
    model = {}
    for x in range(x0, x1 + 1, 4):
        for z in (z0, z0 + 6):
            put(model, x, x, base, base + 3, z, z, "timber")
    for z in (z0, z0 + 6):
        for x in range(x0, x1 + 1):
            model[x, base + 4, z] = "beam_x"
    for step in range(5):
        for x in range(x0 - 1, x1 + 2):
            y = base + 4 + step
            for z in {z0 - 1 + step, z0 + 7 - step}:
                if (x, y, z) not in model:
                    model[x, y, z] = "slate"
    for step in range(1, 4):                      # the gables
        for z in range(z0 + step, z0 + 7 - step):
            for x in (x0, x1):
                if (x, base + 4 + step, z) not in model:
                    model[x, base + 4 + step, z] = "plank"
    for x in range(x0, x1 + 1, 8):                # tie beams
        for z in range(z0 + 1, z0 + 6):
            model[x, base + 4, z] = "beam_z"
    for a, b, z in rows:
        put(model, a, b, base, base + 1, z, z, "green")
    thing(name, model)


drying_shed("drying-shed", -28, -12, 31, YARD, [(-26, -21, 34), (-18, -14, 34)])


CAPS = {"plain": "brick_cap", "stock": "stock_cap", "green": "green_cap"}


def bricks(name, *stacks):
    """Stacks of bricks: (x, z, width, depth, height, kind). A stack two high or more ends in a broken course."""
    model = {}
    for x, z, w, d, h, kind in stacks:
        base = stacks_base(x, z)
        put(model, x, x + w - 1, base, base + h - 1, z, z + d - 1, kind)
        if kind not in CAPS or h < 2:
            continue
        for i in range(w):
            for j in range(d):
                if (i + j + x) % 3:
                    model[x + i, base + h, z + j] = CAPS[kind]
        if kind == "green":                       # unburnt bricks dry on boards
            put(model, x, x + w - 1, base, base, z, z + d - 1, "plank")
    thing(name, model)


def stacks_base(x, z):
    if z > 41:
        return SPAWN
    if -6 < x < 15 and z > 35:
        return STEP
    if ring(x, z) <= 8:
        return FLOOR
    if -56 < x < -35 and z < 12:
        return FLOOR
    if 52 <= x < 61 and z < 8:
        return DOCK
    return YARD


# Lamps in the drift, and the timber that holds its two mouths.
lamps = {}
for x in (-34, -17):
    put(lamps, x, x, DRIFT, DRIFT + 2, 2, 2, "timber")
for x in (-31, -24):
    lamps[x, DRIFT + 2, 6] = "lamp"
thing("drift-lamps", lamps)
bricks("court-stacks", (-9, 4, 2, 3, 2, "plain"), (7, 4, 2, 3, 2, "stock"), (-1, 6, 2, 2, 2, "green"),
       (11, 0, 2, 2, 2, "plain"))
bricks("ring-stacks", (-19, 8, 2, 2, 2, "green"), (4, 13, 2, 2, 2, "plain"), (-8, 11, 2, 2, 2, "green"),
       (18, 8, 2, 2, 2, "plain"))
bricks("forecourt-stacks", (-10, 20, 4, 2, 2, "plain"), (-14, 24, 2, 3, 3, "stock"),
       (17, 21, 3, 2, 2, "plain"), (-21, 21, 2, 4, 2, "green"), (8, 36, 3, 2, 2, "stock"))
bricks("yard-stacks", (37, 6, 3, 2, 2, "plain"), (45, 8, 5, 2, 2, "stock"), (36, 0, 2, 2, 2, "green"),
       (46, 15, 2, 3, 3, "plain"))
bricks("dock-stacks", (57, 0, 3, 2, 2, "stock"), (58, 5, 2, 3, 3, "plain"), (53, 4, 2, 1, 1, "plain"))
bricks("pit-shoring", (-41, 6, 1, 4, 2, "plank"), (-54, 4, 2, 2, 2, "clay"), (-47, 8, 4, 1, 2, "clay"),
       (-38, 7, 2, 1, 1, "clay"))
bricks("office-stacks", (-15, 44, 3, 2, 2, "plain"), (12, 45, 2, 3, 2, "stock"))
bricks("lane-stacks", (-31, 10, 2, 3, 2, "stock"), (-28, 17, 3, 2, 2, "plain"), (27, 6, 2, 3, 2, "green"))


# ── play ──────────────────────────────────────────────────────────────────────────────────────────────────

def house(corners, style=None):
    return {"wings": [{"corners": c} for c in corners], **({"style": style} if style else {})}


intent = {
    "symmetry": {"mode": "mirror_z", "centerX": 0, "centerZ": 0},
    "maxPlayers": 12,
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "spawns": [
        {"team": "red", "point": {"x": 0, "y": SPAWN, "z": 52}, "yaw": 180,
         "protection": [{"points": [[-8, 46], [8, 46], [8, 57], [-8, 57]]}],
         "doors": [{"edge": "north"}], "house": house([[[-6, 48], [5, 55]]])}],
    "controlPoints": [
        {"name": "Kiln Middle", "anchor": {"x": -1, "z": -1}, "size": 8, "points": 2, "captureTime": "6s"},
        {"name": "Clay Pit West", "anchor": {"x": -46, "z": -1}, "size": 8, "points": 1, "captureTime": "6s"},
        {"name": "Loading Yard East", "anchor": {"x": 45, "z": -1}, "size": 8, "points": 1, "captureTime": "6s"}],
    "spawners": [{"id": "drift-apples", "at": {"x": -24, "y": DRIFT, "z": 0}, "pad": "gold block", "delay": "30s",
                  "maxEntities": 2, "drops": [{"material": "golden apple", "amount": 1}]}],
    "scoreLimit": 1000,
    "observer": {"point": {"x": -84, "y": 40, "z": 0}, "yaw": -90,
                 "signHolders": [{"point": {"x": -86, "y": 41, "z": 0}, "facing": "east"}]},
}

# ── dressing ──────────────────────────────────────────────────────────────────────────────────────────────

SHELL = {
    "foundation": {"plate": {"stack": {"bands": [{"material": SPRUCE, "thickness": 1}], "ending": "hold"},
                             "extent": 1}},
    "roof": {"form": "gable", "pitch": 1, "overhang": 1, "body": SLATE, "verge": DARK_OAK, "gable": BRICK},
    "post": solid(43, 8),
    "wall": {"stack": {"bands": [{"material": BRICKWORK, "thickness": 5}], "ending": "hold"}, "extent": 5},
    "windows": {"form": "pane", "block": 102, "sill": 2, "width": 2, "height": 2, "spacing": 3},
    "storeys": [{"clear": 4, "post": solid(43, 8),
                 "wall": {"stack": {"bands": [{"material": solid(98), "thickness": 1},
                                              {"material": BRICKWORK, "thickness": 3},
                                              {"material": solid(43, 8), "thickness": 1}], "ending": "hold"},
                          "extent": 4},
                 "windows": {"form": "pane", "block": 102, "sill": 2, "width": 2, "height": 2, "spacing": 3}}],
}
props = [
    {"kind": "house", "id": "counting-house", "front": "west", "style": "works",
     "wings": [{"corners": [[13, 28], [19, 37]]}, {"corners": [[20, 30], [27, 34]]}]},
]
stand = [[x, 0, z, 45, 0] for x in range(-5, 5) for z in range(-4, 4)]
stand += [[x, 1, z, 43, 8] for x in range(-5, 5) for z in range(-4, 4) if (x in (-5, 4) or z in (-4, 3)) and x != 4]
stand += [[x, y, z, 45, 0] for x in (-5,) for z in (-4, 3) for y in range(2, 5)]
stand += [[x, -1, z, 45, 0] for x in range(-3, 3) for z in range(-2, 2)]
props.append({"kind": "recipe", "id": "observer-stand", "style": "observer-stand", "x": -84, "z": 0,
              "height": {"at": 40}, "mirrors": False})
TREES = [(-17, 50), (17, 51), (-14, 58), (13, 59), (-52, 26), (-41, 31), (45, 29)]
for i, (x, z) in enumerate(TREES):
    props.append({"kind": "tree", "id": f"tree-{i}", "x": x, "z": z, "turn": (i * 90) % 360, "style": "birch"})
for piece in half:
    if piece["theme"] == "verge":
        props.append({"kind": "flora", "id": f"weeds-{piece['id']}", "points": piece["vertices"],
                      "spec": {"coverage": 0.16, "scale": 4, "fernShare": 0.1, "flowerShare": 0.06, "tallShare": 0}})

refinement = {
    "authors": ["Opus 5.6"], "created": "2026-12-25", "themes": themes, "mapTheme": "yard",
    "biome": {"kind": "solid", "id": 3},
    "roomStyles": {"spawn": SHELL, "wool": SHELL},
    "dressing": {"styles": {"works": {"kind": "house", "shell": SHELL}, "birch": {"library": "birch"},
                            "observer-stand": {"kind": "recipe", "label": "object",
                                               "parts": [{"name": "stand", "blocks": stand}]}},
                 "props": props},
}

layout = {"layers": [ground("works", half, axis), ground("drift-roof", cover, []), ground("upper", upper, [])] + models,
          "things": things}

for suffix, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    (HERE / f"{SLUG}.{suffix}.json").write_text(json.dumps(document, indent=1) + "\n")
print(f"{SLUG}: {len(layout['layers'])} layers, {sum(len(l['layout']['shapes']) for l in layout['layers'])} shapes")
