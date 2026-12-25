"""What stands in Hollowlight, as recipes: rows of `[x, y, z, id, data]` with y 0 on the ground, the front at low z."""
import math

IRON, LAMP = (42, 0), (169, 0)
GREEN, CREAM, SLATE, RUST = (159, 13), (159, 0), (159, 9), (159, 14)
CRATE, CRATE_DARK = (5, 1), (5, 5)
SMOOTH, FENCE = (43, 8), (85, 0)
CAP, GILLS, STEM = 14, 0, 15
BROWN, RED = 99, 100


def recipe(label, **parts):
    return {"kind": "recipe", "label": label,
            "parts": [{"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(blocks.items())]}
                      for name, blocks in parts.items()]}


def fill(x0, y0, z0, x1, y1, z1, block):
    """A solid block of `block`, both corners included."""
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


def flat_mushroom(kind, stem, radius, lean=0):
    """A tall mushroom with a broad cap that droops at its rim, gills under it."""
    trunk = {(round(lean * y / stem), y, 0): (kind, STEM) for y in range(stem)}
    trunk.update({(round(lean * y / stem), y, 1): (kind, STEM) for y in range(stem)})
    trunk.update({(round(lean * y / stem) + 1, y, z): (kind, STEM) for y in range(stem) for z in (0, 1)})
    crown = {}
    for x in range(-radius, radius + 2):
        for z in range(-radius, radius + 2):
            away = math.hypot(x - .5, z - .5)
            if away <= radius + .3:
                crown[x + lean, stem, z] = (kind, GILLS if away < radius - 1 else CAP)
                if away > radius - .9:
                    crown[x + lean, stem - 1, z] = (kind, CAP)
                if away <= radius - 1:
                    crown[x + lean, stem + 1, z] = (kind, CAP)
                if away <= radius - 3:
                    crown[x + lean, stem + 2, z] = (kind, CAP)
    return recipe("tree", trunk=trunk, crown={at: b for at, b in crown.items() if at not in trunk})


def bell_mushroom(kind, stem, radius):
    """A mushroom whose cap hangs down like a bell."""
    trunk = {(0, y, 0): (kind, STEM) for y in range(stem + radius)}
    crown = {}
    for y in range(radius + 2):
        reach = radius * math.sqrt(max(0, 1 - (y / (radius + 1.5)) ** 2)) + .3
        for x in range(-radius, radius + 1):
            for z in range(-radius, radius + 1):
                away = math.hypot(x, z)
                if away <= reach and (away > reach - 1.45 or y >= radius):
                    crown[x, stem + y, z] = (kind, CAP)
    crown = {at: b for at, b in crown.items() if at not in trunk}
    return recipe("tree", trunk=trunk, crown=crown)


def spike(radius, tall, seed):
    """A stalagmite: a tapering stone, its foot three courses in the ground."""
    blocks = {}
    for y in range(-3, tall):
        reach = radius * (1 - max(0, y) / tall) ** .8 + .25
        for x in range(-3, 4):
            for z in range(-3, 4):
                if math.hypot(x + .3 * math.sin(seed), z + .3 * math.cos(seed)) <= reach:
                    blocks[x, y, z] = (1, 5) if (x * 7 + y * 3 + z * 5 + seed) % 5 < 2 else (1, 0)
    return recipe("boulder", rock=blocks)


def crates(plan):
    """Crates two blocks on a side; `plan` lists `(x, y, z, dark)` in crates."""
    blocks = {}
    for x, y, z, dark in plan:
        blocks.update(fill(2 * x, 2 * y, 2 * z, 2 * x + 1, 2 * y + 1, 2 * z + 1, CRATE_DARK if dark else CRATE))
    return recipe("object", body=blocks)


def generator():
    """A turbine on a bed, 9 long, 5 deep and 5 high: a player stands on its bed and shoots past the drum."""
    blocks = fill(0, 0, 0, 8, 0, 4, SMOOTH)
    for x in range(1, 8):
        for y in range(1, 5):
            for z in range(5):
                if math.hypot(y - 2.5, z - 2) <= 1.95:
                    blocks[x, y, z] = GREEN if x in (1, 7) else (IRON if x in (2, 4, 6) else SLATE)
    blocks[4, 4, 2] = LAMP
    blocks.update({(8, 2, 2): IRON, (0, 2, 2): IRON})
    return recipe("object", body=blocks)


def tank():
    """A standing boiler, 5 across and 9 high, with a pipe up to the roof."""
    blocks = {}
    for y in range(9):
        for x in range(-2, 3):
            for z in range(-2, 3):
                if math.hypot(x, z) <= (2.3 if 0 < y < 8 else 1.6):
                    blocks[x, y, z] = RUST if y in (2, 6) else (SLATE if y in (0, 8) else IRON)
    blocks.update(fill(0, 9, 0, 0, 13, 0, SLATE))
    return recipe("object", body=blocks)


def console():
    """A control desk, 5 wide, its screens behind it."""
    blocks = {**fill(0, 0, 0, 4, 0, 0, SMOOTH), **fill(0, 0, 1, 4, 2, 1, SLATE)}
    blocks.update({(1, 2, 1): LAMP, (3, 2, 1): LAMP, (2, 1, 1): IRON})
    return recipe("object", body=blocks)


def bunks():
    """Two beds over each other, 4 long."""
    blocks = {(x, y, z): (5, 1) for x in (0, 4) for y in range(4) for z in (0, 1)}
    blocks.update({**fill(1, 0, 0, 3, 0, 1, (35, 13)), **fill(1, 2, 0, 3, 2, 1, (35, 13))})
    blocks.update({(1, y, z): (35, 0) for y in (0, 2) for z in (0, 1)})
    return recipe("object", body=blocks)


def crane():
    """A dock crane whose jib reaches out over the rift: 4 square at the foot, 11 high, 13 long."""
    blocks = {**fill(-1, 0, -1, 2, 0, 2, SMOOTH), **fill(0, 1, 0, 1, 8, 1, RUST), **fill(-1, 9, -1, 2, 10, 3, GREEN),
              **fill(0, 11, -9, 1, 11, 3, RUST), **fill(0, 6, -9, 0, 10, -9, FENCE), **fill(0, 5, -9, 0, 5, -9, IRON)}
    blocks[0, 9, -1] = blocks[1, 9, -1] = (20, 0)
    return recipe("object", body=blocks)


def cart():
    """An ore cart left on the dock, 3 long."""
    blocks = {**fill(0, 0, 0, 2, 0, 1, SLATE), **fill(0, 1, 0, 2, 1, 1, IRON)}
    blocks.update({(0, 2, 0): (16, 0), (1, 2, 0): (15, 0), (1, 2, 1): (16, 0), (2, 2, 1): (1, 0)})
    return recipe("object", body=blocks)


STYLES = {
    "mushroom-tall": flat_mushroom(BROWN, 11, 5, 1), "mushroom-broad": flat_mushroom(BROWN, 8, 4),
    "mushroom-red": bell_mushroom(RED, 5, 3), "mushroom-small": bell_mushroom(RED, 3, 2),
    "spike-large": spike(2.6, 9, 1), "spike": spike(1.9, 6, 2), "spike-small": spike(1.2, 4, 4),
    "crates-corner": crates([(0, 0, 0, 0), (1, 0, 0, 1), (0, 0, 1, 1), (0, 1, 0, 1)]),
    "crates-row": crates([(0, 0, 0, 1), (1, 0, 0, 0), (2, 0, 0, 0), (1, 1, 0, 1)]),
    "crate": crates([(0, 0, 0, 0)]),
    "generator": generator(), "tank": tank(), "console": console(), "bunks": bunks(),
    "crane": crane(), "cart": cart(),
}
