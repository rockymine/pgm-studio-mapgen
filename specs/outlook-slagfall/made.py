"""What Slagfall builds block by block: blast furnaces, a rolling mill, a power house, the works office, a crane, a locomotive and an airship.

Each answers a recipe. The front looks toward -z and y 0 stands on the deck. Blocks of white wool in a part named `cloth` are painted
in the team's colour by a rule of the spec."""
import math

BRICK, BRICK_SLAB, STONE, COBBLE, WALL = (45, 0), (44, 4), (98, 0), (4, 0), (139, 0)
IRON, PLATE, SOOT, COAL, BARS, HOPPER = (1, 4), (159, 9), (159, 15), (173, 0), (101, 0), (118, 0)
RUST, GLOW, HOT, COPPER, BRASS = (159, 12), (159, 1), (159, 4), (172, 0), (24, 2)
SPRUCE, DARK, LOG, LYING_X, LYING_Z, FENCE = (5, 1), (5, 5), (17, 1), (17, 5), (17, 9), (188, 0)
GLASS, AMBER, CLOTH, TORCH = (160, 0), (160, 1), (35, 0), 50
BRICK_STAIR, STONE_STAIR, DARK_STAIR, WOOD_STAIR = 108, 109, 164, 134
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


def ring(into, x, y, z, r, block, thick=1.0):
    """One course of a round shell."""
    for dx in range(-math.ceil(r) - 1, math.ceil(r) + 2):
        for dz in range(-math.ceil(r) - 1, math.ceil(r) + 2):
            if r - thick < math.hypot(dx, dz) <= r + .3:
                into[x + dx, y, z + dz] = block


def pipe(into, *points, block=RUST, wide=1):
    """A pipe through points that differ along one axis at a time."""
    for (ax, ay, az), (bx, by, bz) in zip(points, points[1:]):
        steps = max(abs(bx - ax), abs(by - ay), abs(bz - az))
        for n in range(steps + 1):
            x, y, z = (a + (b - a) * n // max(1, steps) for a, b in ((ax, bx), (ay, by), (az, bz)))
            for i in range(wide):
                for j in range(wide):
                    into[x + (i if az != bz or ay != by else 0), y + (j if ay == by else 0), z + (j if ay != by else i if ax != bx else 0)] = block


def furnace():
    """A blast furnace 26 high: a glowing hearth, a waist of iron hoops, a throat with its bell and the great pipe that comes down beside it."""
    body, hoop, hearth, duct, deck, stack = {}, {}, {}, {}, {}, {}
    for y in range(24):
        r = 4.6 if y < 5 else 5.4 - abs(y - 9) * .16 if y < 14 else 4.7 - (y - 13) * .2
        ring(body, 0, y, 0, r, BRICK if y < 5 else RUST if (y // 2) % 3 else COPPER, 1.4)
        if y in (5, 10, 15, 20):
            ring(hoop, 0, y, 0, r + .8, IRON if y != 10 else PLATE, 1.2)
    for y in range(4):                                                                      # the tap hole, and the iron that runs from it
        for x in (-1, 0, 1):
            hearth[x, y, -4] = hearth[x, y, -5] = (GLOW if (x + y) % 2 else HOT) if y < 3 and (x == 0 or y < 2) else SOOT
    for side in (-1, 1):
        for a in (.6, 1.3, 2.0, 2.6):
            x, z = round(side * 5.6 * math.sin(a)), round(-5.6 * math.cos(a))
            for y in range(3):
                duct[x, y, z] = PLATE
    ring(deck, 0, 21, 0, 6.2, DARK, 2.6)                                                    # the charging platform with its rail
    ring(deck, 0, 22, 0, 6.2, BARS, .9)
    for x in (-2, 2):
        for z in (-2, 2):
            for y in range(24, 29):
                hoop[x, y, z] = PLATE
    for x in range(-2, 3):
        for z in range(-2, 3):
            hoop[x, 29, z] = PLATE if abs(x) == 2 or abs(z) == 2 else SOOT
    for y, r in ((24, 2.4), (25, 1.6), (26, .9)):
        ring(stack, 0, y, 0, r, IRON, 3)
    pipe(duct, (3, 25, 0), (9, 25, 0), (9, 3, 0), block=COPPER, wide=2)                      # the downcomer and the dust catcher
    for y in range(3, 12):
        ring(duct, 9, y, 0, 2.6 if 4 < y < 10 else 1.6, PLATE, 1.4 if 4 < y < 10 else 3)
    for x, z in ((8, -1), (11, -1), (8, 2), (11, 2)):
        for y in range(4):
            duct[x, y, z] = PLATE
    return recipe("object", body=body, hearth=hearth, hoop=hoop, deck=deck, stack=stack, duct=duct)


def stove(tall=18):
    """A hot stove: a slim iron tower with a domed cap."""
    shell, cap = {}, {}
    for y in range(tall):
        ring(shell, 0, y, 0, 2.6, BRICK if y < 3 else PLATE if y % 5 else IRON, 1.2)
    for y, r in ((tall, 2.6), (tall + 1, 2.0), (tall + 2, 1.0)):
        ring(cap, 0, y, 0, r, COPPER, 3)
    pipe(cap, (0, 4, -3), (0, 4, -5), block=COPPER)
    return recipe("object", shell=shell, cap=cap)


def chimney(tall=30):
    """A round stack of brick that narrows, with two bands and an iron lip."""
    shell = {}
    for y in range(tall):
        r = 2.9 if y < 4 else 2.3 if y < tall * .6 else 1.7
        ring(shell, 0, y, 0, r + (.7 if y in (4, tall - 2) else 0), STONE if y < 2 else (BRASS if y in (4, tall - 6, tall - 7) else BRICK) if y < tall - 1 else SOOT, 1.1 if r > 2 else 1.3)
    return recipe("object", shell=shell)


def hall_walls(w, d, tall, bays):
    """Brick walls with piers of stone and tall windows under round heads, a gate three wide in front."""
    wall, pier, glass = {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = STONE if y == 0 else BRICK
                pier[x, tall, z] = BRASS
                if (abs(x) == w and abs(z) == d) or (abs(z) == d and x in bays) or (abs(x) == w and z in bays):
                    for y in range(tall):
                        pier[x, y, z] = STONE
    spots = [(x, z) for z in (-d, d) for x in range(-w + 1, w) if x not in bays] + [(x, z) for x in (-w, w) for z in range(-d + 1, d) if z not in bays]
    for x, z in spots:
        if z == -d and abs(x) < 3:
            continue
        for y in range(2, tall - 1):
            wall.pop((x, y, z), None)
            glass[x, y, z] = GLASS
    for x in range(-2, 3):
        for y in range(5):
            pier[x, y, -d] = STONE
    for x in range(-1, 2):
        for y in range(3 + (x == 0)):
            wall.pop((x, y, -d), None)
            pier.pop((x, y, -d), None)
    return wall, pier, glass


def rolling_mill():
    """A wool room 11 by 11 under a saw-tooth roof, with rolls and red hot bars inside."""
    w = d = 5
    wall, pier, glass = hall_walls(w, d, 6, (-2, 2))
    roof, mill, cloth = {}, {}, {}
    for z in range(-d, d + 1):                                                              # three teeth, their glass to the north
        step = (z + d) % 4
        for x in range(-w, w + 1):
            if step == 0:
                for y in (7, 8, 9):
                    glass[x, y, z] = GLASS if abs(x) < w else BRICK
                roof[x, 10, z] = PLATE
            else:
                roof[x, 10 - step, z] = PLATE if step != 3 else SOOT
                if abs(x) == w:
                    for y in range(7, 10 - step):
                        wall[x, y, z] = BRICK
    for side in (-1, 1):
        x = side * 4
        for z in (-1, 1):
            mill[x, 0, z] = mill[x, 1, z] = IRON
        mill[x, 0, 0] = mill[x, 1, 0] = (155, 2)
        for z in (-3, -2, 2, 3):
            mill[x, 0, z] = GLOW if z < 0 else HOT
        mill[side * 2, 3, 4] = (TORCH, 4)
        for y in (3, 4):
            cloth[side * 2, y, -d - 1] = CLOTH
    return recipe("house", wall=wall, pier=pier, glass=glass, roof=roof, mill=mill, cloth=cloth)


def power_house():
    """A wool room 11 by 11 under a barrel roof, with two dynamos and a stack of brick at its back corner."""
    w = d = 5
    wall, pier, glass = hall_walls(w, d, 5, (-3, 0, 3))
    roof, engine, cloth, stack = {}, {}, {}, {}
    for x in range(-w, w + 1):
        h = 6 + round(3.4 * math.sqrt(max(0, 1 - (x / (w + .6)) ** 2)))
        for z in range(-d, d + 1):
            low = 6 + round(3.4 * math.sqrt(max(0, 1 - ((abs(x) + 1) / (w + .6)) ** 2))) if abs(x) < w else 6
            for y in range(min(low, h), h + 1):
                roof[x, y, z] = COPPER if z % 5 else PLATE
            if abs(z) == d:
                for y in range(6, h):
                    wall[x, y, z] = BRICK
                if abs(x) < 3:
                    for y in (6, 7):
                        glass[x, y, z] = AMBER
    for side in (-1, 1):
        for z in range(-2, 3):
            engine[side * 4, 0, z] = PLATE
            engine[side * 4, 1, z] = COPPER if abs(z) < 2 else IRON
        engine[side * 4, 2, 0] = COPPER
        engine[side * 2, 3, 4] = (TORCH, 4)
        for y in (3, 4):
            cloth[side * 2, y, -d - 1] = CLOTH
    for y in range(13):
        for x in (3, 4):
            for z in (d, d - 1):
                stack[x, y, z] = BRICK if y < 11 else SOOT
    return recipe("house", wall=wall, pier=pier, glass=glass, roof=roof, engine=engine, cloth=cloth, stack=stack)


def office():
    """The works office a team spawns in: 15 wide, two floors of brick, a clock over its gate and a mansard of dark slate."""
    w, d, tall = 7, 5, 10
    wall, pier, glass, roof, cloth, inside, floor = {}, {}, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = STONE if y == 0 else BRICK
                pier[x, 5, z] = pier[x, tall, z] = BRASS
                if (abs(x) == w and z in (-d, 0, d)) or (abs(z) == d and x in (-w, -4, 4, w)):
                    for y in range(tall):
                        pier[x, y, z] = STONE
            else:
                floor[x, 5, z] = SPRUCE
    for z in (-d, d):
        for x in (-6, -5, -2, -1, 0, 1, 2, 5, 6):
            for y in ((2, 3) if abs(x) > 2 or z == d else ()) + (7, 8):
                wall.pop((x, y, z), None)
                glass[x, y, z] = GLASS
    for x in (-w, w):
        for z in (-3, -2, 2, 3):
            for y in (2, 3, 7, 8):
                wall.pop((x, y, z), None)
                glass[x, y, z] = GLASS
    for x in range(-2, 3):
        for y in range(5):
            if abs(x) == 2 or y == 4:
                pier[x, y, -d] = STONE
            else:
                wall.pop((x, y, -d), None)
    for x in range(-w - 1, w + 2):                                                          # the mansard: steep for two courses, then flat with a rail
        for z in range(-d - 1, d + 2):
            rim = min(w + 1 - abs(x), d + 1 - abs(z))
            if rim == 0:
                way = (SOUTH if z < 0 else NORTH) if d + 1 - abs(z) == 0 else (EAST if x < 0 else WEST)
                roof[x, tall, z] = (DARK_STAIR, way)
            elif rim == 1:
                roof[x, tall + 1, z] = roof[x, tall + 2, z] = PLATE
            elif rim == 2:
                roof[x, tall + 3, z] = PLATE
                roof[x, tall + 4, z] = BARS
            else:
                roof[x, tall + 3, z] = SOOT
    for x in range(-2, 3):                                                                  # the clock gable
        for y in range(tall, tall + 7 - (abs(x) == 2) * 2):
            wall[x, y, -d] = wall[x, y, -d + 1] = BRICK
    for x in range(-1, 2):
        for y in range(tall + 1, tall + 4):
            glass[x, y, -d - 1] = (155, 0) if (x, y) != (0, tall + 2) else COAL
    pier[0, tall + 7, -d] = (159, 4)
    for side in (-1, 1):
        for y in range(6, 10):
            cloth[side * 3, y, -d - 1] = CLOTH
    for x in (-5, 5):
        for y in range(tall + 3, tall + 9):
            pier[x, y, 2] = COBBLE
        pier[x, tall + 9, 2] = WALL
    inside |= {(x, 0, 4): (47, 0) for x in (-3, -2, 2, 3)} | {(x, 1, 4): (47, 0) for x in (-3, 3)} | {(0, 0, 4): (61, 2), (0, 1, 4): COBBLE, (0, 2, 4): COBBLE, (0, 3, 4): COBBLE, (0, 4, 4): COBBLE}
    inside |= {(side * 3, 0, 1): (WOOD_STAIR, EAST if side > 0 else WEST) for side in (-1, 1)} | {(side * 5, 3, -4): (TORCH, 3) for side in (-1, 1)} | {(side * 1, 2, 4): (TORCH, 4) for side in (-1, 1)}
    return recipe("house", inside=inside, floor=floor, wall=wall, pier=pier, glass=glass, roof=roof, cloth=cloth)


def crane():
    """A slewing crane on the barge between the sides: a lattice mast, a long jib, its counterweight and a ladle on the hook."""
    mast, jib, rope, ladle, cab = {}, {}, {}, {}, {}
    for x in range(-2, 3):
        for z in range(-2, 3):
            mast[x, 0, z] = PLATE
    for y in range(1, 15):
        for x in (-1, 1):
            for z in (-1, 1):
                mast[x, y, z] = RUST
        if y % 3 == 0:
            for x in (-1, 0, 1):
                for z in (-1, 0, 1):
                    if abs(x) + abs(z) == 1:
                        mast[x, y, z] = RUST
        else:
            for x, z in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                if (y + x + z) % 2:
                    mast[x, y, z] = BARS
    for x in range(-2, 3):
        for z in range(-2, 3):
            cab[x, 15, z] = PLATE
            if abs(x) == 2 or abs(z) == 2:
                cab[x, 16, z] = cab[x, 17, z] = GLASS if abs(x) < 2 or abs(z) < 2 else PLATE
            cab[x, 18, z] = PLATE
    for n in range(-14, 15):                                                                # two arms, so that either side has its ladle
        jib[n, 19, 0] = RUST
        if abs(n) > 1:
            h = 20 + max(0, round(4 - abs(n) * .3))
            jib[n, h, 0] = RUST
            for y in range(20, h):
                jib[n, y, 0] = BARS
    for y in range(20, 26):
        jib[0, y, 0] = RUST
    for x in (-1, 1):
        jib[x, 23, 0] = jib[x, 24, 0] = RUST
    for side in (-1, 1):
        cx = side * 11
        for y in range(16, 19):
            rope[cx, y, 0] = BARS
        for y, r in ((12, 1.2), (13, 2.0), (14, 2.0)):
            ring(ladle, cx, y, 0, r, PLATE if y != 14 else IRON, 3 if y == 12 else 1.2)
        for x in (-1, 0, 1):
            for z in (-1, 0, 1):
                ladle[cx + x, 13, z] = SOOT
                ladle.setdefault((cx + x, 14, z), GLOW if (x + z) % 2 else HOT)
        ladle[cx, 15, 0] = PLATE
    return recipe("object", mast=mast, cab=cab, jib=jib, rope=rope, ladle=ladle)


def locomotive():
    """A tank engine nine long that looks toward -z, low enough to stand behind."""
    body, wheel, trim, cloth = {}, {}, {}, {}
    for z in range(9):
        for x in (-1, 0, 1):
            wheel[x, 0, z] = SOOT if x and z in (1, 2, 4, 5, 7) else PLATE
            body[x, 1, z] = PLATE
            if z < 6:
                body[x, 2, z] = CLOTH if x else PLATE
    for z in range(6):
        cloth[-1, 2, z] = cloth[1, 2, z] = CLOTH
        body[0, 3, z] = PLATE
    trim |= {(0, 4, 1): SOOT, (0, 5, 1): SOOT, (0, 4, 4): BRASS, (0, 2, -1): (TORCH, 4), (-1, 0, -1): RUST, (0, 0, -1): RUST, (1, 0, -1): RUST}
    for x in (-1, 1):
        for y in (2, 3, 4):
            for z in (6, 8):
                body[x, y, z] = PLATE if y != 3 or z == 8 else GLASS
        body[x, 2, 7] = PLATE
    for x in (-1, 0, 1):
        for z in range(5, 10):
            trim[x, 5, z] = SOOT
        body[x, 2, 6] = PLATE
    return recipe("object", body=body, wheel=wheel, trim=trim, cloth=cloth)


def wagon(load="ore"):
    tub = {(x, 0, z): SOOT if x and z in (1, 4) else PLATE for x in (-1, 0, 1) for z in range(6)}
    tub |= {(x, 1, z): RUST for x in (-1, 0, 1) for z in range(6) if abs(x) == 1 or z in (0, 5)}
    heap = {(0, 1, z): {"ore": (1, 5), "coal": COAL, "hot": GLOW if z % 2 else HOT}[load] for z in range(1, 5)}
    if load != "hot":
        heap |= {(x, 2, z): {"ore": (16, 0) if (x + z) % 2 else (1, 5), "coal": COAL}[load] for x in (-1, 0, 1) for z in range(1, 5) if abs(x) + abs(z - 2.5) < 2.6}
    return recipe("object", tub=tub, heap=heap)


def moulds():
    """Beds of sand where iron cools in pigs."""
    bed = {(x, 0, z): (24, 0) if x in (0, 8) or z in (0, 4) else SOOT for x in range(9) for z in range(5)}
    iron = {(x, 0, z): GLOW if x < 4 else HOT if x < 6 else PLATE for x in (2, 4, 6) for z in (1, 2, 3)} | {(x, 0, 2): GLOW for x in range(1, 6)}
    return recipe("object", bed=bed, iron=iron)


def pigs():
    stack = {(x, y, z): PLATE if (x + y) % 2 else IRON for x in range(4) for y in range(2) for z in range(2) if not (y == 1 and x in (0, 3))}
    return recipe("object", stack=stack)


def heap(block, second):
    """A cone of ore or coal, two high, against a plank."""
    pile = {}
    for y, r in ((0, 3.1), (1, 2.0), (2, .9)):
        for x in range(-3, 4):
            for z in range(-3, 4):
                if math.hypot(x, z) <= r + .3 * math.sin(3 * math.atan2(z, x)):
                    pile[x, y, z] = second if (x * 3 + z * 5 + y) % 4 == 0 else block
    return recipe("object", pile=pile)


def pipes(long=12):
    """Two pipes on trestles, one over the other, that a player hides behind."""
    run = {(x, y, 0): COPPER if y == 1 else RUST for x in range(long) for y in (1, 2)}
    post = {(x, y, 0): PLATE for x in range(1, long, 5) for y in (0, 1, 2)}
    valve = {(long // 2, 3, 0): (159, 14)}
    return recipe("object", run=run, post=post, valve=valve, end={(x, y, 0): PLATE for x in (0, long - 1) for y in (0, 1, 2)})


def barrels():
    return recipe("object", drum={(0, 0, 0): RUST, (1, 0, 0): (159, 9), (0, 0, 1): (159, 14), (0, 1, 0): RUST, (2, 0, 1): (25, 0), (2, 0, 0): (25, 0), (2, 1, 0): (25, 0)})


def lamp():
    return recipe("object", post={(0, 0, 0): WALL, (0, 1, 0): BARS, (0, 2, 0): BARS, (0, 3, 0): PLATE, (1, 3, 0): (TORCH, 1), (-1, 3, 0): (TORCH, 2)})


def bridge(long, drop):
    """A footbridge of girders along x from the spawn deck at x 0 down to a lane at `long`; y 0 is the lane's top course."""
    deck, rail, truss = {}, {}, {}
    high = {x: round(drop * (1 - max(0, min(1, (x + .5) / long)))) for x in range(-1, long + 1)}
    for x, h in high.items():
        after = high.get(x + 1, h)
        for z in range(-2, 3):
            deck[x, h, z] = (WOOD_STAIR, WEST) if high.get(x - 1, h) > h else SPRUCE if abs(z) < 2 else PLATE
            if after < h:
                deck[x, h - 1, z] = PLATE
        for z in (-2, 2):
            deck[x, h - 1, z] = PLATE
            rail[x, h + 1, z] = BARS
            truss[x, h - 2 - (x % 4 in (1, 2, 3)) - (x % 4 == 2), z] = RUST
            for y in range(h - 2 - (x % 4 in (1, 2, 3)) - (x % 4 == 2), h - 1):
                truss[x, y, z] = RUST if x % 4 == 0 else truss.get((x, y, z), BARS)
    return recipe("bridge", truss=truss, deck=deck, rail=rail)


def airship():
    """Where those who watch stand: the open gondola of a dirigible. Its y 0 is the deck, its nose looks toward -z."""
    hull, gondola, rail, rope, fin, screw = {}, {}, {}, {}, {}, {}
    long, r = 15, 6.2
    for z in range(-long, long + 1):
        reach = r * (1 - abs(z / (long + .6)) ** 2.4) ** .5
        inner = reach - 1.3
        for x in range(-7, 8):
            for y in range(-7, 8):
                far = math.hypot(x, y)
                if inner < far <= reach:
                    a = round((math.atan2(y, x) + math.pi) / math.tau * 12) % 12
                    hull[x, 14 + y, z] = BRASS if z in (-9, 0, 9) else (35, 0) if a % 2 else (159, 4)
    for z in range(10, 16):
        for n in range(1, 6 if z > 11 else 4):
            for x, y in ((3 + n, 0), (-3 - n, 0), (0, 3 + n), (0, -3 - n)):
                fin[x, 14 + y, z] = RUST
    for z in range(-7, 8):
        wide = 3 if abs(z) < 6 else 2 if abs(z) == 6 else 1
        for x in range(-wide, wide + 1):
            gondola[x, 0, z] = SPRUCE if abs(x) < wide and abs(z) < 7 else DARK
            if abs(x) < 3 and abs(z) < 6:
                gondola[x, -1, z] = DARK
            if abs(x) < 2 and abs(z) < 5:
                gondola[x, -2, z] = COPPER
            if abs(x) == wide or abs(z) == 7:
                rail[x, 1, z] = FENCE
    for x in (-3, 3):
        for z in (-5, 0, 5):
            for y in range(1, 9 + (z != 0)):
                rope[x, y, z] = FENCE
            for y in range(8, 14):
                if (x, y, z) not in hull and all((x, k, z) not in hull for k in range(8, y + 1)):
                    rope[x, y, z] = FENCE
    for x in (-1, 0, 1):
        screw[x, 0, 9] = screw[0, x, 9] = DARK
    screw[0, 0, 8] = PLATE
    return recipe("object", gondola=gondola, rail=rail, rope=rope, screw=screw, fin=fin, hull=hull)


ALL = {"furnace": furnace(), "stove": stove(), "chimney": chimney(), "rolling-mill": rolling_mill(), "power-house": power_house(), "office": office(), "crane": crane(), "locomotive": locomotive(),
       "wagon": wagon(), "wagon-coal": wagon("coal"), "wagon-hot": wagon("hot"), "moulds": moulds(), "pigs": pigs(), "heap-coal": heap(COAL, SOOT), "heap-ore": heap((1, 5), (159, 12)), "pipes": pipes(),
       "pipes-short": pipes(7), "barrels": barrels(), "lamp": lamp(), "airship": airship()}
