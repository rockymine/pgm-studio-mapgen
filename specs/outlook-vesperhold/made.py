"""What Vesperhold builds block by block: an abbey of cream sandstone under brick roofs, its cloister, and what grows on its terraces.

Each answers a recipe. The front of a building looks toward -z, y 0 is its lowest course."""
import math

CREAM, CUT, SMOOTH = (24, 2), (24, 1), (24, 0)
PALE, TILE_BLOCK, TILE_SLAB = (1, 4), (45, 0), (44, 4)
LOG, FENCE, PLANK = (162, 1), (191, 0), (5, 5)
TILE, SAND, TRIM = 108, 128, 164                                                        # stairs: brick, sandstone, dark oak
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                   # what a stair climbs toward; 4 more turns it head down
COBBLE, WALL, TORCH, GLASS = (4, 0), (139, 0), 50, (160, 10)
LEAF, DARK_LEAF = (18, 4), (18, 5)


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


def roof_over(w, front, back, base, gable, roof):
    """A gable roof of brick stairs along z, with a sandstone verge and the gable walls under it."""
    for x in range(-w - 1, w + 2):
        h = w + 1 - abs(x)
        for z in range(front - 1, back + 2):
            verge = z in (front - 1, back + 1)
            if x:
                roof[x, base + h, z] = (SAND if verge else TILE, EAST if x < 0 else WEST)
                if verge and h:
                    roof[x, base + h - 1, z] = (SAND, (WEST if x < 0 else EAST) + 4)
            else:
                roof[x, base + h, z] = CUT if verge else TILE_BLOCK
                roof[x, base + h + 1, z] = (44, 1) if verge else TILE_SLAB
                if verge:
                    roof[x, base + h - 1, z] = CREAM
            if z in (front, back):
                for y in range(base + 1, base + h):
                    gable[x, y, z] = CREAM


def hall(w, front, back, tall, gate=1, chimney=0, bays=4, label="house", inside=None):
    """A sandstone hall 2w + 1 wide with buttresses, tall windows between them and a gate in its front."""
    wall, frame, glass, roof, light = {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(front, back + 1):
            if abs(x) == w or z in (front, back):
                for y in range(tall):
                    wall[x, y, z] = PALE if y == 0 else CREAM
                frame[x, tall, z] = CUT
    posts = [z for z in range(front, back + 1) if (z - front) % bays == 0 or z == back]
    for z in posts:
        for sign in (-1, 1):
            for y in range(tall):
                frame[sign * w, y, z] = CUT if y else PALE
    for first, last in zip(posts, posts[1:]):
        middle = (first + last) // 2
        if last - first < 3:
            continue
        for sign in (-1, 1):
            for y in range(1, tall - 1):
                wall.pop((sign * w, y, middle), None)
                glass[sign * w, y, middle] = GLASS
    for x, z in [(0, back), (-2, back), (2, back)] + ([(-3, front), (3, front)] if w > 3 and gate == 1 else []):
        for y in range(1, tall - 1):
            wall.pop((x, y, z), None)
            glass[x, y, z] = GLASS
    for x in range(-gate, gate + 1):
        for y in range(3 if gate == 1 else 4):
            wall.pop((x, y, front), None)
            glass.pop((x, y, front), None)
    high = 2 if gate == 1 else 3
    frame[-gate, high, front], frame[gate, high, front] = (SAND, WEST + 4), (SAND, EAST + 4)
    roof_over(w, front, back, tall, wall, roof)
    rose = tall + w - 1
    wall.pop((0, rose, front), None)
    glass[0, rose, front] = GLASS
    for x in (-w + 1, w - 1):
        light[x, tall - 1, (front + back) // 2 + 1] = (TORCH, 1 if x < 0 else 2)
    if chimney:
        for y in range(tall + w + 2):
            roof[chimney * (w + 1), y, back - 2] = COBBLE
        roof[chimney * (w + 1), tall + w + 2, back - 2] = WALL
    return recipe(label, inside=inside or {}, wall=wall, glass=glass, light=light, roof=roof, frame=frame)


SHELF, BENCH, TABLE = (47, 0), TRIM, (126, 9)


def pews():
    """Benches in two rows that look at the altar, a red carpet between them."""
    rows = {(side * x, 0, z): (BENCH, NORTH) for side in (-1, 1) for x in (2, 3) for z in range(-6, 2, 2)}
    return rows | {(0, 0, z): (171, 14) for z in range(-9, 7)}


def chancel():
    """The altar under the tower with its two lights, and the ladder to the bell."""
    altar = {(x, 0, 7): CUT if x else SMOOTH for x in (-1, 0, 1)} | {(x, 1, 7): (TORCH, 5) for x in (-1, 1)} | {(0, 1, 7): WALL, (0, 2, 7): (41, 0)}
    return altar | {(-2, y, 8): (65, 2) for y in range(18)}


def long_table():
    """A table for ten, benches on both sides, a stove under the chimney and a barrel."""
    table = {(0, 0, z): TABLE for z in range(-1, 4)} | {(-1, 0, z): (BENCH, WEST) for z in range(-1, 3)} | {(1, 0, z): (BENCH, EAST) for z in range(-1, 2)}
    return table | {(2, 0, 2): (61, 4), (2, 1, 2): COBBLE, (2, 2, 2): COBBLE, (2, 0, 3): (17, 9), (-2, 0, 3): (17, 9), (-2, 1, 3): (17, 9), (0, 1, 1): (TORCH, 5)}


def shelves():
    """Books to both sides, each case with a desk before the window."""
    return {(side * 3, y, z): SHELF for side in (-1, 1) for z in (-1, 0, 1) for y in range(3 if z == 0 else 2)} | {(side * 3, 0, z): TABLE for side in (-1, 1) for z in (-2, 2)}


def casks():
    """Casks on their sides, two high, and the vats of the press."""
    return {(side * 3, y, z): (17, 5) for side in (-1, 1) for z in (-1, 0, 1) for y in range(1 + (z != side))} | {(side * 3, 0, z): (118, 3) for side, z in ((-1, 2), (1, -2))}


def benches():
    """Benches along both walls of the gatehouse."""
    return {(side * 3, 0, z): (BENCH, EAST if side > 0 else WEST) for side in (-1, 1) for z in (-1, 0, 1)}


def church():
    """The abbey church: a nave nine wide, and a square bell tower over its far end."""
    parts = {part["name"]: {tuple(row[:3]): tuple(row[3:]) for row in part["blocks"]} for part in hall(4, -9, 3, 8, inside=pews())["parts"]}
    tower, bell, spire = {}, {}, {}
    for blocks in parts.values():
        for x, y, z in list(blocks):
            if z >= 3 and y >= 0:
                del blocks[x, y, z]
    for y in range(24):
        for x in range(-3, 4):
            for z in range(3, 10):
                corner = abs(x) == 3 and z in (3, 9)
                if abs(x) == 3 or z in (3, 9):
                    tower[x, y, z] = PALE if y == 0 else CUT if corner or y in (11, 17, 23) else CREAM
    for y in range(1, 5):                                                                # the arch from the nave into the tower
        for x in range(-1, 2):
            tower.pop((x, y - 1, 3), None)
    for side in (-1, 1):                                                                 # the nave closes against the tower
        for y in range(9):
            tower[side * 4, y, 3] = CUT
        for y in range(3, 7):
            tower[side * 3, y, 6] = GLASS
        for y in range(13, 16):
            tower[side * 3, y, 6] = GLASS
    for x in range(-2, 3):
        for z in range(4, 9):
            tower[x, 17, z] = PLANK
    for y in range(18, 22):                                                              # the bell stage is open on four sides
        for a in (-1, 0, 1):
            for place in ((a, y, 3), (a, y, 9), (-3, y, 6 + a), (3, y, 6 + a)):
                tower.pop(place, None)
    for a, way in ((-1, WEST), (1, EAST)):
        for z in (3, 9):
            tower[a, 21, z] = (SAND, way + 4)
    for a, way in ((-1, NORTH), (1, SOUTH)):
        for x in (-3, 3):
            tower[x, 21, 6 + a] = (SAND, way + 4)
    for x in range(-2, 3):
        bell[x, 22, 6] = PLANK
    bell[0, 21, 6] = FENCE
    for x, z in ((0, 6), (1, 6), (-1, 6), (0, 5), (0, 7)):
        bell[x, 20, z] = (41, 0)
        bell[x, 19, z] = (41, 0)
    for up in range(5):
        r = 4 - up
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if max(abs(x), abs(z)) == r:
                    way = (SOUTH if z < 0 else NORTH) if abs(z) == r else (EAST if x < 0 else WEST)
                    spire[x, 24 + up, 6 + z] = (TILE, way) if r else TILE_BLOCK
    spire[0, 29, 6] = spire[0, 30, 6] = WALL
    inside = parts.pop("inside")
    tower.pop((-2, 17, 8))
    return recipe("house", inside=inside | {(0, 0, z): (171, 14) for z in range(3, 7)} | chancel(), **parts, tower=tower, bell=bell, spire=spire)


def cloister():
    """A roofed walk round a shaft 16 by 16: columns on the edge and on the garden side, open between all of them."""
    column, arch, roof, rail = {}, {}, {}, {}
    inner, outer = (-9, 8), (-13, 12)
    lines = (-9, -5, -2, 1, 4, 8)
    ring = lambda x, z: max(-x - 1, x, -z - 1, z)                                        # 8 on the edge of the shaft, 13 on the outer eave
    for low, high in (inner, outer):
        for a in range(low, high + 1):
            for x, z, along in ((a, low, "x"), (a, high, "x"), (low, a, "z"), (high, a, "z")):
                edge = a in (low, high)
                post = edge or a in lines
                arch[x, 4, z] = CUT if post else CREAM
                if post:
                    for y in range(4):
                        column[x, y, z] = PALE if y == 0 else CUT if y == 3 else SMOOTH
                elif low == inner[0]:
                    rail[x, 0, z] = WALL
    for (x, y, z) in list(column):                                                       # a stair on each side of a column's head bends the arch
        if y != 3:
            continue
        for dx, dz, way in ((1, 0, WEST), (-1, 0, EAST), (0, 1, NORTH), (0, -1, SOUTH)):
            place = (x + dx, 3, z + dz)
            if place not in column and (x + dx, 4, z + dz) in arch:
                arch[place] = (SAND, way + 4)
    for x in range(-14, 14):
        for z in range(-14, 14):
            r = ring(x, z)
            if r < 7:
                continue
            h = min(r - 7, 13 - r)
            if r in (10,):
                roof[x, 4 + h, z] = roof[x, 5 + h, z] = TILE_BLOCK
                roof[x, 6 + h, z] = TILE_SLAB
                continue
            out = {z: SOUTH, -z - 1: NORTH, x: EAST, -x - 1: WEST}[r]                     # the side of the ring this cell is on
            way = {SOUTH: NORTH, NORTH: SOUTH, EAST: WEST, WEST: EAST}[out] if r > 10 else out
            roof[x, 5 + h, z] = (TILE, way)
            if h:
                roof[x, 4 + h, z] = (TILE, way ^ 1 | 4)                                 # and one head down under it
    lamp = {}
    for x, z, way in ((-12, -2, 1), (11, 1, 2), (-2, -12, 3), (1, 11, 4)):
        lamp[x, 2, z] = (TORCH, way)
    return recipe("object", column=column, arch=arch, rail=rail, roof=roof, lamp=lamp)


def pier():
    """What stands of the fallen bridge: a pier with the first stones of its two arches."""
    stone, spring = {}, {}
    for x in range(-2, 3):
        for z in (-1, 0, 1):
            for y in range(7):
                stone[x, y, z] = PALE if y == 0 else CUT if abs(x) == 2 else CREAM
        for side, way in ((-1, SOUTH), (1, NORTH)):
            spring[x, 5, side * 2] = (SAND, way + 4)
            stone[x, 6, side * 2] = CREAM
            spring[x, 6, side * 3] = (SAND, way + 4)
    for x in range(-2, 3):
        for z in range(-3 if x > -1 else -2, 4 if x < 1 else 3):
            stone[x, 7, z] = SMOOTH if (x + z) % 3 else CUT
    for x, z in ((-2, -1), (-2, 0), (2, 1), (2, 2), (-2, 1), (2, 0)):
        stone[x, 8, z] = CREAM
    return recipe("object", stone=stone, spring=spring)


def bridgehead():
    """The two gate pillars of the fallen bridge, one of them broken, with a wall to crouch behind."""
    stone, cap = {}, {}
    for x, tall in ((-5, 7), (4, 4)):
        for dx in (0, 1):
            for z in (0, 1):
                for y in range(tall - (dx + z if tall < 5 else 0)):
                    stone[x + dx, y, z] = PALE if y == 0 else CUT if y in (3, 6) else CREAM
    for dx in (0, 1):
        for z in (0, 1):
            cap[-5 + dx, 7, z] = (SAND, (SOUTH, NORTH)[z])
    for x in (-3, 3):
        stone[x, 0, 0] = CREAM
        stone[x, 1, 0] = (44, 1)
    return recipe("object", stone=stone, cap=cap)


def cypress(tall):
    """A narrow dark tree, widest a third of the way up."""
    trunk, crown = {(0, y, 0): (17, 1) for y in range(tall - 1)}, {}
    for y in range(1, tall + 2):
        share = y / tall
        near = ((1, 0), (-1, 0), (0, 1), (0, -1))
        if y < tall:
            for x, z in near:
                crown[x, y, z] = DARK_LEAF
        if .15 < share < .62:
            for n, (x, z) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
                if (y + n) % 4:
                    crown[x, y, z] = DARK_LEAF
        if y >= tall - 1:
            crown[0, y, 0] = DARK_LEAF
    return recipe("tree", crown=crown, trunk=trunk)


def vines(length):
    """A row of vines on posts and wire, two high, that runs along x."""
    post, leaf = {}, {}
    for x in range(length):
        post[x, 0, 0] = FENCE
        if x % 3 == 0:
            post[x, 1, 0] = FENCE
        else:
            leaf[x, 1, 0] = LEAF
        if x % 3 == 1:
            leaf[x, 0, 0] = LEAF
    return recipe("object", post=post, leaf=leaf)


def barrels():
    """Three lying barrels and one on top."""
    wood = {(x, 0, z): (17, 9) for x in (0, 1) for z in (0, 1)} | {(2, 0, 0): (17, 1), (0, 1, 0): (17, 9), (0, 1, 1): (17, 9), (2, 1, 0): (126, 1)}
    return recipe("object", barrels=wood)


def bed(flower):
    """A bed of herbs in a kerb of sandstone slabs."""
    kerb, green = {}, {}
    for x in range(5):
        for z in range(3):
            if x in (0, 4) or z in (0, 2):
                kerb[x, 0, z] = (44, 1)
            else:
                kerb[x, 0, z] = (3, 1)
                green[x, 1, z] = flower if x != 2 else (31, 1)
    return recipe("object", kerb=kerb, green=green)


def eyrie():
    """A floating rock with a paved top, for those who watch. Its y 0 is the floor."""
    rock, top = {}, {}
    for y in range(9):
        r = 6.3 * (1 - (y / 9) ** 1.5)
        for x in range(-7, 8):
            for z in range(-7, 8):
                if math.hypot(x * (1 + .05 * math.sin(3 * z)), z) <= r:
                    (rock if y else top)[x, -y, z] = PALE if not y else (1, 3) if (x * 7 + z * 3 + y) % 5 < 2 else (1, 4)
    for x, z in ((-4, -3), (-4, 3)):
        for y in range(1, 4):
            top[x, y, z] = SMOOTH
        top[x, 4, z] = (TORCH, 5)
    return recipe("object", rock=rock, top=top)


ALL = {"cloister": cloister(), "church": church(), "refectory": hall(3, -4, 4, 5, chimney=1, inside=long_table()), "house-spawn": hall(4, -4, 4, 5, gate=2, inside=benches()), "scriptorium": hall(4, -4, 4, 4, inside=shelves()), "press-house": hall(4, -4, 4, 4, inside=casks()),
       "pier": pier(), "bridgehead": bridgehead(), "cypress-tall": cypress(12), "cypress": cypress(9), "vines": vines(7), "vines-short": vines(4), "barrels": barrels(),
       "bed-lavender": bed((38, 2)), "bed-daisy": bed((38, 8)), "eyrie": eyrie()}
