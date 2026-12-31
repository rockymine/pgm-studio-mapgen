"""What Patchwork builds block by block: the tools of a sewing box, at the size of houses, and the cat that sleeps beside them.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Buildings are even: their middle is the corner of the blocks -1 and 0.
White wool in a part named `cloth` takes the team's colour by a paint rule of the spec, and so does white clay in a part named `shade`."""
import math

from spec_helpers import fill, recipe

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
CLOTH, SHADE, WHITE, BLACK = (35, 0), (159, 0), (155, 0), (35, 15)
ORANGE, SKY, YELLOW, LIME, PINK = ((35, n) for n in (1, 3, 4, 5, 6))
BIRCH, OAK, SPRUCE, DARK, FENCE, BULB, STEEL, GOLD, RUST, LEAF = (5, 2), (5, 0), (5, 1), (5, 5), (85, 0), (89, 0), (42, 0), (41, 0), (159, 1), (159, 13)
NEAR = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def disc(r, y, block, middle=0.0):
    reach = range(-math.ceil(r) - 1, math.ceil(r) + 2)
    return {(x, y, z): block for x in reach for z in reach if math.hypot(x - middle, z - middle) <= r}


def ball(at, r, squash=(1, 1, 1)):
    spans = [range(math.floor(c - r * s) - 1, math.ceil(c + r * s) + 2) for c, s in zip(at, squash)]
    return {(x, y, z) for x in spans[0] for y in spans[1] for z in spans[2] if sum(((p - c) / s) ** 2 for p, c, s in zip((x, y, z), at, squash)) <= r * r}


def stick(a, b, r=.6):
    count = round(math.dist(a, b) * 2)
    return set().union(*(ball([p + (q - p) * k / count for p, q in zip(a, b)], r) for k in range(count + 1)))


def skin(solid):
    return {(x, y, z) for x, y, z in solid if any((x + a, y + b, z + c) not in solid for a, b, c in NEAR)}


# ---------------------------------------------------------------- rooms

def sewing_box():
    """The team's spawn: a wooden box ten blocks square with quilted walls, open in front, its lid leaning back on two hinges."""
    wood, frame, cloth, room, lamp = {}, {}, {}, {}, {}
    for x in range(-5, 5):
        for z in range(-5, 5):
            edge, corner = x in (-5, 4) or z in (-5, 4), x in (-5, 4) and z in (-5, 4)
            for y in range(6):
                if corner or edge and y in (0, 5):
                    frame[x, y, z] = DARK
                elif edge:
                    along = z if x in (-5, 4) else x
                    wood[x, y, z] = BIRCH if (along + 5) // 2 % 2 else SPRUCE
            if not edge:                                                                    # half a tray lies across the back
                if z >= 0:
                    wood[x, 5, z] = BIRCH
    for x in range(-3, 3):                                                                  # the way out
        for y in range(5):
            wood.pop((x, y, -5), None), frame.pop((x, y, -5), None)
    for x in range(-5, 5):                                                                  # the lid, two blocks deep, quilted inside
        for k in range(9):
            y, z = 6 + k, 4 + k // 3
            rim = x in (-5, 4) or k in (0, 8)
            frame[x, y, z + 1] = DARK
            if rim:
                frame[x, y, z] = DARK
            else:
                cloth[x, y, z] = CLOTH if (x + k) % 4 and (x - k) % 4 else SHADE
    cloth |= {(x, 6, z): (PINK, SKY, YELLOW)[(x + 5) // 3] if (x + 5) % 3 != 2 else BIRCH for x in range(-4, 4) for z in (1, 2) if x < 4}
    room |= {(x, 0, 3): (54, 2) for x in (-3, 2)} | {(x, 0, 3): BIRCH for x in (-2, -1, 0, 1)} | {(x, 1, 3): (PINK, SKY, YELLOW, LIME)[x + 2] for x in (-2, -1, 0, 1)}
    lamp |= {(x, 4, z): BULB for x in (-4, 3) for z in (-2, 2)}
    built = recipe("house", wood=wood, frame=frame, cloth=cloth, room=room, lamp=lamp)
    goods = [{"slot": n, "item": material, "count": 64} for n, material in enumerate(("planks", "planks", "cobblestone", "cobblestone", "fence", "stone_button", "stone_pressure_plate", "ladder", "glass"))]
    next(part for part in built["parts"] if part["name"] == "room")["contents"] = [{"at": [x, 0, 3], "items": goods} for x in (-3, 2)]
    return built


def shell(whole):
    """The outer skin of a body without a hole in it, open below."""
    body = {at for at in whole if at[1] >= 0}
    near = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]
    return {(x, y, z) for x, y, z in body if any((x + a, y + b, z + c) not in body for a, b, c in near if y + b >= 0)}


def yarn():
    """A wool room: a ball of yarn ten blocks wide, wound in three directions, with two needles through its top."""
    cloth, shade, needle, lamp = {}, {}, {}, {}
    whole = ball((-.5, 3.2, -.5), 5.1)
    wall = shell(whole)
    for x, y, z in wall:
        if x in range(-2, 2) and y < 4 and z < 0:
            continue
        u, v, w = x + .5, y - 3.2, z + .5
        turn = (u + v, v - w, w + u)[0 if u > 1.5 else 1 if u < -1.5 else 2]
        (cloth if math.floor(turn / 1.5) % 2 else shade)[x, y, z] = CLOTH if math.floor(turn / 1.5) % 2 else SHADE
    for side in (-1, 1):
        a, b = (-.5 + side * 7.5, 12.5, 1.5 * side), (-.5 - side * 2, 5.5, 0)
        needle |= {at: BIRCH for at in stick(a, b, .75) if at not in whole - wall}
        needle |= {at: GOLD for at in ball(a, 1.5)}
    lamp |= {(x, 6, z): BULB for x in (-1, 0) for z in (-1, 0)}
    return recipe("house", cloth=cloth, shade=shade, needle=needle, lamp=lamp)


def pincushion():
    """A wool room: a pincushion like a tomato, ten blocks wide, eight segments under a green star, pins all over it."""
    cloth, shade, star, pin, lamp = {}, {}, {}, {}, {}
    for x, y, z in shell(ball((-.5, 3, -.5), 5.2, (1, .86, 1))):
        if x in range(-2, 2) and y < 4 and z < 0:
            continue
        turn = math.degrees(math.atan2(z + .5, x + .5)) % 45
        if min(turn, 45 - turn) < 9 and y < 7:
            shade[x, y, z] = SHADE
        else:
            cloth[x, y, z] = CLOTH
    top = 7
    for x in range(-5, 5):
        for z in range(-5, 5):
            u, v = abs(x + .5), abs(z + .5)
            if max(u, v) < 1 or min(u, v) < 1 and max(u, v) < 4 or abs(u - v) < .1 and u < 3:
                star[x, max([y for (a, y, b) in cloth.keys() | shade.keys() if (a, b) == (x, z)] or [top]) + 1, z] = LEAF
    for (x, y, z), out, colour in (((-5, 5, 2), (-1.2, 1.6, .5), YELLOW), ((4, 5, -3), (1.2, 1.6, -.5), SKY), ((3, 6, 3), (.8, 1.8, .8), PINK), ((-4, 6, -3), (-.8, 1.8, -.8), LIME)):
        end = [p + 2.4 * q for p, q in zip((x, y, z), out)]
        pin |= {at: STEEL for at in stick((x, y, z), end, .55)} | {at: colour for at in ball([round(c) + .5 for c in end], 1)}
    lamp |= {(x, 6, z): BULB for x in (-1, 0) for z in (-1, 0)}
    pin = {at: block for at, block in pin.items() if at not in cloth and at not in shade}
    return recipe("house", cloth=cloth, shade=shade, pin=pin, star=star, lamp=lamp)


def bobbin():
    """A wool monument: an empty bobbin that waits for its thread, the pedestal in its middle."""
    foot = {(x, 0, z): BIRCH for x in range(-2, 3) for z in range(-2, 3) if (x or z) and abs(x) + abs(z) < 4}
    post = {(x, y, z): FENCE for x in (-1, 1) for z in (-1, 1) for y in (1, 2, 3)}
    head = {(x, 4, z): BIRCH for x in range(-2, 3) for z in range(-2, 3) if abs(x) + abs(z) < 4} | {(0, 5, 0): BULB}
    return recipe("object", foot=foot, post=post, head=head)


# ---------------------------------------------------------------- cover

def spool(thread, light, tall=5):
    """A spool four blocks wide, its thread wound in rows of two shades."""
    wood = {at: OAK for y in (0, tall + 1) for at in disc(2.6, y, OAK, -.5)} | {(x, tall + 2, z): DARK for x in (-1, 0) for z in (-1, 0)}
    wound = {at: thread if y % 2 else light for y in range(1, tall + 1) for at in disc(1.6, y, thread, -.5)}
    return recipe("object", wood=wood, wound=wound)


def button(colour, high=1):
    """A button six blocks wide with a rim and four holes, or a stack of them, each in its own colour."""
    out, dark = {}, {}
    for n in range(high):
        tone = (colour, WHITE, SKY)[n % 3] if high > 1 else colour
        out |= disc(3, n, tone, -.5)
    dark |= {(x, high - 1, z): BLACK for x in (-2, 1) for z in (-2, 1)}
    return recipe("object", disc=out, hole=dark)


def thimble():
    """A thimble upside down on its mouth, six blocks high, dimpled in rows."""
    cup = {}
    for y in range(6):
        r = 2.7 - y * .16
        for x, _, z in disc(r, y, STEEL, -.5):
            if y == 5 or math.hypot(x + .5, z + .5) > r - 1:
                cup[x, y, z] = (1, 6) if y and y < 5 and (x + z + y) % 3 == 0 else STEEL
    return recipe("object", cup=cup)


def pin(colour):
    """A dressmaker's pin stuck upright, its head a ball."""
    return recipe("object", shaft={(0, y, 0): STEEL for y in range(5)}, head={at: colour for at in ball((0, 6, 0), 1.45)})


def scissors():
    """A pair of scissors, open, points down: gold loops above, two steel blades that cross at a screw."""
    blade, edge, loop = {}, {}, {}
    for side in (-1, 1):
        for k in range(61):
            t = k / 60
            x, y, half = side * (-5.5 * t + .4 * (1 - t)), 21 - 19 * t, 1.6 * (1 - t) + .3
            for a in range(math.floor(x - half), math.ceil(x + half) + 1):
                if abs(a - x) <= half:
                    blade[a, round(y), 0 if side > 0 else 1] = STEEL
                    if (a - x) * side < -half + .9:
                        edge[a, round(y), 0 if side > 0 else 1] = (1, 6)
            x, y = side * 3.4 * t, 21 + 5 * t
            loop |= {at: RUST for at in ball((x, y, .5), 1.2)}
        for k in range(48):
            a = math.tau * k / 48
            loop |= {at: RUST for at in ball((side * 6.2 + 3.3 * math.cos(a), 29.5 + 4.6 * math.sin(a), .5), 1.15)}
    blade |= {(x, y, z): GOLD for x in (-1, 0, 1) for y in (20, 21, 22) for z in (-1, 2) if abs(x) + abs(y - 21) < 2}
    return recipe("object", blade=blade, edge=edge, loop=loop)


# ---------------------------------------------------------------- above the map

def cat():
    """Where the watchers stand: the corner of a great cushion, a ginger cat curled up asleep on the rest of it."""
    pillow, seam, tuft, fur, stripe, white, dark = {}, {}, {}, {}, {}, {}, {}
    for x in range(-9, 25):
        for z in range(-15, 16):
            u, v = abs(x - 7.5) / 16.5, abs(z) / 15.5
            puff = 1 - max(u, v) ** 5
            if u ** 6 + v ** 6 <= 1:
                for y in (0, -1, -2, -3):
                    if y in (0, -1, -2) or puff > .35:
                        pillow[x, y, z] = SKY if (x + z) % 6 and (x - z) % 6 else WHITE
                if puff < .3:
                    seam[x, -1, z] = PINK
    for x, z in ((-9, -14), (-9, 14), (24, -14), (24, 14)):
        tuft |= {at: YELLOW for at in ball((x, -1, z), 1.6)} | {(x, y, z): YELLOW for y in range(-6, -2)}
    middle, body = (11, 0), set()
    for k in range(70):                                                                     # the back, a ring that thickens toward the haunch
        t = k / 69
        a = math.radians(-120 + 290 * t)
        r = 2.2 + 1.5 * math.sin(math.pi * min(1, t * 1.05))
        body |= {at for at in ball((middle[0] + 6.6 * math.cos(a), r - .4, middle[1] + 6.6 * math.sin(a)), r) if at[1] > 0}
    belly = {at for at in ball((11, 0, 0), 5, (1, .5, 1)) if at[1] > 0}
    head = {at for at in ball((1.6, 4, -4), 3.7, (1, .92, 1.15)) if at[1] > 0}
    for side in (-1, 1):
        for h in range(4):
            head |= {(x, 6 + h, round(-4 + side * 2.6) + s) for x in (1, 2) for s in range(-1, 2) if abs(s) <= (3 - h) / 2 + .1}
    tail = set()
    for k in range(40):
        a = math.radians(172 - 3.3 * k)
        tail |= {at for at in ball((11 + 9.6 * math.cos(a), 1.9, 9.6 * math.sin(a)), 1.5) if at[1] > 0}
    for at in skin(body | belly | head | tail):
        x, y, z = at
        a = math.degrees(math.atan2(z - middle[1], x - middle[0]))
        striped = at in tail and round(a) // 12 % 2 == 0 or at in body and at not in head and round(a + 360) % 40 < 9 and y > 3 or at in head and y > 6 and abs(z + 4) in (0, 2) and x < 4
        (stripe if striped else fur)[at] = RUST if striped else ORANGE
    front = {}
    for x, y, z in head:
        front[y, z] = min(front.get((y, z), 99), x)
    for (y, z), x in front.items():
        if y in (2, 3) and abs(z + 4) <= 2 or y == 1 and abs(z + 4) <= 3:
            white[x, y, z] = WHITE
        if y == 4 and abs(z + 4) in (2, 3):
            dark[x, y, z] = BLACK
        if (y, z) == (3, -4):
            dark[x, y, z] = PINK
    white |= {at: WHITE for at in ball((1, 1.4, 2), 1.5, (1.5, 1, 1)) if at[1] > 0}                 # a paw under the chin
    built = recipe("object", pillow=pillow, seam=seam, tuft=tuft, fur=fur, stripe=stripe, white=white, dark=dark)
    heads = [(-6, 2, -3), (-6, 2, 3)]
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]})
    return built


def marker():
    """The marker of a wool: a hanging skein in its colour."""
    cloth = {(x, y, z): CLOTH for x in range(-2, 3) for y in range(1, 7) for z in range(-1, 2) if abs(x) + abs(y - 3.5) * .8 < 3.4}
    return recipe("object", cloth=cloth, tie={(x, 3, z): WHITE for x in range(-2, 3) for z in range(-1, 2)} | {(0, y, 0): FENCE for y in (7, 8)})


def spawn_pad():
    """A button in the team's colour, four blocks wide, lit through its holes."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in range(-2, 2) for z in range(-2, 2) if not (x in (-2, 1) and z in (-2, 1))}, light={(x, 0, z): BULB for x in (-1, 0) for z in (-1, 0)})


ALL = {"sewing-box": sewing_box(), "yarn": yarn(), "pincushion": pincushion(), "bobbin": bobbin(), "spool-pink": spool(PINK, (35, 0)), "spool-sky": spool(SKY, (159, 3), 4), "spool-yellow": spool(YELLOW, (159, 4), 3), "button-pink": button(PINK),
       "button-yellow": button(YELLOW), "buttons": button(PINK, 3), "thimble": thimble(), "pin-yellow": pin(YELLOW), "pin-lime": pin(LIME), "scissors": scissors(), "cat": cat(), "marker": marker(), "spawn-pad": spawn_pad()}
