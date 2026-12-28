"""What Interloper builds block by block: a lander, a research station with its dish, a satellite at the end of its beam, a power house, a rocket, planets and drifting rocks."""
import math

WHITE, IRON, QUARTZ, DARK, ORANGE, YELLOW, GREY = (159, 0), (42, 0), (155, 0), (159, 15), (159, 1), (159, 4), (159, 9)
GLASS, BLUE, PANEL, LAMP, BARS = (95, 3), (95, 11), (22, 0), (169, 0), (101, 0)
TNT, PALE, LEAF, BUSH, LOG, SOIL = (46, 0), (95, 0), (18, 4), (18, 7), (17, 0), (3, 0)
RUST, DUST, BROWN, UMBER, PINK, RED, STONE, ANDESITE = (172, 0), (159, 8), (159, 12), (159, 7), (159, 0), (159, 14), (1, 0), (1, 5)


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


def disc(reach, y, block, inner=-1.0, even=True):
    """The blocks of a ring about a block edge, or about a block where `even` is false."""
    shift, span = .5 if even else 0, math.ceil(reach) + 1
    return {(x, y, z): block for x in range(-span, span + 1) for z in range(-span, span + 1) if inner < math.hypot(x + shift, z + shift) <= reach}


def grain(*at):
    value = math.sin(sum(part * by for part, by in zip(at, (12.9898, 78.233, 37.719)))) * 43758.5453
    return value - math.floor(value)


def lander():
    """The round cabin a team wakes in, 12 across, open toward -z."""
    walls, trim, roof, mast = {}, {}, {}, {}
    for y in range(6):
        walls.update(disc(6.2, y, IRON if y in (0, 5) else QUARTZ, 5.2))
    for (x, y, z) in list(walls):
        if x in (-6, 5) and y in (2, 3) or z == 5 and y in (2, 3) and abs(x + .5) < 3:
            trim[x, y, z] = BLUE
        if z < 0 and abs(x + .5) < 2 and y < 4:
            del walls[x, y, z]
    for x in (-3, 2):
        for y in range(5):
            for z in (-6, -5):
                if (x, y, z) in walls:
                    trim[x, y, z] = ORANGE
    for y, reach, inner, block in ((6, 5.6, 4.2, QUARTZ), (7, 4.6, 2.9, QUARTZ), (8, 3.2, -1, IRON)):
        roof.update(disc(reach, y, block, inner))
    for x in (-1, 0):
        for z in (-1, 0):
            roof[x, 8, z] = LAMP
    for y in range(9, 13):
        mast[-3, y, 2] = BARS
    mast[-3, 8, 2], mast[-3, 13, 2] = IRON, (152, 0)
    for x, z in ((-7, -4), (6, -4), (-7, 3), (6, 3)):                                   # four legs
        mast.update({(x, 0, z): DARK, (x, 1, z): DARK, (x, 2, z): ORANGE})
    walls = {at: block for at, block in walls.items() if at not in trim}
    return recipe("house", walls=walls, roof=roof, mast=mast, trim=trim)


def greenhouse():
    """A glass dome with a garden: the green of the rock."""
    base, glass, garden = disc(6.4, 0, IRON, 5.4), {}, {}
    for y in range(1, 7):
        reach = math.sqrt(max(0, 6.4 ** 2 - (y - 1) ** 2 * 1.35))
        above = math.sqrt(max(0, 6.4 ** 2 - y ** 2 * 1.35))
        for (x, _, z), block in disc(reach, y, GLASS, min(reach - 1.1, above - .8)).items():
            glass[x, y, z] = QUARTZ if x in (-1, 0) or z in (-1, 0) else block
    for x in (-1, 0):
        for z in (-7, -6, -5):
            for y in (0, 1, 2):
                base.pop((x, y, z), None), glass.pop((x, y, z), None)
    for x, z, high in ((-3, 2, 3), (2, 1, 2), (3, -3, 1), (-3, -2, 1), (1, 4, 1)):
        for y in range(high):
            garden[x, y, z] = LOG
        for dx, dy, dz in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
            garden.setdefault((x + dx, high + dy, z + dz), LEAF if grain(x, z, high) > .4 else BUSH)
    garden = {at: block for at, block in garden.items() if at not in glass and at not in base}
    return recipe("object", glass=glass, garden=garden, base=base)


def drill():
    """A drill rig: four posts with rings about them, a mast with a bit in the ground, a deck to stand on."""
    legs, mast, deck = {}, {}, {}
    for x in (-4, 3):
        for z in (-4, 3):
            legs.update({(x, y, z): YELLOW if y % 4 < 2 else DARK for y in range(13)})
    for y in (6, 12):
        for n in range(-3, 3):
            for side in (-4, 3):
                legs[n, y, side] = legs[side, y, n] = DARK
    deck.update({(x, 6, z): GREY for x in range(-3, 3) for z in range(-3, 3)})
    deck.update({(x, 12, z): IRON if x in (-1, 0) or z in (-1, 0) else GREY for x in range(-3, 3) for z in range(-3, 3)})
    for y in range(17):
        for x in (-1, 0):
            for z in (-1, 0):
                mast[x, y, z] = DARK if y < 3 else ORANGE if y > 14 else IRON
    mast[-1, 17, -1] = (152, 0)
    return recipe("object", legs=legs, deck=deck, mast=mast)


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


def patch(x, y, z, size, palette, seed):
    """The colour of the patch a place lies in."""
    cell, best = [math.floor(value / size) for value in (x, y, z)], (9e9, None)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                key = (cell[0] + a, cell[1] + b, cell[2] + c)
                far = sum((value - (corner + grain(*key)) * size) ** 2 for value, corner in zip((x, y, z), key))
                best = min(best, (far, palette[int(grain(key[2] + seed, key[0], key[1]) * len(palette))]))
    return best[1]


AIM = (-116, 40)                                                                        # where the dish looks: its yaw and its pitch
DISH, REACH = (4, 18, 0), 66                                                            # the middle of its bowl over the station's foot, and how far off the satellite hangs


def ahead(far):
    """A place `far` blocks along the beam, from the middle of the bowl."""
    turn, tip = (math.radians(value) for value in AIM)
    return tuple(round(start + far * part) for start, part in zip(DISH, (math.cos(turn) * math.cos(tip), math.sin(tip), math.sin(turn) * math.cos(tip))))


def bowl(reach):
    """A dish that looks along its nose, with a horn on three struts."""
    deep = reach * 2.1

    def shape(u, v, w):
        off = math.hypot(v, w)
        lift = u - off * off / deep
        if off <= reach and -1.1 <= lift < .5:
            return ORANGE if off > reach - 1.2 else QUARTZ
        tip = reach * .95
        if abs(u - tip) <= 1 and off <= 1.2:
            return LAMP
        for turn in (90, 210, 330):
            a, b = math.cos(math.radians(turn)) * reach * .8, math.sin(math.radians(turn)) * reach * .8
            t = (u - reach * .3) / (tip - reach * .3)
            if 0 <= t <= 1 and math.hypot(v - b * (1 - t), w - a * (1 - t)) <= .75:
                return IRON
        return None
    return shape


def station():
    """A research station of square blocks: a long lab, a tower with a dish on its roof and a low store, open to the north, the south and the west."""
    walls, trim, floors, inside = {}, {}, {}, {}

    def block(x0, x1, z0, z1, low, high, band):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                floors[x, high, z] = GREY if (x in (x0, x1) or z in (z0, z1)) else IRON
                if x in (x0, x1) or z in (z0, z1):
                    corner = x in (x0, x1) and z in (z0, z1)
                    for y in range(low, high):
                        walls[x, y, z] = DARK if y == 0 else IRON if corner else band if y == high - 1 else QUARTZ
                    if not corner and low + 2 <= y and (x - x0 if z in (z0, z1) else z - z0) % 4 in (1, 2):
                        for y in (low + 2, low + 3, *((low + 9, low + 10) if high > 9 else ())):
                            trim[x, y, z] = BLUE
    block(-12, 1, -4, 4, 0, 6, ORANGE)
    block(0, 8, -6, 4, 0, 13, ORANGE)
    block(8, 13, -3, 3, 0, 5, YELLOW)
    for x in range(1, 8):
        for z in range(-5, 4):
            floors[x, 6, z] = GREY                                                      # the storey of the tower
    for z in range(-1, 2):
        for y in range(1, 4):
            for x in (0, 1, 8, -12):                                                    # ways through the rooms and out to the west
                walls.pop((x, y, z), None), trim.pop((x, y, z), None)
                if x != -12:
                    walls[x, 0, z] = GREY
    for x, z in [(x, z) for x in (-7, -6, -5) for z in (-4, 4)] + [(x, z) for x in (3, 4, 5) for z in (-6, 4)]:
        for y in range(1, 4):
            walls.pop((x, y, z), None), trim.pop((x, y, z), None)
        trim[x, 4, z] = ORANGE
    floors.update({(x, 0, z): GREY if (x + z) % 2 else ANDESITE for x in range(-11, 13) for z in range(-5, 4) if (x, 0, z) not in walls and (x < 0 and abs(z) < 4 or 0 < x < 8 or x > 8 and abs(z) < 3)})
    for x in (-3, -2, -10, -9):                                                         # desks with screens
        inside[x, 1, 3] = STONE
        inside[x, 2, 3] = (95, 15)
    for z in (-1, 1):                                                                   # the store: the chests stand between stacks of TNT
        inside[12, 1, z] = inside[12, 2, z] = TNT
    for x, z in ((-8, 0), (-2, 0)):
        inside[x, 5, z] = LAMP
    inside[4, 5, 0], inside[2, 12, 2] = LAMP, LAMP
    for y in range(1, 14):                                                              # a ladder through both storeys to the roof
        inside[7, y, -5] = (65, 4)
        floors.pop((7, y, -5), None)
    walls.update({(8, y, -5): IRON for y in range(1, 14)})
    trim = {at: block for at, block in trim.items() if at not in inside and (at[0], at[2]) != (8, -5)}
    foot = {(x, y, z): GREY if y == 14 else IRON for x in range(2, 7) for y in range(14, 18) for z in range(-2, 3) if y == 14 or max(abs(x - 4), abs(z)) <= 1}
    dish = posed(bowl(8.4), *AIM, 13, DISH)
    fence = {(x, 14, z): BARS for x in range(0, 9) for z in range(-6, 5) if (x in (0, 8) or z in (-6, 4))}
    mast = {**{(-10, y, -2): BARS for y in range(7, 13)}, (-10, 13, -2): (152, 0), (-4, 7, 2): GREY, (-3, 7, 2): GREY, (-4, 7, 1): GREY, (-3, 7, 1): GREY}
    walls = {at: block for at, block in walls.items() if at not in trim}
    return recipe("object", floors=floors, walls=walls, trim=trim, inside=inside, fence=fence, foot=foot, mast=mast, dish=dish)


def beam():
    """What the dish sends: a ray of glass with brighter beats in it."""
    turn, tip = AIM
    ray = {}
    for n in range(0, (REACH - 19) * 2 + 1):
        far = 10 + n / 2
        x, y, z = ahead(far)
        for a, b, c in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)):
            ray[x + a, y + b, z + c] = PALE if int(far) % 9 < 2 else GLASS
    return recipe("object", ray=ray)


def satellite():
    """What the dish speaks to: a golden body with two wings of panels, its own small dish turned to the station."""
    def shape(u, v, w):
        if -10 < u <= -2 and abs(v) <= 2.6 and abs(w) <= 2.6:
            return DARK if u < -9 else (41, 0) if abs(v) <= 1.6 or abs(w) <= 1.6 else ORANGE
        if -1 >= u > -3 and math.hypot(v, w) < 1.3:
            return IRON
        if abs(u + 6) <= .6 and 2.6 < abs(w) <= 19:
            if abs(v) <= .6:
                return IRON
            if abs(w) > 5 and abs(v) <= 4 and (abs(w) - 5) % 7 > .9:
                return PANEL
            if abs(w) > 5 and abs(v) <= 4:
                return QUARTZ
        return bowl(4.6)(u, v, w)
    yaw, pitch = AIM
    return recipe("object", body=posed(shape, yaw + 180, -pitch, 22, ahead(REACH)))


def power():
    """The power house among the panels, a square block with a tank at each end. The team's TNT lies in it."""
    walls, roof, cells = {}, {}, {}
    for x in range(-5, 6):
        for z in range(-3, 4):
            roof[x, 0, z], roof[x, 5, z] = GREY, DARK if x in (-5, 5) or z in (-3, 3) else IRON
            if x in (-5, 5) or z in (-3, 3):
                for y in range(1, 5):
                    walls[x, y, z] = IRON if x in (-5, 5) and z in (-3, 3) else ORANGE if y == 4 else QUARTZ
    for x in (-1, 0, 1):
        for y in (1, 2, 3):
            walls.pop((x, y, -3)), walls.pop((x, y, 3))
    for x in (-4, 4):                                                                   # the chests stand between stacks of TNT
        for z in (-1, 1):
            cells[x, 1, z] = cells[x, 2, z] = TNT
    for z in (-1, 0, 1):
        for y in (2, 3):
            walls[-5, y, z] = walls[5, y, z] = BLUE
    for x in range(-4, 5):                                                              # panels on the roof
        for n in range(5):
            roof[x, 6 + n // 2, n - 2] = QUARTZ if x in (-4, 0, 4) else PANEL
            if n in (2, 4):
                roof[x, 5 + n // 2, n - 2] = QUARTZ if x in (-4, 0, 4) else PANEL
    for side in (-1, 1):                                                                # tanks at both ends
        for y in range(4):
            for x in (6, 7, 8):
                for z in (-1, 0, 1):
                    if y < 3 or x == 7 and z == 0:
                        cells[side * x, y, z] = DARK if y == 0 else IRON if y < 3 else GREY
    return recipe("object", walls=walls, roof=roof, cells=cells)


def panels():
    """A row of sun panels on posts, 13 long, leaning toward -z."""
    posts, field = {}, {}
    for x in (-4, 4):
        for y in range(3):
            posts[x, y, 0] = IRON
    for x in range(-6, 7):
        for n in range(5):
            y, z = 2 + n // 2, n - 2
            block = QUARTZ if x in (-6, 0, 6) else PANEL
            field[x, y, z] = block
            if n in (2, 4):
                field[x, y - 1, z] = block
    return recipe("object", posts=posts, field=field)


def rover():
    """A small rover on six wheels."""
    body = {**fill(-2, 1, 1, 1, -3, 2, QUARTZ), **fill(-2, 1, 2, 2, -2, 0, BLUE), **fill(-2, 1, 3, 3, -2, 0, QUARTZ), (-2, 2, 2): ORANGE, (1, 2, 2): ORANGE}
    wheels = {(x, y, z): DARK for x in (-3, 2) for z in (-3, 0, 2) for y in (0, 1)}
    return recipe("object", body=body, wheels=wheels)


def crates():
    """Freight to hide behind."""
    return recipe("object", low=fill(-3, 0, 0, 1, -1, 1, ORANGE), high=fill(1, 2, 0, 2, -1, 1, QUARTZ), bands={**fill(-2, -1, 0, 1, -1, 1, DARK), **fill(1, 2, 1, 1, -1, 1, GREY)})


SKIN = {"rust": (BROWN, RUST, BROWN, DUST, UMBER), "slate": (ANDESITE, GREY, STONE, GREY), "dust": (DUST, PINK, DUST, BROWN), "dark": (UMBER, DARK, BROWN, UMBER)}


def asteroid(long, high, wide, yaw, pitch, skin, seed, hollow=False):
    """A smooth long rock held at a slant, thicker at one end, with a few shallow craters."""
    dents = []
    for n in range(5):
        turn, tip = math.tau * grain(seed, n, 5), math.asin(1.7 * grain(seed, n, 6) - .85)
        dents.append(((math.sin(tip), math.cos(tip) * math.cos(turn), math.cos(tip) * math.sin(turn)), .3 + .25 * grain(seed, n, 7)))

    def shape(u, v, w):
        a = u / long
        if abs(a) > 1:
            return None
        v -= high * .3 * (a * a - .4)                                                   # a slight bend
        swell = 1 + .16 * a
        b, c = v / (high * swell), w / (wide * swell)
        off, lump = a * a + b * b + c * c, 0
        if off > 1:
            return None
        for middle, reach in dents:
            far = math.dist((a, b, c), middle) / reach
            if far < 1:
                lump = max(lump, .34 * (1 - far * far))
        if off > 1 - lump:
            return None
        return patch(u, v, w, 5, SKIN[skin], seed)
    out = posed(shape, yaw, pitch, math.ceil(max(long, high, wide)))
    return recipe("object", rock=shell(out) if hollow else out)


def world(reach, skin, seed, ring=None, craters=0, level=False):
    """A planet: bands of colour, or a cratered moon, with a ring at a slant if it has one. A `level` one is its own half turn about a block edge."""
    dents = [(math.tau * grain(seed, n, 1), math.asin(1.8 * grain(seed, n, 2) - .9), .2 + .3 * grain(seed, n, 3)) for n in range(craters)]

    def shape(u, v, w):
        if level:
            u, w = u + .5, w + .5
        off = math.sqrt(u * u + v * v + w * w)
        if off <= reach:
            if off < reach - 2.5:
                return None
            if craters:
                for turn, tip, wide in dents:
                    far = math.dist((u / off, v / off, w / off), (math.cos(tip) * math.cos(turn), math.sin(tip), math.cos(tip) * math.sin(turn))) / wide
                    if far < 1:
                        return skin[0] if far > .75 else skin[-1]
                return patch(u, v, w, 6, skin[1:-1], seed)
            wave = v + .9 * math.cos(2 * math.atan2(w, u)) if level else v + 1.3 * math.sin(u / reach * 3 + seed) + .8 * math.sin(w / reach * 5 + v / 3)
            return skin[math.floor(wave / (reach / 4.2)) % len(skin)]
        if ring and abs(v) < .6:
            far = math.hypot(u, w) / reach
            if 1.28 < far < 1.95 and not 1.62 < far < 1.68:
                return ring[0] if far < 1.62 else ring[1]
        return None
    return recipe("object", world=posed(shape, 0 if level else 35 * seed, 0 if level else 24, math.ceil(reach * (2 if ring else 1.05))))


def rocket(yaw, pitch):
    """A rocket under way: a slim white hull with an orange nose, four fins and its fire behind it."""
    def shape(u, v, w):
        off, turn = math.hypot(v, w), math.atan2(v, w)
        if u >= 12:
            hull = 5.6 * math.sqrt(max(0, 1 - ((u - 12) / 19) ** 2))
        elif u >= -16:
            hull = 5.6 - .8 * max(0, -u - 4) / 12
        else:
            hull = 0
        if -16 <= u <= 31 and off <= hull:
            if u > 21:
                return ORANGE
            if u > 19.6 or -15 < u < -12.6 or 2 < u < 3.6:
                return ORANGE
            if off > hull - 1.6 and v > 0 and any(math.hypot(u - at, abs(w) - 3.4) < 1.7 for at in (15, 9)):
                return BLUE
            if off > hull - 1.3 and (12 <= u < 13 or -5 < u < -4):
                return GREY
            return QUARTZ
        if -23 <= u <= -7 and 3 < off <= 12.5 and min(abs(v), abs(w)) < .8:             # the fins sweep back
            if u <= -7 - (off - 4) * .85 and u >= -17 - (off - 4) * .75:
                return DARK if off > 11 else ORANGE
        if -19 <= u < -16 and off <= 3 + (-16 - u) * .45:
            return DARK
        if -46 <= u < -19:
            far = (-19 - u) / 27
            fire = 4.2 * math.sqrt(1 - far) * (1 + .18 * math.sin(u * 1.3 + 3 * turn))
            if off <= fire:
                heat = far + .45 * off / 4.2 + .08 * math.sin(turn * 5 + u)             # glass, so the bright heart shows through
                return (95, 4) if heat < .5 else (95, 1) if heat < .9 else (95, 14)
        return None
    return recipe("object", hull=posed(shape, yaw, pitch, 47))


SAND, CREAM, BLUE_CLAY, NAVY, CYAN, VIOLET, MAUVE = (121, 0), (24, 2), (159, 3), (159, 11), (159, 9), (159, 10), (159, 2)
FAR = {                                                                                 # long, high, wide, yaw, pitch, skin, seed: the rocks of the belt
    "titan": (34, 14, 12, 25, 26, "rust", 3), "spear": (27, 8, 8, -30, 42, "slate", 5), "loaf": (23, 11, 9, 60, -22, "dark", 8), "keel": (30, 10, 12, 100, 34, "dust", 11),
    "slab": (20, 6, 11, 15, -35, "slate", 14), "horn": (18, 7, 6, -55, 50, "rust", 17)}
NEAR = {"cigar": (14, 5, 5, 35, 38, "dust", 21), "bean": (11, 5, 6, -25, -28, "slate", 24), "nut": (8, 4, 4, 70, 30, "rust", 27), "chip": (5, 3, 3, 10, -40, "dark", 30)}

def landing():
    """The landing place of those who watch, on the crown of the great planet: a round deck on four legs, its floor in y 0, with a flag, a mast and a small capsule."""
    deck, legs, things = disc(7.4, 0, QUARTZ), {}, {}
    deck.update(disc(7.4, 0, DARK, 6.4))
    deck.update(disc(4.6, 0, ORANGE, 3.6))
    deck.update({place: IRON for place in disc(1.6, 0, IRON)})
    for x, z in ((-5, -5), (4, -5), (-5, 4), (4, 4)):
        legs.update({(x, y, z): IRON for y in range(-6, 0)})
        things[x, 1, z] = LAMP
    for y in range(1, 8):
        things[-6, y, 0] = BARS
    for x in range(-5, 0):                                                              # a flag that wind never moves
        for y in range(5, 8):
            things[x, y, 0] = (35, 1) if y == 6 or x == -3 else (35, 0)
    for y in range(1, 5):                                                               # the capsule, a blunt cone on its shield
        for x in range(3, 8):
            for z in range(-2, 3):
                if math.hypot(x - 5, z) <= (2.3, 2.3, 1.5, .5)[y - 1]:
                    things[x, y, z] = DARK if y == 1 else ORANGE if y == 4 else GLASS if x == 3 and z == 0 else WHITE
    return recipe("object", deck=deck, legs=legs, things=things)


ALL = {"landing": landing(), "lander": lander(), "greenhouse": greenhouse(), "drill": drill(), "station": station(), "beam": beam(), "satellite": satellite(), "power": power(), "panels": panels(), "rover": rover(), "crates": crates(),
       "rocket": rocket(-62, 34), **{name: asteroid(*how, hollow=True) for name, how in FAR.items()}, **{name: asteroid(*how) for name, how in NEAR.items()},
       "giant": world(15.6, (CREAM, RUST, CREAM, ORANGE, SAND, RUST, SAND), 1, (SAND, CREAM), level=True), "blue": world(19, (NAVY, BLUE_CLAY, CYAN, BLUE_CLAY, WHITE, BLUE_CLAY), 2),
       "moon": world(10, (STONE, ANDESITE, STONE, ANDESITE, GREY), 4, craters=9), "ember": world(13, (RED, ORANGE, RED, BROWN, ORANGE, RED), 5), "violet": world(12, (VIOLET, MAUVE, VIOLET, PINK, MAUVE), 6, (MAUVE, PINK))}
