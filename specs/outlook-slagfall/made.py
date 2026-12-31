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
GRANITE, SMOOTH_GRANITE, DARK_WOOL, GREY_WOOL = (1, 1), (1, 2), (35, 7), (35, 8)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"    # the heads of the authors


def with_heads(built, turn, *spots):
    """A recipe with the studio's head at each spot, over the block that carries the map's name."""
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in spots], "contents": [{"at": list(at), "head": STUDIO, "turn": turn} for at in spots]})
    return built


def brick(y, step=5):
    """The block of a brick wall at course y: one course of smooth granite and one of rough granite in every `step`."""
    return SMOOTH_GRANITE if y % step == 1 else GRANITE if y % step == 4 % step else BRICK


class Recipe(dict):
    """A recipe of blocks, and the kind of the piece built from it."""

    def __init__(self, piece, parts):
        super().__init__(kind="blocks", parts=parts)
        self.piece = piece


BUFFER_HEAD = "d3920b2e7fb66180b8f8f070a781a8c9f291123752bb99374cc6ddbb073d180a"             # "Train Buffer (black)", 92990 on headdb.net


def buffered(made, *spots):
    """The recipe with a pair of buffers, heads on a wall, at each x, y of `spots`; `way` 4 looks toward -x and 5 toward +x."""
    places = [((x, y, z), way) for x, y, way in spots for z in (-1, 1)]
    made["parts"].append({"name": "buffer", "blocks": [[*at, 144, way] for at, way in places], "contents": [{"at": list(at), "head": BUFFER_HEAD} for at, _ in places]})
    return made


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


def plume(into, x, y, z, tall, r, seed=0, drift=.45):
    """Smoke that leaves x, y, z, widens and leans with the wind toward +x: discs of dark glass, each resting on the one below."""
    for n in range(tall):
        cx, cz = x + drift * n + .8 * (math.sin(n * .9 + seed) - math.sin(seed)), z + .9 * (math.sin(n * .6 + seed * 2) - math.sin(seed * 2))
        reach = r * (.7 + 1.5 * n / tall) if n < tall - 2 else r * (tall - n) * .6
        for dx in range(-math.ceil(reach) - 1, math.ceil(reach) + 2):
            for dz in range(-math.ceil(reach) - 1, math.ceil(reach) + 2):
                if math.hypot(dx, dz) <= reach + .4 * math.sin(3 * math.atan2(dz, dx) + n + seed) or dx == dz == 0:
                    into[round(cx) + dx, y + n, round(cz) + dz] = (95, 7) if n < tall * .4 else (95, 8)


def steam(into, x, y, z, tall=5, seed=0):
    """A white wisp: one block, then squares of four that wander a block at a time."""
    for n in range(tall):
        if 2 < n < tall - 1:
            way = (n * 5 + seed * 3) % 4
            x, z = x + (way == 0) - (way == 2), z + (way == 1) - (way == 3)
        for a in range(1 if n in (0, tall - 1) else 2):
            for b in range(1 if n in (0, tall - 1) else 2):
                into[x + a, y + n, z + b] = (95, 0)


def furnace():
    """A blast furnace 26 high with its two stoves on one plan: the hot blast goes from both stoves through one main into the hearth, the gas
    from the throat comes down the great pipe into the dust catcher on the other side."""
    body, hoop, hearth, duct, deck, stack, smoke, gallery = {}, {}, {}, {}, {}, {}, {}, {}
    skin = (DARK_WOOL, RUST, COPPER, COPPER, GREY_WOOL)                                     # five courses between two hoops, dark at the seams
    for y in range(24):
        r = 4.6 if y < 5 else 5.4 - abs(y - 9) * .16 if y < 14 else 4.7 - (y - 13) * .2
        ring(body, 0, y, 0, r, brick(y, 3) if y < 5 else skin[(y - 5) % 5], 1.4)
        if y in (5, 10, 15, 20):
            ring(hoop, 0, y, 0, r + .8, IRON if y != 10 else PLATE, 1.2)
        if 5 < y < 20 and y % 5:                                                            # eight ribs of dark plate from hoop to hoop
            for n in range(8):
                x, z = round((r + .9) * math.sin(math.tau * (n + .5) / 8)), round((r + .9) * math.cos(math.tau * (n + .5) / 8))
                if (x, y, z) not in body:
                    hoop[x, y, z] = DARK_WOOL
    ring(gallery, 0, 15, 0, 6.6, UNDER, 1.7)                                                # a gallery round the waist, on brackets, with a rail of bars
    ring(gallery, 0, 16, 0, 6.6, BARS, .9)
    for x, z in ((0, -4), (1, -4), (-1, -4)):                                               # a grate over the glow
        gallery[x, 4, z - 1] = BARS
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
        ring(duct, 9, y, 0, 2.6 if 4 < y < 10 else 1.6, (DARK_WOOL if y in (5, 9) else GREY_WOOL if y == 7 else PLATE) if 4 < y < 10 else DARK_WOOL, 1.4 if 4 < y < 10 else 3)
    for x, z in ((8, -1), (11, -1), (8, 2), (11, 2)):
        for y in range(4):
            duct[x, y, z] = PLATE
    shell, cap, blast = {}, {}, {}
    for z in (-4, 4):
        stove(shell, cap, -11, z)
        pipe(blast, (-9, 5, z), (-7, 5, z), block=COPPER, wide=2)
    pipe(blast, (-7, 5, -4), (-7, 5, 5), block=COPPER, wide=2)
    pipe(blast, (-7, 5, 0), (-5, 5, 0), block=COPPER, wide=2)
    for z in (-2, 3):
        blast |= {(-7, y, z): PLATE for y in range(5)}
    plume(smoke, 0, 30, 0, 14, 1.7, 1)
    steam(smoke, -11, 21, -4, 5, 2)
    return recipe("object", smoke=smoke, shell=shell, cap=cap, body=body, hearth=hearth, blast=blast, gallery=gallery, hoop=hoop, deck=deck, stack=stack, duct=duct)


def stove(shell, cap, x, z, tall=18):
    """A hot stove: a slim iron tower with a domed cap."""
    for y in range(tall):
        ring(shell, x, y, z, 2.6, brick(y, 3) if y < 3 else IRON if y % 5 == 0 else DARK_WOOL if y % 5 == 1 else GREY_WOOL if y % 5 == 4 else PLATE, 1.2)
    for y, r in ((tall, 2.6), (tall + 1, 2.0), (tall + 2, 1.0)):
        ring(cap, x, y, z, r, DARK_WOOL if y == tall else COPPER, 3)
    ring(cap, x, tall + 1, z, 2.6, BARS, .7)                                                # a rail round the dome


def chimney(seed=0, tall=30):
    """A round stack of brick that narrows, with two bands and an iron lip, and its smoke."""
    shell, smoke = {}, {}
    for y in range(tall):
        r = 2.9 if y < 4 else 2.3 if y < tall * .6 else 1.7
        ring(shell, 0, y, 0, r + (.7 if y in (4, tall - 2) else 0), STONE if y < 2 else (BRASS if y in (4, tall - 6, tall - 7) else brick(y)) if y < tall - 1 else SOOT, 1.1 if r > 2 else 1.3)
    plume(smoke, 0, tall, 0, 16, 1.5, seed)
    return recipe("object", smoke=smoke, shell=shell)


def hall_walls(w, d, tall, bays):
    """Brick walls with piers of stone and tall windows under round heads, a gate three wide in front."""
    wall, pier, glass = {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = STONE if y == 0 else brick(y)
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
        engine[side * 3, 3, 4] = (TORCH, 4)
        for y in (3, 4):
            cloth[side * 2, y, -d - 1] = CLOTH
    for y in range(13):
        for x in (3, 4):
            for z in (d, d - 1):
                stack[x, y, z] = brick(y) if y < 11 else SOOT
    smoke = {}
    plume(smoke, 4, 13, 5, 9, 1.0, 3)
    return recipe("house", wall=wall, pier=pier, glass=glass, roof=roof, engine=engine, cloth=cloth, smoke=smoke, stack=stack)


def office():
    """The works office a team spawns in: 15 wide, two floors of brick, a clock over its gate and a mansard of dark slate."""
    w, d, tall = 7, 5, 10
    wall, pier, glass, roof, cloth, inside, floor = {}, {}, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = STONE if y == 0 else brick(y)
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
    inside |= {(side * 3, 0, 1): (WOOD_STAIR, EAST if side > 0 else WEST) for side in (-1, 1)} | {(side * 4, 3, -4): (TORCH, 3) for side in (-1, 1)} | {(side * 4, 3, 4): (TORCH, 4) for side in (-1, 1)}
    return recipe("house", inside=inside, floor=floor, wall=wall, pier=pier, glass=glass, roof=roof, cloth=cloth)


SLAB, UNDER, NETHER_STAIR, NETHER_SLAB, NETHER_UNDER = (44, 0), (44, 13), 114, (44, 6), (44, 14)
COPPER_PIPE, COPPER_STAIR, LID = (179, 2), 180, (167, 0)


def gear():
    """What hangs over a wool: a cogwheel in the wool's colour with dark spokes and a steel hub."""
    rim, spoke, hub = {}, {}, {}
    for x in range(-7, 8):
        for y in range(-7, 8):
            far, turn = math.hypot(x, y), math.atan2(y, x) / math.tau * 8 % 1
            if 3.4 <= far <= 5.2 or 5.2 < far <= 6.8 and (turn < .23 or turn > .77):
                rim[x, y, 0] = CLOTH
            elif far < 3.4 and (x == 0 or y == 0):
                spoke[x, y, 0] = PLATE
    for z in (-1, 0, 1):
        for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            hub[x, y, z] = IRON if z == 0 or (x, y) != (0, 0) else SOOT
    return recipe("object", rim=rim, spoke=spoke, hub=hub)


def crane():
    """A slewing crane on the barge between the sides, about the corner 0, 0: a lattice tower on a foot four by four, a jib two wide with a
    counter jib alike, and a ladle on either hook."""
    half = {name: {} for name in ("foot", "mast", "cab", "jib", "rope", "ladle")}
    mast, jib, rope, ladle, cab, foot = (half[name] for name in ("mast", "jib", "rope", "ladle", "cab", "foot"))
    for x in range(-3, 3):
        for z in range(-3, 3):
            edge = x in (-3, 2), z in (-3, 2)
            foot[x, 0, z] = STONE if not any(edge) else SLAB if not all(edge) else (139, 0)
    for y in range(1, 15):
        for x in (-2, 1):
            for z in (-2, 1):
                mast[x, y, z] = RUST
        for n in (-1, 0):
            for side in (-2, 1):
                if y % 4 == 0:
                    mast[n, y, side] = mast[side, y, n] = RUST
                elif (y + n) % 2:
                    mast[n, y, side] = mast[side, y, -1 - n] = BARS
    for x in range(-3, 3):
        for z in range(-3, 3):
            rim = x in (-3, 2) or z in (-3, 2)
            post = x in (-3, 2) and z in (-3, 2)
            cab[x, 15, z] = UNDER if rim else PLATE
            if rim:
                cab[x, 16, z] = PLATE
                cab[x, 17, z] = PLATE if post else GLASS
            cab[x, 18, z] = SLAB if rim else PLATE
    for x in range(0, 16):                                                                  # one arm; the other is its half turn
        for z in (-1, 0):
            jib[x, 19, z] = RUST
        if x > 1:
            h = 20 + max(0, round(4 - x * .3))
            jib[x, h, 0] = jib[x, h, -1] = RUST if h > 20 or x % 2 else SLAB
            for y in range(20, h):
                jib[x, y, 0] = jib[x, y, -1] = BARS
        else:
            for y in range(20, 26):
                jib[x, y, 0] = jib[x, y, -1] = RUST
    for z in (-1, 0):
        for y in range(16, 19):
            rope[11, y, z] = rope[12, y, z] = FENCE if y == 18 else BARS
    for x in range(10, 14):
        for z in range(-2, 2):
            corner = x in (10, 13) and z in (-2, 1)
            if not corner:
                ladle[x, 12, z] = PLATE if x in (11, 12) and z in (-1, 0) else UNDER
                ladle[x, 14, z] = IRON
                ladle[x, 13, z] = PLATE
            if x in (11, 12) and z in (-1, 0):
                ladle[x, 14, z] = GLOW if (x + z) % 2 else HOT
                ladle[x, 15, z] = BARS
    for name in ("jib", "rope", "ladle"):
        half[name] |= {(-1 - x, y, -1 - z): block for (x, y, z), block in half[name].items()}
    return recipe("object", **half)


def wheels(into, first, last, at):
    """The running gear of a car from `first` to `last` along x: black wheels at `at`, and between them a sill that hangs over the rail."""
    for x in range(first, last + 1):
        for z in (-1, 1):
            into[x, 0, z] = COAL if x in at else NETHER_UNDER
        into[x, 0, 0] = SOOT


def train():
    """A steam engine that looks toward -x and pulls a tender and a car of ore, on couplings a player steps over. x 0 is its buffer beam."""
    wheel, boiler, trim, cab, cloth, tub, load, smoke = {}, {}, {}, {}, {}, {}, {}, {}
    wheels(wheel, 1, 10, (2, 4, 5, 7, 9))
    trim |= {(0, 0, z): (NETHER_STAIR, EAST) for z in (-1, 0, 1)}
    for x in range(1, 8):                                                                   # the boiler, round by stairs above and below
        boiler |= {(x, 1, 0): STONE, (x, 2, 0): STONE, (x, 3, 0): STONE, (x, 1, -1): (STONE_STAIR, SOUTH + 4), (x, 1, 1): (STONE_STAIR, NORTH + 4),
                   (x, 3, -1): (STONE_STAIR, SOUTH), (x, 3, 1): (STONE_STAIR, NORTH)}
        for z in (-1, 1):
            boiler[x, 2, z] = SOOT if x == 1 else STONE
            if x in (3, 6):
                cloth[x, 2, z] = CLOTH
    boiler[1, 1, 0] = boiler[1, 2, 0] = boiler[1, 3, 0] = SOOT
    trim |= {(0, 2, 0): (TORCH, 2), (2, 4, 0): SOOT, (2, 5, 0): WALL, (2, 6, 0): NETHER_SLAB, (4, 4, 0): (44, 1), (6, 4, 0): BRASS}
    for x in (8, 9, 10):
        for z in (-1, 1):
            for y in (1, 2, 3, 4):
                cab[x, y, z] = CLOTH if y == 2 else PLATE
            cab[9, 3, z] = GLASS
            cab[9, 4, z] = GLASS
        cab[x, 1, 0] = PLATE
    cloth |= {at: block for at, block in cab.items() if block == CLOTH}
    cab |= {(8, 2, 0): (61, 5), (8, 3, 0): PLATE, (8, 4, 0): GLASS}
    for x in range(7, 12):
        cab |= {(x, 5, 0): SOOT, (x, 5, -1): (NETHER_STAIR, SOUTH), (x, 5, 1): (NETHER_STAIR, NORTH)}
    trim[11, 0, 0] = trim[12, 0, 0] = NETHER_SLAB
    wheels(wheel, 13, 16, (13, 16))                                                         # the tender
    for x in range(13, 17):
        for z in (-1, 0, 1):
            tub[x, 1, z] = PLATE
            if abs(z) == 1 or x in (13, 16):
                tub[x, 2, z] = CLOTH if abs(z) == 1 else PLATE
            else:
                load[x, 2, z] = COAL
    load |= {(14, 3, 0): NETHER_SLAB, (15, 3, 0): NETHER_SLAB}
    cloth |= {at: block for at, block in tub.items() if block == CLOTH}
    for first, kind in ((19, "ore"),):
        trim[first - 2, 0, 0] = trim[first - 1, 0, 0] = NETHER_SLAB
        car(wheel, tub, load, first, kind)
    steam(smoke, 2, 7, 0, 5, 1)
    return buffered(recipe("object", smoke=smoke, wheel=wheel, load=load, tub=tub, boiler=boiler, cab=cab, trim=trim, cloth=cloth), (0, 1, 4), (26, 1, 5))


def car(wheel, tub, load, first, kind):
    """A tub seven long: planks between iron ribs that flare at the top, and what it carries."""
    low, high = {"ore": (COPPER, (182, 0)), "coal": (COAL, NETHER_SLAB)}[kind]
    wheels(wheel, first, first + 6, (first + 1, first + 5))
    for x in range(first, first + 7):
        rib = (x - first) % 3 == 0
        for z in (-1, 0, 1):
            tub[x, 1, z] = PLATE if rib else SPRUCE
            if abs(z) == 1:
                tub[x, 2, z] = PLATE if rib else (WOOD_STAIR, SOUTH if z > 0 else NORTH)
            elif x in (first, first + 6):
                tub[x, 2, z] = PLATE
            else:
                load[x, 2, z] = low
                load[x, 3, z] = low if x in (first + 2, first + 3) else high


def coal_car():
    wheel, tub, load = {}, {}, {}
    car(wheel, tub, load, 0, "coal")
    return buffered(recipe("object", wheel=wheel, load=load, tub=tub), (-1, 1, 4))


def buffer_stop():
    """The end of a track: two posts, a beam across and its lamp."""
    return buffered(recipe("object", stop={(0, 0, z): STONE for z in (-1, 1)} | {(0, 1, z): (159, 14) for z in (-1, 0, 1)} | {(0, 2, 0): (TORCH, 5), (1, 0, -1): (STONE_STAIR, WEST), (1, 0, 1): (STONE_STAIR, WEST)}), (1, 1, 5))


def bunker(w, d, kind):
    """A bay of planks between posts, open to the front, with a heap that slopes out of it."""
    low, second, high = {"ore": (COPPER, RUST, (182, 0)), "coal": (COAL, SOOT, NETHER_SLAB)}[kind]
    wall, post, pile = {}, {}, {}
    for x in range(w):
        for z in range(d):
            if x in (0, w - 1) or z == d - 1:
                stands = (x in (0, w - 1) and z % 3 == (d - 1) % 3) or (z == d - 1 and x % 3 == 0)
                for y in range(3):
                    (post if stands else wall)[x, y, z] = LOG if stands else SPRUCE if y < 2 else (126, 1)
                if stands:
                    wall.pop((x, 2, z), None)
            else:
                h = 2.7 * (z + 1) / (d - 1) - .55 * abs(x - (w - 1) / 2) / (w / 4) + .5 * math.sin(x * 2.1 + z * 1.7)
                for y in range(int(max(0, h))):
                    pile[x, y, z] = second if (x * 3 + z * 5 + y) % 4 == 0 else low
                if h - int(max(0, h)) > .45 or h > 0 and int(h) == 0:
                    pile[x, int(max(0, h)), z] = high
    return recipe("object", pile=pile, wall=wall, post=post)


def coils(count=2):
    """Coils of rolled steel on edge in a cradle of timber: each a wheel three high and two wide, round by stairs."""
    coil, cradle = {}, {}
    for n in range(count):
        x0 = n * 4
        for z in (0, 1):
            coil |= {(x0, 0, z): (STONE_STAIR, EAST + 4), (x0 + 1, 0, z): STONE, (x0 + 2, 0, z): (STONE_STAIR, WEST + 4), (x0, 1, z): STONE, (x0 + 1, 1, z): COAL, (x0 + 2, 1, z): STONE,
                     (x0, 2, z): (STONE_STAIR, EAST), (x0 + 1, 2, z): STONE, (x0 + 2, 2, z): (STONE_STAIR, WEST)}
        if n:
            cradle |= {(x0 - 1, 0, z): (LOG[0], 9) for z in (0, 1)}
    cradle |= {(x, 0, z): (WOOD_STAIR, way) for x, way in ((-1, EAST), (count * 4 - 1, WEST)) for z in (0, 1)}
    return recipe("object", cradle=cradle, coil=coil)


def beams():
    """Girders seven long, stacked on sleepers and held by straps."""
    beam = {(x, 1, z): (43, 8) for x in range(7) for z in (0, 1, 2)} | {(x, 2, z): (43, 8) if z == 1 else SLAB for x in range(7) for z in (0, 1, 2)}
    return recipe("object", sleeper={(x, 0, z): LYING_Z for x in (1, 5) for z in (0, 1, 2)}, beam=beam, strap={(x, y, z): RUST for x in (1, 5) for y in (1, 2) for z in (0, 2)})


def pipes(long=9):
    """Two pipes that rise from flanges in the deck, run side by side over one another and go down again."""
    run, inner, flange = {}, {}, {}
    last = long - 1
    for x in range(1, last):
        run[x, 2, 0] = COPPER_PIPE if x % 4 else BRASS
    for x in range(3, last - 2):
        inner[x, 1, 0] = STONE
    run |= {(0, 0, 0): COPPER_PIPE, (0, 1, 0): COPPER_PIPE, (last, 0, 0): COPPER_PIPE, (last, 1, 0): COPPER_PIPE, (0, 2, 0): (COPPER_STAIR, EAST), (last, 2, 0): (COPPER_STAIR, WEST)}
    inner |= {(2, 0, 0): STONE, (last - 2, 0, 0): STONE, (2, 1, 0): (STONE_STAIR, EAST), (last - 2, 1, 0): (STONE_STAIR, WEST)}
    for x in (0, 2, last - 2, last):
        flange |= {(x, 0, z): (44, 5) for z in (-1, 1)}
    flange |= {(-1, 0, 0): (44, 5), (long, 0, 0): (44, 5), (long // 2, 3, 0): (69, 5)}
    return recipe("object", run=run, inner=inner, flange=flange)


def ladle():
    """A ladle of molten iron that waits on its stand."""
    stand, pot, iron, smoke = {}, {}, {}, {}
    for x in (-3, 3):
        stand |= {(x, y, z): PLATE for y in (0, 1) for z in (-1, 0, 1)} | {(x, 2, 0): RUST, (x, 3, 0): RUST}
    for y, r in ((0, 1.2), (1, 2.0), (2, 2.0), (3, 2.0)):
        ring(pot, 0, y, 0, r, SOOT if y == 0 else IRON if y == 3 else PLATE, 3 if y < 2 else .8)
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            iron[x, 2, z] = GLOW if (x + z) % 2 else HOT
    steam(smoke, 0, 3, 0, 5, 2)
    return recipe("object", smoke=smoke, iron=iron, stand=stand, pot=pot)


def cast():
    """What lies on the beds of sand: a low kerb, pigs that have cooled and the steam over the hot ones. 10 by 13."""
    kerb, pig, smoke = {}, {}, {}
    for x in range(10):
        for z in range(13):
            if (x in (0, 9) or z in (0, 12)) and not (x == 0 and z in (1, 2, 3)):
                kerb[x, 0, z] = (44, 1)
    for z in (6, 8, 10):
        for x in (1, 2, 3, 6, 7, 8):
            pig[x, 0, z] = SLAB
    steam(smoke, 2, 0, 4, 5, 1)
    steam(smoke, 7, 0, 4, 5, 4)
    return recipe("object", smoke=smoke, kerb=kerb, pig=pig)


def barrels():
    """Oil drums with lids, one of them on its fellows."""
    spots = {(0, 0): RUST, (1, 0): (159, 14), (0, 1): RUST, (2, 1): (159, 11)}
    return recipe("object", drum={(x, 0, z): block for (x, z), block in spots.items()} | {(0, 1, 0): (159, 14)}, lid={(1, 1, 0): LID, (0, 1, 1): LID, (2, 1, 1): LID, (0, 2, 0): LID})


def lamp():
    return recipe("object", post={(0, 0, 0): STONE, (0, 1, 0): WALL, (0, 2, 0): FENCE, (0, 3, 0): SPRUCE, (0, 4, 0): SLAB, (1, 3, 0): (TORCH, 1), (-1, 3, 0): (TORCH, 2), (0, 3, 1): (TORCH, 3), (0, 3, -1): (TORCH, 4)})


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
        for z in (-5, 5) if x < 0 else (-5, 0, 5):                                              # the view to the west stays open
            for y in range(1, 9 + (z != 0)):
                rope[x, y, z] = FENCE
            for y in range(8, 14):
                if (x, y, z) not in hull and all((x, k, z) not in hull for k in range(8, y + 1)):
                    rope[x, y, z] = FENCE
    for x in (-1, 0, 1):
        screw[x, 0, 9] = screw[0, x, 9] = DARK
    screw[0, 0, 8] = PLATE
    parts = {name: {(x - 1, y, z): block for (x, y, z), block in part.items()} for name, part in {"gondola": gondola, "rail": rail, "rope": rope, "screw": screw, "fin": fin, "hull": hull}.items()}    # the point lies one block behind the middle
    return with_heads(recipe("object", **parts), 90, (-4, 2, -1), (-4, 2, 2))


ALL = {"furnace": furnace(), "chimney": chimney(0), "chimney-2": chimney(4), "rolling-mill": rolling_mill(), "power-house": power_house(), "office": office(), "crane": crane(), "loco": train(), "coal-car": coal_car(),
       "stop": buffer_stop(), "gear": gear(), "bunker-ore": bunker(8, 6, "ore"), "bunker-coal": bunker(8, 6, "coal"), "bunker-coke": bunker(7, 4, "coal"), "coils": coils(1), "coils-2": coils(2), "beams": beams(), "pipes": pipes(), "ladle": ladle(),
       "cast": cast(), "barrels": barrels(), "lamp": lamp(), "airship": airship()}
