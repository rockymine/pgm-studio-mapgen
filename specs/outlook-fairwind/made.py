"""What Fairwind builds block by block: a brig, the building slip with its crane, painted houses, balloons, a windmill, cars and quay goods.

Each maker takes its sizes, so the full map and the mini draw the same thing at two scales instead of cutting one down. `kit(mini)` names them all.
The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a paint rule of the spec."""
import math

WHITE, CREAM, OCHRE, RED, GREEN, SLATE, CORAL = (155, 0), (24, 2), (159, 4), (159, 14), (159, 13), (159, 9), (159, 1)
WOOL, YELLOW, ORANGE, TEAL, BLUE, BLACK = (35, 0), (35, 4), (35, 1), (35, 9), (35, 11), (159, 15)
OAK, SPRUCE, BIRCH, DARK = (5, 0), (5, 1), (5, 2), (5, 5)
COBBLE, BRICK, STONE, STEEL, VERDIGRIS = (4, 0), (98, 0), (1, 6), (43, 0), (168, 2)
PANE, GLASS, FENCE, BARS, CLOTH, CHAIN = (160, 15), (160, 3), (188, 0), (101, 0), (35, 0), (139, 0)
OAK_STAIR, SPRUCE_STAIR, BIRCH_STAIR, DARK_STAIR, BRICK_STAIR, QUARTZ_STAIR = 53, 134, 135, 164, 109, 156
SHELF, BENCH, HAY = (47, 0), (58, 0), (170, 0)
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
    """A recipe whose later parts win a place an earlier one also states. A block None leaves the place empty."""
    seen, rows = set(), []
    for name, blocks in reversed(list(parts.items())):
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items(), key=lambda row: row[0]) if block]})
    return Recipe(label, [part for part in reversed(rows) if part["blocks"]])


def box(x0, x1, y0, y1, z0, z1, block):
    """Every place from the first to the last of each axis, both included."""
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


def beam(a, b, block):
    """A beam between two points, stepped so that each block meets the last by a face."""
    out, count, last = {}, max(abs(b[n] - a[n]) for n in range(3)) * 2 or 1, None
    for step in range(count + 1):
        here = tuple(round(a[n] + (b[n] - a[n]) * step / count) for n in range(3))
        if last and here != last:
            walk = list(last)
            for n in (0, 2, 1):
                walk[n] = here[n]
                out[tuple(walk)] = block
        out[here] = block
        last = here
    return out


# ---------------------------------------------------------------- the brig

def brig(long=29, half=6, hold=True):
    """A brig along x with her bow toward +x, `2 * half + 2` wide. y 0 is the top course of the water.

    With a hold her floor lies two courses over the water, level with a quay, and two cargo ports lead straight through her; the deck is reached by
    two stairs. Without one the deck itself lies level with the quay's kerb."""
    deck_at, k = (6, 1) if hold else (2, .5)
    hull, deck, inside, spars, sails, cloth = {}, {}, {}, {}, {}, {}

    def wide(x):
        if x > long * .3:
            return half * (1 - ((x - long * .3) / (long * .72)) ** 2.2)
        return half - (max(0, -x - long * .6) / (long * .4)) ** 2 * half * .3

    low, rail = -round(3 * k), deck_at + 1
    column = {}
    for x in range(-long, long + 1):
        w = wide(x)
        if w < 0:
            continue
        lift = (x > long * .55) + (x > long * .8) if hold else int(x > long * .7)
        for y in range(low, rail + lift + 1):
            flare = min(1, .55 + .45 * (y - low) / (1 - low))
            reach = round(w * flare)
            for z in range(-reach - 1, reach + 1):
                column[x, y, z] = lift
    for (x, y, z), lift in column.items():
        skin = any((x + a, y, z + b) not in column for a in (-1, 0, 1) for b in (-1, 0, 1)) or y == low
        if y == deck_at + lift and not skin:
            deck[x, y, z] = SPRUCE if (z + 20) % 3 else OAK
        elif skin and y <= rail + lift:
            tone = DARK if y <= (1 if hold else 0) or y >= rail + lift else OCHRE if (y in (3, 4) if hold else y == 1) else DARK
            hull[x, y, z] = tone
        elif hold and y == 2 and abs(x) < long * .8:
            inside[x, y, z] = SPRUCE
        elif y < (2 if hold else deck_at):
            hull[x, y, z] = DARK
    if hold:
        for x in range(-20, 21, 5):                                                         # gun ports along the ochre band
            for z in range(-half - 1, half + 1):
                if hull.get((x, 4, z)) == OCHRE and abs(x) > 4:
                    hull[x, 4, z] = BLACK
        for x in range(-3, 3):                                                              # the cargo ports, one opposite the other
            for z in (*range(-half - 1, -half + 2), *range(half - 2, half + 1)):
                for y in (3, 4, 5):
                    hull[x, y, z] = None
                inside[x, 2, z] = SPRUCE
        for z in (-half - 1, half):
            hull |= {(x, y, z): DARK for x in (-4, 3) for y in (2, 3, 4, 5)} | {(x, 6, z): DARK for x in range(-4, 4)}
        for way in (0, 1):                                                                  # a stair to the deck on each side of the hold
            for n in range(4):
                for z in (-1, 0):
                    x = 5 + n
                    for y in range(3 + n, 7):
                        deck[(x if way == 0 else -x - 1), y, z] = None
                    inside[(x if way == 0 else -x - 1), 3 + n, z] = (SPRUCE_STAIR, EAST if way == 0 else WEST)
                    if n > 1:
                        inside[(x if way == 0 else -x - 1), 3 + n - 1, z] = (SPRUCE_STAIR, (WEST if way == 0 else EAST) + 4)
        goods = {(-11, 3, -5): BIRCH, (-11, 3, -4): BIRCH, (-11, 4, -5): BIRCH, (-12, 3, -5): OAK, (-15, 3, 3): HAY, (-16, 3, 3): HAY, (-15, 3, 4): HAY, (-15, 4, 4): HAY, (10, 3, 4): BIRCH, (11, 3, 4): BIRCH, (11, 4, 4): OAK,
                 (14, 3, -4): HAY, (15, 3, -4): HAY, (12, 3, -5): OAK}
        inside |= goods | {(x, 3, z): FENCE for x in (-9, 9) for z in (-4, 3)} | {(x, 4, z): FENCE for x in (-9, 9) for z in (-4, 3)} | {(x, 5, z): DARK for x in (-9, 9) for z in range(-half + 1, half - 1)}
        # the cabin aft, with its roof as the poop
        for x in range(-long + 1, -16):
            w = round(wide(x))
            for z in range(-w - 1, w + 1):
                edge = abs(z + .5) > w or x in (-long + 1, -17)
                for y in (7, 8, 9):
                    if edge:
                        hull[x, y, z] = OCHRE if y != 8 or x % 3 else GLASS
                deck[x, 10, z] = SPRUCE if (z + 20) % 3 else OAK
                if edge:
                    hull[x, 11, z] = FENCE
        for z in (-1, 0):
            for y in (7, 8, 9):
                hull[-17, y, z] = None
            hull[-long + 1, 8, z] = GLASS
        for n in range(4):                                                                  # and a stair up onto it
            for z in (3, 4):
                deck[-13 - n, 7 + n, z] = (SPRUCE_STAIR, WEST)
                if n:
                    deck[-13 - n, 7 + n - 1, z] = SPRUCE
                hull[-17, 11, z] = None
        inside |= {(-25, 7, -2): (126, 9), (-25, 7, -1): (126, 9), (-24, 7, -2): (SPRUCE_STAIR, EAST), (-26, 7, 2): SHELF, (-25, 7, 2): SHELF, (-20, 7, -4): (26, 9), (-21, 7, -4): (26, 1)}
        inside |= {(-24, y, 0): None for y in (7, 8)}
        hull |= {(-20, 12, -1): DARK, (-20, 11, -1): DARK, (-21, 12, -1): FENCE, (-21, 11, -1): FENCE}
    else:
        for x in range(-2, 2):
            for z in (-half - 1, half):
                hull[x, rail, z] = None
                hull[x, deck_at, z] = DARK
        deck |= {(-9, 3, -1): (SPRUCE_STAIR, WEST), (-9, 3, 0): (SPRUCE_STAIR, WEST)}
        for x in range(-long + 1, -9):
            w = round(wide(x))
            deck |= {(x, 3, z): SPRUCE for z in range(-w, w)}
            for z in (-w - 1, w):
                hull[x, 4, z] = FENCE
        for z in range(-round(wide(-long)) - 1, round(wide(-long)) + 1):
            hull[-long, 4, z] = FENCE
    # masts, yards and the square sails, blown toward the bow, each lower one with a sun
    rows = [(13, 22, 9), (24, 31, 7), (33, 38, 5)] if hold else [(7, 11, 5), (13, 16, 4)]
    top = 44 if hold else 20
    for mast, sun in ((13, True), (-14, True)) if hold else ((6, True), (-5, True)):
        thick = 2 if hold else 1
        for x in range(mast, mast + thick):
            spars |= box(x, x, deck_at - 3 if hold else deck_at, top - 5 if thick == 2 and x > mast else top, -1, 0, (17, 1))
        for low_at, high, reach in rows:
            tall = high - low_at
            for z in range(-reach - 1, reach + 1):
                spars[mast + thick, high + 1, z] = (17, 9)
                last = None
                for y in range(high, low_at - 1, -1):
                    v = (high - y) / tall
                    off = mast + thick + round((2.4 if hold else 1.2) * math.sin(math.pi * min(1, .15 + v * .85)) * (1 - (abs(z + .5) / (reach + 2)) ** 4))
                    tone = WOOL
                    if (low_at, reach) == rows[0][::2]:
                        far = math.hypot(z + .5, (y - (low_at + high) / 2) * 1.05)
                        tone = YELLOW if far < tall * .27 else ORANGE if tall * .33 < far < tall * .44 and hold else WOOL
                    for x in range(min(off, last if last is not None else off), max(off, last if last is not None else off) + 1):
                        sails[x, y, z] = tone
                    last = off
        if hold:                                                                            # the top, and a ladder to it
            spars |= box(mast - 2, mast, 23, 23, -3, 2, DARK) | {(mast - 1, y, 0): (65, 4) for y in range(deck_at + 1, 23)} | {(mast - 1, 23, 0): (65, 4)}
            spars |= {(mast - 2, 24, z): FENCE for z in range(-3, 3)} | {(x, 24, z): FENCE for x in (mast - 1, mast) for z in (-3, 2)}
        for n in range(5 if hold else 3):                                                   # a streamer in the wind
            low_at = top - 1 - (n > 1) - (n > 3)
            cloth |= {(mast + 1 + n, low_at, -1): CLOTH, (mast + 1 + n, top - 1 - (n > 0) - (n > 2), -1): CLOTH}
    nose, fore = (long + (11 if hold else 5), 13 if hold else 6), 14 if hold else 6
    spars |= beam((round(long * .8), deck_at + 2, -1), (nose[0], nose[1], -1), DARK)
    head, foot = (30 if hold else 14), nose[1] + 1
    for x in range(fore + 5, nose[0]):                                                      # two jibs on the forestay
        high = foot + (nose[0] - x) * (head - foot) / (nose[0] - fore)
        start = foot + max(0, (nose[0] - (10 if hold else 5) - x) * .1)
        if hold and x in (nose[0] - 11, nose[0] - 12):
            high = foot
        for y in range(round(start), round(high) + 1):
            sails[x, y, -1] = CORAL_WOOL if hold and (y - foot) % 6 > 3 else WOOL
    if hold:                                                                                # the spanker over the poop
        for x in range(-28, -14):
            for y in range(15, 25 + (-14 - x) // 4):
                sails[x, y, -1] = CORAL_WOOL if (y - 15) % 6 > 3 else WOOL
            spars[x, 14, -1] = (17, 5)
        spars |= {(-14, 14, -1): (17, 5)}
    return recipe("bridge", hull=hull, deck=deck, inside=inside, sails=sails, spars=spars, cloth=cloth)


CORAL_WOOL = (35, 1)


# ---------------------------------------------------------------- the building slip

def yard(mini=False):
    """A hull in frame on the slip, stern to the water, and the crane that lowers a load into it. 0, 0, 0 is the block over the quay under the hook.

    The keel is y -1. The hull's floor is y 1, and staging with a stair stands along its east side."""
    frame, plank, stage, tower, jib, rope = {}, {}, {}, {}, {}, {}
    z0, z1, half, high = (-9, 12, 4, 5) if not mini else (-5, 6, 2, 3)
    floor = 1 if not mini else 0

    def broad(z, y):
        t = max(0, (z - z1 * .3) / (z1 * .75))
        return round((half * (1 - t ** 2.2) if t < 1 else 0) * min(1, .62 + .38 * (y - floor + 1) / 2.5))

    for z in range(z0, z1 + 1):
        for y in range(floor, high + 1):
            reach = broad(z, y)
            for x in range(-reach, reach + 1):
                edge = abs(x) >= min(reach, broad(z + 1, y)) or z == z0
                if y == floor:
                    plank[x, y, z] = SPRUCE
                elif edge and y <= floor + (2 if not mini else 1) - (z < 0 and x > 0) * (0 if mini else 1):
                    plank[x, y, z] = OAK if y % 2 else SPRUCE
                elif edge and (z - z0) % 3 == 0 and z != z0:
                    frame[x, y, z] = DARK
                elif edge and y == high and z != z0:
                    frame[x, y, z] = DARK
        for x in (0,):
            frame[x, floor - 1, z] = DARK
    for z in range(z0 + 1, z1 - 1, 4):                                                      # the cradle it stands in
        for x in range(-half + 1, half):
            frame[x, floor - 1, z] = (17, 5)
    gap = [(half, y, z) for y in range(floor + 1, high + 1) for z in ((1, 2, 3) if not mini else (0, 1))]
    for x, y, z in gap:
        for dx in (0, -1):
            frame[x + dx, y, z] = plank[x + dx, y, z] = None
    # the staging, level with the hull's floor, and the stair up to it
    s0, s1 = (-4, 7) if not mini else (-2, 3)
    for z in range(s0, s1 + 1):
        for x in range(half, half + (4 if not mini else 3)):
            stage[x, floor, z] = SPRUCE if z % 4 else DARK
        if z % 4 == 0 and not mini:
            stage[half + 3, floor - 1, z] = stage[half + 3, floor - 2, z] = (17, 0)
    for x in range(half + 1, half + (4 if not mini else 3)):
        for n in range(floor + 1):
            stage[x, floor - n, s1 + 1 + n] = (SPRUCE_STAIR, NORTH)
    # the crane: a portal of verdigris, a cabin, a slanting jib
    far, wide, leg, tip = (-14, 3, 9, 23) if not mini else (-8, 1, 4, 12)
    for x in (far - wide, far + wide):
        for z in (-wide, wide):
            tower |= box(x, x, 0, leg, z, z, VERDIGRIS)
            tower[x, 0, z] = STEEL
    for x in range(far - wide, far + wide + 1):
        for z in range(-wide, wide + 1):
            tower[x, leg, z] = VERDIGRIS if max(abs(x - far), abs(z)) == wide else STEEL
            if max(abs(x - far), abs(z)) == wide and not mini:
                tower[x, leg + 1, z] = BARS
    if not mini:
        for x in (far - wide, far + wide):
            tower |= {(x, 4, z): VERDIGRIS for z in range(-wide, wide + 1)}
        tower |= {(far - wide - 1, y, 0): (65, 4) for y in range(0, leg + 1)} | {(far - wide, y, 0): VERDIGRIS for y in range(5, leg)}
        tower |= {(far - wide, y, 0): VERDIGRIS for y in range(0, 5)} | {(far - wide, leg + 1, 0): None}
        tower |= box(far - 1, far + 1, leg + 1, leg + 4, -1, 1, VERDIGRIS) | {(far + 1, y, z): PANE for y in (leg + 2, leg + 3) for z in (-1, 0, 1)} | {(far, y, z): PANE for y in (leg + 2, leg + 3) for z in (-1, 1)}
        tower |= box(far - 2, far + 2, leg + 5, leg + 5, -2, 2, STEEL)
        tower |= box(far, far, leg + 6, tip + 2, 0, 0, VERDIGRIS)
        for z in (-1, 1):
            jib |= beam((far + 1, leg + 6, z), (0, tip, z), VERDIGRIS)
        for n, (x, y, z) in enumerate(sorted(beam((far + 1, leg + 6, 0), (0, tip, 0), VERDIGRIS))):
            if n % 4 == 0 or x == 0:
                jib[x, y, z] = VERDIGRIS
        jib |= beam((far, tip + 2, 0), (0, tip + 1, 0), BARS) | box(far - 5, far - 3, leg + 5, leg + 7, -1, 1, STEEL) | {(far - 4, leg + 8, 0): BARS}
        jib |= beam((far, tip + 2, 0), (far - 4, leg + 8, 0), BARS)
        rope = {(0, y, 0): FENCE for y in range(7, tip)}
    else:
        tower |= box(far, far, leg + 1, tip + 1, 0, 0, VERDIGRIS) | {(far + 1, y, 0): PANE for y in (leg + 1, leg + 2)}
        jib |= beam((far + 1, leg + 3, 0), (0, tip, 0), VERDIGRIS) | box(far - 3, far - 1, leg + 3, leg + 4, 0, 0, STEEL)
        rope = {(0, y, 0): FENCE for y in range(5, tip)}
    return recipe("object", frame=frame, plank=plank, stage=stage, tower=tower, jib=jib, rope=rope)


# ---------------------------------------------------------------- houses

def house(wall, across=9, deep=9, floors=2, tall=4, gate=False, roof=DARK_STAIR, ridge=DARK, chimney=True):
    """A painted board house with white corners, a steep gable to the street, a raised floor and furnished rooms.

    `across` and `deep` are odd. With `gate` it is a store: one tall room, a wide gate at both ends, goods inside."""
    a, b = across // 2, deep // 2
    top = floors * (tall + 1)
    shell, trim, tiles, floor, rooms, smoke = {}, {}, {}, {}, {}, {}
    for x in range(-a, a + 1):
        for z in range(-b, b + 1):
            side = abs(x) == a or abs(z) == b
            floor[x, 0, z] = BRICK if side else SPRUCE
            if side:
                shell |= {(x, y, z): wall for y in range(1, top + 1)}
            else:
                for level in range(1, floors):
                    floor[x, level * (tall + 1), z] = SPRUCE
    for x in (-a, a):
        for z in (-b, b):
            trim |= {(x, y, z): (155, 2) for y in range(1, top + 1)}
    for z in (-b, b):
        trim |= {(x, y, z): (155, 0) for x in range(-a + 1, a) for y in (*(level * (tall + 1) for level in range(1, floors)), top)}
    for x in range(-a - 1, a + 2):                                                          # the roof
        y = top + a + 1 - abs(x)
        for z in range(-b - 1, b + 2):
            tiles[x, y, z] = (roof, EAST if x < 0 else WEST) if x else ridge
            if abs(z) == b + 1 and abs(x) <= a and x:
                tiles[x, y - 1, z] = (roof, (WEST if x < 0 else EAST) + 4)
        for z in (-b, b):
            shell |= {(x, up, z): wall for up in range(top + 1, y)}
        if x and abs(x) <= a:
            for z in range(-b, b + 1):
                tiles.setdefault((x, y - 1, z), (roof, (WEST if x < 0 else EAST) + 4)) if abs(z) != b else None
    tiles |= {(0, top + a, z): ridge for z in (-b - 1, b + 1)}
    if a > 2:
        for z in (-b, b):
            shell[0, top + max(1, a - 2), z] = GLASS

    def window(x, y, z, way):
        """A pane in a wall with a shutter on each side of it, where the wall has room for one."""
        shell[x, y, z] = GLASS
        if tall > 3:
            shell[x, y + 1, z] = GLASS
        out = 1 if way in (SOUTH, EAST) else -1
        for off in (-1, 1):
            for up in range(2 if tall > 3 else 1):
                if way in (NORTH, SOUTH):
                    trim[x + off, y + up, z + out] = (96, 4 + (0 if way == NORTH else 1))
                else:
                    trim[x + out, y + up, z + off] = (96, 4 + (2 if way == WEST else 3))

    if gate:
        g = max(1, a // 3 + 1)
        for z in (-b, b):
            for x in range(-g, g + 1):
                for y in range(1, min(top, g + 3)):
                    shell[x, y, z] = trim[x, y, z] = None
            for x in (-g - 1, g + 1):
                trim |= {(x, y, z): WHITE for y in range(1, min(top, g + 3) + 1)}
            trim |= {(x, min(top, g + 3), z): WHITE for x in range(-g - 1, g + 2)}
            floor |= {(x, 0, z + (1 if z > 0 else -1)): (BRICK_STAIR, NORTH if z > 0 else SOUTH) for x in range(-g, g + 1)}
        for z in range(-b + 3, b - 1, 4):
            window(-a, 2, z, WEST)
            window(a, 2, z, EAST)
        if a > 3:
            for x in (-a + 2, a - 2):
                for z in range(-b + 2, b - 1, 4):
                    for n, (dx, y, dz) in enumerate(((0, 1, 0), (0, 1, 1), (0, 2, 0), ((1 if x < 0 else -1), 1, 0))):
                        rooms[x - (1 if x < 0 else -1) + dx, y, z + dz] = (BIRCH, OAK, HAY)[(n + z) % 3]
            for z in range(-b + 1, b, 4):
                trim |= {(x, top, z): (162, 5) for x in range(-a + 1, a)}
                rooms[0, top - 1, z] = FENCE
        else:
            rooms |= {(-a + 1, 1, 0): BIRCH, (-a + 1, 1, 1): OAK, (-a + 1, 2, 0): HAY, (a - 1, 1, 0): BIRCH}
    else:
        shell |= {(0, 1, -b): None, (0, 2, -b): None}
        trim |= {(x, y, -b): WHITE for x in (-1, 1) for y in (1, 2, 3)} | {(0, 3, -b): WHITE}
        floor |= {(0, 0, -b - 1): (BRICK_STAIR, SOUTH)}
        if a > 2:
            trim |= {(x, 4 if tall > 3 else 3, -b - 1): (roof, SOUTH) for x in (-1, 0, 1)}
        for level in range(floors):
            y = level * (tall + 1) + 2
            for x in ((-a + 2, a - 2) if a > 2 and level == 0 else (-a + 2, a - 2) if a > 3 else (0,) if level else ()):
                if a > 3 or level:
                    window(x if a > 3 else 0, y, -b, NORTH)
            for x in ((-a + 2, a - 2) if a > 3 else (0,)):
                if a > 3 and not (level + 1 < floors):
                    window(x, y, b, SOUTH)
                elif a <= 3:
                    window(0, y, b, SOUTH)
            for z in ((-b + 2, b - 2) if b > 3 else (0,)):
                window(-a, y, z, WEST)
                if not (chimney and z > 0):
                    window(a, y, z, EAST)
        if a > 3:                                                                           # stairs along the back wall, and what a room needs
            for level in range(floors - 1):
                low = level * (tall + 1)
                for n in range(tall + 1):
                    x = -a + 1 + n
                    rooms[x, low + 1 + n, b - 1] = (OAK_STAIR, EAST)
                    if n:
                        rooms[x, low + n, b - 1] = (OAK_STAIR, WEST + 4)
                    if 0 < n < tall:
                        floor[x, low + tall + 1, b - 1] = None
                floor[-a + 1, low + tall + 1, b - 1] = None
            rooms |= {(-a + 2, 1, -b + 2): FENCE, (-a + 2, 2, -b + 2): (171, 14), (-a + 1, 1, -b + 2): (OAK_STAIR, WEST), (-a + 3, 1, -b + 2): (OAK_STAIR, EAST), (a - 1, 1, -b + 1): SHELF, (a - 1, 2, -b + 1): SHELF, (a - 2, 1, -b + 1): BENCH}
            last = (floors - 1) * (tall + 1)
            if floors > 1:
                rooms |= {(a - 1, last + 1, -b + 1): (26, 11), (a - 1, last + 1, -b + 2): (26, 3), (-a + 1, last + 1, -b + 1): SHELF, (-a + 1, last + 2, -b + 1): SHELF, (-a + 2, last + 1, -b + 1): (BIRCH_STAIR, NORTH)}
            for level in range(floors):
                rooms |= {(0, level * (tall + 1) + 1, z): (171, 9 if level else 14) for z in range(-1, 2)} | {(x, level * (tall + 1) + 1, 0): (171, 9 if level else 14) for x in (-1, 1)}
                rooms[-a + 1, level * (tall + 1) + 3, 0] = (50, 1)
        else:
            rooms |= {(-a + 1, 1, b - 1): SHELF, (a - 1, 1, -b + 1): BENCH, (-a + 1, 2, 0): (50, 1)} | ({(-a + 1, 1, 0): (26, 8), (-a + 1, 1, -1): (26, 0)} if b > 2 else {})
            if floors > 1:
                rooms |= {(0, y, b - 1): (65, 2) for y in range(1, tall + 2)}
                floor[0, tall + 1, b - 1] = None
                shell |= {(0, y, b): wall for y in range(1, tall + 2)}
                trim = {place: block for place, block in trim.items() if not (place[2] == b + 1 and abs(place[0]) == 1 and block[0] == 96 and place[1] < tall + 1)}
    if chimney and not gate:                                                                # the stove by the east wall and its stack
        at = b - 2 if b > 3 else b - 1
        smoke |= {(a - 1, y, at): COBBLE for y in range(1, top + (6 if a > 3 else 4))}
        smoke[a - 1, 1, at] = (61, 4)
        smoke[a - 1, top + (6 if a > 3 else 4), at] = CHAIN
    return recipe("object", floor=floor, shell=shell, trim=trim, rooms=rooms, tiles=tiles, smoke=smoke)


def hall(a=9, b=6, tall=6, tower=10):
    """The harbour office, which is the spawn: a white hall along x with a clock tower over its gate, open to the front and at both ends."""
    shell, trim, floor, tiles, rooms, cloth = {}, {}, {}, {}, {}, {}
    big = a > 6
    for x in range(-a, a + 1):
        for z in range(-b, b + 1):
            side = abs(x) == a or abs(z) == b
            floor[x, -1, z] = BRICK if side else (BIRCH if (x + 40) % 4 and (z + 40) % 4 else OAK) if max(abs(x) - a + 2, abs(z) - b + 2) < 0 else SPRUCE
            if side:
                shell |= {(x, y, z): CREAM for y in range(0, tall)} | {(x, 0, z): BRICK}
                trim |= {(x, tall, z): WHITE}
                if (x + a) % (6 if big else 5) == 0 or (abs(z) == b and abs(x) == a):
                    trim |= {(x, y, z): (155, 2) for y in range(0, tall)}
    for z in range(-b - 1, b + 2):
        y = tall + b + 2 - abs(z)
        for x in range(-a - 1, a + 2):
            tiles[x, y, z] = (DARK_STAIR, SOUTH if z < 0 else NORTH) if z else DARK
            if z and abs(z) <= b:
                tiles[x, y - 1, z] = (DARK_STAIR, (NORTH if z < 0 else SOUTH) + 4)
        for x in (-a, a):
            shell |= {(x, up, z): CREAM for up in range(tall + 1, y)}
            if z and abs(z) <= b:
                tiles.pop((x, y - 1, z), None)
    g = 2 if big else 1
    for x in range(-g, g + 1):
        for y in range(0, 4 if big else 3):
            shell[x, y, -b] = None
    for x in (-g - 1, g + 1):
        trim |= {(x, y, -b): (155, 2) for y in range(0, tall)}
    trim |= {(x, 4 if big else 3, -b): WHITE for x in range(-g, g + 1)}
    for x in (-a, a):                                                                       # the side gates
        for z in range(-1, 2):
            for y in range(0, 3):
                shell[x, y, z] = trim[x, y, z] = None
            trim[x, 3, z] = WHITE
    for x in range(-a + 3, a - 2, 3 if big else 2):
        for z in (-b, b):
            if abs(x) > g + 1 or z > 0:
                for y in ((2, 3, 4) if big else (2,)):
                    if (x, y, z) not in trim:
                        shell[x, y, z] = GLASS
    t = 3 if big else 1                                                                      # the tower stands on the ridge
    base = tall + (b - t if big else b - 1)
    shell |= {(x, y, z): CREAM for x in range(-t, t + 1) for z in range(-t, t + 1) for y in range(base, tall + tower) if max(abs(x), abs(z)) == t}
    trim |= {(x, y, z): (155, 2) for x in (-t, t) for z in (-t, t) for y in range(base, tall + tower)} | {(x, tall + tower, z): WHITE for x in range(-t, t + 1) for z in range(-t, t + 1)}
    face = tall + tower - (3 if big else 2)
    for x, z in ((0, -t), (0, t), (t, 0), (-t, 0)):
        for s in range(-t + 1, t):
            for u in range(-t + 1, t):
                place = (s if x == 0 else x, face + u, z if x == 0 else s)
                trim[place] = BLACK if (s, u) in ((0, 0), (0, 1), (1, 0)) and big else YELLOW if not big else WHITE
    for n in range(t + 2):
        r = t + 1 - n
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if max(abs(x), abs(z)) == r or n == 0:
                    tiles[x, tall + tower + 1 + n * (2 if big else 1), z] = VERDIGRIS
                    if big and n <= t:
                        q = max(0, r - (max(abs(x), abs(z)) == r and r > 0) * 0)
                        tiles[x, tall + tower + 2 + n * 2, z] = VERDIGRIS if max(abs(x), abs(z)) <= q and max(abs(x), abs(z)) >= r - 1 else None
    peak = tall + tower + 1 + (t + 1) * (2 if big else 1)
    tiles |= {(0, peak + n, 0): FENCE for n in range(1, 5 if big else 3)}
    cloth |= {(1 + n, peak + (4 if big else 2) - u, 0): CLOTH for n in range(4 if big else 2) for u in range(2 if big else 1)}
    for x in ((-g - 3, g + 3) if big else (-3, 3)):                                          # the team's banners by the gate
        cloth |= {(x, y, -b - 1): CLOTH for y in range(1, tall)}
    for x in (-a + 2, a - 2):
        rooms |= {(x, 0, b - 1): SHELF, (x, 1, b - 1): SHELF, (x - (1 if x > 0 else -1), 0, b - 1): BENCH}
    rooms |= {(x, 0, 1): (126, 10) for x in range(-2, 3)} | {(x, 0, 2): (SPRUCE_STAIR, SOUTH) for x in (-1, 1)} if big else {}
    rooms |= {(x, 3, b - 1): (50, 4) for x in (-g - 1, g + 1)}
    trim |= {(x, tall, z): (162, 9) for x in ((-5, 0, 5) if big else (0,)) for z in range(-b + 1, b)}
    return recipe("house", floor=floor, shell=shell, tiles=tiles, trim=trim, rooms=rooms, cloth=cloth)


# ---------------------------------------------------------------- balloon and windmill

def balloon(radius=12, tones=(CORAL_WOOL, WOOL, YELLOW), belt=TEAL, gores=12, watch=False):
    """A hot air balloon with its basket on the ground, an envelope in gores with a zigzag belt, and lines from its mouth to the basket.

    With `watch` it is the stand of the observers: the basket is wide and has no gate."""
    r, side = radius, 2 if radius > 9 or watch else 1
    solid, skin, basket, lines = {}, {}, {}, {}
    mouth = round(r * .85) + 2
    tall = round(r * 2.25)
    for y in range(tall + 1):
        t = y / tall
        wide = r * math.sqrt(max(0, 1 - ((t - .62) / .38) ** 2)) if t > .62 else side + .8 + (r - side - .8) * math.sin(t / .62 * math.pi / 2) ** 1.15
        for x in range(-r - 1, r + 1):
            for z in range(-r - 1, r + 1):
                if math.hypot(x + .5, z + .5) <= wide:
                    solid[x, y + mouth, z] = t
    near = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if 0 < abs(i) + abs(j) + abs(k) < 3]
    for (x, y, z), t in solid.items():
        if y > mouth and all((x + i, y + j, z + k) in solid for i, j, k in near) or y == mouth and math.hypot(x + .5, z + .5) < side + .3:
            continue
        turn = (math.atan2(z + .5, x + .5) / math.tau + 1) % 1 * gores
        n = int(turn)
        wave = abs(turn - n - .5) * 2 * r * .22
        up = (t * tall) - tall * .44 - wave
        skin[x, y, z] = belt if 0 <= up < r * .24 else BLUE if t < .1 and r > 9 else tones[n % len(tones)]
    s = side
    for x in range(-s - 1, s + 1):
        for z in range(-s - 1, s + 1):
            basket[x, 0, z] = SPRUCE
            if x in (-s - 1, s) or z in (-s - 1, s):
                basket[x, 1, z] = HAY if r > 9 else OAK
                if r > 9:
                    basket[x, 2, z] = (171, 12) if (x in (-s - 1, s)) != (z in (-s - 1, s)) else FENCE
    if not watch:
        for y in (1, 2):
            for x in (-1, 0):
                basket[x, y, -s - 1] = None
    for x in (-s - 1, s):
        for z in (-s - 1, s):
            for y in range(2, mouth + r):
                lines[x, y, z] = FENCE
                if any((x + i, y, z + j) in skin for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) or (x, y + 1, z) in skin:
                    break
    burner, rows = mouth - 1, (-1, 0)
    lines |= {(x, burner, z): BARS for x in range(-s - 1, s + 1) for z in rows} | {(x, burner, z): STEEL for x in (-1, 0) for z in rows}
    lines |= {(x, burner + 1, z): (95, 1) for x in (-1, 0) for z in rows}
    lines = {place: block for place, block in lines.items() if place not in skin}
    return recipe("object", basket=basket, skin=skin, lines=lines)


def windmill(tall=15, foot=6, reach=11):
    """A smock mill: eight white sides that lean in, a gallery, a dark cap and four sails toward -z."""
    wall, cap, sail, inside = {}, {}, {}, {}
    big = reach > 8
    oct_ = lambda x, z: max(abs(x), abs(z), (abs(x) + abs(z)) / 1.42)
    for y in range(tall + 1):
        r = foot - y * (foot * .42) / tall
        for x in range(-foot, foot + 1):
            for z in range(-foot, foot + 1):
                d = oct_(x, z)
                if d <= r + .3:
                    if d > r - .85 or y == tall:
                        wall[x, y, z] = BRICK if y < 2 else WHITE if y % 6 else SPRUCE
                    elif y == 0:
                        inside[x, y, z] = SPRUCE
    door = -foot
    for y in (1, 2):
        for z in range(door, door + 3):
            wall[0, y, z] = None
    wall[0, 0, door - 1] = (BRICK_STAIR, SOUTH)
    if big:
        for z in range(-foot, foot + 1):
            for y in (7, 8):
                for place in ((foot, y, 0), (foot - 1, y, 0), (foot - 2, y, 0), (-foot, y, 0), (-foot + 1, y, 0), (-foot + 2, y, 0)):
                    if place in wall:
                        wall[place] = GLASS
        for x in range(-foot - 1, foot + 2):                                                # the gallery
            for z in range(-foot - 1, foot + 2):
                d = oct_(x, z)
                if foot - 1.6 < d <= foot + 1.3 and (x, 5, z) not in wall:
                    wall[x, 5, z] = SPRUCE
                    if d > foot + .4:
                        wall[x, 6, z] = FENCE
        inside |= {(2, 1, 2): HAY, (3, 1, 2): HAY, (2, 1, 3): HAY, (-3, 1, 1): BIRCH, (-3, 1, 2): BIRCH, (-3, 2, 1): BIRCH, (0, 1, 1): STEEL, (0, 2, 1): (44, 0)} | {(0, y, 1): (17, 1) for y in range(3, tall)}
    c = round(foot * .58) + (1 if big else 0)
    for n in range(c + 1):
        r = c - n
        for z in range(-c - 1, c + 1):
            for x in range(-r, r + 1):
                if abs(x) == r or z in (-c - 1, c) or n == 0:
                    cap[x, tall + 1 + n, z] = DARK
    hub = (0, tall + 1 + (1 if big else 0), -c - 2)
    cap |= {hub: (17, 5), (0, hub[1], -c - 3): (17, 5)}
    zs = -c - 3
    for ux, uy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):                                     # sails on the slant, each a stepped arm with a lattice beside it
        for n in range(1, round(reach * .8) + 1):
            x, y = ux * n, hub[1] + uy * n
            sail[x, y, zs] = sail[x - ux, y, zs] = DARK
            if n > 1:
                for w in range(1, 3 if big else 2):
                    sail[x - ux * (w + 1) if ux == uy else x, y if ux == uy else y - uy * w, zs] = WOOL
    return recipe("object", wall=wall, inside=inside, cap=cap, sail=sail)


# ---------------------------------------------------------------- what drives, floats, grows and lies about

def car(tone, mini=False):
    """A car of the fifties, its bonnet toward -z."""
    if mini:
        body = {(x, 0, z): tone for x in (-1, 0, 1) for z in range(-2, 3)} | {(x, 0, z): BLACK for x in (-1, 1) for z in (-1, 1)}
        return recipe("object", body=body, top={(x, 1, z): GLASS for x in (-1, 0, 1) for z in (0, 1)} | {(x, 2, z): (44, 7) for x in (-1, 0, 1) for z in (0, 1)} | {(0, 0, -2): STEEL} | {(x, 1, z): (171, {RED: 14, OCHRE: 1, (168, 1): 9, GREEN: 13}[tone]) for x in (-1, 0, 1) for z in (-2, -1, 2)})
    body, top = box(-2, 2, 1, 1, -4, 4, tone) | box(-1, 1, 0, 0, -4, 4, STEEL), {}
    body |= {(x, 0, z): BLACK for x in (-2, 2) for z in (-3, -2, 2, 3)} | {(x, 0, z): tone for x in (-2, 2) for z in (-1, 0, 1)}
    body |= {(x, 1, -4): (155, 0) for x in (-2, 2)} | {(x, 1, -4): BARS for x in (-1, 0, 1)} | {(x, 0, -4): STEEL for x in range(-2, 3)} | {(x, 0, 4): STEEL for x in range(-2, 3)} | {(x, 1, 4): RED for x in (-2, 2)}
    top |= {(x, 2, z): GLASS for x in range(-2, 3) for z in range(-1, 3)} | {(x, 2, z): None for x in (-1, 0, 1) for z in (0, 1)} | {(x, 2, 0): tone for x in (-2, 2)}
    top |= {(x, 3, z): (44, 7) for x in range(-2, 3) for z in range(-1, 3)}
    return recipe("object", body=body, top=top)


def smack(tone, mini=False):
    """A fishing boat along z with a wheelhouse and a short mast. y 0 is the top course of the water."""
    n, w = (6, 2) if not mini else (3, 1)
    hull, house_ = {}, {}
    for z in range(-n, n + 1):
        r = w if z > -n + 2 else 1 if z > -n else 0
        for x in range(-r, r + 1):
            hull[x, 0, z] = SPRUCE
            if abs(x) == r or abs(z) == n or z == -n + 1:
                hull[x, 1, z] = tone if z > -n else WHITE
    z = n - 3 if not mini else 1
    house_ |= {(x, 1, z + k): WHITE for x in (-1, 0, 1) for k in ((0, 1) if not mini else (0,))} | {(x, 2, z + k): GLASS for x in (-1, 0, 1) for k in ((0, 1) if not mini else (0,))} | {(x, 3, z + k): tone for x in (-1, 0, 1) for k in ((-1, 0, 1) if not mini else (0,))}
    house_ |= {(0, y, -1): FENCE for y in range(1, 7 if not mini else 5)} | ({(0, 5, k): FENCE for k in range(-4, 0)} | {(-1, 1, 0): BIRCH, (1, 1, -2): HAY} if not mini else {})
    return recipe("object", hull=hull, house=house_)


def jetty(long=9, wide=5, legs=8):
    """A jetty from the quay toward -z. y 0 is its deck; its piles go down to the bed."""
    deck, pile = {}, {}
    a = wide // 2
    for z in range(-long + 1, 1):
        for x in range(-a - 1, a + 1):
            deck[x, 0, z] = SPRUCE if z % 4 else DARK
    for z in range(-long + 2, 1, 4):
        for x in (-a - 1, a):
            pile |= {(x, y, z): (17, 1) for y in range(-legs, 0)}
            if wide > 3:
                pile |= {(x, 1, z): (17, 1)}
    return recipe("bridge", deck=deck, pile=pile)


def tree(tall=9, reach=3, leaf=(18, 4), log=(17, 12), seed=0):
    """A round tree: a trunk with bark all round, a crown of three balls."""
    trunk = {(0, y, 0): log for y in range(tall - 1)}
    crown = {}
    turn = seed * 2.1
    for dx, dy, dz, r in ((0, 0, 0, reach), (math.cos(turn) * reach * .55, -reach * .4, math.sin(turn) * reach * .55, reach * .72), (-math.cos(turn) * reach * .5, -reach * .1, -math.sin(turn) * reach * .5, reach * .7)):
        for x in range(-reach * 2, reach * 2 + 1):
            for y in range(-reach - 2, reach + 1):
                for z in range(-reach * 2, reach * 2 + 1):
                    if math.dist((x, y * 1.12, z), (dx, dy, dz)) <= r + .25:
                        crown[x, tall - 1 + y, z] = leaf
    return recipe("tree", crown=crown, trunk=trunk)


def small(mini):
    """The goods and the furniture of quay, street and meadow."""
    lamp = {(0, 0, 0): (139, 0)} | {(0, y, 0): FENCE for y in range(1, 4 if not mini else 3)}
    head = 4 if not mini else 3
    lamp |= {(0, head, 0): DARK} | {(x, head, z): (50, way) for x, z, way in ((1, 0, 1), (-1, 0, 2), (0, 1, 3), (0, -1, 4))}
    crates = box(0, 1, 0, 1, 0, 1, BIRCH) | {(2, 0, 0): OAK, (2, 0, 1): OAK, (0, 0, 2): SPRUCE, (0, 2, 0): OAK, (1, 0, -1): HAY} if not mini else {(0, 0, 0): BIRCH, (1, 0, 0): OAK, (0, 1, 0): OAK, (0, 0, 1): SPRUCE}
    casks = {(0, 0, 0): (17, 1), (1, 0, 0): (17, 1), (0, 0, 1): (17, 1), (0, 1, 0): (17, 1)} | {(0, 2, 0): (96, 0), (1, 1, 0): (96, 0), (0, 1, 1): (96, 0)}
    pots = {(x, 0, z): (85, 0) for x in range(3) for z in range(2)} | {(0, 1, 0): (85, 0), (1, 1, 0): (85, 0)} | {(2, 1, 0): (171, 14), (0, 2, 0): (171, 4)}
    nets = {(x, y, 0): FENCE for x in (-2, 2) for y in range(3)} | {(x, 2, 0): FENCE for x in (-1, 0, 1)} | {(x, 1, 0): (30, 0) for x in (-1, 0, 1)}
    seat = {(x, 0, 0): (SPRUCE_STAIR, SOUTH) for x in (-1, 0, 1)}
    bales = {(0, 0, 0): (170, 4), (1, 0, 0): (170, 4), (0, 0, 1): (170, 4), (0, 1, 0): (170, 0)}
    buoy = {(0, 0, 0): (35, 14), (0, 1, 0): WOOL, (0, 2, 0): (35, 14), (0, 3, 0): (50, 5)}
    bed = {(x, 0, z): SPRUCE for x in range(4) for z in (0, 2)} | {(x, 0, 1): SPRUCE for x in (0, 3)} | {(x, 0, 1): (2, 0) for x in (1, 2)} | {(1, 1, 1): (38, 4), (2, 1, 1): (38, 6)}
    dinghy = {(x, 0, z): OAK for x in (-1, 0, 1) for z in range(-1, 3)} | {(0, 0, -2): OAK} | {(x, 1, z): DARK for x in (-1, 1) for z in range(-1, 3)} | {(0, 1, 2): DARK, (0, 1, -2): DARK, (0, 1, 0): (126, 1)}
    return {name: recipe("object", body=blocks) for name, blocks in (("lamp", lamp), ("crates", crates), ("casks", casks), ("pots", pots), ("nets", nets), ("seat", seat), ("bales", bales), ("buoy", buoy), ("bed", bed), ("dinghy", dinghy))} | {
        f"stall-{n}": recipe("object", post={(x, y, z): FENCE for x in (-2, 2) for z in (-1, 1) for y in range(3)} | {(x, 0, -1): SPRUCE for x in (-1, 0, 1)} | {(-1, 1, -1): (171, tone[1]), (0, 1, -1): (171, 4), (1, 1, -1): (171, 5)},
                             awning={(x, 3, z): tone if x % 2 else WOOL for x in range(-2, 3) for z in range(-2, 2)}) for n, tone in enumerate((TEAL, CORAL_WOOL))}


def kit(mini=False):
    """Every thing of the map by name, at the size of the full map or of the mini."""
    if mini:
        town = lambda tone, floors=1, deep=7, **rest: house(tone, 5, deep, floors, 3, **rest)
        homes = {"red-tall": town(RED, 2), "ochre": town(OCHRE), "white": town(CREAM, 2, 5), "green": town(GREEN, 1), "slate": town(SLATE, 2), "red": town(RED, 1, 5), "ochre-tall": town(OCHRE, 2, 5),
                 "shed-red": house(RED, 5, 5, 1, 3, chimney=False), "shed-ochre": house(OCHRE, 5, 5, 1, 3, chimney=False), "shed-green": house(GREEN, 5, 5, 1, 3, chimney=False),
                 "store-red": house(RED, 7, 9, 1, 4, gate=True), "store-slate": house(SLATE, 7, 7, 1, 4, gate=True), "barn": house(RED, 7, 7, 1, 4, gate=True)}
        trees = {"oak": tree(5, 2, seed=1), "oak-low": tree(4, 2, seed=2), "birch": tree(6, 2, (18, 6), (17, 14), 3), "oak-high": tree(6, 2, seed=4)}
        return {**homes, **trees, **small(True), "brig": brig(15, 3, False), "yard": yard(True), "hall": hall(5, 3, 4, 5), "balloon": balloon(6, gores=8), "balloon-watch": balloon(6, (TEAL, WOOL), YELLOW, 8, True),
                "mill": windmill(8, 3, 6), "jetty": jetty(4, 3, 4), **{f"car-{n}": car(tone, True) for n, tone in enumerate((RED, OCHRE, (168, 1), GREEN))}, "smack": smack(TEAL, True), "smack-red": smack(CORAL_WOOL, True)}
    homes = {"red-tall": house(RED, 9, 11, 2), "ochre": house(OCHRE, 9, 9, 1), "white": house(CREAM, 9, 9, 2), "green": house(GREEN, 9, 11, 1), "slate": house(SLATE, 9, 11, 2), "red": house(RED, 9, 9, 1), "ochre-tall": house(OCHRE, 9, 9, 2),
             "shed-red": house(RED, 7, 7, 1, chimney=False), "shed-ochre": house(OCHRE, 7, 7, 1, chimney=False), "shed-green": house(GREEN, 7, 7, 1, chimney=False),
             "store-red": house(RED, 13, 17, 1, 7, gate=True), "store-slate": house(SLATE, 13, 13, 1, 7, gate=True), "barn": house(RED, 11, 15, 1, 6, gate=True)}
    trees = {"oak": tree(9, 3, seed=1), "oak-low": tree(7, 3, seed=2), "birch": tree(10, 2, (18, 6), (17, 14), 3), "oak-high": tree(11, 4, seed=4)}
    return {**homes, **trees, **small(False), "brig": brig(), "yard": yard(), "hall": hall(), "balloon": balloon(), "balloon-watch": balloon(12, (TEAL, WOOL), YELLOW, 12, True), "mill": windmill(), "jetty": jetty(9, 6, 8),
            **{f"car-{n}": car(tone) for n, tone in enumerate((RED, OCHRE, (168, 1), GREEN))}, "smack": smack(TEAL), "smack-red": smack(CORAL_WOOL)}


ALL = kit() | {f"mini-{name}": thing for name, thing in kit(True).items()}
