"""Steepleaf's own block recipes: the bamboo, the moon bridge, the lookout pagoda and the gorge gate."""
import random

WHITE, TILE = (159, 0), (159, 9)
DARK, POST = (5, 5), (162, 1)
VERMILION, RAIL = (5, 4), (192, 0)
DECK, HALF = (5, 1), (126, 1)


class Blocks:
    """Blocks by place, the later statement of one place winning."""

    def __init__(self):
        self.at = {}

    def put(self, x, y, z, block):
        self.at[x, y, z] = block

    def box(self, x0, y0, z0, x1, y1, z1, block):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.put(x, y, z, block)

    def ring(self, half, y0, y1, block):
        for x in range(-half, half + 1):
            for z in range(-half, half + 1):
                if max(abs(x), abs(z)) == half:
                    self.box(x, y0, z, x, y1, z, block)

    def clear(self, x0, y0, z0, x1, y1, z1):
        for place in [p for p in self.at if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1]:
            del self.at[place]

    def rows(self):
        return [[*place, *block] for place, block in sorted(self.at.items(), key=lambda row: (row[0][1], row[0]))]


def recipe(label, **parts):
    """The parts in their order; a place two parts state belongs to the first."""
    taken = set()
    for part in parts.values():
        part.at = {place: block for place, block in part.at.items() if place not in taken}
        taken |= part.at.keys()
    return {"kind": "recipe", "label": label,
            "parts": [{"name": name, "blocks": part.rows()} for name, part in parts.items()]}


def bamboo(seed):
    """A clump of canes, thin birch fence below and leaves that take the biome's green above."""
    draw = random.Random(seed)
    foot, trunk, crown = Blocks(), Blocks(), Blocks()
    canes = [(0, 0)] + draw.sample([(-2, 0), (2, 1), (0, 2), (1, -2), (-1, -2), (-2, 2)], 4)
    for index, (x, z) in enumerate(canes):
        height = draw.randint(8, 11) + (index == 0)
        foot.put(x, 0, z, (189, 0))
        trunk.box(x, 1, z, x, height, z, (189, 0))
        crown.put(x, height + 1, z, (18, 7))
        for y in range(6, height + 1):
            for dx, dz in draw.sample([(1, 0), (-1, 0), (0, 1), (0, -1)], 2 if y < height else 4):
                if (x + dx, z + dz) not in canes:
                    crown.put(x + dx, y, z + dz, (18, 7))
    for x in range(-2, 3):
        for z in range(-2, 3):
            if (x, z) not in canes and abs(x) + abs(z) < 4:
                crown.put(x, 7, z, (18, 7))
    return recipe("tree", foot=foot, trunk=trunk, crown=crown)


def bridge():
    """An arch 25 long and 5 wide: half steps up to a crown two and a half blocks over the banks, vermilion rails.

    The road meets the ends of the deck, and the footings the bridge stands on lie three blocks further in.
    """
    deck, rails, footings = Blocks(), Blocks(), Blocks()
    for z in range(-12, 13):
        climb = max(1, min(5, (11 - abs(z)) // 2))
        whole, half = divmod(climb, 2)
        for x in range(-1, 2):
            for y in range(max(0, whole - 1), whole):
                deck.put(x, y, z, DECK)
            if half:
                deck.put(x, whole, z, HALF)
        for x in (-2, 2):
            for y in range(max(0, whole - 1), whole + half):
                rails.put(x, y, z, VERMILION)
            rails.put(x, whole + half, z, POST if abs(z) in (3, 12) else RAIL)
    for z in (-9, 9):
        footings.box(-2, -1, z, 2, -1, z, DARK)
    return recipe("object", door=deck, rails=rails, footings=footings)


def pagoda():
    """Three storeys under dark tiles, climbed by a ladder inside, with a gallery opening on every side."""
    floor, footing, walls, roofs, ladder = Blocks(), Blocks(), Blocks(), Blocks(), Blocks()
    floor.box(-4, 0, -4, 4, 0, 4, (24, 2))
    floor.box(-6, 0, -1, -5, 0, 1, (24, 2))
    footing.box(-3, -1, -3, 3, -1, 3, (24, 2))
    base = 1
    for half, tall in ((4, 4), (3, 3), (2, 3)):
        top = base + tall - 1
        walls.ring(half, base, top, WHITE)
        for x in (-half, half):
            for z in (-half, half):
                walls.box(x, base, z, x, top, z, POST)
        walls.ring(half, top, top, DARK)
        sill = base if half == 4 else base + 1
        for side in (-half, half):
            walls.clear(-1, sill, side, 1, top - 1, side)
            walls.clear(side, sill, -1, side, top - 1, 1)
        roofs.box(-half - 2, top + 1, -half - 2, half + 2, top + 1, half + 2, TILE)
        roofs.box(-half + 1, top + 1, -half + 1, half - 1, top + 1, half - 1, DECK)
        for x in (-half - 2, half + 2):
            for z in (-half - 2, half + 2):
                roofs.put(x, top + 2, z, VERMILION)
        base = top + 2
    roofs.box(-1, base, -1, 1, base, 1, TILE)
    roofs.box(0, base + 1, 0, 0, base + 1, 0, TILE)
    roofs.box(0, base + 2, 0, 0, base + 3, 0, RAIL)
    return recipe("object", door=floor, footing=footing, walls=walls, roofs=roofs, ladder=climb(roofs, walls, ladder))


def climb(roofs, walls, ladder):
    """A ladder on a post beside the middle, up through both inner floors."""
    walls.box(0, 1, 0, 0, 8, 0, POST)
    walls.put(0, 9, 0, POST)
    for y in range(1, 10):
        roofs.at.pop((0, y, 1), None)
        ladder.put(0, y, 1, (65, 3))
    return ladder


def gate():
    """A gate of two posts 13 apart under a tiled ridge."""
    posts, beam, roof = Blocks(), Blocks(), Blocks()
    for x in (-6, 6):
        posts.box(x, 0, 0, x, 6, 0, POST)
        posts.put(x, 0, -1, VERMILION)
        posts.put(x, 0, 1, VERMILION)
    beam.box(-7, 7, 0, 7, 7, 0, VERMILION)
    beam.box(-5, 5, 0, 5, 5, 0, VERMILION)
    for x in (-3, 0, 3):
        beam.put(x, 6, 0, WHITE)
    roof.box(-8, 8, -1, 8, 8, 1, TILE)
    roof.box(-6, 9, 0, 6, 9, 0, TILE)
    for x in (-8, 8):
        roof.put(x, 9, 0, TILE)
    return recipe("object", posts=posts, beam=beam, roof=roof)


def hut():
    """The pickers' shelter: a floor of 3 by 5 under four posts and a tiled roof, open on every side."""
    floor, footing, posts, roof = Blocks(), Blocks(), Blocks(), Blocks()
    floor.box(-1, 0, -2, 2, 0, 2, (24, 2))
    footing.box(0, -1, -2, 0, -1, 2, (24, 2))
    for x in (-1, 1):
        for z in (-2, 2):
            posts.box(x, 1, z, x, 4, z, POST)
    roof.box(-2, 5, -3, 2, 5, 3, TILE)
    roof.box(-1, 6, -2, 1, 6, 2, TILE)
    roof.box(0, 7, -1, 0, 7, 1, TILE)
    return recipe("object", door=floor, footing=footing, posts=posts, roof=roof)


def racks():
    """A withering rack 7 long: two tiers of birch trays between posts, picked leaf spread on the upper one."""
    posts, trays, leaf = Blocks(), Blocks(), Blocks()
    for x in (-3, 0, 3):
        for z in (-1, 1):
            posts.box(x, 0, z, x, 2, z, (191, 0))
    trays.box(-3, 1, -1, 3, 1, 1, (126, 10))
    trays.box(-3, 3, -1, 3, 3, 1, (126, 2))
    leaf.box(-2, 2, 0, -1, 2, 0, (171, 13))
    leaf.box(1, 2, 0, 2, 2, 0, (171, 5))
    return recipe("object", posts=posts, trays=trays, leaf=leaf)
