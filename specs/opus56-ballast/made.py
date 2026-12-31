"""What Ballast builds block by block: the airship and its mast, the hangar, the gasholder, the terminal and the gear of an airship harbour.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a paint
rule of the spec."""
import math

from spec_helpers import fill, recipe

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
CLOTH, WHITE, SILVER, STEEL, BLACK, BROWN = (35, 0), (155, 0), (35, 8), (35, 7), (35, 15), (35, 12)
CREAM, CARVED, IRON, GOLD, BULB, CONCRETE, STONE = (24, 2), (155, 1), (42, 0), (41, 0), (89, 0), (43, 8), (1, 6)
TEAL, DEEP, SEA = (168, 1), (168, 2), (168, 0)
DARK, OAK, BIRCH, SPRUCE, ACACIA = (5, 5), (5, 0), (5, 2), (5, 1), (5, 4)
FENCE, DARK_FENCE, BIRCH_FENCE, SPRUCE_FENCE, BARS, WALL = (85, 0), (191, 0), (189, 0), (188, 0), (101, 0), (139, 0)
WHITE_STAIR, SAND_STAIR, SPRUCE_STAIR, DARK_STAIR, BIRCH_STAIR = 156, 128, 134, 164, 135
SKY_PANE, SKY_GLASS, HAY = (160, 3), (95, 3), (170, 0)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down
LETTERS = {"B": ("1110", "1001", "1001", "1110", "1001", "1001", "1110"), "A": ("0110", "1001", "1001", "1111", "1001", "1001", "1001"),
           "L": ("1000", "1000", "1000", "1000", "1000", "1000", "1111"), "S": ("0111", "1000", "1000", "0110", "0001", "0001", "1110"),
           "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100")}


def disc(r):
    reach = math.ceil(r)
    return [(x, z) for x in range(-reach, reach + 1) for z in range(-reach, reach + 1) if math.hypot(x, z) <= r + .3]


def ring(r, count=96):
    return [(r * math.cos(math.tau * k / count), r * math.sin(math.tau * k / count)) for k in range(count)]


def written(word):
    """The set of (column, row from the top) a word takes, and how many columns it is wide."""
    spots, at = set(), 0
    for letter in word:
        rows = LETTERS[letter]
        spots |= {(at + c, r) for r, row in enumerate(rows) for c, mark in enumerate(row) if mark == "1"}
        at += len(rows[0]) + 1
    return spots, at - 1


# ---------------------------------------------------------------- the ship and its mast

LONG, WIDE, AXIS = 72, 9.4, 14                                                              # the hull: how long, its radius, its axis over the gondola's floor


def girth(z):
    """The hull's radius at `z` blocks behind its nose."""
    t = z / LONG
    return WIDE * math.sqrt(max(0, 1 - ((t - .38) / .39) ** 2)) if t < .38 else WIDE * max(0, 1 - ((t - .38) / .64) ** 2.3) ** .75


def airship():
    """The ship, nose toward -z: a silver hull on ribs with its name on both sides, four fins, a gondola and four engines."""
    hull, rib, cloth, name, fin, cabin, glass, engine, blade, rope, lamp = ({} for _ in range(11))
    half = LONG // 2
    for step in range(LONG):
        r, before, after = girth(step + .5), girth(step - .5), girth(step + 1.5)
        for x, y in disc(r):
            far = math.hypot(x, y)
            if far > min(r, before, after) - 1.05 or min(before, after) <= .6:
                at = (x, AXIS + y, step - half)
                panel = int((math.atan2(y, x) / math.tau % 1) * 16 + .5) % 2
                if step < 4:
                    rib[at] = GOLD if step < 2 else WHITE
                elif 8 <= step <= 11 or 54 <= step <= 56:
                    cloth[at] = CLOTH
                else:
                    (rib if step % 8 == 5 else hull)[at] = STEEL if step % 8 == 5 and y < -5 else WHITE if step % 8 == 5 or not panel else SILVER
    spots, across = written("BALLAST")
    for side in (-1, 1):
        for column, row in spots:
            z = (across // 2 - column) * side - 3
            y = 3 - row
            r = girth(z + half + .5)
            x = max(x for x in range(0, 11) if math.hypot(x, y) <= r + .3)
            name[side * x, AXIS + y, z] = BLACK
    for turn in range(4):                                                                   # the fins, each a slanting blade with a rudder
        for step in range(54, LONG + 1):
            top = min(12.5, 3 + (step - 54) * .95)
            for out in range(0, 14):
                if girth(min(step, LONG)) - 1 < out <= top:
                    x, y = ((out, 0), (0, out), (-out, 0), (0, -out))[turn]
                    edge = out > top - 1.2 or step >= LONG
                    (cloth if step >= 66 or edge else fin)[x, AXIS + y, step - half] = CLOTH if step >= 66 or edge else WHITE
    for x in range(-2, 3):                                                                  # the gondola
        for z in range(-20, -3):
            end = z in (-20, -4)
            if end and abs(x) == 2:
                continue
            cabin[x, 0, z] = DARK
            cabin[x, 4, z] = DARK
            if abs(x) == 2 or end or (z in (-19, -5) and abs(x) == 2):
                cabin[x, 1, z] = SPRUCE
                cabin[x, 3, z] = SPRUCE
                (cabin if z % 4 == 0 and not end else glass)[x, 2, z] = SPRUCE if z % 4 == 0 and not end else SKY_GLASS
    for z in (-17, -12, -7):
        lamp[0, 3, z] = BULB
        cabin |= {(x, 5, z): DARK for x in (-1, 0, 1)}
    for z in (-26, 6):                                                                      # engines on struts either side
        for side in (-1, 1):
            cabin |= {(side * x, 5, z): STEEL for x in range(4, 9)} | {(side * 6, y, z): STEEL for y in (6, )}
            engine |= {(side * 9 + a, 5 + b, z + c): (IRON if c else STEEL) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1, 2) if abs(a) + abs(b) < 2}
            engine[side * 9, 5, z + 3] = GOLD
            blade |= {(side * 9 + a, 5 + a, z + 3): DARK for a in (-3, -2, -1, 1, 2, 3)} | {(side * 9 + a, 5 - a, z + 3): DARK for a in (-2, -1, 1, 2)}
    return recipe("object", hull=hull, rib=rib, fin=fin, cabin=cabin, glass=glass, engine=engine, blade=blade, lamp=lamp, name=name, cloth=cloth)


def mast(tall=45):
    """The mooring mast: a lattice that draws in as it rises, a cabin under its head, and the cone the ship's nose is locked in."""
    white, cloth, bars, deck, lamp, foot = {}, {}, {}, {}, {}, {}
    for y in range(tall):
        off = 5 - round(3 * min(1, y / (tall - 10)) ** .7)
        band = (y // 5) % 2
        for x in (-off, off):
            for z in (-off, off):
                (cloth if band else white)[x, y, z] = CLOTH if band else WHITE
        if y % 5 == 4:
            for k in range(-off, off + 1):
                for at in ((k, y, -off), (k, y, off), (-off, y, k), (off, y, k)):
                    (cloth if band else white).setdefault(at, CLOTH if band else WHITE)
        elif off > 1 and y > 4:
            for k in range(round(y % 5 / 4 * 2 * off) - off, round((y % 5 + 1) / 4 * 2 * off) - off + 1):
                for at in ((k, y, -off), (-k, y, off), (-off, y, -k), (off, y, k)):
                    if abs(k) < off:
                        (cloth if band else white)[at] = CLOTH if band else WHITE
    for x in (-5, 5):
        for z in (-5, 5):
            foot |= {(x + a, 0, z + b): CONCRETE for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b)}
    for level, r in ((tall - 11, 4.4), (tall - 1, 3.4)):
        for x, z in disc(r):
            deck[x, level, z] = DEEP if math.hypot(x, z) > r - 1 else SPRUCE
            if math.hypot(x, z) > r - .7:
                bars[x, level + 1, z] = BARS
    for y in range(tall - 10, tall - 6):
        for x, z in disc(3.2):
            if math.hypot(x, z) > 2.4:
                deck[x, y, z] = SKY_GLASS if y in (tall - 9, tall - 8) and (x + z) % 3 else WHITE
    deck |= {(x, tall - 6, z): DEEP for x, z in disc(4)}
    deck |= {(x, tall, z): IRON for x, z in disc(1.4)} | {(0, tall + 1, z): GOLD for z in range(5)} | {(x, tall + 1, 1): GOLD for x in (-1, 1)}
    lamp |= {(x, tall - 7, 0): BULB for x in (-1, 1)} | {(0, y, 0): IRON for y in range(tall - 5, tall)}
    return recipe("object", foot=foot, bars=bars, white=white, cloth=cloth, deck=deck, lamp=lamp)


# ---------------------------------------------------------------- the houses

def hangar():
    """The hangar, a wool room: a ribbed barrel hall with its doors slid open, and the bare rings of a half-built ship inside."""
    skin, rib, cloth, front, door, glass, frame, gear, lamp = ({} for _ in range(9))
    w, h, d = 9, 14, 10

    def arch(x, y, grow=0):
        return math.hypot(x / (w + grow + .45), y / (h + grow + .45))
    for z in range(-d, d + 1):
        strong = (z + d) % 5 == 0
        for x in range(-w - 1, w + 2):
            for y in range(h + 2):
                if arch(x, y) <= 1 and (arch(abs(x) + 1, y) > 1 or arch(x, y + 1) > 1):
                    if (z + d) % 5 in (2, 3) and y > h - 3:
                        glass[x, y, z] = SKY_GLASS
                    elif (z + d) % 5 in (1, 4) and 5 <= y <= 6:
                        cloth[x, y, z] = CLOTH
                    else:
                        skin[x, y, z] = DEEP if y == 0 else WHITE if (z + d) % 5 in (1, 4) else (43, 8)
                elif strong and arch(x, y) > 1 and arch(x, y, 1) <= 1:
                    rib[x, y, z] = DEEP
    for x in range(-w, w + 1):                                                              # the two ends
        for y in range(h + 1):
            if arch(x, y) <= 1 and (abs(x), y) not in {(abs(a), b) for a, b, c in skin if c == d}:
                front[x, y, d] = TEAL if y == 0 else SKY_GLASS if 4 <= y <= 9 and x % 3 and abs(x) < 7 else WHITE if x % 3 else (43, 8)
                if abs(x) > 6 or y > 9:
                    front[x, y, -d] = WHITE if (y - 10) % 3 or abs(x) > 6 else (43, 8)
    for x in range(-6, 7):
        front[x, 10, -d] = DEEP
    front |= {(x, 11, -d - 1): (GOLD if x % 2 else BULB) for x in range(-4, 5)}
    for side in (-1, 1):                                                                    # the leaves of the door, slid to either side on a rail
        for u in range(7, 10):
            for y in range(0, 9):
                stripe = (u + y) % 4 < 2
                (cloth if stripe else door)[side * u, y, -d - 1] = CLOTH if stripe else WHITE
    door |= {(x, 9, -d - 1): (43, 8) for x in range(-9, 10)}
    for z in (-4, 0, 4, 7):                                                                 # rings and girders of the ship on the slip
        r = {-4: 4.6, 0: 5, 4: 4.4, 7: 3}[z]
        for x, y in ring(r):
            frame[round(x), round(y) + 7 + (1 if r == 5 else 0), z] = BIRCH
    for a in range(8):
        x, y = math.cos(math.tau * a / 8), math.sin(math.tau * a / 8)
        for z in range(-6, 8):
            r = 4.9 - max(0, z - 1) * .28
            if y > -.9:
                frame.setdefault((round(x * r), 7 + round(y * r), z), BIRCH_FENCE)
    for z in (-4, 4):
        gear |= {(x, y, z): SPRUCE_FENCE for x in (-5, 5) for y in range(0, 5)} | {(side * x, 4, z): SPRUCE for x in (5, 6) for side in (-1, 1)}
    for z in range(-5, 6):
        gear |= {(x, 4, z): SPRUCE for x in (-6, 6)}
    gear |= {(-7, 0, z): SPRUCE for z in (-3, -2, -1)} | {(-7, 1, -2): (145, 0), (7, 0, -2): SILVER, (7, 0, -1): CLOTH, (7, 1, -1): SILVER, (7, 0, 0): SILVER, (7, 0, 2): (118, 3), (7, 0, 3): (118, 3)}
    for z in (-6, 0, 6):
        lamp |= {(side * 7, 7, z): BULB for side in (-1, 1)}
    return recipe("house", skin=skin, rib=rib, glass=glass, front=front, door=door, frame=frame, gear=gear, lamp=lamp, cloth=cloth)


def gasholder():
    """The gasholder, a wool room: an iron bell between ten columns, with a door cut in its foot and pipes round the inside."""
    bell, cloth, column, girder, seam, pipe, lamp = ({} for _ in range(7))
    r = 8
    for x, z in disc(r):
        far = math.hypot(x, z)
        if far > r - .75:
            for y in range(12):
                part = int((math.atan2(z, x) / math.tau % 1) * 20)
                (cloth if y in (8, 9) else seam if y in (0, 4, 11) else bell)[x, y, z] = CLOTH if y in (8, 9) else DEEP if y in (0, 4, 11) else TEAL if part % 2 else SEA
        else:
            bell[x, 12 + (1 if far < 5.4 else 0) + (1 if far < 2.6 else 0), z] = SEA if int(far) % 2 else TEAL
            if 4.6 < far < 5.5:
                bell[x, 12, z] = TEAL
            if 1.8 < far < 2.7:
                bell[x, 13, z] = TEAL
    for n in range(10):
        a = math.tau * (n + .5) / 10 + math.pi / 2
        x, z = round(9.6 * math.cos(a)), round(9.6 * math.sin(a))
        column |= {(x, y, z): WHITE if y % 6 else (155, 1) for y in range(18)} | {(x, 18, z): GOLD}
    for level in (6, 11, 17):
        for x, z in ring(9.6, 200):
            at = (round(x), level, round(z))
            if at not in column:
                girder[at] = WHITE if level == 17 else BARS
    for part in (bell, seam, girder):
        for x in range(-2, 3):
            for y in range(5):
                for z in range(-11, -5):
                    if abs(x) < 2 or y < 4:
                        part.pop((x, y, z), None)
    seam |= {(side * 2, y, z): GOLD for side in (-1, 1) for y in range(4) for z in (-8, )} | {(x, 4, -8): GOLD for x in range(-2, 3)} | {(0, 5, -9): BULB}
    for x, z in disc(6.5):                                                                  # pipes and valves on the inside
        if math.hypot(x, z) > 5.9 and z > -4:
            pipe[x, 3, z] = IRON
    for x, z in ((-6, 0), (6, 0), (0, 6), (-4, 4), (4, 4)):
        pipe |= {(x, y, z): IRON for y in range(0, 11)}
        pipe[x, 1, z] = GOLD
    for x, z in ((-5, -4), (5, -4), (-3, 5), (3, 5)):
        lamp |= {(x, 11, z): BARS, (x, 10, z): BULB}
    pipe |= {(0, y, 0): BARS for y in range(9, 14)} | {(x, 9, z): IRON for x, z in ring(2, 24) for x, z in ((round(x), round(z)),)}
    return recipe("house", bell=bell, girder=girder, column=column, pipe=pipe, lamp=lamp, seam=seam, cloth=cloth)


def terminal():
    """The passengers' hall, the team's spawn: a long cream house with round corners, bands of window and a stepped tower with a clock over the door."""
    wall, base, cloth, glass, roof, tower, room, lamp = ({} for _ in range(8))
    w, d = 7, 5

    def within(x, z, w, d, cut=2):
        return abs(x) <= w and abs(z) <= d and abs(x) + abs(z) <= w + d - cut
    for x in range(-w - 1, w + 2):
        for z in range(-d - 1, d + 2):
            if within(x, z, w, d):
                shell = not (within(abs(x) + 1, z, w, d) and within(x, abs(z) + 1, w, d))
                if shell:
                    for y in range(7):
                        if y == 0:
                            base[x, y, z] = DEEP
                        elif y in (2, 3) and abs(x) + abs(z) < w + d - 2 and (x if abs(z) == d else z) % 3:
                            glass[x, y, z] = SKY_PANE
                        elif y == 5:
                            cloth[x, y, z] = CLOTH
                        else:
                            wall[x, y, z] = CREAM if y != 4 else WHITE
                    roof[x, 7, z] = WHITE
                else:
                    roof[x, 6, z] = CONCRETE if (x + z) % 5 else CREAM
            if within(x, z, w + 1, d + 1, 3) and not within(x, z, w, d):
                roof[x, 6, z] = (44, 15)
    for part in (wall, base, glass, cloth):
        for x in range(-2, 3):
            for y in range(4):
                part.pop((x, y, -d), None)
    for level, reach, deep in ((7, 3, 2), (8, 3, 2), (9, 3, 2), (10, 3, 2), (11, 3, 2), (12, 3, 2), (13, 3, 2), (14, 2, 1), (15, 1, 0)):
        for x in range(-reach, reach + 1):
            for z in range(-d, -d + 2 * deep + 1):
                edge = abs(x) == reach
                (cloth if edge and level < 14 else tower)[x, level, z] = CLOTH if edge and level < 14 else WHITE if edge or level > 13 else CREAM
    for x, y in disc(3.2):                                                                  # the clock
        tower[x, y + 11, -d - 1] = GOLD if math.hypot(x, y) > 2.4 else WHITE
    tower |= {(0, 11, -d - 1): BLACK, (0, 12, -d - 1): BLACK, (0, 13, -d - 1): BLACK, (1, 11, -d - 1): BLACK}
    tower |= {(0, y, -d): WALL for y in (16, 17, 18)} | {(0, 19, -d): GOLD}
    roof |= {(x, 5, z): WHITE for x in range(-4, 5) for z in (-d - 1, -d - 2)} | {(x, 5, -d - 3): GOLD for x in range(-3, 4)} | {(side * 4, y, -d - 2): WHITE for side in (-1, 1) for y in range(5)}
    lamp |= {(x, 6, z): BULB for x in (-4, 0, 4) for z in (0, )} | {(0, 5, -d - 1): BULB}
    for side in (-1, 1):                                                                    # counters, benches, scales for the bags
        room |= {(side * x, 0, 3): SPRUCE for x in (2, 3, 4)} | {(side * 5, 0, z): (SPRUCE_STAIR, EAST if side > 0 else WEST) for z in (-2, -1, 0, 1)}
        room |= {(side * 3, 1, 3): (171, 8), (side * 4, 1, 3): (47, 0)}
    room |= {(x, 0, 4): (54, 2) for x in (-1, 1)} | {(0, 0, 4): SPRUCE, (0, 1, 4): (47, 0), (0, 2, 4): (47, 0)}
    built = recipe("house", base=base, wall=wall, glass=glass, roof=roof, tower=tower, room=room, lamp=lamp, cloth=cloth)
    goods = [{"slot": n, "item": material, "count": 64} for n, material in enumerate(("planks", "planks", "cobblestone", "cobblestone", "fence", "stone_button", "stone_pressure_plate", "ladder", "glass"))]
    next(part for part in built["parts"] if part["name"] == "room")["contents"] = [{"at": [x, 0, 4], "items": goods} for x in (-1, 1)]
    return built


def shed():
    """The rope loft: a small workshop with a sawtooth roof, open at the front, coils and drums inside."""
    wall, roof, glass, room, cloth = {}, {}, {}, {}, {}
    for x in range(-5, 6):
        for z in range(-3, 4):
            if abs(x) == 5 or z == 3:
                for y in range(5):
                    wall[x, y, z] = DEEP if y == 0 else WHITE if abs(x) == 5 and abs(z) == 3 else CREAM
        for y in range(4, 5):
            wall[x, y, -3] = DARK
    for x in range(-5, 6):                                                                  # two teeth
        k = (x + 5) % 6
        top = 5 + (k + 1) // 2
        for z in range(-4, 5):
            roof[x, top, z] = CONCRETE
            for y in range(5, top):
                if abs(z) == 3 or k == 5 and abs(z) < 3:
                    (glass if k == 5 and abs(z) < 3 else wall)[x, y, z] = SKY_GLASS if k == 5 and abs(z) < 3 else CREAM
    for z in (-1, 1):
        for y in (2, 3):
            glass |= {(x, y, z): SKY_PANE for x in (-5, 5)}
            [wall.pop((x, y, z), None) for x in (-5, 5)]
    room |= {(x, 0, 2): SPRUCE for x in (-1, 0, 1, 2)} | {(0, 1, 2): (145, 0), (-4, 0, 2): HAY, (-4, 1, 2): HAY, (-4, 0, 1): HAY, (4, 0, 2): SILVER, (4, 1, 2): SILVER, (4, 0, 1): SILVER, (2, 1, 2): BROWN}
    cloth |= {(x, 3, -4): CLOTH for x in range(-5, 6) if x % 2} | {(x, 4, -4): CLOTH for x in range(-5, 6)}
    return recipe("object", wall=wall, roof=roof, glass=glass, room=room, cloth=cloth)


# ---------------------------------------------------------------- the gear of the field

def scale():
    """The ballast scale, a wool monument: the prize hangs under one arm of the beam and a bundle of sandbags under the other."""
    post, beam, sack, chain = {}, {}, {}, {}
    post |= {(4, y, 0): WHITE for y in range(1, 7)} | {(4 + x, 0, z): DEEP for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(4, 7, 0): GOLD}
    beam |= {(x, 6, 0): GOLD if x in (0, 8) else DARK for x in range(-1, 10) if x != 4}
    chain |= {(0, 5, 0): BARS, (0, 4, 0): BARS, (8, 5, 0): BARS}
    sack |= {(8 + x, y, z): (24, 2) if (x + y + z) % 2 else (5, 2) for x in (-1, 0, 1) for y in (2, 3, 4) for z in (-1, 0, 1) if abs(x) + abs(z) + (y == 4) < 2 + (y < 4)}
    post |= {(x, 0, z): WHITE for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z}
    return recipe("object", post=post, beam=beam, chain=chain, sack=sack)


def bags(long=5):
    """A breastwork of sandbags, two high in the middle: cover."""
    sack = {(x, 0, 0): CREAM if x % 2 else (24, 0) for x in range(long)} | {(x, 0, 1): (24, 0) if x % 2 else CREAM for x in range(1, long - 1)}
    top = {(x, 1, 0): (24, 0) if x % 2 else CREAM for x in range(1, long - 1)} | {(0, 1, 0): (44, 1), (long - 1, 1, 0): (44, 1)}
    return recipe("object", sack=sack, top=top)


def biplane(span=7):
    """A parked biplane, nose toward -z."""
    body, cloth, wood, wire, engine = {}, {}, {}, {}, {}
    for z in range(-4, 9):
        slim = z > 4
        for x in ((0,) if slim else (-1, 0, 1)):
            for y in (2, 3):
                body[x, y, z] = WHITE if y == 2 else CREAM
    body.pop((0, 3, 1)), body.pop((0, 3, -1))
    wood[0, 4, -2] = SKY_PANE
    for x in range(-span, span + 1):
        for z in (-3, -2, -1):
            for y in (1, 6):
                (cloth if abs(x) in (span, span - 1, span - 2) else body).setdefault((x, y, z), CLOTH if abs(x) >= span - 2 else WHITE)
    for x in (-span + 1, -3, 3, span - 1):
        wire |= {(x, y, z): BIRCH_FENCE for y in range(2, 6) for z in (-3, -1)}
    wire |= {(x, y, -2): BIRCH_FENCE for x in (-1, 1) for y in (4, 5)}
    cloth |= {(0, y, z): CLOTH for y in (4, 5) for z in (7, 8)} | {(x, 3, 8): CLOTH for x in (-3, -2, -1, 1, 2, 3)}
    engine |= {(0, 2, -5): IRON, (0, 3, -5): IRON, (0, 3, -6): GOLD} | {(0, y, -6): DARK for y in (1, 2, 4, 5)}
    engine |= {(x, 0, -2): BLACK for x in (-2, 2)} | {(0, 1, 8): BLACK, (0, 0, 8): BLACK}
    return recipe("object", body=body, wire=wire, engine=engine, wood=wood, cloth=cloth)


def tanker():
    """A truck with a silver tank, front toward -z."""
    cab, tank, wheel, cloth = {}, {}, {}, {}
    cab |= fill(-1, 1, 1, 1, -5, 5, STEEL) | {(x, y, z): DEEP for x in (-1, 0, 1) for y in (2, 3) for z in (-4, -3)} | {(x, 2, -5): DEEP for x in (-1, 0, 1)} | {(x, 4, z): DEEP for x in (-1, 0, 1) for z in (-4, -3)}
    cab |= {(x, 3, -4): SKY_GLASS for x in (-1, 0, 1)} | {(x, 1, -5): GOLD for x in (-1, 1)}
    tank |= {(x, y, z): WHITE if z in (-1, 5) else SILVER for x in (-1, 0, 1) for y in (2, 3, 4) for z in range(-1, 6)}
    cloth |= {(x, y, z): CLOTH for x in (-1, 0, 1) for y in (2, 3, 4) for z in (2,)}
    tank |= {(0, 5, z): (44, 7) if z != 2 else IRON for z in range(0, 5)}
    wheel |= {(side * 2, y, z + a): BLACK for side in (-1, 1) for z in (-4, 3) for y, a in ((0, 0), (0, 1), (1, 0), (1, 1))}
    return recipe("object", cab=cab, tank=tank, cloth=cloth, wheel=wheel)


def winch():
    """The winch that holds the ship: a drum in a frame, its cable up over a jib."""
    frame = {(x, 0, z): CONCRETE for x in range(-2, 3) for z in range(-1, 3)} | {(x, y, z): DEEP for x in (-2, 2) for y in (1, 2) for z in (0, 1)}
    drum = {(x, y, z): BROWN if x % 2 else SPRUCE for x in (-1, 0, 1) for y in (1, 2) for z in (0, 1)}
    return recipe("object", frame=frame, drum=drum, cable={(0, y, 0): BARS for y in range(3, 36)})


def windsock():
    pole = {(0, y, 0): WHITE if y else CONCRETE for y in range(10)} | {(0, 10, 0): GOLD}
    cloth, white = {}, {}
    for x in range(1, 7):
        drop = 9 - (x > 2)
        for y, z in ((drop, 0), (drop, 1), (drop - 1, 0), (drop - 1, 1)) if x < 5 else ((drop, 0), (drop, 1)):
            (cloth if (x // 2) % 2 == 0 else white)[x, y, z] = CLOTH if (x // 2) % 2 == 0 else WHITE
    return recipe("object", pole=pole, white=white, cloth=cloth)


def searchlight():
    body = {(x, 0, z): CONCRETE for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(x, y, 0): DEEP for x in (-2, 2) for y in (1, 2)} | {(x, 0, 0): DEEP for x in (-2, 2)} | {(x, 2 + y, z): STEEL for x in (-1, 0, 1) for y, z in ((0, 0), (0, 1), (1, 0), (1, 1), (-1, 1))}
    return recipe("object", body=body, light={(x, y, -1): BULB for x in (-1, 0, 1) for y in (2, 3)} | {(x, 4, -1): STEEL for x in (-1, 0, 1)} | {(x, 4, 0): STEEL for x in (-1, 0, 1)})


def lamp():
    return recipe("object", post={(0, 0, 0): DEEP} | {(0, y, 0): WALL for y in (1, 2, 3)} | {(0, 5, 0): (44, 7)}, light={(0, 4, 0): BULB})


def drums():
    """Fuel drums."""
    drum = {(0, 0, 0): TEAL, (0, 1, 0): TEAL, (1, 0, 0): SEA, (1, 0, 1): TEAL, (1, 1, 1): TEAL, (0, 0, 1): DEEP, (-1, 0, 1): SEA}
    return recipe("object", drum=drum)


def cart():
    """A luggage cart with trunks."""
    base = {(x, 1, z): SPRUCE for x in (-1, 0, 1) for z in range(-2, 3)} | {(x, 0, z): BLACK for x in (-1, 1) for z in (-2, 2)} | {(0, 1, -3): SPRUCE_FENCE}
    trunk = {(-1, 2, -1): BROWN, (0, 2, -1): BROWN, (1, 2, -1): DEEP, (-1, 2, 1): ACACIA, (0, 2, 1): BROWN, (1, 2, 1): BROWN, (0, 3, 1): DEEP, (0, 2, 0): ACACIA, (1, 2, 0): HAY}
    return recipe("object", base=base, trunk=trunk)


def poplar(tall=15, seed=0):
    """A clipped poplar: a slim flame of leaves from close to the ground."""
    head = {}
    for y in range(2, tall):
        t = (y - 2) / (tall - 2)
        r = 2.3 * math.sin(math.pi * min(1, .16 + t * .84)) ** .8
        for x in range(-3, 4):
            for z in range(-3, 4):
                if math.hypot(x, z) <= r + .25 * math.sin(3 * x + 2 * z + y + seed):
                    head[x, y, z] = (18, 4)
    return recipe("tree", stem={(0, y, 0): (17, 0) for y in range(tall - 2)}, head=head)


def buoy():
    """The marker: a small balloon in the colour of the goal with a basket."""
    cloth = {(x, y, z): CLOTH for x in range(-2, 3) for y in range(3, 9) for z in range(-2, 3) if math.dist((x, y * .9, z), (0, 5, 0)) <= 2.5}
    return recipe("object", basket={(0, 0, 0): SPRUCE}, string={(0, 1, 0): FENCE, (0, 2, 0): FENCE}, cloth=cloth)


def spawn_pad():
    """A compass in the floor round a light, in the team's colour."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if (x or z) and x * z == 0}, corner={(x, 0, z): GOLD for x in (-1, 1) for z in (-1, 1)}, light={(0, 0, 0): BULB})


def watch_plane():
    """Where the watchers stand: the upper wing of a great biplane that flies toward -x."""
    wing, edge, low, strut, body, tail, engine, thing = ({} for _ in range(8))
    for z in range(-15, 16):
        for x in range(-6, 6):
            if abs(z) == 15 and x in (-6, 5):
                continue
            rim = x in (-6, 5) or abs(z) >= 14
            wing[x, 0, z] = DEEP if rim else (35, 1) if abs(z) in (10, 11) else WHITE if z % 4 else CREAM
            if abs(z) < 13 and -5 <= x <= 3:
                low[x, -7, z] = WHITE if z % 4 else CREAM
                if x in (-5, 3):
                    low[x, -7, z] = DEEP
    for z in (-11, -6, 6, 11):
        for y in range(-6, 0):
            strut[-3, y, z] = strut[2, y, z] = DARK_FENCE
    for x in range(-10, 22):
        r = 2.6 if x < 6 else 2.6 - (x - 6) * .12
        for y in range(-3, 4):
            for z in range(-3, 4):
                if r - 1.1 < math.hypot(y, z) <= r + .2:
                    body[x, y - 5, z] = (35, 1) if x < -7 else CREAM if y > 0 else WHITE
    for x in (6, 7, 8, 9):
        for z in (-1, 0, 1):
            body.pop((x, -3, z), None), body.pop((x, -2, z), None)
    body |= {(5, -2, z): SKY_GLASS for z in (-1, 0, 1)}
    for x in range(16, 23):
        for y in range(-4, 3):
            if y <= (x - 16) * 1.2 - 3:
                tail[x, y, 0] = (35, 1) if x > 20 else WHITE
        for z in range(-7, 8):
            if abs(z) <= 7 - (22 - x) * .3 and x > 17:
                tail[x, -4, z] = (35, 1) if x > 21 else WHITE
    engine |= {(-11, y - 5, z): IRON for y in (-1, 0, 1) for z in (-1, 0, 1)} | {(-12, -5, 0): GOLD} | {(-12, -5 + k, round(k * .4)): DARK for k in range(-6, 7) if k}
    for z in (-6, 6):
        engine |= {(x, y, z): BLACK for x in (-2, -1, 0) for y in (-11, -10, -9)} | {(-1, -10, z): IRON, (-1, -8, z): DARK}
    for z in (-3, 3):
        strut |= {(x, y, z): DARK_FENCE for x in (-1, 1) for y in (-2, -1)}
    pad = {(x, 0, z): GOLD if x and z else (35, 1) for x in (-1, 0, 1) for z in (-1, 0, 1)}
    built = recipe("object", wing=wing, low=low, body=body, strut=strut, tail=tail, engine=engine, pad=pad)
    heads = [(-6, 2, -3), (-6, 2, 3)]
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]})
    return built


def cloud(seed):
    """A bank of cloud in the distance: round heaps on one flat foot."""
    heaps = [(9 * math.sin(seed * 2 + k * 1.7) + (k - 2.5) * 6, 5 * math.cos(seed + k * 2.3), 5 + 3.5 * abs(math.sin(seed + k * 1.1))) for k in range(6)]
    puff = {(x, y, z): CLOTH if y > 1 else WHITE for x in range(-34, 35) for z in range(-18, 19) for y in range(9)
            if any(((x - cx) / 1.35) ** 2 + (y * 1.35) ** 2 + (z - cz) ** 2 <= r * r for cx, cz, r in heaps)}
    inner = {at for at in puff if all((at[0] + a, at[1] + b, at[2] + c) in puff for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)))and at[1] > 0}
    return recipe("object", puff={at: block for at, block in puff.items() if at not in inner})


ALL = {**{f"cloud-{n}": cloud(n) for n in range(3)}, "airship": airship(), "mast": mast(), "hangar": hangar(), "gasholder": gasholder(), "terminal": terminal(), "shed": shed(), "scale": scale(), "bags": bags(), "bags-long": bags(8), "biplane": biplane(), "tanker": tanker(), "winch": winch(),
       "windsock": windsock(), "searchlight": searchlight(), "lamp": lamp(), "drums": drums(), "cart": cart(), "poplar": poplar(), "poplar-low": poplar(12, 2), "buoy": buoy(), "spawn-pad": spawn_pad(), "watch-plane": watch_plane()}
