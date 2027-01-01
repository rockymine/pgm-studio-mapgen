"""What Gallowglass builds block by block: a white tower house in its curtain wall, a weaving hall, a dye house and thatched crofts.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks of white wool in a part named `cloth` are painted
in the team's colour by a rule of the spec."""
import math

HARL, HARL_ROUGH, QUOIN, BRICK, CHISEL = (155, 0), (1, 4), (98, 0), (98, 0), (98, 3)
COBBLE, MOSSY, WALL, SLAB, SLAB_HIGH = (4, 0), (48, 0), (139, 0), (44, 5), (44, 13)
OAK, DARK, LOG, LYING_X, LYING_Z = (5, 1), (5, 5), (17, 1), (17, 5), (17, 9)
FENCE, BARS, GLASS, CLOTH, STRAW = (188, 0), (101, 0), (160, 7), (35, 0), (170, 0)
ROOF, STONE_STAIR, COBBLE_STAIR, WOOD_STAIR = 114, 109, 67, 134                              # nether brick, stone brick, cobble, spruce
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down
CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"  # the heads over the signs
THATCH, THATCH_BLOCK = 135, (5, 2)                                                                                # birch stairs read as old straw
RED_BRICK, RED_SLAB, TORCH = (112, 0), (44, 6), 50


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


def shifted(blocks, x, y, z):
    return {(a + x, b + y, c + z): block for (a, b, c), block in blocks.items()}


def flag(into, pole, x, y, z, tall=5, way=1):
    """A flag four long that waves along x, or against it, from a pole which stands at y."""
    for up in range(tall):
        pole[x, y + up, z] = FENCE
    for n, (drop, dz) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        for h in range(3 if n < 3 else 2):
            for at in {0: (0,), 1: (0, 1), 2: (1,), 3: (1, 0)}[n]:
                into[x + way * (1 + n), y + tall - 1 - h - (drop if n < 3 else 0), z + at] = CLOTH


def banner(into, white, top, low, place):
    """A hanging banner three wide, a white stripe between two of the team's colour, its middle cut short. `place` turns a step across into x and z."""
    for a in (-1, 0, 1):
        x, z = place(a)
        for y in range(low + (a == 0), top + 1):
            (into if a else white)[x, y, z] = CLOTH


def cone(r, base, high, into, x=0, z=0):
    """A steep round roof with a knob, wider by one than the drum under it."""
    for y in range(high):
        reach = (r + 1.2) * (1 - y / high) + .2
        inner = (r + 1.2) * (1 - (y + 1.6) / high) + .2
        for dx in range(-r - 2, r + 3):
            for dz in range(-r - 2, r + 3):
                far = math.hypot(dx, dz)
                if inner - .6 < far <= reach:
                    into[x + dx, base + y, z + dz] = RED_BRICK
    into[x, base + high - 1, z] = into[x, base + high, z] = RED_BRICK
    into[x, base + high + 1, z] = (113, 0)


def drum(r, tall, stone, x=0, z=0, foot=0, block=HARL):
    """A round tower wall."""
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            if r - .75 < math.hypot(dx, dz) <= r + .35:
                for y in range(foot, tall):
                    stone[x + dx, y, z + dz] = COBBLE if y < 1 else block


def gable_roof(w, front, back, base, wall, roof, stepped=True, tile=ROOF, ridge=RED_BRICK, cap=RED_SLAB, wall_block=HARL, eave=1):
    """A gable roof along z; `stepped` ends it in crow steps of stone, which stand over the tiles."""
    for x in range(-w - eave, w + eave + 1):
        h = w + eave - abs(x)
        for z in range(front, back + 1):
            end = z in (front, back)
            if end and stepped:
                if abs(x) <= w:
                    for y in range(base, base + h + 1):
                        wall[x, y, z] = wall_block
                    wall[x, base + h + 1, z] = QUOIN
                    if x % 2 == 0:
                        wall[x, base + h + 2, z] = SLAB
                continue
            if x:
                roof[x, base + h, z] = (tile, EAST if x < 0 else WEST)
            else:
                roof[x, base + h, z], roof[x, base + h + 1, z] = ridge, cap
            if end:
                for y in range(base, base + h):
                    if abs(x) <= w:
                        wall[x, y, z] = wall_block


def tower_house():
    """The keep a team spawns in: four storeys of white harl, stepped gables and a round turret hung on each corner."""
    w, front, back, tall = 6, -5, 5, 19
    wall, frame, glass, roof, floor, cloth, inside = {}, {}, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(front, back + 1):
            if abs(x) == w or z in (front, back):
                for y in range(tall):
                    wall[x, y, z] = COBBLE if y == 0 else HARL
                for y in (6, 12, 18):
                    frame[x, y, z] = QUOIN
            else:
                for y in (6, 12):
                    floor[x, y, z] = OAK
    for x in (-w, w):
        for z in (front, back):
            for y in range(tall):
                frame[x, y, z] = QUOIN
                if y % 4 < 2:
                    frame[x - (1 if x > 0 else -1), y, z] = QUOIN
                else:
                    frame[x, y, z - (1 if z > 0 else -1)] = QUOIN
    for y in (8, 9, 14, 15):
        for x, z in ((-3, front), (0, front), (3, front), (-3, back), (3, back), (-w, -2), (-w, 2), (w, -2), (w, 2)):
            wall.pop((x, y, z), None)
            glass[x, y, z] = GLASS
            if y in (8, 14):
                frame[x, y - 1, z] = QUOIN
            else:
                frame[x, y + 1, z] = QUOIN
    for y, block in ((7, SLAB_HIGH), (10, SLAB), (13, SLAB_HIGH), (16, SLAB)):
        for x, z in ((-3, front - 1), (0, front - 1), (3, front - 1), (-3, back + 1), (3, back + 1), (-w - 1, -2), (-w - 1, 2), (w + 1, -2), (w + 1, 2)):
            frame[x, y, z] = block
    for y in (2, 3):
        for x, z in ((-w, -1), (w, -1), (-w, 2), (w, 2)):
            wall.pop((x, y, z), None)
            glass[x, y, z] = GLASS
    for x in range(-1, 2):                                                                  # the door, under an arch of stone
        for y in range(4):
            wall.pop((x, y, front), None)
    for side in (-1, 1):
        for y in range(5):
            frame[side * 2, y, front] = QUOIN
        frame[side, 3, front] = (STONE_STAIR, (EAST if side > 0 else WEST) + 4)
        frame[side, 4, front] = QUOIN
    frame[0, 4, front] = CHISEL
    for side in (-1, 1):                                                                    # a banner each side of the door
        for y in range(5, 11):
            cloth[side * 5 - side, y, front - 1] = CLOTH
        frame[side * 4, 11, front - 1] = LYING_Z
    gable = {}
    turned_roof, turned_gable = {}, {}
    gable_roof(5, -w, w, tall, turned_gable, turned_roof, eave=0)
    for (x, y, z), block in turned_gable.items():
        gable[z, y, x] = block
    for (x, y, z), block in turned_roof.items():
        roof[z, y, x] = (block[0], {EAST: SOUTH, WEST: NORTH}[block[1]]) if block[0] == ROOF else block
    for x in (-w, w):
        for z in (front, back):
            top = {}
            for y, r in ((13, 1), (14, 2)):
                for dx in range(-3, 4):
                    for dz in range(-3, 4):
                        if math.hypot(dx, dz) <= r + .3 and (abs(x + dx) > w or abs(z + dz) > -front):
                            top[x + dx, y, z + dz] = QUOIN
            drum(2, 21, top, x, z, 15)
            for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 0), (-2, 0), (0, 2), (0, -2)):
                if (x + dx, 17, z + dz) in top and (abs(x + dx) > w or abs(z + dz) > -front):
                    top[x + dx, 17, z + dz] = top[x + dx, 18, z + dz] = GLASS
            frame |= top
            cone(2, 21, 7, roof, x, z)
            flag(cloth, frame, x, 29, z, 5, 1 if x > 0 else -1)
    for y in range(tall, tall + 9):                                                         # one stack on each gable, in rough stone
        for z in (0, 1):
            frame[-w, y, z] = frame[w, y, z] = COBBLE
    for z in (0, 1):
        frame[-w, tall + 9, z] = frame[w, tall + 9, z] = WALL
    inside |= {(side * 5, y, z): (47, 0) for side in (-1, 1) for y in (0, 1, 2) for z in (0,)}
    inside |= {(x, y, 4): QUOIN for x in (-1, 0, 1) for y in range(6)} | {(0, 0, 4): (61, 2), (0, 1, 4): BARS}
    inside |= {(side * 2, 3, 4): (TORCH, 4) for side in (-1, 1)} | {(side * 5, 4, -3): (TORCH, 1 if side < 0 else 2) for side in (-1, 1)}
    inside |= {(side * 3, 0, z): (WOOD_STAIR, EAST if side > 0 else WEST) for side in (-1, 1) for z in (1, 2)}
    return recipe("house", inside=inside, floor=floor, wall=wall | gable, glass=glass, cloth=cloth, roof=roof, frame=frame)


def merlons(along, at, base, into, axis, out):
    """A parapet with teeth two long on a wall's outer edge."""
    for a in along:
        place = (a, base, at) if axis == "x" else (at, base, a)
        into[place] = BRICK
        if a % 4 < 2:
            into[place[0], base + 1, place[2]] = BRICK
            into[place[0], base + 2, place[2]] = SLAB


def curtain(w=19, front=0, back=47, tall=6, posterns=((-1, 5), (1, 9))):
    """The curtain wall with its walk, a gatehouse of two drums and a round tower on each back corner. x 0, z 0 is the middle of its gate."""
    stone, walk, trim, roof, wood, cloth, light = {}, {}, {}, {}, {}, {}, {}
    course = lambda x, y, z: MOSSY if y < 2 and (x * 7 + z * 5 + y * 3) % 6 == 0 else COBBLE if y == 0 else (98, 2) if (x * 3 + y * 5 + z * 7) % 23 == 0 else BRICK
    for z in range(front, back + 1):
        for side in (-1, 1):
            for y in range(tall):
                stone[side * w, y, z] = course(w, y, z)
                if z % 6 == 3:
                    stone[side * (w - 1), y, z] = COBBLE
            for x in (w - 1, w - 2):
                walk[side * x, tall - 1, z] = DARK
            trim[side * (w + 1), tall - 1, z] = (STONE_STAIR, (WEST if side > 0 else EAST) + 4)
            if z % 6 == 0:
                wood[side * (w - 2), tall - 2, z] = LYING_X
    for side in (-1, 1):
        merlons(range(front, back + 1), side * (w + 1), tall, trim, "z", side)
    for x in range(-w, w + 1):
        for z, out in ((front, -1), (back, 1)):
            if z == front and abs(x) < 4:
                continue
            for y in range(tall):
                stone[x, y, z] = course(x, y, z)
            for dz in (1, 2):
                walk[x, tall - 1, z - out * dz] = DARK
            trim[x, tall - 1, z + out] = (STONE_STAIR, (SOUTH if out < 0 else NORTH) + 4)
        merlons([x], back + 1, tall, trim, "x", 1)
        if abs(x) > 8:
            merlons([x], front - 1, tall, trim, "x", -1)
    for side in (-1, 1):                                                                    # the gatehouse drums
        cx = side * 7
        for (x, y, z) in [p for p in {**walk, **trim} if math.hypot(p[0] - cx, p[2]) < 4.4]:
            walk.pop((x, y, z), None)
            trim.pop((x, y, z), None)
        drum(4, 13, stone, cx, 0, 0, BRICK)
        for y, r in ((12, 5),):
            for dx in range(-6, 7):
                for dz in range(-6, 7):
                    if 4.2 < math.hypot(dx, dz) <= r + .3:
                        stone[cx + dx, y, dz] = BRICK
        cone(4, 13, 10, roof, cx, 0)
        flag(cloth, trim, cx, 24, 0, 6)
        for y in (4, 5, 9, 10):
            for dx, dz in ((0, -4), (side * 3, -3), (side * 4, 0)):
                if (cx + dx, y, dz) in stone:
                    stone[cx + dx, y, dz] = BARS
        for y in range(3):                                                                  # a way into each drum from the yard
            stone.pop((cx, y, 4), None)
        for y in range(3, 9):
            cloth[cx, y, -5] = CLOTH
        trim[cx, 9, -5] = LYING_Z
        light[side * 3, 3, -3] = (TORCH, 4)
    for x in range(-3, 4):                                                                  # the chamber over the way in
        for z in range(-2, 4):
            for y in range(5, 11):
                if z in (-2, 3) or y in (5, 10):
                    stone[x, y, z] = BRICK
        for z in (-2, 3):
            stone[x, 11, z] = BRICK
            if x % 2:
                stone[x, 12, z] = SLAB
    for x in (-2, 0, 2):
        for z in (-2, 3):
            stone[x, 7, z] = stone[x, 8, z] = BARS
    for side in (-1, 1):
        for z in range(-2, 4):
            for y in range(5):
                stone[side * 3, y, z] = BRICK
        for z in (-2, 3):
            trim[side * 2, 4, z] = (STONE_STAIR, (EAST if side > 0 else WEST) + 4)
    for x in range(-2, 3):
        trim[x, 4, 0] = BARS                                                                # the portcullis hangs up in its slot
        if x % 2 == 0:
            trim[x, 3, 0] = BARS
    for side in (-1, 1):                                                                    # towers on the back corners
        cx, cz = side * w, back
        for (x, y, z) in [p for p in {**walk, **trim, **wood} if math.hypot(p[0] - cx, p[2] - cz) < 4.4]:
            for part in (walk, trim, wood):
                part.pop((x, y, z), None)
        drum(4, 11, stone, cx, cz, 0, BRICK)
        cone(4, 11, 9, roof, cx, cz)
        flag(cloth, trim, cx, 21, cz, 6)
        for y in (7, 8):
            for dx, dz in ((0, 4), (side * 4, 0), (-side * 3, 3)):
                if (cx + dx, y, cz + dz) in stone:
                    stone[cx + dx, y, cz + dz] = BARS
        for y in range(3):
            stone.pop((cx - side * 3, y, cz - 3), None)
            stone.pop((cx - side * 2, y, cz - 3), None)
        inner = [(x, z) for x in range(-3, 4) for z in range(-3, 4) if math.hypot(x, z) < 3.25]
        for x, z in inner:                                                                  # a guard room at the height of the walk, a store below it
            walk[cx + x, tall - 1, cz + z] = OAK if (x + z) % 2 else DARK
        for x, z in ((-side, -4), (-side * 2, -3), (-side * 4, -1), (-side * 3, -2)):
            walk[cx + x, tall - 1, cz + z] = DARK
            for y in (tall, tall + 1):
                stone.pop((cx + x, y, cz + z), None)
        for y in range(tall):
            wood[cx, y, cz + 3] = (65, 2)
        walk.pop((cx, tall - 1, cz + 3))
        wood |= {(cx + side * a, y, cz + z): block for a, y, z, block in (
            (2, 0, 0, LOG), (2, 0, 1, LOG), (2, 1, 0, (126, 1)), (2, 1, 1, (126, 1)), (2, 0, -1, STRAW), (2, 1, -1, STRAW), (1, 0, -2, STRAW), (0, 0, 0, FENCE), (0, 1, 0, (TORCH, 5)),
            (2, tall, 0, (58, 0)), (2, tall, 1, (47, 0)), (2, tall + 1, 1, (47, 0)), (1, tall, -2, (WOOD_STAIR, NORTH)), (0, tall, -2, (WOOD_STAIR, NORTH)), (0, tall, 0, FENCE), (0, tall + 1, 0, (TORCH, 5)))}
    for side in (-1, 1):                                                                    # what the gatehouse keeps: bolts, casks and bedding
        cx = side * 7
        for x in range(-3, 4):
            for z in range(-3, 4):
                if math.hypot(x, z) < 3.25:
                    walk[cx + x, 4, z] = DARK
        wood |= {(cx + side * a, y, z): block for a, y, z, block in (
            (2, 0, 0, LOG), (2, 0, -1, LOG), (2, 1, 0, (126, 1)), (2, 1, -1, (126, 1)), (0, 0, -2, STRAW), (1, 0, -2, STRAW), (0, 1, -2, STRAW), (-2, 0, 0, (145, 1)), (-2, 0, 1, (58, 0)), (2, 0, 1, FENCE), (2, 1, 1, (TORCH, 5)))}
    for side in (-1, 1):                                                                    # long banners down the inside of the back wall
        for x in (6, 7, 11, 12):
            for y in range(1, 5):
                cloth[side * x, y, back - 1] = CLOTH
    white = {}
    for side in (-1, 1):                                                                    # flags on the teeth, banners down the outer faces of walls and towers
        for z in (17, 25, 33):
            flag(cloth, trim, side * (w + 1), tall + 1, z, 5, -side)
            banner(cloth, white, tall - 2, 0, lambda a: (side * (w + 1), z + a - 4))
        flag(cloth, trim, side * 8, tall + 1, back + 1, 5, side)
        banner(cloth, white, 8, 2, lambda a: (side * (w + 5), back + a))
        banner(cloth, white, 8, 2, lambda a: (side * w + a, back + 5))
    for x in (-9, 0, 9):
        banner(cloth, white, tall - 2, 0, lambda a: (x + a, back + 1))
    for side, z in posterns:                                                                # a gate toward each lane
        for dz in range(-2, 3):
            for y in range(4):
                for x in (w - 1, w):
                    stone.pop((side * x, y, z + dz), None)
        for dz in (-3, 3):
            for y in range(tall + 2):
                stone[side * w, y, z + dz] = stone[side * (w + 1), y, z + dz] = COBBLE if y < 1 else QUOIN
        for dz in (-2, 2):
            trim[side * w, 3, z + dz] = (STONE_STAIR, (SOUTH if dz > 0 else NORTH) + 4)
        light[side * (w - 1), 3, z - 3] = (TORCH, 2 if side > 0 else 1)
        light[side * (w - 1), 3, z + 3] = (TORCH, 2 if side > 0 else 1)
    for side in (-1, 1):                                                                    # a flight up to the walk on each side
        for step in range(tall):
            z = 28 - step
            for x in (w - 1, w - 2):
                for y in range(step):
                    wood[side * x, y, z] = COBBLE
                wood[side * x, step, z] = (COBBLE_STAIR, NORTH)
                walk.pop((side * x, tall - 1, z), None)
                for y in range(step + 1, tall):
                    stone.pop((side * x, y, z), None)
    return recipe("object", stone=stone, walk=walk, wood=wood, roof=roof, white=white, cloth=cloth, light=light, trim=trim)


def dressed_wall():
    """What a defence wall wears on both faces: piers under slabs of dark oak, a beam along its top, cloth between the piers. z 0 and 1 are the wall itself."""
    pier, beam, cloth, white = {}, {}, {}, {}
    for z, out in ((-1, -1), (2, 1)):
        for x in range(-7, 8):
            beam[x, 2, z] = LYING_X
        for x in (-7, -3, 3, 7):
            pier |= {(x, 0, z): COBBLE, (x, 1, z): QUOIN, (x, 2, z): CHISEL}
        for x in range(-2, 3):
            (white if x == 0 else cloth)[x, 1, z] = CLOTH
            if x in (-2, 2):
                cloth[x, 0, z] = CLOTH
    for x in (-7, -3, 3, 7):
        beam |= {(x, 3, z): (126, 5) for z in range(-1, 3)}
    return recipe("object", pier=pier, beam=beam, cloth=cloth, white=white)


def bridge(long=14, drop=4, wide=2):
    """A stone bridge along x that comes down from the castle at x 0 to a lane at `long`; y 0 is the lane's ground course."""
    deck, rail, arch = {}, {}, {}
    high = [round(drop * (1 - max(0, min(1, (x + .5) / long)))) for x in range(-2, long + 2)]
    for x, h in zip(range(-2, long + 2), high):
        after = high[min(len(high) - 1, x + 3)]
        for z in range(-wide, wide + 1):
            deck[x, h, z] = (STONE_STAIR, WEST) if high[max(0, x + 1)] > h else QUOIN if abs(z) == wide else (1, 6)
            deck[x, h - 1, z] = BRICK
        for z in (-wide - 1, wide + 1):
            for y in range(h - 1, h + 1):
                deck[x, y, z] = BRICK
            if x < long - 2:
                rail[x, h + 1, z] = WALL
                if x % 8 == 4:
                    rail[x, h + 2, z] = (TORCH, 5)
        t = (x + .5) / long
        if 0 <= t <= 1:                                                                     # one round arch under it
            under = round(-6 + 6.5 * math.sin(math.pi * t))
            for z in range(-wide - 1, wide + 2):
                for y in range(min(under, h - 2), h - 1):
                    arch[x, y, z] = COBBLE if (x + y + z) % 5 else MOSSY
    return recipe("bridge", arch=arch, deck=deck, rail=rail)


def room_shell(w, d, tall, openings):
    """Walls of white harl on a cobble foot with stone posts, windows between them and a gate three wide in front."""
    wall, frame, glass = {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = COBBLE if y == 0 else HARL
                frame[x, tall, z] = LYING_Z if abs(x) == w else LYING_X
    for x in (-w, w):
        for z in (-d, d):
            for y in range(tall + 1):
                frame[x, y, z] = LOG if y else COBBLE
    for x, z in openings:
        for y in (2, 3):
            wall.pop((x, y, z), None)
            glass[x, y, z] = GLASS
        frame[x, 1, z] = OAK
    for x in range(-1, 2):
        for y in range(3):
            wall.pop((x, y, -d), None)
    for side in (-1, 1):
        for y in range(tall):
            frame[side * 2, y, -d] = LOG if y else COBBLE
        frame[side, 3, -d] = (WOOD_STAIR, (EAST if side > 0 else WEST) + 4)
    return wall, frame, glass


def weaving_hall():
    """A wool room 11 by 11: looms along the walls, cloth hung from the beams, a long roof with a hoist over the door."""
    w = d = 5
    wall, frame, glass = room_shell(w, d, 5, [(-w, -2), (-w, 2), (w, -2), (w, 2), (-2, d), (2, d), (-3, -d), (3, -d)])
    roof, gable, cloth, loom = {}, {}, {}, {}
    gable_roof(w, -d, d, 5, gable, roof, stepped=False)
    for (x, y, z), block in list(roof.items()):                                             # the tiles reach one past each gable
        if abs(z) == d:
            roof[x, y, z + (1 if z > 0 else -1)] = block
    for z in (-d, d):                                                                       # timber in the gable
        for y in range(6, 11):
            frame[0, y, z] = LOG
        for x in range(-3, 4):
            frame[x, 8, z] = LYING_X
        for x in (-2, 2):
            frame[x, 6, z] = frame[x, 7, z] = LOG
    for z in range(-d - 3, -d):
        frame[0, 10, z] = LYING_Z
    for y in range(7, 10):
        loom[0, y, -d - 3] = FENCE
    cloth[0, 6, -d - 3] = CLOTH
    for z in (-2, 2):                                                                       # beams, and lengths of cloth over them
        for x in range(-w + 1, w):
            frame[x, 5, z] = LYING_X
        for x in (-3, -2, 2, 3):
            cloth[x, 4, z] = CLOTH
    for side in (-1, 1):                                                                    # upright looms: a frame, a warp and the finished cloth
        for z in (-1, 1):
            loom[side * 4, 0, z] = loom[side * 4, 1, z] = FENCE
        cloth[side * 4, 0, 0] = CLOTH
        loom[side * 4, 1, 0] = (102, 0)
        loom[side * 4, 2, 0] = (126, 1)
        loom[side * 4, 2, -1] = loom[side * 4, 2, 1] = (126, 1)
    for side in (-1, 1):
        loom[side * 2, 3, 4] = (TORCH, 4)
    return recipe("house", wall=wall | gable, glass=glass, roof=roof, loom=loom, cloth=cloth, frame=frame)


def dye_house():
    """A wool room 11 by 11: a tall hipped roof with a louvre, vats of dye in two rows and a chimney of cobble."""
    w = d = 5
    wall, frame, glass = room_shell(w, d, 4, [(-w, 0), (w, 0), (-w, -2), (w, -2), (-w, 2), (0, d), (-3, -d), (3, -d)])
    roof, vat, cloth, stack = {}, {}, {}, {}
    for up in range(5):
        r = w + 1 - up
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if max(abs(x), abs(z)) == r:
                    way = (SOUTH if z < 0 else NORTH) if abs(z) == r else (EAST if x < 0 else WEST)
                    roof[x, 4 + up, z] = (ROOF, way)
    for x in range(-1, 2):                                                                  # the louvre that lets the steam out
        for z in range(-1, 2):
            for y in (9, 10):
                if abs(x) == 1 and abs(z) == 1:
                    frame[x, y, z] = LOG
            roof[x, 11, z] = RED_BRICK if (x, z) == (0, 0) else (ROOF, (SOUTH if z < 0 else NORTH) if z else (EAST if x < 0 else WEST))
    roof[0, 12, 0] = RED_SLAB
    for x, z, dye in ((-4, -2, 11), (-4, 1, 14), (4, -2, 4), (4, 1, 13)):                    # a vat two long, its dye a pane of colour
        for dz in (0, 1):
            vat[x, 0, z + dz] = (159, dye)
            vat[x, 1, z + dz] = (171, dye)
        for dz in (-1, 2):
            vat[x, 0, z + dz] = (WOOD_STAIR, SOUTH if dz < 0 else NORTH)
    for z in (-3, 0, 3):
        for x in range(-w + 1, w):
            frame[x, 4, z] = LYING_X
        for x in (-2, 2):
            cloth[x, 3, z] = CLOTH
    for y in range(12):
        for x in (3, 4):
            stack[x, y, d] = stack[x, y, d - 1] = COBBLE if (x + y * 3) % 5 else MOSSY
    stack[3, 0, d - 1] = (61, 2)
    for x in (3, 4):
        stack[x, 12, d] = stack[x, 12, d - 1] = WALL
    vat[-2, 2, 4] = (TORCH, 4)
    return recipe("house", wall=wall, glass=glass, roof=roof, vat=vat, cloth=cloth, frame=frame, stack=stack)


def croft(w=3, d=5, byre=False):
    """A low croft of field stone with round corners under straw, its ropes weighted with stones."""
    wall, straw, inside, frame = {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if (abs(x) == w or abs(z) == d) and not (abs(x) == w and abs(z) == d):
                for y in range(3):
                    wall[x, y, z] = MOSSY if (x * 3 + z * 7 + y) % 5 == 0 else COBBLE
    for x in (-w + 1, w - 1):
        for z in (-d + 1, d - 1):
            for y in range(3):
                wall[x, y, z] = COBBLE
    for x in range(-w - 1, w + 2):                                                          # a hipped roof of straw, laid in stairs
        for z in range(-d - 1, d + 2):
            hip = min(w + 1 - abs(x), d + 1 - abs(z))
            long_side = w + 1 - abs(x) <= d + 1 - abs(z)
            way = (EAST if x < 0 else WEST) if long_side else (SOUTH if z < 0 else NORTH)
            packed = (x * 13 + z * 29 + x * z * 5) % 10 < 3                                 # three in ten are full blocks, so the straw looks laid by hand
            straw[x, 2 + hip - (hip == w + 1), z] = (THATCH_BLOCK if packed else (THATCH, way)) if hip <= w else (170, 4)
            if hip == w + 1:
                straw[x, 2 + hip, z] = (126, 2)
    for z in (-2, 2):                                                                       # ropes down the straw, a stone on each end
        for side in (-1, 1):
            frame[side * (w + 1), 1, z] = WALL
    for y in range(2):
        for z in (0,):
            wall.pop((-w, y, z), None)
            wall.pop((-w, y, z + 1), None)
    frame[-w, 2, 0] = frame[-w, 2, 1] = LYING_Z
    for z in (-2, 3):
        wall[w, 1, z] = GLASS
    if byre:
        inside |= {(x, 0, 3): (107, 0) for x in (-1, 0, 1)} | {(x, y, 4): STRAW for x in (0, 1) for y in (0, 1)}
    inside |= {(0, 0, -3): (61, 3), (1, 0, -3): (17, 1), (2, 0, 0): (WOOD_STAIR, EAST), (2, 0, 1): (WOOD_STAIR, EAST), (1, 1, -4 + 1): (TORCH, 5)}
    for y in range(3, 9):
        frame[0, y, -d + 1] = COBBLE
    frame[0, 9, -d + 1] = WALL
    return recipe("house", wall=wall, inside=inside, straw=straw, frame=frame)


def smithy():
    """An open forge against the wall of the yard: four posts, a lean roof, a hearth, an anvil and a trough."""
    post, roof, hearth = {}, {}, {}
    for x in (0, 6):
        for z, tall in ((0, 3), (4, 5)):
            for y in range(tall):
                post[x, y, z] = LOG
    for z in range(-1, 6):
        h = 3 + (z + 1) // 2
        for x in range(-1, 8):
            roof[x, h, z] = (112, 0) if (z + 1) % 2 else (44, 6)
        for x in (0, 6):
            post.setdefault((x, h - 1, z), LYING_Z)
    for x in (4, 5):
        for y in range(9):
            hearth[x, y, 5] = COBBLE if (x + y) % 4 else MOSSY
        hearth[x, 0, 4] = COBBLE
        hearth[x, 1, 4] = (87, 0)
        hearth[x, 2, 4] = (51, 0)
    hearth[4, 9, 5] = hearth[5, 9, 5] = WALL
    hearth[2, 0, 2] = (145, 1)
    hearth[1, 0, 4] = (118, 3)
    hearth[2, 0, 4] = (58, 0)
    return recipe("object", roof=roof, post=post, hearth=hearth)


def stable():
    """Three stalls under a pitched roof of straw, its back boarded and its gables closed."""
    post, roof, inside = {}, {}, {}
    for x in (0, 3, 6, 9):
        for z in (0, 4):
            post |= {(x, y, z): LOG for y in range(3)}
        post |= {(x, y, z): FENCE for y in (0, 1) for z in range(1, 4)}
    for x in range(10):
        for y in range(3):
            post.setdefault((x, y, 4), OAK)
        post[x, 3, 0] = post[x, 3, 4] = LYING_X
    for x in (0, 9):
        post |= {(x, y, z): OAK for y in range(3) for z in range(1, 4)} | {(x, 3, z): LYING_Z for z in range(1, 4)} | {(x, 4, z): OAK for z in range(1, 4)}
    for x in range(-1, 11):
        for up in range(3):
            roof[x, 3 + up, up - 1], roof[x, 3 + up, 5 - up] = (THATCH, SOUTH), (THATCH, NORTH)
        roof[x, 5, 2], roof[x, 6, 2] = (170, 4), (126, 2)
    for x in (1, 4, 7):
        inside |= {(x, 0, 3): STRAW, (x + 1, 0, 3): (118, 3), (x, 0, 0): (107, 0), (x + 1, 0, 0): (107, 0)}
    return recipe("object", roof=roof, inside=inside, post=post)


def well():
    ring = {(x, 0, z): COBBLE for x in (-1, 0, 1) for z in (-1, 0, 1) if (x, z) != (0, 0)}
    ring |= {(x, y, 0): FENCE for x in (-1, 1) for y in (1, 2)} | {(0, 2, 0): FENCE, (0, 0, 0): (118, 3)}
    roof = {(x, 3, z): (ROOF, SOUTH if z < 0 else NORTH) for x in (-1, 0, 1) for z in (-1, 1)} | {(x, 3, 0): RED_BRICK for x in (-1, 0, 1)}
    return recipe("object", ring=ring, roof=roof)


def rack(long=6):
    """Lengths of cloth hung out to dry."""
    post = {(x, y, 0): FENCE for x in (0, long) for y in range(3)} | {(x, 3, 0): (126, 1) for x in range(long + 1)}
    cloth = {(x, y, 0): CLOTH for x in range(1, long) for y in (1, 2) if x % 3}
    return recipe("object", post=post, cloth=cloth)


def bales():
    bag = {(x, 0, z): (35, 0) for x in (0, 1) for z in (0, 1)} | {(2, 0, 0): (35, 8), (0, 1, 0): (35, 8), (1, 1, 0): (35, 0)}
    return recipe("object", bag=bag, cord={(3, 0, 0): LYING_Z, (3, 0, 1): LYING_Z})


def cart():
    body = {(x, 1, z): OAK for x in range(4) for z in (0, 1, 2)} | {(x, 2, z): (188, 0) for x in range(4) for z in (0, 2)}
    wheel = {(1, 0, z): (17, 13) for z in (0, 2)} | {(2, 0, z): (17, 13) for z in (0, 2)}
    shaft = {(x, 1, 1): FENCE for x in (4, 5)}
    return recipe("object", body=body, wheel=wheel, shaft=shaft, load={(1, 2, 1): STRAW, (2, 2, 1): STRAW, (0, 2, 1): STRAW, (1, 3, 1): STRAW})


def stones():
    """A ring of standing stones, two of them still joined by a lintel."""
    rock = {}
    for n in range(7):
        a = math.tau * n / 7 + .3
        x, z = round(4.6 * math.cos(a)), round(3.6 * math.sin(a))
        for y in range((4, 3, 4, 2, 4, 3, 1)[n]):
            rock[x, y, z] = (1, 5) if (n + y) % 3 else COBBLE
            if n % 2 == 0:
                rock[x + (1 if x < 0 else -1), y, z] = (1, 5) if y % 2 else (1, 0)
    return recipe("object", rock=rock)


def pen(wide=7, deep=5):
    """A fold of dry stone."""
    ring = {(x, 0, z): WALL if (x + z) % 4 else COBBLE for x in range(wide) for z in range(deep) if x in (0, wide - 1) or z in (0, deep - 1)}
    for x in (3, 4):
        ring.pop((x, 0, 0))
    return recipe("object", ring=ring, hay={(1, 0, deep - 2): STRAW})


def broch():
    """The island of those who watch, about the block they stand on: heather, birches and pines round a broken round tower, a fire and a cart track to its door."""
    rock, turf, stone, fire, wood, leaf, bloom = {}, {}, {}, {}, {}, {}, {}
    mid = 4
    high = lambda x, z: max(0, round(2.6 * math.exp(-((x - mid - 7) ** 2 + (z + 6) ** 2) / 22) + 1.8 * math.exp(-((x - mid - 6) ** 2 + (z - 8) ** 2) / 16)))
    for y in range(15):
        for x in range(-12, 24):
            for z in range(-15, 16):
                dx = x - mid
                way = math.atan2(z, dx)
                r = 13 * (1 - (y / 15) ** 1.6) * (1 + .1 * math.sin(3 * way + 1) + .05 * math.sin(5 * way))
                if math.hypot(dx, z) <= r:
                    rock[x, -y, z] = (3, 0) if y < 3 else (1, 5) if (x + 2 * y + z // 2) % 7 < 3 else (159, 9) if (x + 2 * y + z // 2) % 7 < 5 else (1, 0)
                    if y == 0:
                        top = high(x, z)
                        rock |= {(x, up, z): (3, 0) for up in range(top)}
                        turf[x, top, z] = (2, 0)
    ground = {(x, z): y for x, y, z in turf}
    track = lambda x, z: (abs(z) < 2 and -2 < x < 8) or math.hypot(x, z) < 1.6
    for (x, z), y in ground.items():
        if track(x, z):
            turf[x, y, z] = (3, 1) if (x * 5 + z * 3) % 4 else (13, 0)
    for a in range(240):                                                                    # the tower, its door toward the pad and its wall highest at the back
        t = math.tau * a / 240
        x, z = round(4 * math.cos(t)) + 11, round(4 * math.sin(t))
        if abs(z) < 2 and x < 11:
            continue
        for y in range(1, 7 + round(3 * math.cos(t - .7))):
            stone[x, y, z] = MOSSY if (x + y * 2 + z) % 5 == 0 else COBBLE
    for z in (-2, 2):
        stone |= {(7, y, z): QUOIN for y in range(1, 4)}
    stone |= {(7, 4, z): QUOIN for z in range(-2, 3)} | {(7, 3, -1): (STONE_STAIR, NORTH + 4), (7, 3, 1): (STONE_STAIR, SOUTH + 4)}
    fire |= {(12, 0, 0): (87, 0), (12, 1, 0): (51, 0)} | {(12 + a, 1, b): SLAB for a, b in ((1, 0), (0, 1), (0, -1), (-1, 0))}
    wood |= {(13, 1, 2): LYING_X, (12, 1, 2): LYING_X, (13, 1, -2): (WOOD_STAIR, NORTH), (12, 1, -2): (WOOD_STAIR, NORTH)}

    def birch(x, z, tall, wide):
        foot = ground[x, z]
        wood.update({(x, foot + y, z): (17, 2) for y in range(1, tall + 1)})
        for y in range(-2, 3):
            reach = wide - abs(y - .3) * .75
            for a in range(-3, 4):
                for b in range(-3, 4):
                    if math.hypot(a, b) <= reach and (a, b) != (0, 0) or y > 0 and (a, b) == (0, 0):
                        leaf[x + a, foot + tall + y, z + b] = (18, 6)

    def pine(x, z, tall):
        foot = ground[x, z]
        wood.update({(x, foot + y, z): (17, 1) for y in range(1, tall)})
        for y in range(3, tall + 2):
            reach = (tall + 1.6 - y) * .38 + (.7 if y % 2 else 0)
            for a in range(-4, 5):
                for b in range(-4, 5):
                    if math.hypot(a, b) <= reach and ((a, b) != (0, 0) or y >= tall):
                        leaf[x + a, foot + y, z + b] = (18, 5)

    birch(5, -8, 5, 2.6)
    birch(0, 9, 4, 2.4)
    birch(9, 9, 6, 2.8)
    pine(12, -8, 9)
    pine(4, 10, 7)
    taken = {(x, z) for part in (stone, wood, fire) for x, y, z in part if y < 6}
    for (x, z), y in ground.items():
        if (x, z) in taken or track(x, z) or math.hypot(x - 11, z) < 5:
            continue
        roll = (x * 7919 + z * 104729 + x * z * 31) % 23
        if math.hypot(x, z) > 3 and not (x < -3 and abs(z) < 5):
            if roll < 5:
                bloom[x, y + 1, z] = (38, 2)
            elif roll < 7:
                bloom[x, y + 1, z] = (38, 7)
            elif roll < 12:
                bloom[x, y + 1, z] = (31, 2 if roll % 2 else 1)
    for x, z in ((1, -7), (2, -7), (1, -6), (-3, 7), (-4, 7), (14, 6), (14, 5)):            # low boulders
        if (x, z) in ground:
            bloom.pop((x, ground[x, z] + 1, z), None)
            stone[x, ground[x, z] + 1, z] = (1, 5) if x % 2 else SLAB
    for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        turf[x, 0, z] = (159, 15)
    for x, z in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        turf[x, 0, z] = (159, 0)
    turf[0, 0, 0] = (159, 9)
    built = recipe("object", rock=rock, turf=turf, leaf=leaf, bloom=bloom, stone=stone, fire=fire, wood=wood)
    heads = [(-5, 2, -2), (-5, 2, 3)]
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]})
    return built


def bobbin():
    """The marker over a wool: a bobbin wound with thread in the wool's colour."""
    wood, thread = {}, {}
    for y in (0, 6):
        for x in range(-2, 3):
            for z in range(-2, 3):
                if abs(x) + abs(z) < 4:
                    wood[x, y, z] = OAK if max(abs(x), abs(z)) < 2 else (126, 9 if y else 1)
    wood |= {(0, y, 0): FENCE for y in (-1, 7)}
    for y in range(1, 6):
        for x in range(-2, 3):
            for z in range(-2, 3):
                if math.hypot(x, z) < (1.5 if y in (1, 5) else 2.3):
                    thread[x, y, z] = CLOTH
    return recipe("object", wood=wood, cloth=thread)


def spawn_pad():
    """A carpet of cloth round a light, in the team's colour."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z}, light={(0, 0, 0): (138, 0)})


HEDGE, BOX, GOLD = (18, 5), (18, 4), (161, 4)                                               # leaves that never fall: spruce, oak, acacia


def knot_garden():
    """A garden of clipped hedges 7 by 11: a frame, two diamonds of box with flowers in them and a yew at each corner."""
    hedge, bloom, yew = {}, {}, {}
    for x in range(-3, 4):
        for z in range(-5, 6):
            far = abs(x) + abs(abs(z) - 3)
            if (abs(x) == 3 or abs(z) == 5) and not (x == 0 and abs(z) == 5) and not (z == 0 and x == 3):
                hedge[x, 0, z] = HEDGE
            elif far == 2:
                hedge[x, 0, z] = BOX
            elif far == 1:
                bloom[x, 0, z] = (38, 4) if z < 0 else (38, 6)
            elif far == 0:
                yew[x, 0, z] = yew[x, 1, z] = HEDGE
            elif abs(x) == 2 and abs(z) == 4 and far != 2:
                bloom[x, 0, z] = (38, 3)
    for x in (-3, 3):
        for z in (-5, 5):
            yew |= {(x, y, z): HEDGE for y in range(3)}
    return recipe("object", hedge=hedge, bloom=bloom, yew=yew)


def orchard():
    """Two apple trees on a lawn 7 by 11 in a hedge, with a bench and baskets under them."""
    hedge = {(x, 0, z): HEDGE for x in range(-3, 4) for z in range(-5, 6) if (abs(x) == 3 or abs(z) == 5) and not (z in (-1, 0, 1) and x == -3)}
    crown, trunk = {}, {}
    for z, tall in ((-2, 4), (3, 5)):
        trunk |= {(0, y, z): (17, 0) for y in range(tall)}
        for x in range(-2, 3):
            for y in range(-1, 3):
                for dz in range(-2, 3):
                    if math.sqrt(x * x + (y * 1.3 - .6) ** 2 + dz * dz) <= 2.35:
                        crown[x, tall + y, z + dz] = BOX
    bench = {(2, 0, z): (WOOD_STAIR, EAST) for z in (-1, 0, 1)} | {(-1, 0, 4): (170, 0), (1, 0, 4): (5, 1), (1, 1, 4): (171, 14)}
    return recipe("object", hedge=hedge, crown=crown, trunk=trunk, bench=bench)


def hedge_row(long=7):
    """A clipped hedge along z with a ball at each end."""
    return recipe("object", hedge={(0, 0, z): HEDGE for z in range(long)} | {(0, 1, z): HEDGE for z in (0, long - 1)})


def straw_man(x, z, along):
    """A man of straw on a post, both arms out."""
    dx, dz = (1, 0) if along == "x" else (0, 1)
    return {(x, 0, z): FENCE, (x, 1, z): STRAW, (x, 2, z): STRAW, (x + dx, 2, z + dz): FENCE, (x - dx, 2, z - dz): FENCE, (x, 3, z): (86, 1)}


def archery():
    """A shooting range 18 long: a rail to stand behind, a round target on a trestle before bales, and two men of straw."""
    straw, cloth, post = {}, {}, {}
    for a in range(-1, 2):
        for y in (1, 2, 3):
            far = abs(a) + abs(y - 2)
            (cloth if far == 1 else straw)[17, y, a] = STRAW if far == 2 else CLOTH if far else (159, 4)
        straw |= {(18, y, a): STRAW for y in range(4)}
        if a:
            post[17, 0, a] = FENCE
    straw |= {(18, y, a): STRAW for y in (0, 1) for a in (-2, 2)}
    straw |= straw_man(12, 1, "z") | straw_man(7, 1, "z")
    post |= {(0, 0, z): FENCE for z in (-1, 0, 2)} | {(0, 1, z): (126, 1) for z in (-1, 0, 2)}
    post |= {(-2, 0, -1): LOG, (-2, 1, -1): (126, 1), (-2, 0, 0): (58, 0), (-2, 0, 1): (WOOD_STAIR, WEST), (-2, 0, 2): (WOOD_STAIR, WEST)}
    return recipe("object", straw=straw, post=post, cloth=cloth)


ALL = {"knot-garden": knot_garden(), "orchard": orchard(), "hedge-row": hedge_row(), "archery": archery(), "straw-man": recipe("object", straw=straw_man(0, 0, "x")), "bobbin": bobbin(), "spawn-pad": spawn_pad(), "keep": tower_house(), "curtain": curtain(), "bridge-west": bridge(drop=2), "bridge-east": bridge(drop=2), "weaving-hall": weaving_hall(), "dye-house": dye_house(),
       "dressed-wall": dressed_wall(), "croft": croft(), "croft-long": croft(3, 6, True), "smithy": smithy(), "stable": stable(), "well": well(), "rack": rack(), "bales": bales(), "cart": cart(),
       "stones": stones(), "pen": pen(), "broch": broch()}
