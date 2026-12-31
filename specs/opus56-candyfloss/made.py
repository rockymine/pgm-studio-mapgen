"""What Candyfloss builds block by block: the rides, the tents, the stalls and the lights of a fair.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a paint
rule of the spec."""
import math

from spec_helpers import fill, recipe

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
WHITE, SLAB, TOP_SLAB, CLOTH, IRON, GOLD, BULB, LAMP = (155, 0), (44, 7), (44, 15), (35, 0), (42, 0), (41, 0), (89, 0), (169, 0)
ORANGE, MAGENTA, SKY, YELLOW, LIME, PINK, GREY, LIGHT, CYAN, PURPLE, BLUE, BROWN, GREEN, RED, BLACK = ((35, n) for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15))
SPRUCE, DARK, OAK, BIRCH, LOG, FENCE, DARK_FENCE, BIRCH_FENCE, BARS, WALL = (5, 1), (5, 5), (5, 0), (5, 2), (17, 1), (85, 0), (191, 0), (189, 0), (101, 0), (139, 0)
SPRUCE_STAIR, DARK_STAIR, OAK_STAIR, BIRCH_STAIR, WHITE_STAIR, STONE_STAIR = 134, 164, 53, 135, 156, 109
TORCH, LADDER, HAY, STONE = 50, 65, (170, 0), (98, 0)
PURPLE, CYAN, BROWN = (159, 10), (159, 9), (159, 12)                                         # clay, since these three dyes are wools to capture
SUGAR = (MAGENTA, SKY, YELLOW, LIME, PINK, ORANGE, PURPLE, CYAN)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down


def disc(r, reach=None):
    reach = reach or math.ceil(r)
    return [(x, z) for x in range(-reach, reach + 1) for z in range(-reach, reach + 1) if math.hypot(x, z) <= r + .3]


def sector(x, z, count):
    return int((math.atan2(z, x) / math.tau % 1) * count)


def cone(cloth, white, x0, y0, z0, r, tall, count, flare=1.0):
    """A striped round roof: courses that draw in from the reach `r` to a point over `tall`."""
    for y in range(tall + 1):
        far = r * (1 - y / tall) ** flare
        near = r * (1 - min(1, (y + 1) / tall)) ** flare - .75
        for x, z in disc(far):
            if math.hypot(x, z) > near:
                (cloth if sector(x + .01, z + .01, count) % 2 else white)[x0 + x, y0 + y, z0 + z] = CLOTH if sector(x + .01, z + .01, count) % 2 else WHITE


# ---------------------------------------------------------------- the rides

def wheel(r=18):
    """The big wheel: two rims on spokes, twelve gondolas, and a frame of legs either side. The hub hangs r + 6 over the ground."""
    hub = r + 6
    rim, spoke, bulb, leg, base = {}, {}, {}, {}, {}
    cabins = {f"cabin-{n}": {} for n in range(12)}
    steps = 220
    for side in (-3, 2):
        for k in range(steps):
            a = math.tau * k / steps
            for far, into, block in ((r, rim, WHITE), (r - 4, rim, PINK)):
                into[round(far * math.cos(a) - .5), hub + round(far * math.sin(a)), side] = block
        for n in range(12):
            a = math.tau * (n + .5) / 12
            for k in range(2, (r - 1) * 2):
                spoke.setdefault((round(k / 2 * math.cos(a) - .5), hub + round(k / 2 * math.sin(a)), side), IRON)
            bulb[round(r * math.cos(a) - .5), hub + round(r * math.sin(a)), side] = BULB
    for n in range(12):
        a = math.tau * n / 12
        cx, cy = round(r * math.cos(a) - .5), hub + round(r * math.sin(a))
        for z in range(-2, 2):
            rim[cx, cy, z] = GREY                                                           # the axle a gondola hangs from
        colour, cabin = SUGAR[n % 6], cabins[f"cabin-{n}"]
        cabin |= {(cx + x, cy - 4, z): colour for x in (-1, 0, 1) for z in (-2, -1, 0, 1)}
        cabin |= {(cx + x, cy - 3, z): colour for x in (-1, 1) for z in (-2, -1, 0, 1)}
        cabin |= {(cx + x, cy - 1, z): colour if x else WHITE for x in (-1, 0, 1) for z in (-2, -1, 0, 1)}
        cabin |= {(cx + x, cy - 2, z): FENCE for x in (-1, 1) for z in (-2, 1)}
    for x, y in [(x, y) for x in range(-3, 3) for y in range(-3, 4) if math.hypot(x + .5, y) <= 2.6]:
        for z in range(-4, 4):
            rim[x, hub + y, z] = GOLD if z in (-4, 3) and math.hypot(x + .5, y) < 1.6 else MAGENTA if z in (-4, 3) else GREY
    for side in (-5, 4):
        for y in range(0, hub + 1):
            off = round((hub - y) * .42)
            for x in (off - 1, off, -off - 1, -off):
                leg[x, y, side] = WHITE if (y // 3) % 2 else PINK
            if y in (6, 13):
                leg |= {(x, y, side): WHITE for x in range(-off, off)}
        for x in (-11, -10, 9, 10):
            for z in (side - 1, side, side + 1):
                base[x, 0, z] = STONE
    return recipe("object", base=base, spoke=spoke, rim=rim, leg=leg, bulb=bulb, **cabins)


def horse(colour, high=1):
    """A roundabout horse that runs toward +x, on its pole."""
    body = {(x, high + 1, 0): colour for x in (-1, 0, 1)} | {(2, high + 2, 0): colour, (1, high + 2, 0): colour, (-2, high + 1, 0): BROWN, (0, high + 2, 0): (171, 14)}
    legs = {(1, high, 0): (BIRCH_FENCE), (-1, high, 0): (BIRCH_FENCE)}
    return body | legs


def carousel(r=8):
    """The roundabout: a round floor one step up, a drum of mirrors, horses on poles and a striped roof."""
    floor, drum, cloth, white, pole, bulb, horses = {}, {}, {}, {}, {}, {}, {}
    for x, z in disc(r):
        far = math.hypot(x, z)
        floor[x, 0, z] = WHITE if far > r - 1 else BIRCH if sector(x + .01, z + .01, 16) % 2 else OAK
    for x, z in disc(2.4):
        for y in range(1, 8):
            drum[x, y, z] = GOLD if y in (1, 7) else (SKY if y in (3, 4, 5) and abs(x) + abs(z) < 4 else PINK)
    for x, z in disc(r + 1):
        far = math.hypot(x, z)
        if far > r - .2:
            (cloth if sector(x + .01, z + .01, 16) % 2 else white)[x, 7, z] = CLOTH if sector(x + .01, z + .01, 16) % 2 else WHITE
            if far > r + .6 and (x + z) % 2 == 0:
                bulb[x, 6, z] = BULB
    cone(cloth, white, 0, 8, 0, r + 1, 5, 16, .9)
    pole |= {(0, y, 0): GOLD for y in (13, 14)} | {(0, 15, 0): FENCE, (0, 16, 0): FENCE}
    cloth |= {(x, 16, 0): CLOTH for x in (1, 2)}
    for n in range(8):
        a = math.tau * (n + .5) / 8
        px, pz = round(5.4 * math.cos(a)), round(5.4 * math.sin(a))
        for y in range(1, 8):
            pole[px, y, pz] = (101, 0) if y > 4 else FENCE
        along = abs(math.sin(a)) > abs(math.cos(a))
        way = (-1 if math.sin(a) > 0 else 1) if along else (1 if math.cos(a) > 0 else -1)
        colour = (WHITE, BROWN, BLACK, WHITE, LIGHT, BROWN, WHITE, BLACK)[n]
        for (x, y, z), block in horse(colour, 1 + n % 2).items():
            horses[(px + x * way, y, pz) if along else (px, y, pz + x * way)] = block
    lintel = {(x, 7, z): PINK for x, z in disc(r - .4) if math.hypot(x, z) > r - 1.4}
    return recipe("object", floor=floor, drum=drum, lintel=lintel, pole=pole, horses=horses, bulb=bulb, white=white, cloth=cloth)


def cups():
    """Three great cups on a turning plate: cover on the front."""
    plate, cup, tea = {}, {}, {}
    for x, z in disc(8.4):
        far = math.hypot(x, z)
        plate[x, 0, z] = MAGENTA if far > 7.6 else WHITE if sector(x + .01, z + .01, 12) % 2 else (35, 6)
    for n, colour in enumerate((SKY, YELLOW, LIME)):
        a = math.tau * n / 3 + .5
        cx, cz = round(4.6 * math.cos(a)), round(4.6 * math.sin(a))
        for x, z in disc(2.5):
            far = math.hypot(x, z)
            cup[cx + x, 1, cz + z] = WHITE if far > 1.6 else colour
            if far > 1.6:
                for y in (2, 3):
                    if not (y == 3 and n == 1 and x == 0) and not (x == 0 and z == (2 if cz < 0 else -2)):
                        cup[cx + x, y, cz + z] = colour if y == 2 else WHITE
        side = 1 if cx >= 0 else -1
        cup |= {(cx + side * 3, y, cz): colour for y in (2, 3)}
        tea[cx, 2, cz] = GOLD
    return recipe("object", plate=plate, cup=cup, tea=tea)


def slide():
    """The helter-skelter: a striped tower with a stair inside, a lookout under its cap, and a slide that winds down round it."""
    body, cloth, run, stair, cap = {}, {}, {}, {}, {}
    tall = 17
    for y in range(tall):
        r = 4.3 - y * .06
        for x, z in disc(r):
            if math.hypot(x, z) > r - 1.1:
                stripe = (sector(x + .01, z + .01, 8) + y // 2) % 4 < 2
                (cloth if stripe else body)[x, y, z] = CLOTH if stripe else WHITE
    for part in (body, cloth):
        for x in (-1, 0, 1):
            for y in range(3):
                for z in (-4, -3):
                    part.pop((x, y, z), None)
    for x, z in disc(4.4):
        if (x, z) not in ((2, 0), (2, 1), (2, -1)):
            cap[x, tall, z] = SPRUCE
        if math.hypot(x, z) > 3.8:
            cap[x, tall + 1, z] = DARK_FENCE
            if (x + z) % 3 == 0 or abs(x) == abs(z):
                cap |= {(x, tall + 2, z): DARK_FENCE, (x, tall + 3, z): DARK_FENCE}
    stair |= {(2, y, 1): SPRUCE for y in range(tall)} | {(2, y, 0): (LADDER, 2) for y in range(tall + 1)}
    cone(cloth, body, 0, tall + 4, 0, 5, 6, 8, .85)
    body[0, tall + 10, 0] = GOLD
    body[0, tall + 11, 0] = BULB
    turns, last = 2.25, None
    for k in range(260):                                                                    # down from the lookout, two rounds and a bit
        t = k / 259
        a, y = math.tau * (turns * t) + .4, round((tall - 1) * (1 - t))
        for far in (5.1, 6.0, 6.8):
            x, z = round(far * math.cos(a)), round(far * math.sin(a))
            if far < 6.5:
                run.setdefault((x, y, z), YELLOW)
            else:
                run.setdefault((x, y + 1, z), PINK)
                run.setdefault((x, y, z), YELLOW)
    for at in [(x, y, z) for x, y, z in cap if y in (tall + 1, tall + 2, tall + 3) and x >= 3 and 0 <= z <= 3]:
        cap.pop(at)
    for (x, y, z) in list(run):
        if z < -3 and abs(x) < 3 and y < 4:
            run.pop((x, y, z))
    return recipe("object", body=body, cloth=cloth, stair=stair, cap=cap, run=run)


def coaster(path, ground, clear=4):
    """The track of the roller coaster through the points of `path`, closed, on lattice posts wherever `ground` answers a course."""
    tie, rail, post, car = {}, {}, {}, {}
    count = len(path)
    for n, (x, y, z) in enumerate(path):
        ax, _, az = path[n - 1]
        bx, _, bz = path[(n + 1) % count]
        run = math.hypot(bx - ax, bz - az) or 1
        ux, uz = -(bz - az) / run, (bx - ax) / run
        for off in (-1.5, -.75, 0, .75, 1.5):
            at = (round(x + ux * off), round(y), round(z + uz * off))
            if abs(off) == 1.5:
                rail[at] = MAGENTA
            else:
                tie.setdefault(at, DARK if (n // 3) % 2 else SPRUCE)
    for n in range(0, count, max(1, count // 18)):
        x, y, z = path[n]
        ax, _, az = path[n - 1]
        bx, _, bz = path[(n + 1) % count]
        run = math.hypot(bx - ax, bz - az) or 1
        ux, uz = -(bz - az) / run, (bx - ax) / run
        feet = [(round(x + ux * off), round(z + uz * off)) for off in (-2.4, 2.4)]
        tops = [ground(*foot) for foot in feet]
        if all(top is not None for top in tops):
            for (fx, fz), top in zip(feet, tops):
                post |= {(fx, level, fz): WHITE for level in range(top + 1, round(y))}
            for off in (-2.4, -1.6, -.8, 0, .8, 1.6, 2.4):
                post[round(x + ux * off), round(y) - 1, round(z + uz * off)] = WHITE
    first = 6
    for c in range(4):                                                                      # a train of four cars
        k = (first + c * (count // 40 + 2)) % count
        x, y, z = path[k]
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                car[round(x) + dx, round(y) + 1, round(z) + dz] = SUGAR[c]
                if dx and dz or (dx or dz) and c == 0:
                    car[round(x) + dx, round(y) + 2, round(z) + dz] = SUGAR[c]
    return recipe("bridge", tie=tie, rail=rail, post=post, car=car)


# ---------------------------------------------------------------- the tents and houses

def big_top(r=12):
    """The circus tent, a wool room: striped walls and roof over a ring of sawdust, benches round it and a trapeze under two masts."""
    cloth, white, ring, bench, mast, rope, floor, bulb = {}, {}, {}, {}, {}, {}, {}, {}
    for x, z in disc(r):
        far = math.hypot(x, z)
        stripe = sector(x + .01, z + .01, 24) % 2
        if far > r - .75:
            for y in range(6):
                (cloth if stripe else white)[x, y, z] = CLOTH if stripe else WHITE
        floor[x, -1, z] = RED if far > r - 1.2 else (24, 2) if far < 5.4 else (5, 0)
        if 5.4 <= far < 6.4 and not (abs(x) < 3 and z < 0):
            ring[x, 0, z] = GOLD if (x + z) % 4 == 0 else RED
        if far > 7.6 and far < r - .8 and not (abs(x) < 4 and z < 0):
            face = (EAST if x > 0 else WEST) if abs(x) > abs(z) else (SOUTH if z > 0 else NORTH)
            step = 0 if far < 9.4 else 1
            bench[x, step, z] = (SPRUCE_STAIR, face)
            if step:
                bench[x, 0, z] = SPRUCE
    cone(cloth, white, 0, 6, 0, r + 1, 11, 24, .82)
    for x, z in disc(r + 1):
        if math.hypot(x, z) > r + .1:
            (cloth if sector(x + .01, z + .01, 24) % 2 else white)[x, 5, z] = CLOTH if sector(x + .01, z + .01, 24) % 2 else WHITE
    for part in (cloth, white):
        for x in range(-2, 3):
            for y in range(5):
                for z in range(-r - 2, -r + 4):
                    if abs(x) < 2 or y < 4:
                        part.pop((x, y, z), None)
    gate = {(x, y, -r - 1): GOLD for x in (-3, 3) for y in range(6)} | {(x, 6, -r - 1): GOLD for x in range(-3, 4)} | {(x, 7, -r - 1): BULB for x in (-3, -1, 1, 3)} | {(x, 7, -r - 1): GOLD for x in (-2, 0, 2)}
    gate |= {(x, y, z): RED for x in (-3, 3) for y in range(5) for z in (-r, )}
    mast |= {(0, y, 0): (17, 2) for y in range(17, 21)} | {(0, 21, 0): GOLD}
    cloth |= {(x, y, 0): CLOTH for x in (1, 2, 3) for y in (19, 20) if x < 3 or y == 20}
    for x in (-5, 5):
        rope |= {(x, y, 4): FENCE for y in range(0, 9)}
        rope[x, 9, 4] = SPRUCE
    rope |= {(x, 9, 4): BARS for x in range(-4, 5)} | {(x, y, 4): BARS for x in (-1, 1) for y in (7, 8)} | {(x, 6, 4): (126, 9) for x in (-1, 0, 1)}
    for x, z in ((-7, -7), (7, -7), (-7, 7), (7, 7)):
        bulb |= {(x, 6, z): BULB, (x, 7, z): FENCE}
    return recipe("house", floor=floor, white=white, ring=ring, bench=bench, rope=rope, mast=mast, bulb=bulb, cloth=cloth, gate=gate)


def ghost_house():
    """The haunted house, a wool room: a crooked front with a ghost over a mouth of teeth, and a dark hall with coffins behind it."""
    wall, roof, ghost, room, floor, light, trim = {}, {}, {}, {}, {}, {}, {}
    w, d = 9, 8
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            floor[x, -1, z] = PURPLE if abs(x) == w or abs(z) == d else BLACK if (x + z) % 2 else GREY
            if abs(x) == w or abs(z) == d:
                for y in range(7):
                    wall[x, y, z] = LOG if abs(x) == w and abs(z) == d else DARK if y % 3 else (159, 10)
    for z in range(-d - 1, d + 2):                                                         # a roof that sags in the middle
        for k in range(w + 2):
            y = 7 + round((w + 1 - k) * .8 - 1.2 * math.cos(z / d * 1.5))
            for x in (k, -k):
                roof[x, y, z] = (159, 15) if (z + k) % 3 else (159, 10)
                roof[x, y - 1, z] = (159, 15)
        roof[0, 8 + round((w + 1) * .8 - 1.2 * math.cos(z / d * 1.5)), z] = PURPLE
    for x in range(-w + 1, w):
        for z in (-d, d):
            for y in range(7, 7 + round((w + 1 - abs(x)) * .8) - 1):
                wall[x, y, z] = DARK if y % 3 else (159, 10)
    for x in range(-3, 4):                                                                  # the mouth
        for y in range(5):
            if abs(x) + max(0, y - 3) <= 3:
                wall.pop((x, y, -d), None)
    trim |= {(x, y, -d - 1): RED for x in (-4, 4) for y in range(5)} | {(x, 5, -d - 1): RED for x in range(-4, 5)}
    trim |= {(x, 4, -d - 1): (WHITE_STAIR, 4 + (EAST if x % 2 else WEST)) for x in range(-3, 4)}
    for u in range(-6, 7):                                                                  # the ghost that leans over the door
        for y in range(6, 18):
            in_head = math.hypot(u / 5.2, (y - 11.5) / 5.6) <= 1 or (abs(u) <= 5 and 6 <= y <= 9 and not (y == 6 and u % 3 == 0))
            if in_head:
                ghost[u, y, -d - 2] = WHITE
                ghost[u, y, -d - 1] = LIGHT
    for u in (-3, -2, 2, 3):
        for y in (11, 12, 13):
            ghost[u, y, -d - 2] = BLACK
    ghost |= {(-2, 12, -d - 2): LAMP, (2, 12, -d - 2): LAMP} | {(u, 8, -d - 2): BLACK for u in (-1, 0, 1)} | {(u, 9, -d - 2): BLACK for u in (-1, 0, 1)}
    ghost |= {(side * x, y, -d - 2): WHITE for side in (-1, 1) for x, y in ((6, 9), (7, 9), (7, 8), (8, 8), (8, 7), (6, 10))}
    for side in (-1, 1):
        for z in (-3, -2, 3, 4):
            for y in (2, 3, 4):
                wall[side * w, y, z] = (160, 4) if y != 4 or z % 2 else DARK
    for x in (-6, 6):                                                                       # coffins, webs and a lamp in every corner
        room |= {(x, 0, z): SPRUCE for z in (-3, -2, -1)} | {(x, 1, z): (126, 1) for z in (-3, -2)} | {(x, 0, z): SPRUCE for z in (2, 3, 4)} | {(x, 1, z): (126, 1) for z in (3, 4)}
        room |= {(x, 5, 6): (30, 0), (x + (1 if x < 0 else -1), 5, 6): (30, 0), (x, 5, -6): (30, 0)}
        light |= {(x, 5, 0): FENCE, (x, 4, 0): BULB, (x, 6, 0): DARK}
    beam = {(x, 6, z): LOG if False else (17, 5) for x in range(-w + 1, w) for z in (-4, 0, 4)}
    room |= {(x, 0, d - 1): (145, 0) if x == 0 else (47, 0) for x in range(-4, 5)} | {(x, 1, d - 1): (47, 0) for x in (-4, -3, 3, 4)}
    return recipe("house", floor=floor, wall=wall, roof=roof, beam=beam, light=light, room=room, trim=trim, ghost=ghost)


def caravan():
    """The showman's wagon, the team's spawn: a long car on four wheels with a bowed roof, a porch with steps and bunks inside."""
    cloth, white, wheel_, floor, room, glass, trim = {}, {}, {}, {}, {}, {}, {}
    for x in range(-7, 8):
        for z in range(-4, 5):
            floor[x, -1, z] = SPRUCE if abs(x) < 7 and abs(z) < 4 else GOLD
            if abs(x) == 7 or abs(z) == 4:
                for y in range(5):
                    part = trim if y == 4 or (abs(x) == 7 and abs(z) == 4) else cloth if x % 2 else white
                    part[x, y, z] = GOLD if part is trim else CLOTH if x % 2 else WHITE
    for z in range(-5, 6):                                                                  # the bow of the roof
        y = 5 + (0 if abs(z) == 5 else 1 if abs(z) >= 3 else 2)
        for x in range(-8, 9):
            white[x, y, z] = WHITE if abs(x) < 8 else GOLD
            if abs(z) in (4, ):
                white[x, 5, z] = WHITE
            if abs(z) == 2:
                white[x, 6, z] = WHITE
    for part in (cloth, white, trim):
        for x in (-2, -1, 0, 1, 2):
            for y in range(4 if abs(x) < 2 else 3):
                part.pop((x, y, -4), None)
    for x in (-5, -4, 4, 5):
        for z in (-4, 4):
            for y in (2, 3):
                for part in (cloth, white):
                    part.pop((x, y, z), None)
                glass[x, y, z] = (160, 4)
    for cx in (-5, 5):                                                                      # the wheels stand before the wall
        for x, y in [(x, y) for x in range(-2, 3) for y in range(-2, 3)]:
            far = math.hypot(x, y)
            if far <= 2.3 and y > -2:
                for side in (-5, 5):
                    if y < 1:
                        wheel_[cx + x, y + 1, side] = DARK if far > 1.5 else GOLD if far < .5 else BIRCH
    room |= {(-6, 0, z): (35, 14) for z in (0, 1, 2)} | {(-6, 0, 3): WHITE, (6, 0, 3): WHITE} | {(6, 0, z): (35, 11) for z in (0, 1, 2)}
    room |= {(x, 0, 3): (DARK_STAIR, 4 + SOUTH) for x in (-3, -2, 2, 3)} | {(-3, 1, 3): (TORCH, 5), (3, 1, 3): (TORCH, 5)} | {(x, 0, 3): (54, 2) for x in (-1, 1)} | {(0, y, 3): (47, 0) for y in (0, 1)}
    lamps = {(x, 5, 0): BULB for x in (-4, 4)} | {(x, 5, z): WHITE for x in (-4, 4) for z in (-1, 1)}
    chimney = {(5, y, 2): (139, 0) for y in (7, 8, 9)}
    built = recipe("house", floor=floor, white=white, cloth=cloth, trim=trim, glass=glass, wheel=wheel_, room=room, lamps=lamps, chimney=chimney)
    goods = [{"slot": n, "item": material, "count": 64} for n, material in enumerate(("planks", "planks", "cobblestone", "cobblestone", "fence", "stone_button", "stone_pressure_plate", "ladder", "glass"))]
    next(part for part in built["parts"] if part["name"] == "room")["contents"] = [{"at": [x, 0, 3], "items": goods} for x in (-1, 1)]
    return built


def stall(first, second, sign):
    """A booth: a counter on three sides, a striped awning that slopes to the front, shelves behind, and its ware on the roof."""
    wood, awning, ware, shelf = {}, {}, {}, {}
    for x in range(-4, 5):
        for z in range(-2, 4):
            wood[x, 0, z] = SPRUCE if z == -2 or abs(x) == 4 or z == 3 else OAK
        wood[x, 1, -2] = DARK if abs(x) < 4 else LOG
        for y in range(1, 5):
            wood[x, y, 3] = first if x % 2 else WHITE
        for z, y in ((-4, 4), (-3, 4), (-2, 5), (-1, 5), (0, 5), (1, 6), (2, 6), (3, 6)):
            awning[x, y, z] = first if x % 2 else second
        awning[x, 3, -4] = SLAB if False else (first if x % 2 else second)
        for z, y in ((-2, 4), (1, 5)):
            awning[x, y, z] = first if x % 2 else second
        wood[x, 5, 3] = first if x % 2 else WHITE
    for x in (-4, 4):
        for z in (-2, 3):
            for y in range(1, 5):
                wood[x, y, z] = LOG
        wood |= {(x, 1, z): SPRUCE for z in range(-1, 3)}
        for y in range(1, 3):
            wood.pop((x, y, 1) if x > 0 else None, None)
    wood.pop((4, 1, 1), None)
    if sign == "floss":                                                                     # a cloud of sugar on a stick
        for y in range(7, 11):
            ware[0, y, 0] = BIRCH
        for x in range(-4, 5):
            for y in range(10, 18):
                for z in range(-4, 5):
                    if math.dist((x, y * 1.05, z), (0, 14.3, 0)) <= 3.5 + .5 * math.sin(x * 2 + y) * math.cos(z * 2):
                        ware[x, y, z] = PINK if (x + y * 2 + z) % 5 else WHITE
        shelf |= {(x, 2, 2): PINK for x in (-2, 0, 2)} | {(x, 1, 2): BIRCH for x in range(-3, 4)}
    if sign == "ducks":                                                                     # a duck a player's height
        ware |= {(x, y, z): YELLOW for x in range(-3, 3) for y in (7, 8, 9) for z in (-1, 0, 1, 2) if not (y == 9 and x in (-3, 2))} | {(x, y, z): YELLOW for x in (-3, -2, -1) for y in (10, 11, 12) for z in (0, 1)}
        ware |= {(-4, 10, 0): ORANGE, (-4, 10, 1): ORANGE, (-3, 11, 0): BLACK, (-3, 11, 1): BLACK, (3, 9, 0): YELLOW, (3, 9, 1): YELLOW}
        shelf |= {(x, 1, z): (95, 3) for x in range(-2, 3) for z in (0, 1)} | {(-1, 2, 0): YELLOW, (1, 2, 1): YELLOW}
    if sign == "target":
        for x in range(-4, 5):
            for y in range(7, 16):
                far = math.hypot(x, y - 11)
                if far <= 4.2:
                    ware[x, y, 1] = GOLD if far < 1 else RED if far < 2 else WHITE if far < 3.1 else BLUE
        shelf |= {(x, 1, 2): BIRCH for x in range(-3, 4)} | {(x, 2, 2): (WHITE, RED)[x % 2] for x in range(-3, 4)}
    return recipe("object", wood=wood, awning=awning, shelf=shelf, ware=ware)


def prizes():
    """The board over a wool monument: a frame with bulbs, and a plinth under the place of the prize."""
    frame = {(x, y, 1): DARK for x in (-1, 0, 1) for y in range(5)} | {(x, y, 0): GOLD for x in (-2, 2) for y in range(4)} | {(x, y, 1): GOLD for x in (-2, 2) for y in range(5)}
    frame |= {(x, 4, 0): GOLD for x in (-2, -1, 1, 2)} | {(0, 4, 0): BULB} | {(x, 5, 1): (BULB if x % 2 else GOLD) for x in range(-2, 3)}
    return recipe("object", frame=frame)


# ---------------------------------------------------------------- the small things

def lights(long=16):
    """A garland between two striped poles."""
    pole, wire, bulb = {}, {}, {}
    for x in (0, long):
        pole |= {(x, y, 0): (WHITE if y % 2 else RED) for y in range(8)} | {(x, 8, 0): GOLD}
    for x in range(1, long):
        y = 7 - round(2.4 * math.sin(math.pi * x / long))
        wire[x, y, 0] = BARS
        if x % 3 == 0:
            bulb[x, y - 1, 0] = BULB
        low = 7 - round(2.4 * math.sin(math.pi * (x - 1) / long))
        if low != y:
            wire[x, max(low, y), 0] = BARS
            wire[x - 1 if low > y else x, max(low, y), 0] = BARS
            wire[x, min(low, y), 0] = BARS
    return recipe("object", pole=pole, wire=wire, bulb=bulb)


def bench():
    return recipe("object", seat={(x, 0, 0): (BIRCH_STAIR, SOUTH) for x in range(-1, 2)} | {(-2, 0, 0): (SPRUCE_STAIR, EAST), (2, 0, 0): (SPRUCE_STAIR, WEST)})


def balloons():
    """A cart with a bunch of balloons."""
    cart = {(x, 0, z): RED for x in (-1, 0, 1) for z in (0, 1)} | {(x, 1, z): (126, 2) for x in (-1, 1) for z in (0, 1)} | {(2, 0, 0): FENCE}
    string, ball = {(0, y, 0): FENCE for y in range(1, 6)}, {}
    for n, (x, y, z) in enumerate(((0, 8, 0), (-3, 7, 1), (3, 7, 0), (0, 7, 3), (-1, 10, 2), (2, 10, 1), (0, 7, -3))):
        ball |= {(x + a, y + b, z + c): SUGAR[n] for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if abs(a) + abs(b) + abs(c) < 3}
    string[0, 6, 0] = FENCE
    return recipe("object", cart=cart, string=string, ball=ball)


def tree():
    """A sugar tree: a birch stem and a round head of floss."""
    head = {}
    for x in range(-5, 6):
        for y in range(4, 14):
            for z in range(-5, 6):
                if math.dist((x, y * 1.1, z), (0, 9.6, 0)) <= 4 + .55 * math.sin(x * 1.7 + 1) + .5 * math.cos(z * 1.9 + y):
                    head[x, y, z] = PINK if (x * 3 + y + z * 2) % 7 > 1 else MAGENTA if y < 8 else WHITE
    return recipe("object", stem={(0, y, 0): (17, 2) for y in range(9)}, head=head)


def lolly():
    """The marker: a balloon in the colour of the goal, with its string."""
    cloth = {(x, y, z): CLOTH for x in range(-2, 3) for y in range(3, 9) for z in range(-2, 3) if math.dist((x, y * .9, z), (0, 5, 0)) <= 2.5}
    shine = {(-1, 7, -2): WHITE, (-2, 6, -1): WHITE}
    return recipe("object", string={(0, y, 0): FENCE for y in range(0, 2)}, knot={(0, 2, 0): CLOTH}, cloth={at: b for at, b in cloth.items() if at not in shine}, shine={at: b for at, b in shine.items() if at in cloth})


def spawn_pad():
    """A star of cloth round a light, in the team's colour."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if (x or z) and x * z == 0}, corner={(x, 0, z): GOLD for x in (-1, 1) for z in (-1, 1)}, light={(0, 0, 0): BULB})


def balloon():
    """Where the watchers stand: the wide basket of a hot-air balloon, its striped envelope over it on ropes."""
    floor, side, rope, skin, band = {}, {}, {}, {}, {}
    for x, z in disc(9):
        far = math.hypot(x, z)
        floor[x, 0, z] = SPRUCE if far > 7.9 else BIRCH if (x + z) % 2 else OAK
        if far > 7.9:
            floor[x, -1, z] = HAY
            if x > -5:
                side[x, 1, z] = HAY
            else:
                side[x, 1, z] = (126, 1)
        elif far > 5:
            floor[x, -1, z] = SPRUCE
    for x, z in disc(5):
        floor[x, -2, z] = HAY if math.hypot(x, z) > 3.8 else SPRUCE
    for x, z in ((8, 3), (8, -3), (3, 8), (3, -8), (-4, 7), (-4, -7)):
        for y in range(2, 13):
            reach = 1 + (y - 2) * .02
            rope[round(x * reach), y, round(z * reach)] = FENCE
    for y in range(13, 38):
        t = (y - 13) / 24
        r = 9.2 + 6.2 * math.sin(math.pi * min(1, t * 1.15) * .62) if t < .62 else 15 * math.sqrt(max(0, 1 - ((t - .56) / .45) ** 2))
        for x, z in disc(r):
            if math.hypot(x, z) > r - 1.25 or t > .9 and math.hypot(x, z) > r - 4:
                colour = SUGAR[sector(x + .01, z + .01, 12) % 6]
                (band if y in (13, 26) else skin)[x, y, z] = GOLD if y == 13 else WHITE if y == 26 or sector(x + .01, z + .01, 24) % 2 else colour
    pad = {(x, 0, z): PINK if (x + z) % 2 else WHITE for x in (-1, 0, 1) for z in (-1, 0, 1)}
    thing = {(5, 1, 0): (145, 0)} if False else {(4, 1, 4): PINK, (4, 2, 4): PINK, (4, 1, 3): WHITE, (4, 1, -4): YELLOW, (3, 1, -4): SKY}
    built = recipe("object", floor=floor, side=side, rope=rope, skin=skin, band=band, pad=pad, thing=thing)
    heads = [(-6, 2, -3), (-6, 2, 3)]
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]})
    return built


ALL = {"wheel": wheel(), "carousel": carousel(), "cups": cups(), "slide": slide(), "big-top": big_top(), "ghost-house": ghost_house(), "caravan": caravan(), "floss": stall(PINK, WHITE, "floss"), "ducks": stall(SKY, YELLOW, "ducks"),
       "target": stall(BLUE, WHITE, "target"), "prizes": prizes(), "lights": lights(), "lights-short": lights(12), "bench": bench(), "balloons": balloons(), "sugar-tree": tree(), "lolly": lolly(), "spawn-pad": spawn_pad(), "balloon": balloon()}
