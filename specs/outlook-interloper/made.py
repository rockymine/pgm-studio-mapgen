"""What Interloper builds block by block: the lander, a greenhouse, a drill, a dish and panels as recipes, and the station, the planet and the loose rocks as models of blocks."""
import math

WHITE, IRON, QUARTZ, DARK, ORANGE, YELLOW, GREY = (159, 0), (42, 0), (155, 0), (159, 15), (159, 1), (159, 4), (159, 9)
GLASS, BLUE, PANEL, LAMP, BARS = (95, 3), (95, 11), (22, 0), (169, 0), (101, 0)
ICE, PALE, LEAF, BUSH, LOG, SOIL = (174, 0), (95, 0), (18, 4), (18, 7), (17, 0), (3, 0)


def recipe(label, **parts):
    """A recipe whose later parts win a place an earlier one also states."""
    seen, rows = set(), []
    for name, blocks in reversed(list(parts.items())):
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items())]})
    return {"kind": "recipe", "label": label, "parts": [part for part in reversed(rows) if part["blocks"]]}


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


def dish():
    """A dish that listens into the dark, on a white foot, tipped toward -z."""
    foot, bowl, horn = {}, {}, {}
    for y in range(0, 5):
        foot.update(disc(2.2 if y == 0 else 1.2, y, DARK if y == 0 else QUARTZ))
    for x in range(-8, 8):
        for u in range(-8, 8):
            off = math.hypot(x + .5, u + .5)
            if off > 7.4:
                continue
            lift = off * off / 16                                                       # the bowl, then its tip of about 40 degrees
            for deep in (0, .5, 1):
                y, z = 6.5 + (u + .5) * .64 + (lift - deep) * .77, (u + .5) * .77 - (lift - deep) * .64
                bowl[x, math.floor(y + .5), math.floor(z)] = ORANGE if 6.4 < off else QUARTZ
    for n in range(10):
        out = n * .7
        horn[-1, round(6.6 + out * .77), math.floor(-out * .64)] = horn[0, round(6.6 + out * .77), math.floor(-out * .64)] = IRON
    horn[-1, 12, -5] = horn[0, 12, -5] = (152, 0)
    return recipe("object", foot=foot, bowl=bowl, horn=horn)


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


def crystal(tall, seed):
    """Ice that grew out of the rock: a few leaning spikes."""
    ice = {}
    for n in range(4):
        turn, lean, high = math.tau * grain(seed, n, 1), .15 + .35 * grain(seed, n, 2), tall * (1 if n == 0 else .4 + .35 * grain(seed, n, 3))
        for k in range(round(high * 2) + 1):
            y = k / 2
            wide = 1.5 * (1 - y / (high + .5)) + .35
            cx, cz = math.cos(turn) * (lean * y + (n > 0) * 1.6), math.sin(turn) * (lean * y + (n > 0) * 1.6)
            for x in range(-7, 8):
                for z in range(-7, 8):
                    if abs(x - cx) + abs(z - cz) <= wide:
                        ice[x, int(y), z] = PALE if y > high * .75 else ICE
    return recipe("object", ice=ice)


def rover():
    """A small rover on six wheels."""
    body = {**fill(-2, 1, 1, 1, -3, 2, QUARTZ), **fill(-2, 1, 2, 2, -2, 0, BLUE), **fill(-2, 1, 3, 3, -2, 0, QUARTZ), (-2, 2, 2): ORANGE, (1, 2, 2): ORANGE}
    wheels = {(x, y, z): DARK for x in (-3, 2) for z in (-3, 0, 2) for y in (0, 1)}
    return recipe("object", body=body, wheels=wheels)


def crates():
    """Freight to hide behind."""
    return recipe("object", low=fill(-3, 0, 0, 1, -1, 1, ORANGE), high=fill(1, 2, 0, 2, -1, 1, QUARTZ), bands={**fill(-2, -1, 0, 1, -1, 1, DARK), **fill(1, 2, 1, 1, -1, 1, GREY)})


ALL = {"lander": lander(), "greenhouse": greenhouse(), "drill": drill(), "dish": dish(), "panels": panels(), "crystal-tall": crystal(8, 3), "crystal-low": crystal(5, 8), "rover": rover(), "crates": crates()}


# ---------------------------------------------------------------- models that float: {(x, y, z): material name}

def rock(at, size, seed, kind):
    """One loose rock: a lumpy ellipsoid with a dent or two."""
    (cx, cy, cz), (a, b, c) = at, size
    spin = math.tau * grain(seed, 1, 1)
    dents = [(math.tau * grain(seed, n, 5), math.asin(2 * grain(seed, n, 6) - 1)) for n in range(3)]
    span, out = math.ceil(max(size) * 1.3), {}
    for x in range(-span, span + 1):
        for y in range(-span, span + 1):
            for z in range(-span, span + 1):
                u, v = x * math.cos(spin) + z * math.sin(spin), -x * math.sin(spin) + z * math.cos(spin)
                off = math.sqrt((u / a) ** 2 + (y / b) ** 2 + (v / c) ** 2)
                lump = .13 * math.sin(u * 6 / a + seed) * math.cos(v * 5 / c + 2 * seed) + .09 * math.sin(y * 7 / b + u * 3 / a)
                for turn, tip in dents:
                    far = math.dist((u / a, y / b, v / c), (math.cos(turn) * math.cos(tip), math.sin(tip), math.sin(turn) * math.cos(tip)))
                    lump -= .3 * max(0, 1 - (far / .55) ** 2)
                if off <= 1 + lump:
                    out[cx + x, cy + y, cz + z] = kind
    return out


def station(at):
    """A turning station: a wheel on four spokes, a hub with a docking tower, two wings of sun panels."""
    cx, cy, cz = at
    out = {}
    for x in range(-22, 22):
        for z in range(-22, 22):
            off, turn = math.hypot(x + .5, z + .5), math.atan2(z + .5, x + .5)
            for y in range(-3, 4):
                tube = math.hypot(off - 18, y)
                if tube <= 3.2:
                    window = abs(y) <= 0 and tube > 2.3 and int((turn + math.pi) * 9) % 3
                    out[x, y, z] = "window" if window else "orange" if int((turn + math.pi + .2) / (math.pi / 2)) != int((turn + math.pi - .2) / (math.pi / 2)) else "hull"
            if off < 18 and min(abs(x + .5), abs(z + .5)) < 1.6:
                for y in (-1, 0, 1):
                    out.setdefault((x, y, z), "steel")
            for y in range(-9, 13):
                reach = 5.2 if -4 <= y <= 4 else 3.6 if -7 <= y <= 8 else 1.6
                if off <= reach:
                    out[x, y, z] = "lamp" if y == 9 else "window" if y in (6, 7) and off > 2.6 else "orange" if y in (-4, 4) else "steel" if y > 8 or y < -7 else "hull"
    for side in (-1, 1):
        for z in range(22, 52):
            for x in (-1, 0):
                out[x, 0, z if side > 0 else -z - 1] = "steel"
            if z > 25 and (z - 26) % 13 < 11:
                for x in range(-9, 9):
                    if abs(x + .5) > 1.5:
                        out[x, 0, z if side > 0 else -z - 1] = "steel" if (z - 26) % 13 in (0, 10) or x in (-9, 8) else "panel"
    return {(cx + x, cy + y, cz + z): name for (x, y, z), name in out.items()}


def planet(at, reach=12):
    """A striped giant with a tilted ring."""
    cx, cy, cz = at
    out = {}
    for x in range(-24, 24):
        for z in range(-24, 24):
            for y in range(-reach, reach):
                off = math.sqrt((x + .5) ** 2 + (y + .5) ** 2 + (z + .5) ** 2)
                if off <= reach:
                    band = y + .5 + (x + .5) * .18 + math.sin((x + z) / 5)
                    out[x, y, z] = ("cream", "amber", "cream", "rust", "sand", "amber", "sand")[math.floor(band / 2.4) % 7]
            far = math.hypot(x + .5, z + .5)
            if reach + 3 < far <= 23:
                out[x, math.floor((x + .5) * .3), z] = "sand" if far < 18 else "steel" if far < 19 else "cream"
    return {(cx + x, cy + y, cz + z): name for (x, y, z), name in out.items()}
