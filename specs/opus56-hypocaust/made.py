"""What stands on Hypocaust, block by block. Every recipe is a set of parts, {(x, y, z): (id, data)}, y 0 its lowest course.

The bath is built in bays: a pier every five blocks where a length allows it, a panel between two piers, a cornice over them.
White is what carries, red brick is what fills, teal is water, glass and domes. Nothing is mixed at random."""
import math

QUARTZ, CHISELED, PILLAR = (155, 0), (155, 1), (155, 2)
CLAY, BRICK, STONE, CARVED = (172, 0), (45, 0), (24, 2), (24, 1)
TEAL, DARK = (168, 1), (168, 2)
SLAB, SLAB_UP, TILE_SLAB, TILE_SLAB_UP = (44, 7), (44, 15), (44, 4), (44, 12)
WHITE_STAIR, TILE_STAIR, STONE_STAIR, WOOD_STAIR = 156, 108, 128, 134
SPRUCE, SPRUCE_LOG, FENCE = (5, 1), (17, 1), (188, 0)
GLOW, WATER = (89, 0), (9, 0)
LEAF, DARK_LEAF, VINE_LEAF = (18, 4), (18, 5), (161, 4)
RISES = {(1, 0): 0, (-1, 0): 1, (0, 1): 2, (0, -1): 3}                     # the side a stair climbs to
POT = "68c600736ed9021a7fe722988d0a418177a2d230bef4380e3016e575c7f7dac6"  # headdb.net 23522, a clay pot


def stair(block, x, z, over=False):
    """A stair of `block` whose back lies toward x, z; `over` hangs it upside down."""
    return (block, RISES[x, z] + (4 if over else 0))


STAIRS = {WHITE_STAIR, TILE_STAIR, STONE_STAIR, WOOD_STAIR}


def turned(blocks, times):
    """The blocks turned `times` quarter turns clockwise about 0, 0: north goes east."""
    for _ in range(times % 4):
        out = {}
        for (x, y, z), (block, data) in blocks.items():
            if block in STAIRS:
                side = next(at for at, value in RISES.items() if value == data % 4)
                data = RISES[-side[1], side[0]] + (data & 4)
            elif (block, data) in ((155, 3), (155, 4)):
                data = 7 - data
            elif block in (17, 162) and data >= 4:
                data ^= 12
            elif block in (62, 61, 144, 177, 68, 106):
                if block == 106:
                    data = {1: 2, 2: 4, 4: 8, 8: 1}[data]
                else:
                    data = {2: 5, 5: 3, 3: 4, 4: 2}.get(data, data)
            out[-z, y, x] = (block, data)
        blocks = out
    return blocks


def moved(blocks, x=0, y=0, z=0):
    return {(a + x, b + y, c + z): block for (a, b, c), block in blocks.items()}


def drawn(test, along, up, block, stairs, low, high):
    """A curve in the plane of a wall: full blocks, stairs and slabs by which quarters of a cell `test(a, y)` holds."""
    out = {}
    for a in along:
        for y in up:
            held = [[test(a + i, y + k) for i in (-.25, .25)] for k in (-.25, .25)]
            count = sum(map(sum, held))
            if count == 4:
                out[a, y] = block
            elif count == 3:
                right = held[0][1] and held[1][1]
                over = not (held[0][0] and held[0][1])
                out[a, y] = (stairs, (0 if right else 1) + (4 if over else 0))
            elif all(held[0]):
                out[a, y] = low
            elif all(held[1]):
                out[a, y] = high
    return out


# ---------------------------------------------------------------- walls in bays

def arcade(piers, tall, arched=True, foot=True):
    """A row of half piers on a wall, one block deep, at the places `piers` along x; the wall lies behind it at z 1.
    An arch of stairs joins them under a cornice. y 0 is the ground, `tall` the courses up to the wall's top."""
    out, last = {}, piers[-1]
    for x in range(last + 1):
        if x in piers:
            for y in range(tall - 1):
                out[x, y, 0] = PILLAR
            out[x, 0, 0] = CHISELED if foot else PILLAR
            out[x, tall - 2, 0] = CHISELED
        elif arched and tall > 3:
            west, east = x - 1 in piers, x + 1 in piers
            out[x, tall - 2, 0] = stair(WHITE_STAIR, -1, 0, True) if west else stair(WHITE_STAIR, 1, 0, True) if east else SLAB_UP
        out[x, tall - 1, 0] = stair(WHITE_STAIR, 0, 1, True)
    return out


def closed_hall(wide, deep, piers_x, piers_z):
    """A closed building of the bath: piers stand a block before their panels, each panel with a blind window under an arch."""
    out = {}
    for x in range(wide):
        for z in range(deep):
            if 0 < x < wide - 1 and 0 < z < deep - 1:
                out[x, 9, z] = CLAY
    for side, length, piers in ((0, wide, piers_x), (1, deep, piers_z), (2, wide, piers_x), (3, deep, piers_z)):
        face = {}
        for a in range(length):
            if a in piers:
                for y in range(1, 8):
                    face[a, y, 0] = PILLAR
                face[a, 0, 0] = STONE
                face[a, 7, 0] = CHISELED
            else:
                face[a, 0, 0] = stair(STONE_STAIR, 0, 1)
                face[a, 0, 1] = STONE
                for y in range(1, 8):
                    face[a, y, 1] = BRICK if y in (1, 7) else CLAY
                before = max(p for p in piers if p < a)
                after = min(p for p in piers if p > a)
                if after - before > 2:
                    face[a, 7, 0] = (stair(WHITE_STAIR, -1, 0, True) if a == before + 1 else
                                     stair(WHITE_STAIR, 1, 0, True) if a == after - 1 else SLAB_UP)
                    if before + 1 < a < after - 1:
                        face.update({(a, y, 1): DARK for y in (4, 5, 6)})
                        face[a, 3, 1] = QUARTZ
                        face[a, 3, 0] = SLAB_UP
            face[a, 8, 0] = QUARTZ
            face[a, 9, 0] = QUARTZ
            face[a, 10, 0] = SLAB
            if 0 < a < length - 1:
                face[a, 8, 1] = QUARTZ
        shift = {0: (0, 0), 1: (wide - 1, 0), 2: (wide - 1, deep - 1), 3: (0, deep - 1)}[side]
        for at, block in moved(turned(face, side), shift[0], 0, shift[1]).items():
            out.setdefault(at, block)
    return out


def hipped(x0, x1, z0, z1, base, courses):
    """A tiled roof that climbs from the rim x0..x1, z0..z1 for `courses` courses."""
    out = {}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            away = {(1, 0): x - x0, (-1, 0): x1 - x, (0, 1): z - z0, (0, -1): z1 - z}
            edge = min(away.values())
            if edge >= courses:
                continue
            sides = [side for side, at in away.items() if at == edge]
            out[x, base + edge, z] = (TILE_STAIR, RISES[sides[0]])
            for y in range(base, base + edge):
                out[x, y, z] = BRICK
    return out


def dome(middle, base, radius, tall, skin, rib, open_top=0.0):
    """A shell of a dome about the corner `middle`, its lowest course in `rib`."""
    out, reach = {}, int(radius) + 1
    inside = lambda x, y, z: math.hypot(x, z, y / tall) <= radius
    for y in range(int(radius * tall) + 1):
        for i in range(-reach, reach):
            for k in range(-reach, reach):
                x, z = i + .5, k + .5
                if not inside(x, y, z) or math.hypot(x, z) < open_top:
                    continue
                if all(inside(x + a, y + b, z + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (1, 1, 0), (-1, 1, 0), (0, 1, 1), (0, 1, -1))):
                    continue
                out[middle + i, base + y, middle + k] = rib if y == 0 else skin
    return out


def closed_bath():
    """The bath over the heating passage: sixteen square, a tiled skirt, a drum with windows and a ribbed teal dome."""
    out = closed_hall(16, 16, (0, 5, 10, 15), (0, 5, 10, 15))
    out.update(hipped(1, 14, 1, 14, 10, 2))
    for x in range(16):
        for z in range(16):
            far = math.hypot(x - 7.5, z - 7.5)
            if far < 6.1:
                for y in (10, 11, 12):
                    if far >= 5 or y == 10:
                        window = y == 11 and (min(abs(x - 7.5), abs(z - 7.5)) in (1.5, 2.5)) and far > 5
                        out[x, y, z] = DARK if window else QUARTZ
                if y == 12 and far >= 5:
                    out[x, 12, z] = QUARTZ
    out.update(dome(8, 13, 5.7, .8, TEAL, DARK))
    top = 13 + int(5.7 * .8)
    for x in (7, 8):
        for z in (7, 8):
            out[x, top + 1, z] = CHISELED
            out[x, top + 2, z] = SLAB
    return out


def changing_rooms():
    """The long low hall before the flag hall, closed too, under a tiled roof."""
    out = closed_hall(23, 7, (0, 5, 9, 13, 17, 22), (0, 6))
    out.update(hipped(1, 21, 1, 5, 10, 3))
    for x in range(3, 20):
        out[x, 12, 3] = TILE_SLAB
    return {at: block for at, block in out.items()}


def porch(wide, columns, gable):
    """A porch along x, three deep, open to the north: slim columns under spread capitals, a beam, tiles and a gable
    over the bay `gable`."""
    out = {}
    for x in range(wide):
        out[x, 6, 0] = QUARTZ
        out[x, 5, 1] = out[x, 5, 2] = SLAB_UP
        out[x, 6, 1] = out[x, 6, 2] = CLAY
        out[x, 7, 0] = stair(TILE_STAIR, 0, 1)
        out[x, 7, 1] = out[x, 7, 2] = BRICK
        out[x, 8, 1] = stair(TILE_STAIR, 0, 1)
        out[x, 8, 2] = BRICK
        out[x, 5, 0] = SLAB_UP
    for x in columns:
        for y in range(5):
            out[x, y, 0] = CHISELED if y == 0 else PILLAR
        out[x, 5, 0] = CHISELED
        for side in (-1, 1):
            if 0 <= x + side < wide and x + side not in columns:
                out[x + side, 5, 0] = stair(WHITE_STAIR, -side, 0, True)
    west, east = gable
    for x in range(west, east + 1):                                        # a white rake of slabs and blocks, one up for two along
        away = min(x - west, east - x)
        top = 7 + away // 2
        for y in range(7, top):
            out[x, y, 0] = CLAY
            out[x, y, 1] = BRICK
        out[x, top, 0] = QUARTZ if away % 2 else SLAB
        out[x, top, 1] = BRICK if away % 2 else TILE_SLAB
        out.pop((x, top + 1, 1), None)
    return out


# ---------------------------------------------------------------- the flag hall

def hall_wall(gate=None, opening=None):
    """One wall of the flag hall along x, 23 long, seen from outside at z 0 with its piers at z -1. Over the cornice stands one
    great arched window with two mullions. `gate` is a doorway from the ground, `opening` one over the ledge."""
    wall, piers, span, middle = {}, {}, 23, 11
    ring = lambda a, y: 7.35 < math.hypot(a - middle, y - 7.5) <= 9.2 and y > 7.4
    arch = drawn(ring, range(span), range(8, 18), QUARTZ, WHITE_STAIR, SLAB, SLAB_UP)
    for a in range(span):
        for y in range(8):
            wall[a, y, 0] = STONE if y == 0 else BRICK if y in (1, 5) else QUARTZ if y == 7 else CLAY
        piers[a, 7, -1] = stair(WHITE_STAIR, 0, 1, True)
        if a <= 1 or a >= span - 2:
            for y in range(8, 11):
                wall[a, y, 0] = PILLAR if y < 10 else CHISELED
            wall[a, 11, 0] = SLAB
    for (a, y), block in arch.items():
        if 1 < a < span - 2 or y > 10:
            wall[a, y, 0] = block
    for a in (middle - 3, middle + 3):
        for y in range(8, 15):
            if (a, y, 0) not in wall:
                wall[a, y, 0] = PILLAR
        wall[a, 8, 0] = CHISELED
    for side in (-1, 0, 1):
        wall[middle + side, 17, 0] = QUARTZ if side == 0 else SLAB
    for a in (0, 13, 17, 22) if gate else (0, 4, 8, 14, 18, 22):
        for y in range(7):
            piers[a, y, -1] = CHISELED if y in (0, 6) else PILLAR
    if gate:
        west, east = gate
        centre = (west + east) / 2
        hole = lambda a, y: abs(a - centre) < (east - west + 1) / 2 and (y < 3.4 or math.hypot(a - centre, (y - 3.4) * 1.25) < 2.6)
        for a in range(west, east + 1):
            for y in range(6):
                wall.pop((a, y, 0), None)
        frame = drawn(lambda a, y: not hole(a, y) and y < 5.5, range(west, east + 1), range(3, 6), QUARTZ, WHITE_STAIR, SLAB, SLAB_UP)
        wall.update({(a, y, 0): block for (a, y), block in frame.items()})
        for a in (west - 1, east + 1):
            for y in range(7):
                piers[a, y, -1] = CHISELED if y in (0, 6) else PILLAR
            wall.update({(a, y, 0): QUARTZ for y in range(7)})
        wall.update({(a, 6, 0): CHISELED for a in range(west, east + 1)})
    if opening:
        for a in range(opening[0], opening[1] + 1):
            for y in range(8):
                wall.pop((a, y, 0), None)
                piers.pop((a, y, -1), None)
        for a in (opening[0] - 1, opening[1] + 1):
            wall.update({(a, y, 0): QUARTZ for y in range(4, 8)})
        wall[opening[0], 7, 0] = stair(WHITE_STAIR, -1, 0, True)
        wall[opening[1], 7, 0] = stair(WHITE_STAIR, 1, 0, True)
        for a in range(opening[0] + 1, opening[1]):
            wall[a, 7, 0] = SLAB_UP
    return wall, piers


def ledge_row(length, columns):
    """Half columns and a lip of stairs under the ledge, along x, the ledge behind them at z -1."""
    out = {}
    for x in range(length):
        out[x, 3, 0] = stair(WHITE_STAIR, 0, -1, True)
        if x in columns:
            out.update({(x, y, 0): PILLAR for y in range(4)})
            out[x, 0, 0] = CHISELED
    return out


def candelabrum():
    """A short thick pedestal with a fire bowl, three square: cover for one player."""
    out = {}
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            if x or z:
                side = (-x, 0) if z == 0 else (0, -z)
                out[x, 0, z] = stair(WHITE_STAIR, *side) if not (x and z) else SLAB
                out[x, 3, z] = stair(WHITE_STAIR, *side, True) if not (x and z) else SLAB_UP
    out.update({(0, 0, 0): QUARTZ, (0, 1, 0): PILLAR, (0, 2, 0): PILLAR, (0, 3, 0): GLOW, (0, 4, 0): TILE_SLAB})
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out[x, 1, z] = out[x, 2, z] = CLAY
    return out


# ---------------------------------------------------------------- the yard

def temple():
    """The round temple in the middle: eight slim columns, a ring beam, and a light dome that is open at its top."""
    out = {}
    for x in range(16):
        for z in range(16):
            far = math.hypot(x - 7.5, z - 7.5)
            if 4.7 < far <= 6.6:
                out[x, 7, z] = QUARTZ
                out[x, 8, z] = QUARTZ if far < 5.9 else SLAB
            elif 6.6 < far <= 7.5:
                side = (1 if x < 7.5 else -1, 0) if abs(x - 7.5) > abs(z - 7.5) else (0, 1 if z < 7.5 else -1)
                out[x, 7, z] = stair(WHITE_STAIR, *side, True)
                out[x, -1, z] = stair(WHITE_STAIR, *side)
    for turn in range(8):
        angle = math.radians(22.5 + 45 * turn)
        x, z = round(7.5 + 5.6 * math.cos(angle)), round(7.5 + 5.6 * math.sin(angle))
        for y in range(7):
            out[x, y, z] = CHISELED if y in (0, 6) else PILLAR
    out.update(dome(8, 9, 5.3, .62, TEAL, DARK, 1.6))
    return out


def planter(length):
    """A clipped hedge in a trough of stone, two deep along x: as high as a player's chest and a little more."""
    out = {}
    for x in range(length):
        for z in (0, 1):
            end = x in (0, length - 1)
            out[x, 0, z] = CARVED if end else stair(STONE_STAIR, 0, 1 if z == 0 else -1, True)
            out[x, 1, z] = (18, 4) if not end else (44, 1)
    return out


def votive():
    """A slim column with a fire bowl."""
    out = {(0, y, 0): PILLAR for y in range(1, 6)}
    out.update({(0, 0, 0): CHISELED, (0, 6, 0): GLOW, (0, 7, 0): TILE_SLAB})
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out[x, 6, z] = stair(WHITE_STAIR, -x, -z, True)
        out[x, 0, z] = stair(WHITE_STAIR, -x, -z)
    return out


def stair_plinth():
    """A plinth three by three in the middle of a flight, its 0, 0, 0 at the north west corner on the lowest of its treads, the
    third row a tread higher: taller than a player from every side, with a fire bowl on a short column."""
    out = {}
    for x in range(3):
        for z in range(3):
            corner = x != 1 and z != 1
            for y in range(1 if z == 2 else 0, 4):
                out[x, y, z] = CHISELED if corner and y in (0, 3) else PILLAR if corner else CLAY if y in (1, 2) else QUARTZ
            out[x, 4, z] = QUARTZ if x == z == 1 else stair(WHITE_STAIR, 1 - x, 0 if x != 1 else 1 - z)
    bowl = {at: block for at, block in votive().items() if at[1] >= 5}
    out.update({(x + 1, y, z + 1): block for (x, y, z), block in bowl.items()})
    return out


def nymphaeum():
    """The fountain in the wall where the aqueduct ends, the wall behind it at x -1: a niche of dark glass under an arch between
    two columns, and a half round basin. The water falls a single block, so nobody swims up to the wall's top."""
    out = {}
    for x in range(0, 4):
        for z in range(-4, 5):
            far = math.hypot(x + .3, z)
            if far <= 3.6:
                out[x, 0, z] = WATER if far <= 2.6 else QUARTZ
    for z in (-4, 4):
        for y in range(5):
            out[0, y, z] = CHISELED if y in (0, 4) else PILLAR
    for z in range(-3, 4):
        out[0, 4, z] = stair(WHITE_STAIR, 0, -1, True) if z == -3 else stair(WHITE_STAIR, 0, 1, True) if z == 3 else QUARTZ
        if abs(z) < 3:
            out[0, 3, z] = SLAB_UP
    out.update({(0, 1, z): CARVED if z else QUARTZ for z in (-1, 0, 1)})
    out[1, 1, 0] = (9, 1)
    return out


def cornice(length):
    return {(x, 0, 0): stair(WHITE_STAIR, 0, 1, True) for x in range(length)}


# ---------------------------------------------------------------- street, garden, upper walk

def pots(*cells):
    """Crates of spruce with clay pots on them: cells of (x, z, courses, pots on top)."""
    wood, jars, holds = {}, {}, []
    for x, z, tall, pot in cells:
        for y in range(tall):
            wood[x, y, z] = SPRUCE_LOG if (x + z + y) % 2 == 0 else SPRUCE
        if pot is not None:
            jars[x, tall, z] = (144, 1)
            holds.append({"at": [x, tall, z], "head": POT, "turn": pot})
    return wood, jars, holds


def garden_wall(length):
    """A free wall along x, a block thick, three high with its coping: posts at both ends and a brick panel."""
    out = {}
    for x in range(length):
        end = x in (0, length - 1)
        out[x, 0, 0] = CHISELED if end else STONE
        out[x, 1, 0] = PILLAR if end else CLAY
        out[x, 2, 0] = CHISELED if end else SLAB
    return out


def bench(length):
    """A stone bench along x with a back, its seat to the north."""
    out = {(x, 0, 0): stair(WHITE_STAIR, 0, 1) for x in range(length)}
    out[0, 0, 0] = out[length - 1, 0, 0] = QUARTZ
    out[0, 1, 0] = out[length - 1, 1, 0] = SLAB
    return out


def cypress(tall):
    """A cypress: a closed narrow crown, full in its middle and pointed."""
    trunk = {(0, y, 0): SPRUCE_LOG for y in range(1, tall - 1)}
    crown = {}
    for y in range(1, tall + 1):
        for x in (-1, 0, 1):
            for z in (-1, 0, 1):
                away = abs(x) + abs(z)
                if (x, y, z) not in trunk and away <= (2 if 2 <= y <= tall - 5 else 1 if y < tall - 1 else 0):
                    crown[x, y, z] = DARK_LEAF
    return {"foot": {(0, 0, 0): SPRUCE_LOG}, "trunk": trunk, "crown": crown}


def pergola():
    """Vines on a frame of wood over the upper walk, on white posts, 8 by 13."""
    posts, wood, vine = {}, {}, {}
    for z in (0, 6, 12):
        for x in (0, 7):
            posts.update({(x, y, z): PILLAR for y in range(4)})
            posts[x, 0, z] = posts[x, 4, z] = CHISELED
    for z in range(-1, 14):
        for x in (0, 7):
            wood[x, 5, z] = (17, 9)
    for z in range(0, 13, 2):
        for x in range(1, 7):
            wood[x, 5, z] = (126, 9)
    for z in range(-1, 14):
        for x in range(0, 8):
            if (z % 6) in (5, 0, 1) and x in (0, 1, 2, 5, 6, 7) or x in (0, 7):
                vine[x, 6, z] = LEAF
    return posts, wood, vine


def pila(courses):
    """The brick plates at the foot and the head of a heating pillar; the pillar itself is ground."""
    out = {}
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            if x or z:
                side = (-x, 0) if x else (0, -z)
                if not (x and z):
                    out[x, courses - 1, z] = stair(TILE_STAIR, *side, True)
                else:
                    out[x, courses - 1, z] = TILE_SLAB_UP
    return out


def stoves(length):
    """A bank of stoves along x against the passage wall behind it at z 1: lit mouths between brick piers."""
    out = {}
    for x in range(length):
        pier = x % 3 == 0
        for y in range(3):
            out[x, y, 0] = BRICK if pier or y != 1 else (62, 2)
        out[x, 3, 0] = TILE_SLAB if not pier else BRICK
    return out


# ---------------------------------------------------------------- the spawn house

def villa():
    """The spawn: eleven wide and nine deep, a gabled front to the north, doors three wide to the north and the east."""
    wide, deep, out = 11, 9, {}
    piers_x, piers_z = (0, 3, 7, 10), (0, 2, 6, 8)
    for x in range(wide):
        for z in range(deep):
            if not (x in (0, wide - 1) or z in (0, deep - 1)):
                continue
            on_side = x in (0, wide - 1) and z not in (0, deep - 1)
            pier = z in piers_z if on_side else x in piers_x
            for y in range(5):
                out[x, y, z] = (CHISELED if y in (0, 4) else PILLAR) if pier else STONE if y == 0 else BRICK if y == 4 else CLAY
            out[x, 5, z] = QUARTZ
    for a in (4, 5, 6):
        for y in range(4):
            out.pop((a, y, 0), None)
        out[a, 4, 0] = SLAB_UP if a == 5 else stair(WHITE_STAIR, -1 if a == 4 else 1, 0, True)
    for a in (3, 4, 5):
        for y in range(4):
            out.pop((wide - 1, y, a), None)
        out[wide - 1, 4, a] = SLAB_UP if a == 4 else stair(WHITE_STAIR, 0, -1 if a == 3 else 1, True)
    for y in range(4):                                                     # the east door lies between piers of its own
        out[wide - 1, y, 2] = CHISELED if y == 0 else PILLAR
        out[wide - 1, y, 6] = CHISELED if y == 0 else PILLAR
    roof = {}
    for z in range(-1, deep):
        for x in range(-1, wide + 1):
            step = min(x + 1, wide - x)
            side = 1 if x < 5 else -1
            if x == 5:
                roof[x, 5 + 6, z] = TILE_SLAB
                roof[x, 10, z] = BRICK
            elif x >= 0 or True:
                roof[x, 5 + step, z] = stair(TILE_STAIR, side, 0)
                if 0 <= x < wide and step > 1:
                    roof[x, 4 + step, z] = BRICK if z in (0, deep - 1) else stair(TILE_STAIR, -side, 0, True)
    for x in range(1, wide - 1):
        for y in range(6, 4 + min(x + 1, wide - x)):
            out[x, y, 0] = out[x, y, deep - 1] = QUARTZ if y == 6 else CLAY
    out[5, 7, 0] = CHISELED
    roof = {at: block for at, block in roof.items() if at not in out}
    lights = {(1, 4, 1): GLOW, (wide - 2, 4, 1): GLOW, (1, 4, deep - 2): GLOW, (wide - 2, 4, deep - 2): GLOW}
    for (x, y, z) in list(lights):
        lights[x, 3, z] = SLAB_UP
    return out, roof, lights


def cloth(*at, side=2):
    """Hanging banners in the team's colour: (x, y, z) each, on a wall that lies behind them; `side` 2 faces north."""
    return ({place: (177, side) for place in at},
            [{"at": list(place), "color": "team", "patterns": [{"pattern": "tt", "color": "white"}, {"pattern": "bt", "color": "white"}]} for place in at])


# ---------------------------------------------------------------- the aqueduct and the place to watch from

def aqueduct(length, foot, piers):
    """An aqueduct along x, five wide, its deck at course 0 and its piers (first block of each, two long) down to `foot`."""
    out = {}
    for first in piers:
        for x in (first, first + 1):
            for z in range(-2, 3):
                for y in range(foot, 0):
                    out[x, y, z] = QUARTZ if y in (foot, -6) else STONE if abs(z) == 2 else BRICK if y % 4 == 0 else CLAY
    for west, east in zip(piers, piers[1:]):
        a, b = west + 2, east - 1
        centre, half = (a + b) / 2, (b - a + 1) / 2
        ring = lambda x, y: math.hypot(x - centre, y + 1.5 + half) > half and y > -1.5 - half
        for (x, y), block in drawn(ring, range(a, b + 1), range(-2 - int(half), 0), STONE, STONE_STAIR, (44, 1), (44, 9)).items():
            for z in range(-2, 3):
                out[x, y, z] = block
    for x in range(length):
        for z in range(-2, 3):
            side = abs(z) == 2
            out[x, 0, z] = QUARTZ if side else TEAL
            out[x, 1, z] = QUARTZ if side or x == length - 1 else WATER
            if side or x == length - 1:
                out[x, 2, z] = SLAB
        out[x, 0, -3] = stair(WHITE_STAIR, 0, 1, True)
        out[x, 0, 3] = stair(WHITE_STAIR, 0, -1, True)
    return out


def water_tower(foot):
    """The tower the water comes from and the place to watch from: eleven square on a corbel, open to the east."""
    out, reach = {}, 5
    for x in range(-reach, reach + 1):
        for z in range(-reach, reach + 1):
            edge = max(abs(x), abs(z))
            out[x, 0, z] = QUARTZ if edge == 5 else CLAY if edge == 4 else QUARTZ if edge == 3 else STONE
            if edge == 5:
                side = (-1 if x == reach else 1, 0) if abs(x) == reach else (0, -1 if z == reach else 1)
                out[x, -1, z] = stair(WHITE_STAIR, *side, True)
                post = abs(x) in (0, 5) and abs(z) in (0, 5)
                if x < reach or abs(z) == reach:
                    out[x, 1, z] = CHISELED if post else SLAB
            if edge <= 4:
                for y in range(foot, 0):
                    shell = edge == 4
                    if not shell and y not in (-1, foot):
                        continue
                    corner = abs(x) == 4 and abs(z) == 4
                    pier = corner or (shell and (x == 0 or z == 0))
                    out[x, y, z] = (QUARTZ if y in (foot, -2, -8, -14, -20) else PILLAR if pier else BRICK if y % 4 == 0 else CLAY)
    for z in range(-4, 5):                                                 # at the back three arches carry a tiled roof
        out.pop((-5, 1, z), None)
    for z in (-5, -2, 2, 5):
        for y in range(1, 6):
            out[-5, y, z] = CHISELED if y in (1, 5) else PILLAR
    for z in range(-5, 6):
        if (-5, 5, z) not in out:
            out[-5, 5, z] = stair(WHITE_STAIR, 0, -1, True) if z - 1 in (-5, -2, 2) else stair(WHITE_STAIR, 0, 1, True) if z + 1 in (-2, 2, 5) else SLAB_UP
        out[-5, 6, z] = QUARTZ
        out[-5, 7, z] = TILE_SLAB
        out[-5, 1, z] = out.get((-5, 1, z), SLAB)
    return out


def pad():
    """The floor the watcher stands on: a small star of teal."""
    return {(x, 0, z): CHISELED if not (x or z) else TEAL if not (x and z) else QUARTZ for x in (-1, 0, 1) for z in (-1, 0, 1)}
