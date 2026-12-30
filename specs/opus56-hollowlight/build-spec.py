"""Hollowlight: a destroy board inside a mountain, whose roof fell in over the rift between two bunkers.

Run it, then `tools/drive.py specs/opus56-hollowlight "Hollowlight"`. It writes the layout, the intent and the
refinement beside itself. Red's half (z over 0) is drawn; the half turn makes Blue's.
Reads the copied trees and one shipped house style from the studio being driven.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLUG = HERE.name
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "tools" / "write"))
import rock  # noqa: E402
import showcase  # noqa: E402
from objects import STYLES  # noqa: E402

# Heights are thicknesses over y 0, so a player stands on the course of the same number.
LEVEL = 13          # every built floor
SUMP = 5            # the undercroft
TOP = 39            # the mountain, before its hills
FRONT = 17          # where a team's ground ends at the rift
GARDEN_ROOF = TOP - 1    # the hanging rock under it makes the ceiling


# ── materials ────────────────────────────────────────────────────────────────────────────────────────────
def block(number, data=0):
    return {"kind": "solid", "id": number, "data": data}


def cells(palette, seed, size=3, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": palette, "rise": rise}


def field(stops, seed, scale=6, rise=2):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": stops, "rise": rise}


def bands(axis, rows, ending="hold", **rest):
    return {"kind": "banded", "axis": axis, **rest,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": ending}}


def turf(top, under=block(3)):
    return bands("depth", [(top, 1), (under, 2)])


STONE, ANDESITE, COBBLE, MOSSY = block(1), block(1, 5), block(4), block(48)
GRASS, DIRT, COARSE, PODZOL, MYCELIUM = block(2), block(3), block(3, 1), block(3, 2), block(110)
CREAM, GREEN, SLATE = block(159, 0), block(159, 13), block(159, 9)
ROCK = field([STONE, ANDESITE, STONE, ANDESITE, COBBLE], 11, 5)
DAMP = field([STONE, MOSSY, ANDESITE, STONE], 12, 4)
SEAM = field([block(159, 8), block(172), block(159, 8), STONE], 13, 5)
LIMESTONE = bands("height", [(ROCK, 11), (DAMP, 5), (SEAM, 2), (ROCK, 5), (SEAM, 1), (ROCK, 3), (SEAM, 2), (ROCK, 40)], fold=2.5)
CONCRETE = cells([block(98), block(1, 6), ANDESITE, block(43)], 23)
TEAM = {"kind": "teamTint", "blockId": 159, "neutral": SLATE}
PAINTED = bands("height", [(STONE, LEVEL), (GREEN, 3), (TEAM, 1), (CREAM, 40)])


def theme(surface, wall, fill, depth=1):
    return {"surface": {"material": surface, "depth": depth}, "wall": wall, "fill": fill, "rim": {"enabled": False}}


themes = {
    "mountain": theme(bands("slope", [(turf(GRASS), 34), (turf(COARSE), 12), (LIMESTONE, 60)]), LIMESTONE, LIMESTONE, 3),
    "garden": theme(bands("slope", [(turf(field([GRASS, GRASS, GRASS, PODZOL, GRASS, COARSE], 5, 7, 0)), 38),
                                    (field([MOSSY, STONE, ANDESITE], 9, 4), 14), (LIMESTONE, 50)]), LIMESTONE, LIMESTONE, 3),
    "grotto": theme(bands("slope", [(turf(field([MYCELIUM, PODZOL, MYCELIUM, COARSE], 7, 5, 0)), 40), (LIMESTONE, 60)]),
                    LIMESTONE, LIMESTONE, 3),
    "bunker": theme(CONCRETE, LIMESTONE, STONE),
    "lining": theme(CREAM, PAINTED, PAINTED),
}
themes["lintel"] = {**themes["mountain"], "wall": PAINTED, "fill": PAINTED}


def tipped(tip, upto):
    """The mountain's paint with `tip` below a course: a lamp in a ceiling, a glowing stone, a hanging root."""
    name = f"{'-'.join(str(tip[key]) for key in ('id', 'data'))}-to-{upto}"
    rows = bands("height", [(tip, upto), (ROCK, 60)])
    themes[name] = {**themes["mountain"], "wall": rows, "fill": rows}
    return name


SEA_LANTERN, GLOWSTONE, LEAVES = block(169), block(89), block(18, 4)

layers = {"cave": [], "decks": [], "mountain": []}


# ── shapes ───────────────────────────────────────────────────────────────────────────────────────────────
def shape(layer, name, kind, floor, top, paint, **rest):
    row = {"id": name, "type": kind, "operation": "add", "floor": floor, "height": top - floor, "theme": paint, **rest}
    layers[layer].append(row)
    return row


def rectangle(layer, name, area, floor, top, paint, **rest):
    x0, z0, x1, z1 = area
    return shape(layer, name, "rectangle", floor, top, paint, min_x=x0, min_z=z0, max_x=x1, max_z=z1, **rest)


def polygon(layer, name, ring, floor, top, paint, **rest):
    return shape(layer, name, "polygon", floor, top, paint, vertices=[[x, z] for x, z in ring], **rest)


def corners(area):
    x0, z0, x1, z1 = area
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def patches(layer, name, columns, floor, top, paint, **rest):
    """The polygons that cover a set of columns, numbered where it takes more than one."""
    rings = rock.outlines(columns)
    for number, ring in enumerate(rings):
        polygon(layer, name if len(rings) == 1 else f"{name}-{number}", ring, floor, top, paint, **rest)


HELD = {"relief_scope": "hold"}
hollowed = set()     # the columns the mountain only roofs


def grown(area, by):
    x0, z0, x1, z1 = area
    return x0 - by, z0 - by, x1 + by, z1 + by


def room(name, area, roof, level=LEVEL, walls="nsew"):
    """A built room: its floor, a painted wall one block thick on the sides named, and a flat roof."""
    outer = grown(area, 1)
    x0, z0, x1, z1 = area
    hollowed.update(rock.box(*outer))
    rectangle("mountain", f"{name}-roof", outer, roof, TOP, "mountain")
    rectangle("cave", f"{name}-floor", area, 0, level, "bunker", **HELD)
    for side, strip in (("n", (x0 - 1, z0 - 1, x1 + 1, z0)), ("s", (x0 - 1, z1, x1 + 1, z1 + 1)),
                        ("w", (x0 - 1, z0, x0, z1)), ("e", (x1, z0, x1 + 1, z1))):
        if side in walls:
            rectangle("cave", f"{name}-wall-{side}", strip, 0, roof, "lining", **HELD)


def panels(name, roof, *areas):
    """Lamps one course under a flat roof."""
    for number, area in enumerate(areas):
        rectangle("mountain", f"{name}-lamp-{number}", area, roof - 1, TOP, tipped(SEA_LANTERN, roof))


def door(name, area, head=19, level=LEVEL):
    """A way through a wall: the wall cut down to the floor, and rock from `head` up."""
    rectangle("cave", f"{name}-door", area, 0, level, "bunker", height_mode="level", skirt=0, keepClear=True)
    rectangle("mountain", f"{name}-lintel", area, head, TOP, "lintel")
    hollowed.update(rock.box(*area))


# ── the mountain ─────────────────────────────────────────────────────────────────────────────────────────
def side(turn):
    """How far the mountain reaches at an angle, the same on both ends of the rift."""
    x, z = math.cos(turn), math.sin(turn)
    plain = (abs(x / 55) ** 6 + abs(z / 105) ** 6) ** (-1 / 6)
    return plain * (1 + .035 * noise_round(turn) * math.sin(turn))


def noise_round(turn):
    return rock.noise(math.cos(turn) * 60, math.sin(turn) * 60, 14, 3) * 1.4


inside = {(x, z) for x in range(-60, 60) for z in range(0, 112)
          if math.hypot(x + .5, z + .5) < side(math.atan2(z + .5, x + .5))}


def coast(x):
    return FRONT + 1.8 * rock.noise(x, 0, 7, 21)


# Two caverns and the ways between them.
garden = {c for c in rock.rough_disc(-16, 38, 29, 22, .13, 31) if c[1] < 61} | rock.box(-40, FRONT - 4, 14, 32)
dock = rock.box(14, FRONT - 4, 45, 32)
grotto = rock.rough_disc(-32, 79, 15, 14, .15, 41)
passages = rock.passage([(-31, 56), (-33, 68)], 9, 1, 51) | rock.passage([(-20, 84), (-13, 84)], 7, .5, 52) \
    | rock.passage([(3, 45.5), (16, 45.5)], 10, .5, 53)
spawn_hall, machine_hall = (-12, 74, 12, 97), (16, 33, 44, 60)
hall_outer = rock.box(*grown(spawn_hall, 1)) | rock.box(*grown(machine_hall, 1))
deep = rock.depths(inside | {(x, -1 - z) for x, z in inside})
within = {c for c in inside if deep[c] > 5}          # the mountain keeps a shell round its caves
hollow = rock.pieces((garden | dock | grotto | passages) & within - hall_outer)[0]

halls = {"garden-roof": {c for c in hollow if c[1] < 61}, "grotto-roof": {c for c in hollow if c[1] >= 61}}
rift = {(x, z) for x, z in inside if z < FRONT}
light = {(x, z) for x, z in rift | hollow
         if math.hypot((x + .5) / 23, (z + .5) / 19) < 1 + .16 * rock.noise(abs(x + .5), z, 8, 71)}
patches("mountain", "garden-roof", (halls["garden-roof"] | rift) - light, GARDEN_ROOF, TOP, "mountain")
patches("mountain", "grotto-roof", halls["grotto-roof"], GARDEN_ROOF, TOP, "mountain")
# The rock that closes the rift at both ends hangs clear of the void under it.
for name, far in (("east", {c for c in rift if c[0] >= 45 - 2 * rock.noise(c[1], 0, 5, 61)}),
                  ("west", {c for c in rift if c[0] < -44 + 2 * rock.noise(c[1], 9, 5, 62)})):
    patches("mountain", f"{name}-curtain", far, 10, TOP, "mountain")

# ── the ground of the caves ──────────────────────────────────────────────────────────────────────────────
ground = {c for c in hollow if c[1] >= coast(c[0])} - dock
edge = rock.depths(hollow | {(x, z) for x in range(-60, 60) for z in range(FRONT - 12, FRONT + 3)
                             if (x, FRONT + 2) in hollow or (x, FRONT + 1) in hollow} | dock | rock.box(-13, 80, -10, 88) | rock.box(15, 41, 18, 50)
                   | rock.box(-9, 56, -3, 66))


PADS = [((-8, 25, 7, 41), 12), ((-38, 24, -29, 36), 12),      # level ground under the houses
        ((6, 42, 15, 49), 13)]                                   # and before the reactor hall's gate


def standing(x, z):
    """How high a player stands on the cave floor: broad terraces that rise from the rift to the back."""
    if z >= 61:
        height = LEVEL - 2 + rock.noise(x, z, 9, 81)
        height += (LEVEL - height) * max(0, min(1, (x + 24) / 9))               # up to the spawn hall's door
        height += (LEVEL + 1 - height) * max(0, min(1, (70 - z) / 9))           # up to the garden
        steep = .7
    else:
        height = LEVEL - 2 + 4 * max(0, min(1, (z - 20 + 5 * rock.noise(x, z, 15, 84)) / 30)) + rock.noise(x, z, 12, 82)
        height += (LEVEL - height) * max(0, 1 - max(0, abs(x + 6) - 4) / 8) * max(0, min(1, (z - 44) / 10))
        height += (LEVEL - height) * max(0, min(1, (x - 3) / 9))                # level with the dock and the gate
        height += (LEVEL + 2 - height) * max(0, 1 - max(0, math.dist((x, z), (-22, 51)) - 5) / 7)      # the knoll
        steep = 1
    for (x0, z0, x1, z1), level in PADS:
        away = math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))
        height += (level - height) * max(0, min(1, (6 - away) / 4))
    bank = 0 if x >= 6 and 42 <= z < 49 else max(0, 6 - edge.get((x, z), 6))
    height += steep * bank ** 1.35 * (1 + .4 * rock.noise(x, z, 6, 83)) * .8
    if x < -24 and z < 58:                                                      # the ledge up the west wall
        climb = LEVEL - 1 + 9 * max(0, min(1, (z - 19) / 30))
        near = edge.get((x, z), 12)
        if near <= 6:
            height = max(climb if near >= 2 else climb + 3, height if near < 2 else 0)
    return height


# Shoulders: near a wall the ceiling comes down in steps, so a cavern closes like a vault.
wall_side = rock.depths(hollow | rift | hall_outer | dock, 9)
for name, reach, low in (("foot", 1.2, 19), ("middle", 2.5, 23), ("top", 4.2, 27)):
    patches("mountain", f"shoulder-{name}", {(x, z) for x, z in hollow - light if z >= FRONT and standing(x, z) + 5 <= low
            and wall_side[x, z] + 1.7 * rock.noise(x, z, 5, 91) <= reach}, low, TOP, "mountain")


def hang(name, x, z, low, radius, glows=False, steps=3):
    """A stalactite: discs one inside another, the narrowest reaching down to `low`."""
    for step in range(steps):
        shape("mountain", f"{name}-{step}", "circle", low + 4 * step, TOP, tipped(GLOWSTONE, low + 2) if glows and not step else "mountain",
              center_x=x, center_z=z, radius=radius * (step + 1) / steps)


for number, (x, z, low, radius) in enumerate([(-10, 41, 22, 2.6), (-14, 44, 26, 2), (-6, 45, 27, 1.8), (-31, 38, 23, 2.4), (-34, 42, 26, 1.8),
                                              (-26, 30, 26, 2.2), (3, 36, 24, 2.4), (6, 40, 27, 1.7), (-19, 56, 25, 2), (-1, 52, 25, 2.2),
                                              (22, 24, 25, 2), (34, 21, 24, 2.4), (-36, 82, 22, 2), (-24, 73, 21, 1.8), (-41, 74, 23, 1.6),
                                              (-29, 86, 23, 1.6)]):
    hang(f"icicle-{number}", x, z, low, radius, glows=number % 3 == 0)

# Roots of the wood above hang down round the light.
lip = sorted((c for c in hollow | rift if c not in light and any((c[0] + i, c[1] + k) in light for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)))
              and (c[1] or c[0] > 0)), key=lambda c: math.atan2(c[1], c[0]))
for number, (x, z) in enumerate(lip[2::5]):
    low = 22 + round(5 * abs(rock.noise(x * 3, z * 3, 5, 92)) + number % 3 * 2)
    rectangle("mountain", f"root-{number}", (x, z, x + 1, z + 1), low, TOP, tipped(LEAVES, 36))


# The floors of both caverns.
def mesh(name, columns, paint):
    ring, = rock.outlines(columns)
    points = {(x, z) for x, z in columns if x % 2 == 0 and z % 2 == 0} | {(x, z) for x, z in columns if edge.get((x, z), 9) <= 2
                 or not {(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)} <= columns}
    polygon("cave", name, ring, 0, LEVEL, paint, relief_scope="hold",
            points=[[x + .5, z + .5, round(standing(x, z), 2)] for x, z in sorted(points)])


mesh("garden", {c for c in ground if c[1] < 61}, "garden")
mesh("grotto", {c for c in ground if c[1] >= 61}, "grotto")
shape("cave", "isle", "circle", 0, LEVEL + 1, "garden", center_x=0, center_z=0, radius=7.4, **HELD)

# ── what was built ───────────────────────────────────────────────────────────────────────────────────────
WAY = (36, 42)      # the undercroft, west and east
rectangle("cave", "dock-west", (14, FRONT, WAY[0], 32), 0, LEVEL, "bunker", **HELD)
rectangle("cave", "dock-east", (WAY[1], FRONT, 45, 32), 0, LEVEL, "bunker", **HELD)
room("spawn-hall", spawn_hall, 27)
room("west-corridor", (-9, 57, -3, 72), 19, walls="ew")
room("east-corridor", (4, 68, 10, 72), 19, walls="ew")
room("back-corridor", (4, 62, 24, 68), 19, walls="nsew")
room("store-corridor", (14, 84, 28, 90), 19, walls="ns")
room("barracks", (30, 63, 46, 92), 23, walls="sew")
door("west-exit", (-9, 72, -3, 74))
door("east-exit", (4, 72, 10, 74))
door("corner", (4, 68, 10, 69))
door("side-exit", (12, 84, 14, 90))
door("store", (28, 84, 30, 90))
door("grotto-exit", (-13, 81, -12, 87))

# The machine hall and the barracks stand over the undercroft, so floor and walls leave that strip to the deck.
x0, z0, x1, z1 = machine_hall
hollowed |= rock.box(*grown(machine_hall, 1)) | rock.box(WAY[0], z1 + 1, WAY[1], z1 + 2)
rectangle("mountain", "machine-roof", grown(machine_hall, 1), 28, TOP, "mountain")
rectangle("mountain", "machine-sill", (WAY[0], z1 + 1, WAY[1], z1 + 2), 28, TOP, "mountain")
for name, west, east in (("west", x0, WAY[0]), ("east", WAY[1], x1)):
    outer = (west - (name == "west"), east + (name == "east"))
    rectangle("cave", f"machine-floor-{name}", (west, z0, east, z1), 0, LEVEL, "bunker", **HELD)
    rectangle("cave", f"machine-wall-n-{name}", (outer[0], z0 - 1, outer[1], z0), 0, 28, "lining", **HELD)
    rectangle("cave", f"machine-wall-s-{name}", (outer[0], z1, outer[1], z1 + 1), 0, 28, "lining", **HELD)
rectangle("cave", "machine-wall-w", (x0 - 1, z0, x0, z1), 0, 28, "lining", **HELD)
rectangle("cave", "machine-wall-e", (x1, z0, x1 + 1, z1), 0, 28, "lining", **HELD)
rectangle("cave", "barracks-wall-n-west", (29, 62, WAY[0], 63), 0, 23, "lining", **HELD)
rectangle("cave", "barracks-wall-n-east", (WAY[1], 62, 47, 63), 0, 23, "lining", **HELD)
rectangle("decks", "machine-wall-n-deck", (WAY[0], z0 - 1, WAY[1], z0), LEVEL - 3, 28, "lining", **HELD)
rectangle("decks", "machine-wall-s-deck", (WAY[0], z1, WAY[1], z1 + 2), LEVEL - 3, 28, "lining", **HELD)
rectangle("decks", "barracks-wall-n-deck", (WAY[0], 62, WAY[1], 63), LEVEL - 3, 23, "lining", **HELD)
rectangle("cave", "undercroft", (WAY[0], FRONT, WAY[1], 63), 0, SUMP, "bunker", **HELD)
rectangle("decks", "undercroft-deck", (WAY[0], FRONT, WAY[1], 63), LEVEL - 3, LEVEL, "bunker", **HELD)
themes["deck-lamp"] = {**themes["bunker"], "wall": SEA_LANTERN, "fill": SEA_LANTERN}
for z in (24, 38, 52):
    rectangle("decks", f"undercroft-lamp-{z}", (WAY[0] + 2, z, WAY[1] - 2, z + 2), LEVEL - 3, LEVEL, "deck-lamp", **HELD)
door("dock-gate", (19, 32, 28, 33), 20)
door("garden-gate", (15, 41, 16, 50), 20)
door("back", (17, 60, 23, 62))
door("barracks-north", (30, 60, 35, 63))
x_west, x_east = WAY
polygon("cave", "undercroft-stair", [(x_west, 63), (x_east, 63), (x_east, 79), (x_west, 79)], 0, LEVEL, "bunker",
        anchor_heights=[SUMP, SUMP, LEVEL, LEVEL], height_mode="level", skirt=0, keepClear=True)

patches("mountain", "rock", {c for c in inside if c[1] >= FRONT} - hollow - hollowed, 0, TOP, "mountain")

# Lamps in the flat roofs, and what stands in the spawn hall, where no prop may.
panels("spawn-hall", 27, (-8, 78, -2, 80), (2, 78, 8, 80), (-8, 90, -2, 92), (2, 90, 8, 92))
panels("machine-hall", 28, (18, 38, 24, 40), (18, 54, 24, 56), (36, 42, 42, 44))
panels("barracks", 23, (36, 67, 40, 69), (36, 75, 40, 77), (36, 86, 40, 88))
panels("corridors", 19, (-7, 64, -5, 66), (6, 64, 8, 66), (15, 64, 17, 66), (18, 86, 20, 88), (25, 86, 27, 88))
for name, area, tall, paint in (("lockers-west", (-9, 96, -2, 97), 3, block(42)), ("lockers-east", (2, 96, 9, 97), 3, block(42)),
                                ("bench-west", (-12, 90, -11, 95), 1, block(5, 1)), ("bench-east", (11, 91, 12, 95), 1, block(5, 1)),
                                ("stack-west", (-12, 74, -10, 76), 3, block(5, 5)), ("stack-east", (10, 74, 12, 77), 2, block(5, 1))):
    row = rectangle("cave", name, area, 0, LEVEL + tall, None, material=paint, **HELD)
    del row["theme"]

MODIFIERS = [
    {"id": "dome", "op": "mound", "rise": 11, "power": 1.3, "mask": {"areas": [{"kind": "ellipse", "at": [-14, 36], "rx": 36, "rz": 30}]}},
    {"id": "back-hill", "op": "mound", "rise": 6, "power": 1.6, "mask": {"areas": [{"kind": "ellipse", "at": [32, 74], "rx": 19, "rz": 28}]}},
    {"id": "weather", "op": "noise", "seed": 7, "sizes": [{"cell": 14, "octaves": 2, "rise": 3}], "mask": {"areas": [{"kind": "board"}]}},
]


def layer(name, title, **rest):
    shapes = layers[name]
    return {"id": name, "name": title, "base_y": 0, **rest,
            "layout": {"shapes": shapes, "groups": [{"id": f"{name}-all", "name": title, "mirrors": True,
                                                    "shapeIds": [row["id"] for row in shapes]}]}}


layout = {"layers": [layer("cave", "Cave floor"), layer("decks", "Decks"),
                     layer("mountain", "Mountain", underside={"edge": 8, "taper": 0, "rough": 3, "seed": 4})]}

intent = {
    "meta": {"name": "Hollowlight", "created": "2026-12-25", "authors": ["Opus 5.6"]},
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "blue", "name": "Blue", "color": "blue"}, {"id": "red", "name": "Red", "color": "red"}],
    "maxPlayers": 20,
    "spawns": [{"team": "red", "point": {"x": 0, "y": LEVEL, "z": 86}, "yaw": 180, "layer": "cave",
                "protection": [{"points": corners((-10, 75, 10, 96))}],
                "doors": [{"edge": "north"}, {"edge": "west"}, {"edge": "east"}]}],
    "destroyables": [{"id": "bloom", "owner": "red", "name": "Monument", "style": "cube-3", "materials": "emerald block",
                      "float": 4, "anchor": {"x": -22, "z": 51}, "layer": "cave"}],
    "cores": [{"id": "reactor", "owner": "red", "lava": 3, "lavaHeight": 3, "float": 6, "leak": 5,
               "anchor": {"x": 27, "z": 49}, "layer": "cave"}],
    "build": {"maxHeight": 35, "areas": [{"id": "rift", "points": corners((-43, -FRONT - 2, 45, FRONT + 2))}]},
    "observer": {"point": {"x": 0, "y": 66, "z": 0}, "yaw": 180},
}
# ── what grows and what stands ───────────────────────────────────────────────────────────────────────────
trees = showcase.trees()
styles = {**STYLES, **{key: trees[name]["style"] for key, name in
                       (("old-oak", "large-oak-2"), ("oak-a", "dense-oak-4"), ("oak-b", "dense-oak-3"), ("oak-c", "oak-3"))}}


def hut(roof_stair=109):
    """The field station's house: painted clay under a low roof of stone brick, in the bunkers' colours."""
    wall = {"stack": {"bands": [{"material": GREEN, "thickness": 2}, {"material": CREAM, "thickness": 5}], "ending": "hold"}, "extent": 7}
    return {
        "foundation": {"plate": {"stack": {"bands": [{"material": block(43), "thickness": 1}], "ending": "hold"}, "extent": 1},
                       "surface": {"field": CONCRETE, "border": None, "borderWidth": 1, "inlay": None, "inlayInset": 2}, "footing": None},
        "roof": {"form": "flat", "pitch": 1, "slab": -1, "slabData": 0, "stair": roof_stair, "wear": 0, "overhang": 1, "ridgeCap": False,
                 "hole": False, "body": block(98), "verge": block(98), "gable": CREAM,
                 "gableWindows": {"form": "none", "block": 102, "hostBlock": -1, "hostData": 0, "data": 0, "sill": 2, "width": 2, "height": 2, "spacing": 3}},
        "wall": wall, "post": SLATE, "head": None,
        "windows": {"form": "pane", "block": 101, "hostBlock": -1, "hostData": 0, "data": 0, "sill": 2, "width": 2, "height": 1, "spacing": 3},
        "storeys": [], "porch": None, "front": None, "beams": {"block": -1, "data": 0, "reach": 1, "any": False},
        "doorway": {"door": "air", "head": {"form": "none", "block": 109, "fill": "upperSlab", "fillBlock": 44, "fillData": 5}, "width": None, "height": 3}}


styles["hut"] = {"kind": "house", "shell": hut()}
props = []


def put(style, x, z, turn=0, **rest):
    props.append({"kind": "recipe", "id": f"{style}-{len(props)}", "layer": "cave", "style": style, "x": x, "z": z, "turn": turn, **rest})


def house(name, front, *wings):
    props.append({"kind": "house", "id": name, "layer": "cave", "style": "hut", "front": front,
                  "wings": [{"corners": [[x0, z0], [x1, z1]]} for x0, z0, x1, z1 in wings]})


house("laboratory", "south", (-6, 27, 5, 33), (-1, 34, 5, 39))
house("pump-house", "east", (-36, 26, -31, 34))

props.append({"kind": "fluid", "id": "garden-pool", "layer": "cave", "shape": "pool", "radius": 3, "depth": 3, "shore": 1.5,
              "points": [[-19, 33], [-13, 31], [-10, 35], [-11, 41], [-16, 43], [-21, 39]]})
props.append({"kind": "fluid", "id": "grotto-pool", "layer": "cave", "shape": "pool", "radius": 2, "depth": 2, "shore": 1,
              "points": [[-42, 80], [-37, 78], [-34, 82], [-36, 87], [-41, 87]]})

put("old-oak", 0, 0, mirrors=False)
for style, x, z, turn in (("oak-a", -24, 24, 0), ("oak-b", -10, 23, 90), ("oak-c", 8, 21, 180)):
    put(style, x, z, turn)
for style, x, z, turn in (("mushroom-tall", -29, 78, 0), ("mushroom-broad", -38, 73, 90), ("mushroom-tall", -35, 90, 180),
                          ("mushroom-red", -30, 69, 0), ("mushroom-red", -43, 83, 90), ("mushroom-small", -33, 74, 0),
                          ("mushroom-small", -26, 88, 90)):
    put(style, x, z, turn)
for style, x, z in (("spike-large", -13, 39), ("spike", -34, 39), ("spike-small", -27, 34), ("spike-small", -40, 77), ("spike", -26, 71)):
    put(style, x, z)
# The dock, the machine hall, the barracks and the spawn hall.
put("crane", 31, 21)
put("cart", 20, 19, 0)
put("crates-row", 22, 26, 0)
put("crates-corner", 39, 27, 90, layer="decks")
put("crate", 37, 28)
put("generator", 17, 34)
put("tank", 38, 36, layer="decks")
put("tank", 38, 57, layer="decks")
put("console", 43, 50, 90)
put("crates-corner", 30, 34)
for x, z, turn in ((44, 66, 90), (44, 72, 90), (44, 78, 90), (31, 70, 90), (31, 76, 90)):
    put("bunks", x, z, turn)
put("crates-row", 38, 84)
everywhere = {"kind": "flora", "layer": "cave", "seed": 5}
props.append({**everywhere, "id": "garden-cover", "points": corners((-48, 14, 16, 61)),
              "spec": {"coverage": .4, "scale": 9, "octaves": 2, "fernShare": .45, "flowerShare": .12, "flowerScale": 7, "tallShare": .08, "lilyShare": .35}})
props.append({**everywhere, "id": "grotto-cover", "points": corners((-50, 61, -13, 95)),
              "spec": {"coverage": .5, "scale": 6, "octaves": 2, "fernShare": .8, "flowerShare": 0, "flowerScale": 7, "tallShare": 0, "mushroomShare": .3, "lilyShare": .3}})

refinement = {"dressing": {"styles": styles, "props": props}, "roomStyles": {"spawn": None, "wool": None}, "biome": {"kind": "solid", "id": 29},
              "themes": themes, "mapTheme": "mountain", "modifiers": MODIFIERS, "created": "2026-12-25", "authors": ["Opus 5.6"]}

for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    (HERE / f"{SLUG}.{name}.json").write_text(json.dumps(document, indent=1) + "\n")
print({name: len(rows) for name, rows in layers.items()}, "shapes")
