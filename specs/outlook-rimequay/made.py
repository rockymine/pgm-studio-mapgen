"""What Rimequay builds block by block: ships, warehouse, lighthouse, town houses, church, crane, goods.

Each answers a recipe. y 0 is the course a placement states, and the front of a building looks toward +z."""
import math

DARK, SPRUCE, LOG, LOG_X, LOG_Z = (5, 5), (5, 1), (162, 1), (162, 5), (162, 9)
FENCE, SLAB, BRICK, COBBLE, ANDESITE = (191, 0), (126, 5), (98, 0), (4, 0), (1, 6)
SNOW, ROOF, ICE, WOOL, PANE = (80, 0), (155, 0), (174, 0), (35, 0), (160, 15)
CREAM = (24, 2)
WHITE, OCHRE, ORANGE, SLATE, BLACK = (159, 0), (159, 4), (159, 1), (159, 9), (159, 15)
STAIR, SNOW_STAIR, BRICK_STAIR = 164, 156, 109
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                   # the way a stair climbs; 4 more is head down


def torch(way=5):
    """A torch: 5 stands, 1 to 4 hang and look east, west, south, north."""
    return (50, way)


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
        kept = {at: block for at, block in blocks.items() if at not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[*at, *block] for at, block in sorted(kept.items())]})
    return Recipe(label, [part for part in reversed(rows) if part["blocks"]])


def box(x0, x1, y0, y1, z0, z1, block):
    """Every place from the first to the last of each axis, both included."""
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


# ---------------------------------------------------------------- the ship

def ship():
    """A cargo ship 36 long along z, frozen in. Its y 0 lies on the ice, the deck is y 5, both ends step down to a quay."""
    def half(z):
        return 5 if -13 <= z <= 7 else 4 if z < -13 else max(1, 5 - math.ceil((z - 7) / 2.5))
    hull, deck, hold, rail, mast, sail, house = {}, {}, {}, {}, {}, {}, {}
    for z in range(-18, 18):
        w = half(z)
        near = min(w, half(z - 1) if z > -18 else w, half(z + 1) if z < 17 else w)
        for y in range(6):
            side = w - (y == 0 and w > 2)
            for x in range(-side, side + 1):
                edge = abs(x) >= min(near, side) or abs(x) == side or z in (-18, 17)
                if y == 0:
                    hull[x, y, z] = DARK
                elif y == 5:
                    deck[x, y, z] = SPRUCE if (x + 20) % 3 else DARK
                elif edge:
                    hull[x, y, z] = SLATE if y == 4 else DARK
            if y == 1 and w > 2:
                hull[-w, 1, z], hull[w, 1, z] = (STAIR, EAST + 4), (STAIR, WEST + 4)
                hull[-w + 1, 1, z] = hull[w - 1, 1, z] = DARK
        for x in range(-w, w + 1):
            if abs(x) >= min(near, w):
                deck[x, 5, z] = DARK
                rail[x, 6, z] = FENCE if z % 4 else LOG
    # a step at each end, from a quay two courses under the deck
    for z, way in ((-18, SOUTH), (17, NORTH)):
        for x in range(-1, 2):
            deck[x, 5, z] = (0, 0)
            hull[x, 4, z] = (STAIR, way)
            inner = z + (1 if z < 0 else -1)
            deck[x, 5, inner] = (STAIR, way)
            hull[x, 4, inner] = DARK
            for at in (z, inner):
                rail.pop((x, 6, at), None)
    # holes in the hull at the ice, and the gaps in the rail where the planks lie
    for z in range(-7, -3):
        for y in range(1, 4):
            for x in (4, 5):
                hull.pop((x, y, z), None)
    for z in range(3, 6):
        for y in range(1, 4):
            for x in (-4, -5):
                hull.pop((x, y, z), None)
    for z in (-1, 0):
        rail.pop((5, 6, z), None)
    # the hold: the main mast runs through it with a ladder up to the hatch
    for y in range(1, 20):
        mast[0, y, 1] = LOG
    for x in (-1, 0, 1):
        for z in (2, 3):
            deck.pop((x, 5, z), None)
    for y in range(1, 6):
        hold[0, y, 2] = (65, 3)
    for x, y, z in ((-3, 1, -10), (-3, 1, -9), (-3, 2, -10), (3, 1, 6), (2, 1, 6), (3, 2, 6), (-2, 1, -10), (3, 1, -11), (3, 1, -12)):
        hold[x, y, z] = (25, 0)
    hold[2, 4, -2] = hold[-2, 4, 6] = LOG_X
    # yards with furled sails, a fore mast that broke off
    for y, wide in ((11, 7), (16, 5)):
        for x in range(-wide, wide + 1):
            mast[x, y, 0] = LOG_X
            if 1 <= abs(x) < wide:
                sail[x, y - 1, 0] = WOOL
                if abs(x) % 3 == 1:
                    sail[x, y - 2, 0] = WOOL
    mast[0, 20, 1] = FENCE
    for y in range(1, 11):
        mast[0, y, 10] = LOG
    mast[0, 11, 10] = FENCE
    # the cabin aft: two blocks of deck stay free at each side
    house.update(box(-2, 2, 6, 8, -12, -8, SPRUCE))
    for x in (-2, 2):
        for z in (-12, -8):
            for y in range(6, 9):
                house[x, y, z] = LOG
    for z in (-10,):
        house[-2, 7, z] = house[2, 7, z] = PANE
    for x in (-1, 1):
        house[x, 7, -8] = PANE
    for x in range(-3, 4):
        for z in range(-13, -6):
            house[x, 9, z] = SNOW if abs(x) < 3 and -13 < z < -7 else (44, 7)
    house[0, 7, -7] = torch(3)
    # cargo on the fore deck
    for x, y, z in ((-3, 6, 6), (-2, 6, 6), (-3, 7, 6), (3, 6, -3), (3, 6, -4), (3, 7, -4), (2, 6, 8), (1, 6, 8), (2, 7, 8)):
        house[x, y, z] = (25, 0)
    house[-3, 6, -3] = house[-3, 6, -4] = LOG_Z
    out = recipe("bridge", hull=hull, deck=deck, hold=hold, rail=rail, sail=sail, mast=mast, house=house)
    for part in out["parts"]:
        part["blocks"] = [row for row in part["blocks"] if row[3]]
    return out


def planks():
    """Planks from ship to ship, their own half turn about a block corner."""
    walk = box(-5, 4, 0, 0, -1, 0, SPRUCE)
    for x in (-3, 2):
        for z in (-1, 0):
            walk[x, 0, z] = DARK
    return recipe("bridge", walk=walk)


# ---------------------------------------------------------------- the warehouse

def warehouse(wide=9, deep=7, tall=9, loft=5):
    """A hall 19 by 15 whose roof fell in over the middle. A loft at the back, level with the town, drops to the floor.

    Nothing of it stands within four blocks of 0, 1, where the flag is."""
    wall, frame, floor, roof, goods = {}, {}, {}, {}, {}
    for x in range(-wide, wide + 1):
        for z in range(-deep, deep + 1):
            if abs(x) == wide or abs(z) == deep:
                for y in range(tall + 1):
                    wall[x, y, z] = BRICK if y < 2 else OCHRE
    for x in range(-wide, wide + 1, 3):
        for z in (-deep, deep):
            for y in range(tall + 1):
                frame[x, y, z] = LOG
    for z in (-deep, -3, 3, deep):
        for x in (-wide, wide):
            for y in range(tall + 1):
                frame[x, y, z] = LOG
    for x in range(-wide, wide + 1):
        for z in (-deep, deep):
            for y in (loft, tall):
                frame[x, y, z] = LOG_X
    for z in range(-deep, deep + 1):
        for x in (-wide, wide):
            for y in (loft, tall):
                frame[x, y, z] = LOG_Z
    # gables, steep, with the hoist beam over the harbour
    for x in range(-wide, wide + 1):
        top = tall + wide - abs(x) + 1
        for y in range(tall + 1, top):
            wall[x, y, deep] = wall[x, y, -deep] = OCHRE
        for z in (-deep, deep):
            if x % 3 == 0:
                for y in range(tall + 1, top):
                    frame[x, y, z] = LOG
    # snow on the slopes, bare rafters where the roof fell in
    for z in range(-deep - 1, deep + 2):
        for x in range(-wide - 1, wide + 2):
            y = tall + 1 + wide - abs(x)
            hole = -4 - (abs(x) % 3 == 1) <= z <= 5 and abs(x) < 8
            rafter = z in (-3, 1, 5) and abs(x) > 4 + (z == 1)
            verge = abs(z) == deep + 1
            way = EAST if x < 0 else WEST
            if hole and not rafter:
                continue
            if x == 0:
                roof[x, y, z] = LOG_Z if verge or hole else ROOF
                roof[x, y - 1, z] = DARK
                continue
            roof[x, y, z] = (STAIR if verge or hole else SNOW_STAIR, way)
            if abs(x) <= wide:
                roof[x, y - 1, z] = (STAIR, (WEST if x < 0 else EAST) + 4) if verge or hole else DARK
    for z in range(deep + 1, deep + 4):
        roof[0, tall + 7, z] = LOG_Z
    # the loft behind and along the canal, held by posts
    floor.update(box(-wide + 1, wide - 1, loft, loft, -deep + 1, -4, SPRUCE))
    floor.update(box(6, wide - 1, loft, loft, -3, 3, SPRUCE))
    for x in range(-wide + 1, 6):
        floor[x, loft, -4] = LOG_X
    for z in range(-3, 4):
        floor[6, loft, z] = LOG_Z
    for x, z in ((-5, -4), (0, -4), (6, -4), (6, 3)):
        for y in range(loft):
            floor[x, y, z] = LOG
    # ways in: the harbour gate, the gate to the stair, the loft door at the back
    gone = {**box(-2, 2, 0, 4, deep, deep, None), **box(-wide, -wide, 0, 3, -2, 2, None), **box(-1, 1, loft + 1, loft + 3, -deep, -deep, None)}
    frame.update({(x, loft, deep): LOG_X for x in range(-3, 4)})
    for z in (-3, 3):
        for y in range(5):
            frame[-wide, y, z] = LOG
    for x in (-3, 3):
        for y in range(5):
            frame[x, y, deep] = LOG
    for x in (-2, 2):
        for y in range(loft + 1, loft + 5):
            frame[x, y, -deep] = LOG
    for x in (-1, 0, 1):
        frame[x, loft + 4, -deep] = LOG_X
        floor[x, loft, -deep] = SPRUCE
    for part in (wall, frame):
        for at in gone:
            part.pop(at, None)
    for x in range(-wide, wide + 1):
        if x % 3 and abs(x) > 3:
            for z in (deep, -deep):
                wall[x, loft + 2, z] = PANE
    for x in (-1, 1, -2, 2):
        wall[x, tall + 3, deep] = PANE
    for z in (-1, 0, 1):
        wall[-wide, loft + 2, z] = wall[wide, loft + 2, z] = PANE
    # goods to stand behind, and the snow and beams that came down with the roof
    goods.update(box(-8, -7, 0, 1, 4, 5, (25, 0)))
    goods.update(box(-6, -5, 0, 1, 1, 2, (25, 0)))
    goods[-6, 2, 2] = (25, 0)
    goods.update(box(5, 5, 0, 1, 0, 1, (25, 0)))
    goods.update(box(7, 8, 0, 2, 5, 6, SNOW))
    goods.update(box(5, 6, 0, 0, 5, 6, SNOW))
    goods.update(box(-8, -8, 0, 1, -6, -4, SNOW))
    goods.update(box(-7, -5, 0, 0, -3, -3, LOG_X))
    goods[-6, 1, -3] = goods[-5, 1, -3] = LOG_X
    for x, y, z, way in ((-4, 4, deep + 1, 3), (4, 4, deep + 1, 3), (-wide - 1, 4, -3, 2), (-wide - 1, 4, 3, 2), (-3, loft + 2, -deep - 1, 4), (3, loft + 2, -deep - 1, 4),
                         (-wide + 1, 3, 3, 1), (5, 3, 3, 2), (-3, 3, deep - 1, 4), (3, 3, deep - 1, 4)):
        goods[x, y, z] = torch(way)
    for x in (-4, 4):                                                                   # what a torch hangs on
        frame[x, 4, deep] = LOG
    return recipe("object", wall=wall, floor=floor, roof=roof, frame=frame, goods=goods)


# ---------------------------------------------------------------- the town

def gabled(w, d, tall, colour, chimney=1, open_door=0, hoist=False, jetty=False):
    """A narrow timber house 2w + 1 wide and 2d + 1 deep with its steep gable to the harbour and snow on the roof."""
    wall, frame, roof = {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = BRICK if y == 0 else colour
    for x in range(-w, w + 1):
        for z in (-d, d):
            for y in range(tall, tall + w - abs(x) + 1):
                wall[x, y, z] = colour
    corners = [(x, z) for x in (-w, w) for z in (-d, d)]
    for x, z in corners:
        for y in range(tall):
            frame[x, y, z] = LOG
    middle = 4
    for x in range(-w + 1, w):
        for z in (-d, d):
            for y in {middle, tall}:
                frame[x, y, z] = LOG_X
    for z in range(-d + 1, d):
        for x in (-w, w):
            for y in {middle, tall - 1}:
                if y < tall:
                    frame[x, y, z] = LOG_Z
    for z in range(-d - 1, d + 2):
        verge = abs(z) == d + 1
        for x in range(-w - 1, w + 2):
            y = tall + w - abs(x) + 1
            if x == 0:
                roof[x, y, z] = LOG_Z if verge else ROOF
                roof[x, y - 1, z] = DARK
                continue
            roof[x, y, z] = (STAIR if verge else SNOW_STAIR, EAST if x < 0 else WEST)
            if abs(x) <= w:
                roof[x, y - 1, z] = (STAIR, (WEST if x < 0 else EAST) + 4) if verge else DARK
            elif not verge:
                roof[x, y, z] = (SNOW_STAIR, EAST if x < 0 else WEST)
    # windows on both floors, between posts
    for x in range(-w + 1, w):
        if abs(x) in ((1,) if w == 2 else (2,)):
            for z in (-d, d):
                wall[x, 2, z] = PANE
                if tall > 6:
                    wall[x, 6, z] = PANE
    if w > 2:
        for z in (-d, d):
            wall[0, tall + 1, z] = PANE
    for z in range(-d + 2, d - 1, 2):
        for x in (-w, w):
            wall[x, 2, z] = PANE
            if tall > 7:
                wall[x, 6, z] = PANE
    if open_door:
        for x in range(-open_door, open_door + 1):
            for y in range(3):
                wall.pop((x, y, d), None)
        for x in (-open_door - 1, open_door + 1):
            for y in range(4):
                frame[x, y, d] = LOG
        for x in range(-open_door - 1, open_door + 2):
            frame[x, 3, d] = LOG_X
        for x in (-open_door - 1, open_door + 1):
            frame[x, 2, d + 1] = torch(3)
    else:
        wall[0, 0, d] = wall[0, 1, d] = DARK
        frame[0, 2, d] = LOG_X
        frame[0, 2, d + 1] = (STAIR, NORTH)
    if hoist:
        for z in range(d + 1, d + 4):
            roof[0, tall + 2, z] = LOG_Z
        for y in range(tall - 1, tall + 2):
            roof[0, y, d + 3] = FENCE
        roof[0, tall - 2, d + 3] = (25, 0)
    if chimney:
        for y in range(tall + 1, tall + w + 4):
            frame[chimney, y, -d + 2] = COBBLE
        frame[chimney, tall + w + 4, -d + 2] = (139, 0)
    return recipe("house", wall=wall, roof=roof, frame=frame)


def church():
    """A stave church: three roofs over each other and a spire, dark timber under snow."""
    body, roof, spire = {}, {}, {}

    def tier(w, d, y0, tall):
        for x in range(-w, w + 1):
            for z in range(-d, d + 1):
                if abs(x) == w or abs(z) == d:
                    for y in range(y0, y0 + tall):
                        post = (abs(x) == w and (z + d) % 3 == 0) or (abs(z) == d and (x + w) % 3 == 0)
                        body[x, y, z] = LOG if post else SPRUCE

    def skirt(w, d, y, steps):
        """A roof that leans on the next tier, `steps` courses high."""
        for up in range(steps):
            a, b = w + 1 - up, d + 1 - up
            for x in range(-a, a + 1):
                for z in range(-b, b + 1):
                    if abs(x) == a or abs(z) == b:
                        way = (EAST if x < 0 else WEST) if abs(x) == a and abs(z) < b else SOUTH if z < 0 else NORTH
                        roof[x, y + up, z] = (SNOW_STAIR, way)
                        if up:
                            roof[x, y + up - 1, z] = DARK

    def saddle(w, d, y):
        for z in range(-d - 1, d + 2):
            verge = abs(z) == d + 1
            for x in range(-w - 1, w + 2):
                h = y + w + 1 - abs(x)
                roof[x, h, z] = (LOG_Z if verge else ROOF) if x == 0 else (STAIR if verge else SNOW_STAIR, EAST if x < 0 else WEST)
                if abs(x) <= w:
                    roof[x, h - 1, z] = DARK
                if abs(z) == d:
                    for fill in range(y, h - 1):
                        body[x, fill, z] = SPRUCE
        for z in (-d - 1, d + 1):                                                       # the carved heads on the ridge
            out = z + (1 if z > 0 else -1)
            roof[0, y + w + 1, out] = LOG_Z
            roof[0, y + w + 2, out] = FENCE

    tier(5, 7, 0, 5)
    skirt(5, 7, 5, 3)
    tier(3, 5, 5, 6)
    saddle(3, 5, 11)
    for x in range(-1, 2):
        for z in range(-1, 2):
            for y in range(13, 19):
                spire[x, y, z] = LOG if x and z else SPRUCE
    for x in (-1, 0, 1):
        spire[x if x else 0, 17, 1] = spire[x, 17, -1] = PANE if x == 0 else LOG
    for x in range(-2, 3):
        for z in range(-2, 3):
            if max(abs(x), abs(z)) == 2:
                spire[x, 19, z] = (SNOW_STAIR, EAST if x == -2 else WEST if x == 2 else SOUTH if z < 0 else NORTH)
            else:
                spire[x, 19, z] = DARK
    for x in range(-1, 2):
        for z in range(-1, 2):
            spire[x, 20, z] = ROOF
            if x == 0 or z == 0:
                spire[x, 21, z] = ROOF
    for y in range(21, 25):
        spire[0, y, 0] = DARK
    spire[0, 25, 0] = FENCE
    for x in (-1, 0, 1):
        for y in range(3):
            body[x, y, 7] = DARK if x else LOG
        body[x, 3, 7] = LOG_X
    for x in (-2, 2):
        body[x, 2, 8] = torch(3)
        for z in (5, -5):
            body[x, 9, z] = PANE
    for z in (-3, 0, 3):
        body[-5, 2, z + (z == -3 or z == 3)] = body[5, 2, z + (z == -3 or z == 3)] = PANE
        body[-3, 9, z] = body[3, 9, z] = PANE
    return recipe("house", body=body, roof=roof, spire=spire)


# ---------------------------------------------------------------- the harbour

def lighthouse(tall=20):
    """A round tower with a ladder inside, a gallery to shoot from and a lamp under a dark cap. The door looks toward +z."""
    body, inside, top = {}, {}, {}
    reach = range(-6, 7)
    for y in range(tall):
        r = 4.4 - 1 * y / tall
        for x in reach:
            for z in reach:
                away = math.hypot(x, z)
                if r - 1.2 < away <= r + .1:
                    body[x, y, z] = ANDESITE if y < 3 else BLACK if y // 4 % 2 else ROOF
    for x in (-1, 0, 1):
        for y in range(3):
            for z in (3, 4, 5):
                body.pop((x, y, z), None)
        for z in (4,):
            body[x, 3, z] = LOG_X
    for y in range(6, tall - 2, 6):
        for x, z in ((4, 0), (-4, 0), (3, 0), (-3, 0)):
            if (x, y, z) in body:
                body[x, y, z] = PANE
    for y in range(tall + 1):
        body[0, y, -3] = BLACK if 3 <= y and y // 4 % 2 else ROOF if y >= 3 else ANDESITE
        inside[0, y, -2] = (65, 3)
    for x in reach:
        for z in reach:
            away = math.hypot(x, z)
            if away <= 5.3 and (x, z) != (0, -2):
                top[x, tall, z] = SPRUCE if away < 4.6 else LOG_X
            if 4.6 <= away <= 5.3:
                top[x, tall + 1, z] = FENCE
                top[x, tall - 1, z] = (44, 13)
    inside[0, tall, -2] = (65, 3)
    top[0, tall, -3] = SPRUCE
    # the lamp stands before the ladder, four posts hold the cap
    for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        for y in range(tall + 1, tall + 5):
            top[x, y, z] = LOG
    top[0, tall + 1, 1] = BRICK
    top[0, tall + 2, 1] = torch()
    for up, r in enumerate((3.4, 2.3, 1.2)):
        for x in reach:
            for z in reach:
                if math.hypot(x, z) <= r:
                    top[x, tall + 5 + up, z] = SLATE if up else BLACK
    top[0, tall + 8, 0] = FENCE
    return recipe("object", body=body, top=top, inside=inside)


def crane():
    """A quay crane with a net of crates, its jib toward +z over the ice."""
    foot, mast, jib = {}, {}, {}
    foot.update(box(-1, 1, 0, 0, -1, 1, BRICK))
    for aside in (-1, 0, 1):
        foot[2, 0, aside], foot[-2, 0, aside] = (BRICK_STAIR, WEST), (BRICK_STAIR, EAST)
        foot[aside, 0, 2], foot[aside, 0, -2] = (BRICK_STAIR, NORTH), (BRICK_STAIR, SOUTH)
    for y in range(1, 13):
        mast[0, y, 0] = LOG
    for z in range(-4, 9):
        jib[0, 10, z] = LOG_Z
    for z in (-4, -3):
        for x in (-1, 0, 1):
            jib[x, 9, z] = BRICK
    for step in range(4):
        jib[0, 6 + step, 1 + step] = (STAIR, SOUTH)
        jib[0, 5 + step, 1 + step] = (STAIR, NORTH + 4)
    for y in range(4, 10):
        jib[0, y, 7] = FENCE
    for x in (-1, 0, 1):
        for z in (6, 7, 8):
            jib[x, 3, z] = SPRUCE
    jib[0, 4, 6] = jib[1, 4, 6] = (25, 0)
    jib[0, 3, 7] = SPRUCE
    return recipe("object", foot=foot, mast=mast, jib=jib)


def goods(*rows):
    """A pile of crates and barrels: rows of x, y, z and what stands there."""
    kinds = {"c": (25, 0), "b": LOG, "s": SNOW, "l": LOG_X, "w": SLAB}
    return recipe("object", pile={(x, y, z): SPRUCE if kind == "c" and (x + y + 2 * z) % 3 == 1 else kinds[kind] for x, y, z, kind in rows})


def boat():
    """A rowing boat seven long along z, drawn up or frozen in."""
    hull = {}
    for z in range(-3, 4):
        wide = 0 if abs(z) == 3 else 1
        for x in range(-wide, wide + 1):
            hull[x, 0, z] = SPRUCE
        side = wide + (abs(z) < 3)
        for x in (-side, side):
            hull[x, 0, z] = hull[x, 1, z] = DARK
        if abs(z) == 3:
            hull[0, 1, z] = DARK
            hull[-1, 0, z] = hull[1, 0, z] = DARK
    hull[0, 1, 1] = SLAB
    hull[0, 1, -1] = SNOW
    return recipe("object", hull=hull)


def hut():
    """A hut for ice fishing, five by five, open toward +z, with a stove pipe and snow on the roof."""
    body, roof = {}, {}
    for x in range(-2, 3):
        for z in range(-2, 3):
            if abs(x) == 2 or z == -2 or (z == 2 and abs(x) == 1):
                for y in range(3):
                    body[x, y, z] = LOG if abs(x) == 2 and abs(z) == 2 else SPRUCE if y != 1 or z == 2 else DARK
    body[0, 2, 2] = LOG_X
    for z in range(-3, 4):
        for x in range(-3, 4):
            roof[x, 5 - abs(x), z] = ROOF if x == 0 else (SNOW_STAIR, EAST if x < 0 else WEST)
            if abs(x) < 3 and abs(z) <= 2:
                for y in range(3, 5 - abs(x)):
                    roof[x, y, z] = SPRUCE
    for x in (0,):
        for z in (-3, 3):
            roof[x, 5, z] = LOG_Z
    for y in range(4, 7):
        body[1, y, -1] = COBBLE if y > 3 else SPRUCE
    body[1, 7, -1] = (139, 0)
    return recipe("object", roof=roof, body=body)


def sledge():
    """A freight sledge along z with crates under snow, to stand behind."""
    run, load = {}, {}
    for x in (-1, 1):
        for z in range(-3, 3):
            run[x, 0, z] = LOG_Z
        run[x, 0, 3] = (STAIR, NORTH)
    for x in (-1, 0, 1):
        for z in range(-3, 3):
            run[x, 1, z] = DARK if x else SPRUCE
    for x, y, z, block in ((-1, 2, -2, (25, 0)), (0, 2, -2, SPRUCE), (1, 2, -2, (25, 0)), (-1, 2, -1, SPRUCE), (0, 2, -1, (25, 0)), (0, 3, -2, (25, 0)), (0, 2, 1, LOG_X), (1, 2, 1, LOG_X),
                           (-1, 2, 1, LOG_X), (1, 2, -1, SNOW)):
        load[x, y, z] = block
    return recipe("object", run=run, load=load)


def racks():
    """Drying racks for fish, seven long along x."""
    rack = {}
    for x in (-3, 0, 3):
        for y in range(4):
            rack[x, y, 0] = FENCE
    for x in range(-3, 4):
        rack[x, 4, 0] = LOG_X
        if x % 3:
            rack[x, 3, 0] = (159, 6) if x % 2 else WHITE
    return recipe("object", rack=rack)


def lamp():
    return recipe("object", post={(0, 0, 0): (139, 0), (0, 1, 0): FENCE, (0, 2, 0): FENCE, (0, 3, 0): LOG, (1, 3, 0): torch(1), (-1, 3, 0): torch(2)})


def footbridge(half=5):
    """Planks over the canal between two banks of one height, three wide, with a rail."""
    walk, rail = {}, {}
    for x in range(-half, half):
        for z in (-1, 0, 1):
            walk[x, 0, z] = SPRUCE if x % 3 else DARK
        for z in (-2, 2):
            walk[x, 0, z] = LOG_X
            rail[x, 1, z] = FENCE
    for x in (-half, half - 1):
        for z in (-2, 2):
            rail[x, 2, z] = torch()
            rail[x, 1, z] = LOG
    return recipe("bridge", walk=walk, rail=rail)


def floe():
    """A lump of ice that hangs in the air, for those who watch."""
    ice, snow = {}, {}
    for down in range(6):
        r = 5.6 - down * .95 - (down > 3) * .6
        for x in range(-7, 8):
            for z in range(-7, 8):
                if math.hypot(x + .5, z + .5) <= r + .5 * math.sin(3 * math.atan2(z, x)):
                    (ice if down else snow)[x, -down, z] = ICE if down else SNOW
    return recipe("object", ice=ice, snow=snow)


CRATES = goods((0, 0, 0, "c"), (1, 0, 0, "c"), (0, 0, 1, "c"), (0, 1, 0, "c"), (1, 0, 1, "s"), (2, 0, 0, "b"), (2, 1, 0, "b"))
STACK = goods(*((x, y, z, "c") for x in (0, 1, 2) for y in (0, 1) for z in (0, 1)), (0, 2, 0, "c"), (1, 2, 0, "s"), (3, 0, 0, "b"))
BARRELS = goods((0, 0, 0, "b"), (1, 0, 0, "b"), (0, 0, 1, "b"), (1, 1, 0, "l"), (0, 1, 0, "b"))
ALL = {"hut": hut(), "sledge": sledge(), "light": recipe("object", light={(0, 0, 0): torch()}), "ship": ship(), "planks": planks(), "warehouse": warehouse(), "church": church(), "lighthouse": lighthouse(), "crane": crane(), "boat": boat(), "racks": racks(),
       "lamp": lamp(), "footbridge": footbridge(), "floe": floe(), "crates": CRATES, "stack": STACK, "barrels": BARRELS,
       "house-white": gabled(3, 4, 7, CREAM, 1), "house-orange": gabled(3, 4, 8, ORANGE, -1, hoist=True), "house-slate": gabled(2, 4, 7, SLATE, 1),
       "house-ochre": gabled(3, 5, 8, OCHRE, -1), "house-spawn": gabled(5, 5, 7, CREAM, 2, open_door=1)}
