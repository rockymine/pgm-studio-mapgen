"""What Clutch builds block by block: the living and the dead giants of a valley, the nests, the huts of hide and the plants of their time.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a paint
rule of the spec."""
import math

from spec_helpers import recipe

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
CLOTH, BONE, CHALK, AGED, BLACK, WHITE = (35, 0), (155, 0), (159, 0), (24, 2), (35, 15), (35, 0)
MOSS, LEAF, TEAL, SAND, UMBER, RUST, SLATE = (159, 13), (159, 5), (159, 9), (159, 4), (159, 12), (159, 1), (159, 7)
OAK_LOG, SPRUCE_LOG, JUNGLE_LOG, DARK, SPRUCE, HAY = (17, 0), (17, 1), (17, 3), (5, 5), (5, 1), (170, 0)
FENCE, SPRUCE_FENCE, DARK_FENCE, BULB, FIRE_STONE, WEB = (85, 0), (188, 0), (191, 0), (89, 0), (87, 0), (30, 0)
NEAR = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


# ---------------------------------------------------------------- bodies

def ball(at, r, squash=(1, 1, 1)):
    x0, y0, z0 = at
    reach = math.ceil(r * max(squash)) + 1
    return {(x, y, z) for x in range(round(x0) - reach, round(x0) + reach + 1) for y in range(round(y0) - reach, round(y0) + reach + 1) for z in range(round(z0) - reach, round(z0) + reach + 1)
            if ((x - x0) / squash[0]) ** 2 + ((y - y0) / squash[1]) ** 2 + ((z - z0) / squash[2]) ** 2 <= r * r}


def limb(*joints, squash=(1, 1, 1), step=.5):
    """A round limb through `joints`, each (x, y, z, radius), bent smoothly through them all."""
    solid = set()
    points = [joints[0], *joints, joints[-1]]
    for a, b, c, d in zip(points, points[1:], points[2:], points[3:]):
        count = max(1, round(math.dist(b[:3], c[:3]) / step))
        for k in range(count + 1):
            t = k / count
            x, y, z, r = (.5 * (2 * q + (r_ - p) * t + (2 * p - 5 * q + 4 * r_ - s) * t * t + (3 * q - p - 3 * r_ + s) * t ** 3) for p, q, r_, s in zip(a, b, c, d))
            solid |= ball((x, y, z), max(.55, r), squash)
    return solid


def skin(solid):
    """The blocks of a body that touch the air, since nobody sees the rest."""
    return {(x, y, z) for x, y, z in solid if any((x + a, y + b, z + c) not in solid for a, b, c in NEAR)}


def ground_up(blocks):
    return {at: block for at, block in blocks.items() if at[1] >= 0}


def longneck():
    """The longneck: it stands along x with its head at +x, belly nine blocks over the ground, a blanket with a basket on its back."""
    trunk = limb((-13, 15, 0, 5), (-6, 16, 0, 7), (3, 16.5, 0, 7.4), (11, 17, 0, 5.4))
    neck = limb((9, 18, 0, 5), (15, 22, 0, 3.8), (20, 28, -1, 3), (23, 35, -3, 2.5), (26, 41, -6, 2.2), (28.5, 43, -9, 2))
    head = limb((28.5, 43.4, -9, 2.4), (30.5, 43, -12, 2.3), (32, 42.2, -15, 1.7))
    tail = limb((-12, 15.5, 0, 5), (-20, 13, 1, 3.6), (-28, 9.5, 3, 2.4), (-36, 7, 6, 1.6), (-43, 7, 10, .9), (-48, 8, 13, .6))
    legs = set()
    for x, z, lean in ((-9, 4.5, -1), (-8, -4.5, 1), (8, 4.5, 1), (9, -4.5, -1)):
        legs |= limb((x, 13, z, 3.6), (x + lean, 6, z * 1.1, 2.6), (x + lean, 0, z * 1.1, 2.5))
    whole = trunk | neck | head | tail | legs
    back, side, belly, stripe, eye, nail = {}, {}, {}, {}, {}, {}
    for x, y, z in skin(whole):
        if y < 0:
            continue
        line = 16.5 if -14 < x < 12 else None
        under = (x, y - 1, z) not in whole and y > 2
        if (x, y, z) in legs and y < 9:
            side[x, y, z] = TEAL if y > 1 else SLATE
        elif under or (line and y < 12.5):
            belly[x, y, z] = SAND
        elif (x, y + 1, z) not in whole and abs(z - (z if abs(x) > 14 else 0)) < 3.2:
            back[x, y, z] = MOSS
        elif math.sin(x * .75 + z * .12) > .72 and y > 9:
            stripe[x, y, z] = MOSS
        else:
            side[x, y, z] = TEAL
    for at in ((28, 44, -12), (32, 44, -11), (33, 44, -12), (28, 44, -11)):
        if at in whole:
            eye[at] = BLACK
    nail |= {(round(x), 0, round(z * 1.1) + dz): BONE for x, z in ((12, 4.5), (11, -4.5), (-7, 4.5), (-5, -4.5)) for dz in (-1, 1)}
    cloth, basket = {}, {}
    top = {}
    for x, y, z in whole:
        if -4 <= x <= 6 and abs(z) <= 7:
            top[x, z] = max(top.get((x, z), 0), y)
    for (x, z), y in top.items():
        if y >= 16:
            cloth[x, y, z] = CLOTH if x not in (-4, 6) else SAND
    crown = top[1, 0]
    for x in range(-2, 5):
        for z in range(-2, 3):
            basket[x, crown + 1, z] = DARK
            if abs(x - 1) == 3 or abs(z) == 2:
                basket[x, crown + 2, z] = SPRUCE_FENCE
    for x in (-2, 4):
        for z in (-2, 2):
            basket |= {(x, y, z): SPRUCE_FENCE for y in range(crown + 2, crown + 6)}
    for x in range(-3, 6):
        for z in range(-3, 4):
            cloth[x, crown + 6 + (1 if abs(x - 1) < 3 and abs(z) < 2 else 0), z] = CLOTH if (x + 3) % 4 < 2 else HAY
    for x in (-2, 4):
        basket |= {(x, crown + 1, z): DARK for z in (-2, 2)}
    return recipe("object", side=side, stripe=stripe, back=back, belly=belly, nail=nail, eye=eye, basket=basket, cloth=cloth)


def threehorn():
    """A threehorn, nose toward -z, a player and a half high at the back."""
    body = limb((0, 4, 6, 1.6), (0, 4.6, 3, 2.9), (0, 4.6, -1, 3), (0, 4.6, -4, 2.4)) | limb((0, 4, 6, 1.4), (0, 2.6, 9, 1), (0, 1.8, 12, .6))
    legs = set().union(*(limb((x, 3, z, 1.3), (x, 0, z, 1.1)) for x in (-2, 2) for z in (-3, 4)))
    head = limb((0, 4.4, -6, 1.9), (0, 3.6, -8.5, 1.5), (0, 3, -10, .9))
    frill = {(x, y, z) for x in range(-5, 6) for y in range(3, 11) for z in (-6, -5) if math.hypot(x, (y - 5.4) * 1.05) <= 4.4 and z == (-5 if y > 6 else -6)}
    whole = body | legs | head
    hide = {at: UMBER if at[1] > 5 else RUST if at[1] > 1 else SLATE for at in skin(whole) if at[1] >= 0}
    plate = {(x, y, z): CLOTH if 3.1 <= math.hypot(x, y - 5.4) <= 4 else SAND for x, y, z in frill}
    horn = {(side * 2, 6, -8): BONE for side in (-1, 1)} | {(side * 2, 7, -9): BONE for side in (-1, 1)} | {(side * 2, 7, -10): BONE for side in (-1, 1)} | {(side * 2, 6, -9): BONE for side in (-1, 1)} | {(0, 5, -10): BONE, (0, 6, -10): BONE}
    eye = {(side * 2, 5, -8): BLACK for side in (-1, 1)}
    spots = {at: SAND for at, block in hide.items() if block == UMBER and (at[0] * 3 + at[2] * 2) % 7 == 0}
    return recipe("object", hide=hide, spots=spots, cloth=plate, horn=horn, eye=eye)


def runner():
    """A small hunter on two legs, nose toward -z."""
    whole = limb((0, 4, 1, 1), (0, 4, -1, 1.15), (0, 5.4, -3, .8)) | limb((0, 4, 1, .9), (0, 4.4, 4, .6), (0, 5, 7, .5)) | {(0, 6, -4), (0, 6, -5), (0, 7, -4), (0, 6, -3)}
    hide = {at: LEAF if at[1] > 3 else SAND for at in whole} | {(side, y, z): LEAF if y > 1 else SLATE for side in (-1, 1) for y, z in ((3, 0), (2, 0 if side > 0 else 1), (1, 1), (0, 0 if side > 0 else 1), (0, -1 if side > 0 else 0))}
    stripe = {at: MOSS for at in whole if at[2] % 3 == 1 and at[1] >= 4}
    return recipe("object", hide=hide, stripe=stripe, eye={(0, 6, -4): BLACK}, crest={(0, 7, -4): MOSS}, mouth={(0, 6, -5): RUST}, arm={(side, 3, -2): SAND for side in (-1, 1)})


def ribs(long=38):
    """The bones a giant left: a spine on arches of ribs a player walks through, the tail behind and the neck bent to the ground."""
    bone, aged = {}, {}
    half = long // 2
    for z in range(-half, half + 1):
        t = z / half
        y = 11 - 3.2 * t * t
        for x in (-1, 0, 1):
            bone[x, round(y), z] = BONE
        if z % 2 == 0:
            aged |= {(0, round(y) + 1, z): AGED, (0, round(y) + 2, z): AGED}
        if z % 4 == 0:
            wide = 5.8 * math.sqrt(max(.2, 1 - (t * .75) ** 2))
            for side in (-1, 1):
                for k in range(41):
                    a = math.pi * .98 * k / 40 * .62
                    x = side * wide * math.sin(a) / math.sin(math.pi * .5)
                    high = y * (1 - (k / 40) ** 1.7)
                    at = (round(x), round(high), z)
                    (bone if high > 2 else aged)[at] = BONE if high > 2 else AGED
                    bone.setdefault((round(x), round(high), z + 1), BONE) if 4 < high < y - 1 and k % 2 else None
    tail = limb((0, 7.8, half, 1), (0, 5, half + 4, .9), (0, 1.4, half + 8, .7), (1, 0, half + 12, .55))
    neck = limb((0, 7.8, -half, 1), (0, 4.6, -half - 3, .9), (0, 1, -half - 6, .8))
    return recipe("object", tail={at: BONE for at in tail | neck if at[1] >= 0}, aged=aged, bone=bone)


# ---------------------------------------------------------------- the rooms

def skull():
    """The skull of a great hunter, a wool room: its mouth is the way in, teeth above and below, light falls through the eyes."""
    def shape(grow):
        solid = set()
        for x in range(-10, 11):
            for y in range(0, 18):
                for z in range(-11, 11):
                    t = (z + 10) / 12                                                       # 0 at the tip of the snout, 1 at the brow
                    brain = (x / (8.7 + grow)) ** 2 + ((y - 7.2) / (8.4 + grow)) ** 2 + ((z - 3.4) / (6.2 + grow)) ** 2
                    wide, roof = 4.6 + 2.6 * max(0, t) ** .7 + grow, 7.8 + 4.4 * max(0, t) ** .8 + grow
                    snout = (abs(x) / wide) ** 2.4 + (max(0, y - 3) / (roof - 3)) ** 2.2 if -9.6 - grow <= z <= 3 else 9
                    if brain <= 1 or snout <= 1:
                        solid.add((x, y, z))
        return solid
    outer, inner = shape(0), shape(-1.3)
    wall, aged, tooth, cloth, room, lamp, dark = {}, {}, {}, {}, {}, {}, {}
    for x, y, z in outer - inner:
        course = (y + (x * x + z) // 9) % 6 == 0
        (aged if course else wall)[x, y, z] = AGED if course else BONE
    parts = (wall, aged)

    def cut(test):
        for part in parts:
            for at in [at for at in part if test(*at)]:
                part.pop(at)
    cut(lambda x, y, z: z < -7 and abs(x) <= 3 and y <= 4)                                  # the mouth
    cut(lambda x, y, z: abs(x) > 4 and math.hypot(y - 9.6, (z - .4) * .95) <= 2.6)           # the eyes
    for x, y, z in outer:                                                                   # the depth of the sockets
        if abs(x) > 3 and math.hypot(y - 9.6, (z - .4) * .95) <= 2.6 and (x + (1 if x > 0 else -1), y, z) in outer and (x + (2 if x > 0 else -2), y, z) not in outer:
            dark[x, y, z] = BLACK
    cut(lambda x, y, z: z < -6 and abs(x) == 2 and y >= 6)                                   # the nostrils
    edge = {}
    for x, y, z in outer:
        edge[y, z] = max(edge.get((y, z), 0), abs(x))
    for side in (-1, 1):                                                                    # the brow, the gape of the jaw with its teeth, the cheek
        for y, z in ((8, -3), (9, -3), (10, -3), (11, -2), (12, -1), (13, 0), (13, 1), (12, 2)):
            aged[side * (edge.get((y, z), 6) + 1), y, z] = AGED
        for z in range(-9, 3):
            for y in (2, 3, 4):
                x = edge.get((y, z), 5)
                for part in parts:
                    part.pop((side * x, y, z), None)
                dark[side * x, y, z] = BLACK
            x = edge.get((4, z), 5)
            if z % 2:
                tooth |= {(side * (x + 1), y, z): BONE for y in ((4, 3, 2) if z in (-7, -5) else (4, 3))}
            else:
                tooth[side * (x + 1), 2, z] = AGED
            aged |= {(side * (x + 1), 5, z): AGED, (side * (x + 1), 1, z): AGED}
        aged |= {(side * (edge.get((y, 4), 8) + 1), y, z): AGED for y in range(1, 6) for z in (3, 4)}
        tooth |= {(side * 4, y, -10): BONE for y in range(0, 5)} | {(side * x, 4, -10): BONE for x in (2, )}
    aged |= {(x, 5, -10): AGED for x in range(-4, 5)}
    tops = {}
    for x, y, z in outer:
        tops[x, z] = max(tops.get((x, z), 0), y)
    for (x, z), y in tops.items():                                                          # war paint down the snout and over the brow
        if (abs(x) in (3, 4) and z < 7 or abs(x) <= 6 and z in (5, 6)) and y > 6 and any((x, y, z) in part for part in parts):
            for part in parts:
                part.pop((x, y, z), None)
            cloth[x, y, z] = CLOTH
    room |= {(side * 5, 0, z): HAY for side in (-1, 1) for z in (5, 6)} | {(side * 4, 0, 7): HAY for side in (-1, 1)} | {(side * 5, 1, 5): BONE for side in (-1, 1)}
    lamp |= {(side * 6, y, 3): SPRUCE_FENCE for side in (-1, 1) for y in (0, 1)} | {(side * 6, 2, 3): BULB for side in (-1, 1)} | {(0, y, 3): SPRUCE_FENCE for y in (13, 14)} | {(0, 12, 3): BULB}
    return recipe("house", wall=wall, aged=aged, dark=dark, tooth=tooth, room=room, lamp=lamp, cloth=cloth)


def shell(tall=15):
    """The hatched egg, a wool room: a giant shell in a nest of trunks, broken open at the top and cracked down to a door."""
    wall, spot, nest, room, lamp, shard = {}, {}, {}, {}, {}, {}
    r = 7.6

    def girth(y):
        t = (y + 2) / (tall + 5)
        return r * math.sin(math.pi * min(1, t) ** .8) ** .62
    for x in range(-9, 10):
        for z in range(-9, 10):
            a = math.atan2(z, x)
            edge = 10 + 4.4 * abs((a / math.tau * 7 + .3) % 1 * 2 - 1) + 1.2 * math.sin(a * 2)
            far = math.hypot(x, z)
            for y in range(tall):
                if y <= edge and girth(y) - 1.05 < far <= girth(y) + .1:
                    mouth = z < -3 and abs(x) <= 2.6 - max(0, y - 3) * .5
                    if mouth and y < 9:
                        continue
                    speck = math.sin(x * .95 + y * .7) + math.sin(z * .9 - y * .8) + math.sin((x + z) * .55 + 1)
                    (spot if speck > 1.35 else wall)[x, y, z] = CLOTH if speck > 1.35 else BONE
    for k in range(120):                                                                    # the nest: trunks laid round
        a = math.tau * k / 120
        for far, y, block in ((8.6, 0, SPRUCE_LOG), (9.1, 1, OAK_LOG), (8.4, 2, HAY)):
            x, z = round(far * math.cos(a)), round(far * math.sin(a))
            if not (z < -4 and abs(x) <= 3):
                axis = 4 if abs(math.sin(a)) > abs(math.cos(a)) else 8
                if (x, y, z) not in wall and (x, y, z) not in spot and max(abs(x), abs(z)) <= 9:
                    nest[x, y, z] = block if block == HAY else (17, block[1] + axis)
    for x, z in ((-4, 4), (4, 4), (0, 6)):                                                  # eggs that have not hatched
        for y in range(3):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if abs(dx) + abs(dz) < (2 if y < 2 else 1) + (y == 0 and 0):
                        room[x + dx, y, z + dz] = AGED if (dx + y) % 2 else CHALK
    room |= {(x, 0, z): HAY for x, z in ((-5, 2), (5, 2), (-2, 6), (2, 6))}
    shard |= {(x, 0, z): BONE for x, z in ((-5, -8), (5, -8), (-6, -7))} | {(6, 0, -7): BONE, (6, 1, -7): CHALK}
    lamp |= {(side * 5, y, -1): SPRUCE_FENCE for side in (-1, 1) for y in (0, 1)} | {(side * 5, 2, -1): BULB for side in (-1, 1)}
    return recipe("house", nest=nest, wall=wall, room=room, shard=shard, lamp=lamp, cloth=spot)


def hut():
    """The watchers' hut, the team's spawn: hides over the ribs of a giant, a gate of two tusks, a smoke hole and beds of straw inside."""
    rib, cloth, hide, room, gate, lamp = {}, {}, {}, {}, {}, {}
    w, h, d = 7, 8, 6
    for z in range(-d, d + 1):
        bulge = math.sqrt(max(.1, 1 - (z / (d + 2.4)) ** 2))
        wide, high = w * bulge, h * bulge
        spine = z % 3 == 0
        for x in range(-w - 1, w + 2):
            for y in range(h + 2):
                far = math.hypot(x / (wide + .3), y / (high + .3))
                if far <= 1 and (math.hypot((abs(x) + 1) / (wide + .3), y / (high + .3)) > 1 or math.hypot(x / (wide + .3), (y + 1) / (high + .3)) > 1):
                    if spine:
                        rib[x, y, z] = BONE
                    else:
                        (cloth if y in (3, 4) else hide)[x, y, z] = CLOTH if y in (3, 4) else UMBER if y < 3 or (x + z) % 5 == 0 else RUST if y < 6 else UMBER
                elif far <= 1 and z == d:
                    hide[x, y, z] = UMBER if (x // 2) % 2 else RUST
                elif far <= 1 and z == -d and (abs(x) > 2 or y > 4):
                    hide[x, y, z] = RUST if (x // 2) % 2 else UMBER
    for part in (hide, cloth, rib):
        for x in (-2, -1, 0, 1, 2):
            for y in range(5):
                part.pop((x, y, -d), None)
    for side in (-1, 1):                                                                    # the tusks
        for x, y in ((4, 0), (4, 1), (5, 1), (5, 2), (5, 3), (5, 4), (4, 5), (4, 6), (3, 6), (3, 7), (2, 7), (2, 8)):
            gate[side * x, y, -d - 1] = BONE
        room |= {(side * 5, 0, z): HAY for z in (-2, -1, 1, 2)} | {(side * 5, 1, z): (171, 12) for z in (-2, 1)}
        lamp |= {(side * 3, y, 4): SPRUCE_FENCE for y in (0, 1)} | {(side * 3, 2, 4): BULB}
    gate |= {(x, 5, -d - 1): SPRUCE_LOG for x in range(-3, 4)}
    room |= {(x, 0, 4): (54, 2) for x in (-1, 1)} | {(0, 0, 4): OAK_LOG, (0, 1, 4): BONE}
    built = recipe("house", hide=hide, rib=rib, gate=gate, room=room, lamp=lamp, cloth=cloth)
    goods = [{"slot": n, "item": material, "count": 64} for n, material in enumerate(("planks", "planks", "cobblestone", "cobblestone", "fence", "stone_button", "stone_pressure_plate", "ladder", "glass"))]
    next(part for part in built["parts"] if part["name"] == "room")["contents"] = [{"at": [x, 0, 4], "items": goods} for x in (-1, 1)]
    return built


def nest():
    """The clutch, a wool monument: a ring of straw and branches with two eggs in it, and a gap where the third belongs."""
    ring, egg, stem = {}, {}, {}
    for x in range(-4, 5):
        for z in range(-3, 5):
            far = math.hypot(x, z - .5)
            if 2.7 < far <= 4.1 and not (z < -1 and abs(x) <= 1):
                ring[x, 0, z] = HAY if (x + z) % 3 else SPRUCE_LOG
                if far > 3.2 and z > -1:
                    ring[x, 1, z] = SPRUCE_LOG if (x * 2 + z) % 3 else HAY
    for cx in (-2, 2):
        egg |= {(cx + x, y, 2 + z): (AGED if (x + y + z) % 3 else CHALK) for x in (-1, 0, 1) for y in (0, 1, 2) for z in (-1, 0, 1) if abs(x) + abs(z) < 2 + (0 if y == 2 else 0) and not (y == 2 and (x or z))}
    stem |= {(x, 0, z): HAY for x in (-1, 0, 1) for z in (-1, 1) if (x, 0, z) not in egg}
    return recipe("object", ring=ring, stem=stem, egg=egg)


# ---------------------------------------------------------------- plants and small things

def leaf(data, base=18):
    return (base, data + 4)


def fern_tree(tall=9, seed=0):
    """A tree fern: a rough stem and an umbrella of drooping fronds."""
    stem = {(0, y, 0): JUNGLE_LOG for y in range(tall)}
    frond = {(0, tall, 0): leaf(3), (0, tall + 1, 0): leaf(3)}
    for n in range(8):
        a = math.tau * n / 8 + seed * .4
        for k in range(1, 6):
            y = tall + round(1.2 * math.sin(k / 5 * math.pi) - (k > 3) * (k - 3) * .8 + .2)
            x, z = round(k * math.cos(a)), round(k * math.sin(a))
            frond[x, y, z] = leaf(3)
            if k in (2, 3):
                frond.setdefault((round(k * math.cos(a) - .7 * math.sin(a)), y, round(k * math.sin(a) + .7 * math.cos(a))), leaf(3))
    return recipe("tree", stem=stem, frond=frond)


def horsetail(tall=13):
    """A giant horsetail: a jointed green stem with whorls that grow shorter toward the tip."""
    stem = {(0, y, 0): JUNGLE_LOG if y % 3 else (17, 3) for y in range(tall)}
    whorl = {(0, tall, 0): leaf(0), (0, tall + 1, 0): leaf(0)}
    for y in range(3, tall, 3):
        reach = 1 + round(2 * (1 - y / tall) + .3)
        for k in range(1, reach + 1):
            for x, z in ((k, 0), (-k, 0), (0, k), (0, -k)) + (((1, 1), (-1, 1), (1, -1), (-1, -1)) if k == 1 else ()):
                whorl[x, y + (k > 1), z] = leaf(0)
                if k == 2:
                    whorl[x, y, z] = leaf(0)
    return recipe("tree", stem=stem, whorl=whorl)


def bush(tall=3, seed=0):
    """A round bush on a short stem, wider than it is high."""
    crown = {(x, y, z): leaf(0) for x in range(-2, 3) for y in range(tall) for z in range(-2, 3) if (x / 2.3) ** 2 + ((y - .4) / (tall - .6)) ** 2 + ((z + seed * .3) / (2.3 - seed * .5)) ** 2 <= 1 and (x or z or y > 1)}
    return recipe("tree", stem={(0, y, 0): JUNGLE_LOG for y in (0, 1)[:tall - 1]}, whorl=crown)


def scale_tree(tall=20, seed=0):
    """A tall conifer of the age: a bare trunk with a wide crown in two storeys."""
    trunk = {(x, y, z): SPRUCE_LOG for y in range(tall - 1) for x in ((0, 1) if y < tall - 6 else (0,)) for z in ((0, 1) if y < tall - 6 else (0,))}
    trunk |= {(x, 0, z): SPRUCE_LOG for x, z in ((-1, 0), (2, 1), (0, 2), (1, -1))}
    crown = {}
    for level, reach in ((tall - 7, 5.6), (tall - 2, 4.6), (tall + 1, 2.6)):
        for x in range(-7, 8):
            for z in range(-7, 8):
                a = math.atan2(z, x)
                far = math.hypot(x, z)
                edge = reach + 1.1 * math.sin(5 * a + seed + level)
                if far <= edge:
                    y = level + round(1.2 * (1 - far / edge))
                    crown[x, y, z] = leaf(1)
                    if far < edge - 1.6:
                        crown[x, y + 1, z] = leaf(1)
        for n in range(4):
            a = math.tau * n / 4 + seed + level
            for k in range(1, round(reach) - 1):
                trunk.setdefault((round(k * math.cos(a)), level, round(k * math.sin(a))), SPRUCE_LOG)
    return recipe("tree", trunk=trunk, crown=crown)


def vertebra():
    """One great vertebra, cover for two."""
    body = {(x, y, z): BONE if (x + y) % 4 else AGED for x in (-1, 0, 1) for y in (0, 1, 2) for z in (-1, 0, 1) if abs(x) + abs(y - 1) < 3}
    wing = {(side * 2, 1, 0): BONE for side in (-1, 1)} | {(side * 3, 2, 0): AGED for side in (-1, 1)} | {(side * 3, 1, 0): BONE for side in (-1, 1)} | {(0, 3, 0): BONE, (0, 4, 0): AGED, (0, 3, 1): BONE}
    return recipe("object", body=body, wing=wing)


def log():
    """A fallen trunk with moss and a stump."""
    trunk = {(x, y, z): (17, 7) for x in range(-4, 5) for y in (0, 1) for z in (0, 1)}
    return recipe("object", trunk=trunk, moss={(x, 2, z): (171, 13) for x, z in ((-3, 0), (-2, 0), (-2, 1), (1, 1), (2, 0), (2, 1))})


def eggs():
    """A small clutch on straw."""
    straw = {(x, 0, z): HAY for x in range(-2, 3) for z in range(-2, 3) if 1.6 < math.hypot(x, z) < 2.6}
    egg = {(0, 0, 0): CHALK, (0, 1, 0): AGED, (1, 0, 0): AGED, (-1, 0, 1): CHALK, (0, 0, 1): AGED, (0, 0, -1): CHALK, (0, 1, 1): CHALK}
    return recipe("object", straw=straw, egg=egg)


def torch():
    return recipe("object", post={(0, y, 0): SPRUCE_LOG if y < 2 else SPRUCE_FENCE for y in range(4)}, light={(0, 4, 0): BULB}, bone={(side, 3, 0): SPRUCE_FENCE for side in (-1, 1)} | {(side, 4, 0): (44, 7) for side in (-1, 1)})


def volcano():
    """The mountain beyond the valley: a dark cone with a glowing throat, one stream of lava stone and a leaning plume."""
    rock, glow, plume = {}, {}, {}
    for x in range(-29, 30):
        for z in range(-29, 30):
            a, far = math.atan2(z, x), math.hypot(x, z)
            edge = 27 + 2.2 * math.sin(4 * a) + 1.4 * math.sin(9 * a + 1)
            if far > edge:
                continue
            top = round(37 * (1 - far / edge) ** 1.25 + 1.5 * math.sin(7 * a) * (far / edge))
            top = min(top, 27 - round(max(0, 5 - far) * .8))
            low = max(0, round(37 * (1 - (far + 1.6) / edge) ** 1.25) - 2) if far + 1.6 < edge else 0
            for y in range(max(0, min(low, top - 2)), max(1, top + 1)):
                rock[x, y, z] = SLATE if (y + round(2 * math.sin(3 * a))) % 7 < 3 else (159, 15) if y > 20 else UMBER
            if far < 4.4 or (abs(a + 2.2 + .12 * math.sin(far * .5)) < .11 + .5 / (far + 1) and 4 < far < edge - 3):
                glow[x, max(0, top), z] = (35, 1) if far > 9 and (x + z) % 3 else BULB if far < 4.4 else (159, 1)
    for n, (x, y, z, r) in enumerate(((1, 32, 0, 3.4), (4, 38, 1, 4.4), (9, 44, 3, 5.4), (16, 49, 4, 6), (24, 53, 6, 5), (31, 56, 7, 3.6))):
        plume |= {at: (35, 7) if (at[1] + n) % 5 < 2 else (35, 8) for at in skin(ball((x, y, z), r, (1.25, .8, 1)))}
    return recipe("object", rock=rock, glow=glow, plume=plume)


def egg_marker():
    """The marker: an egg in the colour of the goal."""
    cloth = {(x, y, z): CLOTH for x in range(-2, 3) for y in range(2, 9) for z in range(-2, 3) if math.hypot(x, z) <= 2.3 * math.sqrt(max(0, 1 - ((y - 4.6) / 3.6) ** 2)) + .2}
    return recipe("object", nest={(x, 1, z): HAY for x in (-1, 0, 1) for z in (-1, 0, 1)}, cloth=cloth)


def spawn_pad():
    """Three toes and a light: the print of a foot in the team's colour."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if (x or z) and x * z == 0}, corner={(x, 0, z): HAY for x in (-1, 1) for z in (-1, 1)}, light={(0, 0, 0): BULB})


def flyer():
    """Where the watchers stand: the back of a great flyer that glides toward -x, its wings out to either side."""
    wing, finger, body, head, eye, saddle = {}, {}, {}, {}, {}, {}
    for z in range(-23, 24):
        out = abs(z)
        lead = -6 + (out / 23) ** 1.6 * 9 - (1.8 if 6 < out < 13 else 0)
        rear = 6 - out * .1 + 1.1 * math.sin(out * .8) if out < 21 else 5
        lift = round(max(0, out - 9) * .22)
        for x in range(-9, 9):
            if lead <= x <= rear:
                wing[x, lift, z] = SAND if (x - round(lead)) % 4 else RUST
                if x < lead + 1.6:
                    finger[x, lift, z] = UMBER
                    if out > 2:
                        finger[x, lift - 1, z] = UMBER
    trunk = limb((-9, -2, 0, 1.6), (-4, -2.4, 0, 2.5), (4, -2.2, 0, 2.2), (9, -1.4, 0, 1), (13, -1, 0, .6))
    neck = limb((-8, -2, 0, 1.6), (-13, -1, 0, 1.2), (-16, .4, 0, 1.5))
    beak = limb((-17, .3, 0, 1.2), (-22, -.6, 0, .8), (-26, -1.2, 0, .55))
    crest = limb((-15, 1.6, 0, 1), (-11, 3.6, 0, .7), (-8, 5, 0, .55))
    body |= {at: UMBER if at[1] > -2 else SAND for at in skin(trunk | neck) if at[1] < 0 or at[0] < -9}
    head |= {at: RUST for at in crest} | {at: AGED for at in beak}
    eye |= {(-17, 1, side): BLACK for side in (-1, 1)}
    for side in (-1, 1):
        body |= {(x, -4, side * 2): UMBER for x in range(6, 11)} | {(x, -4, side * 2): BLACK for x in (11, 12)}
    saddle |= {(x, 0, z): SPRUCE if abs(x) == 5 or abs(z) == 5 else (5, 2) if (x + 9) % 2 else (5, 0) for x in range(-5, 6) for z in range(-5, 6) if abs(x) + abs(z) < 9}
    saddle |= {(x, 0, z): SPRUCE for x in (-7, -6) for z in range(-5, 6)}
    saddle |= {(x, 0, z): RUST if x and z else HAY for x in (-1, 0, 1) for z in (-1, 0, 1)}
    built = recipe("object", wing=wing, finger=finger, body=body, head=head, eye=eye, saddle=saddle)
    heads = [(-6, 2, -3), (-6, 2, 3)]
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]})
    return built


ALL = {"longneck": longneck(), "threehorn": threehorn(), "runner": runner(), "ribs": ribs(), "skull": skull(), "shell": shell(), "hut": hut(), "nest": nest(), "fern-tree": fern_tree(), "fern-low": fern_tree(6, 1), "horsetail": horsetail(), "bush": bush(), "bush-low": bush(2, 1), "horsetail-low": horsetail(9),
       "scale-tree": scale_tree(), "scale-low": scale_tree(16, 2), "vertebra": vertebra(), "log": log(), "eggs": eggs(), "torch": torch(), "volcano": volcano(), "egg-marker": egg_marker(), "spawn-pad": spawn_pad(), "flyer": flyer()}
