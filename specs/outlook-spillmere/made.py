"""What Spillmere builds block by block: a cottage and a mill, a bridge, and what lives and grows round a pond.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks of white wool in a part named `cloth` are painted
in the team's colour by a rule of the spec."""
import math

PLASTER, COBBLE, MOSSY, BRICK, WALL = (155, 0), (4, 0), (48, 0), (98, 0), (139, 0)
UP, LYING_X, LYING_Z, BARK, OAK = (162, 1), (162, 5), (162, 9), (17, 12), (5, 0)
FENCE, CLOTH, LEAF, TORCH, WHITE = (85, 0), (35, 0), (18, 4), 50, (35, 0)
TILE, BROOK, WOOD = 108, 109, 53                                                            # brick, stone brick and oak stairs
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


def fill(x0, x1, y0, y1, z0, z1, block):
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


# ---------------------------------------------------------------- houses

def cottage(w=5, d=4, gate=False, wheel=False):
    """A cottage 2w + 1 by 2d + 1 under a steep roof of brick: white walls in dark timber, a porch, boxes of flowers and a round window.

    `gate` leaves the front open three wide for a spawn, `wheel` hangs a mill wheel on its right side."""
    wall, post, glass, roof, inside, porch, cloth, chimney, bloom = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(4):
                    wall[x, y, z] = COBBLE if y == 0 else PLASTER
                post[x, 4, z] = LYING_X if abs(z) == d else LYING_Z
    for x in (-w, w):
        for z in (-d, d):
            post |= {(x, y, z): UP for y in range(5)}
        for z in range(-d, d + 1):                                                          # the gable
            for y in range(5, 5 + d - abs(z)):
                wall[x, y, z] = PLASTER
        for y in range(5, 5 + d):
            post[x, y, 0] = UP
        glass |= {(x, y, z): (102, 0) for y in (2, 3) for z in (-2, 2)} | {(x, 6, z): (102, 0) for z in (-1, 1)}
    for x in range(-w - 1, w + 2):
        for z in range(-d - 1, d + 2):
            y = 4 + d + 1 - abs(z)
            edge = abs(x) == w + 1
            if z:
                roof[x, y, z] = (164 if edge else TILE, SOUTH if z < 0 else NORTH)
                if edge:
                    roof[x, y - 1, z] = (164, (NORTH if z < 0 else SOUTH) + 4)
            else:
                roof[x, y, z] = (5, 5) if edge else (45, 0)
                roof[x, y + 1, z] = (126, 5) if edge else (44, 4)
    openings = (-1, 0, 1) if gate else (0,)
    for x in openings:
        for y in range(3 if gate else 2):
            wall.pop((x, y, -d), None)
    side = 2 if gate else 1
    post |= {(x, y, -d): UP for x in (-side, side) for y in range(4)}
    for x in (-w + 2, w - 2):
        glass |= {(x, y, -d): (102, 0) for y in (2, 3)} | {(x, y, d): (102, 0) for y in (2, 3)}
        porch[x, 1, -d - 1] = (164, SOUTH + 4)
        bloom[x, 2, -d - 1] = (38, 7 if x < 0 else 5)
    if gate:
        cloth |= {(x, 3, -d - 1): CLOTH for x in (-1, 0, 1)}
        porch |= {(x, 3, -d - 1): (164, EAST if x < 0 else WEST) for x in (-2, 2)}
    else:
        porch |= {(x, 3, -d - 1): (TILE, SOUTH) for x in (-1, 0, 1)} | {(x, 0, -d - 1): (44, 3) for x in (0,)}
    for y in range(12):
        chimney[w - 1, y, d - 1] = COBBLE
    chimney[w - 1, 12, d - 1] = WALL
    inside |= {(x, 0, z): (171, 12) for x in range(-w + 2, w - 1) for z in range(-1, 2)} if not gate else {}
    inside |= {(-w + 1, 0, d - 1): (47, 0), (-w + 1, 1, d - 1): (47, 0), (-w + 1, 0, d - 2): (58, 0), (w - 1, 0, 0): (WOOD, EAST), (w - 1, 0, d - 2): (61, 4), (w - 2, 0, d - 1): (118, 3),
               (-1, 3, d - 1): (TORCH, 4), (1, 3, d - 1): (TORCH, 4)}
    turning = {}
    if wheel:
        for y in range(-4, 5):
            for z in range(-4, 5):
                far = math.hypot(y, z)
                if 3.2 <= far < 4.4:
                    turning[w + 2, y + 2, z] = turning[w + 3, y + 2, z] = (5, 5)
                elif far < 3.2 and (y == 0 or z == 0):
                    turning[w + 2, y + 2, z] = LYING_Z if y == 0 and z else UP
        turning[w + 1, 2, 0] = turning[w + 2, 2, 0] = turning[w + 3, 2, 0] = LYING_X
        roof = {place: block for place, block in roof.items() if place[0] <= w + 1}
    return recipe("house", wall=wall, glass=glass, roof=roof, post=post, porch=porch, bloom=bloom, inside=inside, cloth=cloth, chimney=chimney, wheel=turning)


# ---------------------------------------------------------------- the bridge

def bridge(half=17):
    """Half an arch of stone brick, six wide, from its crown at x 0 to the bank; the other half is its turned copy. y 0 is the bank's top course."""
    stone, deck, rail, light = {}, {}, {}, {}
    top = lambda x: math.floor(2 * (1 + 2.6 * math.cos(math.pi * min(x, half) / (2 * half)) ** 2)) / 2
    for x in range(half + 1):
        high = top(x)
        full = math.floor(high)
        low = round(1.4 - 9 * (x / half) ** 2.4)
        for z in range(-4, 4):
            edge = z in (-4, 3)
            for y in range(min(low, full - 1), full):
                stone[x, y, z] = (98, 1) if (x * 5 + y * 3 + z) % 9 == 0 else BRICK
            if high > full and not edge:
                deck[x, full, z] = (44, 5)
            if edge:
                rail[x, full, z] = BRICK
                rail[x, full + 1, z] = BRICK if x % 6 == 0 else (44, 5)
                if x % 6 == 0:
                    rail[x, full + 2, z] = WALL
                    light[x, full + 3, z] = (TORCH, 5)
    return recipe("bridge", stone=stone, deck=deck, rail=rail, light=light)


# ---------------------------------------------------------------- what lives here

def swan():
    """A swan at rest on the water; it looks toward -z."""
    body = {(x, 0, z): WHITE for x in (-1, 0, 1) for z in range(-1, 3)} | {(0, 0, -2): WHITE, (0, 0, 3): WHITE, (0, 1, 3): (44, 7)}
    body |= {(x, 1, z): WHITE for x in (-1, 1) for z in (0, 1)} | {(0, 1, z): (44, 7) for z in (0, 1, 2)} | {(x, 1, 2): (156, NORTH) for x in (-1, 1)}
    neck = {(0, y, -2): WHITE for y in (1, 2, 3)} | {(0, 4, -2): (44, 7)}
    face = {(0, 3, -3): (126, 1), (1, 3, -2): (77, 1), (-1, 3, -2): (77, 2)}
    return recipe("object", body=body, neck=neck, face=face)


def frog(pad=True):
    """A great frog. It looks toward -z."""
    skin, light, dark = (159, 5), (159, 4), (159, 13)
    body, belly, eye = {}, {}, {}
    for x in range(-5, 6):
        for y in range(8):
            for z in range(-5, 7):
                if (x / 4.4) ** 2 + ((y - 2.6 + z * .25) / 3) ** 2 + (z / 5.2) ** 2 <= 1:
                    body[x, y, z] = skin
                    if y < 3 and z < -2:
                        belly[x, y, z] = light
    for side in (-1, 1):
        for x, y, z in ((4, 0, 3), (4, 1, 3), (5, 0, 2), (5, 1, 2), (5, 0, 1), (5, 1, 1), (5, 0, 0), (5, 0, -1), (5, 2, 2), (4, 2, 2), (3, 0, -5), (3, 0, -6), (3, 1, -5), (4, 0, -6), (2, 0, -6)):
            body[side * x, y, z] = dark if z < -5 or (x, y) == (5, 0) else skin
        top = max(y for a, y, c in body if a == side * 2 and c == -3)
        for y in (1, 2):
            for a in (2, 3):
                eye[side * a, top + y, -3] = skin
                eye[side * a, top + y, -2] = skin
        eye[side * 2, top + 1, -4] = eye[side * 3, top + 1, -4] = (173, 0)
        eye[side * 2, top + 2, -4] = eye[side * 3, top + 2, -4] = (35, 4)
    return recipe("object", body=body, belly=belly, eye=eye)


def lily():
    """The leaf those who watch stand on, with a frog and a flower. Its y 0 is the floor, x 0 the middle, and the view is toward -x."""
    leaf, rim, root, bloom, sit = {}, {}, {}, {}, {}
    for x in range(-11, 13):
        for z in range(-11, 12):
            far, way = math.hypot(x, z), math.atan2(z, x)
            if far <= 10.6 and not (far > 2 and abs(way - 2.4) < .16):
                vein = far > 1 and min(abs((way - k * math.tau / 9 + math.pi) % math.tau - math.pi) for k in range(9)) * far < .6
                leaf[x, 0, z] = (159, 5) if vein else (159, 13)
                if far > 9.4:
                    rim[x, 1, z] = (171, 13)
    for k in range(3):
        for y in range(1, 9 - 2 * k):
            root[k - 1 + (y > 4), -y, k % 2 - 1 + (k == 2)] = (159, 13) if y % 3 else (159, 12)
    root |= {(x, -1, z): (159, 13) for x in (-1, 0, 1) for z in (-1, 0, 1)}
    for part in frog()["parts"]:
        for x, y, z, *block in part["blocks"]:
            sit[z + 5, y + 1, -x] = tuple(block)
    for k in range(6):
        a = math.tau * k / 6
        for r, y in ((1, 1), (2, 1), (2, 2)):
            bloom[-4 + round(r * math.cos(a)), y, 6 + round(r * math.sin(a))] = (35, 6) if y > 1 else (35, 0)
    bloom[-4, 1, 6] = bloom[-4, 2, 6] = (35, 4)
    post = {(-4, y, z): FENCE for y in (1,) for z in (-2, 2)}
    return recipe("object", root=root, leaf=leaf, rim=rim, bloom=bloom, sit=sit, post=post)


# ---------------------------------------------------------------- what grows

def bush(r=1.7, tint=6, seed=0):
    """A low round bush in bloom."""
    leaf, bloom = {}, {}
    for x in range(-3, 4):
        for z in range(-3, 4):
            for y in range(4):
                if (x / (r + .4 * (seed % 2))) ** 2 + (z / r) ** 2 + (y / (r + .3)) ** 2 <= 1:
                    leaf[x, y, z] = LEAF
    for x, z in sorted({(x, z) for x, _, z in leaf}):
        top = max(y for a, y, c in leaf if (a, c) == (x, z))
        if (x * 7 + z * 11 + seed) % 5 < 3:
            bloom[x, top + 1, z] = (171, tint if (x + z) % 3 else 0)
    return recipe("object", leaf=leaf, bloom=bloom)


def orchard_tree(seed=0):
    """A round apple tree."""
    trunk = {(0, y, 0): BARK for y in range(-1, 6)} | {(1, 4, 0): (17, 4), (-1, 5, 0): (17, 4)}
    crown = {}
    for x in range(-4, 5):
        for y in range(3, 10):
            for z in range(-4, 5):
                bump = .35 * math.sin(x * 1.7 + seed) + .35 * math.cos(z * 1.9 + y + seed)
                if (x / 3.7) ** 2 + ((y - 6.2) / 2.9) ** 2 + (z / 3.7) ** 2 <= 1 + bump * .35:
                    crown[x, y, z] = LEAF
    fruit = {place: (35, 14) for place in sorted(crown) if (place[0] * 5 + place[1] * 3 + place[2] * 7 + seed) % 17 == 0 and any((place[0] + a, place[1], place[2] + b) not in crown for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return recipe("tree", crown=crown, trunk=trunk, fruit=fruit)


def garden():
    """A bed of vegetables 7 by 5 in a fence, and the man of straw who watches it."""
    ring = {(x, 0, z): FENCE for x in range(7) for z in range(6) if (x in (0, 6) or z in (0, 5)) and (x, z) != (3, 0)}
    soil = {(x, 0, z): (86, 1) if (x, z) in ((1, 1), (5, 4)) else (103, 0) if (x, z) == (5, 1) else (18, 4) for x in (1, 2, 4, 5) for z in range(1, 5) if (x + z) % 2 == 0 or x in (1, 5)}
    man = {(3, 0, 3): FENCE, (3, 1, 3): FENCE, (3, 2, 3): (170, 0), (2, 2, 3): FENCE, (4, 2, 3): FENCE, (3, 3, 3): (86, 2)}
    return recipe("object", ring=ring, soil=soil, man=man)


def jetty(long=6):
    """Planks out over the water along -z, with a lamp at the end."""
    plank = {(x, 0, -z): (126, 0) for x in (0, 1, 2) for z in range(long)}
    return recipe("object", plank=plank, post={(x, 0, -z): (17, 0) for x in (0, 2) for z in (long - 1,)} | {(0, 1, 1 - long): FENCE, (0, 2, 1 - long): FENCE}, light={(0, 3, 1 - long): (TORCH, 5)})


def boat():
    """An open rowing boat along z."""
    hull = {(x, 0, z): (WOOD, EAST + 4 if x < 0 else WEST + 4) for x in (-2, 2) for z in range(5)} | {(x, 0, z): (WOOD, SOUTH + 4 if z < 0 else NORTH + 4) for x in (-1, 0, 1) for z in (-1, 5)}
    return recipe("object", hull=hull, bench={(x, 0, z): (126, 8) if z in (1, 3) else (126, 0) for x in (-1, 0, 1) for z in range(5)})


def weir(drop=14):
    """The weir along z that the pond spills over: two cheeks of stone, stones to step across on, and the water that falls beyond. y 0 is the water's course."""
    cheek, step, water = {}, {}, {}
    for side in (-1, 1):
        for x in range(-7, 1):
            for z in (3, 4):
                cheek[x, 0, side * z] = cheek[x, -1, side * z] = (98, 1) if (x + z) % 3 == 0 else BRICK
                if x in (-7, 0):
                    cheek[x, 1, side * z] = BRICK if z == 4 else (44, 5)
        for y in range(-drop, 0):
            cheek[0, y, side * 3] = BRICK
    bank = {(x, y, side * z): (2, 0) if y == 0 else (3, 0) for side in (-1, 1) for z in (5, 6, 7) for x in (-2, -1) for y in (0, -1, -2)}
    for z in (-2, 0, 2):
        for x in (-5, -4):
            step[x, 0, z] = step[x, -1, z] = COBBLE
            step[x, 1, z] = (44, 3)
    for z in range(-2, 3):
        for y in range(-drop + 1, 1):
            water[1, y, z] = (9, 0)
    return recipe("object", water=water, cheek=cheek, step=step, bank=bank)


def lamp():
    return recipe("object", post={(0, 0, 0): WALL, (0, 1, 0): FENCE, (0, 2, 0): FENCE}, light={(0, 3, 0): (TORCH, 5)})


def bench():
    return recipe("object", seat={(x, 0, 0): (WOOD, SOUTH) for x in (0, 1, 2)})


def wood():
    """Split logs in a stack."""
    return recipe("object", log={(x, y, 0): (17, 8) for x in range(4) for y in range(2) if x < 4 - y} | {(x, 0, 1): (17, 8) for x in range(1, 4)})


ALL = {"cottage": cottage(), "cottage-spawn": cottage(6, 4, gate=True), "mill": cottage(4, 3, wheel=True), "bridge": bridge(), "swan": swan(), "frog": frog(), "lily": lily(), "bush-pink": bush(1.9, 6), "bush-blue": bush(2.3, 3, 1),
       "bush-white": bush(1.6, 4, 2), "bush-green": bush(2, 13, 3), "apple": orchard_tree(), "apple-low": orchard_tree(2), "garden": garden(), "jetty": jetty(), "boat": boat(), "weir": weir(), "lamp": lamp(), "bench": bench(), "wood": wood()}
