#!/usr/bin/env python3
"""Clutch: capture the wool in a valley of giants, half turned about 0, 0.

Red holds the west. The islands and the zones between them follow a layout Michael drew: a wide home land in a bow, an island in front with a hole in it,
an island in the west and a narrow strip on the flank. A wool is an egg. One lies in the skull of a great hunter at the corner of the home land, the other
in a hatched shell on the west island, and both belong into the nests before the hut of the crew that takes them.
"""
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import made  # noqa: E402
from paint_rules import plant, theme_rules  # noqa: E402
from tree_families import family  # noqa: E402
from spec_helpers import both_teams, bands, between, cell, inside, kinds, line, piece, solid  # noqa: E402

LEVEL, HOME = 14, 15                                                                        # top courses: the islands, the ground round the hut and the skull
SKULL, SHELL, HUT, LONGNECK = (-58, -112), (-135, 27), (-128, -92), (-52, 21)
NESTS = ((-141, -81), (-115, -84))
CEILING = 40


# ---------------------------------------------------------------- the ground

BOW = [(-89, -105), (-100, -115), (-109, -126), (-122, -132), (-138, -131), (-150, -121), (-156, -107), (-155, -93), (-150, -80), (-148, -70), (-147, -59), (-144, -45), (-126, -43), (-112, -48), (-105, -64), (-96, -64), (-96, -78), (-75, -78), (-64, -69), (-64, -58), (-48, -55),
       (-32, -64), (-30, -80), (-36, -91), (-48, -96), (-48, -121), (-67, -121), (-67, -98), (-79, -97)]
FRONT = [(-80, -16), (-68, -21), (-64, -32), (-55, -36), (-43, -36), (-32, -32), (-22, -25), (-15, -4), (-21, 21), (-32, 32), (-54, 30), (-77, 31), (-88, 16)]
HOLE = [(-58, -14), (-66, -4), (-64, 7), (-53, 14), (-42, 12), (-38, -4), (-49, -15)]
WEST = [(-144, -25), (-147, -18), (-147, -9), (-144, 0), (-144, 37), (-125, 37), (-125, 16), (-106, 16), (-107, -5), (-111, -17), (-112, -24), (-122, -26), (-135, -28)]
STRIP = [(-8, -80), (-5, -74), (-7, -64), (-10, -56), (-8, -48), (-10, -39), (-7, -29), (3, -25), (12, -31), (8, -42), (9, -53), (6, -61), (7, -72), (6, -83), (-4, -84)]
STILL = {(-48, -96), (-48, -121), (-67, -121), (-67, -98), (-144, 0), (-144, 37), (-125, 37), (-125, 16)}   # the two rooms stand on square ends
ISLANDS = {"bow": BOW, "front": FRONT, "west": WEST, "strip": STRIP}
HILLS = [(-101, -109, 20, 11), (-140, -118, 20, 14), (-76, -91, 19, 10), (-131, -9, 18, 9), (-36, -78, 17, 7), (-26, -2, 17, 8)]              # x, z, top course, reach
LOOSE = {"threehorn": ((-48, -86, 90), (-138, -58, 180), (-30, -24, 90)), "runner": ((-114, 8, 90), (-116, -1, 180), (-81, 12, 90), (-66, -89, 270)), "vertebra": ((-36, -8, 0), (-26, 18, 90), (-138, -18, 90), (-56, -64, 0), (-4, -31, 90)),
         "log": ((-76, 4, 90), (-54, -22, 0), (-56, -73, 0), (-118, -20, 0), (-118, -52, 90), (-34, 27, 0)), "eggs": ((-136, -23, 0), (-85, -97, 0), (-44, -66, 0))}   # x, z, turn
LEVELLED = {"threehorn": 8, "runner": 4, "vertebra": 4, "log": 4, "eggs": 3}               # how far round each the ground lies level
FLAT = [(*HUT, 9, HOME), (*NESTS[0], 5, HOME), (*NESTS[1], 5, HOME), (-61, 16, 4, LEVEL), (-61, 26, 4, LEVEL), (-43, 16, 4, LEVEL), (-43, 26, 4, LEVEL), (0, -57, 1, LEVEL)]


def worn(ring, reach=1.0):
    """The drawn outline with a wandering edge between its corners, which stay where they are; a side between two still corners stays straight."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        steps = 1 if a in STILL and b in STILL else max(1, round(math.dist(a, b) / 4))
        for k in range(steps):
            x, z = a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps
            if k:
                x, z = x + reach * math.sin(z * .7 + x * .3), z + reach * math.sin(x * .6 - z * .2)
            out.append([round(x, 2), round(z, 2)])
    return out


def natural(x, z):
    top = LEVEL + .9 * math.sin(x / 11 + z / 17) + .8 * math.sin(z / 9 - x / 23)
    for hx, hz, high, reach in HILLS:
        far = math.dist((x, z), (hx, hz)) + 1.2 * math.sin(3 * math.atan2(z - hz, x - hx) + hx)
        if far < reach:
            top = max(top, between(far, [(1.5, high), (reach, LEVEL)]))
    return top


TALL = {"sequoia-a": (-117, -113), "sequoia-b": (-140, -113), "spruce-a": (-128, -127), "spruce-b": (-104, -99), "spruce-c": (-150, -97), "spruce-d": (-103, -117)}
BUSHES = ((-121, -106), (-136, -107), (-146, -106), (-151, -112), (-147, -118), (-122, -119), (-111, -108), (-110, -122), (-113, -116), (-134, -128), (-142, -92), (-145, -100), (-94, -96), (-106, -104))
ROCKS = ((-103, -89, 4), (-128, -108, 5), (-149, -87, 4), (-112, -101, 3), (-134, -121, 4), (-95, -104, 4), (-119, -124, 3))   # x, z, size
FLAT += [(x, z, 3, round(natural(x, z))) for x, z in TALL.values()]
FLAT += [(x, z, LEVELLED[name], round(natural(x, z))) for name, spots in LOOSE.items() for x, z, _ in spots]


def ground(x, z):
    top = natural(x, z)
    for fx, fz, r, level in FLAT:
        near = max(0, min(1, (r + 5 - math.dist((x, z), (fx, fz))) / 5))
        top = top * (1 - near) + level * near
    near = max(0, min(1, (z + 6) / 12, (-120 - x) / 5)) if x < -120 else 0                   # the ends of the two rooms lie level
    top = top * (1 - near) + LEVEL * near
    near = max(0, min(1, (-88 - z) / 8, (x + 74) / 6)) if x > -74 else 0
    top = top * (1 - near) + HOME * near
    near = max(0, min(1, (9 - abs(x)) / 1)) if -88 < z < -22 else 0                          # and so does the way under the ribs
    return top * (1 - near) + LEVEL * near


def on_land(x, z, ring_names=ISLANDS):
    return any(inside(x + .5, z + .5, ISLANDS[name]) for name in ring_names) and not inside(x + .5, z + .5, HOLE)


def mesh(ring):
    xs, zs = [x for x, _ in ring], [z for _, z in ring]
    return [[x, z, round(ground(x, z) + 1, 2)] for x in range(min(xs) - 3, max(xs) + 5, 3) for z in range(min(zs) - 3, max(zs) + 5, 3)]


land = [{"id": name, "type": "polygon", "operation": "add", "floor": 0, "theme": "valley", "points": mesh(ring), "vertices": worn(ring)} for name, ring in ISLANDS.items()]
land.insert(2, {"id": "hole", "type": "polygon", "operation": "subtract", "vertices": worn(HOLE)})
groups = [{"id": f"group-{shape['id']}", "name": shape["id"].title(), "mirrors": True, "shapeIds": [shape["id"]] + (["hole"] if shape["id"] == "front" else [])} for shape in land if shape["id"] != "hole"]
layout = {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": land, "groups": groups}}]}


# ---------------------------------------------------------------- paint

GRASS, DIRT, COARSE, PODZOL, STONE = solid(2), solid(3), solid(3, 1), solid(3, 2), solid(1)
UMBER, BROWN, PALE, CHALK, OCHRE = solid(159, 12), solid(172), solid(159, 8), solid(24, 2), solid(159, 4)
CLIFF = bands("height", (UMBER, 2), (PALE, 2), (BROWN, 2), (CHALK, 1), (UMBER, 2), (PALE, 1), (BROWN, 40), fold=1.5)
THEMES = {"valley": theme_rules(STONE, CLIFF, bands("depth", (GRASS, 1), (DIRT, 2)), 3)}
TOP = {"kind": "depth", "to": 1}
SOME = lambda seed, share, size=5: {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": 0, "to": share}
TRAIL = cell(7, 3, COARSE, COARSE, UMBER, solid(3))
WHOLE = {"type": "rectangle", "min_x": -160, "max_x": 14, "min_z": -136, "max_z": 40}


def laid(name, material, outline, *masks):
    return {"id": name, "material": material, "outline": outline, "masks": [TOP, *masks]}


WAYS = {"south": (2.8, (-128, -82), (-126, -68), (-124, -58), (-128, -46)), "west": (2.8, (-128, -26), (-120, -12), (-124, 6), (-134, 17)), "west-east": (2.4, (-122, -8), (-114, -2), (-108, 2)),
        "bow": (2.8, (-126, -74), (-112, -76), (-94, -79), (-78, -80), (-62, -86), (-57, -100)), "bow-low": (2.4, (-62, -86), (-52, -72), (-48, -58)), "bow-east": (2.4, (-58, -84), (-44, -80), (-32, -72)),
        "front-north": (2.8, (-48, -34), (-44, -26), (-34, -16), (-26, -12), (-18, -6)), "front-west": (2.8, (-46, -26), (-64, -20), (-74, -6), (-82, 2)), "front-south": (2.6, (-74, -4), (-72, 12), (-62, 21), (-44, 21), (-32, 14), (-20, 6)),
        "strip": (2.4, (1, -28), (0, -44), (-1, -60), (0, -78))}
paint = [
    laid("litter", PODZOL, WHOLE, SOME(5, .2, 7)), laid("bare", COARSE, WHOLE, SOME(9, .1)),
    *[laid(f"trail-{name}", TRAIL, line(way[0], *way[1:], rough={"cell": 6, "share": .3, "seed": n + 1})) for n, (name, way) in enumerate(WAYS.items())],
]


def trodden(x, z, clear):
    """Whether x, z lies within `clear` blocks of the edge of a trail."""
    for radius, *way in WAYS.values():
        for (ax, az), (bx, bz) in zip(way, way[1:]):
            t = max(0, min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
            if math.dist((x, z), (ax + t * (bx - ax), az + t * (bz - az))) < radius + clear:
                return True
    return False


def print_at(name, x, z, turn):
    """The print of a three-toed foot, seven blocks long, pointing `turn` degrees clockwise from north."""
    a = math.radians(turn)
    spot = lambda u, v: [round(x + .5 + u * math.cos(a) - v * math.sin(a), 2), round(z + .5 + u * math.sin(a) + v * math.cos(a), 2)]
    toe = [(-1.3, 2.6), (-1.6, .6), (-3.6, -2.2), (-2.7, -3), (-1.1, -1), (-.8, -4.4), (.8, -4.4), (1.1, -1), (2.7, -3), (3.6, -2.2), (1.6, .6), (1.3, 2.6)]
    return laid(name, UMBER, {"type": "polygon", "vertices": [spot(u, v) for u, v in toe]})


PRINTS = ((-77, 22, 60), (-73, -12, 200), (-56, -27, 80), (-36, -24, 115), (-28, 14, 60), (-134, -50, 190), (-126, -66, 185), (-86, -86, 85), (-50, -88, 100), (-140, -18, 170), (-116, 8, 100))
paint += [print_at(f"print-{n}", x, z, turn) for n, (x, z, turn) in enumerate(PRINTS)]


def under(name, material, x0, z0, x1, z1):
    """The floor of a room, laid below its roof alone, over the blocks x0 to x1 and z0 to z1 counted from its middle."""
    x, z = {"skull": SKULL, "shell": SHELL, "hut": HUT}[name.split("-")[0]]
    return laid(name, material, {"type": "rectangle", "min_x": x + x0, "max_x": x + x1 + 1, "min_z": z + z0, "max_z": z + z1 + 1}, {"kind": "blocks", "of": name.split("-")[0], "side": "above", "within": 16})


TIMBER, HEARTH, TONGUE = solid(5, 1), solid(159, 1), solid(159, 6)
paint += [under("skull-floor", UMBER, -9, -8, 9, 9), *[laid(name, material, {"type": "rectangle", "min_x": SKULL[0] - half, "max_x": SKULL[0] + half + 1, "min_z": SKULL[1] - 5, "max_z": SKULL[1] + 10}) for name, material, half in (("skull-tongue", TONGUE, 2), ("skull-line", solid(159, 14), 0))],
          laid("shell-floor", solid(170), {"type": "polygon", "vertices": [[round(SHELL[0] + .5 + 6.4 * math.cos(k * math.pi / 8), 2), round(SHELL[1] + .5 + 6.4 * math.sin(k * math.pi / 8), 2)] for k in range(16)]}),
          under("hut-floor", TIMBER, -8, -6, 8, 6), under("hut-edge", solid(5, 5), -4, -4, 4, 4), under("hut-rug", HEARTH, -3, -3, 3, 3), under("hut-inlay", UMBER, -2, -2, 2, 2)]


# ---------------------------------------------------------------- what stands on it

pieces = [
    piece("skull", *SKULL, turn=180, **{"for": "wool-red-white"}), piece("shell", *SHELL, **{"for": "wool-red-yellow"}), piece("hut", *HUT, turn=180, **{"for": "spawn-red"}),
    piece("longneck", *LONGNECK), piece("ribs", 0, -57, height={"at": LEVEL + 1}),
    *[piece(f"nest-{n}", x, z, "nest", height={"at": HOME + 1}) for n, (x, z) in enumerate(NESTS)],
    *[piece(f"{name}-{n}", x, z, name, turn=turn) for name, spots in LOOSE.items() for n, (x, z, turn) in enumerate(spots)],
    *[piece(f"torch-{n}", x, z, "torch") for n, (x, z) in enumerate(((-148, -76), (-106, -81), (-88, -83), (-69, -93), (-129, 6), (-141, 6), (-82, -14), (-24, 8)))],
    *[piece(f"tree-{name}", x, z, name, turn=n % 4 * 90) for n, (name, (x, z)) in enumerate(TALL.items())],
    *[piece(f"tree-bush-{n}", x, z, ("bush", "bush-low")[n % 2], turn=n % 4 * 90) for n, (x, z) in enumerate(BUSHES)],
    *[{"id": f"rock-{n}", "kind": "boulder", "recipe": f"rock-{size}", "x": x, "z": z, "turn": n % 4 * 90, "seed": n + 3} for n, (x, z, size) in enumerate(ROCKS)],
    piece("volcano", -76, 92, height={"at": 3}),
]


CROWN = {"scale-tree": 6, "scale-low": 5, "fern-tree": 5, "fern-low": 4, "horsetail": 3, "horsetail-low": 3, "sequoia-a": 13, "sequoia-b": 13, "bush": 3, "bush-low": 3, "spruce-a": 7, "spruce-b": 7, "spruce-c": 7, "spruce-d": 7}   # how far each kind reaches from its trunk


def grown(kind, count, clear, apart, seed, islands=("bow", "front", "west")):
    """Trees of `kind` strewn over the islands: off the trails, off every other piece, and `clear` blocks inside the coast."""
    dice, out = random.Random(seed), []
    reach = {"longneck": 0, "volcano": 0, "ribs": 0, "skull": 15, "shell": 15, "hut": 13, "nest": 9, "threehorn": 13, "runner": 9, "torch": 5, "log": 8, "eggs": 7, "vertebra": 8, "rock-3": 7, "rock-4": 8, "rock-5": 9}
    legs = [(LONGNECK[0] + x, LONGNECK[1] + z) for x in (-10, 10) for z in (-5, 5)]
    for _ in range(4000):
        if len(out) == count:
            break
        x, z = dice.randrange(-154, 0), dice.randrange(-130, 34)
        if not all(on_land(x + round(clear * math.cos(a)), z + round(clear * math.sin(a)), islands) for a in (k * math.pi / 4 for k in range(8))) or trodden(x, z, 2.5):
            continue
        if any(math.dist((x, z), spot[:2]) < 6 for spot in PRINTS) or (-141 < x < -115 and -104 < z < -76) or (-148 < x < -120 and z > 5) or (x > -74 and z < -92) or (-152 < x < -130 and -82 < z < -64) or math.dist((x, z), HILLS[2][:2]) < 5:
            continue
        if any(math.dist((x, z), leg) < 8 for leg in legs) or (-104 < x < -14 and z > 4 and kind != "fern-low") or (-84 < z < -62 and abs(x + 128) < 10):
            continue
        if any(math.dist((x, z), (entry["x"], entry["z"])) < (max(apart if entry["recipe"] == kind else 0, CROWN[kind] + CROWN[entry["recipe"]] + 1) if entry["id"].startswith("tree") else reach.get(entry["recipe"], 6)) for entry in pieces + out):
            continue
        out.append(piece(f"tree-{kind}-{len(out)}", x, z, kind, turn=len(out) % 4 * 90))
    return out


for sort in (("scale-tree", 9, 5, 13, 3), ("scale-low", 7, 5, 12, 8), ("fern-tree", 16, 4, 9, 5), ("horsetail", 10, 3, 7, 2), ("horsetail-low", 9, 3, 6, 6), ("fern-low", 12, 4, 8, 4)):
    pieces += grown(*sort)
pieces += [{"id": "stand-flyer", "kind": "object", "recipe": "flyer", "for": "observer"}, {"id": "marker", "kind": "object", "recipe": "egg-marker", "for": "goal marker", "paint": "colour"},
           {"id": "pad", "kind": "object", "recipe": "spawn-pad", "for": "spawn point", "paint": "colour"}]
styles = {**made.ALL, "sequoia-a": family("sequoia", 38, seed=2), "sequoia-b": family("sequoia", 44, seed=5), "spruce-a": family("spruce", 28, seed=1), "spruce-b": family("spruce", 24, seed=4), "spruce-c": family("spruce", 21, seed=6),
          "spruce-d": family("spruce", 26, seed=8), **{f"rock-{size}": {"kind": "boulder", "form": "round", "size": size, "width": .75, "height": .95, "rough": {"share": .2}, "rock": cell(12, 3, STONE, STONE, solid(1, 5), solid(48))} for size in (3, 4, 5)}}
placement = [{"id": rule, "for": ["volcano", "longneck", "ribs"], "masks": []} for rule in ("piece over ground", "piece held", "piece meets by face", "piece keeps clear")] + [
    {"id": "piece keeps clear", "for": ["nest-0", "nest-1"], "masks": []}, {"id": "observer floor level", "for": ["observer"]},
    *[{"id": rule, "for": [f"{name}-{n}" for name in ("threehorn", "runner") for n in range(len(LOOSE[name]))], "masks": []} for rule in ("piece held", "piece meets by face")]]


# ---------------------------------------------------------------- how it is played

def box(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


def room(colour, zone, corners, door, prize, spot, chests):
    return {"id": f"wool-red-{colour}", "owner": "red", "color": colour, "protection": [box(*zone)], "spawn": {"x": spot[0], "z": spot[1]},
            "house": {"wings": [{"corners": corners}], "style": None, "chests": chests}, "doors": [{"edge": door}], "monuments": [{"team": "blue", "x": -prize[0] - 1, "z": -prize[1] - 1, "height": {"at": HOME + 2}}]}


TEAMED = {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}
kx, kz = SKULL
ex, ez = SHELL
sx, sz = HUT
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
    "maxPlayers": 32,
    "spawns": [{"id": "spawn-red", "team": "red", "x": sx + .5, "z": sz + .5, "turn": 0, "protection": [box(sx - 9, sz - 7, sx + 10, sz + 10)], "house": {"wings": [{"corners": [[sx - 7, sz - 6], [sx + 7, sz + 7]]}], "style": None}, "doors": [{"edge": "south"}]}],
    "wools": both_teams([room("white", (-67, -121, -48, -98), [[kx - 9, kz - 9], [kx + 9, kz + 10]], "south", NESTS[0], (kx, kz - 1), [[5, 2], [13, 2]]),
              room("yellow", (-144, 15, -125, 37), [[ex - 9, ez - 9], [ex + 9, ez + 9]], "north", NESTS[1], (ex, ez), [[5, 12], [13, 12]])], ("lime", "magenta")),
    "chests": [],
    "build": {"maxHeight": CEILING, "areas": [box(-144, -48, -112, -24), box(-112, -16, -80, 16), box(-64, -64, -32, -32), box(-66, -16, -37, 15), box(-32, -80, -5, -64), box(-32, -32, 32, 32)]},
    "observer": {"x": 0, "z": 0, "height": {"at": 62}, "turn": 90, "head": made.CLAUDE, "signHolders": [{"x": -5, "z": -3, "turn": 90}, {"x": -5, "z": 3, "turn": 90}]},
    "gamemodes": ["ctw"], "meta": {"name": "Clutch"},
}
CLOTHED = ("skull", "shell", "hut", "longneck", "threehorn-0", "threehorn-1", "threehorn-2")
paint += [{"id": f"cloth-{name}", "material": TEAMED, "masks": [{"kind": "blocks", "of": name, "parts": ["cloth"]}]} for name in CLOTHED]
MEADOW = {"on": ("grass block", "podzol")}
paint += [plant("tall-ferns", solid(175, 3), WHOLE, SOME(45, .09, 3), **MEADOW), plant("tall-grass", solid(175, 2), WHOLE, SOME(51, .05, 3), **MEADOW)]
paint += [plant("ferns", solid(31, 2), WHOLE, SOME(21, .1, 2), on=("grass block", "podzol")), plant("grass", solid(31, 1), WHOLE, SOME(33, .12, 2), on=("grass block", "podzol"))]
refinement = {
    "themes": THEMES, "mapTheme": "valley", "biome": {"kind": "solid", "id": 21}, "paint": paint,
    "dressing": {"recipes": styles, "paints": {"colour": [{"id": "cloth in colour", "material": TEAMED, "masks": [{"kind": "blocks", "blocks": ["wool"]}]}]}, "pieces": kinds([{"kind": None, **entry} for entry in pieces], styles), "placement": placement},
    "roomStyles": {"spawn": None, "wool": None}, "authors": ["Opus 5.6"], "created": "2026-12-31",
}
for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
