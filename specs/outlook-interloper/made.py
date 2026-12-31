"""What Interloper builds block by block: a lander, a research station with its dish, a satellite at the end of its beam, a power house, a rocket, planets and drifting rocks."""
import math

WHITE, IRON, QUARTZ, DARK, ORANGE, YELLOW, GREY = (159, 0), (43, 8), (155, 0), (159, 15), (159, 1), (159, 4), (159, 9)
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
    seen, rows, wool = set(), [], []                                                    # wool wears the team's colour, as a part of its own
    for name, blocks in reversed(list(parts.items())):
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items()) if block != WOOL]})
        wool += [[*place, *WOOL] for place, block in sorted(kept.items()) if block == WOOL]
    return Recipe(label, [part for part in (*reversed(rows), {"name": "team", "blocks": wool}) if part["blocks"]])


def fill(x0, x1, y0, y1, z0, z1, block):
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


def disc(reach, y, block, inner=-1.0, even=True):
    """The blocks of a ring about a block edge, or about a block where `even` is false."""
    shift, span = .5 if even else 0, math.ceil(reach) + 1
    return {(x, y, z): block for x in range(-span, span + 1) for z in range(-span, span + 1) if inner < math.hypot(x + shift, z + shift) <= reach}


def grain(*at):
    value = math.sin(sum(part * by for part, by in zip(at, (12.9898, 78.233, 37.719)))) * 43758.5453
    return value - math.floor(value)


def greenhouse():
    """A glass dome with beds of wheat, carrots and melons on both sides of a path, open toward -z. Its floor lies in y 0."""
    ribs, glass, floor, garden, foot = {}, {}, {}, {}, {}
    foot.update(ring(6.6, 0, POLISHED, 5.6))
    foot.update(ring(6.6, 1, QUARTZ, 5.6))
    for x, _, z in ring(5.6, 0, 0):
        floor[x, 0, z] = STEEL if abs(x) < 2 else (60, 7) if x % 2 or abs(x) > 4 else SOIL
        if abs(x) > 1:
            garden[x, 1, z] = (59, 7) if x in (-3, 3) else (141, 7) if x in (-5, 5) else (103, 0) if z % 4 == 0 else (18, 4)
    for x in (-2, 2):
        for z in range(-5, 6):
            if (x, 1, z) in garden:
                garden[x, 1, z] = SLAB if z % 5 else LAMP
    for y in range(2, 9):
        for x in range(-7, 8):
            for z in range(-7, 8):
                if 5.75 < math.sqrt(x * x + (y - 1.4) ** 2 * 1.1 + z * z) <= 6.75:
                    if not x or not z or y == 5:
                        ribs[x, y, z] = QUARTZ
                    else:
                        glass[x, y, z] = GLASS
    for held in (ribs, glass, foot, garden):
        for x, y, z in list(held):
            if z < -4 and abs(x) < 2 and 0 < y < 4:
                del held[x, y, z]
    for x in (-2, 2):
        for y in (1, 2, 3):
            ribs[x, y, -6] = PILLAR
            glass.pop((x, y, -6), None)
    ribs.update({(-1, 4, -6): QUARTZ, (0, 4, -6): QUARTZ, (1, 4, -6): QUARTZ, (0, 8, 0): SLAB})
    return recipe("object", floor=floor, garden=garden, foot=foot, glass=glass, ribs=ribs)


def drill():
    """A drill rig over its hole: four legs on wide feet, two decks with rails, a drill with a pointed bit, and the ore it brought up."""
    legs, braces, deck, mast, spoil = {}, {}, {}, {}, {}
    for x in (-4, 4):
        for z in (-4, 4):
            legs.update({(x, y, z): YELLOW if y % 4 < 2 else DARK for y in range(1, 13)})
            legs[x, 0, z] = STEEL
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                legs[x + dx, 0, z + dz] = stair(toward_middle(-dx, -dz) ^ 1)
    for y in (6, 12):
        for n in range(-3, 4):
            for a, b in ((n, -4), (n, 4), (-4, n), (4, n)):
                braces[a, y, b] = STEEL
                if y == 6 or abs(n) == 3:
                    braces[a, y + 1, b] = BARS
        for x in range(-3, 4):
            for z in range(-3, 4):
                if y == 6 and max(abs(x), abs(z)) > 1:
                    deck[x, y, z] = SLAB_TOP
                elif y == 12 and (not x or not z):
                    deck[x, y, z] = POLISHED
    for n, y in ((3, 5), (2, 5), (3, 4)):                                               # knees under the lower deck
        for a, b in ((n, -4), (-n, -4), (n, 4), (-n, 4), (-4, n), (-4, -n), (4, n), (4, -n)):
            braces.setdefault((a, y, b), BARS)
    for y in range(1, 17):
        reach = 0 if y == 1 else 1
        for x in range(-reach, reach + 1):
            for z in range(-reach, reach + 1):
                if y > 2 and not (x and z):
                    mast[x, y, z] = ORANGE if y in (13, 14) else (DARK if (y + x + z) % 3 == 0 else STEEL) if y < 6 else STEEL
                elif not x and not z:
                    mast[x, y, z] = DARK
    mast.update({(-1, 2, 0): stair(EAST, True), (1, 2, 0): stair(WEST, True), (0, 2, -1): stair(SOUTH, True), (0, 2, 1): stair(NORTH, True), (0, 17, 0): (152, 0)})
    for n in range(5):                                                                  # a ladder up to the lower deck
        braces[3, n + 1, -3] = STEEL
    for n in range(6):
        braces[2, n + 1, -3] = (65, 4)
    deck.pop((2, 6, -3), None)
    for x in range(6, 10):                                                              # the heap beside it
        for z in range(-2, 3):
            high = 3 - max(abs(x - 7.5), abs(z)) - .6 * grain(x, z, 3)
            for y in range(0, max(1, round(high)) if high > .3 else 0):
                spoil[x, y, z] = (15, 0) if grain(x, y, z) > .55 else UMBER
    return recipe("object", legs=legs, braces=braces, deck=deck, mast=mast, spoil=spoil)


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


AIM = (-90, 45)                                                                        # where the dish looks: its yaw and its pitch
DISH, REACH = (0, 22, 0), 66                                                            # the middle of its bowl over the station's foot, and how far off the satellite hangs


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
            if 0 <= t <= 1 and math.hypot(v - b * (1 - t), w - a * (1 - t)) <= 1:
                return IRON
        return None
    return shape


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


STEEL, PILLAR, POLISHED, WOOL = (43, 8), (155, 2), (1, 6), (35, 14)
SLAB, SLAB_TOP, SMOOTH_SLAB = (44, 7), (44, 15), (44, 0)
PANE, DARK_PANE = (160, 3), (160, 15)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                   # what a stair climbs toward; 4 more hangs it upside down


def stair(toward, hung=False, block=156):
    return (block, toward + (4 if hung else 0))


def room(x0, x1, z0, z1, high, windows=(), doors=(), storey=None):
    """A square room on the deck, its walls in y 1 to `high`: pillars at the corners, a foot, a band in the team's colour, a cornice of hung stairs and a flat roof.
    A window is (side, along, low, wide, tall) and a door (side, along), both centred on `along`."""
    walls, trim, glass, roof = {}, {}, {}, {}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                corner = x in (x0, x1) and z in (z0, z1)
                for y in range(1, high + 1):
                    walls[x, y, z] = PILLAR if corner else POLISHED if y == 1 else WOOL if y == high else QUARTZ
                roof[x, high + 1, z] = POLISHED
            else:
                roof[x, high + 1, z] = STEEL
    for x in range(x0 - 1, x1 + 2):
        for z, toward in ((z0 - 1, SOUTH), (z1 + 1, NORTH)):
            trim[x, high + 1, z] = stair(toward, True)
    for z in range(z0, z1 + 1):
        for x, toward in ((x0 - 1, EAST), (x1 + 1, WEST)):
            trim[x, high + 1, z] = stair(toward, True)
    side = {"n": lambda a: (a, z0), "s": lambda a: (a, z1), "w": lambda a: (x0, a), "e": lambda a: (x1, a)}
    for face, along, low, wide, tall in windows:
        for n in range(-(wide // 2), wide // 2 + 1):
            x, z = side[face](along + n)
            for y in range(low, low + tall):
                walls.pop((x, y, z), None)
                glass[x, y, z] = PANE
    for face, along in doors:
        for n in (-1, 0, 1):
            x, z = side[face](along + n)
            for y in (1, 2, 3):
                walls.pop((x, y, z), None)
        across = face in "ns"
        for n, toward in ((-1, WEST if across else NORTH), (1, EAST if across else SOUTH)):                       # the lintel is rounded
            x, z = side[face](along + n)
            glass[x, 3, z] = stair(toward, True)
    if storey:
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1):
                roof[x, storey, z] = STEEL
    return walls, trim, glass, roof


CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"    # the heads of the authors
SCREEN = "b407423994ad63a929ff5e6fe677c56d22fa7bc46da83bcc415d52701c601e81"              # head 118170, "Monitor", of headdb.net
BASE = (42, 76)                                                                         # the place the deck and all that stands on it is measured from
DECK = (14, 68, 67, 84)
LEGS = [(x, z) for x in (15, 28, 41, 54, 66) for z in (69, 83)]


def base(under):
    """The research base on its deck, one composition along the line z = 76: power house, passage, lab, tower with the dish, store. `under` gives the air below the deck at each leg."""
    walls, trim, glass, roof, inside, frame, solar, tanks, screens = ({} for _ in range(9))
    for made in (
        room(17, 27, 72, 80, 5, [("n", 19, 3, 1, 2), ("n", 25, 3, 1, 2), ("s", 19, 3, 1, 2), ("s", 25, 3, 1, 2)], [("n", 22), ("s", 22), ("w", 76)]),
        room(60, 66, 73, 79, 5, [("n", 63, 2, 3, 2), ("s", 63, 2, 3, 2), ("e", 76, 2, 3, 2)]),
        room(38, 52, 72, 80, 6, [(face, at, 2, 3, 3) for face in "ns" for at in (41, 49)], [("n", 45), ("s", 45)]),
        room(52, 60, 71, 81, 13, [(face, 56, 9, 5, 2) for face in "ns"] + [(face, 76, 9, 5, 2) for face in "we"], [("n", 56), ("s", 56)], storey=7),
    ):
        for whole, part in zip((walls, trim, glass, roof), made):
            whole.update(part)
    inner = [(x, z) for x0, x1, z0, z1 in ((18, 26, 73, 79), (61, 65, 74, 78), (39, 51, 73, 79), (53, 59, 72, 80)) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
    for held in (trim, walls, glass, roof):                                             # a cornice does not run on through the room next to it
        for (x, y, z) in list(held):
            tower = 52 < x < 60 and 71 < z < 81
            if (x, z) in inner and held in (trim,) and y < 13 or tower and y not in (7, 14) and held is not glass and (x, z) in inner:
                del held[x, y, z]
    for x in (52, 60):                                                                  # the ways between the rooms
        for z in (75, 76, 77):
            for y in (1, 2, 3):
                walls.pop((x, y, z), None)
    for x in (52, 60):
        for y in range(1, 14):
            for z in range(72, 81):
                if (x, y, z) not in glass and not (y < 4 and 74 < z < 78):
                    walls[x, y, z] = POLISHED if y == 1 else WOOL if y == 13 else QUARTZ
    # the passage from the power house to the lab: ribs of quartz, panes between them
    for x in range(28, 38):
        rib = x in (28, 31, 34, 37)
        for z, toward in ((74, NORTH), (78, SOUTH)):
            walls[x, 1, z] = POLISHED
            for y in (2, 3):
                (walls if rib else glass)[x, y, z] = QUARTZ if rib else PANE
            roof[x, 4, z] = stair(SOUTH if z == 74 else NORTH)
        for z in (75, 76, 77):
            roof[x, 4, z] = QUARTZ if rib else (95, 3)
    for x in (27, 38):
        for z in (75, 76, 77):
            for y in (1, 2, 3):
                walls.pop((x, y, z), None), glass.pop((x, y, z), None)
    trim = {at: block for at, block in trim.items() if not (27 < at[0] < 38 and 73 < at[2] < 79 and at[1] < 5)}
    # the lab: benches along both walls with screens and chairs, lamps under the roof
    for x in (40, 41, 42, 48, 49, 50):
        for z, back in ((73, NORTH), (79, SOUTH)):
            inside[x, 1, z] = stair(back, True)
            if x in (41, 49):
                screens[x, 2, z] = (144, 1)
                inside[x, 1, z + (1 if z == 73 else -1)] = stair(SOUTH if back == NORTH else NORTH, block=164)          # the back of the chair away from the bench
    for x in (42, 48):
        inside[x, 6, 76] = LAMP
    inside[56, 6, 76], inside[56, 13, 73], inside[22, 5, 76], inside[63, 5, 76] = LAMP, LAMP, LAMP, LAMP
    # the tower: a ladder in the south east corner through both storeys to the roof
    for y in range(1, 15):
        inside[59, y, 80] = (65, 4)
        roof.pop((59, y, 80), None)
    for x, z in ((54, 72), (55, 72), (57, 72), (58, 72)):                               # the upper room looks out over the crater field
        inside[x, 8, z] = stair(NORTH, True)
    for x in range(52, 61):
        for z in range(71, 82):
            if x in (52, 60) or z in (71, 81):
                frame[x, 15, z] = QUARTZ if x in (52, 60) and z in (71, 81) else BARS
    # what lies ready: stacks of TNT between the chests
    for x, z in ((19, 73), (25, 73), (19, 79), (25, 79), (65, 75), (65, 77)):
        inside[x, 1, z] = TNT
        if x == 65:
            inside[x, 2, z] = TNT
    # the dish on its foot
    for x in range(54, 59):
        for z in range(74, 79):
            edge = max(abs(x - 56), abs(z - 76))
            frame[x, 15, z] = POLISHED if edge < 2 else stair(EAST if x == 54 else WEST if x == 58 else SOUTH if z == 74 else NORTH)
            if edge < 2:
                for y in (16, 17):
                    frame[x, y, z] = STEEL
    for y in (18, 19, 20):                                                              # the neck that carries the bowl
        for x, z in ((56, 76), (55, 76), (57, 76), (56, 75), (56, 77)):
            if y == 20 or (x, z) == (56, 76):
                frame[x, y, z] = PILLAR
    dish = posed(bowl(8.4), *AIM, 13, (56, DISH[1], 76))
    # the masts on the roof of the lab
    for y in range(8, 14):
        frame[41, y, 74] = BARS
    frame[41, 14, 74] = (152, 0)
    for x in (47, 48, 49):
        for z in (75, 76, 77):
            frame[x, 8, z] = SMOOTH_SLAB if (x, z) != (48, 76) else POLISHED
    # three tanks beside the passage, with a pipe to the power house
    for x in (30, 33, 36):
        for y in range(1, 5):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    corner = dx and dz
                    if y == 4:
                        tanks[x + dx, y, 82 + dz] = SLAB if dx or dz else QUARTZ
                    elif not corner:
                        tanks[x + dx, y, 82 + dz] = WOOL if y == 2 else QUARTZ
                    else:
                        tanks[x + dx, y, 82 + dz] = {(-1, -1): stair(EAST), (1, -1): stair(WEST), (-1, 1): stair(EAST), (1, 1): stair(WEST)}[dx, dz] if y == 3 else BARS
    for x in (25, 26, 27, 28):
        tanks[x, 1, 82] = PILLAR_X
    tanks[24, 1, 82] = POLISHED
    tanks[24, 1, 81] = PILLAR_Z
    # the girder of the sun panels: out of the south wall of the power house, over the rim, two pairs of wings
    for z in range(81, 111):
        tie = z % 3 == 0
        for x, y in ((21, 5), (23, 5), (21, 7), (23, 7)):
            solar[x, y, z] = QUARTZ if tie else SMOOTH_SLAB if y == 7 else SLAB_TOP
        for x, y in ((22, 5), (22, 7), (21, 6), (23, 6)):
            if tie:
                solar[x, y, z] = STEEL
            elif y == 6:
                solar[x, y, z] = BARS
    for x in (21, 23):                                                                  # its mast on the deck
        for y in range(1, 5):
            solar[x, y, 84] = PILLAR
    for middle in (95, 105):
        for side in (-1, 1):
            for n in range(2, 19):
                x = 22 + side * n
                if n < 4:
                    solar[x, 6, middle] = STEEL
                    continue
                for z in range(middle - 4, middle + 5):
                    rim = n in (4, 18) or abs(z - middle) == 4
                    solar[x, 6, z] = QUARTZ if rim or n == 11 or z == middle else PANEL
    for side in (-1, 1):
        solar[22 + side, 8, 110] = (152, 0) if side < 0 else LAMP
        solar[22 + side, 7, 110] = QUARTZ
    # legs and beams below the deck
    legs = {}
    for x, z in LEGS:
        for y in range(1, under[x, z] + 1):
            legs[x, -1 - y, z] = PILLAR
        for dx, dz, toward in ((-1, 0, EAST), (1, 0, WEST), (0, -1, SOUTH), (0, 1, NORTH)):
            if under[x, z] > 1:
                legs[x + dx, -2, z + dz] = stair(toward, True)
    parts = dict(legs=legs, walls=walls, trim=trim, glass=glass, roof=roof, inside=inside, frame=frame, solar=solar, tanks=tanks, dish=dish, screens=screens)
    built = recipe("object", **{name: {(x - BASE[0], y, z - BASE[1]): block for (x, y, z), block in part.items()} for name, part in parts.items()})
    next(part for part in built["parts"] if part["name"] == "screens")["contents"] = [{"at": [x - BASE[0], y, z - BASE[1]], "head": SCREEN, "turn": 0 if z < BASE[1] else 180} for x, y, z in sorted(screens)]
    return built


PILLAR_X, PILLAR_Z = (155, 3), (155, 4)


def flight(steps, wide):
    """A stair of quartz down toward -x, its top step beside the deck: a step, a hung step below it, and posts with lamps at its head."""
    treads, hung = {}, {}
    for n in range(steps):
        for z in range(-(wide // 2), wide // 2 + 1):
            treads[-n, -n, z] = stair(EAST)
            if n < steps - 1:
                hung[-n, -n - 1, z] = stair(WEST, True)
    return recipe("object", hung=hung, treads=treads)


def turned(blocks, how):
    """Blocks as a map (x, y, z) to block, turned a quarter `how` times from +x toward +z, stairs with them."""
    after = {EAST: SOUTH, SOUTH: WEST, WEST: NORTH, NORTH: EAST}
    for _ in range(how):
        blocks = {(-z, y, x): (block[0], after[block[1] % 4] + block[1] // 4 * 4) if block[0] in (156, 164, 109, 67) else block for (x, y, z), block in blocks.items()}
    return blocks


def together(bodies):
    """One recipe of many, each as (recipe, its place, its quarter turns)."""
    out = {}
    for body, (a, b, c), how in bodies:
        for part in body["parts"]:
            out.update({(x + a, y + b, z + c): block for (x, y, z), block in turned({tuple(row[:3]): tuple(row[3:]) for row in part["blocks"]}, how).items()})
    return recipe("object", bodies=out)


def ring(radius, y, block, inner=-1.0):
    return disc(radius, y, block, inner, even=False)


def toward_middle(x, z):
    return (EAST if x < 0 else WEST) if abs(x) >= abs(z) else (SOUTH if z < 0 else NORTH)


def lander():
    """The round capsule a team wakes in, 13 across, open toward -z: a drum with panes, a cone of steps, four sprung legs."""
    walls, glass, roof, mast, legs = {}, {}, {}, {}, {}
    drum = ring(6.3, 0, QUARTZ, 5.3)
    for y in range(1, 6):
        for x, _, z in drum:
            walls[x, y, z] = POLISHED if y == 1 else WOOL if y == 5 else QUARTZ
    for x, y, z in list(walls):
        if z < -3 and abs(x) < 2 and y < 4:
            del walls[x, y, z]
        elif y in (2, 3) and (abs(x) > 4 and abs(z) < 2 or z > 4 and abs(x) < 2):
            del walls[x, y, z]
            glass[x, y, z] = PANE
    for x in (-2, 2):
        for y in range(1, 5):
            for z in (-6,):
                walls[x, y, z] = PILLAR
    for y, reach in ((6, 6.3), (7, 5.2), (8, 4.1), (9, 3)):
        for x, _, z in ring(reach, 0, 0, reach - 1.35):
            roof[x, y, z] = stair(toward_middle(x, z))
            if (x, y - 1, z) not in walls and y > 6:
                roof[x, y - 1, z] = QUARTZ
    for x, _, z in ring(1.7, 0, 0):
        roof[x, 9, z] = LAMP if not x and not z else QUARTZ
        roof[x, 10, z] = SLAB
    for y in range(10, 15):
        mast[-1, y, 1] = BARS
    mast[-1, 15, 1] = (152, 0)
    for sx in (-1, 1):                                                                  # sprung legs on wide feet
        for sz in (-1, 1):
            legs[sx * 6, 3, sz * 4] = STEEL
            legs[sx * 7, 3, sz * 5] = stair(WEST if sx > 0 else EAST)
            legs[sx * 6, 3, sz * 5] = STEEL
            legs[sx * 7, 2, sz * 5] = legs[sx * 7, 1, sz * 5] = BARS
    legs = {at: block for at, block in legs.items() if at not in walls}
    return recipe("house", walls=walls, glass=glass, roof=roof, mast=mast, legs=legs)


def spawn_pad():
    """Three by three in the floor: a beacon to wake on, and wool in the team's colour round it."""
    return recipe("object", beacon={(0, 0, 0): (138, 0)}, wool={(x, 0, z): (35, 14) for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z})


def crystal():
    """The monument: a crystal of emerald, pointed at both ends."""
    body = {}
    for y, reach in enumerate((0, 1, 1.5, 2.3, 2.3, 2.3, 2.3, 2.3, 2.3, 1.5, 1, 0)):
        body.update(ring(reach + .05, y, (133, 0)))
    return recipe("monument", body=body)


def reactor():
    """The core: a round casing of obsidian about three courses of lava."""
    casing = {(x, y, z): (49, 0) for x in range(-2, 3) for y in range(5) for z in range(-2, 3) if (abs(x) == 2) + (abs(z) == 2) + (y in (0, 4)) == 1}
    return recipe("core", casing=casing, lava=fill(-1, 1, 1, 3, -1, 1, (11, 0)))


def cradle():
    """What holds the reactor: four ribs that lean in from a round foot, none of them at the casing."""
    foot, ribs = ring(5.6, 0, POLISHED, 4.6), {}
    for turn in range(4):
        one = {}
        for y in range(1, 8):
            one[-5, y, 0] = PILLAR
        one[-5, 8, 0] = stair(EAST)
        one[-4, 8, 0] = stair(WEST, True)
        one[-4, 9, 0] = SLAB
        one[-6, 1, 0] = stair(EAST)
        one[-5, 1, -1], one[-5, 1, 1] = stair(SOUTH), stair(NORTH)
        one[-4, 1, 0] = stair(WEST)
        one[-5, 5, 0] = LAMP
        ribs.update(turned(one, turn))
    return recipe("object", foot={at: block for at, block in foot.items()}, ribs=ribs)


def shards():
    """Crystals in the floor of a crater, needles of glass and panes."""
    needles = {}
    for x, z, high in ((0, 0, 5), (1, 0, 3), (0, 1, 3), (-1, 1, 1), (-2, -1, 3), (2, -2, 2), (2, 2, 1)):
        for y in range(high):
            needles[x, y, z] = (95, 9) if y < high - 2 else (95, 3)
        needles[x, high, z] = PANE
    return recipe("object", needles=needles)


def meteorite():
    """A dark stone that made its own crater, split, with a glowing heart and ore in it."""
    stone, heart, chips = {}, {}, {}
    for x in range(-3, 4):
        for y in range(0, 5):
            for z in range(-3, 4):
                off = (x / 3.2) ** 2 + ((y - 1) / 3) ** 2 + (z / 2.8) ** 2
                if off <= 1 and not (x == 0 and z < 1 and y > 1):
                    stone[x, y, z] = (15, 0) if grain(x, y, z) > .86 else (173, 0) if grain(z, x, y) > .7 else (159, 15)
    heart.update({(0, 1, -1): (89, 0), (0, 1, -2): (89, 0), (0, 2, -1): (95, 1), (0, 2, -2): (95, 1), (0, 1, 0): (89, 0)})
    for x, z in ((-5, 1), (4, 3), (-3, 4), (5, -2)):
        chips[x, 0, z] = (139, 0) if x > 0 else (159, 15)
    return recipe("object", stone=stone, heart=heart, chips=chips)


def probe():
    """An old probe that came down nose first: a bent hull, one broken wing of panels, a leaning aerial."""
    hull = {(x, y, z): QUARTZ if y % 2 else STEEL for x in (-1, 0, 1) for z in (-1, 0, 1) for y in range(0, 4) if not (x and z) or y < 1}
    hull.update({(0, 4, 0): SLAB, (-1, 3, 0): stair(EAST), (1, 3, 0): stair(WEST), (0, 3, -1): stair(SOUTH), (0, 3, 1): stair(NORTH)})
    wing = {(x, 2, z): QUARTZ if x == 5 or z else PANEL for x in range(2, 6) for z in (-1, 0, 1)}
    wing.update({(-3, 0, 2): PANEL, (-4, 0, 2): QUARTZ, (-3, 0, 3): SLAB, (5, 1, 1): BARS, (5, 0, 1): BARS})
    return recipe("object", hull=hull, wing=wing, aerial={(0, y, 0): BARS for y in range(5, 8)} | {(0, 4, 0): STEEL})


def rover():
    """A rover with a trailer of iron, its nose toward -z: six wheels on arms, a cab of panes, a mast with a dish."""
    body, wheels, load = {}, {}, {}
    for x in (-1, 0, 1):
        for z in range(-3, 3):
            body[x, 1, z] = STEEL if z not in (-3, 2) else stair(SOUTH if z < 0 else NORTH, True)
    for x in (-1, 0, 1):
        body[x, 2, -2] = stair(SOUTH)
        for z in (-1, 0):
            body[x, 2, z] = PANE if x else (160, 3)
            body[x, 3, z] = SLAB
        body[x, 2, 1] = WOOL
    body[0, 2, -1] = body[0, 2, 0] = None
    body[1, 3, 1] = body[1, 4, 1] = BARS
    body[1, 5, 1] = SMOOTH_SLAB
    for x in (-2, 2):
        for z in (-3, 0, 2):
            wheels[x, 0, z] = DARK
            wheels[x, 1, z] = (44, 8) if z else (44, 8)
    body[0, 1, 3] = body[0, 1, 4] = BARS                                                # the tow bar
    for x in (-1, 0, 1):
        for z in range(5, 9):
            load[x, 1, z] = SLAB_TOP
            if z in (6, 7):
                load[x, 2, z] = (42, 0)
    load[0, 3, 6] = load[0, 3, 7] = (42, 0)
    for z in (5, 8):
        for x in (-1, 1):
            load[x, 2, z] = BARS
    for x in (-2, 2):
        for z in (6, 7):
            wheels[x, 0, z] = DARK
    return recipe("object", body={at: b for at, b in body.items() if b}, wheels=wheels, load=load)


def crates():
    """Freight to hide behind: boxes with lids and corner posts, one open."""
    box, lids = {}, {}
    for x0, high in ((-3, 2), (1, 3)):
        for x in range(x0, x0 + 3):
            for z in (-1, 0, 1):
                for y in range(high):
                    post = x != x0 + 1 and z
                    box[x, y, z] = PILLAR if post else STEEL if y % 2 else WOOL
                lids[x, high, z] = SMOOTH_SLAB if x == x0 + 1 or not z else SLAB
    box[5, 0, 0], lids[5, 1, 0] = STEEL, SLAB
    return recipe("object", box=box, lids=lids)


def comet():
    """What hangs over a goal: a small comet in the team's colour, its tail of glass blown up and back."""
    head = {(x, y, z): WOOL for x in range(-2, 3) for y in range(-2, 3) for z in range(-2, 3) if x * x + y * y + z * z <= 6}
    tail = {}
    for n in range(2, 9):
        for x in (-1, 0, 1):
            for z in (-1, 0, 1):
                if n < 5 or n < 7 and not (x and z) or not x and not z:
                    tail[x + n // 2, n, z + n // 2] = (95, 0) if (n + x + z) % 3 else PALE
    return recipe("object", tail=tail, head=head)


def bits(seed):
    """A loose cloud of small fragments: two or three rounded stones of a few blocks, and crumbs of slab, stair and wall round them."""
    out = {}
    skin, steps, flat = ((RUST, BROWN), 180, (182, 0)), ((ANDESITE, STONE), 67, (44, 3)), ((UMBER, BROWN), 164, (126, 5))
    (one, two), block, half = (skin, steps, flat)[seed % 3]
    for n in range(12):
        turn, tip, far = math.tau * grain(seed, n, 1), math.asin(1.6 * grain(seed, n, 2) - .8), 3 + 9 * math.sqrt(grain(seed, n, 3))
        x, y, z = round(far * math.cos(turn) * math.cos(tip)), 9 + round(far * .7 * math.sin(tip)), round(far * math.sin(turn) * math.cos(tip))
        if any(max(abs(x - a), abs(y - b), abs(z - c)) < 4 for a, b, c in out):
            continue
        if n < 5:                                                                       # a stone: a long core, stairs at its ends, slabs on its back
            long = 1 + round(2 * grain(seed, n, 5))
            for a in range(long + 1):
                for b in (0, 1):
                    out[x + a, y, z + b] = (15, 0) if grain(a, b, n + seed) > .9 else one if (a + b) % 3 else two
                    if 0 < a < long or long == 1:
                        out[x + a, y + 1, z + b] = half if b else two
                        out[x + a, y - 1, z + b] = (half[0], half[1] + 8)
            for b in (0, 1):
                out[x - 1, y, z + b], out[x + long + 1, y, z + b] = (block, EAST + 4 * b), (block, WEST + 4 - 4 * b)
            out[x + 1, y, z - 1] = (block, SOUTH + 4)
        else:
            out[x, y, z] = (one, half, (block, n % 4), (half[0], half[1] + 8))[n % 4]
    return recipe("object", bits=out)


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
    deck, legs, things = disc(7.4, 0, STEEL), {}, {}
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
    for x in range(-1, 2):                                                              # the capsule, a blunt cone of stairs on its dark shield
        for z in range(-1, 2):
            things[5 + x, 1, z] = DARK
            things[5 + x, 2, z] = QUARTZ if not x and not z else ORANGE if not x or not z else stair(toward_middle(x, z))
            things[5 + x, 3, z] = LAMP if not x and not z else stair(toward_middle(x, z))
            things[5 + x, 4, z] = SLAB if not x and not z else None
    things[4, 2, 0] = PANE
    things = {at: block for at, block in things.items() if block}
    for turn in range(4):                                                               # a low kerb with a gap on each side
        deck.update(turned({(x, 1, -7): SMOOTH_SLAB for x in (-3, -2, 1, 2)}, turn))
    built = recipe("object", deck=deck, legs=legs, things=things, heads={(-1, 2, -4): (144, 1), (0, 2, 4): (144, 1)})        # over the map's name, beside the head over the authors
    next(part for part in built["parts"] if part["name"] == "heads")["contents"] = [{"at": [-1, 2, -4], "head": STUDIO, "turn": 180}, {"at": [0, 2, 4], "head": STUDIO, "turn": 0}]
    return built


ALL = {"crystal": crystal(), "reactor": reactor(), "cradle": cradle(), "spawn-pad": spawn_pad(), "flight": flight(10, 5), "steps": flight(3, 3), "comet": comet(), "landing": landing(), "lander": lander(), "greenhouse": greenhouse(), "drill": drill(), "beam": beam(), "satellite": satellite(), "rover": rover(), "crates": crates(),
       "shards": shards(), "meteorite": meteorite(), "probe": probe(), **{f"bits-{n}": bits(n) for n in range(6)},
       "rocket": rocket(-90, 45), **{name: asteroid(*how, hollow=True) for name, how in FAR.items()}, **{name: asteroid(*how) for name, how in NEAR.items()},
       "giant": world(15.6, (CREAM, RUST, CREAM, ORANGE, SAND, RUST, SAND), 1, (SAND, CREAM), level=True), "blue": world(19, (NAVY, BLUE_CLAY, CYAN, BLUE_CLAY, WHITE, BLUE_CLAY), 2),
       "moon": world(10, (STONE, ANDESITE, STONE, ANDESITE, GREY), 4, craters=9), "ember": world(13, (RED, ORANGE, RED, BROWN, ORANGE, RED), 5), "violet": world(12, (VIOLET, MAUVE, VIOLET, PINK, MAUVE), 6, (MAUVE, PINK))}
