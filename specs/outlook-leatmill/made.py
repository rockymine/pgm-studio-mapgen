"""What Leatmill builds block by block: the island of those who watch."""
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


def islet():
    """The meadow of those who watch: a pool, an oak, two millstones and a bench."""
    ground, tops = isle(lambda x, y, z: ((172, 0), (159, 1), (159, 12), (172, 0))[int(2 + 1.99 * math.sin(x * .45 + y * .8) * math.cos(z * .5 + y * .3))], 12, .6,
                        lambda x, z: 1 if x > 8.5 + .8 * math.sin(z * .7) else 0)
    pool, tree, leaves, things = {}, {}, {}, {}
    for x in range(3, 10):
        for z in range(-9, -2):
            banked = all((x + a, z + b) in tops for a in (-1, 0, 1) for b in (-1, 0, 1))
            if banked and math.hypot((x - 6) / 2.9, (z + 5.5) / 2.4) <= 1:
                pool.update({(x, 0, z): (9, 0), (x, -1, z): (82, 0)})
    ground = {place: block for place, block in ground.items() if not (place[1] == 1 and (place[0], 0, place[2]) in pool)}
    things.update({(5, 1, -6): (111, 0), (7, 1, -5): (111, 0)})
    for y in range(1, 7):
        tree[10, y + 1, 4] = (17, 12)
    for x, y, z in ((9, 2, 4), (11, 2, 4), (10, 2, 5), (9, 6, 4), (8, 7, 4), (10, 6, 5), (10, 7, 6), (11, 7, 4)):
        tree[x, y, z] = (17, 12)
    for at, reach, high in (((10, 9, 4), 3.6, 2.8), ((7, 8, 4), 2.7, 2.1), ((10, 8, 7), 2.6, 2)):
        leaves.update(crown(at, reach, high, (18, 4)))
    for y in range(5):                                                                  # one stone stands, one lies
        for x in range(5):
            if math.hypot(x - 2, y - 2) < 2.4 and (x, y) != (2, 2):
                things[x + 1, y + 1, 7] = (1, 6) if math.hypot(x - 2, y - 2) > 1.5 else (1, 5)
    for x in range(-1, 2):
        for z in range(-1, 2):
            things[x + 1, 1, z - 7] = (44, 0) if (x, z) != (0, 0) else (17, 1)
    for z in (-1, 0, 1):
        things[6, 1, z] = (134, 0)                                                      # a bench that looks out
    things.update({(6, 1, -2): (17, 1), (6, 1, 2): (17, 1), (6, 2, 2): (50, 5)})
    for x, z, flower in ((-3, 6, 0), (-4, 5, 8), (2, 5, 3), (4, 6, 8), (-2, -6, 0), (4, 3, 8)):
        if tops.get((x, z)) == 0:
            things[x, 1, z] = (38, flower)
    return recipe("object", ground=ground, pool=pool, leaves=leaves, tree=tree, things=things)


ALL = {"islet": islet()}
