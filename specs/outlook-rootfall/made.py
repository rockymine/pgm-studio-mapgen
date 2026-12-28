"""What Rootfall builds block by block: a fallen giant one can walk through and along, its stump, tree houses, mushrooms and a loggers' camp.

Each answers a recipe. y 0 is the lowest course, and the front of a building looks toward -z."""
import math

BARK, UP, ALONG_X, ALONG_Z = (17, 13), (17, 1), (17, 5), (17, 9)                         # spruce
PLANK, DARK, PALE = (5, 1), (5, 5), (5, 0)
SLAB, FENCE, LEAF, NEEDLE = (126, 1), (188, 0), (18, 4), (18, 5)
SHELF, CAP, STEM = (99, 14), (100, 14), (99, 10)
STAIR, TORCH, LADDER = 134, 50, 65
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                    # what a stair climbs toward; 4 more turns it head down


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


def grain(*at):
    """A number from 0 to 1 that belongs to a place."""
    value = math.sin(sum(part * by for part, by in zip(at, (12.9898, 78.233, 37.719)))) * 43758.5453
    return value - math.floor(value)


def ball(into, x, y, z, reach, block, flat=1.0, loose=.25):
    for dx in range(-math.ceil(reach), math.ceil(reach) + 1):
        for dy in range(-math.ceil(reach), math.ceil(reach) + 1):
            for dz in range(-math.ceil(reach), math.ceil(reach) + 1):
                far = math.sqrt(dx * dx + (dy / flat) ** 2 + dz * dz)
                if far <= reach - loose * reach * grain(x + dx, y + dy, z + dz):
                    into.setdefault((round(x) + dx, round(y) + dy, round(z) + dz), block)


def limb(into, start, end, thick, block=BARK):
    """A branch from one point to another, thinner toward its end."""
    steps = math.ceil(max(abs(a - b) for a, b in zip(start, end)) * 2)
    for n in range(steps + 1):
        at = [a + (b - a) * n / steps for a, b in zip(start, end)]
        reach = thick * (1 - .6 * n / steps)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if abs(dx) + abs(dy) + abs(dz) <= reach:
                        into[round(at[0]) + dx, round(at[1]) + dy, round(at[2]) + dz] = block


# ---------------------------------------------------------------- the fallen giant

FROM, TO, MIDDLE, FOOT, FLOOR = (-20, -16), (34, 36), (7, 10), 14, 20                    # its axis on the board, its anchor, the course of y 0, the ground it lies on
LONG = math.dist(FROM, TO)
AXIS = ((TO[0] - FROM[0]) / LONG, (TO[1] - FROM[1]) / LONG)
DOORS = ((13, 1), (24, -1), (52, 1), (63, -1))                                          # along the trunk, and the side
SKYLIGHTS, DROP = (20, 45, 58), 28


def wide(along):
    return 6.2 - 1.6 * max(0, min(1, along / LONG))


def on_axis(along, side=0):
    return FROM[0] + AXIS[0] * along - AXIS[1] * side, FROM[1] + AXIS[1] * along + AXIS[0] * side


def giant():
    """The trunk with its hollow, doors in its sides, holes in its back and one in its belly over the water."""
    bark, wood, moss, shelf, crown = {}, {}, {}, {}, {}
    put = lambda x, y, z: (x - MIDDLE[0], y - FOOT, z - MIDDLE[1])
    for x in range(-34, 48):
        for z in range(-30, 50):
            along = (x + .5 - FROM[0]) * AXIS[0] + (z + .5 - FROM[1]) * AXIS[1]
            side = -(x + .5 - FROM[0]) * AXIS[1] + (z + .5 - FROM[1]) * AXIS[0]
            reach = wide(along)
            if abs(side) > reach + 1:
                continue
            for y in range(FOOT, 34):
                up = y + .5 - (17.5 + reach)
                far, ragged = math.hypot(side, up), 5 * grain(round(math.atan2(up, side) * 4), 3)
                if not -ragged < along < LONG + ragged or far > reach + .35 * (grain(round(along / 3), round(math.atan2(up, side) * 3)) - .5):
                    continue
                inside = far < reach - 1.9
                if inside and y > FLOOR:
                    continue
                if any(math.hypot(along - at, up + .6) < 2.4 and side * way > 0 and y > FLOOR for at, way in DOORS):
                    continue
                if any(math.hypot(along - at, side) < 2.2 and up > 0 for at in SKYLIGHTS) or (math.hypot(along - DROP, side) < 1.8 and up < 0):
                    continue
                if inside or far < reach - 1:
                    wood[put(x, y, z)] = DARK if grain(round(along / 4), round(side), y) < .3 else PLANK
                else:
                    bark[put(x, y, z)] = BARK
    for at, way in ((3, 1), (34, -1), (68, 1)):                                         # shelves of fungus climb to the back
        for n in range(20):
            along, y = at + 1.35 * n, FLOOR + 1 + n
            reach = wide(along)
            up = y + .5 - (17.5 + reach)
            if up > reach - .4:
                break
            edge = math.sqrt(reach ** 2 - up ** 2) if up > 0 else reach
            x, z = on_axis(along, way * (edge + .9))
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if abs(dx) + abs(dz) < 2 and put(math.floor(x) + dx, y, math.floor(z) + dz) not in wood:
                        shelf[put(math.floor(x) + dx, y, math.floor(z) + dz)] = SHELF
    for n, (at, side) in enumerate(((8, 1), (15, -2), (31, 1), (39, -1), (52, 1), (64, -1))):   # bushes on its back, to hide behind
        x, z = on_axis(at, side)
        top = round(17.5 + 2 * wide(at)) - FOOT
        ball(moss, math.floor(x) - MIDDLE[0], top, math.floor(z) - MIDDLE[1], 1.9, LEAF, .8)
    for x, y, z in list(bark):
        if (x, y + 1, z) not in bark and y > 9 and grain(x // 3, z // 3) < .4:
            moss.setdefault((x, y + 1, z), (171, 13))
    for at, way, rise, reach in ((26, 1, 8, 7), (42, -1, 6, 8), (56, 1, 7, 6)):          # broken boughs
        x, z = on_axis(at, way * 3)
        a, b = on_axis(at + 4, way * (3 + reach))
        limb(bark, put(x, 27, z), put(a, 27 + rise, b), 1.6)
        ball(crown, round(a) - MIDDLE[0], 27 + rise - FOOT, round(b) - MIDDLE[1], 2.6, NEEDLE, .7)
    for angle, rise, reach in ((-62, 1, 13), (-28, 8, 13), (8, 2, 12), (36, 10, 11), (68, 1, 12)):   # the crown, spread over the ground
        x, z = on_axis(LONG - 3, 0)
        turn = math.radians(angle)
        a, b = on_axis(LONG - 3 + reach * math.cos(turn), reach * math.sin(turn))
        limb(bark, put(x, 22, z), put(a, 22 + rise, b), 2)
        for share, size in ((.55, 2.0), (.8, 2.7), (1, 3)):
            ball(crown, round(x + (a - x) * share) - MIDDLE[0], round(22 + rise * share) - FOOT, round(z + (b - z) * share) - MIDDLE[1], size, NEEDLE, .75)
    clean = lambda part: {(round(x), round(y), round(z)): block for (x, y, z), block in part.items() if y >= 0}
    return recipe("object", crown=clean(crown), moss=clean(moss), shelf=clean(shelf), wood=clean(wood), bark=clean(bark))


def stump():
    """What the giant broke off from: a round room with two cracks for doors, and a deck of year rings on top."""
    bark, wood, shelf, light = {}, {}, {}, {}
    for x in range(-13, 14):
        for z in range(-13, 14):
            angle, far = math.atan2(z, x), math.hypot(x, z)
            for y in range(14):
                reach = 8.6 + .8 * math.sin(5 * angle) + 3.4 * math.exp(-y / 1.3) * max(0, math.sin(5 * angle)) ** 2
                if far > reach:
                    continue
                crack = y < 4 and far > 3 and (abs(angle - 2.2) * far < 1.6 or abs(angle + 1.1) * far < 1.6)
                if y < 7 and not crack and not (y < 5 and far < 5.2):
                    if y == 6:
                        wood[x, y, z] = (PALE, PLANK, PALE, PLANK, PLANK)[int(far) % 5] if far < reach - 1.2 else BARK
                    else:
                        (bark if far > reach - 1.4 else wood)[x, y, z] = BARK if far > reach - 1.4 else PLANK
                elif 7 <= y < 7 + 6 * max(0, math.cos(angle - .77)) * grain(round(angle * 7), 5) and far > reach - 1.8:
                    bark[x, y, z] = UP                                                 # splinters on the side it fell to
    for n in range(7):
        angle = 3.6 + .24 * n
        for reach in (9.6, 10.6):
            shelf[round(reach * math.cos(angle)), n, round(reach * math.sin(angle))] = SHELF
            shelf[round(reach * math.cos(angle + .1)), n, round(reach * math.sin(angle + .1))] = SHELF
    for y in range(7):
        light[0, y, 5] = (LADDER, 2)
        bark[0, y, 6] = PLANK
    light[4, 2, -3] = (TORCH, 5)
    wood[4, 0, -3], wood[4, 1, -3] = UP, UP
    return recipe("object", shelf=shelf, wood=wood, bark=bark, light=light)


# ---------------------------------------------------------------- trees

def tower_tree(tall, seed, house=False, size=1.0):
    """A giant that still stands. With `house` a deck runs round it at y 14, a nest at y 22, and a ladder up its east side."""
    trunk, crown, deck, rail = {}, {}, {}, {}
    for y in range(tall):
        reach = size * (2.4 * (1 - .55 * y / tall) + 2.2 * math.exp(-y / 1.8))
        for x in range(-5, 6):
            for z in range(-5, 6):
                if math.hypot(x, z) <= reach + .3 * grain(x, z, seed) and not (house and x > 2 and abs(z) < 2):
                    trunk[x, y, z] = BARK
        if house and y < 23:
            for z in (-1, 0, 1):
                trunk[2, y, z] = BARK
    start = 26 if house else round(tall * .42)
    for n, y in enumerate(range(start, tall + 3, 3)):
        share = (y - start) / (tall + 3 - start)
        reach = size * 7.4 * (1 - share) ** .8 + 1.3
        for x in range(-9, 10):
            for z in range(-9, 10):
                far = math.hypot(x, z) + 1.5 * grain(round(math.atan2(z, x) * 3), n, seed)
                for dy, less in ((0, 0), (1, 1.6), (-1, 2.6)):
                    if far <= reach - less:
                        crown.setdefault((x, y + dy, z), NEEDLE)
    for y in range(tall, tall + 4):
        crown.setdefault((0, y, 0), NEEDLE)
    if not house:
        return recipe("tree", crown=crown, trunk=trunk)
    for level, wide_ in ((14, 6.6), (22, 4.4)):
        for x in range(-7, 8):
            for z in range(-7, 8):
                far = math.hypot(x, z)
                if far <= wide_:
                    deck[x, level, z] = DARK if far > wide_ - 1 else PLANK
                    gap = level == 14 and (abs(z) < 2 or (abs(x) < 2 and z < 0))
                    if far > wide_ - 1 and not gap:
                        rail[x, level + 1, z] = LEAF if grain(x, z) < .3 else FENCE
        for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                # braces
            for n in range(1, round(wide_) - 2):
                deck[x * (n + 2), level - round(wide_) + 1 + n, z * (n + 2)] = BARK
                deck[x * (n + 2), level - round(wide_) + 2 + n, z * (n + 2)] = BARK
    ladder = {(3, y, 0): (LADDER, 5) for y in range(23)}
    for y in range(14):
        deck.pop((4, y, 0), None)
    for z in (-4, 4):
        rail[-4, 15, z] = (TORCH, 5)
    return recipe("object", crown=crown, trunk=trunk, deck=deck, rail=rail, ladder=ladder)


def rope_bridge(long):
    """A hanging bridge along x, three wide, lowest in its middle. y 0 is the lowest board."""
    board, rope = {}, {}
    hang = [round(3 * (2 * x / (long - 1) - 1) ** 2) for x in range(long)]
    for x in range(long):
        for z in (-1, 0, 1):
            board[x, hang[x], z] = PLANK if (x + z) % 5 else DARK
            if x and hang[x] != hang[x - 1]:
                board[x if hang[x] < hang[x - 1] else x - 1, max(hang[x], hang[x - 1]) - 0, z] = PLANK
        for z in (-2, 2):
            rope[x, hang[x], z] = FENCE
            rope[x, hang[x] + 1, z] = FENCE
    return recipe("bridge", rope=rope, board=board)


def mushroom(tall, reach, red):
    """A giant mushroom with a cap one can stand on."""
    stem, cap = {(0, y, 0): STEM for y in range(tall)}, {}
    for x in range(-6, 7):
        for z in range(-6, 7):
            far = math.hypot(x, z)
            if far <= reach + .2:
                drop = 0 if not red or far < reach - 1.3 else 1 if far < reach - .4 else 2
                cap[x, tall - drop, z] = CAP if red else SHELF
                if drop:
                    cap[x, tall - drop + 1, z] = CAP if far < reach - .4 else cap.get((x, tall - drop + 1, z), CAP)
    if tall > 6:
        stem |= {(x, y, z): STEM for x, z in ((1, 0), (0, 1), (-1, 0), (0, -1)) for y in range(1)}
    return recipe("object", stem=stem, cap=cap)


# ---------------------------------------------------------------- the camp

def cabin():
    """A locked cabin of the loggers, seven by six, its gable to the front."""
    wall, post, roof, trim = {}, {}, {}, {}
    for x in range(-3, 4):
        for z in range(0, 6):
            for y in range(4):
                if abs(x) == 3 or z in (0, 5):
                    corner = abs(x) == 3 and z in (0, 5)
                    (post if corner else wall)[x, y, z] = UP if corner else (4, 0) if y == 0 else PLANK
        for z in range(-1, 7):
            h = 4 - abs(x)
            if x:
                roof[x, 3 + h, z] = (STAIR, EAST if x < 0 else WEST)
            else:
                roof[x, 7, z] = DARK
            if z in (0, 5):
                for y in range(4, 3 + h):
                    wall[x, y, z] = PLANK
    for x in (-4, 4):
        for z in range(-1, 7):
            roof[x, 3, z] = (STAIR, EAST if x < 0 else WEST)
    for y in (0, 1):
        trim[0, y, 0] = DARK                                                            # a door nailed shut
    for z in (2, 3):
        for x, turn in ((-4, 6), (4, 7)):
            trim[x, 2, z] = (96, turn)
    trim[-2, 2, -1] = (TORCH, 4)
    for x in (1, 2):
        for y in (0, 1):
            trim[x, y, -1] = ALONG_X
    return recipe("house", wall=wall, post=post, roof=roof, trim=trim)


def sawmill():
    """An open shed with a saw bench under its roof."""
    post, roof, bench = {}, {}, {}
    for x in (-5, 0, 5):
        for z in (-3, 3):
            for y in range(4):
                post[x, y, z] = UP
    for x in range(-6, 7):
        for z in range(-5, 6):
            h = 5 - abs(z)
            if z:
                roof[x, 3 + h - (1 if h else 0), z] = (STAIR, SOUTH if z < 0 else NORTH)
            else:
                roof[x, 7, z] = DARK
                roof[x, 6, z] = ALONG_X
        for z in (-3, 3):
            post.setdefault((x, 4, z), ALONG_X)
    for z in (-4, 4):
        for x in range(-6, 7):
            roof[x, 3, z] = (STAIR, SOUTH if z < 0 else NORTH)
    for x in range(-3, 4):
        bench[x, 0, 0] = ALONG_X
        bench[x, 1, 0] = SLAB
    bench[0, 1, 0] = (42, 0)
    for x in (-4, -3):
        bench[x, 0, 2] = PLANK
        bench[x, 1, 2] = SLAB
    return recipe("object", post=post, roof=roof, bench=bench)


def stack(long, wide_=4):
    """Logs piled in a pyramid along x."""
    rows = {}
    for y in range(wide_):
        for z in range(y, 2 * wide_ - y):
            for x in range(long):
                if z // 1 >= y and z < 2 * wide_ - 1 - y:
                    rows[x + (y % 2), y, z - wide_ + 1] = ALONG_X
    return recipe("object", logs=rows)


def tent(colour):
    cloth, pole = {}, {}
    for z in range(6):
        for x in range(-2, 3):
            cloth[x, 2 - abs(x) + (0 if x else 0), z] = (35, colour)
            if abs(x) == 1:
                cloth[x, 0, z] = (35, colour)
    for z in range(6):
        cloth.pop((0, 0, z), None)
    for x in (-1, 1):
        for z in range(0, 5):
            cloth.pop((x, 0, z), None)
    pole[0, 0, 5] = FENCE
    pole[0, 1, 5] = FENCE
    return recipe("object", cloth=cloth, pole=pole)


def fire():
    ring = {(x, 0, z): (44, 3) for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z}
    return recipe("object", ring=ring, fire={(0, 0, 0): UP, (0, 1, 0): (TORCH, 5)}, seat={(x, 0, 3): ALONG_X for x in (-1, 0, 1)} | {(3, 0, z): ALONG_Z for z in (-1, 0, 1)})


def lamp():
    return recipe("object", lamp={(0, 0, 0): UP, (0, 1, 0): FENCE, (0, 2, 0): (TORCH, 5)})


def watchtower():
    """Four posts, a deck at y 9 under a roof, and a ladder up a post in the middle."""
    post, deck, roof, ladder = {}, {}, {}, {}
    for x in (-3, 3):
        for z in (-3, 3):
            for y in range(13):
                post[x, y, z] = UP
    for y in range(10):
        post[0, y, 0] = UP
        ladder[0, y, -1] = (LADDER, 2)
        ladder[0, y, 1] = (LADDER, 3)
    for y in (3, 6):
        for n in range(-2, 3):
            post[n, y, -3], post[n, y, 3], post[-3, y, n], post[3, y, n] = ALONG_X, ALONG_X, ALONG_Z, ALONG_Z
    for x in range(-4, 5):
        for z in range(-4, 5):
            deck[x, 9, z] = PLANK if max(abs(x), abs(z)) < 4 else DARK
            if max(abs(x), abs(z)) == 4 and not (abs(x) < 2 or abs(z) < 2):
                deck[x, 10, z] = FENCE
            h = 4 - max(abs(x), abs(z))
            if max(abs(x), abs(z)) == 0:
                roof[x, 17, z] = DARK
            else:
                roof[x, 13 + h, z] = PLANK if abs(x) == abs(z) else (STAIR, (EAST if x < 0 else WEST) if abs(x) > abs(z) else (SOUTH if z < 0 else NORTH))
    return recipe("object", roof=roof, deck=deck, post=post, ladder=ladder)


def lookout():
    """A slice of a giant's trunk that floats beside the map, for those who watch."""
    slice_, rail = {}, {}
    for x in range(-6, 7):
        for z in range(-6, 7):
            far = math.hypot(x, z)
            if far <= 6.3:
                slice_[x, 0, z] = BARK if far > 5.4 else (PALE, PLANK, PALE, PLANK, PLANK, PALE)[int(far)]
                if far <= 5.4:
                    slice_[x, -1, z] = PLANK
                if far > 5.4 and grain(x, z) < .6:
                    slice_[x, -1, z] = BARK
    return recipe("object", slice=slice_)


ALL = {
    "giant": giant(), "stump": stump(), "tree-house": tower_tree(40, 3, True), "giant-tall": tower_tree(38, 5), "giant-wide": tower_tree(31, 8), "spruce": tower_tree(17, 11, size=.5), "spruce-low": tower_tree(11, 13, size=.4), "rope-bridge": rope_bridge(25),
    "red-high": mushroom(9, 4, True), "red-low": mushroom(5, 3.2, True), "brown-high": mushroom(7, 4, False), "brown-low": mushroom(3, 3, False),
    "cabin": cabin(), "sawmill": sawmill(), "stack": stack(8), "stack-low": stack(6, 3), "tent-red": tent(14), "tent-green": tent(13), "fire": fire(), "lamp": lamp(),
    "watchtower": watchtower(), "lookout": lookout(),
}
