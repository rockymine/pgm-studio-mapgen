"""What Highwall builds block by block: the machines of a quarry, its works hall, the bridges over the gorge and the timber of its mine.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a
paint rule of the spec."""
import math

YELLOW, BLACK, GREY, STEEL, TYRE, PALE = (159, 4), (159, 15), (159, 9), (43, 0), (173, 0), (159, 8)
PANE, BARS, IRON, WHITE, ORANGE, RED = (160, 15), (101, 0), (42, 0), (35, 0), (159, 1), (35, 14)
LOG, PLANK, DECK, DARK, FENCE = (17, 1), (5, 1), (5, 1), (5, 5), (188, 0)
GRANITE, POLISHED, STONE, ANDESITE, COBBLE = (1, 1), (1, 2), (1, 0), (1, 5), (4, 0)
CLOTH, TORCH, LADDER, RAIL, HATCH = (35, 0), 50, 65, 66, 96
BRICK_STAIR, SPRUCE_STAIR, QUARTZ_STAIR = 109, 134, 156
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down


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

def rope_bridge(dx, dz, sag=2):
    """A hanging bridge from 0, 0 to dx, dz, two or three wide, planks with ropes at the sides; y 0 is its deck at both ends."""
    deck, rope = {}, {}
    long = math.hypot(dx, dz)
    ux, uz = dx / long, dz / long
    mid = {}
    for step in range(int(long * 3) + 1):
        t = step / 3
        y = -round(sag * 4 * (t / long) * (1 - t / long))
        for off in (-1.1, -.4, .4, 1.1):
            mid.setdefault((round(ux * t - uz * off), round(uz * t + ux * off)), (y, step // 3))
    for (x, z), (y, n) in mid.items():
        deck[x, y, z] = DARK if n % 4 == 0 else DECK
    for step in range(int(long * 3) + 1):
        t = step / 3
        for off in (-2, 2):
            x, z = round(ux * t - uz * off), round(uz * t + ux * off)
            if (x, z) in mid:
                continue
            near = [mid[x + a, z + b][0] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, z + b) in mid]
            if near:
                deck[x, near[0], z] = DARK
                rope[x, near[0] + 1, z] = FENCE
    for (x, y, z) in list(deck):                                                            # where the deck drops a course the side is closed
        for a, b in ((1, 0), (0, 1)):
            for q in (y - 1,):
                if (x + a, q, z + b) in deck and (x + a, y, z + b) not in deck and (x, q, z) not in deck:
                    deck[x, q, z] = DARK
    return recipe("bridge", deck=deck, rope=rope)


def box(into, x0, x1, y0, y1, z0, z1, block):
    into |= {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


def beam(into, a, b, block, wide=1):
    """A beam between two points, stepped so that each block meets the last by a face."""
    count = max(abs(b[n] - a[n]) for n in range(3)) * 2 or 1
    last = None
    for step in range(count + 1):
        here = tuple(round(a[n] + (b[n] - a[n]) * step / count) for n in range(3))
        if last and here != last:
            walk = list(last)
            for n in (0, 2, 1):
                walk[n] = here[n]
                into |= {(walk[0] + w, walk[1], walk[2]): block for w in range(wide)}
        into |= {(here[0] + w, here[1], here[2]): block for w in range(wide)}
        last = here


def tracks(into, half, z0, z1):
    """A pair of crawler tracks, two courses high with the ends cut."""
    for x in (-half, -half + 1, half - 1, half):
        for z in range(z0, z1 + 1):
            into[x, 0, z] = BLACK
            if z0 < z < z1:
                into[x, 1, z] = TYRE if (z - z0) % 2 else STEEL
            else:
                into[x, 1, z] = BLACK


def excavator():
    """A digger 9 long on tracks: cab, counterweight, a boom that rises over the nose and a bucket on the ground before it."""
    track, body, arm, glass = {}, {}, {}, {}
    tracks(track, 3, -3, 4)
    box(track, -1, 1, 1, 1, -1, 2, BLACK)
    box(body, -3, 3, 2, 2, -3, 5, GREY)
    box(body, -3, 3, 3, 4, 1, 5, YELLOW)
    box(body, -3, 3, 3, 4, 5, 6, BLACK)
    box(body, 1, 3, 3, 3, -3, 0, YELLOW)
    box(glass, 1, 3, 4, 5, -3, 0, PANE)
    box(glass, 2, 2, 4, 5, -2, -1, (0, 0))
    glass = {at: v for at, v in glass.items() if v[0]}
    box(body, 1, 3, 6, 6, -3, 0, YELLOW)
    body |= {(-2, 5, 3): BLACK, (-2, 6, 3): BLACK, (2, 4, -1): (SPRUCE_STAIR, SOUTH)}
    beam(arm, (-2, 3, -2), (-2, 9, -7), YELLOW, 2)
    beam(arm, (-2, 9, -7), (-2, 8, -9), YELLOW, 2)
    beam(arm, (-2, 8, -9), (-2, 3, -11), YELLOW, 2)
    beam(arm, (-2, 4, -4), (-2, 7, -7), STEEL, 1)
    box(arm, -3, 1, 2, 2, -11, -10, BLACK)
    box(arm, -3, 1, 1, 1, -12, -12, BLACK)
    box(arm, -3, 1, 0, 0, -12, -10, BLACK)
    box(arm, -3, 1, 1, 1, -10, -10, BLACK)
    box(arm, -2, 0, 1, 1, -11, -11, GRANITE)
    return recipe("object", track=track, body=body, arm=arm, glass=glass)


def wheel(into, x, z, r, side):
    """A wheel in the plane of y and z, two wide; its hub looks to the side."""
    for y in range(-r, r + 1):
        for w in range(-r, r + 1):
            if math.hypot(y, w) <= r + .3:
                for n in (0, 1):
                    into[x + n * side, y + r, z + w] = STEEL if y == w == 0 and n else TYRE


def hauler(load=GRANITE):
    """A dump truck as large as a house: wheels three high, a cab beside the bonnet with a stair up, a tray heaped with rock."""
    tyre, body, tray, heap = {}, {}, {}, {}
    for z in (-4, 3):
        for side in (-1, 1):
            wheel(tyre, side * 3, z, 1, side)
    box(body, -2, 2, 1, 2, -6, 5, BLACK)
    box(body, -4, 4, 3, 3, -7, -2, YELLOW)
    box(body, -3, 3, 1, 2, -7, -6, YELLOW)
    box(body, -2, 2, 1, 2, -7, -7, GREY)
    box(body, -4, -2, 4, 4, -6, -3, YELLOW)
    box(body, -4, -2, 5, 5, -6, -3, PANE)
    box(body, -4, -2, 6, 6, -6, -3, YELLOW)
    body = {at: v for at, v in body.items() if not (at[0] == -3 and at[1] in (4, 5) and at[2] in (-5, -4))}
    body |= {(x, 4, -7): FENCE for x in (-1, 0, 1, 2, 3, 4)} | {(4, 4, z): FENCE for z in (-6, -5, -4, -3)} | {(0, 4, -5): GREY, (1, 4, -5): GREY, (0, 4, -4): GREY, (1, 4, -4): GREY}
    for z in range(-1, 8):
        low = 3 + (z > 5) + (z > 6)
        box(tray, -4, 4, low, low, z, z, YELLOW)
        for x in (-4, 4):
            box(tray, x, x, low, 6, z, z, ORANGE if z % 3 == 1 else YELLOW)
    box(tray, -4, 4, 3, 6, -2, -2, YELLOW)
    box(tray, -4, 4, 7, 7, -4, -2, YELLOW)
    for x in range(-3, 4):
        for z in range(-1, 7):
            top = 5 + round(2.4 - .45 * abs(x) - .4 * abs(z - 2))
            for y in range(4 + (z > 5), max(top, 5) + 1):
                heap[x, y, z] = load if (x + 2 * z + y) % 3 else STONE
    return recipe("object", tyre=tyre, body=body, tray=tray, heap=heap)


def loader():
    """A wheel loader with its bucket down, 5 wide and 11 long."""
    tyre, body = {}, {}
    for z in (-2, 3):
        for side in (-1, 1):
            wheel(tyre, side * 2, z, 1, side)
    box(body, -1, 1, 1, 2, -3, 5, YELLOW)
    box(body, -2, 2, 3, 3, 2, 5, YELLOW)
    box(body, -1, 1, 3, 3, -1, 1, YELLOW)
    box(body, -1, 1, 4, 5, -1, 1, PANE)
    body.pop((0, 4, 0)), body.pop((0, 5, 0))
    box(body, -1, 1, 6, 6, -1, 1, YELLOW)
    box(body, -1, 1, 1, 1, -5, -4, BLACK)
    box(body, -3, 3, 0, 0, -7, -5, BLACK)
    box(body, -3, 3, 1, 1, -5, -5, BLACK)
    body |= {(x, 1, -6): GRANITE for x in range(-2, 3)} | {(x, y, z): BLACK for x in (-3, 3) for y in (1,) for z in (-7, -6)} | {(1, 4, 4): BLACK, (1, 5, 4): BLACK}
    return recipe("object", tyre=tyre, body=body)


def drill():
    """A drill on tracks, its mast upright over a row of bore holes."""
    out, mast = {}, {}
    tracks(out, 2, -2, 3)
    box(out, -2, 2, 2, 2, -2, 3, GREY)
    box(out, -2, 2, 3, 4, 1, 3, YELLOW)
    box(out, -2, -1, 3, 4, -1, 0, PANE)
    box(out, -2, -1, 5, 5, -1, 0, YELLOW)
    for y in range(0, 14):
        mast[1, y, -3] = YELLOW if y % 4 else BLACK
        mast[0, y, -3] = BARS
    mast |= {(x, 14, -3): YELLOW for x in (-1, 0, 1)} | {(1, 3, -2): YELLOW, (1, 3, -1): YELLOW, (1, 3, 0): YELLOW}
    return recipe("object", body=out, mast=mast)


def crane(tall=26, reach=17):
    """A tower crane: a lattice three by three with a ladder inside, a long jib with a load of cut stone, a cabin and a counterweight."""
    foot, mast, jib = {}, {}, {}
    box(foot, -2, 2, 0, 0, -2, 2, STEEL)
    for y in range(1, tall):
        for x in (-1, 1):
            for z in (-1, 1):
                mast[x, y, z] = YELLOW
        if y % 4 == 0:
            for x in (-1, 0, 1):
                for z in (-1, 0, 1):
                    if (x, z) != (0, 0):
                        mast[x, y, z] = YELLOW
        mast[0, y, 1] = YELLOW
        mast[0, y, 0] = (LADDER, 2)
    for x in range(-8, reach + 1):
        for z in (-1, 1):
            jib[x, tall, z] = YELLOW
        if x % 3 == 0:
            jib[x, tall, 0] = YELLOW
        if abs(x) > 1:
            jib[x, tall + 1, 0] = YELLOW if x % 3 == 0 else BARS
    jib[0, tall, 0] = (LADDER, 2)
    jib[0, tall, 1] = YELLOW
    box(jib, -8, -6, tall - 2, tall - 1, -1, 1, GREY)
    for y in range(tall + 1, tall + 6):
        jib[-1, y, 0] = YELLOW
    beam(jib, (-1, tall + 5, 0), (-8, tall + 1, 0), YELLOW)
    beam(jib, (-1, tall + 5, 0), (11, tall + 1, 0), YELLOW)
    box(jib, 2, 4, tall - 3, tall - 1, 2, 3, YELLOW)
    box(jib, 3, 4, tall - 2, tall - 2, 2, 3, PANE)
    jib |= {(reach - 3, y, 0): FENCE for y in range(tall - 11, tall)}
    box(jib, reach - 5, reach - 1, tall - 13, tall - 12, -1, 1, POLISHED)
    return recipe("object", foot=foot, mast=mast, jib=jib)


def crusher():
    """The crusher: a hopper on a steel frame that a ramp of rubble leads up to, a belt out to a heap of gravel."""
    frame, hopper, belt, heap = {}, {}, {}, {}
    for x in (-4, 4):
        for z in (-4, 4):
            box(frame, x, x, 0, 6, z, z, STEEL)
    for x in range(-4, 5):
        for z in range(-4, 5):
            if abs(x) == 4 or abs(z) == 4:
                frame[x, 6, z] = YELLOW
    for n, y in enumerate(range(5, 10)):
        r = 2 + n // 2 + (n > 2)
        r = min(r, 4)
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if max(abs(x), abs(z)) == r or y == 5:
                    hopper[x, y, z] = GREY if y < 9 else YELLOW
                elif y < 9:
                    hopper[x, y, z] = GRANITE if (x + z * 2 + y) % 3 else STONE
    box(frame, -2, 2, 2, 4, -2, 2, ORANGE)
    box(frame, -2, 2, 0, 1, -1, 1, BLACK)
    box(frame, 3, 3, 2, 3, -1, 1, STEEL)
    for n in range(0, 10):                                                                  # the belt climbs away from the frame along x
        y = 2 + n * 2 // 3
        for z in (-1, 0, 1):
            belt[3 + n, y, z] = BLACK if z == 0 else STEEL
            if n % 2 == 0 and n:
                belt[3 + n, y - 1, z] = STEEL
        if n in (3, 8):
            for z in (-1, 1):
                box(frame, 3 + n, 3 + n, 0, y - 1, z, z, STEEL)
    for x in range(8, 20):
        for z in range(-5, 6):
            top = round(6.2 - 1.15 * math.hypot(x - 14, z))
            for y in range(max(0, top)):
                heap[x, y, z] = (13, 0) if (x + z + y) % 4 else STONE
    return recipe("object", heap=heap, frame=frame, hopper=hopper, belt=belt)


def works():
    """The works hall a team spawns in, 17 by 13: ribbed sheet on steel posts, a gate three wide, a truck on the pit, benches, lockers, a gallery."""
    post, wall, roof, inside, cloth, glass = {}, {}, {}, {}, {}, {}
    w, d, high = 8, 6, 7
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                stand = (abs(x) == w and z % 4 == 2) or (abs(z) == d and x % 4 == 0)
                for y in range(high):
                    if stand or y == high - 1:
                        post[x, y, z] = STEEL
                    elif y == 0:
                        wall[x, y, z] = COBBLE
                    elif y == 4 and not (z == -d and abs(x) < 4):
                        glass[x, y, z] = PANE
                    else:
                        wall[x, y, z] = YELLOW if y < 3 else PALE
    for x in range(-2, 3):
        for y in range(5):
            for part in (post, wall, glass):
                part.pop((x, y, -d), None)
        post[x, 5, -d] = BLACK if x % 2 else YELLOW
    for y in range(6):
        for x in (-3, 3):
            wall.pop((x, y, -d), None), glass.pop((x, y, -d), None)
            post[x, y, -d] = STEEL
    for z in range(-d - 1, d + 2):                                                          # a saw roof: two teeth, glass to the north
        for x in range(-w - 1, w + 2):
            tooth = (z + d + 1) % 7
            y = high + (tooth + 1) // 2
            roof[x, y, z] = GREY
            if y > high:
                roof[x, y - 1, z] = GREY
            if tooth == 6 or z == d + 1:
                for q in range(high, y):
                    roof[x, q, z] = (95, 3) if 0 < q - high < 3 and abs(x) < w and x % 4 else GREY
            if abs(x) == w:
                for q in range(high, y):
                    wall[x, q, z] = PALE
    for side in (-1, 1):
        cloth |= {(side * 4, y, -d - 1): CLOTH for y in (2, 3, 4)}
        inside |= {(side * 7, 0, z): (IRON if z % 2 else GREY) for z in (1, 2, 3, 4)} | {(side * 7, 1, z): (IRON if z % 2 else GREY) for z in (1, 2, 3, 4)}
        inside |= {(side * 7, 3, -3): (TORCH, 2 if side > 0 else 1), (side * 7, 3, 1): (TORCH, 2 if side > 0 else 1)}
    inside |= {(x, 0, 5): PLANK for x in range(-5, 6)} | {(-4, 1, 5): (58, 0), (-2, 1, 5): (145, 0), (4, 1, 5): (61, 2), (3, 1, 5): (61, 2), (1, 1, 5): (118, 0)}
    inside |= {(-6, 0, -4): BLACK, (-6, 1, -4): BLACK, (-5, 0, -4): BLACK, (6, 0, -4): RED, (5, 0, -4): RED, (6, 1, -4): RED, (6, 0, -3): RED}
    return recipe("house", post=post, wall=wall, glass=glass, roof=roof, inside=inside, cloth=cloth)


def cabins(first=ORANGE, second=GREY):
    """Two site cabins, one set across the other, with a stair up the side."""
    shell, inside = {}, {}
    for level, (x0, x1, z0, z1, colour) in enumerate(((-5, 5, -2, 2, first), (-3, 5, -2, 2, second))):
        base = level * 5
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                shell[x, base + 4, z] = colour
                if level:
                    shell[x, base, z] = colour
                if x in (x0, x1) or z in (z0, z1):
                    corner = x in (x0, x1) and z in (z0, z1)
                    for y in range(base + (1 if level else 0), base + 4):
                        window = z in (z0, z1) and y - base == 2 and x % 3 == 0 and not corner
                        shell[x, y, z] = STEEL if corner else PANE if window else colour
        door = 2
        for y in (base + (1 if level else 0), base + (2 if level else 1)):
            shell.pop((door, y, z0))
    for n in range(5):
        shell[6, n, 2 - n] = (BRICK_STAIR, NORTH)
        for y in range(n):
            shell[6, y, 2 - n] = STONE
    shell |= {(x, 5, -3): STEEL for x in range(1, 7)} | {(x, 6, -4): FENCE for x in range(1, 7)} | {(x, 5, -4): STEEL for x in range(1, 7)} | {(1, y, -4): STEEL for y in range(5)}
    shell[6, 5, -3] = STEEL
    inside |= {(-4, 0, 1): PLANK, (-3, 0, 1): PLANK, (-4, 1, 1): (47, 0), (0, 3, 1): (TORCH, 4), (-2, 6, 1): (47, 0), (-2, 7, 1): (47, 0), (0, 6, 1): PLANK, (3, 8, 1): (TORCH, 4)}
    return recipe("object", shell=shell, inside=inside)


def headframe():
    """The winding tower over a shaft three wide: four raking legs of steel, two wheels on top, a winder's hut behind."""
    leg, top, hut = {}, {}, {}
    for x in (-3, 3):
        for z in (-3, 3):
            beam(leg, (x, 0, z), (x // 3, 14, z // 3), STEEL)
    for y, r in ((4, 2), (9, 2)):
        for x in range(-r - (y < 6), r + 1 + (y < 6)):
            for z in range(-r - (y < 6), r + 1 + (y < 6)):
                if max(abs(x), abs(z)) == r + (y < 6) and (abs(x) == r + (y < 6) or abs(z) == r + (y < 6)):
                    top[x, y, z] = YELLOW
    box(top, -2, 2, 14, 14, -2, 2, YELLOW)
    top.pop((0, 14, 0))
    for x in (-1, 1):
        for y in range(-2, 3):
            for z in range(-2, 3):
                if 1.5 < math.hypot(y, z) < 2.6:
                    top[x, 17 + y, z] = BLACK
        top |= {(x, 17, z): STEEL for z in (-1, 0, 1)} | {(x, y, 0): STEEL for y in (16, 18)}
    top[0, 17, 0] = STEEL
    box(hut, -3, 3, 0, 3, 8, 12, PALE)
    box(hut, -2, 2, 0, 3, 9, 11, (0, 0))
    hut = {at: v for at, v in hut.items() if v[0]}
    box(hut, -4, 4, 4, 4, 7, 13, GREY)
    hut |= {(x, 2, z): PANE for x in (-3, 3) for z in (9, 11)} | {(0, y, 12): PALE for y in range(4)}
    for y in (0, 1):
        for x in (0,):
            hut.pop((x, y, 8))
    hut |= {(-1, 0, 11): BLACK, (0, 0, 11): BLACK, (1, 0, 11): BLACK, (0, 1, 11): BLACK, (2, 2, 11): (TORCH, 4)}
    beam(top, (0, 14, 2), (0, 5, 9), BARS)
    return recipe("object", leg=leg, top=top, hut=hut)


def trestle(half=17, deep=22):
    """The railway bridge over the gorge along z: a deck five wide with a track in the middle, on two trestles of steel and an arch between them. It is its own
    half turn when its middle block row lies at z 0 and -1. y 0 is its deck."""
    deck, rail, frame = {}, {}, {}
    for z in range(-half, half):
        for x in range(-3, 3):
            deck[x, 0, z] = DARK if x in (-3, 2) else DECK if z % 2 else (5, 0)
        for x in (-3, 2):
            deck[x, -1, z] = STEEL
            if (z + half) % 3 == 0:
                rail[x, 1, z] = DARK
            else:
                rail[x, 1, z] = FENCE
        for x in (-1, 0):
            rail[x, 1, z] = (RAIL, 0)
    for z0 in (-7, 6):
        for x, lean in ((-3, -1), (2, 1)):
            beam(frame, (x, -2, z0), (x + 2 * lean, -deep, z0), YELLOW)
        for y in range(-2, -deep, -5):
            for x in range(-3, 3):
                frame[x, y, z0] = STEEL
    for z in range(-7, 7):                                                                  # a shallow arch between the trestles and out to the walls
        rise = -2 - round(((z + .5) / 6.5) ** 2 * 4)
        for x in (-3, 2):
            for y in range(rise, -1):
                if y == rise or z in (-4, 3) or y == -2:
                    frame[x, y, z] = STEEL
            if abs(z + .5) > 4:
                frame[x, rise + 1, z] = STEEL
    for side in (-1, 1):
        for n in range(half - 7):
            z = side * (7 + n) - (side < 0)
            rise = -6 + round(n / (half - 8) * 4) if n < half - 8 else -2
            for x in (-3, 2):
                for y in (rise, min(rise + 1, -1)):
                    frame[x, y, z] = STEEL
    return recipe("bridge", deck=deck, rail=rail, frame=frame)


def mine_frame():
    """One frame of a mine: two posts and a cap, with a torch."""
    out = {(x, y, 0): LOG for x in (-2, 2) for y in range(4)} | {(x, 4, 0): (17, 5) for x in range(-2, 3)}
    return recipe("object", frame=out, light={(1, 3, 0): (TORCH, 2)})


def portal():
    """The mouth of the mine, five wide inside: heavy timber, a board over it, lamps. It looks toward -z."""
    frame = {}
    for x in (-3, 3):
        for z in (0, 1):
            box(frame, x, x, 0, 4, z, z, LOG)
    box(frame, -4, 4, 5, 5, 0, 1, (17, 5))
    box(frame, -2, 2, 6, 6, 0, 0, YELLOW)
    frame |= {(x, 6, 0): BLACK for x in (-1, 1)}
    return recipe("object", frame=frame, light={(-2, 3, 0): (TORCH, 1), (2, 3, 0): (TORCH, 2)})


def ore_cart(load=GRANITE):
    """An ore cart on a stub of rail."""
    out = {(x, 0, z): BLACK for x in (-1, 1) for z in (-1, 1)} | {(0, 0, z): STEEL for z in (-1, 0, 1)} | {(x, 0, 0): STEEL for x in (-1, 1)}
    out |= {(x, 1, z): GREY for x in (-1, 0, 1) for z in (-2, -1, 0, 1, 2)}
    out |= {(x, 2, z): GREY for x in (-1, 1) for z in range(-2, 3)} | {(0, 2, z): GREY for z in (-2, 2)} | {(0, 2, z): load for z in (-1, 0, 1)}
    return recipe("object", cart=out)


def stage():
    """A stage of timber where a gallery of the mine opens on the gorge, 7 wide, on legs. y 0 is its floor; it reaches toward -z."""
    out = {(x, 0, z): DECK if z % 2 else PLANK for x in range(-3, 4) for z in range(-4, 1)}
    out |= {(x, 1, -4): FENCE for x in range(-3, 4)} | {(x, 1, z): FENCE for x in (-3, 3) for z in range(-4, 0)}
    for x in (-3, 3):
        for z in (-4,):
            out |= {(x, y, z): LOG for y in range(-10, 0)}
    for y in (-5,):
        out |= {(x, y, -4): LOG for x in range(-2, 3)}
    out |= {(-3, 2, -4): (TORCH, 5)} | {(3, y, -5): (LADDER, 2) for y in range(-9, 1)}                # a ladder down to the bed
    out.pop((3, 1, -4))
    return recipe("bridge", stage=out)


def pine(tall=13, wide=3.4, seed=0):
    """A pine: a straight trunk and skirts of needles that narrow to the tip."""
    trunk = {(0, y, 0): LOG for y in range(tall - 1)}
    leaf = {}
    for y in range(3, tall + 1):
        step = (tall - y) / (tall - 3)
        r = wide * step * (1 if (tall - y) % 3 == 2 else .72 if (tall - y) % 3 == 1 else .5) + .6
        for x in range(-4, 5):
            for z in range(-4, 5):
                if math.hypot(x, z) <= r and (x, y, z) not in trunk and not (math.hypot(x, z) > r - .5 and (x * 3 + z * 5 + y + seed) % 4 == 0):
                    leaf[x, y, z] = (18, 5)
    held = {at for at in leaf if math.hypot(at[0], at[2]) <= 1.01}
    grow = True
    while grow:
        more = {at for at in leaf if at not in held and any((at[0] + a, at[1] + b, at[2] + c) in held for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)))}
        grow = bool(more)
        held |= more
    return recipe("tree", trunk=trunk, leaf={at: leaf[at] for at in held})


def slabs(seed=0):
    """Sawn blocks of granite on sleepers."""
    out = {(x, 0, z): LOG for x in (0, 3) for z in range(4)}
    for x in range(4):
        for z in range(4):
            out[x, 1, z] = POLISHED
            if (x // 2 + z // 2 + seed) % 2:
                out[x, 2, z] = POLISHED
    return recipe("object", block=out)


def drums(colour=RED):
    out = {(0, 0, 0): colour, (0, 1, 0): colour, (1, 0, 0): colour, (0, 0, 1): (35, 11), (1, 0, 1): (35, 11), (1, 1, 1): (35, 11)}
    return recipe("object", drum=out)


def tank():
    """A fuel tank on saddles, with its pump."""
    out = {}
    for x in range(-4, 5):
        ring_r = 1.6 if abs(x) < 4 else 1
        for y in range(-2, 3):
            for z in range(-2, 3):
                if math.hypot(y, z) <= ring_r + .3:
                    out[x, y + 3, z] = WHITE if x % 4 else RED
    for x in (-2, 2):
        out |= {(x, 0, z): STEEL for z in (-1, 0, 1)}
        out |= {(x, 1, z): STEEL for z in (-1, 0, 1)}
    out |= {(6, 0, 0): RED, (6, 1, 0): WHITE, (5, 0, 0): STEEL, (5, 1, 0): STEEL, (5, 2, 0): STEEL, (5, 3, 0): STEEL}
    return recipe("object", tank=out)


def light_mast():
    """A mast with floodlights on a sledge."""
    out = {(x, 0, z): STEEL for x in (-1, 0, 1) for z in (0, 1)} | {(0, y, 0): YELLOW if y % 3 else BLACK for y in range(1, 8)} | {(x, 8, 0): GREY for x in (-1, 0, 1)}
    return recipe("object", mast=out, light={(x, 9, 0): (TORCH, 5) for x in (-1, 0, 1)})


def lamp():
    return recipe("object", post={(0, 0, 0): COBBLE, (0, 1, 0): FENCE, (0, 2, 0): FENCE, (0, 3, 0): YELLOW}, light={(0, 4, 0): (TORCH, 5)})


def cones():
    return recipe("object", cone={(x, 0, 0): ORANGE for x in (0, 3, 6)} | {(x, 0, 0): FENCE for x in (1, 2, 4, 5)})


def perch():
    """The table of rock those who watch stand on, with a surveyor's tent and a level on its legs. y 0 is its floor."""
    rock, top = {}, {}
    for x in range(-10, 11):
        for z in range(-9, 10):
            far = math.hypot(x / 9.6, z / 8.4) * (1 + .1 * math.sin(4 * math.atan2(z, x) + 1))
            if far <= 1:
                top[x, 0, z] = (2, 0) if far < .85 else GRANITE
                for y in range(1, round(17 * (1 - far) ** .55) + 2):
                    rock[x, -y, z] = (GRANITE, ANDESITE, GRANITE, STONE, POLISHED)[(y // 2) % 5]
    for z in range(-3, 4):
        for n in range(4):
            top |= {(5 + n, 4 - n, z): ORANGE if z % 2 else WHITE, (5 - n, 4 - n, z): ORANGE if z % 2 else WHITE}
            if n < 3:
                top |= {(5 + n, 3 - n, z): ORANGE if z % 2 else WHITE, (5 - n, 3 - n, z): ORANGE if z % 2 else WHITE}
    top |= {(5, y, z): LOG for y in (1, 2, 3) for z in (-3, 3)} | {(-7, 1, 0): FENCE, (-7, 2, 0): FENCE, (-7, 3, 0): YELLOW}
    top |= {(-4, y, z): LOG for y in (1, 2) for z in (-3, 3)} | {(4, 1, 0): PLANK, (6, 1, 1): (47, 0), (6, 1, -1): RED}
    return recipe("object", rock=rock, top=top)


ALL = {"excavator": excavator(), "hauler": hauler(), "loader": loader(), "drill": drill(), "crane": crane(), "crusher": crusher(), "works": works(), "cabins": cabins(), "cabins-red": cabins((159, 14), YELLOW), "headframe": headframe(), "trestle": trestle(),
       "mine-frame": mine_frame(), "portal": portal(), "ore-cart": ore_cart(), "coal-cart": ore_cart((16, 0)), "stage": stage(), "pine": pine(), "pine-tall": pine(16, 3.8, 1), "pine-low": pine(9, 2.8, 2), "slabs": slabs(), "slabs-low": slabs(1),
       "drums": drums(), "tank": tank(), "light-mast": light_mast(), "lamp": lamp(), "cones": cones(), "perch": perch()}
