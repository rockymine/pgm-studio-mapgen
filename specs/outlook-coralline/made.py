"""What Coralline builds block by block: corals, weed, a wreck, a shell to wake in and a sunken shrine as recipes, and the creatures of the sea as models of blocks."""
import math
import random

PINK, MAGENTA, ORANGE, YELLOW, RED, PURPLE, CYAN, BLUE, LIME = ((159, n) for n in (6, 2, 1, 4, 14, 10, 9, 3, 5))
WHITE, BLACK, BRICK, DARK, PRISM, LAMP = (159, 0), (159, 15), (168, 1), (168, 2), (168, 0), (169, 0)
WEED, KELP, SPONGE, QUARTZ, IRON = (18, 7), (18, 5), (19, 0), (155, 0), (42, 0)
OAK, SPRUCE, PLANK, OLD, FENCE, CHEST = (17, 0), (17, 1), (5, 1), (5, 5), (188, 0), (54, 3)
SAND, SMOOTH = (12, 0), (24, 2)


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


# ---------------------------------------------------------------- corals and weed

def staghorn(main, tip, seed, arms=5, high=6):
    """A coral of arms: each leaves the foot by faces, climbs, and ends in a pale tip."""
    draw, stalk, tips = random.Random(seed), {(0, y, 0): main for y in range(3)}, {}
    for n in range(arms):
        turn = math.tau * (n + draw.random() * .5) / arms
        x, z, y, out = 0, 0, draw.choice((1, 2)), draw.uniform(2, 4)
        while y < high + draw.choice((-2, -1, 0, 1)):
            far = math.hypot(x, z)
            if far < out:
                if abs(x - math.cos(turn) * (far + 1)) > abs(z - math.sin(turn) * (far + 1)):
                    x += 1 if math.cos(turn) > 0 else -1
                else:
                    z += 1 if math.sin(turn) > 0 else -1
                stalk[x, y, z] = main
            y += 1
            stalk[x, y, z] = main
            if draw.random() < .22:
                side = draw.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
                tips[x + side[0], y, z + side[1]] = tip
        tips[x, y, z] = tip
    return recipe("object", stalk=stalk, tips=tips)


def brain(main, groove, reach):
    """A round coral with winding grooves."""
    out = {}
    span = math.ceil(reach)
    for x in range(-span, span + 1):
        for y in range(-1, span + 1):
            for z in range(-span, span + 1):
                if math.sqrt(x * x + (y * 1.25) ** 2 + z * z) <= reach:
                    wave = math.sin(x * 1.5 + 1.4 * math.sin(z * .9 + y)) + math.cos(z * 1.4 + 1.2 * math.sin(x * .8 - y))
                    out[x, y, z] = groove if wave > .55 else main
    return recipe("object", coral=out)


def table(main, under, reach, high):
    """A plate of coral on a stalk, with a smaller plate beside it."""
    stalk = {(0, y, 0): under for y in range(high)} | {(1, y, 0): under for y in range(high - 1)} | {(0, 0, 1): under, (-1, 0, 0): under, (0, 0, -1): under}
    plate = {}
    for (a, b, c), wide in (((0, high, 0), reach), ((2, high - 2, 1), reach * .6)):
        for x in range(-7, 8):
            for z in range(-7, 8):
                turn = math.atan2(z, x)
                far = math.hypot(x, z)
                if far <= wide + .7 * math.sin(3 * turn + a) + .4 * math.sin(7 * turn):
                    plate[a + x, b, c + z] = main
                    if far < wide * .5:
                        stalk[a + x, b - 1, c + z] = under
    return recipe("object", stalk=stalk, plate=plate)


def tubes(main, mouth, seed, count=5):
    """Upright pipes, three across, dark in the mouth."""
    draw, pipes, mouths = random.Random(seed), {}, {}
    for a, b in [(0, 0), (2, 1), (-1, 2), (-2, -1), (1, -2)][:count]:
        high = draw.randint(3, 7)
        for x, z in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(high if (x, z) != (0, 0) else high - 1):
                pipes[a + x, y, b + z] = main
        mouths[a, high - 2, b] = mouth
    return recipe("object", pipes=pipes, mouths=mouths)


def fan(main, vein, reach):
    """A flat coral fan, full of holes, on a short foot."""
    out = {(0, 0, 0): vein, (0, 1, 0): vein}
    for x in range(-reach, reach + 1):
        for y in range(0, reach * 2):
            far, turn = math.hypot(x, y), math.atan2(y, x)
            if 0 < far <= reach * 1.6 * (.75 + .25 * math.sin(turn)) and turn > .35 and turn < math.pi - .35:
                out[x, y + 1, 0] = vein if abs(math.sin(turn * 5)) < .3 else main
    for x in range(-reach, reach + 1):
        for y in range(4, reach * 2):
            if (x * 2 + y * 3) % 7 == 0 and (x, y, 0) in out and (x, y + 1, 0) in out and (x + 1, y, 0) in out and (x - 1, y, 0) in out:
                del out[x, y, 0]
    return recipe("object", fan=out)


def weed(seed, stems, low, high):
    """Weed: stems of leaves that sway, with a blade at the side here and there."""
    draw, out = random.Random(seed), {}
    for n in range(stems):
        x, z = (0, 0) if n == 0 else (draw.randint(-3, 3), draw.randint(-3, 3))
        tall, turn, block = draw.randint(low, high), draw.random() * 6, WEED if n % 3 else KELP
        px = x
        for y in range(tall):
            at = x + round(1.1 * math.sin(y / 2.6 + turn) - 1.1 * math.sin(turn))
            for a in range(min(px, at), max(px, at) + 1):
                out[a, y, z] = block
            if y > 1 and y % 3 == n % 3:
                out[at, y, z + (1 if y % 2 else -1)] = block
            px = at
    return recipe("object", weed=out)


def sponge():
    out = {(x, y, z): SPONGE for x in range(-1, 2) for y in range(3) for z in range(-1, 2) if abs(x) + abs(z) < 2 or y < 2 and x + z < 1}
    out |= {(3, 0, 0): SPONGE, (2, 0, 0): SPONGE, (3, 1, 0): SPONGE, (0, 3, 0): SPONGE}
    return recipe("object", sponge=out)


def clam():
    """An open clam seven across with a lamp for a pearl."""
    low, high, soft = {}, {}, {}
    for x in range(-4, 5):
        for z in range(-3, 4):
            if (x / 4.4) ** 2 + (z / 3.4) ** 2 <= 1:
                low[x, 0, z] = SMOOTH if x % 2 else WHITE
                if (x / 3.4) ** 2 + (z / 2.4) ** 2 > 1 and z < 2:
                    low[x, 1, z] = WHITE if x % 2 else SMOOTH
                elif z < 3:
                    soft[x, 1, z] = PINK
        for y in range(1, 6):
            if (x / 4.4) ** 2 + ((y - 1) / 4.6) ** 2 <= 1:
                high[x, y, 3 + (y > 3)] = SMOOTH if x % 2 else WHITE
                if y == 3:
                    high[x, y, 4] = WHITE
    return recipe("object", low=low, high=high, soft=soft, pearl={(0, 2, 0): LAMP})


def anchor():
    """An anchor stuck in the sand by one fluke, with a run of chain."""
    out = {}
    for y in range(12):
        out[0, y, 0] = IRON
    for x in range(-3, 4):
        out[x, 9, 0] = IRON
    for x in range(-5, 6):
        y = round((x / 5) ** 2 * 3.4)
        for b in range(y, y + (1 if abs(x) < 3 else 2)):
            out[x, b, 0] = IRON
    for x in (-5, 5):
        out[x, 5, 0], out[x // 5 * 4, 5, 0], out[x // 5 * 6, 4, 0] = IRON, IRON, IRON
        out[x // 5 * 6, 3, 0] = IRON
    for x, y in ((-1, 12), (1, 12), (-1, 13), (1, 13), (0, 14), (-1, 14), (1, 14), (0, 11)):
        out[x, y, 0] = IRON
    del out[0, 11, 0]
    out[-1, 11, 0], out[1, 11, 0], out[0, 10, 0], out[0, 11, 0] = IRON, IRON, IRON, IRON
    return recipe("object", anchor=out, growth={(1, 5, 0): (18, 7), (1, 4, 0): (18, 7), (-1, 7, 0): ORANGE, (0, 6, 1): PINK, (0, 5, 1): PINK})


def wreck():
    """A small ship broken in two, lying a little on its side, with a way through the break. It runs along z."""
    hull, ribs, deck, mast, growth = {}, {}, {}, {}, {}
    draw = random.Random(4)
    for z in range(-14, 15):
        if -3 <= z <= 1:
            continue
        aft = z > 0
        t = (z + 14) / 28
        wide = 4.6 * min(1, math.sin(min(1, t * 2.1) * math.pi / 2) + .12) if not aft else 4.6 - 1.2 * max(0, (z - 8) / 6)
        tall = 6 + round(2.6 * (t - .42) ** 2 * 4) + (2 if z > 9 else 0)
        ragged = 0 if abs(z + 1) > 4 else draw.randint(0, 3)
        for y in range(tall - ragged):
            side = max(0, round(wide * min(1, .35 + math.sqrt(y / 5) * .75)))
            lean = round((y - 3) * .22)
            below = max(0, round(wide * min(1, .35 + math.sqrt(max(0, y - 1) / 5) * .75)))
            for s in (-1, 1):
                for a in range(min(side, below), side + 1):
                    if draw.random() < .06 and 1 < y < tall - 2:
                        continue
                    hull[s * a + lean, y, z] = SPRUCE_Z if y == tall - 1 - ragged else PLANK if (z + y) % 5 else OLD
                if z % 4 == 0 and y < tall - ragged - 1 and side > 1:
                    ribs[s * (side - 1) + lean, y, z] = OAK
            if y == 0:
                for a in range(-side, side + 1):
                    hull[a + lean, 0, z] = PLANK
            if y == 4 and (aft and z > 4 or z < -7) and draw.random() < .85:
                for a in range(-side + 1, side):
                    if draw.random() < .88:
                        deck[a + lean, y, z] = OLD if a % 3 else PLANK
    for z in (-14, 14):
        for y in range(0, 9 if z > 0 else 8):
            wide = 0 if z < 0 else 3
            for a in range(-wide, wide + 1):
                hull.setdefault((a + round((y - 3) * .22), y, z), PLANK if y % 3 else OLD)
    for n in range(13):
        mast[-n // 2 - 3, 4 + n // 3, 6 + (n > 6)] = (17, 5) if n else OAK
    mast = {}
    for y in range(0, 14):
        mast[round((y - 3) * .22), y, -9] = OAK
    for a in range(-4, 5):
        mast[2 + a, 11, -9] = (17, 4)
    for a, y, z, block in ((5, 5, 7, ORANGE), (5, 4, 7, ORANGE), (-4, 5, 10, PINK), (5, 3, -8, YELLOW), (-3, 6, 9, PINK), (3, 11, -8, WEED), (3, 10, -8, WEED), (-1, 10, -9, WEED), (-1, 9, -9, WEED)):
        if any((a + i, y + j, z + k) in hull or (a + i, y + j, z + k) in mast or (a + i, y + j, z + k) in growth for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            growth[a, y, z] = block
    return recipe("object", deck=deck, ribs=ribs, hull=hull, mast=mast, growth=growth)


SPRUCE_Z = (17, 9)


def shell():
    """The scallop a team wakes in: ribs rise from a hinge at the back and arch over an open floor toward -z."""
    ribs, rim = {}, {}
    for x in range(-8, 8):
        for y in range(0, 12):
            for z in range(-7, 7):
                a, b, c = (x + .5) / 7.4, y / 9.2, (z + .5 - 5.2) / 11.2
                off = math.sqrt(a * a + b * b + c * c)
                turn = math.atan2(a, max(.001, math.hypot(b, 0)))
                wave = .045 * math.cos(turn * 11)
                if c <= .06 and .84 + wave < off <= 1.0 + wave and (z > -6 or y > 5):
                    if abs(x + .5) < 4 and z < 0 and y < 5:
                        continue
                    ribs[x, y, z] = (WHITE, PINK, ORANGE)[0 if math.cos(turn * 11) > .1 else 1 if math.cos(turn * 11) > -.75 else 2]
    for x in range(-7, 7):                                                             # the back wall, a second shell standing up
        for y in range(0, 10):
            if ((x + .5) / 7.2) ** 2 + (y / 9.4) ** 2 <= 1:
                turn = math.atan2(x + .5, y + 1.5)
                rim[x, y, 6] = (WHITE, PINK)[math.cos(turn * 11) < 0]
    lights = {(x, 0, 5): LAMP for x in (-5, 4)}
    return recipe("house", ribs=ribs, back=rim, lights=lights)


def shrine():
    """The sunken shrine that keeps the wool, 14 by 14, open toward -z: pillars, broken walls and half a roof."""
    walls, pillars, roof, growth = {}, {}, {}, {}
    draw = random.Random(9)
    for x in range(-7, 7):
        for z in range(-7, 7):
            edge = x in (-7, 6) or z in (-7, 6)
            if not edge:
                continue
            along = z if x in (-7, 6) else x
            if along in (-7, -3, 2, 6) or abs(x + .5) > 6 and abs(z + .5) > 6:
                for y in range(7):
                    pillars[x, y, z] = DARK if y in (0, 6) else BRICK
            elif not (z == -7 and -3 < x < 2):
                for y in range(2 + (draw.random() < .6) + (z == 6) * 3):
                    walls[x, y, z] = PRISM if draw.random() < .7 else BRICK
    for x in range(-8, 8):
        for z in range(-8, 8):
            far = max(abs(x + .5), abs(z + .5))
            if far > 5 and not (x > 2 and z < -5):
                roof[x, 7, z] = DARK if far > 7 else BRICK
            if 3 < far < 6 and x + z < 6:
                roof[x, 8, z] = BRICK if draw.random() < .8 else PRISM
            if far < 4 and far > 1.6 and x + z < 3:
                roof[x, 9, z] = DARK
    lights = {(x, 6, z): LAMP for x in (-6, 5) for z in (-6, 5)}
    for x, y, z, block in ((-8, 8, -8, PINK), (-8, 9, -8, PINK), (-7, 8, -8, PINK), (5, 8, 6, ORANGE), (5, 9, 6, ORANGE), (6, 8, 6, ORANGE), (-3, 10, 1, YELLOW), (-3, 11, 1, YELLOW), (-3, 10, 0, YELLOW)):
        growth[x, y, z] = block
    for x, z, down in ((-8, -2, 4), (7, 1, 5), (-8, 3, 3), (-4, -8, 3), (3, 7, 4)):
        for y in range(7 - down, 7):
            growth[x, y, z] = WEED
    return recipe("house", walls=walls, pillars=pillars, roof=roof, lights=lights, growth=growth)


def arch(main, tip):
    """A thick arch of coral rock, open below, that stands over the middle reef."""
    draw, out, grown = random.Random(3), {}, {}
    for n in range(0, 121):
        turn = math.pi * n / 120
        a, b = 8 * math.cos(turn), 8.5 * math.sin(turn)
        c = 2.2 * math.sin(2 * turn)
        thick = 1.5 + .5 * math.sin(turn * 5) + .5 * abs(math.cos(turn))
        for x in range(math.floor(a) - 3, math.ceil(a) + 4):
            for y in range(max(0, math.floor(b) - 3), math.ceil(b) + 4):
                for z in range(math.floor(c) - 3, math.ceil(c) + 4):
                    if math.dist((x, y, z), (a, b, c)) <= thick:
                        out[x, y, z] = (24, 0) if (x * 3 + y + z * 2) % 7 else PRISM
    for (x, y, z) in sorted(out):
        if (x, y + 1, z) not in out and y > 3 and draw.random() < .3:
            for up in range(1, draw.randint(2, 4)):
                grown[x, y + up, z] = main if up < 3 else tip
    return recipe("object", rock=out, coral=grown)


def howdah():
    """The seat of those who watch, on the back of the turtle: a floor of old temple stone, its y 0, under four pillars and a broken ring, grown over with coral."""
    floor, frame, growth = {}, {}, {}
    for x in range(-7, 7):
        for z in range(-6, 6):
            far = math.hypot((x + .5) / 6.8, (z + .5) / 5.8)
            if far <= 1:
                floor[x, 0, z] = DARK if far > .84 else BRICK if (x // 2 + z // 2) % 2 else PRISM
                floor[x, -1, z] = DARK
    corners = [(-5, -4), (4, -4), (-5, 3), (4, 3)]
    for x, z in corners:
        for y in range(1, 6):
            frame[x, y, z] = DARK if y in (1, 5) else BRICK
    for x in range(-5, 5):
        for z in (-4, 3):
            if not (z == 3 and -1 < x < 3):                                             # the gap where the ring broke
                frame[x, 6, z] = DARK
    for z in range(-4, 4):
        for x in (-5, 4):
            frame[x, 6, z] = DARK
    for x, z in corners:
        frame[x, 7, z] = LAMP
    for x, y, z, block in ((-6, 1, 1, PINK), (-6, 2, 1, PINK), (-6, 1, 2, PINK), (5, 1, -2, ORANGE), (5, 2, -2, ORANGE), (5, 3, -2, YELLOW), (5, 1, -1, YELLOW),
                           (5, 1, 1, PURPLE), (5, 2, 1, PURPLE), (-6, 1, -2, YELLOW), (-4, 7, -4, MAGENTA), (-3, 7, -4, MAGENTA), (-4, 8, -4, PINK)):
        growth[x, y, z] = block
    for x, z, down in ((-2, -4, 3), (2, -4, 2), (-3, 3, 3), (3, 3, 2), (4, 1, 3), (-5, 0, 2)):
        for y in range(6 - down, 6):
            growth[x, y, z] = WEED
    return recipe("object", floor=floor, frame=frame, growth=growth)


ALL = {
    "howdah": howdah(),
    "staghorn-pink": staghorn(PINK, WHITE, 1), "staghorn-orange": staghorn(ORANGE, YELLOW, 2, 6, 7), "staghorn-purple": staghorn(PURPLE, PINK, 3, 5, 8), "staghorn-red": staghorn(RED, ORANGE, 5, 4, 5),
    "brain-yellow": brain(YELLOW, ORANGE, 3.4), "brain-pink": brain(PINK, MAGENTA, 2.6), "brain-lime": brain(LIME, YELLOW, 2.3),
    "table-magenta": table(MAGENTA, PURPLE, 4.6, 5), "table-orange": table(ORANGE, RED, 3.8, 4), "table-blue": table(BLUE, CYAN, 4.2, 6),
    "tubes-purple": tubes(PURPLE, BLACK, 4), "tubes-yellow": tubes(YELLOW, BLACK, 8, 4), "tubes-blue": tubes(BLUE, BLACK, 6),
    "fan-magenta": fan(MAGENTA, PURPLE, 5), "fan-red": fan(RED, MAGENTA, 4),
    "weed-tall": weed(2, 6, 8, 14), "weed-mid": weed(5, 5, 5, 9), "weed-low": weed(7, 5, 2, 4),
    "sponge": sponge(), "clam": clam(), "anchor": anchor(), "wreck": wreck(), "shell": shell(), "shrine": shrine(), "arch": arch(MAGENTA, PINK),
}


# ---------------------------------------------------------------- creatures that float: {(x, y, z): material name}

def posed(shape, at, yaw, span, pitch=0):
    """The blocks of a creature. `shape` answers for a place `u` toward its nose, `v` up and `w` to its side; `yaw` turns the nose from +x toward +z."""
    out, turn, tip = {}, math.radians(yaw), math.radians(pitch)
    for x in range(-span, span + 1):
        for y in range(-span, span + 1):
            for z in range(-span, span + 1):
                along, w = x * math.cos(turn) + z * math.sin(turn), -x * math.sin(turn) + z * math.cos(turn)
                u, v = along * math.cos(tip) + y * math.sin(tip), -along * math.sin(tip) + y * math.cos(tip)
                block = shape(u, v, w)
                if block:
                    out[at[0] + x, at[1] + y, at[2] + z] = block
    return out


def fish(long, high, wide, skin):
    """A fish, `skin` naming the material from the place along it and up it, each from -1 to 1."""
    def shape(u, v, w):
        body = (u / long) ** 2 + (v / high) ** 2 + (w / wide) ** 2
        if body <= 1:
            if abs(u - long * .62) < .6 and abs(v - high * .2) < .6 and abs(w) > wide * .35:
                return "black"
            return skin(u / long, v / high)
        if abs(w) <= .6:
            back = (-u - long * .8) / (long * .55)
            if 0 <= back <= 1 and abs(v) <= high * (.3 + .75 * back) and abs(v) >= high * (back - .55):
                return skin(-1.2, v / high)
            if -long * .55 < u < long * .35 and 0 < abs(v) <= high * (1.35 - .3 * abs(u / long)) and (v > 0 or u < 0):
                return skin(-1.1, v / high)
        return None
    return shape


def whale(u, v, w):
    """A whale 46 long: blunt head, pale grooved belly, flippers and a level fluke."""
    t = (22 - u) / 44
    if 0 <= t <= 1:
        reach = 7.2 * (min(1, t / .16) ** .5 if t < .16 else 1) * (1 if t < .45 else 1 - .86 * ((t - .45) / .55) ** 1.35)
        off = math.hypot(v / .92, w)
        if off <= reach:
            if off > reach - 1.3 and abs(u - 12) < .8 and abs(v + .6) < .7:
                return "white" if abs(u - 12) > .45 else "black"
            if v < -reach * .3 and t < .62:
                return "groove" if round(w) % 3 == 0 else "white"
            return "deep" if v > reach * .45 else "whale"
    if 3 < abs(w) < 15 and abs(u - (7 - (abs(w) - 5) * .75)) < 2.6 - (abs(w) - 5) * .12 and abs(v + 2.5 + (abs(w) - 5) * .35) < .8:
        return "deep"
    if abs(w) < 9.5 and abs(v) < .9 and -28 + abs(w) * -.1 < u < -20 and u < -20.5 - abs(w) * .35 and u > -23.5 - abs(w) * .55:
        return "deep"
    if abs(w) < .7 and -11 < u < -7 and 0 < v < 7.2 - (u + 11) * -.2 - 1 and v < 6:
        return "deep"
    return None


def manta(u, v, w):
    """A manta 25 across, its wing tips raised, with two horns and a thin tail."""
    side = abs(w)
    rise = (side / 12) ** 2 * 5
    if side <= 12.5:
        front, back = 5.5 - side * .42, -6.5 + side * .38 + (1.5 if side < 2 else 0)
        thick = 1.6 - side * .09
        if back <= u <= front and abs(v - rise) <= max(.55, thick):
            return "white" if v - rise < -.4 and side < 9 else "spot" if side > 3 and side < 6 and abs(u - 1.5) < 1.4 else "ink"
    if 1.5 < side < 3.1 and 5 < u < 8.5 and abs(v) < .7:
        return "ink"
    if side < .6 and -17 < u < -5 and abs(v - .2) < .6:
        return "ink"
    return None


def turtle(u, v, w):
    """A sea turtle 23 long with a tiled back."""
    if v >= -1 and (u / 8.4) ** 2 + (v / 4.6) ** 2 + (w / 7) ** 2 <= 1:
        return "tile" if (math.sin(u * .95) * math.cos(w * .95 + (round(u / 3.3) % 2) * 1.5)) ** 2 > .12 else "back"
    if -2.2 <= v < -1 and (u / 7.8) ** 2 + (w / 6.4) ** 2 <= 1:
        return "belly"
    if ((u - 10.5) / 3) ** 2 + ((v + .2) / 2) ** 2 + (w / 2) ** 2 <= 1:
        return "black" if abs(u - 11.5) < .6 and abs(v - .4) < .6 and abs(w) > 1 else "skin"
    side = abs(w)
    if 4 < side < 15 and abs(u - (5 - (side - 5) * .65)) < 2.3 - (side - 5) * .13 and abs(v + 1.4 - (side - 5) * .16) < .75:
        return "skin"
    if 3 < side < 8 and abs(u + 6.6 + (side - 3) * .6) < 1.4 and abs(v + 1.4) < .7:
        return "skin"
    return None


def shark(u, v, w):
    """A shark 24 long with a pointed nose and an upright tail."""
    t = (12 - u) / 24
    if 0 <= t <= 1:
        reach = 2.9 * math.sin(math.pi * min(1, t * .95 + .06)) ** .75
        if math.hypot(v, w) <= reach:
            if abs(u - 8.6) < .6 and abs(v - .6) < .6 and abs(w) > .9:
                return "black"
            return "white" if v < -.7 else "grey"
    if abs(w) < .6:
        if -1 < u < 4 and 0 < v < 2 + (4 - u) * .85 and v < 6:
            return "grey"
        back = -u - 10
        if 0 <= back <= 5 and (back - .8 <= v * .8 <= back + 1.6 or back * .7 - .6 <= -v <= back * .7 + 1):
            return "grey"
    if 1.5 < abs(w) < 7.5 and abs(u - (3.6 - abs(w) * .6)) < 1.5 and abs(v + 1 + abs(w) * .16) < .65:
        return "grey"
    return None


def jelly(at, reach, seed, skin):
    """A jellyfish: a dome of glass, a frill, and arms that sway below it."""
    out, draw = {}, random.Random(seed)
    for x in range(-reach, reach + 1):
        for z in range(-reach, reach + 1):
            for y in range(0, reach + 1):
                off = math.sqrt(x * x + (y * 1.15) ** 2 + z * z)
                if off <= reach + .2 and (off > reach - 1.1 or y == 0 and off < reach * .45):
                    out[x, y, z] = "core" if off < reach * .45 else skin
    for n in range(8):
        turn = math.tau * n / 8
        a, b = (reach - .6) * math.cos(turn), (reach - .6) * math.sin(turn)
        if n % 2:
            a, b = a * .35, b * .35
        px = pz = None
        for y in range(1, draw.randint(7, 13) + (n % 2) * 2):
            x, z = round(a + .9 * math.sin(y / 2.2 + n)), round(b + .9 * math.cos(y / 2.6 + n))
            if px is not None and px != x and pz != z:
                out[x, -y, pz] = "core" if n % 2 else skin
            if px is not None and (px != x or pz != z):
                out[px, -y, pz] = "core" if n % 2 else skin
            out[x, -y, z], px, pz = "core" if n % 2 else skin, x, z
    return {(at[0] + x, at[1] + y, at[2] + z): name for (x, y, z), name in out.items()}


def squid(u, v, w):
    """A red squid 34 long, its eight arms trailing in a bundle that opens."""
    if u >= 0:
        if u <= 16 and math.hypot(v, w) <= 4.2 * math.sqrt(max(0, 1 - (u / 16) ** 1.7)):
            return "pale" if (round(u) * 3 + round(v) * 5 + round(w) * 7) % 11 == 0 else "red"
        if 9 < u < 16 and abs(v) < .7 and abs(w) < 1 + (16 - u) * 1.1:
            return "red"
        return None
    if u > -4 and math.hypot(v, w) <= 3.4:
        if math.hypot(u + 2, v) < 1.3 and abs(w) > 2.2:
            return "black" if math.hypot(u + 2, v) < .7 else "white"
        return "red"
    if u > -19:
        turn, far = math.atan2(v, w), math.hypot(v, w)
        open_ = 1.8 + (-u - 4) * .28 + .8 * math.sin(u / 2)
        near = min(abs((turn - math.tau * n / 8 - .12 * math.sin(u / 3) + math.pi) % math.tau - math.pi) for n in range(8))
        if abs(far - open_) < .75 and near * far < .85:
            return "pale" if u < -16 else "red"
    return None
