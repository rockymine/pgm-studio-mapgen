"""What Ravenkeld builds block by block: the island of those who watch."""
import math


class Recipe(dict):
    """A recipe of blocks, and the kind of the piece built from it."""

    def __init__(self, piece, parts):
        super().__init__(kind="blocks", parts=parts)
        self.piece = piece


def kinds(pieces, recipes):
    """Each piece built of blocks, given the kind of its recipe; a copied tree is a tree."""
    for piece in pieces:
        if piece["kind"] is None:
            piece["kind"] = getattr(recipes[piece["recipe"]], "piece", "tree")
    return pieces


def recipe(label, **parts):
    """A recipe whose later parts win a place an earlier one also states."""
    seen, rows = set(), []
    for name, blocks in reversed(list(parts.items())):
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items())]})
    return Recipe(label, [part for part in reversed(rows) if part["blocks"]])


def isle(skin, deep, seed, rise):
    """A floating rock under turf, 20 long and level for 5 blocks round 0, 0, the place of the pad. `skin` answers for a course, `rise` for how high the turf lies."""
    ground, tops = {}, {}
    for x in range(-9, 18):
        for z in range(-13, 14):
            turn = math.atan2(z, x - 3)
            edge = math.hypot(x - 3, z) / (10 + .9 * math.sin(3 * turn + seed) + .6 * math.sin(5 * turn + 2 * seed))
            if edge > 1:
                continue
            top = tops[x, z] = rise(x, z)
            low = min(-3, -round(deep * (1 - edge ** 1.7) * (.85 + .15 * math.sin(x * .7 + seed) * math.cos(z * .6))))
            for y in range(low, top + 1):
                ground[x, y, z] = (2, 0) if y == top else (3, 0) if y > top - 3 else skin(x, y, z)
    return ground, tops


def crown(at, reach, high, leaf):
    """A round head of leaves that never wither."""
    a, b, c = at
    return {(x, y, z): leaf for x in range(a - 5, a + 6) for y in range(b - 3, b + 5) for z in range(c - 5, c + 6)
            if ((x - a) / reach) ** 2 + ((y - b) / high) ** 2 + ((z - c) / reach) ** 2 <= 1 - .25 * ((x * 7 + y * 5 + z * 11) % 4 == 0)}


def raven():
    """A raven 11 long on its own feet, that looks toward -x. y 0 is the course its feet stand in."""
    black, sheen, beak = (35, 15), (159, 11), (159, 15)
    out = {}
    for x in range(-8, 9):
        for y in range(0, 12):
            for z in range(-4, 5):
                body = ((x + (y - 5) * .7) / 4.3) ** 2 + ((y - 5) / 2.9) ** 2 + (z / 2.7) ** 2
                if body <= 1:
                    out[x, y, z] = sheen if abs(z) >= 2 and (x + y) % 3 == 0 else black
                if math.dist((x, y, z), (-4, 9, 0)) <= 2.2:
                    out[x, y, z] = black
    for step in range(6):                                                               # the tail falls away behind
        for z in range(-1, 2):
            out[3 + step, 4 - step // 2, z] = out[3 + step, 3 - step // 2, z] = black
    out.update({(-6, 9, -1): (35, 0), (-6, 9, 1): (35, 0), (-7, 9, 0): beak, (-8, 9, 0): beak, (-9, 8, 0): beak, (-8, 8, 0): beak, (-7, 8, 0): beak, (-6, 8, 0): beak})
    for z in (-1, 1):
        out.update({(0, 2, z): beak, (0, 1, z): beak, (0, 0, z): beak, (-1, 0, z): beak, (1, 2, z): black})
    return out


def roost():
    """The crag of those who watch: a raven on a tooth of granite, a spruce, a cairn and a ring of old stones."""
    pale = {0: (159, 14), 1: (159, 0), 2: (172, 0)}

    def skin(x, y, z):
        return pale[(x * 3 + z * 5 + y) // 4 % 3] if y % 11 in (6, 7) else (1, 2) if math.sin(x * .8 + y) * math.cos(z * .7) > .45 else (1, 1)

    ground, tops = isle(skin, 16, 4.2, lambda x, z: 1 if x > 8.5 + .8 * math.sin(z * .8) else 0)
    tooth, bird, tree, leaves, stones = {}, {}, {}, {}, {}
    for y in range(0, 8):
        for x in range(4, 18):
            for z in range(-11, 1):
                if math.hypot(x - 10.6 + .15 * y, z + 5) <= 4 - .27 * y + .3 * math.sin(3 * math.atan2(z + 5, x - 10.6)):
                    tooth[x, y, z] = skin(x, y, z)
    for (x, y, z), block in raven().items():
        bird[x + 10, y + 8, z - 5] = block
    for y in range(1, 11):
        tree[8, y, 7] = (17, 13)
    for y, reach in ((3, 2.9), (4, 2.3), (5, 1.5), (6, 2.4), (7, 1.7), (8, 1), (9, 1.6), (10, 1), (11, 1)):
        for x in range(-3, 4):
            for z in range(-3, 4):
                if math.hypot(x, z) <= reach:
                    leaves[8 + x, y, 7 + z] = (18, 5)
    leaves[8, 12, 7] = (18, 5)
    for x, z, high in ((-4, -5, 2), (-1, -7, 3), (3, -7, 2), (4, 5, 2), (1, 7, 3), (-3, 6, 2)):
        for y in range(1, high + 1):
            stones[x, y, z] = (1, 5) if (x + y) % 2 else (48, 0)
    stones.update({(3, 3, -7): (50, 5), (4, 3, 5): (50, 5)})
    return recipe("object", ground=ground, tooth=tooth, bird=bird, leaves=leaves, tree=tree, stones=stones)


ALL = {"roost": roost()}
