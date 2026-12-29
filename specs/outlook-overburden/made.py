"""What Overburden builds block by block: the gear of a quarry, and the stones it cuts, hauls and stands on end.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks of white wool in a part named `cloth` are painted
in the team's colour by a rule of the spec."""
import math

STONE, ANDESITE, DRESSED, COBBLE, MOSSY, WALL = (1, 0), (1, 5), (1, 6), (4, 0), (48, 0), (139, 0)
UP, LYING_X, LYING_Z, BARK, OAK, SLAB = (17, 1), (17, 5), (17, 9), (17, 13), (5, 1), (126, 1)
FENCE, BARS, CLOTH, STRAW, TNT, IRON = (188, 0), (101, 0), (35, 0), (170, 0), (46, 0), (42, 0)
STAIR, THATCH, SLATE = 134, 135, 109                                                        # spruce, birch as straw, stone brick
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down
LEAF, BLOOM, TORCH = (18, 4), (171, 4), 50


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


def shifted(blocks, x, y, z):
    return {(a + x, b + y, c + z): block for (a, b, c), block in blocks.items()}


# ---------------------------------------------------------------- the stones

def slab_of(tall, wide, thick, lean=0., block=ANDESITE):
    """One long stone on end, widest at a third of its height; `lean` is how far along x each course moves."""
    rock = {}
    for y in range(tall):
        t = (y + .5) / tall
        half = wide / 2 * (1 - .75 * max(0, t - .35) ** 1.6) * (.88 + .12 * min(1, t * 5))
        deep = thick / 2 * (1 - .5 * max(0, t - .5) ** 1.5)
        for x in range(-6, 7):
            for z in range(-3, 4):
                if (abs(x - lean * y) / half) ** 2.6 + (abs(z) / deep) ** 2.6 <= 1:
                    rock[x, y, z] = block
    return rock


def menhir(tall=8, wide=3.6, thick=2.6, lean=0.):
    return recipe("object", rock=slab_of(tall, wide, thick, lean))


def trilithon():
    """Two stones with a third laid over them, wide enough to run through."""
    posts = {(x, y, z): ANDESITE for x in (-3, -2, 2, 3) for y in range(6) for z in (0, 1)}
    lintel = {(x, y, z): ANDESITE for x in range(-4, 5) for y in (6, 7) for z in (0, 1) if not (abs(x) == 4 and y == 7)}
    return recipe("object", posts=posts, lintel=lintel)


def dolmen():
    """A table of stone on four short stones, a roof for two or three players."""
    feet = {(x, y, z): ANDESITE for x, z in ((-3, -2), (-3, -1), (3, -2), (3, -1), (-3, 2), (-2, 2), (3, 2), (2, 2)) for y in range(3)}
    table = {(x, y, z): ANDESITE for x in range(-6, 7) for z in range(-5, 6) for y in (3, 4) if (x / (5.4 - .9 * (y == 4))) ** 2 + (z / (4.2 - .9 * (y == 4))) ** 2 <= 1}
    return recipe("object", feet=feet, table=table)


def raising():
    """A stone on its way up: it leans out of its hole on a bank of cribbing, and a rope runs from its head over a pair of legs."""
    rock = slab_of(9, 4.8, 2.8, .55)
    crib = {}
    for y in range(4):
        for x in range(4 + (y > 1), 8):
            for z in (-1, 0, 1):
                if (x, y, z) not in rock:
                    crib[x, y, z] = LYING_Z if y % 2 else LYING_X
    legs = {}
    for side in (-1, 1):
        for y in range(11):
            legs[-5, y, side * round(3.2 * (1 - y / 11))] = BARK
    legs |= {(-5, 11, 0): BARK, (-5, 10, 0): BARK}
    rope = {(x, 11, 0): FENCE for x in range(-4, 5)} | {(4, y, 0): FENCE for y in range(9, 11)} | {(4, 9, 0): FENCE}
    return recipe("object", crib=crib, legs=legs, rope=rope, rock=rock)


def haul():
    """A stone on rollers, roped to a bar that eight people would pull."""
    roller = {(x, 0, z): LYING_Z for x in (-4, -1, 2, 5) for z in range(-2, 3)}
    sledge = {(x, 1, z): (STAIR, EAST) if x == 6 else OAK for x in range(-5, 7) for z in (-1, 1)} | {(x, 1, 0): SLAB for x in range(-5, 6)}
    lying = {(y - 5, 2 + z + 1, x): block for (x, y, z), block in slab_of(10, 3.4, 2.6).items()}
    rope = {(x, 1, 0): FENCE for x in range(6, 11)} | {(10, 1, z): FENCE for z in range(-2, 3)}
    return recipe("object", roller=roller, sledge=sledge, rope=rope, rock=lying)


# ---------------------------------------------------------------- the gear of the quarry

def derrick(tall=13, reach=10):
    """A mast on a stone foot whose jib holds a dressed block over the edge; the block hangs at x `reach`."""
    foot = {(x, 0, z): COBBLE for x in range(-2, 3) for z in range(-2, 3) if abs(x) + abs(z) < 4} | {(x, 1, z): (44, 3) for x in (-1, 0, 1) for z in (-1, 0, 1)}
    mast = {(0, y, 0): BARK for y in range(1, tall + 1)}
    jib = {(x, tall - 2, 0): LYING_X for x in range(-4, reach + 1)}
    brace = {(k, tall - 7 + k, 0): OAK for k in range(1, 5)} | {(k + 1, tall - 7 + k, 0): (STAIR, 4 + WEST) for k in range(1, 5)} | {(k, tall - 6 + k, 0): (STAIR, WEST) for k in range(1, 4)}
    weight = fill(-4, -3, tall - 4, tall - 3, -1, 0, COBBLE)
    rope = {(reach - 1, y, 0): FENCE for y in range(tall - 6, tall - 2)}
    load = fill(reach - 2, reach, tall - 9, tall - 7, -1, 1, DRESSED) | {(x, tall - 9, z): (44, 8) for x in (reach - 2, reach) for z in (-1, 1)}
    return recipe("object", foot=foot, brace=brace, jib=jib, mast=mast, weight=weight, rope=rope, load=load)


def headframe():
    """The frame over a shaft three wide, open on all sides, with its wheel on top. The shaft's middle is x 0, z 0."""
    post, beam, wheel, curb = {}, {}, {}, {}
    for x in (-3, 3):
        for z in (-3, 3):
            for y in range(9):
                post[x - (x > 0) * (y > 4) + (x < 0) * (y > 4), y, z - (z > 0) * (y > 4) + (z < 0) * (y > 4)] = UP
    for k in range(-2, 3):
        for side in (-1, 1):
            beam[k, 4, side * 3], beam[side * 3, 4, k] = LYING_X, LYING_Z
            beam[k, 8, side * 2], beam[side * 2, 8, k] = LYING_X, LYING_Z
    beam |= {(0, 8, z): LYING_Z for z in (-1, 0, 1)}
    for x in range(-3, 4):
        for y in range(-3, 4):
            if 2.2 <= math.hypot(x, y) <= 3.3:
                wheel[x, 12 + y, 0] = OAK
            elif x == 0 or y == 0:
                wheel[x, 12 + y, 0] = FENCE
    for y in range(9, 13):
        for z in (-1, 1):
            beam[0, y, z] = UP
    wheel[0, 12, 0] = IRON
    for k in range(-2, 3):
        for side in (-1, 1):
            curb[k, 0, side * 3] = curb[side * 3, 0, k] = WALL
    for k in (-1, 0, 1):
        curb.pop((k, 0, -3)), curb.pop((k, 0, 3))
    return recipe("object", curb=curb, post=post, beam=beam, wheel=wheel)


def portal():
    """The timbered mouth of a tunnel, five wide inside; it looks toward -z."""
    post = {(x, y, z): UP for x in (-3, 3) for y in range(4) for z in (0, 1)}
    cap = {(x, 4, z): LYING_X for x in range(-4, 5) for z in (0, 1)}
    roof = {(x, 5, z): (STAIR, SOUTH) if z < 0 else OAK for x in range(-4, 5) for z in (-1, 0, 1)}
    brace = {(side * 2, 3, z): (STAIR, 4 + (EAST if side > 0 else WEST)) for side in (-1, 1) for z in (0, 1)}
    return recipe("object", post=post, cap=cap, roof=roof, brace=brace, light={(x, 2, -1): (TORCH, 4) for x in (-3, 3)})


def tram(long=13):
    """Rails along x between two stops, with a cart of rubble and a flat car that carries a dressed block."""
    rail = {(x, 0, 0): (66, 1) for x in range(long)}
    stop = {(x, y, z): UP for x in (-1, long) for y in (0,) for z in (-1, 1)} | {(x, 1, z): LYING_Z for x in (-1, long) for z in (-1, 0, 1)} | {(x, 0, 0): UP for x in (-1, long)}
    cart = {(x, y, z): COBBLE if y == 2 else (159, 9) for x in (2, 3, 4) for y in (1, 2) for z in (-1, 0, 1) if not (y == 2 and (x != 3 and z))} | {(x, 0, z): BARK for x in (2, 4) for z in (-1, 1)}
    car = {(x, 1, z): OAK for x in (7, 8, 9) for z in (-1, 0, 1)} | {(x, 0, z): BARK for x in (7, 9) for z in (-1, 1)} | fill(7, 9, 2, 3, -1, 1, DRESSED)
    return recipe("object", stop=stop, cart=cart, car=car, rail=rail)


def cut_blocks(seed=0):
    """Dressed blocks stacked on sleepers, ready to go."""
    block = fill(0, 2, 1, 2, 0, 1, DRESSED) | fill(4, 6, 1, 2, 0, 1, DRESSED)
    block |= fill(1, 4, 3, 4, 0, 1, DRESSED) if seed else fill(5, 6, 3, 3, 0, 1, DRESSED)
    return recipe("object", sleeper={(x, 0, z): LYING_Z for x in (0, 2, 4, 6) for z in (0, 1)}, block=block)


def shed():
    """Where the blocks are dressed: an open roof of straw over a bench, a saw and a block half cut."""
    post, roof, bench = {}, {}, {}
    for x in (-5, 0, 5):
        for z in (-3, 3):
            for y in range(4):
                post[x, y, z] = UP
    for x in range(-6, 7):
        for z in range(-4, 5):
            hip = min(5 - abs(z), 7 - abs(x))
            along = 5 - abs(z) <= 7 - abs(x)
            way = (SOUTH if z < 0 else NORTH) if along else (EAST if x < 0 else WEST)
            roof[x, 3 + hip, z] = (THATCH, way) if hip < 5 else (5, 2)
            if hip == 5:
                roof[x, 4 + hip, z] = (126, 2)
        for z in (-3, 3):
            post[x, 4, z] = LYING_X
    bench |= fill(-3, -1, 0, 1, -1, 1, DRESSED) | {(-3, 1, z): (44, 0) for z in (-1, 0, 1)}
    bench |= {(x, 0, 2): (STAIR, 4 + EAST) if x == 4 else OAK for x in (2, 3, 4)} | {(2, 1, 2): IRON, (4, 1, 2): (TORCH, 5)} | {(x, 0, -2): (44, 0) for x in (1, 2)}
    return recipe("object", post=post, roof=roof, bench=bench)


def powder_house():
    """A round hut of stone with a cap of slate, full of powder."""
    wall, cap, store = {}, {}, {}
    for x in range(-4, 5):
        for z in range(-4, 5):
            far = math.hypot(x, z)
            if 2.3 <= far < 3.4:
                for y in range(4):
                    wall[x, y, z] = MOSSY if (x * 5 + z * 3 + y) % 6 == 0 else COBBLE
            for y, r in enumerate((4.2, 3.2, 2.2, 1.2)):
                if r - 1.3 <= far < r:
                    cap[x, 4 + y, z] = (43, 0) if y < 3 else (43, 0)
    for x in (0,):
        for y in (0, 1):
            wall.pop((x, y, -3))
    store |= {(-1, 0, 1): TNT, (0, 0, 1): TNT, (1, 0, 1): TNT, (0, 1, 1): TNT, (1, 0, 0): TNT}
    return recipe("object", wall=wall, cap=cap, store=store, tip={(0, 8, 0): WALL})


def powder():
    """Three kegs of powder on a pallet, with a keg set apart."""
    return recipe("object", pallet={(x, 0, z): SLAB for x in (0, 1, 2) for z in (0, 1)}, keg={(0, 1, 0): TNT, (1, 1, 0): TNT, (1, 1, 1): TNT, (1, 2, 0): TNT, (4, 0, 1): TNT})


def lamp():
    return recipe("object", post={(0, 0, 0): WALL, (0, 1, 0): FENCE, (0, 2, 0): FENCE}, light={(0, 3, 0): (TORCH, 5)})


# ---------------------------------------------------------------- what grows

def gorse(r=1.7, seed=0):
    """A low round bush in yellow bloom."""
    leaf, bloom = {}, {}
    for x in range(-3, 4):
        for z in range(-3, 4):
            for y in range(3):
                if (x / (r + .3 * (seed % 2))) ** 2 + (z / r) ** 2 + (y / 1.9) ** 2 <= 1:
                    leaf[x, y, z] = LEAF
    for x, z in sorted({(x, z) for x, _, z in leaf}):
        if (x * 7 + z * 11 + seed) % 5 < 3:
            bloom[x, max(y for a, y, c in leaf if (a, c) == (x, z)) + 1, z] = BLOOM
    return recipe("object", leaf=leaf, bloom=bloom)


def thorn(tall=6, reach=4, seed=0):
    """A thorn tree the wind has bent: the trunk runs out along x, and the crown lies flat behind it."""
    trunk, crown = {}, {}
    x = 0
    for y in range(-1, tall):
        trunk[x, y, 0] = BARK
        if y >= 1 and x < reach - 1 and (y + seed) % 2:
            x += 1
            trunk[x, y, 0] = BARK
    trunk |= {(1, -1, 0): BARK, (0, -1, 1): BARK, (0, -1, -1): BARK, (-1, -1, 0): BARK, (-1, 0, 0): BARK}
    for a in range(-6, 10):
        for z in range(-5, 6):
            for y in range(-1, 3):
                u = (a - x - 1.2) / (4.6 - y * .5)
                if u * u + (z / (3.3 - y * .5)) ** 2 + ((y - .3) / 2.1) ** 2 <= 1 and (a * 13 + z * 7 + y * 3 + seed) % 9:
                    crown[a, tall - 1 + y + (1 if a > x + 1 else 0) * (y > 9), z] = LEAF
    for k in (1, 2):
        trunk[x + k, tall, 0] = (17, 13)
    trunk[x, tall, 0] = BARK
    return recipe("tree", crown=crown, trunk=trunk)


# ---------------------------------------------------------------- houses

def straw_roof(w, d, base):
    """A hipped roof of straw over walls that reach to w and d."""
    straw = {}
    for x in range(-w - 1, w + 2):
        for z in range(-d - 1, d + 2):
            hip, top = min(w + 1 - abs(x), d + 1 - abs(z)), min(w, d) + 1
            long_side = w + 1 - abs(x) <= d + 1 - abs(z)
            way = (EAST if x < 0 else WEST) if long_side else (SOUTH if z < 0 else NORTH)
            if hip == top:
                straw[x, base + hip - 1, z], straw[x, base + hip, z] = (170, 4), (126, 2)
            else:
                straw[x, base + hip, z] = (THATCH, way)
    return straw


def lodge():
    """The long house of the quarrymen, 15 by 11, in which a team spawns: field stone under straw, a gate in front, bunks and a hearth."""
    w, d, wall, post, inside, cloth = 7, 5, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if (abs(x) == w or abs(z) == d) and not (abs(x) == w and abs(z) == d):
                for y in range(4):
                    wall[x, y, z] = MOSSY if (x * 3 + z * 7 + y) % 7 == 0 else COBBLE
    for x in (-w + 1, w - 1):
        for z in (-d + 1, d - 1):
            wall |= {(x, y, z): COBBLE for y in range(4)}
    for x in (-1, 0, 1):
        for y in range(3):
            wall.pop((x, y, -d))
    for x in (-2, 2):
        post |= {(x, y, -d): UP for y in range(4)}
        cloth |= {(2 * x, y, -d - 1): CLOTH for y in (1, 2)}
    post |= {(x, 3, -d): LYING_X for x in (-1, 0, 1)}
    for x in (-4, 4):
        wall[x, 1, -d] = wall[x, 2, -d] = wall[x, 1, d] = wall[x, 2, d] = (160, 7)
    for z in (-2, 2):
        wall[w, 1, z] = wall[-w, 1, z] = (160, 7)
        post |= {(x, y, z): UP for x in (-4, 4) for y in range(5)} | {(x, 5, z): LYING_X for x in range(-4, 5)}
    inside |= {(-6, 0, z): (35, 12) for z in (-1, 0, 1)} | {(6, 0, z): (35, 12) for z in (-1, 0, 1)}
    inside |= {(-1, 0, 4): COBBLE, (1, 0, 4): COBBLE, (0, 0, 4): (61, 2), **{(x, 1, 4): (44, 3) for x in (-1, 1)}, **{(0, y, 4): COBBLE for y in range(1, 10)}}
    inside |= {(-4, 3, z): (TORCH, 3 if z < 0 else 4) for z in (-1, 1)} | {(4, 3, z): (TORCH, 3 if z < 0 else 4) for z in (-1, 1)}
    return recipe("house", wall=wall, straw=straw_roof(w, d, 3), post=post, inside=inside, cloth=cloth, chimney={(0, 10, 4): COBBLE, (0, 11, 4): WALL})


def croft(w=3, d=5):
    """A cottage of field stone under straw, its door in front."""
    wall, inside, post = {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if (abs(x) == w or abs(z) == d) and not (abs(x) == w and abs(z) == d):
                for y in range(3):
                    wall[x, y, z] = MOSSY if (x * 3 + z * 7 + y) % 6 == 0 else COBBLE
    for x in (-w + 1, w - 1):
        for z in (-d + 1, d - 1):
            wall |= {(x, y, z): COBBLE for y in range(3)}
    for y in range(2):
        wall.pop((0, y, -d))
    post |= {(x, 2, -d): LYING_X for x in (-1, 0, 1)}
    for z in (-2, 2):
        wall[w, 1, z] = wall[-w, 1, z] = (160, 7)
    inside |= {(-w + 1, 0, z): (35, 12) for z in (0, 1)} | {(w - 1, 0, 0): (58, 0), (w - 1, 0, 1): (STAIR, EAST), (0, 1, -d + 1): (TORCH, 3)}
    inside |= {(0, 0, d - 1): (61, 2)} | {(0, y, d - 1): COBBLE for y in range(1, 9)}
    return recipe("house", wall=wall, straw=straw_roof(w, d, 2), post=post, inside=inside, chimney={(0, 9, d - 1): WALL})


def capstone():
    """The rock those who watch stand on: turf, a dolmen and a fire. Its y 0 is the floor."""
    rock, turf, thing = {}, {}, {}
    for x in range(-11, 12):
        for z in range(-9, 10):
            far = math.hypot(x / 10.8, z / 8.4) + .06 * math.sin(3 * math.atan2(z, x))
            if far <= 1:
                turf[x, 0, z] = (2, 0)
                deep = round(9 * (1 - far) ** .7) + 1
                for y in range(1, deep + 1):
                    rock[x, -y, z] = (3, 0) if y == 1 else (1, 3) if y in (4, 5) else STONE
    for part in dolmen()["parts"]:
        for x, y, z, *block in part["blocks"]:
            thing[x + 4, y + 1, z] = tuple(block)
    thing |= {(-7, 1, 0): (87, 0), (-7, 2, 0): (51, 0)} | {(-4, y, z): WALL if y < 2 else COBBLE for y in (1, 2) for z in (-2, 2)} | {(-7 + a, 1, b): (44, 3) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    return recipe("object", rock=rock, turf=turf, thing=thing)


ALL = {"menhir": menhir(), "menhir-tall": menhir(10, 3.9, 2.8, .12), "menhir-low": menhir(5, 3.4, 2.6, .1), "trilithon": trilithon(), "dolmen": dolmen(), "raising": raising(), "haul": haul(),
       "derrick": derrick(), "headframe": headframe(), "portal": portal(), "tram": tram(), "cut-blocks": cut_blocks(), "cut-blocks-high": cut_blocks(1), "shed": shed(), "powder-house": powder_house(),
       "powder": powder(), "lamp": lamp(), "gorse": gorse(), "gorse-wide": gorse(2.2, 1), "gorse-low": gorse(1.3, 2), "thorn": thorn(), "thorn-tall": thorn(7, 5, 1), "lodge": lodge(), "croft": croft(), "capstone": capstone()}
