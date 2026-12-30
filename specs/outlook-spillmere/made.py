"""What Spillmere builds block by block: a cottage and a mill, a bridge, and what lives and grows round a pond.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks of white wool in a part named `cloth` are painted
in the team's colour by a rule of the spec."""
import math

from tree_families import family

PLASTER, COBBLE, MOSSY, BRICK, WALL = (155, 0), (4, 0), (48, 0), (98, 0), (139, 0)
FENCE_DARK = (191, 0)
UP, LYING_X, LYING_Z, BARK, OAK = (162, 1), (162, 5), (162, 9), (17, 12), (5, 0)
FENCE, CLOTH, LEAF, TORCH, WHITE = (85, 0), (35, 0), (18, 4), 50, (35, 0)
TILE, BROOK, WOOD = 108, 109, 53                                                            # brick, stone brick and oak stairs
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down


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


def fill(x0, x1, y0, y1, z0, z1, block):
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


# ---------------------------------------------------------------- houses

def uneven(x, z, share=0):
    """A smooth noise over a roof, true in patches of a few blocks."""
    return math.sin(1.9 * x + .8 * z + 1) + math.sin(1.1 * x - 2.3 * z) > share


def sill(w=6):
    """A beam of dark oak on the ground, 2w + 1 long, along the front of a house."""
    return recipe("object", beam={(x, 0, 0): LYING_X for x in range(-w, w + 1)})


def hanging_monument():
    """Two blocks of obsidian held between two blocks of dark oak, each ringed by slabs that lean toward the obsidian, over a hanging post."""
    sides = ((1, 0), (-1, 0), (0, 1), (0, -1))
    return recipe("object", post={(0, 0, 0): (190, 0), (0, 1, 0): WALL}, body={(0, 3, 0): (49, 0), (0, 4, 0): (49, 0)}, holder={(0, 2, 0): (5, 5), (0, 5, 0): (5, 5)},
                  slabs={(x, 2, z): (126, 13) for x, z in sides} | {(x, 5, z): (126, 5) for x, z in sides})


def spawn_pad():
    """Three by three in the floor: a beacon to wake on, and wool in the team's colour round it."""
    return recipe("object", beacon={(0, 0, 0): (138, 0)}, wool={(x, 0, z): (35, 0) for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z})


def smoke_over(x, y, z):
    """Smoke that leaves a chimney at a place, widens as it climbs and drifts toward -x and -z."""
    web, pale, grey = (30, 0), (35, 0), (35, 8)
    cells = {(x, y + k, z): web for k in range(2)}
    for dx, dy, dz, wide in ((0, 2, 0, .8), (-1, 3, 0, 1.1), (-2, 5, -1, 1.5), (-4, 6, -2, 1.9)):
        for a in range(-2, 3):
            for b in range(-2, 3):
                for c in range(-2, 3):
                    far = math.dist((a, 1.3 * b, c), (0, 0, 0))
                    at = (x + dx + a, y + dy + b, z + dz + c)
                    if far <= wide and at[1] > y + 1:
                        cells[at] = web if far > wide - .5 and (at[0] + at[1] + at[2]) % 2 else grey if b < 0 else pale
    return cells


def cottage(w=5, d=4, gate=False):
    """A cottage 2w + 1 by 2d + 1 under a steep roof of brick: white walls in dark timber, a porch, boxes of flowers and a round window.

    `gate` leaves the front open three wide for a spawn."""
    wall, post, glass, roof, tiles, inside, porch, cloth, chimney, bloom = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(4):
                    wall[x, y, z] = COBBLE if y == 0 else PLASTER
                post[x, 4, z] = LYING_X if abs(z) == d else LYING_Z
    for x in (-w, w):
        for z in (-d, d):
            post |= {(x, y, z): UP for y in range(5)}
        for z in range(-d, d + 1):                                                          # the gable
            for y in range(5, 5 + d - abs(z)):
                wall[x, y, z] = PLASTER
        for y in range(5, 5 + d):
            post[x, y, 0] = UP
        glass |= {(x, y, z): (102, 0) for y in (2, 3) for z in (-2, 2)} | {(x, 6, z): (102, 0) for z in (-1, 1)}
    for x in range(-w - 1, w + 2):
        for z in range(-d - 1, d + 2):
            y = 4 + d + 1 - abs(z)
            edge = abs(x) == w + 1
            if z:
                if edge:
                    roof[x, y, z] = (164, SOUTH if z < 0 else NORTH)
                else:                                                                       # here and there a whole block in place of the stair
                    tiles[x, y, z] = (45, 0) if uneven(x, z) else (TILE, SOUTH if z < 0 else NORTH)
                if edge:
                    roof[x, y - 1, z] = (164, (NORTH if z < 0 else SOUTH) + 4)
            else:
                (roof if edge else tiles)[x, y, z] = (5, 5) if edge else (45, 0)
                if edge:
                    roof[x, y + 1, z] = (126, 5)
                elif math.sin(2.3 * x + d) + math.sin(1.3 * x + 2) > -.5:                   # the cap is missing in places
                    tiles[x, y + 1, z] = (44, 4)
    openings = (-1, 0, 1) if gate else (0,)
    for x in openings:
        for y in range(3 if gate else 2):
            wall.pop((x, y, -d), None)
    side = 2 if gate else 1
    post |= {(x, y, -d): UP for x in (-side, side) for y in range(4)}
    for x in (-w + 2, w - 2):
        glass |= {(x, y, -d): (102, 0) for y in (2, 3)} | {(x, y, d): (102, 0) for y in (2, 3)}
        porch[x, 1, -d - 1] = (164, SOUTH + 4)
        bloom[x, 2, -d - 1] = (38, 7 if x < 0 else 5)
    if gate:
        cloth |= {(x, 3, -d - 1): CLOTH for x in (-1, 0, 1)}
        porch |= {(x, 3, -d - 1): (164, EAST if x < 0 else WEST) for x in (-2, 2)}
    else:
        porch |= {(x, 3, -d - 1): (TILE, SOUTH) for x in (-1, 0, 1)} | {(x, 0, -d - 1): (44, 3) for x in (0,)}
    for y in range(12):
        chimney[w - 1, y, d - 1] = COBBLE
    chimney[w - 1, 12, d - 1] = WALL
    smoke = smoke_over(w - 1, 13, d - 1)
    inside |= {(x, 0, z): (171, 12) for x in range(-w + 2, w - 1) for z in range(-1, 2)} if not gate else {}
    inside |= {(-w + 1, 0, d - 1): (47, 0), (-w + 1, 1, d - 1): (47, 0), (-w + 1, 0, d - 2): (58, 0), (w - 1, 0, 0): (WOOD, EAST), (w - 1, 0, d - 2): (61, 4), (w - 2, 0, d - 1): (118, 3),
               (-1, 3, d - 1): (TORCH, 4), (1, 3, d - 1): (TORCH, 4)}
    return recipe("house", wall=wall, glass=glass, roof=roof, tiles=tiles, post=post, porch=porch, bloom=bloom, inside=inside, cloth=cloth, chimney=chimney, smoke=smoke)


# ---------------------------------------------------------------- the bridge

def bridge(half=17):
    """Half an arch of stone brick, six wide, from its crown at x 0 to the bank; the other half is its turned copy. y 0 is the bank's top course."""
    stone, deck, rail, light = {}, {}, {}, {}
    top = lambda x: math.floor(2 * (1 + 2.6 * math.cos(math.pi * min(x, half) / (2 * half)) ** 2)) / 2
    for x in range(half + 1):
        high = top(x)
        full = math.floor(high)
        low = round(1.4 - 9 * (x / half) ** 2.4)
        for z in range(-4, 4):
            edge = z in (-4, 3)
            for y in range(min(low, full - 1), full):
                stone[x, y, z] = (98, 1) if (x * 5 + y * 3 + z) % 9 == 0 else BRICK
            if high > full and not edge:
                deck[x, full, z] = (44, 5)
            if edge:
                rail[x, full, z] = BRICK
                rail[x, full + 1, z] = BRICK if x % 6 == 0 else (44, 5)
                if x % 6 == 0:
                    rail[x, full + 2, z] = WALL
                    light[x, full + 3, z] = (TORCH, 5)
    return recipe("bridge", stone=stone, deck=deck, rail=rail, light=light)


# ---------------------------------------------------------------- what lives here

def swan():
    """A swan at rest on the water; it looks toward -z."""
    body = {(x, 0, z): WHITE for x in (-1, 0, 1) for z in range(-1, 3)} | {(0, 0, -2): WHITE, (0, 0, 3): WHITE, (0, 1, 3): (44, 7)}
    body |= {(x, 1, z): WHITE for x in (-1, 1) for z in (0, 1)} | {(0, 1, z): (44, 7) for z in (0, 1, 2)} | {(x, 1, 2): (156, NORTH) for x in (-1, 1)}
    neck = {(0, y, -2): WHITE for y in (1, 2, 3)} | {(0, 4, -2): (44, 7)}
    face = {(0, 3, -3): (126, 1), (1, 3, -2): (77, 1), (-1, 3, -2): (77, 2)}
    return recipe("object", body=body, neck=neck, face=face)


LEAF_AT, FROG_AT = -7.5, -12.5                                                                # how far behind the pad the leaf's middle and the frog's lie


def ball(at, middle, reach):
    """Below 1 inside an ellipsoid."""
    return sum(((a - m) / r) ** 2 for a, m, r in zip(at, middle, reach))


def limb(at, one, two, r):
    """Below 1 inside a round limb between two places."""
    run = [b - a for a, b in zip(one, two)]
    along = max(0, min(1, sum((p - a) * d for p, a, d in zip(at, one, run)) / sum(d * d for d in run)))
    return math.dist(at, [a + d * along for a, d in zip(one, run)]) / r


def frog(u, y, v):
    """The block of a sitting tree frog at a place, or nothing: `u` to its right, `v` ahead of it, y 0 its lowest course."""
    skin, dark, pale, foot, gold, black = (35, 5), (35, 13), (24, 2), (159, 1), (35, 4), (173, 0)
    side, at = abs(u), (abs(u), y, v)
    if ball(at, (3.1, 9, 2.6), (1.75, 1.75, 1.75)) <= 1:                                      # the eyes, that bulge over the head
        return black if v > 3.6 and 2.2 < side < 4 and 7.9 < y < 9.2 else gold if v > 2.2 and y < 10 else skin
    if side > 2 and (ball(at, (4.4, 0, 6), (1.9, .8, 1.7)) <= 1 or ball(at, (6.4, 0, .6), (1.6, .8, 2.7)) <= 1):
        return foot
    head = ball(at, (0, 6, 2.8), (4.9, 2.9, 3.9)) <= 1
    if head:
        if 4.6 <= y < 5.6 and v > 1.2:                                                       # the mouth runs round the front of the head
            return dark
        return pale if y < 4.6 and v > 1 else skin
    if limb(at, (3.5, 4, 2.6), (4.3, 0, 5.2), 1.15) <= 1 or ball(at, (4.9, 1.6, -3), (2.2, 2.9, 3.4)) <= 1:
        return skin
    if ball((side, y - .32 * v, v), (0, 3, -1.2), (4.5, 3.4, 5.8)) <= 1:
        if v > 1.4 and side < 3:
            return pale
        return dark if 2.2 < side < 3.4 and y > 3.6 and v < 0 else skin                      # a band down each side of the back
    return None


def lotus(u, y, v):
    """The block of an open water lily three courses high."""
    far, petal = math.hypot(u, v), math.cos(4 * math.atan2(v, u))
    if y == 0:
        return (35, 6) if far < 2.6 else None
    if far < .8:
        return (35, 4) if y == 1 else None
    if y == 1:
        return (35, 0) if far < 1.7 else (35, 6) if far < 3.3 and petal > .1 else None
    return (171, 6) if y == 2 and 2.6 < far < 3.3 and petal > .1 else None


CLAUDE_HEAD = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec"
STUDIO_HEAD = "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"


def stand(r=13.2):
    """The lily leaf those who watch stand on, drawn along the diagonal: the view goes to the north west, the frog sits behind.

    The point is block 0, 0 and the view starts at its low corner. y 0 is the floor."""
    leaf, rim, root, bloom, sit, post, heads, names, contents = {}, {}, {}, {}, {}, {}, {}, {}, []
    for x in range(-12, 24):
        for z in range(-12, 24):
            dx, dz = x + .5, z + .5
            ahead, right = -(dx + dz) / math.sqrt(2), (dx - dz) / math.sqrt(2)
            far, way = math.hypot(ahead - LEAF_AT, right), math.atan2(right, ahead - LEAF_AT)
            if far > r:
                continue
            for y in range(12):
                block = frog(right, y, ahead - FROG_AT)
                if block:
                    sit[x, y + 1, z] = block
                block = lotus(right - 9.2, y, ahead + 6)
                if block:
                    bloom[x, y + 1, z] = block
            if ahead > 2.4 + .25 * abs(right):                                               # the cut every lily leaf has; the view goes out through it
                continue
            vein = far > 1 and min(abs((way - k * math.tau / 10 + math.pi) % math.tau - math.pi) for k in range(10)) * far < .6
            leaf[x, 0, z] = (159, 5) if vein else (159, 13)
            if far > r - 1.1 and ahead < 0:
                rim[x, 1, z] = (171, 13)
    for y in range(1, 15):                                                                   # the stem swings as it hangs
        middle, thick = 4.5 + 1.8 * math.sin(y / 4.2), 2.2 - y * .11
        for x in range(0, 12):
            for z in range(0, 12):
                if math.hypot(x + .5 - middle, z + .5 - 5) < thick:
                    root[x, -y, z] = (159, 13) if y % 4 else (159, 5)
    for x, z, turn, data, step, head, text, color in ((-5, 4, 45, 5, (1, 0), STUDIO_HEAD, "PGM Studio", "dark_blue"), (4, -5, 225, 3, (0, 1), CLAUDE_HEAD, "Claude", "gold")):
        post |= {(x, y, z): UP for y in (1, 2)}
        heads[x, 3, z] = (144, 1)
        contents.append(("heads", {"at": [x, 3, z], "head": head, "turn": turn}))
        sign = (x + step[0], 2, z + step[1])
        names[sign] = (68, data)
        contents.append(("names", {"at": list(sign), "lines": [{"text": "", "color": color}, {"text": text, "color": color, "bold": True}]}))
    return holding(recipe("object", root=root, leaf=leaf, rim=rim, bloom=bloom, sit=sit, post=post, heads=heads, names=names), contents)


def holding(built, contents):
    """A recipe whose parts state what their blocks hold, from pairs of a part's name and an entry."""
    for part in built["parts"]:
        mine = [entry for name, entry in contents if name == part["name"]]
        if mine:
            part["contents"] = mine
    return built


# ---------------------------------------------------------------- what grows

def bush(r=1.7, seed=0):
    """A low round bush with white daisies on it."""
    leaf, bloom = {}, {}
    for x in range(-3, 4):
        for z in range(-3, 4):
            for y in range(4):
                if (x / (r + .4 * (seed % 2))) ** 2 + (z / r) ** 2 + (y / (r + .3)) ** 2 <= 1:
                    leaf[x, y, z] = LEAF
    for x, z in sorted({(x, z) for x, _, z in leaf}):
        top = max(y for a, y, c in leaf if (a, c) == (x, z))
        if (x * 7 + z * 11 + seed) % 5 < 2:
            bloom[x, top + 1, z] = (38, 8)
    return recipe("object", leaf=leaf, bloom=bloom)


APPLE_HEAD = "35e2e0959712dcd3357cc3cea85f99b3fd8097855c754b9b171f963514225d"               # head 401, "Apple", of headdb.net


def grown(name, h, seed):
    """A tree of the fifteen families."""
    return Recipe("tree", family(name, h, seed)["parts"])


def apple_tree(h, seed):
    """An oak of the families with apples, heads that hang on its outer leaves."""
    tree = grown("oak", h, seed)
    taken = {tuple(row[:3]) for part in tree["parts"] for row in part["blocks"]}
    leaf = {tuple(row[:3]) for part in tree["parts"] for row in part["blocks"] if row[3] == 18}
    fruit, contents = {}, []
    for x, y, z in sorted(leaf, key=lambda at: ((at[0] * 7 + at[1] * 5 + at[2] * 11 + seed) % 31, at)):
        for data, (a, b) in ((2, (0, -1)), (3, (0, 1)), (4, (-1, 0)), (5, (1, 0))):
            at = (x + a, y, z + b)
            open_side = all((x + a * k, y, z + b * k) not in taken for k in (1, 2, 3))
            if y >= 3 and open_side and all(math.dist(at, other) > 3.7 for other in fruit):
                fruit[at] = (144, data)
                contents.append({"at": list(at), "head": APPLE_HEAD})
                break
    tree["parts"].append({"name": "fruit", "blocks": [[*at, *block] for at, block in sorted(fruit.items())], "contents": contents})
    return tree


def garden():
    """A bed of vegetables 7 by 5 in a fence, and the man of straw who watches it."""
    ring = {(x, 0, z): FENCE for x in range(7) for z in range(6) if (x in (0, 6) or z in (0, 5)) and (x, z) != (3, 0)}
    soil = {(x, 0, z): (86, 1) if (x, z) in ((1, 1), (5, 4)) else (103, 0) if (x, z) == (5, 1) else (18, 4) for x in (1, 2, 4, 5) for z in range(1, 5) if (x + z) % 2 == 0 or x in (1, 5)}
    man = {(3, 0, 3): FENCE, (3, 1, 3): FENCE, (3, 2, 3): (170, 0), (2, 2, 3): FENCE, (4, 2, 3): FENCE, (3, 3, 3): (86, 2)}
    return recipe("object", ring=ring, soil=soil, man=man)


def jetty(long=7):
    """Planks out over the water along -z on posts that reach the bed, with a lamp at the end."""
    plank = {(x, 0, -z): (126, 0) for x in (0, 1, 2) for z in range(long)}
    post = {(x, y, -z): (17, 1) for x in (0, 2) for z in (long - 1, long - 4) for y in range(-6, 0)}
    lamp = {(0, 0, 1 - long): (17, 1), (0, 1, 1 - long): FENCE, (0, 2, 1 - long): FENCE}
    return recipe("object", plank=plank, post={**post, **lamp}, light={(0, 3, 1 - long): (TORCH, 5)})


def lilies(*places):
    """Lily pads at stated places."""
    return recipe("object", pads={(x, 0, z): (111, 0) for x, z in places})


def wheel():
    """A mill wheel in the plane of x and y, two blocks thick along z, with eight paddles. Its axle is at 0, 0 and reaches one block out on both sides."""
    ring, spoke, paddle = {}, {}, {}
    for x in range(-4, 5):
        for y in range(-4, 5):
            far = math.hypot(x, y)
            for z in (0, 1):
                if 2.5 <= far < 3.7:
                    ring[x, y, z] = (5, 5)
                elif far < 2.5 and not (x and y):
                    spoke[x, y, z] = UP if x == 0 else LYING_X
                elif (abs(x), abs(y)) in ((4, 0), (0, 4), (3, 3)):
                    paddle[x, y, z] = (5, 1)
    return recipe("object", ring=ring, paddle=paddle, spoke=spoke, axle={(0, 0, z): LYING_Z for z in (-1, 0, 1, 2)})


def obelisk(tall):
    """A standing stone two blocks square on a stepped foot, with a carved band under its pointed head."""
    foot, shaft, band, head = {}, {}, {}, {}
    for x in range(-1, 3):
        for z in range(-1, 3):
            if x in (-1, 2) or z in (-1, 2):
                foot[x, 0, z] = (BROOK, EAST if x == -1 else WEST if x == 2 else SOUTH if z == -1 else NORTH)
            else:
                foot[x, 0, z] = BRICK
                for y in range(1, tall + 1):
                    shaft[x, y, z] = (1, 6)
                band[x, tall + 1, z] = (98, 3)
                head[x, tall + 2, z] = (BROOK, SOUTH if z == 0 else NORTH)
    return recipe("object", foot=foot, shaft=shaft, band=band, head=head)


def boat():
    """A sailing boat along z, its bow toward -z: one course in the water and one over it, with iron for cargo.

    The part `cloth` is the band of the sail that takes the team's colour."""
    plank = (5, 1)
    keel = {(x, 0, z): plank for x in (-1, 0, 1) for z in range(6)} | {(0, 0, -1): plank}
    hull = {(x, 1, z): (134, EAST + 4 if x < 0 else WEST + 4) for x in (-2, 2) for z in range(6)}
    hull |= {(x, 1, -1): plank for x in (-1, 1)} | {(x, 1, 6): (134, NORTH + 4) for x in (-1, 0, 1)} | {(0, 1, -2): (134, SOUTH + 4)}
    mast = {(0, y, 1): FENCE_DARK for y in range(1, 10)} | {(0, 3, z): FENCE_DARK for z in range(2, 7)}
    sail, cloth = {}, {}
    for y in range(4, 10):
        for z in range(2, 11 - y):
            (cloth if y == 5 else sail)[0, y, z] = WHITE
    cargo = {(x, 1, 5): (42, 0) for x in (-1, 0, 1)} | {(0, 1, 4): (42, 0)}
    return recipe("object", keel=keel, hull=hull, mast=mast, sail=sail, cloth=cloth, cargo=cargo)


def hoard():
    """Iron stacked in a cave, with a light beside it."""
    return recipe("object", iron={(x, 0, z): (42, 0) for x in (0, 1) for z in (0, 1)} | {(0, 1, 1): (42, 0)}, light={(-1, 0, 1): (76, 5)})


def dragonfly():
    """A dragonfly in the air, that hangs over a monument in place of the block of wool. It looks toward -z.

    Its body is white wool, which a paint rule gives the team's colour."""
    body, dark, wing, eye = {}, {}, {}, {}
    for z in range(-4, 9):
        lift = max(0, z - 3) // 3                                                           # the tail climbs a little
        wide = 1 if -3 <= z <= 0 else 0
        for x in range(-wide, wide + 1):
            for y in range(wide + 1):
                if not (x and y):
                    (dark if z > 0 and z % 3 == 0 else body)[x, y + lift, z] = (173, 0) if z > 0 and z % 3 == 0 else CLOTH
        if z in (6,):
            body[0, lift - 1, z] = CLOTH
    for side in (-1, 1):
        eye |= {(side, y, z): (173, 0) for y in (0, 1) for z in (-5, -4)}
        for k in range(1, 10):                                                              # a white edge in front, glass behind it
            for front, lean in ((-3, -.35), (1, .3)):
                z, y = front + round(lean * k), 1 + (k > 4)
                wing[side * k, y, z] = (155, 0)
                if k == 4:
                    wing[side * k, 2, z] = (155, 0)
                for back in range(1, 3 if k < 8 else 2):
                    wing[side * k, y, z + back] = (95, 0)
    body |= {(0, y, -4): CLOTH for y in (0, 1)} | {(0, 0, -5): CLOTH}
    return recipe("object", wing=wing, body=body, dark=dark, eye=eye)


def weir(drop=14):
    """The weir along z that the pond spills over: two cheeks of stone, stones to step across on, and the water that falls beyond. y 0 is the water's course."""
    cheek, step, water = {}, {}, {}
    for side in (-1, 1):
        for x in range(-7, 1):
            for z in (3, 4):
                cheek[x, 0, side * z] = cheek[x, -1, side * z] = (98, 1) if (x + z) % 3 == 0 else BRICK
                if x in (-7, 0):
                    cheek[x, 1, side * z] = BRICK if z == 4 else (44, 5)
        for y in range(-drop, 0):
            cheek[0, y, side * 3] = BRICK
    bank = {(x, y, side * z): (2, 0) if y == 0 else (3, 0) for side in (-1, 1) for z in (5, 6, 7) for x in (-2, -1) for y in (0, -1, -2)}
    for z in (-2, 0, 2):
        for x in (-5, -4):
            step[x, 0, z] = step[x, -1, z] = COBBLE
            step[x, 1, z] = (44, 3)
    lip = {(0, y, z): BRICK if y > -4 else (1, 0) for z in range(-2, 3) for y in range(-drop, 0)}  # the sill the water runs over, down to the floor of the world
    for z in range(-2, 3):
        water[0, 0, z], water[1, 0, z] = (9, 0), (9, 1)
        water |= {(1, y, z): (9, 8) for y in range(-drop + 1, 0)}
    return recipe("object", water=water, lip=lip, cheek=cheek, step=step, bank=bank)


def lamp():
    return recipe("object", post={(0, 0, 0): WALL, (0, 1, 0): FENCE, (0, 2, 0): FENCE}, light={(0, 3, 0): (TORCH, 5)})


def bench():
    return recipe("object", seat={(x, 0, 0): (WOOD, SOUTH) for x in (0, 1, 2)})


def wood():
    """Split logs in a stack."""
    return recipe("object", log={(x, y, 0): (17, 8) for x in range(4) for y in range(2) if x < 4 - y} | {(x, 0, 1): (17, 8) for x in range(1, 4)})


ALL = {"cottage": cottage(), "cottage-spawn": cottage(6, 4, gate=True), "mill": cottage(4, 3), "sill": sill(), "spawn-pad": spawn_pad(), "hanging-monument": hanging_monument(), "wheel": wheel(), "obelisk": obelisk(6), "obelisk-mid": obelisk(4), "obelisk-low": obelisk(2), "bridge": bridge(), "swan": swan(), "stand": stand(), "bush": bush(1.9), "bush-wide": bush(2.3, 1),
       "bush-low": bush(1.6, 2), "bush-round": bush(2, 3), "apple": apple_tree(12, 2), "apple-low": apple_tree(11, 5), "willow": grown("willow", 10, 3), "willow-low": grown("willow", 8, 1), "hoard": hoard(), "dragonfly": dragonfly(), "garden": garden(), "jetty": jetty(), "boat": boat(), "weir": weir(), "lamp": lamp(), "bench": bench(), "wood": wood()}
