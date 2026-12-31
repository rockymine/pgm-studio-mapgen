"""What Coralline builds block by block: corals, weed, a wreck, a shell to wake in and a sunken shrine as recipes, and the creatures of the sea as models of blocks."""
import math
import random

PINK, MAGENTA, ORANGE, YELLOW, RED, PURPLE, CYAN, BLUE, LIME = ((159, n) for n in (6, 2, 1, 4, 14, 10, 9, 3, 5))
WHITE, BLACK, BRICK, DARK, PRISM, LAMP = (159, 0), (159, 15), (168, 1), (168, 2), (168, 0), (169, 0)
WEED, KELP, SPONGE, QUARTZ, IRON = (18, 7), (18, 5), (19, 0), (155, 0), (42, 0)
OAK, SPRUCE, PLANK, OLD, FENCE, CHEST = (17, 0), (17, 1), (5, 1), (5, 5), (188, 0), (54, 3)
SAND, SMOOTH = (12, 0), (24, 2)
PANE = lambda colour: (160, colour)
WOOL, QUARTZ_SLAB, QUARTZ_SLAB_UP, BEACON = (35, 0), (44, 7), (44, 15), (138, 0)
STAIR, DARK_STAIR, PLANK_SLAB, OLD_SLAB = 134, 164, (126, 1), (126, 5)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down
PANE_OF = {PINK: 6, MAGENTA: 2, ORANGE: 1, YELLOW: 4, RED: 14, PURPLE: 10, CYAN: 9, BLUE: 3, LIME: 5, WHITE: 0}


class Recipe(dict):
    """A recipe of blocks, and the kind of the piece built from it."""

    def __init__(self, piece, parts):
        super().__init__(kind="blocks", parts=parts)
        self.piece = piece

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"    # the heads of the authors


def with_heads(built, turn, *spots):
    """A recipe with the studio's head at each spot, over the block that carries the map's name."""
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in spots], "contents": [{"at": list(at), "head": STUDIO, "turn": turn} for at in spots]})
    return built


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
    polyps = {(x, y + 1, z): PANE(PANE_OF[tip]) for x, y, z in tips if (x, y + 1, z) not in stalk | tips}
    return recipe("object", polyps=polyps, stalk=stalk, tips=tips)


def brain(main, groove, reach):
    """A round coral with winding grooves."""
    out = {}
    span = math.ceil(reach)
    for x in range(-span, span + 1):
        for y in range(0, span + 1):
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
    fringe = {(x, y - 1, z): PANE(PANE_OF[under]) for x, y, z in plate if (x + z) % 2 == 0 and (x, y - 1, z) not in stalk and not all((x + a, y, z + b) in plate for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return recipe("object", fringe=fringe, stalk=stalk, plate=plate)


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
                out[x, y + 1, 0] = vein if abs(math.sin(turn * 5)) < .3 else PANE(PANE_OF[main])
    for x in range(-reach, reach + 1):
        for y in range(4, reach * 2):
            if (x * 2 + y * 3) % 7 == 0 and (x, y, 0) in out and (x, y + 1, 0) in out and (x + 1, y, 0) in out and (x - 1, y, 0) in out:
                del out[x, y, 0]
    return recipe("object", fan=out)


def weed(seed, stems, low, high, reach=3):
    """Weed: stems of leaves that sway, with a blade at the side here and there, and blades of glass round their feet."""
    draw, out, blades = random.Random(seed), {}, {}
    for n in range(stems):
        x, z = (0, 0) if n == 0 else (draw.randint(-reach, reach), draw.randint(-reach, reach))
        tall, turn, block = draw.randint(low, high), draw.random() * 6, WEED if n % 3 else KELP
        px = x
        for y in range(tall):
            at = x + round(1.1 * math.sin(y / 2.6 + turn) - 1.1 * math.sin(turn))
            for a in range(min(px, at), max(px, at) + 1):
                out[a, y, z] = block
            if y > 1 and y % 3 == n % 3:
                out[at, y, z + (1 if y % 2 else -1)] = block
            px = at
    for n in range(stems):
        x, z = draw.randint(-reach, reach), draw.randint(-reach, reach)
        blades |= {(x, y, z): PANE(13) for y in range(draw.randint(1, 3))}
    return recipe("object", blades=blades, weed=out)


def grass(seed, count=6, reach=2):
    """Sea grass: single blades of green glass, one to four high, that never touch, and a low tuft of leaves in their middle."""
    draw, out = random.Random(seed), {(0, 0, 0): WEED if seed % 2 else KELP}
    spots = [(x, z) for x in range(-reach, reach + 1) for z in range(-reach, reach + 1) if (x + z) % 2 == 0 and (x or z)]
    for n, (x, z) in enumerate(draw.sample(spots, count)):
        out |= {(x, y, z): PANE(13 if n % 4 else 5) for y in range(draw.randint(1, 4))}
    return recipe("object", grass=out)


def anemone(foot, arms, seed):
    """An anemone: a round foot with arms of glass."""
    draw = random.Random(seed)
    base = {(x, 0, z): foot for x in range(-1, 2) for z in range(-1, 2) if abs(x) + abs(z) < 2}
    return recipe("object", foot=base, arms={(x, y, z): PANE(PANE_OF[arms]) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)) for y in range(1, 1 + draw.randint(1, 2))})


def found(head, turn):
    """One small creature on the sand: a head from the database."""
    made = recipe("object", body={(0, 0, 0): (144, 1)})
    made["parts"][0]["contents"] = [{"at": [0, 0, 0], "head": head, "turn": turn}]
    return made


STARFISH, VIOLET_STARFISH = "3636ffc6c34e9a35ed7597d5ca484e0509b485fbb5d190980733b8996dbe8323", "4e9bd8c46d68a51d62fd245ea1d8758b9ff05456b1dda05afd05fe6e1a070e02"      # 39678 and 39677 on headdb.net
CRAB, URCHIN, CONCH = ("8d2ab5df4fd5a9be293d49c6da94cbd42139d2b587aeb911d19a0c8f0d9c6c8f", "82cd914a30e64e30280330f885a85dc79834ef07ecdc8d3acc4789a8bd090a7a",      # 103268, 39681
                       "9e9dc31a56c575b32f61f5b898871f7a05ac7609adb3ffd1a37cb877e5acc2")                                                                            # 11432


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
    """An anchor stuck in the sand by one fluke, of dark metal gone to rust, with a run of chain. Players cannot take iron from it."""
    metal, chain = {}, {}
    metal |= {(0, y, 0): PLATE for y in range(12)} | {(x, 9, 0): RUST if abs(x) == 3 else PLATE for x in range(-3, 4)}
    for x in range(-5, 6):
        y = round((x / 5) ** 2 * 3.4)
        for b in range(y, y + (1 if abs(x) < 3 else 2)):
            metal[x, b, 0] = RUST if (x + b) % 4 == 0 else PLATE
    for s in (-1, 1):
        metal |= {(s * 5, 5, 0): PLATE, (s * 4, 5, 0): (109, (EAST if s > 0 else WEST)), (s * 6, 4, 0): PLATE, (s * 6, 3, 0): (109, (WEST if s > 0 else EAST) + 4), (s * 6, 5, 0): WALL}
    metal |= {(x, y, 0): PLATE for x, y in ((-1, 12), (1, 12), (-1, 13), (1, 13), (0, 14))} | {(-1, 14, 0): (109, EAST), (1, 14, 0): (109, WEST), (-1, 11, 0): (109, EAST + 4), (1, 11, 0): (109, WEST + 4)}
    for n, (x, y, z) in enumerate(((0, 13, 1), (0, 12, 1), (0, 11, 1), (0, 10, 1), (0, 9, 1), (0, 8, 1), (0, 7, 1), (0, 6, 1))):
        chain[x, y, z] = BARS
    return recipe("object", chain=chain, anchor=metal, growth={(1, 5, 0): WEED, (1, 4, 0): WEED, (-1, 7, 0): ORANGE, (-1, 8, 0): PANE(1)})


PLATE, RUST, WALL, BARS = (159, 9), (159, 12), (139, 0), (101, 0)


def wreck():
    """A ship that broke in two and settled upright on the sand, its bow toward -z. It runs along z, with a way through the break.

    The hull rounds under by stairs turned head down, the rail is a fence, and the deck is laid in slabs with holes in it."""
    hull, wale, ribs, deck, rail, mast, sail, cabin, growth = {}, {}, {}, {}, {}, {}, {}, {}, {}
    draw = random.Random(4)

    def half(z):
        """How far the side stands from the middle at the height of the deck."""
        return 5 if -6 <= z <= 10 else 4 if z > 10 else max(0, round(5 * math.sqrt(max(0, 1 - ((-6 - z) / 9.2) ** 2))))

    TALL = 5                                                                                # the course of the deck
    under = (3, 1, 0, 0, 0, 0)                                                              # how much narrower each course is than the deck
    for z in range(-15, 16):
        if -3 <= z <= 2:                                                                    # the break: a few ribs stand in it
            continue
        wide, near = half(z), min(abs(z + 3.5), abs(z - 2.5))
        top = TALL + (1 if z < -10 else 0) - (draw.randint(1, 3) if near < 1 else draw.randint(0, 1) if near < 2 else 0)
        for y in range(top + 1):
            side = max(0, wide - under[min(y, 5)])
            wider = max(0, wide - under[min(y + 1, 5)])
            if y == 0:
                hull |= {(x, 0, z): OLD if x == 0 else PLANK for x in range(-side, side + 1)}
            for s in (-1, 1):
                hull[s * side, y, z] = OLD if y in (3,) else PLANK
                if wider > side:
                    for x in range(side + 1, wider + 1):
                        wale[s * x, y, z] = (STAIR, (WEST if s > 0 else EAST) + 4)
                if half(z) > half(z - 1) and z < -5:                                        # the bow closes from step to step
                    for x in range(max(0, half(z - 1) - under[min(y, 5)]), side):
                        hull[s * x, y, z] = OLD if y == 3 else PLANK
            if z % 4 == 0 and 0 < y < top and side > 1:
                ribs[side - 1, y, z] = ribs[1 - side, y, z] = OAK
        if top < TALL:
            continue
        for s in (-1, 1):
            wale[s * wide, top + 1, z] = OLD_SLAB if wide else OLD
            if wide > 1 and draw.random() < .85:
                rail[s * wide, top + 1, z] = FENCE
        if not (4 <= z <= 7):                                                               # the hatch over the hold
            for x in range(-wide + 1, wide):
                if draw.random() < .93:
                    deck[x, TALL, z] = (126, 13) if x % 3 else (126, 9)
    cargo = {(x, y, z): IRON for x in (-1, 0, 1) for y in (1, 2) for z in (4, 5, 6) if not (y == 2 and x == 1 and z != 5)}      # the hold carries iron, and crates beside it
    cargo |= {(x, y, z): PLANK for x, y, z in ((-2, 1, 8), (-1, 1, 8), (-2, 2, 8), (2, 1, 8))} | {(2, 2, 8): PLANK_SLAB, (-1, 2, 8): PLANK_SLAB}
    for z in range(9, 16):                                                                  # the cabin on the stern, with panes in its back wall and sides
        wide = half(z)
        for y in range(6, 10):
            for s in (-1, 1):
                cabin[s * wide, y, z] = LOG if z in (9, 15) else PANE(9) if y in (7, 8) and z in (11, 13) else OLD if y == 6 else PLANK
            if z == 15:
                for x in range(-wide + 1, wide):
                    cabin[x, y, z] = PANE(4) if y in (7, 8) and x % 2 else OLD if y == 6 else PLANK
            if z == 9:
                for x in range(-wide + 1, wide):
                    if not (abs(x) < 2 and y < 9):
                        cabin[x, y, z] = PLANK
        for x in range(-wide, wide + 1):
            if draw.random() < .92:
                cabin[x, 10, z] = OLD_SLAB if abs(x) == wide or z in (9, 15) else PLANK_SLAB
        rail |= {(s * wide, 11, z): FENCE for s in (-1, 1) if z % 3 == 0 and (s * wide, 10, z) in cabin}
    for z in range(3, 16):                                                                  # the stern closes
        if z == 15:
            for y in range(TALL + 1):
                side = max(0, half(z) - under[y])
                hull |= {(x, y, z): OLD if y == 3 else PLANK for x in range(-side, side + 1)}
    for x, y, z in ((0, 6, -15), (0, 7, -16), (0, 7, -17), (0, 8, -18), (0, 8, -19)):       # the bowsprit
        mast[x, y, z] = LYING_Z
    for y in range(1, 17):                                                                  # the mast with its yard, a nest and what is left of a sail
        mast[0, y, -8] = OAK if y < 12 else FENCE
    for x in range(-5, 6):
        mast[x, 11, -8] = (17, 4) if x else OAK
    for x in range(-1, 2):
        for z in range(-9, -6):
            if (x, z) != (0, -8):
                mast[x, 14, z] = PLANK_SLAB
    for x in range(-5, 6):
        for y in range(10, 10 - (6 if x < -2 else 4 if x < 1 else 5) + draw.randint(0, 2), -1):
            if x and draw.random() < .9:
                sail[x, y, -8] = PANE(0) if (x + y) % 5 == 0 else WOOL if y > 7 or x % 2 else PANE(0)
    mast |= {(0, y, 12): OAK if y < 15 else FENCE for y in range(11, 17)}
    for x, y, z, block in ((6, 3, 6, ORANGE), (6, 4, 6, ORANGE), (6, 5, 6, PANE(1)), (-6, 3, -7, YELLOW), (-6, 4, -7, PANE(4)), (-6, 4, 11, PINK), (-6, 3, 11, PINK), (-6, 5, 11, PANE(6)), (1, 11, 11, WEED), (1, 12, 11, WEED)):
        growth[x, y, z] = block
    return recipe("object", growth=growth, cargo=cargo, ribs=ribs, sail=sail, rail=rail, deck=deck, wale=wale, cabin=cabin, hull=hull, mast=mast)


LYING_Z, LOG = (17, 9), (17, 1)


def shell():
    """The scallop a team wakes in, 15 wide: ribs run from the hinge at the back over the open floor toward -z. White ribs stand half a block proud, and
    the bands between them are wool, which the spec paints in the team's colour."""
    bands, ribs, proud, rim, lights = {}, {}, {}, {}, {}

    def held(x, y, z, thick=.17):
        a, b, c = x / 7.6, y / 9.4, (z - 5.4) / 11.6
        off = math.sqrt(a * a + b * b + c * c)
        return c <= .06 and 1 - thick < off <= 1.0

    def white(x, y):
        return math.cos(math.atan2(x, max(.001, y + .6)) * 10) > -.05

    for x in range(-7, 8):
        for y in range(0, 11):
            for z in range(-7, 7):
                if held(x, y, z) and not (abs(x) < 4 and z < 1 and y < 5):
                    (ribs if white(x, y) else bands)[x, y, z] = QUARTZ if white(x, y) else WOOL
    for x in range(-7, 8):                                                                  # the back wall, a second shell standing up
        for y in range(0, 10):
            if (x / 7.4) ** 2 + (y / 9.6) ** 2 <= 1:
                rim[x, y, 6] = QUARTZ if white(x, y) else WOOL
    solid = bands | ribs | rim
    for x, y, z in ribs:
        if (x, y + 1, z) not in solid:
            proud[x, y + 1, z] = QUARTZ_SLAB
    lights = {(x, 0, 5): LAMP for x in (-5, 5)}
    return recipe("house", proud=proud, bands=bands, ribs=ribs, back=rim, lights=lights)


def spawn_pad():
    """Three by three in the floor: a beacon to wake on, and wool in the team's colour round it."""
    return recipe("object", beacon={(0, 0, 0): BEACON}, wool={(x, 0, z): WOOL for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z})


def star():
    """What hangs over the wool: a starfish in the wool's colour, its arms thick at the root, with pale knobs along them."""
    body, knobs, middle = {}, {}, {}
    for x in range(-9, 10):
        for y in range(-9, 10):
            far, turn = math.hypot(x, y), (math.atan2(x, y) / math.tau * 5 + .5) % 1 - .5
            if far <= 8.8 and far * abs(math.sin(turn * math.tau / 5)) <= max(1.05, 3.1 - far * .24):
                for z in ((-1, 0, 1) if far < 3.2 else (0,)):
                    body[x, y, z] = WOOL
    for n in range(5):
        for far in (3.4, 5.4):
            x, y = round(far * math.sin(math.tau * n / 5)), round(far * math.cos(math.tau * n / 5))
            for z in (-1, 1):
                knobs[x, y, z] = QUARTZ
    for z in (-2, 2):
        middle[0, 0, z] = QUARTZ
    return recipe("object", body=body, knobs=knobs, middle=middle)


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
    floor, frame, growth = ({(x, y, z - 1): block for (x, y, z), block in part.items()} for part in (floor, frame, growth))      # the point lies one block behind the middle
    return with_heads(recipe("object", floor=floor, frame=frame, growth=growth), 180, (-3, 2, -5), (2, 2, -5))


ALL = {
    "howdah": howdah(),
    "staghorn-pink": staghorn(PINK, WHITE, 1), "staghorn-orange": staghorn(ORANGE, YELLOW, 2, 6, 7), "staghorn-purple": staghorn(PURPLE, PINK, 3, 5, 8), "staghorn-red": staghorn(RED, ORANGE, 5, 4, 5),
    "brain-yellow": brain(YELLOW, ORANGE, 3.4), "brain-pink": brain(PINK, MAGENTA, 2.6), "brain-lime": brain(LIME, YELLOW, 2.3),
    "table-magenta": table(MAGENTA, PURPLE, 4.6, 5), "table-orange": table(ORANGE, RED, 3.8, 4), "table-blue": table(BLUE, CYAN, 4.2, 6),
    "tubes-purple": tubes(PURPLE, BLACK, 4), "tubes-yellow": tubes(YELLOW, BLACK, 8, 4), "tubes-blue": tubes(BLUE, BLACK, 6),
    "fan-magenta": fan(MAGENTA, PURPLE, 5), "fan-red": fan(RED, MAGENTA, 4),
    "weed-tall": weed(2, 6, 8, 14), "weed-mid": weed(5, 5, 5, 9), "weed-low": weed(7, 5, 2, 4),
    **{f"grass-{n}": grass(n, 5 + n) for n in range(4)}, "anemone-pink": anemone(PURPLE, PINK, 1), "anemone-lime": anemone(MAGENTA, LIME, 2), "anemone-white": anemone(ORANGE, WHITE, 3),
    "starfish": found(STARFISH, 45), "starfish-violet": found(VIOLET_STARFISH, 67.5), "crab": found(CRAB, 202.5), "urchin": found(URCHIN, 0), "conch": found(CONCH, 112.5),
    "spawn-pad": spawn_pad(), "star": star(),
    "sponge": sponge(), "clam": clam(), "anchor": anchor(), "wreck": wreck(), "shell": shell(), "shrine": shrine(), "arch": arch(MAGENTA, PINK),
}


# ---------------------------------------------------------------- creatures that float: {(x, y, z): material name}

def posed(shape, yaw, span, pitch=0):
    """The blocks of a creature about its middle. `shape` answers for a place `u` toward its nose, `v` up and `w` to its side; `yaw` turns the nose from +x toward +z."""
    out, turn, tip = {}, math.radians(yaw), math.radians(pitch)
    for x in range(-span, span + 1):
        for y in range(-span, span + 1):
            for z in range(-span, span + 1):
                along, w = x * math.cos(turn) + z * math.sin(turn), -x * math.sin(turn) + z * math.cos(turn)
                u, v = along * math.cos(tip) + y * math.sin(tip), -along * math.sin(tip) + y * math.cos(tip)
                block = shape(u, v, w)
                if block:
                    out[x, y, z] = block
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
    if abs(w) == 2 and v in (0, 1) and u in (11, 12):                                      # an eye on each side, its pupil ahead
        return "black" if u == 12 else "eye"
    if ((u - 10.7) / 3.6) ** 2 + (v / 2.4) ** 2 + (w / 2.5) ** 2 <= 1:
        return "skin"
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


def jelly(reach, seed, skin):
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
    return out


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
