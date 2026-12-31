"""The pieces of the observatory: each function answers {part: {(x, y, z): (id, data)}}, its foot at y 0 and its middle at 0, 0."""
import math
import random

WOOL, CLAY, QUARTZ = 35, 159, (155, 0)
WHITE, PALE, DARK = (WOOL, 0), (WOOL, 8), (WOOL, 7)
ANDESITE, SMOOTH = (1, 5), (1, 6)
YELLOW = (WOOL, 4)
TEAM = (WOOL, 0)                                                            # a part named `band` takes the team's colour
SPRUCE, PLANK, OAK = (17, 1), (5, 1), (5, 0)


def by_faces(cells, stock):
    """`cells` with one more block at each place where two parts meet only at an edge or a corner."""
    cells = dict(cells)
    while True:
        first = next(iter(cells)); seen, todo = {first}, [first]
        while todo:
            x, y, z = todo.pop()
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if q in cells and q not in seen:
                    seen.add(q); todo.append(q)
        rest = [p for p in cells if p not in seen]
        if not rest:
            return cells
        a, b = min(((p, q) for p in rest for q in seen), key=lambda t: sum(abs(i - j) for i, j in zip(*t)))
        axis = next(i for i in range(3) if a[i] != b[i])
        cells[tuple(a[i] + (1 if b[i] > a[i] else -1) if i == axis else a[i] for i in range(3))] = stock


def tube(a, b, r, paint, hollow=0.0):
    """Every block within `r` of the line from a to b; `paint` takes the share of the way and answers a block."""
    out, d = {}, [b[i] - a[i] for i in range(3)]
    long = sum(v * v for v in d)
    lo = [math.floor(min(a[i], b[i]) - r) for i in range(3)]
    hi = [math.ceil(max(a[i], b[i]) + r) for i in range(3)]
    for x in range(lo[0], hi[0] + 1):
        for y in range(lo[1], hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):
                p = (x, y, z)
                t = sum((p[i] - a[i]) * d[i] for i in range(3)) / long
                if 0 <= t <= 1:
                    away = math.sqrt(sum((p[i] - a[i] - t * d[i]) ** 2 for i in range(3)))
                    if hollow <= away <= r:
                        out[p] = paint(t)
    return out


def telescope(y, long, r, back=.32):
    """A tube that looks up and out toward -z, with a dark cap at the eye end and a gold ring at the mouth."""
    up, out = math.sin(.85), math.cos(.85)
    a = (0, y - long * back * up, long * back * out)
    b = (0, y + long * (1 - back) * up, -long * (1 - back) * out)
    return tube(a, b, r, lambda t: (41, 0) if t > .93 else DARK if t < .08 or .56 < t < .64 else WHITE if t > .3 else PALE)


def great_dome():
    """The dome of the great telescope, 21 wide: a hall with a gallery, a way in for the mirror at -z and a door at +x."""
    wall, foot, band, shell, ribs, stair, deck, rail, lamp = ({} for _ in range(9))
    for x in range(-12, 13):
        for z in range(-12, 13):
            d, a = math.hypot(x, z), math.atan2(z, x)
            if 9.2 <= d < 10.5:
                for y in range(0, 7):
                    if z < 0 and abs(x) <= 2 and y < 4 or x > 0 and abs(z) <= 1 and y < 3:
                        continue
                    if y == 6 and any(abs((a - at + math.pi) % (2 * math.pi) - math.pi) < .13 for at in (-2.25, -.9, 0, math.pi, 2.2, .95)):
                        continue                                            # the lookouts of the gallery
                    if y == 5:
                        band[x, y, z] = TEAM
                    elif y == 0:
                        foot[x, y, z] = ANDESITE
                    else:
                        wall[x, y, z] = QUARTZ if round(a * 12 / math.pi) % 3 else SMOOTH
            for y in range(7, 19):
                r = math.sqrt(x * x + z * z + (y - 6.5) ** 2)
                if 9.35 <= r < 10.55:
                    if abs(x) <= 2 and z < 2 and y > 7:
                        continue
                    rib = d > 2 and abs(math.sin(4 * a)) * d < 1.6 or abs(x) == 3 and z < 2
                    (ribs if rib else shell)[x, y, z] = PALE if rib else WHITE
    # the stair and the gallery along the wall
    first, long = 1.9, 1.35                                                 # where the stair starts, how far it goes round
    for x in range(-9, 10):
        for z in range(-9, 10):
            d, a = math.hypot(x, z), (math.atan2(z, x) - first) % (2 * math.pi)
            if not 6.6 <= d < 9.2:
                continue
            if a < long:
                k = int(a / long * 10)
                if d >= 7:
                    for y in range(k // 2 + 1 if k % 2 else k // 2):
                        stair[x, y, z] = SMOOTH
                    if not k % 2:
                        stair[x, k // 2, z] = (44, 0)
            else:
                deck[x, 4, z] = (126, 9)
                if d < 7.5 and not (a < long + .4):
                    rail[x, 5, z] = (101, 0)
    # the telescope on its pier
    pier = {(x, y, z): SMOOTH if y else ANDESITE for x in range(-1, 2) for z in range(-1, 2) for y in range(0, 6)}
    for x in (-3, 3):
        for y in range(5, 10):
            pier[x, y, 0] = pier[x, y, 1] = YELLOW if y != 7 else DARK
    for x in range(-3, 4):
        pier[x, 5, 0] = pier[x, 5, 1] = DARK
        pier[x, 9, 0] = DARK
    for a in (.5, 2.5, 4.2, 5.6):
        x, z = round(4.6 * math.cos(a)), round(4.6 * math.sin(a))
        lamp[x, 0, z], lamp[x, 1, z] = (85, 0), (50, 5)
    eye = telescope(9, 18, 1.75)
    return {"shell": shell, "ribs": ribs, "wall": wall, "foot": foot, "band": band, "deck": deck, "stair": stair, "rail": rail,
            "pier": pier, "telescope": eye, "lamp": lamp}


def small_dome(turned=0):
    """A dome 9 wide over a small telescope; a door at each end of z."""
    wall, band, shell, ribs = {}, {}, {}, {}
    for x in range(-5, 6):
        for z in range(-5, 6):
            d = math.hypot(x, z)
            if 3.6 <= d < 4.7:
                for y in range(0, 4):
                    if abs(x) <= 1 and y < 3:
                        continue
                    (band if y == 3 else wall)[x, y, z] = TEAM if y == 3 else ANDESITE if y == 0 else QUARTZ
            for y in range(4, 9):
                r = math.sqrt(x * x + z * z + (y - 3.4) ** 2)
                if 3.65 <= r < 4.75 and not (abs(x) <= 1 and z < 1):
                    rib = abs(x) == 2 and z < 1 or z == 1 and abs(x) < 2
                    (ribs if rib else shell)[x, y, z] = PALE if rib else WHITE
    pier = {(0, 0, 0): SMOOTH, (0, 1, 0): SMOOTH, (0, 2, 0): (139, 0), (0, 3, 0): SMOOTH}
    eye = tube((0, 3.2, 1.3), (0, 8, -3.6), .9, lambda t: (41, 0) if t > .88 else DARK if t < .15 else WHITE)
    return {"shell": shell, "ribs": ribs, "wall": wall, "band": band, "pier": pier, "telescope": eye}


def carriage():
    """The wagon that carries the mirror out on its rails: wheels, a yellow frame and four posts round a cradle 3 wide."""
    frame, wheel, post = {}, {}, {}
    for x in range(-2, 3):
        for z in range(-2, 3):
            frame[x, 0, z] = YELLOW if abs(x) == 2 or abs(z) == 2 else DARK
    for x in (-2, 2):                                                       # the wheels, where the road meets the wagon
        for z in (-1, 1):
            wheel[x, 0, z] = (173, 0)
        for z in (-2, 2):
            post[x, 1, z] = post[x, 2, z] = (101, 0)
            post[x, 3, z] = (44, 0)
    return {"frame": frame, "door": wheel, "posts": post}


def receiver_deck():
    """The platform round the receiver, its catwalk to the rim at +z and the four legs that stand in the dish."""
    deck, rail, legs, lamp = {}, {}, {}, {}
    for x in range(-3, 4):
        for z in range(-3, 4):
            if max(abs(x), abs(z)) >= 2 and not (abs(x) == 3 and abs(z) == 3):
                deck[x, 6, z] = (43, 0) if max(abs(x), abs(z)) == 3 else SMOOTH
    door = {(x, y, 13): YELLOW if y == 7 else (44, 0) for x in (-2, 2) for y in (7, 8)}                         # where the road from the lodge meets it
    for z in range(4, 13):
        for x in range(-1, 2):
            deck[x, 6, z] = (43, 0) if x else SMOOTH
        if z > 4:
            rail[-1, 7, z] = (101, 0) if z % 4 else (85, 0)
    for x in (-3, 3):
        for z in (-2, 2):
            rail[x, 7, z] = (101, 0)
    for x in (-1, 0, 1):
        rail[x, 7, -3] = (101, 0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            legs.update(tube((sx * 6, 1.4, sz * 6), (sx * 2.4, 6, sz * 2.4), .75, lambda t: DARK if t < .2 else YELLOW))
    legs = {p: b for p, b in legs.items() if p[1] < 6 or p not in deck}
    legs = by_faces({**deck, **legs}, YELLOW)
    legs = {p: b for p, b in legs.items() if p not in deck}
    return {"deck": deck, "rail": rail, "legs": legs, "door": door}


def cube():
    return {"glass": {(x, y, z): (22, 0) for x in range(-1, 2) for y in range(3) for z in range(-1, 2)}}


def lodge():
    """The astronomers' lodge, 19 by 13: spruce over a stone foot under a steep roof with snow on it. Way out at -z, doors at both ends."""
    foot, frame, wall, glass, roof, snow, inner, band = ({} for _ in range(8))
    X, Z = 9, 6
    for x in range(-X, X + 1):
        for z in range(-Z, Z + 1):
            side, end = abs(z) == Z, abs(x) == X
            if not (side or end):
                continue
            gable = 5 + (Z - abs(z)) if end else 5
            for y in range(0, gable):
                door = z == -Z and abs(x) <= 2 and y < 4 or end and abs(z) <= 1 and y < 3
                if door:
                    continue
                post = side and x in (-9, -5, 5, 9) or side and z == -Z and abs(x) == 3 or end and abs(z) == Z
                if y == 0:
                    foot[x, y, z] = ANDESITE if (x + z) % 3 else (4, 0)
                elif post and y < 5:
                    frame[x, y, z] = SPRUCE
                elif y == 4:
                    frame[x, y, z] = (17, 5) if side else (17, 9)
                elif side and y in (2, 3) and x in (-8, -7, -6, 6, 7, 8) or side and z == Z and y in (2, 3) and abs(x) <= 3:
                    glass[x, y, z] = (102, 0)
                elif end and y in (6, 7) and abs(z) <= 1:
                    glass[x, y, z] = (102, 0)
                else:
                    wall[x, y, z] = PLANK
    for x in range(-X - 1, X + 2):
        for k in range(0, Z + 2):
            for s in (-1, 1):
                z, y = s * (Z + 1 - k), 4 + k
                patch = math.sin(x * .9 + k * .7) + math.sin(x * .37 - k) > .75
                edge = abs(x) == X + 1
                if k == Z + 1:
                    roof[x, y, 0] = (44, 5)
                    roof[x, y - 1, 0] = (98, 0)
                elif patch and not edge and k > 0:
                    roof[x, y, z] = (98, 0)
                else:
                    roof[x, y, z] = (109, 3 if s > 0 else 2)
                if not edge and k > 0 and abs(x) < X and y - 1 > 4 and k <= Z:
                    roof.setdefault((x, y - 1, z), (98, 0))
                if k > 2 and s > 0 and k <= Z and math.sin(x * .5 + 1) + .5 * math.sin(x * 1.3) + (k - 4) * .45 > .4:
                    roof[x, y, z] = (98, 0)
                    snow[x, y + 1, z] = (78, 1)
    # the porch over the way out
    for x in (-4, 4):
        for y in range(0, 4):
            frame[x, y, -9] = (85, 0) if y else ANDESITE
    for x in range(-4, 5):
        for z in (-10, -9, -8):
            roof[x, 4, z] = (44, 5)
        band[x, 4, -7] = TEAM
    # inside: shelves, desks, lamps
    rnd = random.Random(8)
    for x in (-8, 8):
        for z in (-5, -4, 4, 5):
            inner[x, 0, z] = inner[x, 1, z] = (47, 0)
            if rnd.random() < .6:
                inner[x, 2, z] = (47, 0)
    for x in (-6, -5, 5, 6):
        inner[x, 0, 5] = (126, 9)
    for x, z in ((-7, 1), (7, 1)):
        inner[x, 0, z], inner[x, 1, z] = (85, 0), (50, 5)
    for x in range(-8, 9, 4):                                               # tie beams with lamps
        for z in range(-5, 6):
            inner[x, 5, z] = (17, 9)
        inner[x, 4, 0] = (89, 0)
    chimney = {(6, y, 3): (45, 0) for y in range(9, 14)}
    chimney.update({(7, y, 3): (45, 0) for y in range(9, 14)})
    for table in (chimney, inner):
        for p in table:
            roof.pop(p, None)
            snow.pop(p, None)
    return {"foot": foot, "wall": wall, "frame": frame, "glass": glass, "roof": roof, "snow": snow, "band": band, "inside": inner, "chimney": chimney}


def mast():
    """The weather mast: a red and white lattice 15 high with a wind cross, a cup wheel and a red lamp."""
    pole = {(0, y, 0): (WOOL, 14) if y // 3 % 2 else WHITE for y in range(0, 15)}
    arms = {}
    for y, n in ((9, 3), (13, 2)):
        for k in range(1, n + 1):
            arms[k, y, 0] = arms[-k, y, 0] = (101, 0) if y == 9 else (85, 0)
            if y == 13:
                arms[0, y, k] = arms[0, y, -k] = (85, 0)
    arms[3, 10, 0], arms[-3, 10, 0] = (171, 15), (171, 8)
    arms[2, 14, 0] = arms[-2, 14, 0] = arms[0, 14, 2] = arms[0, 14, -2] = (171, 7)
    return {"pole": pole, "arms": arms, "lamp": {(0, 15, 0): (152, 0)}}


def ruin():
    """The first observatory of the mountain, a brick ring that lost its dome. It is its own half turn about the corner of four blocks."""
    rnd = random.Random(4)
    wall, rib, floor = {}, {}, {}
    for x in range(-8, 8):
        for z in range(-8, 0):
            d, a = math.hypot(x + .5, z + .5), math.atan2(z + .5, x + .5)
            if 6.1 <= d < 7.2:
                high = 4 + 2 * math.sin(2 * a + 2.4) + .7 * math.sin(9 * a) + rnd.random() * .5
                gap = abs(x + 1.5) < 2.2 or abs(z + 1) < 1.9 and x > 0
                for y in range(0, 0 if gap else max(1, round(high))):
                    wall[x, y, z] = (45, 0) if rnd.random() < .72 else (CLAY, 14) if y else ANDESITE
    for a in (-2.55, -.75):                                                 # two iron ribs of the dome still stand
        for k in range(0, 40):
            t = k / 39 * 1.15
            r, y = 6.4 * math.cos(t), 2 + 6.4 * math.sin(t)
            rib[math.floor(r * math.cos(a)), round(y), math.floor(r * math.sin(a))] = (CLAY, 7)
    whole = by_faces({**wall, **rib}, (CLAY, 7))
    rib = {p: b for p, b in whole.items() if p not in wall}
    for x in range(-2, 2):                                                  # the pier of the old telescope
        for z in range(-2, 0):
            floor[x, 0, z] = SMOOTH
            if x in (-1, 0) and z == -1:
                floor[x, 1, z] = floor[x, 2, z] = SMOOTH
    out = {"wall": wall, "ribs": rib, "pier": floor}
    return {n: {**c, **{(-x - 1, y, -z - 1): b for (x, y, z), b in c.items()}} for n, c in out.items()}


def balloon():
    """A weather balloon with its basket. The observer stands in the basket, its own half turn about the corner of four blocks."""
    bag, lines, basket = {}, {}, {}
    for x in range(-7, 7):
        for z in range(-7, 7):
            for y in range(6, 22):
                r = math.sqrt((x + .5) ** 2 + (z + .5) ** 2 + ((y - 13) * (.95 if y > 13 else .8)) ** 2)
                if 5.5 <= r < 6.6:
                    a = math.atan2(z + .5, x + .5)
                    bag[x, y, z] = YELLOW if y in (12, 13) else WHITE if round(a * 8 / math.pi) % 2 else PALE
    for x in range(-4, 4):
        for z in range(-7, 7):
            edge = x in (-4, 3) or z in (-7, 6)
            basket[x, 0, z] = PLANK if not edge else SPRUCE
            if edge:
                basket[x, 1, z] = (188, 0)
    for x in (-4, 3):
        for z in (-4, 3):
            for y in range(1, 12):
                if (x, y, z) not in bag:
                    lines[x, y, z] = (85, 0)
    basket = {p: b for p, b in basket.items() if p not in lines}
    return {"bag": bag, "lines": lines, "basket": basket}


def truck():
    """A yellow snow truck on tracks, 3 wide and 6 long, its cab toward -z."""
    track = {(x, 0, z): (173, 0) if z % 2 else (CLAY, 15) for x in (-2, 2) for z in range(-3, 4)}
    body = {(x, 1, z): YELLOW for x in range(-2, 3) for z in range(-3, 4)}
    body.update({(x, 0, z): DARK for x in (-1, 0, 1) for z in range(-2, 3)})
    cab = {(x, y, z): YELLOW if y == 4 or abs(x) == 2 and z == 1 else (95, 15) for x in range(-2, 3) for y in (2, 3, 4) for z in (-2, -1, 0, 1)
           if y == 4 or abs(x) == 2 or z in (-2, 1)}
    plough = {(x, y, -5): (42, 0) for x in range(-3, 4) for y in (0, 1)}
    plough.update({(x, 1, -4): DARK for x in (-1, 1)})
    lamp = {(-2, 5, -2): (152, 0), (2, 5, -2): (152, 0)}
    load = {(x, 2, z): (5, 0) for x in (-1, 0) for z in (2, 3)}
    load[1, 2, 3] = (170, 0)
    return {"tracks": track, "body": body, "cab": cab, "plough": plough, "lamps": lamp, "load": load}


def lamp_post():
    """A low red lamp, since white light spoils the night."""
    return {"post": {(0, 0, 0): (139, 0), (0, 1, 0): (85, 0)}, "lamp": {(0, 2, 0): (152, 0), (0, 3, 0): (44, 0)}}


def silversword(seed):
    """The plant of the high cinder: a silver rosette, one of them with a flowering stalk."""
    leaf = {(0, 0, 0): PALE, (1, 0, 0): PALE, (-1, 0, 0): PALE, (0, 0, 1): PALE, (0, 0, -1): PALE, (0, 1, 0): PALE}
    stalk = {(0, y, 0): (CLAY, 10) if y % 2 else (WOOL, 2) for y in range(2, 2 + seed)} if seed else {}
    return {"leaves": leaf, "stalk": stalk} if stalk else {"leaves": leaf}


def peak(r, high, seed):
    """A cinder cone far off, its foot in the clouds and snow on its head."""
    rnd = random.Random(seed)
    phase = [rnd.random() * 6.28 for _ in range(3)]
    rock, white = {}, {}
    tops = {}
    for x in range(-r - 2, r + 3):
        for z in range(-r - 2, r + 3):
            a = math.atan2(z, x)
            d = math.hypot(x, z) / (r * (1 + .1 * math.sin(3 * a + phase[0]) + .05 * math.sin(7 * a + phase[1])))
            if d < 1:
                mouth = min(1, .55 + d * 2.6)
                tops[x, z] = max(1, round(high * (1 - d) ** 1.25 * mouth + .8 * math.sin(x / 2 + phase[2]) * math.sin(z / 3)))
    for (x, z), t in tops.items():
        low = min(tops.get(q, 0) for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)))
        for y in range(max(0, min(low, t) - 1), t):
            snowy = y > high * .47 + 2.5 * math.sin(4 * math.atan2(z, x) + phase[1])
            (white if snowy else rock)[x, y, z] = (80, 0) if snowy else ((CLAY, 12), (172, 0), (CLAY, 7))[int(y / 3 + .6 * math.sin(x / 3)) % 3]
    return {"rock": rock, "snow": white}
