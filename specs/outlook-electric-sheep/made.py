"""What Electric Sheep builds block by block: the sheep that is the goal, its lambs, a barn, a workshop, a windmill, giant shears, clouds, a moon and the sheep that leap over them."""
import math

WOOL, PALE_WOOL, IRON, QUARTZ, SMOOTH = (35, 0), (35, 8), (42, 0), (155, 0), (1, 6)
DARK, GREY, ORANGE, YELLOW, CYAN, RED = (159, 15), (159, 9), (159, 1), (159, 4), (159, 3), (159, 14)
LAMP, GLASS, FACE, SCREEN, BARS, COPPER = (169, 0), (95, 3), (159, 7), (95, 15), (101, 0), (172, 0)
SPRUCE, DARK_OAK, LOG, BEAM_X, BEAM_Z, HAY, HAY_X, COBBLE = (5, 1), (5, 5), (17, 1), (17, 5), (17, 9), (170, 0), (170, 4), (4, 0)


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


def grain(*at):
    value = math.sin(sum(part * by for part, by in zip(at, (12.9898, 78.233, 37.719)))) * 43758.5453
    return value - math.floor(value)


def posed(shape, yaw, pitch, span, at=(0, 0, 0)):
    """The blocks of a body held at a slant. `shape` answers for a place `u` toward its nose, `v` up and `w` to its side; `yaw` turns the nose from +x toward +z and `pitch` lifts it."""
    out, turn, tip = {}, math.radians(yaw), math.radians(pitch)
    ahead = (math.cos(turn) * math.cos(tip), math.sin(tip), math.sin(turn) * math.cos(tip))
    up = (-math.cos(turn) * math.sin(tip), math.cos(tip), -math.sin(turn) * math.sin(tip))
    side = (-math.sin(turn), 0, math.cos(turn))
    for x in range(-span, span + 1):
        for y in range(-span, span + 1):
            for z in range(-span, span + 1):
                block = shape(*(x * axis[0] + y * axis[1] + z * axis[2] for axis in (ahead, up, side)))
                if block:
                    out[at[0] + x, at[1] + y, at[2] + z] = block
    return out


def shell(blocks):
    """A body without what lies deep inside it."""
    near = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]
    return {(x, y, z): block for (x, y, z), block in blocks.items() if any((x + a, y + b, z + c) not in blocks for a, b, c in near)}


# ---------------------------------------------------------------- the electric sheep: its nose looks to +x, its feet stand on y 0

BELLY, LONG, HIGH, WIDE, FULL = 24, 20.5, 11.5, 12.5, 2.5                               # the middle of the body, its three reaches and how square it is
FLOOR = BELLY - 7                                                                       # the course of the engine room's floor
SADDLE = (-13, -7)                                                                      # the columns the blanket covers, which a layer lays
CELL = (-9, FLOOR + 1, 0)                                                               # the lowest block of its heart of gold


def deep(x, y, z, less=0.0):
    """Below 1 inside the body, once `less` blocks of it are taken off all round."""
    return (abs((x + .5) / (LONG - less)) ** FULL + abs((y - BELLY) / (HIGH - less)) ** FULL + abs((z + .5) / (WIDE - less)) ** FULL)


def coat():
    """The fleece: one block of wool all round the body, open at the two hatches, grey under the belly."""
    out = {}
    for x in range(-22, 23):
        for y in range(BELLY - 13, BELLY + 14):
            for z in range(-14, 14):
                if deep(x, y, z) <= 1 < deep(x, y, z, 1.3):
                    out[x, y, z] = PALE_WOOL if y < BELLY - 9 else WOOL
    return out


def blanket():
    """The cells of the coat a blanket in the colour of the team takes."""
    return sorted(at for at in coat() if SADDLE[0] <= at[0] <= SADDLE[1] and at[1] >= BELLY)


def tube(x, z, low, high, reach, block):
    span = math.ceil(reach) + 1
    return {(a, y, b): block for a in range(math.floor(x) - span, math.ceil(x) + span) for b in range(math.floor(z) - span, math.ceil(z) + span)
            for y in range(low, high + 1) if math.hypot(a + .5 - x, b + .5 - z) <= reach}


def sheep():
    """A machine under a coat of wool. A service column with ladders leads through the belly into the engine room and out on the back."""
    legs, joints, hull, room, neck, head, face = {}, {}, {}, {}, {}, {}, {}
    for x in (-12, 12):
        for z in (-7, 7):
            legs.update(tube(x, z, 0, 14, 2.3, IRON))
            joints.update(tube(x, z, 0, 0, 4.2, DARK))
            joints.update(tube(x, z, 1, 1, 3.4, GREY))
            joints.update(tube(x, z, 6, 8, 3.1, ORANGE))
            joints.update(tube(x, z, 7, 7, 3.4, DARK))
            joints.update(tube(x, z, 12, 13, 3.4, GREY))
    fleece = coat()
    for x in range(-22, 23):
        for y in range(BELLY - 13, BELLY + 14):
            for z in range(-14, 14):
                if deep(x, y, z, 1.3) <= 1 < deep(x, y, z, 2.6):
                    port = min(math.hypot(x + .5 - a, y - BELLY - 1) for a in (-6, 2, 10))
                    block = DARK if x % 8 == 0 else ORANGE if y == BELLY - 4 else IRON if (x // 8 + y // 5) % 2 else SMOOTH
                    if abs(z + .5) > 8 and port < 2.6:
                        block = DARK if port > 1.7 else GLASS
                    hull[x, y, z] = block
                elif y == FLOOR and deep(x, y, z, 2.6) <= 1:
                    room[x, y, z] = GREY if (x + z) % 2 else SMOOTH
    for x in (-15, 13):                                                                 # two cogs on the walls of the engine room
        for y in range(-5, 6):
            for z in range(-5, 5):
                far, turn = math.hypot(y, z + .5), math.atan2(y, z + .5)
                if 1.2 < far <= (4.6 if math.cos(turn * 8) > 0 else 3.6):
                    room[x, BELLY + y, z] = COPPER if far > 2 else IRON
    for y in range(FLOOR + 1, BELLY + 7, 3):
        for x in (-12, 9):
            for z in (-6, 5):
                room[x, y, z] = LAMP if y > FLOOR + 3 else DARK
    for y in range(FLOOR + 1, BELLY + 8):
        for x in (-12, 9):
            for z in (-6, 5):
                room.setdefault((x, y, z), IRON)
    # the service column: 2 by 2 of dark clay with a ladder on its nose side, from the ground to the back
    top = max(y for x, y, z in fleece if x == 1 and z == 0)
    column, ladder, clear = {}, {}, set()
    for y in range(0, top + 1):
        for z in (-1, 0):
            column[-1, y, z] = column[0, y, z] = ORANGE if y % 6 == 0 else DARK
            ladder[1, y, z] = (65, 5)
            clear |= {(1, y, z), (2, y, z)} if y != FLOOR else {(1, y, z)}
    for part in (hull, fleece, room):
        for at in clear:
            part.pop(at, None)
    room.update({(2, FLOOR, z): ORANGE for z in (-1, 0)})
    for x in range(-3, 4):
        for z in range(-3, 3):
            if (x in (-3, 3) or z in (-3, 2)) and not x == 3:
                joints[x, 0, z] = YELLOW if (x + z) % 2 else DARK                       # the plate the column stands on
    # neck and head
    for step in range(0, 11):
        x, y = 17 + step * .75, BELLY + 3 + step * .8
        ring = 3.6 if step % 3 else 4.1
        for a in range(-6, 7):
            for b in range(-6, 7):
                for c in range(-6, 6):
                    if abs(a * .68 + b * .73) < .8 and math.hypot(a * .73 - b * .68, c + .5) <= ring:
                        neck[round(x) + a, round(y) + b, c] = DARK if step % 3 else ORANGE
    middle = (28, BELLY + 13)
    for x in range(-9, 13):
        for y in range(-10, 10):
            for z in range(-8, 8):
                a, b, c = x * .94 + y * .34, y * .94 - x * .34, z + .5                  # the nose points a little down
                b = y * .94 + x * .34
                a = x * .94 - y * .34
                skull = abs(a / 7.5) ** 2.6 + abs(b / 7) ** 2.6 + abs(c / 6.2) ** 2.6
                snout = abs((a - 6) / 6) ** 2.6 + abs((b + 1.6) / 4.2) ** 2.6 + abs(c / 4.2) ** 2.6
                at = (middle[0] + x, middle[1] + y, z)
                if snout <= 1:
                    face[at] = DARK if abs(b + 3) < .6 and a > 6 else GREY if a > 10 and abs(abs(c) - 1.8) < .8 and b > -1.2 else FACE
                elif skull <= 1:
                    head[at] = FACE
    for side in (-1, 1):                                                                # an eye on each side: a lit ring about a dark lens
        for x in range(-4, 5):
            for y in range(-4, 5):
                far = math.hypot(x, y)
                if far <= 2.6:
                    for z in range(2, 8):
                        at = (middle[0] + 4 + x, middle[1] + 2 + y, z if side > 0 else -1 - z)
                        if at in head or at in face:
                            outer = (at[0], at[1], at[2] + side)
                            if outer not in head and outer not in face:
                                (face if at in face else head)[at] = SCREEN if far < 1.2 else LAMP
        for step in range(8):                                                           # an ear that hangs outward
            for wide in (-1, 0, 1):
                if step < 7 or not wide:
                    z = 5 + step
                    face[middle[0] - 2 + wide, middle[1] + 4 - step // 2, z if side > 0 else -1 - z] = ORANGE if abs(wide) and 0 < step < 7 else FACE
                    face[middle[0] - 2 + wide, middle[1] + 3 - step // 2, z if side > 0 else -1 - z] = FACE
    crest = {}
    for x in range(-9, 6):                                                              # wool on its crown
        for y in range(0, 12):
            for z in range(-7, 7):
                if abs((x + 2.5) / 6.4) ** 2.4 + abs((y - 5) / 5) ** 2.4 + abs((z + .5) / 6) ** 2.4 <= 1:
                    at = (middle[0] + x, middle[1] + y, z)
                    if at not in face:
                        crest[at] = WOOL
    mast = {(middle[0] - 3, y, 0): IRON for y in range(middle[1] + 10, middle[1] + 16)}
    mast[middle[0] - 3, middle[1] + 16, 0] = (152, 0)
    tail = {}
    for x in range(-31, -19):
        for y in range(BELLY - 2, BELLY + 10):
            for z in range(-5, 5):
                if math.dist((x, y, z + .5), (-25, BELLY + 5, 0)) <= 4.4:
                    tail[x, y, z] = WOOL
    fleece = {at: block for at, block in fleece.items() if at not in set(blanket())}
    room.update({(CELL[0] + x, CELL[1] + y, CELL[2] + z): (41, 0) if (x, z) != (0, 0) or y < 2 else LAMP for x in (-1, 0, 1) for y in range(3) for z in (-1, 0, 1)})
    gone = set(blanket())
    parts = dict(legs=legs, joints=joints, hull=hull, room=room, neck=neck, crest=shell(crest), tail=shell(tail), coat=fleece, head=shell({**head, **face}), mast=mast, column=column, ladder=ladder)
    inside = {(x, y, z) for x in range(-22, 23) for y in range(FLOOR, BELLY + 13) for z in range(-14, 14) if deep(x, y, z, 2.6) <= 1}
    for name in ("legs", "joints", "neck", "crest", "tail", "head"):                    # nothing from outside reaches into the engine room
        parts[name] = {at: block for at, block in parts[name].items() if at not in inside}
    return recipe("object", **{name: {at: block for at, block in part.items() if at not in gone and (name in ("ladder", "column") or at not in clear)} for name, part in parts.items()})


# ---------------------------------------------------------------- the flock

def lamb(shorn=False):
    """A small one that grazes, 9 long. A shorn one shows its plates."""
    out = {}
    for x in (-2, 2):
        for z in (-1, 1):
            out.update({(x, 0, z): DARK, (x, 1, z): IRON})
    body = {(x, y, z): WOOL for x in range(-3, 4) for y in range(2, 6) for z in range(-2, 3) if (abs(x) == 3) + (y in (2, 5)) + (abs(z) == 2) < 2}
    if shorn:
        body = {(x, y, z): DARK if x == 0 else ORANGE if y == 4 else IRON for x in range(-3, 4) for y in range(2, 5) for z in range(-1, 2)}
    head = {**fill(4, 5, 3, 5, -1, 1, FACE), (5, 4, -1): LAMP, (5, 4, 1): LAMP, (6, 3, 0): FACE, (6, 4, 0): FACE, (4, 5, -2): ORANGE, (4, 5, 2): ORANGE}
    if not shorn:
        head.update(fill(4, 4, 6, 6, -1, 1, WOOL))
    return recipe("object", legs=out, body=body, head=head)


def leaper(yaw, pitch, size=1.0):
    """A sheep in the middle of its leap, legs stretched fore and aft."""
    def shape(u, v, w):
        u, v, w = u / size, v / size, w / size
        if abs(u / 9) ** 2.4 + abs(v / 5.6) ** 2.4 + abs(w / 5.6) ** 2.4 <= 1:
            return WOOL
        if abs((u - 11) / 4.6) ** 2.4 + abs((v - 3.5) / 3.2) ** 2.4 + abs(w / 2.9) ** 2.4 <= 1:
            if abs(math.hypot(u - 12, v - 4.4)) < 1.1 and abs(w) > 1.9:
                return LAMP
            return FACE
        if abs(u - 9) < 1.3 and abs(v - 4.6) < .9 and 2.4 < abs(w) < 6:
            return ORANGE
        for sign in (-1, 1):                                                            # a pair of legs before and a pair behind
            t = (sign * u - 6) / 9
            if 0 <= t <= 1 and math.hypot(v + 3.5 + 3.6 * t, abs(w) - 3) <= 1.15:
                return DARK if t > .82 else ORANGE if .4 < t < .52 else IRON
        if math.dist((u, v, w), (-10, 2, 0)) <= 2.1:
            return WOOL
        return None
    return recipe("object", body=shell(posed(shape, yaw, pitch, math.ceil(17 * size))))


def cloud(seed, long, high=6, wide=0):
    """A bank of cloud: round heads on a flat foot."""
    wide = wide or long * .55
    heads = [((grain(seed, n, 1) * 1.5 - .75) * long, (grain(seed, n, 2) * 1.2 - .6) * wide, .45 + .4 * grain(seed, n, 3)) for n in range(6)] + [(0, 0, 1)]
    out = {}
    for x in range(-math.ceil(long * 1.5), math.ceil(long * 1.5) + 1):
        for z in range(-math.ceil(wide * 1.6), math.ceil(wide * 1.6) + 1):
            for y in range(-2, math.ceil(high * 1.3) + 1):
                for a, b, big in heads:
                    if ((x - a) / (long * .62 * big)) ** 2 + ((z - b) / (wide * .72 * big)) ** 2 + (y / ((high if y > 0 else 2.6) * big ** .6)) ** 2 <= 1:
                        out[x, y, z] = WOOL if y > 0 else QUARTZ
                        break
    return recipe("object", bank=shell(out))


def hurdle(yaw):
    """The fence they leap: three posts and two rails on their own bit of cloud."""
    out, turn = {}, math.radians(yaw)
    for step in range(-22, 23):
        x, z = step * .5 * math.cos(turn), step * .5 * math.sin(turn)
        for y in range(0, 9):
            if step in (-20, -19, -1, 0, 1, 19, 20) or y in (3, 4, 6, 7):
                out[round(x), y, round(z)] = LOG if step in (-20, -19, -1, 0, 1, 19, 20) else SPRUCE
    return recipe("object", fence=out)


def moon(reach=21):
    """A thin moon with a face turned to the map."""
    def shape(u, v, w):
        if math.sqrt(u * u + v * v + (w * 2.4) ** 2) > reach or math.hypot(u - reach * .5, v - reach * .18) < reach * .82:
            return None
        return (24, 2)
    return recipe("object", moon=posed(shape, 0, 12, reach + 1))


# ---------------------------------------------------------------- what stands on the pasture

def barn():
    """The barn a team wakes in, 12 by 12, its big door toward -z."""
    frame, walls, roof, inside = {}, {}, {}, {}
    for y in range(0, 6):
        for a in range(-6, 6):
            for x, z in ((a, -6), (a, 5), (-6, a), (5, a)):
                walls[x, y, z] = COBBLE if y == 0 else SPRUCE
    for x in (-6, -2, 1, 5):
        for z in (-6, 5):
            frame.update({(x, y, z): LOG for y in range(0, 6)})
    for z in (-2, 1):
        for x in (-6, 5):
            frame.update({(x, y, z): LOG for y in range(0, 6)})
    for a in range(-6, 6):
        frame.update({(a, 5, -6): BEAM_X, (a, 5, 5): BEAM_X, (-6, 5, a): BEAM_Z, (5, 5, a): BEAM_Z})
    for x in (-1, 0):
        for y in range(0, 4):
            walls.pop((x, y, -6), None)
    lift = (0, 2, 4, 5, 6, 6)                                                           # how far the roof has climbed, from the eaves to the ridge
    for n, up in enumerate(lift):
        for x in (-6 + n, 5 - n):
            for z in range(-7, 7):
                for y in range(6 + (lift[n - 1] if n else -1), 6 + up + 1):
                    if y >= 6 + (lift[n - 1] + 1 if n and up > lift[n - 1] else up):
                        roof[x, y, z] = DARK_OAK
            for z in (-6, 5):
                for y in range(6, 6 + up):
                    walls[x, y, z] = SPRUCE
    for z in range(-7, 7):
        roof[-7, 5, z] = roof[6, 5, z] = DARK_OAK
    for x in (-1, 0):
        for z in (-6, 5):
            walls[x, 8, z] = walls[x, 9, z] = (95, 0)
    for z in (-4, 3):
        for x in (-6, 5):
            walls[x, 2, z] = walls[x, 3, z] = (95, 0)
    inside.update({(-4, 0, 4): HAY, (-3, 0, 4): HAY_X, (-4, 1, 4): HAY_X, (-5, 0, 4): HAY, (3, 0, 4): (58, 0), (4, 0, 4): (61, 2), (-5, 0, 2): (35, 0), (-5, 0, 3): (35, 0), (-5, 1, 3): (35, 0),
                   (-3, 4, 4): (50, 4), (2, 4, 4): (50, 4)})
    return recipe("house", walls=walls, frame=frame, roof=roof, inside=inside)


def workshop():
    """An open shed where a leg is on the bench: posts, a flat roof with a skylight, bales of wool, an anvil and a lathe."""
    out, roof, things = {}, {}, {}
    out.update(fill(-7, 7, 0, 0, -5, 5, SMOOTH))
    for x in (-7, 0, 7):
        for z in (-5, 5):
            out.update({(x, y, z): LOG for y in range(0, 6)})
    out.update({(x, y, 5): SPRUCE for x in range(-6, 7) if x for y in range(1, 5) if not (y in (2, 3) and abs(x) in (3, 4))})
    out.update({(x, y, 5): (95, 0) for x in (-4, -3, 3, 4) for y in (2, 3)})
    out.update({(x, 5, z): BEAM_X for x in range(-7, 8) if x not in (-7, 0, 7) for z in (-5, 5)})
    roof.update({(x, 6, z): (95, 0) if abs(x) < 4 and abs(z) < 2 else DARK_OAK for x in range(-8, 9) for z in range(-6, 7)})
    things.update({(-6, 1, 4): (35, 0), (-6, 2, 4): (35, 0), (-6, 1, 3): (35, 0), (-5, 1, 4): (35, 8), (6, 1, 3): (58, 0), (6, 1, 2): (145, 1), (5, 1, 4): (61, 2)})
    things.update({(x, 1, 0): DARK if x in (-3, 3) else IRON if x else ORANGE for x in range(-3, 4)})          # the spare leg on two trestles
    things.update({(x, 2, 0): IRON if abs(x) != 3 else DARK for x in range(-3, 4)})
    return recipe("object", shed=out, roof=roof, things=things)


def windmill():
    """The mast that charges the sheep: white, slim, with three long blades held at a slant."""
    out = {}
    for y in range(0, 31):
        out.update({at: ORANGE if y in (3, 4) else GREY if y == 0 else QUARTZ for at in tube(0, 0, y, y, 2.7 - y * .045, QUARTZ)})
    hub, blades = {}, {}
    for z in range(-5, 3):
        for x in range(-3, 3):
            for y in range(29, 35):
                if math.hypot(x + .5, y - 31.5) <= (1.4 if z == -5 else 2.3):
                    hub[x, y, z] = ORANGE if z < -3 else QUARTZ
    for turn in (75, 195, 315):
        a, b = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for x in range(-20, 21):
            for y in range(-20, 21):
                far, off = x * a + y * b, -x * b + y * a
                if 1.5 < far <= 18.5 and -(.7 + 1.5 * (1 - far / 19)) <= off <= .7:
                    blades[x, 31 + y, -4] = ORANGE if 14.5 < far < 16.5 else QUARTZ
    return recipe("object", mast=out, hub=hub, blades=blades)


def shears():
    """Giant shears stuck in the middle of the map, points down and half open. They are their own half turn about a block edge."""
    out, grip, pivot, lean = {}, {}, 19, .42
    for x in range(-18, 18):
        for y in range(0, 40):
            for z in range(-2, 2):
                a, side = x + .5, 1 if z >= 0 else -1
                off = (a - side * lean * (y - pivot)) * math.cos(lean)
                if y <= pivot + 1 and abs(off) <= .8 + .13 * y:                         # a blade that widens from its point
                    out[x, y, z] = QUARTZ if off * side > .05 * y else IRON
                elif pivot < y <= pivot + 7 and abs(off) <= 1.7:
                    out[x, y, z] = GREY
                far = math.hypot((a - side * 7) / 5.6, (y - 30) / 8)
                if .66 <= far <= 1.04:
                    grip[x, y, z] = ORANGE
    pin = {(x, y, z): DARK for x in (-2, -1, 0, 1) for y in range(pivot - 2, pivot + 2) for z in (-3, 2) if not (x in (-2, 1) and y in (pivot - 2, pivot + 1))}
    return recipe("object", blades=out, grip=grip, pin=pin)


def pylon():
    """A post of the cable that runs from the windmill to the sheep."""
    return recipe("object", post={**{(0, y, 0): LOG for y in range(0, 5)}, (0, 5, 0): ORANGE, (0, 6, 0): (152, 0)})


def bales():
    return recipe("object", bales={**fill(-1, 1, 0, 0, 0, 1, HAY_X), (0, 1, 0): HAY, (-1, 1, 1): HAY_X, (2, 0, 0): HAY})


def paddock():
    """A fence of 17 by 13 with a gate and a trough."""
    out = {}
    for x in range(-8, 9):
        for z in (-6, 6):
            out[x, 0, z] = (188, 0)
    for z in range(-6, 7):
        for x in (-8, 8):
            out[x, 0, z] = (188, 0)
    for x in (-8, -4, 0, 4, 8):
        for z in (-6, 6):
            out[x, 0, z] = out[x, 1, z] = LOG
    for x in (-1, 1, 2, -2):
        out.pop((x, 0, -6), None)
    out.pop((0, 0, -6), None), out.pop((0, 1, -6), None)
    trough = {**fill(3, 6, 0, 0, 3, 4, DARK_OAK)}
    return recipe("object", fence=out, trough=trough)


def dream():
    """The bed of those who watch, on a cloud: its blanket, y 0, wears both teams' colours, and a lamb sleeps beside the pillow."""
    bank, bed, sleeper = {}, {}, {}
    for a, c, reach, high in ((0, 0, 11.5, 1), (-9, 6, 6.5, .8), (9, -5, 7, .9), (8, 7, 6, .7), (-9, -7, 5.5, .8), (0, 10, 7, .9), (1, -11, 5.5, .7)):
        for x in range(-18, 19):
            for z in range(-18, 19):
                for y in range(-7, 1):
                    if ((x + .5 - a) / reach) ** 2 + ((z + .5 - c) / reach) ** 2 + ((y + 3) / (3.4 * high if y > -3 else 3.2 * high)) ** 2 <= 1:
                        bank[x, y - 1, z] = WOOL if y > -3 else QUARTZ
    for x in range(-6, 6):
        for z in range(-10, 11):
            edge = x in (-6, 5)
            bed[x, -2, z] = DARK_OAK
            bed[x, -1, z] = DARK_OAK if edge else WOOL
            if edge or z == -10:
                continue
            if z > 5:
                bed[x, 0, z] = WOOL
                if 6 < z < 10 and x not in (-5, 4) and x not in (-1, 0):
                    bed[x, 1, z] = QUARTZ if z == 9 else WOOL                           # two pillows
            else:
                patch = ((x + 5) // 2 + (z + 9) // 2) % 2
                bed[x, 0, z] = (35, 4) if z > 3 else ((35, 14) if x < 0 else (35, 11)) if patch else ((35, 1) if x < 0 else (35, 3))
    for x in range(-6, 6):
        for y in range(-2, 6 if abs(x + .5) < 3 else 5 if abs(x + .5) < 5 else 6):
            bed[x, y, 10] = SPRUCE if 0 < y < 4 and abs(x + .5) < 5 else DARK_OAK
        bed[x, 0, -10] = DARK_OAK
    for x in (-6, 5):
        bed.update({(x, 1, -10): DARK_OAK, (x, 2, -10): (169, 0), (x, 6, 10): (169, 0)})
    for x, y, z in ((8, 0, 6), (8, 0, 7), (8, 0, 8), (8, 0, 9), (9, 0, 6), (9, 0, 7), (9, 0, 8), (9, 0, 9), (10, 0, 6), (10, 0, 7), (10, 0, 8), (10, 0, 9),
                    (8, 1, 7), (9, 1, 6), (9, 1, 7), (9, 1, 8), (9, 1, 9), (10, 1, 7), (10, 1, 8), (8, 1, 8), (9, 2, 7), (9, 2, 8)):
        sleeper[x, y, z] = WOOL
    sleeper.update({(8, 0, 5): FACE, (9, 0, 5): FACE, (10, 0, 5): FACE, (9, 0, 4): FACE, (9, 1, 5): FACE, (8, 1, 5): ORANGE, (10, 1, 5): ORANGE})
    sleeper.update({(x, y, z): WOOL for x in (8, 9, 10) for z in range(4, 10) for y in (-1, -2)})
    return recipe("object", bank=shell(bank), bed=bed, sleeper=sleeper)


JUMP = ((-66, -22, 34), (-34, 5, 24), (0, 14, 0), (34, 5, -24), (66, -22, -34))          # how far along, how high and how steep each of a file of five hangs
ALL = {"dream": dream(), "sheep": sheep(), "lamb": lamb(), "shorn-lamb": lamb(True), "barn": barn(), "workshop": workshop(), "windmill": windmill(), "shears": shears(), "pylon": pylon(), "bales": bales(), "paddock": paddock(), "moon": moon(),
       **{f"leaper-{side}-{n}": leaper(yaw, pitch) for side, yaw in (("a", 90), ("b", 0)) for n, (_, _, pitch) in enumerate(JUMP)}, "hurdle-a": hurdle(0), "hurdle-b": hurdle(90),
       **{f"cloud-{n}": cloud(n + 3, long) for n, long in enumerate((12, 17, 22, 28))}}
