"""Fairwind, once at 240 by 264 and once at half that: one plan in the blocks of the full map, laid out at a scale.

Red holds the south, blue its half turn. A brig lies in the harbour in the middle. West of her stands the building slip, whose crane lowers the first
monument into a hull in frame; east lies the port with its car park and the second monument. The painted town climbs behind the slip, a second
settlement stands over the port, one street joins the two, and a balloon is tied down on the headland of each side.

Lengths and heights are halved for the mini. What stands on the ground is not scaled but drawn again at its own size, by `made.kit`."""
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ROOT, os.path.join(ROOT, "..", "..", "tools", "write")]
import made  # noqa: E402
from sculpt.layers import compile_layers, pieces_of  # noqa: E402
from paint_rules import theme_rules  # noqa: E402

SEA, QUAY = 12, 14                                                                          # top courses of the full map; the mini has half
SLIP, PARK, SPAWN = (-24, 26), (43, 46), (-2, 121)


def between(value, *rows):
    """The value of a row list at a place, straight between two rows."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold"):
    return {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}}


# ---------------------------------------------------------------- the plan, in blocks of the full map

HOUSES = [("red-tall", -68, 50, 0), ("ochre", -56, 50, 0), ("slate", -44, 50, 0), ("white", -8, 50, 0), ("green", 5, 50, 0),
          ("green", -62, 71, 0), ("ochre-tall", -49, 70, 0), ("red", -37, 70, 0), ("red-tall", 14, 71, 0),
          ("slate", 33, 73, 0), ("ochre", 54, 72, 0), ("white", 67, 70, 0), ("red", 79, 68, 0), ("ochre-tall", 24, 94, 0)]
# where a house of the mini moves, by its number in the list, so that it keeps the ten blocks round a goal and its roof stays off the next; None leaves it out
MINI_HOUSES = {0: None, 1: (-68, 50), 2: (-52, 50), 3: (0, 50), 4: (16, 50), 5: (-70, 71), 6: (-53, 70), 10: (52, 77), 11: (68, 70), 12: (84, 68)}
MINI_ROADS = {"mill": (1.8, (3, 87), (20, 89), (45, 89), (56, 88), (61, 88)), "barn": (1.8, (-2, 80), (-16, 83), (-30, 82), (-46, 85))}
STORES = [("store-red", 16, 30, 0), ("store-slate", 94, 34, 0), ("barn", -30, 92, 0)]
SHEDS = [("shed-red", -105, 15, 0), ("shed-ochre", -95, 25, 0), ("shed-green", -83, 31, 0)]
MILL, BALLOON = (66, 93), (-90, 7)
FIELDS = [(38, 84, 53, 101), (-70, 80, -50, 95)]
ROADS = {"main": (2.6, (-2, 113), (-1, 104), (5, 93), (2, 82), (-8, 72), (-20, 62), (-24, 52), (-24, 40)), "street-west": (2.2, (-80, 41), (-60, 42), (-40, 42), (-24, 43)), "street-back": (2, (-72, 60), (-54, 60), (-36, 60), (-20, 60)),
         "terrace": (2.2, (-20, 60), (-4, 61), (12, 62), (30, 64), (52, 64), (76, 60)), "down": (2.6, (46, 64), (45, 58), (44, 53)), "down-east": (2.2, (74, 60), (84, 54), (90, 46)),
         "mill": (1.8, (3, 84), (20, 84), (32, 80), (45, 80), (57, 82), (65, 85)), "barn": (1.8, (-2, 80), (-16, 83), (-30, 82), (-42, 80), (-49, 83)),
         "head-west": (2.2, (-62, 42), (-70, 34), (-74, 22), (-75, 10), (-75, 0)), "head-east": (2.2, (75, 0), (74, 8), (70, 15), (66, 21)), "launch": (1.8, (-75, 9), (-83, 8))}
COAST = [(114, 0), (117, 12), (115, 26), (108, 40), (101, 52), (95, 62), (91, 76), (85, 92), (74, 104), (58, 110), (40, 111), (26, 111), (17, 116), (13, 127), (6, 132), (-4, 133), (-13, 130), (-18, 122), (-24, 113), (-38, 110), (-56, 107), (-70, 99),
         (-78, 86), (-81, 72), (-86, 60), (-94, 50), (-104, 40), (-113, 27), (-117, 12), (-114, 0)]


MINI_FIELDS = [(38, 93, 53, 105), FIELDS[1]]


def rough_ground(x, z):
    """The top course at a place before houses and fields are levelled into it."""
    side, east = abs(x) - 50, between(x, (6, 0), (22, 1))
    west_rows = between(z, (38, QUAY), (44, 16), (57, 16), (62, 18), (74, 21), (92, 23), (110, 26))
    east_rows = between(z, (53, QUAY), (65, 20), (76, 21), (92, 23), (110, 26))
    h = west_rows + (east_rows - west_rows) * east
    if z > 62:
        h += .8 * math.sin(x / 9 + 1) * math.sin(z / 7) * between(z, (62, 0), (74, 1), (102, 1), (110, 0))
        h += between(math.dist((x, z), MILL), (5, 3), (20, 0)) + between(math.dist((x, z), (-60, 104)), (3, 4), (18, 0))
    if x < -50 and z < 46:                                                                  # the headland of the balloon falls to the town behind it
        h = max(h, min(between(-x, (54, QUAY), (66, 20)), between(z, (27, 20), (42, 16))))
    if z < 16:
        shore = between(side + 1.5 * math.sin(z / 4), (0, 5), (9, SEA + .4), (13, 14), (24, 20))
        if x > 0:
            h = max(shore, 5) if side < 0 else min(shore, between(z, (4, 20), (18, QUAY)))
        else:
            h = shore
        if side < 2:
            h = min(h, 5 + .9 * math.sin(x / 6) * math.sin(z / 5) + between(z, (12, 0), (15, 1))) if side < 0 else h
    elif 50 < x and z < 19:
        h = min(h, QUAY)
    if abs(x - SLIP[0] - .5) < 7.6 and 7 < z < 35:                                          # the slip runs down into the water
        h = max(between(z, (7, 5), (12, 8.6), (34, QUAY)), h if z < 16 else 0)
    return h


class Plan:
    """The map at a scale: 1 is the full one, .5 the mini."""

    def __init__(self, scale):
        self.k, self.mini = scale, scale < 1
        self.kit = made.kit(self.mini)
        self.pads = []
        self.fields, self.roads = (MINI_FIELDS, ROADS | MINI_ROADS) if self.mini else (FIELDS, ROADS)
        self.stores = [("store-red", 16, 26, 0), *STORES[1:]] if self.mini else STORES
        moved = MINI_HOUSES if self.mini else {}
        self.houses = [(name, *moved.get(i, (x, z)), turn) for i, (name, x, z, turn) in enumerate(HOUSES) if moved.get(i, 0) is not None]
        self.sheds = SHEDS[::2] if self.mini else SHEDS
        spread = 2 if self.mini else 3
        for name, x, z, _ in (*self.houses, *self.stores, *self.sheds):
            rows = [row for part in self.kit[name]["parts"] for row in part["blocks"]]
            self.pad(x, z, max(row[0] for row in rows) / scale, max(row[2] for row in rows) / scale, spread)
        self.pad(*SPAWN, 12, 9, 5, 26)
        self.pad(*MILL, 8, 8, 4)
        self.pad(*BALLOON, 9, 9, 5, 20)
        for x0, z0, x1, z1 in self.fields:
            self.pad((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2 + 1, (z1 - z0) / 2 + 1, 5)

    def pad(self, x, z, across, deep, spread, level=None):
        self.pads.append((x, z, across, deep, spread / self.k * .7 if self.mini else spread, self.whole(rough_ground(x, z) if level is None else level)))

    def whole(self, h):
        """A height of the full map that is a whole course at this scale."""
        return round(h * self.k) / self.k

    def n(self, value):
        return math.floor(value * self.k + .5)

    def height(self, x, z):
        """The top course at a block's middle, both in blocks of this scale."""
        x, z = x / self.k, z / self.k
        h = rough_ground(x, z)
        for px, pz, across, deep, spread, level in self.pads:
            off = math.hypot(max(0, abs(x - px) - across), max(0, abs(z - pz) - deep))
            if off < spread:
                h = level + (h - level) * off / spread
        return h * self.k

    def box(self, x0, z0, x1, z1, inset=0):
        """The rectangle of blocks between two places of the full map, both included."""
        return {"type": "rectangle", "min_x": self.n(x0) + inset, "min_z": self.n(z0) + inset, "max_x": self.n(x1) + 1 - inset, "max_z": self.n(z1) + 1 - inset}

    def oval(self, x, z, radius):
        return {"type": "ellipse", "center_x": self.n(x) + .5, "center_z": self.n(z) + .5, "radius": radius, "radius_z": radius}


def ground_shapes(plan):
    k, step = plan.k, 2
    wide, deep = plan.n(121), plan.n(137)
    top = {(x, z): plan.height(x + .5, max(z, 0) + .5) for x in range(-wide, wide + 1) for z in range(-2, deep + 1)}
    points = []
    for (x, z), h in top.items():
        near = [top.get((x + a, z + b), h) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        if (x % step == 0 and z % step == 0) or max(near) - min(near) > 1.1 or plan.mini:
            points.append([x + .5, z + .5, round(h + 1, 2)])
    shapes = [{"id": "land", "type": "polygon", "operation": "add", "floor": 0, "theme": "coast", "vertices": [[round(x * k, 2), round(z * k, 2)] for x, z in smooth(COAST)], "points": points}]
    lay = plan.n(QUAY) + 1
    for name, x0, x1 in (("wall-west", -51, -32), ("wall-mid", -16, 51)):
        shapes.append({"id": name, "type": "rectangle", "operation": "add", "floor": 0, "height": lay, "height_mode": "level", "skirt": 0, "theme": "quay", "min_x": plan.n(x0), "max_x": plan.n(x1) + 1, "min_z": plan.n(16), "max_z": plan.n(16) + (2 if plan.mini else 3)})
    return shapes


def smooth(ring):
    """The line of a coast with its corners cut twice; its two ends on the middle line stay."""
    for _ in range(2):
        out = [ring[0]]
        for (ax, az), (bx, bz) in zip(ring, ring[1:]):
            out += [(ax * .75 + bx * .25, az * .75 + bz * .25), (ax * .25 + bx * .75, az * .25 + bz * .75)]
        ring = [*out, ring[-1]]
    return ring


def slip_layers(plan):
    """The slip as layers of one thing, since no prop may stand at a goal, with shores from its cradle and staging down to the ground."""
    ax, az, base = plan.n(SLIP[0]), plan.n(SLIP[1]), plan.n(QUAY) + 1
    blocks = {(x + ax, y + base, z + az): (ident, data) for part in plan.kit["yard"]["parts"] for x, y, z, ident, data in part["blocks"]}
    for (x, y, z), (ident, _) in list(blocks.items()):
        if x > ax - (6 if not plan.mini else 4) and ident in (17, 5) and y <= base + 1 and (z - az) % 4 == 0:
            low = round(plan.height(x + .5, z + .5) - .01)
            outer = x in (ax - 3, ax + 3, ax + 7) if not plan.mini else x in (ax - 1, ax + 1, ax + 4)
            if outer:
                blocks |= {(x, down, z): (17, 0) for down in range(low + 1, y) if (x, down, z) not in blocks}
    layers = compile_layers(blocks, "slip", "slip", piece="slip")
    for layer in layers:
        for shape in layer["layout"]["shapes"]:
            shape["material"] = dict(zip(("kind", "id", "data"), ("solid", *shape.pop("theme"))))
    return layers


# ---------------------------------------------------------------- paint

STONE, ANDESITE, POLISHED, BRICK, COBBLE, GRAVEL = solid(1), solid(1, 5), solid(1, 6), solid(98), solid(4), solid(13)
GRASS, DIRT, COARSE, SAND, QUARTZ = solid(2), solid(3), solid(3, 1), solid(12), solid(155)
RUST, CLAY, REDSAND, PALE = solid(159, 1), solid(172), solid(179, 2), solid(24, 2)
AIR = {"kind": "blocks", "blocks": ["air"]}
CORAL, YELLOW, TEAL = solid(159, 1), solid(159, 4), solid(168, 1)


def themes(plan):
    t = lambda n: max(1, round(n * plan.k))
    rock = bands("height", (cell(3, 4, STONE, ANDESITE), t(6)), (REDSAND, t(3)), (cell(4, 5, REDSAND, REDSAND, CLAY), t(3)), (PALE, 1), (cell(6, 5, CLAY, RUST), t(3)), (REDSAND, t(3)), (PALE, 1), (cell(7, 5, REDSAND, CLAY), 60))
    turf = bands("slope", (bands("depth", (GRASS, 1), (DIRT, 3)), 48), (rock, 60))
    shore = bands("slope", (SAND, 50), (rock, 60))
    return {"coast": theme_rules(rock, rock, bands("height", (shore, plan.n(QUAY) + 1), (turf, 80)), 3), "quay": theme_rules(BRICK, BRICK, BRICK, 1)}


def paint_rules(plan):
    mini = plan.mini
    floor = [{"kind": "height", "from": plan.n(QUAY), "to": plan.n(QUAY)}]
    paving = cell(21, 3, STONE, ANDESITE, POLISHED)
    lane = cell(22, 2, GRAVEL, ANDESITE, GRAVEL, COBBLE)
    road = lambda name, radius, *points: {"id": f"road-{name}", "label": "path", "material": lane, "masks": [{"kind": "slope", "to": 55}], "outline": {"type": "polyline", "radius": max(1.1, radius * plan.k * (1.12 if mini else 1)), "vertices": [[round(x * plan.k + .5, 1), round(z * plan.k + .5, 1)] for x, z in points], "rough": {"cell": 7, "share": .12, "seed": len(name)}}}
    quays = [("dock", (-51, 16, 7, 39)), ("port", (8, 16, 101, 53))]
    rules = [road(name, *row) for name, row in plan.roads.items()]
    for name, corners in quays:
        rules += [{"id": f"{name}-kerb", "material": BRICK, "outline": plan.box(*corners), "masks": floor}, {"id": f"{name}-floor", "material": paving, "outline": plan.box(*corners, 1 if mini else 2), "masks": floor}]
    px, pz = PARK
    park = (28, 24, 88 if mini else 78, 53)
    rules += [{"id": "park-kerb", "material": BRICK, "outline": plan.box(*park), "masks": floor}, {"id": "park", "material": POLISHED, "outline": plan.box(*park, 1), "masks": floor}]
    first, pitch = bays(plan)
    for row, (z0, z1) in enumerate(((26, 36), (41, 51))):
        for n in range(4):
            rules.append({"id": f"bay-{row}-{n}", "material": QUARTZ, "outline": {"type": "rectangle", "min_x": first + n * pitch, "max_x": first + n * pitch + 1, "min_z": plan.n(z0), "max_z": plan.n(z1) + 1}, "masks": floor})
    r = 7.6 if not mini else 4.1                                                            # a compass under the second goal
    gx, gz = plan.n(px), plan.n(pz)
    rules += [{"id": "rose-rim", "material": BRICK, "outline": plan.oval(px, pz, r + 1), "masks": floor}, {"id": "rose-field", "material": QUARTZ, "outline": plan.oval(px, pz, r), "masks": floor}, {"id": "rose-ring", "material": TEAL, "outline": plan.oval(px, pz, r * .72), "masks": floor}, {"id": "rose-heart", "material": QUARTZ, "outline": plan.oval(px, pz, r * .5), "masks": floor}]
    long = 6 if not mini else 3
    for n in range(long, 0, -1):
        w = (long - n) // 3
        for name, area in (("ns", (gx - w, gz - n, gx + w + 1, gz + n + 1)), ("ew", (gx - n, gz - w, gx + n + 1, gz + w + 1))):
            rules.append({"id": f"rose-{name}-{n}", "material": CORAL, "outline": dict(zip(("type", "min_x", "min_z", "max_x", "max_z"), ("rectangle", *area))), "masks": floor})
    r = 9 if not mini else 5                                                                # the launch ground: rings about the basket
    for name, share, material in (("rim", 1, BRICK), ("outer", .88, QUARTZ), ("mid", .66, CORAL), ("inner", .44, QUARTZ)):
        rules.append({"id": f"launch-{name}", "material": material, "outline": plan.oval(*BALLOON, r * share), "masks": [{"kind": "slope", "to": 30}]})
    sx, sz = plan.n(SPAWN[0]), plan.n(SPAWN[1])
    a, b = (9, 6) if not mini else (5, 3)
    hall = lambda n: {"type": "rectangle", "min_x": sx - a + n, "max_x": sx + a + 1 - n, "min_z": sz - b + n, "max_z": sz + b + 1 - n}
    rules += [{"id": "hall-edge", "material": solid(5, 1), "outline": hall(0)}, {"id": "hall-floor", "material": {"kind": "checker", "size": 1, "even": solid(5, 2), "odd": solid(5)}, "outline": hall(2 if not mini else 1)}]
    row = 3 if not mini else 2
    flowers = [(38, 4), (37, 0), (38, 6), (38, 5), (38, 7)]
    plants = []
    for f, corners in enumerate(plan.fields):                                                    # tulips in rows, inside a border of bare earth
        area = plan.box(*corners)
        rules += [{"id": f"field-{f}-edge", "material": COARSE, "outline": area}, {"id": f"field-{f}", "material": GRASS, "outline": plan.box(*corners, 1)}]
        x, n = area["min_x"] + 1, 0
        while x < area["max_x"] - 1:
            strip = {**area, "min_x": x, "max_x": min(x + row, area["max_x"] - 1), "min_z": area["min_z"] + 1, "max_z": area["max_z"] - 1}
            plants.append({"id": f"tulips-{f}-{n}", "material": solid(*flowers[n % 5]), "outline": strip, "masks": [AIR, {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "cell", "seed": 3 + n, "cellSize": 1, "jitter": 0, "rise": 1, "to": 1}]})
            x, n = x + row + 1, n + 1
            rules.append({"id": f"field-{f}-furrow-{n}", "material": COARSE, "outline": {**strip, "min_x": x - 1, "max_x": x}} if x < area["max_x"] - 1 else None)
    plant = lambda name, block, data, seed, share: {"id": name, "material": solid(block, data), "masks": [AIR, {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "cell", "seed": seed, "cellSize": 1, "jitter": 0, "rise": 1, "to": share}]}
    wild = [plant("cornflower", 38, 3, 47, .012), plant("dandelion", 37, 0, 43, .015), plant("daisy", 38, 8, 41, .02), plant("grass-tall", 31, 1, 31, .16)]
    cloth = [{"id": f"cloth-{name}", "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in ("hall",)]
    return [rule for rule in rules if rule] + plants + wild + cloth


def bays(plan):
    return plan.n(55 if not plan.mini else 62), 7 if not plan.mini else 4


# ---------------------------------------------------------------- what stands on it

def props_of(plan):
    mini = plan.mini
    n, quay, sea = plan.n, plan.n(QUAY), plan.n(SEA)
    put = lambda name, x, z, style=None, **rest: {"id": name, "kind": None, "recipe": style or name, "x": n(x), "z": n(z), **rest}
    row = lambda name, style, places: [put(f"{name}-{i}", x, z, style if isinstance(style, str) else style[i % len(style)], turn=(turn or [0])[0]) for i, (x, z, *turn) in enumerate(places)]
    first, pitch = bays(plan)
    built = [put("hall", *SPAWN, room="spawn-red"), *[put(f"house-{i}", x, z, name, turn=turn) for i, (name, x, z, turn) in enumerate(plan.houses)], *[put(name, x, z, name, turn=turn) for name, x, z, turn in (*plan.stores, *plan.sheds)], put("mill", *MILL)]
    afloat = [put("brig", 0, 0, height={"at": sea}, mirrors=False), {**put("jetty", 0, 0, height={"at": quay}), "z": n(16) - 1}, put("smack", 36, 11, turn=90, height={"at": sea}), put("smack-red", -48 if mini else -42, 10, turn=0 if mini else 90, height={"at": sea}),
              put("dinghy", 22, 11, height={"at": sea}), put("buoy-0", 49, 4, "buoy", height={"at": sea}), put("buoy-1", -39, 1, "buoy", height={"at": sea})]
    cars = [{**put(f"car-{r}{i}", 0, z, f"car-{(r * 3 + i) % 4}", turn=turn), "x": first + pitch * i + (3 if not mini else 2)} for r, (z, turn) in enumerate(((31, 0), (46, 180))) for i in range(3)]
    goods = [*row("crates", "crates", ((-48, 35), (-10, 22), (5, 38), (27, 21), (88, 22), (48, 20))), *row("casks", "casks", ((-12, 35), (26, 40), (84, 44), (-49, 22))), *row("pots", "pots", ((-7, 34), (54, 19), (-49, 30), (-99, 12))),
             *row("nets", "nets", ((-9, 28), (57, 22), (-80, 22))), *row("stall", ("stall-0", "stall-1"), ((-2, 24), (-2, 31), (-34, 54), (-15, 55)))]
    street = [*row("lamp", "lamp", ((-9, 18), (9, 18), (30, 19), (-50, 39), (-30, 47), (-18, 47), (-30, 64), (4, 65), (22, 60), (40, 60), (60, 60), (-14, 101), (8, 85), (-68, 27), (68, 8), (34, 56))),
              *row("seat", "seat", ((-13, 64), (20, 66), (-82, 18), (10, 100))), *row("bed", "bed", ((-1, 53), (-50, 54), (60, 66), (44, 70)))]
    field = [*row("bales", "bales", ((-42, 84), (-45, 93), (-20, 98), (-100, 28), (56, 98)))]
    if mini:                                                                                # the ten blocks round a goal and the way before the spawn weigh double here
        goals = [(n(x), n(z)) for x, z in (SLIP, PARK)]
        free = lambda prop: all(max(abs(prop["x"] - x), abs(prop["z"] - z)) > 12 + (4 if x < 0 and prop["x"] < x else 0) for x, z in goals) and not (abs(prop["x"] + 1) < 9 and prop["z"] > 36)
        goods, street = [prop for prop in goods if free(prop)], [prop for prop in street if free(prop)]
    out = [*built, *afloat, put("balloon", *BALLOON), *cars, *goods, *street, *field]
    # trees, tried at random places of the meadow, off the ways and off all that stands
    dice, held = random.Random(5), [(x, z, 9.5) for _, x, z, _ in plan.houses] + [(x, z, 13) for _, x, z, _ in plan.stores] + [(x, z, 8) for _, x, z, _ in plan.sheds] + [(*MILL, 15), (*BALLOON, 18), (*SPAWN, 19), (-2, 104, 11), (-2, 93, 10), (-2, 84, 7)]
    if mini:
        held = [(x, z, r * 1.5) for x, z, r in held]
    held += [(prop["x"] / plan.k, prop["z"] / plan.k, 5) for prop in (*goods, *street, *field)]
    trees, kinds = [], ("oak", "birch", "oak-low", "oak-high", "birch", "oak")
    line = [(ax + (bx - ax) * s / 12, az + (bz - az) * s / 12) for _, *way in plan.roads.values() for (ax, az), (bx, bz) in zip(way, way[1:]) for s in range(13)]
    ring = smooth(COAST)
    for _ in range(9000):
        x, z = dice.uniform(-112, 112), dice.uniform(1, 112)
        meadow = z > 60 or (x < -67 and z < 44) or (x > 78 and z < 8) or (x > 80 and z > 59)
        if not meadow or not inside(ring, x, z, 5) or any(math.dist((x, z), (a, b)) < r for a, b, r in held) or any(math.dist((x, z), at) < 5.8 for at in line):
            continue
        if any(x0 - 4 < x < x1 + 4 and z0 - 4 < z < z1 + 4 for x0, z0, x1, z1 in plan.fields) or z < 8 and abs(x) < 66:
            continue
        trees.append(put(f"tree-{len(trees)}", x, z, kinds[len(trees) % 6], turn=dice.choice((0, 90, 180, 270))))
        reach = dice.choice((8, 8.5, 9, 12)) * (1.8 if mini else 1)
        held += [(x, z, reach), (-x - 1, -z - 1, reach)]
        if len(trees) == 46:
            break
    waters = [{"kind": "fluid", "id": "harbour", "shape": "basin", "level": sea, "fluid": "water", "outline": {"type": "rectangle", "min_x": -n(62), "max_x": n(62), "min_z": 0, "max_z": n(27)}}]
    watch = {**put("watch", 137, 0, "balloon-watch", height={"at": n(66)}, mirrors=False)}
    close = [prop["id"] for prop in (*built[1:], *afloat, *cars, *goods, *street, *field, *trees)] + ["balloon"]
    return [*out, *trees, *waters, watch], close


def inside(ring, x, z, margin):
    """Whether a place lies inside the coast by a margin."""
    hit = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            hit = not hit
    return hit and all(math.dist((x, z), at) > margin for at in ring)


# ---------------------------------------------------------------- the documents

def build(here, scale):
    """Write the layout, intent and refinement of the map at a scale into a folder of specs."""
    slug, plan = os.path.basename(here), Plan(scale)
    mini, n = plan.mini, plan.n
    shapes, slip = ground_shapes(plan), slip_layers(plan)
    layout = {"pieces": pieces_of(slip), "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": shapes, "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": [shape["id"] for shape in shapes]}]}}, *slip]}
    props, close = props_of(plan)
    sx, sz = n(SPAWN[0]), n(SPAWN[1])
    a, b, r = (9, 6, 11) if not mini else (5, 3, 6)
    hull = n(QUAY) + (5 if not mini else 3)
    monument = lambda at, height: {"owner": "red", "style": "pillar-3", "materials": "obsidian", "anchor": {"x": n(at[0]), "z": n(at[1])}, "height": height}
    intent = {
        "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 12 if mini else 28,
        "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": sx + .5, "y": n(26) + 1, "z": sz + .5}, "yaw": 180, "protection": [{"points": [[sx - r, sz - b - 3], [sx + r + 1, sz - b - 3], [sx + r + 1, sz + b + 3], [sx - r, sz + b + 3]]}],
                    "house": {"wings": [{"corners": [[sx - a, sz - b], [sx + a, sz + b]]}], "style": None}, "doors": [{"edge": "north"}]}],
        "destroyables": [{**monument(SLIP, {"at": hull}), "name": "West Monument"}, {**monument(PARK, {"over": 2 if mini else 3}), "name": "East Monument"}],
        "build": {"maxHeight": 30 if mini else 46, "areas": []},
        "observer": {"point": {"x": n(137), "y": n(66), "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": n(137), "y": n(66) + 1, "z": -2}, "facing": "south"}, {"point": {"x": n(137), "y": n(66) + 1, "z": 2}, "facing": "north"}]},
        "gamemodes": ["dtm"],
    }
    refinement = {
        "themes": themes(plan), "mapTheme": "coast", "biome": {"kind": "solid", "id": 1}, "modifiers": [], "paint": paint_rules(plan),
        "dressing": {"recipes": {prop["recipe"]: plan.kit[prop["recipe"]] for prop in props if prop.get("recipe") in plan.kit}, "pieces": made.kinds(props, plan.kit), "placement": [{"id": kind, "for": close, "masks": []} for kind in ("piece back from house", "piece off object", "piece back from road")]},
        "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-28",
    }
    for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
        with open(os.path.join(here, f"{slug}.{name}.json"), "w") as out:
            json.dump(document, out, indent=1)
            out.write("\n")
