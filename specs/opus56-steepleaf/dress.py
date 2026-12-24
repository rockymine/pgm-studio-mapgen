"""The terraform, the paint and the dressing of Steepleaf, laid onto the refinement."""
import json
import math

import objects

GARDEN, BENCH = 24, 28


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def bands(axis, *rows, ending="hold", **more):
    return {"kind": "banded", "axis": axis, **more,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}}


def cell(seed, size, *palette, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise,
            "palette": list(palette)}


CLAY, ORANGE, BROWN = solid(172), solid(159, 1), solid(159, 12)
RED, RED_SMOOTH = solid(179), solid(179, 2)
GRASS, DIRT, COARSE = solid(2), solid(3), solid(3, 1)

STRATA = bands("height", (CLAY, 3), (RED, 2), (ORANGE, 3), (CLAY, 2), (BROWN, 1), (RED, 3), (ORANGE, 2), ending="cycle",
               fold=2)
SOIL = cell(11, 2, DIRT, COARSE)
TURF = bands("depth", (GRASS, 1), (DIRT, 2))
MASONRY = cell(23, 2, RED_SMOOTH, RED_SMOOTH, RED, CLAY, rise=2)
RETAINED = bands("height", (STRATA, 22), (MASONRY, 1))
PALE = cell(31, 2, solid(24), solid(24, 2), solid(5, 2))
PATH = cell(41, 1, DIRT, COARSE, solid(5, 1))

THEMES = {
    "garden": {
        "surface": {"material": bands("slope", (TURF, 33), (SOIL, 9), (STRATA, 1)), "depth": 3},
        "rim": {"enabled": False}, "wall": STRATA, "fill": STRATA,
    },
    "terrace": {
        "surface": {"material": bands("slope", (TURF, 33), (SOIL, 9), (STRATA, 1)), "depth": 3},
        "rim": {"material": RED_SMOOTH, "depth": 1}, "wall": RETAINED, "fill": STRATA,
    },
    "upland": {
        "surface": {"material": bands("slope", (TURF, 33), (SOIL, 9), (STRATA, 1)), "depth": 3},
        "rim": {"enabled": False}, "wall": RETAINED, "fill": STRATA,
    },
    "court": {
        "surface": {"material": PALE, "depth": 1},
        "rim": {"enabled": False}, "wall": RETAINED, "fill": STRATA,
    },
}


def ellipse(x, z, rx, rz):
    return {"areas": [{"kind": "ellipse", "at": [x, z], "rx": rx, "rz": rz}]}


MODIFIERS = [
    {"id": "pagoda-hill", "op": "mound", "mask": ellipse(42, -29, 20, 17), "rise": 8, "power": 1, "soft": 0.4},
    {"id": "pagoda-seat", "op": "level", "mask": ellipse(41, -29, 7, 7), "top": 31, "inner": 1, "outer": 1.7},
    {"id": "west-crag", "op": "butte", "mask": ellipse(-29, -98, 9, 9), "top": 45, "cliff": 3, "talus": 4,
     "apron": 0.25, "jag": 0.15, "seed": 3},
    {"id": "east-crag", "op": "butte", "mask": ellipse(36, -91, 9, 10), "top": 40, "cliff": 3, "talus": 4,
     "apron": 0.25, "jag": 0.15, "seed": 8},
]


def road(name, points, radius=2.5, wander=0, pave=PATH):
    return {"kind": "stroke", "id": name, "points": [[x + 0.5, z + 0.5] for x, z in points], "radius": radius,
            "style": "solid", "claimsGround": True, "wander": wander, "pave": pave}


def recipe(name, style, x, z, turn=0, **more):
    return {"kind": "recipe", "id": name, "style": style, "x": x, "z": z, "turn": turn, **more}


def house(name, x0, z0, x1, z1, front):
    return {"kind": "house", "id": name, "style": "tea-house", "front": front,
            "wings": [{"corners": [[x0, z0], [x1, z1]]}]}


def pond():
    ring = [[round(-3 + 14 * math.cos(a) + 1.5 * math.cos(3 * a)), round(-33 + 7 * math.sin(a) + math.sin(2 * a))]
            for a in (math.tau * i / 14 for i in range(14))]
    return {"kind": "fluid", "id": "pond", "fluid": "water", "shape": "pool", "points": ring, "radius": 3, "depth": 3,
            "level": 22, "shore": 2, "shoreWander": True, "bank": cell(51, 2, solid(12), solid(12), solid(24))}


GROVES = [(-11, -108), (-3, -110), (5, -108), (13, -101), (20, -96), (34, -74), (38, -59), (35, -67), (27, -75),
          (13, -93), (42, -46), (35, -44)]


def dress(refinement, tree):
    shell = json.loads(json.dumps(refinement.pop("shell")))
    styles = {"tea-house": {"kind": "house", "shell": shell}, "willow-a": tree("willow-3"), "willow-b": tree("willow-1"),
              "bamboo-a": objects.bamboo(1), "bamboo-b": objects.bamboo(2), "bamboo-c": objects.bamboo(3),
              "moon-bridge": objects.bridge(), "pagoda": objects.pagoda(), "gate": objects.gate(), "hut": objects.hut(), "racks": objects.racks()}
    props = [
        pond(),
        recipe("bridge", "moon-bridge", -3, -33, height={"at": GARDEN}),
        recipe("lookout", "pagoda", 41, -29),
        recipe("gorge-gate", "gate", -3, -17),
        house("weighing-house", -31, -31, -23, -24, "east"),
        house("roasting-house", 11, -88, 22, -80, "south"),
        road("spawn-way", [(-4, -87), (-4, -76)]),
        road("main-way", [(-4, -76), (-4, -56)]),
        road("bridge-way", [(-4, -56), (-3, -45)]),
        road("gate-way", [(-3, -20), (-3, -11)]),
        road("ramp-way", [(-4, -76), (-20, -77), (-31, -76), (-33, -72), (-33, -59), (-29, -53)]),
        road("street", [(-4, -76), (10, -75), (18, -73), (22, -69)]),
        road("court-way", [(-4, -56), (-14, -53)]),
        road("west-way", [(-22, -45), (-20, -28), (-21, -18), (-22, -11)], 2.5, 2),
        road("stair-way", [(22, -53), (22, -32)]),
        road("east-way", [(22, -32), (18, -20), (17, -11)], 2.5, 2),
        road("lookout-way", [(22, -32), (28, -29), (34, -29)], 1.5),
        road("pickers-way", [(-22, -44), (-46, -44)], 1.5),
        *[road(name, [(x, z), end], pave=PALE) for name, (x, z), end in (
            ("withering-west", (-22, -53), (-29, -53)), ("withering-east", (-22, -53), (-14, -53)),
            ("withering-south", (-22, -53), (-22, -45)), ("firing-north", (22, -61), (22, -69)),
            ("firing-south", (22, -61), (22, -53)))],
        recipe("pickers-hut", "hut", -49, -44),
        recipe("weighing-racks", "racks", -29, -19),
        recipe("roasting-racks", "racks", 26, -83, turn=90),
        recipe("nursery-racks", "racks", -20, -86, turn=90),
        recipe("pond-willow", "willow-a", 13, -30),
        recipe("bank-willow", "willow-b", -12, -43),
        *[recipe(f"bamboo-{i + 1}", f"bamboo-{'abc'[i % 3]}", x, z, 90 * (i // 3 % 4))
          for i, (x, z) in enumerate(GROVES)],
        {"kind": "flora", "id": "cover", "points": [[-54, -9], [50, -9], [50, -114], [-54, -114]],
         "spec": {"coverage": 0.13, "scale": 9, "octaves": 2, "fernShare": 0.45, "flowerShare": 0.06, "flowerScale": 12,
                  "tallShare": 0.04, "lilyShare": 0.2}},
    ]
    refinement.update(themes=THEMES, mapTheme="garden", modifiers=MODIFIERS, biome={"kind": "solid", "id": 4},
                      roomStyles={"spawn": shell, "wool": None}, dressing={"styles": styles, "props": props})
