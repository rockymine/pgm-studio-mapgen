"""What Last Chair builds block by block: chalets, a church with an onion dome, the grand hotel, a chair lift and what a winter village leaves outside.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks of white wool in a part named `cloth` are painted
in the team's colour by a rule of the spec."""
import math

SNOW, WHITE_SLAB, LAYER, ICE = (80, 0), (44, 7), 78, (174, 0)
SPRUCE, DARK, LOG, LYING_X, LYING_Z = (5, 1), (5, 5), (17, 1), (17, 5), (17, 9)
CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"    # the heads of the authors
STONE, COBBLE, WALL, FENCE, RAIL = (98, 0), (4, 0), (139, 0), (188, 0), (191, 0)
OCHRE, CREAM, TRIM, COPPER, COPPER_LIGHT = (24, 2), (159, 0), (155, 0), (168, 2), (168, 1)
GLASS, BARS, CLOTH, IRON, TORCH = (160, 4), (101, 0), (35, 0), (42, 0), 50
WOOD_STAIR, DARK_STAIR, STONE_STAIR = 134, 164, 109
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


def snow_on(x, z, deep, share=-.65):
    """The layer of snow at a place of a roof, `deep` layers where it lies whole, thinner where a patch ends, none where it has slid off."""
    much = math.sin(.55 * x + .3 * z + 1) + math.sin(.4 * x - .62 * z) - share
    return (LAYER, deep - 1 if much > .35 else max(0, deep // 2 - 1)) if much > 0 else None


def low_roof(w, front, back, base, roof, snow, gable, wall, eave=2):
    """A broad roof of half a block to a block along z, all of dark planks. Layers of snow lie on it in patches and even out its steps;
    where the snow has slid off, and along both verges, each step shows as a stair."""
    for x in range(-w - eave, w + eave + 1):
        k = w + eave - abs(x)
        y = base - 1 + (k + 1) // 2
        for z in range(front, back + 1):
            white = z not in (front, back) and snow_on(x, z, 4 if k % 2 else 8)
            roof[x, y, z] = DARK if white or not k % 2 and k or not x else (DARK_STAIR, EAST if x < 0 else WEST)
            if k % 2:
                roof[x, y - 1, z] = DARK
            if white:
                snow[x, y + 1, z] = white
        for z in wall:
            if abs(x) <= w:
                for y in range(base, base + (k - 1) // 2 + 1):
                    gable[x, y, z] = SPRUCE


def smoke_over(x, y, z):
    """Smoke that leaves a chimney at a place, widens as it climbs and drifts toward -x and -z."""
    web, pale, grey = (30, 0), (35, 0), (35, 8)
    cells = {(x, y + k, z): web for k in range(2)}
    for dx, dy, dz, wide in ((0, 2, 0, .8), (-1, 3, 0, 1.1), (-2, 5, -1, 1.5), (-4, 6, -2, 1.9)):
        for a in range(-2, 3):
            for b in range(-2, 3):
                for c in range(-2, 3):
                    far = math.dist((a, 1.3 * b, c), (0, 0, 0))
                    at = (x + dx + a, y + dy + b, z + dz + c)
                    if far <= wide and at[1] > y + 1:
                        cells[at] = web if far > wide - .5 and (at[0] + at[1] + at[2]) % 2 else grey if b < 0 else pale
    return cells


def flags(built, *places):
    """A recipe with a banner at each place, hung against the wall behind it: the team's colour over white peaks under a sun."""
    built["parts"].append({"name": "flag", "blocks": [[*at, 177, 2] for at in places],
                           "contents": [{"at": list(at), "color": "team", "patterns": [{"pattern": "bts", "color": "white"}, {"pattern": "mc", "color": "white"}]} for at in places]})
    return built


def chalet(w=4, d=4, floors=2, chimney=2, shop=False, lit=False):
    """A farmhouse of the mountains: a foot of stone, timber over it, a balcony under broad eaves. Its ridge runs along z."""
    wall, frame, glass, roof, snow, gable, rail, inside, cloth, sill, smoke = ({} for _ in range(11))
    tall = 4 * floors
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            rim = abs(x) == w or abs(z) == d
            for y in range(tall):
                if rim:
                    wall[x, y, z] = (COBBLE if y < 2 else STONE) if y < 3 else SPRUCE
            if rim:
                frame[x, 3, z] = LYING_Z if abs(x) == w else LYING_X
            elif floors > 1:
                frame[x, 3, z] = DARK
    for x in (-w, w):
        for z in (-d, d):
            for y in range(4, tall):
                frame[x, y, z] = LOG
            for y in range(3):
                frame[x, y, z] = STONE
    panes = [(x, z) for z in (-d, d) for x in range(-w + 2, w - 1, 2)] + [(x, z) for x in (-w, w) for z in range(-d + 2, d - 1, 2)]
    for level in range(floors):
        y = 4 * level + (2 if level else 1)
        for x, z in panes:
            if level == 0 and z == -d and abs(x) < 2:
                continue
            wall.pop((x, y, z), None)
            glass[x, y, z] = GLASS
            if level and abs(z) == d:                                                       # shutters in the team's colour
                for side in (-1, 1):
                    if (x + side, z) not in panes and abs(x + side) < w:
                        cloth[x + side, y, z] = CLOTH
            if level and abs(x) == w:                                                       # a sill under each window of the long sides
                sill[x + (1 if x > 0 else -1), y - 1, z] = (WOOD_STAIR, (WEST if x > 0 else EAST) + 4)
    for y in (0, 1):
        wall.pop((0, y, -d), None)
    frame[0, 2, -d] = LYING_X
    if shop:
        inside |= {(x, 0, -d + 2): DARK for x in (1, 2)}
    if floors > 1:                                                                          # the balcony and what carries it
        for x in range(-w, w + 1):
            for z in (-d - 1, -d - 2):
                rail[x, 3, z] = (126, 13)
            rail[x, 4, -d - 2] = FENCE if x % 3 else SPRUCE
            if x % 3 == 0 and abs(x) < w:
                rail[x, 5, -d - 2] = (18, 5)
        for x in (-w, w):
            rail[x, 4, -d - 1] = FENCE
            rail[x, 3, -d - 1] = rail[x, 3, -d - 2] = LYING_Z
            for y in range(3):
                rail[x, y, -d - 2] = FENCE
        for y in (4, 5):
            wall.pop((0, y, -d), None)
        glass.pop((0, 6, -d), None)
        wall[0, 6, -d] = SPRUCE
    low_roof(w, -d - 3 if floors > 1 else -d - 2, d + 2, tall, roof, snow, gable, (-d, d))
    frame |= {(0, tall, z): LYING_Z for z in range(-d - 1, d + 2)}
    glass[0, tall + 1, -d] = GLASS
    for y in range(tall - 1, tall + w // 2 + 4):
        frame[-chimney, y, 1] = frame[-chimney, y, 2] = COBBLE
    frame[-chimney, tall + w // 2 + 4, 1] = frame[-chimney, tall + w // 2 + 4, 2] = WALL
    if lit:
        smoke = smoke_over(-chimney, tall + w // 2 + 5, 1)
    if floors > 1:                                                                          # a ladder up to the bedroom
        inside |= {(w - 1, y, -d + 1): (65, 4) for y in range(4)} | {(-w + 1, 4, 0): (47, 0), (-w + 1, 5, 0): (47, 0), (0, 4, d - 1): DARK, (0, 5, d - 1): (TORCH, 5), (-1, 4, d - 1): (WOOD_STAIR, WEST)}
        frame.pop((w - 1, 3, -d + 1))
    inside |= {(-w + 1, 0, d - 1): (61, 3), (-w + 1, 1, d - 1): COBBLE, (-w + 1, 2, d - 1): COBBLE, (-w + 1, 0, d - 2): (118, 2), (w - 1, 0, d - 1): (47, 0), (w - 1, 1, d - 1): (47, 0),
               (w - 1, 0, 0): (WOOD_STAIR, EAST), (w - 2, 0, 0): FENCE, (w - 2, 1, 0): (171, 14), (-w + 1, 1, -d + 1): (TORCH, 1), (1 - w % 2, 1, d - 1): (TORCH, 4)}
    built = recipe("house", inside=inside, wall=wall | gable, glass=glass, cloth=cloth, sill=sill, rail=rail, snow=snow, roof=roof, smoke=smoke, frame=frame)
    return flags(built, (-2, 2, -d - 1), (2, 2, -d - 1)) if shop else built


def church():
    """A village church in ochre with white corners: a nave along z, a tower over its door and a dome of copper on it."""
    wall, trim, glass, roof, snow, dome, inside = ({} for _ in range(7))
    w, front, back, tall = 4, -3, 9, 8
    for x in range(-w, w + 1):
        for z in range(front, back + 1):
            if abs(x) == w or z in (front, back):
                for y in range(tall):
                    wall[x, y, z] = STONE if y == 0 else OCHRE
        h = w + 1 - abs(x)
        for z in range(front, back + 2):
            white = z <= back and snow_on(1.3 * x, z + 2, 8)
            roof[x, tall + h - 1, z] = DARK if white or not x else (DARK_STAIR, EAST if x < 0 else WEST)
            if white:
                snow[x, tall + h, z] = white
            if z in (front, back):
                for y in range(tall, tall + h - 1):
                    wall[x, y, z] = OCHRE
            elif x:
                roof[x, tall + h - 2, z] = DARK
    for z in range(front, back + 2):
        for side in (-1, 1):
            roof[side * (w + 1), tall - 1, z] = (DARK_STAIR, EAST if side < 0 else WEST)
    for x in (-w, w):
        for z in (front, back):
            for y in range(1, tall):
                trim[x, y, z] = TRIM
        for z in (0, 3, 6):
            for y in range(2, 6):
                wall.pop((x, y, z), None)
                glass[x, y, z] = (160, (14, 4, 11, 1)[(y + z) % 4])
            trim[x, 6, z] = trim[x, 1, z] = TRIM
    t = 2
    for x in range(-t, t + 1):                                                              # the tower
        for z in range(-7, -2):
            if abs(x) == t or z in (-7, -3):
                for y in range(19):
                    wall[x, y, z] = STONE if y == 0 else OCHRE
                for y in (7, 13, 18):
                    trim[x, y, z] = TRIM
            else:
                trim[x, 13, z] = DARK
    for x in (-t, t):
        for z in (-7, -3):
            for y in range(1, 19):
                trim[x, y, z] = TRIM
    for y in (15, 16):                                                                      # the belfry is open on each side
        for x, z in ((0, -7), (0, -3), (-t, -5), (t, -5)):
            wall.pop((x, y, z), None)
    trim[0, 17, -5] = LYING_Z
    trim[0, 17, -4] = trim[0, 17, -6] = LYING_Z
    inside[0, 16, -5] = (41, 0)
    for x, z in ((0, -8),):                                                                 # a clock face over the door
        glass[x, 10, -7] = (41, 0)
        for a, b in ((-1, 10), (1, 10), (0, 9), (0, 11)):
            trim[a, b, -7] = (173, 0)
    for z in (-7, -3):
        for x in (-1, 0, 1) if z == -7 else (-1, 0, 1):
            for y in range(3 if x == 0 else 2):
                wall.pop((x, y, z), None)
                trim.pop((x, y, z), None)
    for y, r in enumerate((3.2, 3.2, 3.4, 3.0, 2.2, 1.4, 1.0, 1.4, 1.0, .5, .5, .5)):         # the onion: out, in, a small lantern
        for x in range(-4, 5):
            for z in range(-4, 5):
                far = math.hypot(x, z)
                if far <= r and (far > r - 1.6 or y == 0):
                    dome[x, 19 + y, z - 5] = COPPER if (y + abs(x)) % 3 else COPPER_LIGHT
    dome |= {(0, 31, -5): (41, 0), (0, 32, -5): (41, 0), (-1, 32, -5): (41, 0), (1, 32, -5): (41, 0), (0, 33, -5): (41, 0)}
    for z in range(0, 7, 2):
        for x in (-3, -2, 2, 3):
            inside[x, 0, z] = (WOOD_STAIR, NORTH)
    inside |= {(x, 0, 8): TRIM for x in (-1, 0, 1)} | {(0, 1, 8): (41, 0)} | {(side * 3, 1, 8): (TORCH, 4) for side in (-1, 1)}
    return recipe("house", inside=inside, snow=snow, wall=wall, glass=glass, roof=roof, trim=trim, dome=dome)


def hotel():
    """The grand hotel a team spawns in: 19 wide, a stone hall, two floors of cream plaster, a steep white roof and a turret on each front corner."""
    w, d, tall = 9, 5, 13
    wall, trim, glass, roof, snow, inside, floor = ({} for _ in range(7))
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = STONE if y < 5 else CREAM
                for y in (4, 8, 12):
                    trim[x, y, z] = LYING_Z if abs(x) == w else LYING_X
            else:
                floor[x, 4, z] = SPRUCE
    for x in range(-w, w + 1, 3):
        for z in (-d, d):
            for y in range(5, tall):
                trim[x, y, z] = LOG
    for z in (-2, 2):
        for x in (-w, w):
            for y in range(5, tall):
                trim[x, y, z] = LOG
    for z in (-d, d):
        for x in (-8, -7, -5, -4, 4, 5, 7, 8, -2, -1, 1, 2):
            for y in ((1, 2) if abs(x) > 2 or z == d else ()) + (6, 7) * (abs(x) > 2 or z == d) + (10, 11):
                wall.pop((x, y, z), None)
                glass[x, y, z] = GLASS
    for x in range(-2, 3):                                                                  # the way in, under a porch that carries a balcony
        for y in range(4 if abs(x) < 2 else 0):
            wall.pop((x, y, -d), None)
            trim.pop((x, y, -d), None)
        for z in range(-d - 3, -d):
            trim[x, 4, z] = SPRUCE
            if z == -d - 3 or abs(x) == 2:
                trim[x, 5, z] = FENCE
        for y in (6, 7):
            if abs(x) < 2:
                wall.pop((x, y, -d), None)
                glass[x, y, -d] = GLASS
    for x in (-2, 2):
        for y in range(4):
            trim[x, y, -d - 3] = LOG
        trim[x, 3, -d] = (WOOD_STAIR, (EAST if x > 0 else WEST) + 4)
    for z in range(-d - 1, d + 2):                                                          # a steep roof along x, its ends hipped
        up = d + 1 - abs(z)
        for x in range(-w - 1, w + 2):
            h = min(up, w + 1 - abs(x))
            ridge, corner = h == up and not z, up == w + 1 - abs(x)
            white = h > 0 and snow_on(x, 1.4 * z, 8)
            roof[x, tall + h, z] = DARK if white or ridge or corner else (DARK_STAIR, (SOUTH if z < 0 else NORTH) if h == up else EAST if x < 0 else WEST)
            if white:
                snow[x, tall + h + 1, z] = white
            if h:
                roof[x, tall + h - 1, z] = DARK
            else:
                roof[x, tall, z] = DARK
    for x in (-5, 0, 5):                                                                    # dormers
        for y in (14, 15, 16):
            for dx in (-1, 0, 1):
                trim[x + dx, y, -d] = CREAM if y < 16 else DARK
                trim[x + dx, y, -d + 1] = CREAM if y < 16 and dx else DARK
        glass[x, 15, -d] = GLASS
        trim[x, 17, -d] = trim[x, 17, -d + 1] = DARK
        trim[x, 18, -d] = trim[x, 18, -d + 1] = (LAYER, 2)
    for side in (-1, 1):                                                                    # turrets
        cx, cz = side * w, -d
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                far = math.hypot(dx, dz)
                if 1.7 < far <= 2.6:
                    for y in range(17):
                        wall[cx + dx, y, cz + dz] = STONE if y < 5 else CREAM
                        trim.pop((cx + dx, y, cz + dz), None)
                        glass.pop((cx + dx, y, cz + dz), None)
                    for y in (4, 8, 12, 16):
                        trim[cx + dx, y, cz + dz] = DARK
                elif far <= 1.7:
                    for part in (wall, trim, glass, floor, roof, snow):
                        for y in range(26):
                            part.pop((cx + dx, y, cz + dz), None)
                for y in range(17, 26):
                    r = 3.4 * (1 - (y - 17) / 9)
                    if r - 1.5 < far <= r + .1:
                        roof[cx + dx, y, cz + dz] = COPPER if y % 3 else COPPER_LIGHT
                        trim.pop((cx + dx, y, cz + dz), None)
        roof[cx, 25, cz] = roof[cx, 26, cz] = COPPER
        roof[cx, 27, cz] = RAIL
        for y in (6, 7, 10, 11, 14):
            for dx, dz in ((0, -2), (side * 2, 0)):
                wall.pop((cx + dx, y, cz + dz), None)
                glass[cx + dx, y, cz + dz] = GLASS
    for x in (-4, 5):
        for y in range(15, 23):
            trim[x, y, 2] = trim[x, y, 3] = COBBLE
        trim[x, 23, 2] = trim[x, 23, 3] = WALL
    for x in (-1, 0, 1):
        for y in range(4):
            inside[x, y, d - 1] = STONE
    inside |= {(0, 0, d - 1): (61, 2), (0, 1, d - 1): BARS}
    inside |= {(x, 0, 0): (WOOD_STAIR, EAST if x > 0 else WEST) for x in (-6, 6)} | {(x, 0, 1): (WOOD_STAIR, EAST if x > 0 else WEST) for x in (-6, 6)}
    inside |= {(x, y, d - 1): (47, 0) for x in (-5, -4, 4, 5) for y in (0,)}
    inside |= {(side * 3, 2, -d + 1): (TORCH, 3) for side in (-1, 1)} | {(side * 3, 2, d - 1): (TORCH, 4) for side in (-1, 1)}
    smoke = smoke_over(-4, 24, 2)
    return flags(recipe("house", inside=inside, floor=floor, snow=snow, wall=wall, glass=glass, roof=roof, smoke=smoke, trim=trim), (-2, 3, -d - 4), (2, 3, -d - 4))


def station(top=False):
    """The house over an end of the lift: open to both sides along z, the great wheel under its roof at y 7."""
    post, roof, snow, wheel, booth, cloth = ({} for _ in range(6))
    for x in (-5, 5):
        for z in (-4, 0, 4):
            for y in range(9):
                post[x, y, z] = STONE if y < 2 else LOG
            post[x, 6, z] = LOG
        for z in range(-4, 5):
            post[x, 9, z] = LYING_Z
    for z in (-4, 0, 4):
        for x in range(-4, 5):
            post[x, 9, z] = LYING_X
        for side in (-1, 1):
            post[side * 4, 8, z] = (WOOD_STAIR, (EAST if side > 0 else WEST) + 4)
    low_roof(5, -6, 6, 10, roof, snow, {}, (), eave=1)
    for z in (-4, 4):
        for x in range(-4, 5):
            for y in range(10, 10 + (6 - abs(x) - 1) // 2 + 1):
                post.setdefault((x, y, z), SPRUCE)
    for x in range(-3, 4):                                                                  # the wheel lies flat, its hub hangs on the roof
        for z in range(-3, 4):
            far = math.hypot(x, z)
            if 2.2 < far <= 3.4:
                wheel[x, 7, z] = (173, 0)
            elif x == 0 or z == 0:
                wheel[x, 7, z] = IRON
    wheel[0, 8, 0] = IRON
    for x in (4, 5):                                                                        # the booth
        for z in range(-3, 0):
            booth[x, 0, z] = SPRUCE
            booth[x, 1, z] = GLASS
            booth[x, 2, z] = DARK
    for x in range(-4, 5):
        for z in ((4,) if not top else (-4,)):
            cloth[x, 8, z] = CLOTH if abs(x) < 3 else SPRUCE
    return recipe("object", post=post, snow=snow, roof=roof, wheel=wheel, booth=booth, cloth=cloth)


def pylon(tall=10):
    """A mast that carries both cables at `tall`, with rungs up its back."""
    mast = {(x, y, z): COBBLE for x in (-1, 0, 1) for z in (-1, 0, 1) for y in (0,)} | {(0, y, 0): IRON if y % 4 else (173, 0) for y in range(1, tall)}
    arm = {(x, tall - 1, 0): (173, 0) for x in range(-2, 3)}
    return recipe("object", mast=mast, arm=arm, rung={(0, y, 1): (65, 3) for y in range(1, tall - 1)} | {(0, y, 1): (65, 3) for y in range(1, 2)})


def cable(points, chairs=8):
    """Both ropes of the lift through [z, y] points with a sag between them, a chair every few blocks. x 0 is the middle of the lift."""
    rope, arm, seat, cloth = {}, {}, {}, {}
    heights = {}
    for (a, one), (b, two) in zip(points, points[1:]):
        for z in range(a, b + 1):
            t = (z - a) / (b - a)
            heights[z] = round(one + (two - one) * t - min(1.6, (b - a) / 15) * math.sin(math.pi * t))
    held = {z for z, _ in points}
    for side in (-3, 3):
        before = None
        for z, y in sorted(heights.items()):
            for h in range(min(y, before if before is not None else y), max(y, before if before is not None else y) + 1):
                if points[0][0] + 1 < z < points[-1][0] - 1:                                # the wheels carry it on
                    rope[side, h, z] = BARS
            before = y
        for z in range(points[0][0] + (6 if side < 0 else 10), points[-1][0] - 5, chairs):
            if any(abs(z - h) < 3 for h in held):
                continue
            y = heights[z]
            arm[side, y - 1, z] = arm[side, y - 2, z] = BARS
            for x in (side - 1, side, side + 1):
                seat[x, y - 3, z] = CLOTH if x == side else (WOOD_STAIR, SOUTH if side < 0 else NORTH)
            cloth[side, y - 3, z] = CLOTH
    return recipe("object", rope=rope, arm=arm, seat=seat, cloth=cloth)


def bridge(half=17):
    """A road of stone over the frozen lake on five arches, level with its banks. Its middle lies between two blocks."""
    deck, rail, pier = {}, {}, {}
    for z in range(-half, half):
        out = z if z >= 0 else -z - 1
        rise = 2 if out < 5 else 1 if out < 10 else 0
        for x in range(-4, 4):
            side = x if x >= 0 else -x - 1
            deck[x, rise, z] = STONE if side == 3 else (STONE_STAIR, NORTH if z >= 0 else SOUTH) if out in (4, 9) else (4, 0) if (side * 5 + out * 3) % 4 else (1, 5)
            if rise:
                deck[x, rise - 1, z] = STONE
            if out % 6 == 0 and out < 15:
                for y in range(-1, rise):
                    pier[x, y, z] = STONE
        for x in (-4, 3):
            rail[x, rise + 1, z] = STONE if out % 6 == 5 else WALL
            if out % 6 == 5:
                rail[x, rise + 2, z] = (TORCH, 5) if out % 12 == 5 else WHITE_SLAB
    return recipe("bridge", pier=pier, deck=deck, rail=rail)


def snowman():
    body = {(0, 0, 0): SNOW, (0, 1, 0): SNOW, (0, 2, 0): (86, 2)}
    return recipe("object", body=body, arm={(-1, 1, 0): FENCE, (1, 1, 0): FENCE}, cloth={})


def gate():
    """Two poles with a flag between them: what a slalom goes round."""
    return recipe("object", pole={(x, y, 0): FENCE for x in (0, 3) for y in range(3)}, cloth={(x, 2, 0): CLOTH for x in (1, 2)})


def rack():
    """Skis that lean on a rail."""
    post = {(x, y, 0): FENCE for x in (0, 5) for y in range(2)} | {(x, 1, 0): LYING_X for x in range(1, 5)} | {(x, 0, 0): FENCE for x in range(1, 5)}
    return recipe("object", post=post, ski={(x, y, 1): (171, c) for x, c in ((1, 14), (2, 4), (3, 11), (4, 14)) for y in (0,)} | {(x, 0, 1): (126, 1) for x in range(1, 5)})


def wood(long=5):
    pile = {(x, y, z): LYING_Z for x in range(long) for y in (0, 1) for z in (0, 1)} | {(x, 2, 1): LYING_Z for x in range(1, long - 1)}
    return recipe("object", pile=pile, snow={(x, 3, 1): (LAYER, 1) for x in range(1, long - 1)} | {(x, 2, 0): (LAYER, 0) for x in range(long)})


def sledge():
    run = {(x, 0, z): LYING_Z for x in (0, 2) for z in range(5)} | {(x, 1, z): SPRUCE for x in range(3) for z in range(5)}
    return recipe("object", run=run, load={(0, 2, 1): (25, 0), (1, 2, 1): SPRUCE, (2, 2, 1): (25, 0), (1, 3, 1): (25, 0), (0, 2, 3): LYING_X, (1, 2, 3): LYING_X, (2, 2, 3): LYING_X})


def lamp():
    return recipe("object", post={(0, 0, 0): WALL, (0, 1, 0): RAIL, (0, 2, 0): RAIL, (0, 3, 0): LOG, (1, 3, 0): (TORCH, 1), (-1, 3, 0): (TORCH, 2), (0, 3, 1): (TORCH, 3), (0, 3, -1): (TORCH, 4), (0, 4, 0): (LAYER, 2)})


def groomer():
    """The machine that combs the piste: tracks, a cab and a blade."""
    track = {(x, y, z): (173, 0) for x in (0, 1, 5, 6) for y in (0, 1) for z in range(1, 8) if not (y == 1 and z in (1, 7))}
    body = {(x, y, z): (159, 14) for x in range(2, 5) for y in (1, 2) for z in range(1, 8)} | {(x, 2, z): (159, 14) for x in range(7) for z in range(2, 7)}
    cab = {(x, y, z): (GLASS if z == 2 or x in (1, 5) else (159, 14)) for x in range(1, 6) for y in (3, 4) for z in range(2, 5) if x in (1, 5) or z in (2, 4)}
    cab |= {(x, 5, z): (159, 0) for x in range(1, 6) for z in range(2, 5)}
    blade = {(x, y, -1): IRON for x in range(7) for y in (0, 1)} | {(x, 1, 0): (173, 0) for x in (2, 4)}
    return recipe("object", track=track, body=body, cab=cab, blade=blade)


def crystals(seed=1):
    """Spears of ice that stand on a cave's floor."""
    ice = {}
    for n, (x, z) in enumerate(((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1), (0, -1))):
        for y in range((4, 3, 2, 2, 1, 1)[(n + seed * (n > 1)) % 6 if n > 1 else n]):
            ice[x, y, z] = ICE if (x + y + z) % 3 else (95, 3)
    top = max(y for x, y, z in ice if (x, z) == (1, 1))
    return recipe("object", ice=ice, light={(1, top + 1, 1): (TORCH, 5)})


def snowflake():
    """What stands over a monument: a flake of ice about a heart in the team's colour."""
    ice, heart = {}, {(x, y, 0): CLOTH for x in (-1, 0, 1) for y in (-1, 0, 1)}
    for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for k in range(2, 7):
            ice[a * k, b * k, 0] = ICE
        for side in (-1, 1):
            for k, long in ((4, 2), (6, 1)):
                for n in range(1, long + 1):
                    ice[a * k + side * b * n, b * k + side * a * n, 0] = TRIM if n == long else ICE
    for a in (-1, 1):
        for b in (-1, 1):
            for k in (2, 3):
                ice[a * k, b * k, 0] = TRIM
                ice[a * k, b * (k - 1), 0] = ICE
    return recipe("object", ice=ice, heart=heart)


def shrine():
    """Three blocks of obsidian between a foot of stone and a small roof of dark oak, over a hanging post."""
    sides = ((1, 0), (-1, 0), (0, 1), (0, -1))
    return recipe("object", post={(0, 0, 0): FENCE, (0, 1, 0): WALL}, body={(0, y, 0): (49, 0) for y in (3, 4, 5)}, holder={(0, 2, 0): STONE, (0, 6, 0): DARK},
                  slabs={(x, 2, z): (44, 13) for x, z in sides} | {(x, 6, z): (126, 5) for x, z in sides})


def spawn_pad():
    """Three by three in the floor: a beacon to wake on, and wool in the team's colour round it."""
    return recipe("object", beacon={(0, 0, 0): (138, 0)}, wool={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z})


def fishing():
    """A stool, a rod and a lantern by a hole in the ice."""
    return recipe("object", stool={(0, 0, 0): (WOOD_STAIR, SOUTH), (1, 0, 0): (25, 0), (1, 1, 0): (TORCH, 5)}, rod={(-1, 0, 0): FENCE, (-1, 1, 0): FENCE})


def refuge():
    """The island of those who watch: a horn of rock with a climbers' hut on its shoulder. Its y 0 is the floor, its block 0, 0, 0 the place they arrive on."""
    rock, snow, hut, roof, cross = {}, {}, {}, {}, {}
    for x in range(-11, 12):
        for z in range(-11, 12):
            a, far = math.atan2(z, x), math.hypot(x, z)
            for y in range(1, 15):
                if far <= 9.4 * (1 - (y / 15) ** 1.6) * (1 + .1 * math.sin(3 * a + 2) + .05 * math.sin(7 * a)):
                    rock[x, -y, z] = (1, 5) if (x + 2 * y + z) % 5 < 2 else (1, 0)
            if (x, -1, z) in rock:
                snow[x, 0, z] = SNOW
                peak = 13 - 2.0 * math.hypot(x - 6, z + 3)
                for y in range(1, 1 + max(0, round(peak))):
                    (snow if y == round(peak) or y == round(peak) - 1 and y > 6 else rock)[x, y, z] = SNOW if y >= round(peak) - 1 and y > 5 else (1, 5) if (x + y + z) % 3 else (1, 0)
    for x in range(-1, 4):
        for z in range(3, 8):
            if (x in (-1, 3) or z in (3, 7)) and not (x == -1 and z == 5):
                for y in range(1, 4):
                    hut[x, y, z] = LOG if x in (-1, 3) and z in (3, 7) else SPRUCE if y > 1 else COBBLE
            if x == -1 and z == 5:
                hut[x, 3, z] = LYING_Z
        for z in range(2, 9):
            roof[x, 4 + (2 - abs(z - 5) // 2), z] = DARK
            roof[x, 5 + (2 - abs(z - 5) // 2), z] = (LAYER, 1 if abs(z - 5) % 2 else 4)
            roof[x, 3 + (2 - abs(z - 5) // 2), z] = DARK
    hut |= {(-2, 1, 3): RAIL, (-2, 2, 3): (TORCH, 5)}
    top = max(y for x, y, z in {**rock, **snow} if (x, z) == (6, -3))
    cross |= {(6, top + k, -3): LOG for k in range(1, 6)} | {(5, top + 4, -3): LYING_X, (7, top + 4, -3): LYING_X}
    rock, snow, hut, roof, cross = ({(x + 2, y, z): block for (x, y, z), block in part.items()} for part in (rock, snow, hut, roof, cross))
    heads = [(-5, 2, -2), (-5, 2, 3)]                                                       # over the map's name, beside the head over the authors
    built = recipe("object", rock=rock, snow=snow, hut=hut, roof=roof, cross=cross, heads={at: (144, 1) for at in heads})
    next(part for part in built["parts"] if part["name"] == "heads")["contents"] = [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]
    return built


LIFT = [(22, 20), (29, 20), (41, 36), (69, 40), (78, 38), (84, 38)]                                             # z and y of the ropes over the map's own floor
ALL = {"chalet": chalet(lit=True), "chalet-long": chalet(4, 6, 2, -2, lit=True), "chalet-low": chalet(3, 4, 1, 1), "shop": chalet(5, 4, 2, 3, True), "church": church(), "hotel": hotel(),
       "station": station(), "station-top": station(True), "pylon": pylon(16), "pylon-low": pylon(13), "cable": cable(LIFT), "bridge": bridge(), "snowman": snowman(), "gate": gate(),
       "rack": rack(), "wood": wood(), "sledge": sledge(), "lamp": lamp(), "groomer": groomer(), "crystals": crystals(), "crystals-2": crystals(3), "fishing": fishing(), "snowflake": snowflake(), "shrine": shrine(), "spawn-pad": spawn_pad(), "refuge": refuge()}
