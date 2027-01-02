"""What stands on the land of Jadewater, block by block: the karst towers, the stair, the gate, the temple and the rest.

Every function answers a recipe. A recipe faces north, its y 0 is the course it stands on, and `turn` of a piece turns it.
"""
import math
import random

import land
from spec_helpers import fill, recipe

STONE, ANDESITE, POLISHED, COBBLE, MOSSY = (1, 0), (1, 5), (1, 6), (4, 0), (48, 0)
GRASS, DIRT, GRAVEL = (2, 0), (3, 0), (13, 0)
JUNGLE, PINE, PINE_WOOD = (18, 7), (18, 5), (17, 13)
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))
STUDIO, HOLDER = "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371", 2       # the second head over the signs, and its course over the floor
VINE = {(0, 1): 1, (-1, 0): 2, (0, -1): 4, (1, 0): 8}            # the way to the block that the vine hangs on


# ── karst ─────────────────────────────────────────────────────────────────────────────────────────────────

def bumps(seed, x, y, z, wide, tall):
    """A smooth number in -1..1, `wide` blocks across and `tall` blocks high from bump to bump."""
    i = math.floor(y / tall)
    t = y / tall - i
    t = t * t * (3 - 2 * t)
    return 2 * (land.noise(seed + 17 * i, x, z, wide) * (1 - t) + land.noise(seed + 17 * (i + 1), x, z, wide) * t) - 1


def tower_body(seed, lobes, rough=1.25, foot=.5):
    """The places of a tower grown from `lobes`, each (x, z, radius, height, lean along x, lean along z): steep flanks with
    upright folds, a foot that runs out into the ground, and a round head."""
    body = set()
    for x0, z0, r, h, lx, lz in lobes:
        reach = math.ceil(r * 1.7 + 3)
        for y in range(h + 2):
            t = y / h
            head = math.sqrt(max(0, 1 - ((t - .62) / .4) ** 2)) if t > .62 else 1
            wide = r * (head * (1 + .07 * math.sin(6 * t + seed)) + foot * math.exp(-y / (.11 * h)))
            cx, cz = x0 + lx * t, z0 + lz * t
            for x in range(math.floor(cx) - reach, math.ceil(cx) + reach + 1):
                for z in range(math.floor(cz) - reach, math.ceil(cz) + reach + 1):
                    away = math.hypot(x - cx, z - cz)
                    if away > wide + 3:
                        continue
                    fold = rough * bumps(seed, x, y, z, 4.2, 15) + .55 * rough * bumps(seed + 5, x, y, z, 9, 5)
                    if away < wide + fold * min(1, r / 5):
                        body.add((x, y, z))
    return body


def eased(body, rounds=2):
    """A body without lone knobs and holes, every block of it held from below by the rest."""
    near = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    for _ in range(rounds):
        count = {}
        for x, y, z in body:
            for i, j, k in near:
                count[x + i, y + j, z + k] = count.get((x + i, y + j, z + k), 0) + 1
        body = {p for p in body if count.get(p, 0) >= 3 or p[1] == 0} | {p for p, n in count.items() if n >= 4 and p[1] >= 0}
    todo = [p for p in body if p[1] == 0]
    held = set(todo)
    while todo:
        x, y, z = todo.pop()
        for i, j, k in near:
            p = (x + i, y + j, z + k)
            if p in body and p not in held:
                held.add(p)
                todo.append(p)
    return held


def pine(at, seed, tall=5):
    """A small bent pine with flat pads of needles, as it grows on bare rock."""
    draw = random.Random(seed)
    x, y, z = at
    dx, dz = draw.choice(SIDES)
    wood, pads = {}, {}
    for i in range(tall):
        if i in (2, 4):
            wood[x, y + i, z] = PINE_WOOD
            x, z = x + dx, z + dz
            if i == 4:
                dx, dz = dz, dx
        wood[x, y + i, z] = PINE_WOOD
    def pad(px, py, pz, r):
        for i in range(-r, r + 1):
            for k in range(-r, r + 1):
                if i * i + k * k <= r * r + .5:
                    pads[px + i, py, pz + k] = PINE
    pad(x, y + tall, z, 3 if tall > 5 else 2)
    pad(x, y + tall + 1, z, 1)
    for i, r in ((2, 2),) if tall < 6 else ((2, 2), (4, 2)):
        side = draw.choice(SIDES)
        px, pz = at[0] + side[0] * 2, at[2] + side[1] * 2
        wood[at[0] + side[0], y + i, at[2] + side[1]] = PINE_WOOD
        pad(px, y + i, pz, 1)
        pads[px, y + i + 1, pz] = PINE
    return {**pads, **wood}


def ore(seed, body):
    """Small nests of ore in the faces of a rock: 2 to 4 blocks of coal, now and then of iron or lapis."""
    draw = random.Random(seed + 90)
    near = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    face = sorted(p for p in body if p[1] > 1 and any((p[0] + i, p[1], p[2] + k) not in body for i, k in SIDES))
    nests = {}
    for _ in range(len(face) // 75):
        x, y, z = draw.choice(face)
        kind = draw.choice(((16, 0), (16, 0), (16, 0), (15, 0), (15, 0), (21, 0)))
        nests[x, y, z] = kind
        for _ in range(draw.randint(1, 3)):
            i, j, k = draw.choice(near)
            x, y, z = x + i, y + j, z + k
            if (x, y, z) in body:
                nests[x, y, z] = kind
    return nests


def dressed(seed, body, pines=2, green=.42):
    """The recipe of a rock body: its stone in large upright patches, turf on its ledges and head, shrubs, vines and pines."""
    draw = random.Random(seed)
    high = max(y for _, y, _ in body)
    rock, turf, shrub, vines, trees = {}, {}, {}, {}, {}
    for x, y, z in body:
        tone = bumps(seed + 40, x, y, z, 5, 11)
        rock[x, y, z] = ANDESITE if tone > .35 else MOSSY if y < 3 and tone < -.2 else COBBLE if bumps(seed + 41, x, y, z, 4, 4) > .28 else STONE
    rock.update(ore(seed, body))
    tops = [(x, y, z) for x, y, z in sorted(body) if (x, y + 1, z) not in body and y > 3]
    for x, y, z in tops:
        level = sum((x + i, y + 1, z + k) not in body for i in (-1, 0, 1) for k in (-1, 0, 1))
        share = land.noise(seed + 60, x, z, 6)
        if level >= 5 and (y > .72 * high or share > green):
            turf[x, y, z] = GRASS
            for down in range(1, 1 + draw.randint(0, 2)):        # none, one or two of earth under the turf
                if (x, y - down, z) in body:
                    turf[x, y - down, z] = DIRT
            if land.noise(seed + 61, x, z, 3.5) > .55:
                shrub[x, y + 1, z] = JUNGLE
                if land.noise(seed + 61, x, z, 3.5) > .72:
                    shrub[x, y + 2, z] = JUNGLE
    flat = [p for p in tops if p in turf and all((p[0] + i, p[1], p[2] + k) in body for i, k in SIDES)]
    flat.sort(key=lambda p: -p[1] + 9 * draw.random())
    stood = []
    for p in flat:
        if len(stood) < pines and all(math.dist(p, q) > 6 for q in stood):
            stood.append(p)
            trees.update({q: b for q, b in pine((p[0], p[1] + 1, p[2]), seed + len(stood), 5 + len(stood) % 2).items() if q not in body})
    taken = set(body) | set(shrub) | set(trees)
    for x, y, z in tops:
        for i, k in SIDES:
            at = (x + i, y, z + k)
            if (x, y, z) in turf and at not in taken and draw.random() < .3:
                for down in range(draw.randint(2, 8)):
                    p = (x + i, y - down, z + k)
                    if p in taken or (x, y - down, z) not in body or p[1] < 3:
                        break
                    vines[p] = (106, VINE[-i, -k])
    return recipe("object", vines=vines, rock=rock, turf=turf, shrub=shrub, pines=trees)


def karst(seed, lobes, pines=2, rough=1.25, foot=.5):
    return dressed(seed, eased(tower_body(seed, lobes, rough, foot)), pines)


def arch(seed=7):
    """The stone gate in the middle of the lake, its own half turn about 0, 0: one long rock with a way through it that is
    about 11 wide and 13 high."""
    lobes = [(-13, -3, 6, 28, 1, 1), (-17, 2, 4.4, 17, 0, 0), (-7, 0, 5.4, 23, 1, 0), (-2, 0, 5, 22, 0, 0), (-12, 4, 3.6, 12, 0, 0)]
    half = tower_body(seed, lobes, foot=.4)
    body = half | {(-1 - x, y, -1 - z) for x, y, z in half}
    body = {(x, y, z) for x, y, z in body
            if ((x + .5 - .22 * (z + .5)) / (5.6 + .9 * bumps(seed + 2, 0, y, 0, 5, 4))) ** 2 + (max(0, y - 4) / 9.5) ** 2 > 1}
    body = eased(body)
    return body & {(-1 - x, y, -1 - z) for x, y, z in body}


def half_turned(made):
    """A recipe whose side x < 0 is the half turn of its side x >= 0."""
    other = {1: 4, 4: 1, 2: 8, 8: 2}
    for part in made["parts"]:
        kept = [row for row in part["blocks"] if row[0] >= 0]
        part["blocks"] = kept + [[-1 - x, y, -1 - z, block, other[data] if block == 106 else data] for x, y, z, block, data in kept]
    return made


KARST = {
    "needle": (11, [(0, 0, 5, 33, 1.5, -1), (5, 2, 3.6, 21, 0, 1), (-4, 4, 3, 13, -1, 0)], 2),
    "twins": (23, [(-4, 0, 5, 24, -1.5, 0), (5, 2, 4.6, 30, 1, -1), (0, -5, 3, 12, 0, 0)], 3),
    "hump": (31, [(0, 0, 6, 19, 1, 0), (6, -3, 3.6, 11, 1, 0)], 2),
    "wall": (47, [(-7, 2, 6, 27, 0, 0), (2, 0, 6.6, 36, 1, 0), (10, 3, 5, 22, 1, 0), (-13, 4, 4, 15, 0, 0)], 4),
    "stone": (59, [(0, 0, 2.1, 3, 0, 0), (2, 1, 1.5, 2, 0, 0)], 0),
    "stub": (53, [(0, 0, 3.4, 9, 0, 0), (3, 2, 2.4, 5, 0, 0)], 1),
}


# ── timber and roofs ──────────────────────────────────────────────────────────────────────────────────────

POST, BEAM_X, BEAM_Z, PLANK = (162, 1), (162, 5), (162, 9), (5, 5)
LOW, UPPER, TIMBER = (126, 5), (126, 13), 164                    # half blocks and stairs of dark oak
PLASTER, LATTICE, JADE, GOLD = (155, 0), (191, 0), (168, 2), (41, 0)
BRICK, MOSSBRICK, CAP, STEP, WALL = (98, 0), (98, 1), (44, 5), 109, (139, 0)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                            # what a stair climbs toward; 4 more turns it head down
TORCH, LADDER = 50, 65


def uneven(x, z):
    """True in patches of two or three blocks."""
    return land.noise(91, x + 40, z + 40, 2.6) > .68


def masonry(x, y, z):
    return MOSSBRICK if bumps(77, x, y, z, 4, 3) > .35 else BRICK


def hip_roof(x0, x1, z0, z1, y, rings=99, ridge=True):
    """A roof over the eaves x0..x1, z0..z1 whose slope is flat at the eave and steep at the ridge, with corners that turn up."""
    roof, trim = {}, {}
    level = y
    for k in range(rings):
        a, b, c, d = x0 + k, x1 - k, z0 + k, z1 - k
        if a > b or c > d:
            break
        last = b - a < 2 or d - c < 2
        level += (0, 0, 1, 1)[k] if k < 4 else 1 + k % 2
        for x in range(a, b + 1):
            for z in range(c, d + 1):
                if a < x < b and c < z < d:
                    continue
                way = SOUTH if z == c else NORTH if z == d else EAST if x == a else WEST
                if k == 0:
                    roof[x, level, z] = LOW
                elif k == 1:
                    roof[x, level, z] = UPPER
                elif last and ridge:
                    for h in range(level - 1, level + 1):
                        trim[x, h, z] = PLANK if h < level else JADE
                elif x in (a, b) and z in (c, d):                  # the ribs along the hips
                    trim[x, level, z] = trim[x, level - 1, z] = JADE
                else:
                    roof[x, level, z] = PLANK if uneven(x, z) else (TIMBER, way)
                    roof[x, level - 1, z] = PLANK
                    if k > 4 and k % 2:
                        roof[x, level - 2, z] = PLANK
        if last and ridge:
            ends = ((a, c, EAST), (b, d, WEST)) if b - a > d - c else ((a, c, SOUTH), (b, d, NORTH)) if d - c > b - a else ()
            for x, z, way in ends:
                trim[x, level + 1, z] = (TIMBER, way ^ 1)
            break
    for x, z, sx, sz in ((x0, z0, 1, 1), (x1, z0, -1, 1), (x0, z1, 1, -1), (x1, z1, -1, -1)):
        trim[x, y, z] = PLANK
        trim[x, y + 1, z] = LOW
        trim[x + sx, y, z] = trim[x, y, z + sz] = UPPER
        trim[x + sx, y + 1, z + sz] = LOW
    return roof, trim


def box_walls(w, d, y0, y1, posts, glass=(), sill=None, beam=True):
    """Walls about 0, 0 reaching w and d, with posts at `posts` along x and z, lattice in the courses `glass`, a beam on top."""
    wall, frame = {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) < w and abs(z) < d:
                continue
            along_x = abs(z) == d
            at = x if along_x else z
            post = (abs(x) == w and abs(z) == d) or abs(at) in posts
            for y in range(y0, y1 + 1):
                wall[x, y, z] = POST if post else sill if y == y0 and sill else LATTICE if y in glass else PLASTER
            if beam:
                frame[x, y1 + 1, z] = BEAM_X if along_x else BEAM_Z
    return wall, frame


def spawn_temple():
    """The temple a team starts in: a hall 15 by 9 under two roofs, its door 3 wide to the north."""
    wall, frame = box_walls(7, 4, 0, 4, (2, 5), glass=(2, 3), sill=BRICK)
    for x in (-1, 0, 1):
        for y in range(4):
            wall[x, y, -4] = None
        wall[x, 4, -4] = (TIMBER, SOUTH + 4)
    upper, over = box_walls(5, 2, 7, 8, (0, 3), glass=(7, 8))
    low, trim = hip_roof(-9, 9, -6, 6, 5, rings=4, ridge=False)
    high, crest = hip_roof(-7, 7, -4, 4, 9)
    inner = {(x, 5, z): PLANK for x in range(-5, 6) for z in range(-3, 4) if abs(x) > 4 or abs(z) > 1}
    altar = {(x, 0, 3): masonry(x, 0, 3) for x in (-1, 0, 1)} | {(-2, 0, 3): (STEP, EAST), (2, 0, 3): (STEP, WEST), (0, 1, 3): JADE, (0, 2, 3): GOLD,
             (-1, 1, 3): (140, 0), (1, 1, 3): (140, 0)}
    light = {(x, 2, 3): (TORCH, 4) for x in (-5, 5)} | {(x, 3, -3): (TORCH, 3) for x in (-2, 2)}
    shelf = {(x, y, z): (47, 0) for x in (-6, 6) for y in (0, 1) for z in (0, 1)}
    return recipe("house", wall=wall, frame=frame, roof=low, trim=trim, inner=inner, upper=upper, over=over, high=high, crest=crest, altar=altar,
                  shelf=shelf, light=light)


def pagoda():
    """A lookout of three storeys, 9, 7 and 5 wide, with a ladder inside and open galleries to every side."""
    wall, frame = box_walls(4, 4, 0, 3, (2,), glass=(1, 2), sill=BRICK)
    for n in (-1, 0, 1):
        for y in range(3):
            wall[n, y, -4] = wall[n, y, 4] = wall[-4, y, n] = wall[4, y, n] = None
    first, trim1 = hip_roof(-6, 6, -6, 6, 4, rings=3, ridge=False)
    floor2 = fill(-3, 3, 5, 5, -3, 3, PLANK)
    wall2, frame2 = box_walls(3, 3, 6, 8, (), glass=(6,))
    second, trim2 = hip_roof(-5, 5, -5, 5, 9, rings=3, ridge=False)
    floor3 = fill(-2, 2, 10, 10, -2, 2, PLANK)
    wall3, frame3 = box_walls(2, 2, 11, 13, (), glass=(11,))
    for walls, r, low in ((wall2, 3, 7), (wall3, 2, 12)):
        for (x, y, z) in list(walls):
            if y >= low and not (abs(x) == r and abs(z) == r):
                walls[x, y, z] = None
    third, trim3 = hip_roof(-4, 4, -4, 4, 14)
    top = max(y for _, y, _ in trim3)
    spire = {(0, top + 1, 0): GOLD, (0, top + 2, 0): (191, 0), (0, top + 3, 0): (191, 0)}
    climb = {(0, y, 2): PLANK for y in range(0, 11)} | {(0, y, 1): (LADDER, 2) for y in range(0, 11)}
    return recipe("house", wall=wall, frame=frame, first=first, trim1=trim1, floor2=floor2, wall2=wall2, frame2=frame2, second=second, trim2=trim2,
                  floor3=floor3, wall3=wall3, frame3=frame3, third=third, trim3=trim3, spire=spire, climb=climb)


def iron_house():
    """A little roof on four posts over the iron of a team."""
    posts = {(x, y, z): BRICK if y == 0 else POST for x in (-2, 2) for z in (-2, 2) for y in range(4)}
    roof, trim = hip_roof(-3, 3, -3, 3, 4)
    return recipe("object", roof=roof, trim=trim, posts=posts)


def bell_house():
    """The roof a monument hangs under: four posts, a beam to each side and the chain."""
    posts = {(x, y, z): BRICK if y == 0 else POST for x in (-4, 4) for z in (-4, 4) for y in range(10)}
    beam = {(n, 9, z): BEAM_X for n in range(-3, 4) for z in (-4, 0, 4)} | {(x, 9, n): BEAM_Z for n in range(-3, 4) for x in (-4, 4)}
    brace = {(x + sx, 8, z): (TIMBER, (WEST if sx > 0 else EAST) + 4) for x, sx in ((-4, 1), (4, -1)) for z in (-4, 4)}
    brace |= {(x, 8, z + sz): (TIMBER, (NORTH if sz > 0 else SOUTH) + 4) for z, sz in ((-4, 1), (4, -1)) for x in (-4, 4)}
    roof, trim = hip_roof(-6, 6, -6, 6, 9)
    roof = {p: b for p, b in roof.items() if p[1] > 9 or max(abs(p[0]), abs(p[2])) > 4}
    return recipe("object", roof=roof, trim=trim, beam=beam, brace=brace, posts=posts, chain={(0, 8, 0): LATTICE})


def bell():
    """The monument: a temple bell of bronze over a body of coal blocks, which counts, with its crown and its clapper."""
    bronze = 114
    body = {(x, 1, z): (173, 0) for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z} | {(x, 2, z): (173, 0) for x, z in ((0, 0), *SIDES)}
    shoulder = {(x, 2, z): (bronze, SOUTH if z < 0 else NORTH) for x in (-1, 1) for z in (-1, 1)} | {(x, 3, z): (44, 6) for x, z in SIDES}
    return recipe("object", body=body, shoulder=shoulder, crown={(0, 3, 0): GOLD}, clapper={(0, 1, 0): WALL, (0, 0, 0): WALL})


def lotus():
    """The mark over a goal: an open lotus of four wide petals and four upright ones, in the colour of the team."""
    bloom = {}
    for x in range(-7, 8):
        for z in range(-7, 8):
            far, fold = math.hypot(x, z), math.cos(4 * math.atan2(z, x))
            level = (0 if far < 2.3 else 1 if far < 4 else 2 if far < 5.4 and fold > -.35 else 3 if 5 < far < 6.5 and fold > .35 else None)
            if level is not None:
                bloom[x, level, z] = (35, 0)
                if level == 3 or (level == 2 and far > 4.8):
                    bloom[x, level - 1, z] = (35, 0) if level == 3 and far < 5.6 else None
            if 2 <= far < 3.7 and fold < -.35:
                bloom[x, 2, z] = (35, 0)
                if far > 2.7:
                    bloom[x, 3, z] = (35, 0)
    heart = {(x, 1, z): (35, 4) for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(0, 2, 0): (35, 4)}
    return recipe("object", bloom=bloom, heart=heart)


def field_hut():
    """A shelter of the rice farmers: a deck on posts under a roof of straw, open to the field, with a store of sheaves."""
    straw, straw_z = (170, 0), (170, 8)
    posts = {(x, y, z): (17, 1) for x in (-3, 3) for z in (-2, 2) for y in range(4)}
    deck = {(x, 0, z): (126, 9) for x in range(-2, 3) for z in range(-2, 3)} | {(x, 0, z): (126, 9) for x in (-3, 3) for z in (-1, 0, 1)}
    roof = {}
    for x in range(-4, 5):
        for z in range(-4, 5):
            k = 4 - abs(z)
            if z:
                roof[x, 3 + k, z] = (134, SOUTH if z < 0 else NORTH)
            else:                                                 # the ridge: two trunks of spruce, one on the other
                roof[x, 7, 0] = roof[x, 6, 0] = (17, 5)
            if k and abs(x) == 3:
                for y in range(4, 3 + k):
                    roof.setdefault((x, y, z), (5, 1))
    store = {(2, 1, 1): straw, (2, 1, 0): straw_z, (2, 2, 1): (170, 4), (-2, 1, 1): (118, 3), (-2, 1, 0): (58, 0)}
    rail = {(x, 1, 2): (188, 0) for x in range(-2, 3)}
    return recipe("object", deck=deck, roof=roof, posts=posts, rail=rail, store=store, step={(0, 0, -3): (126, 1)})


def buffalo():
    """A water buffalo at work, looking north: a heavy grey body, a low head and horns that sweep back."""
    hide, dark, horn = (159, 9), (159, 15), (155, 0)
    legs = {(x, 0, z): hide for x in (-1, 1) for z in (-1, 2)}
    body = fill(-1, 1, 1, 2, -1, 2, hide) | {(0, 3, z): (126, 5) for z in (-1, 0, 1)}
    head = {(0, 2, -2): hide, (0, 1, -3): hide, (0, 2, -3): hide, (0, 1, -4): dark}
    horns = {(-1, 2, -3): (156, EAST + 4), (1, 2, -3): (156, WEST + 4), (-1, 3, -3): (44, 7), (1, 3, -3): (44, 7)}
    return recipe("object", body=body, head=head, horns=horns, legs=legs, tail={(0, 1, 3): (191, 0)})


def sampan():
    """A river boat 11 long with an arched mat over its middle and a lamp at the bow. Its y 0 is the water's top course."""
    hull, deck, mat, lamp = {}, {}, {}, {}
    for z in range(-5, 6):
        half = 2 if abs(z) < 4 else 1
        for x in range(-half, half + 1):
            if abs(x) == half:
                hull[x, 1 if abs(z) > 3 else 0, z] = PLANK if abs(z) < 5 else LOW
                if abs(z) < 4:
                    hull[x, 1, z] = LOW
            else:
                deck[x, 0, z] = PLANK
        if abs(z) == 4:
            hull |= {(x, 0, z): PLANK for x in (-1, 0, 1)}
        if abs(z) == 5:
            hull |= {(0, 1, z): PLANK, (0, 2, z): LOW}
    for z in range(-2, 3):
        for x, y, b in ((-2, 2, (5, 1)), (2, 2, (5, 1)), (-2, 3, (134, EAST)), (2, 3, (134, WEST)), (-1, 4, (126, 1)), (0, 4, (126, 1)), (1, 4, (126, 1))):
            mat[x, y, z] = b
        mat[-2, 1, z] = mat[2, 1, z] = (5, 1)
    lamp = {(0, 1, -4): (191, 0), (0, 2, -4): (191, 0), (0, 3, -4): (TORCH, 5)}
    return recipe("object", hull=hull, deck=deck, mat=mat, lamp=lamp)


def table():
    """An enchanting table on a round of stone in the lake of the cave, with shrubs behind it. It looks north."""
    dais = {(x, 0, z): masonry(x, 0, z) for x in range(-2, 3) for z in range(-2, 3) if abs(x) + abs(z) < 4}
    dais |= {(x, 0, -3): (STEP, SOUTH) for x in (-1, 0, 1)}
    fern = {(x, 1, z): JUNGLE for x, z in ((-2, 1), (-1, 2), (2, 1))}
    light = {(x, y, 2): WALL if y == 1 else (TORCH, 5) for x in (1,) for y in (1, 2)}
    return recipe("object", dais=dais, fern=fern, light=light, table={(0, 1, 0): (116, 0)})


def cave_lamp():
    """A torch on a stub of wall."""
    return recipe("object", post={(0, 0, 0): WALL}, light={(0, 1, 0): (TORCH, 5)})


def bush(seed, r=1.5):
    """A low shrub that leans on rock."""
    leaf = {(x, y, z): JUNGLE for x in range(-3, 4) for y in range(3) for z in range(-3, 4)
            if math.dist((x, y * 1.3, z), (0, 0, 0)) < r + .5 * bumps(seed, x, y, z, 2.3, 2)}
    return recipe("object", leaf=leaf)


def jetty():
    """A landing of planks on posts, 3 wide and 9 long, with a net hung to dry. Its y 0 is the water's top course."""
    deck = {(x, 1, z): (126, 1) for x in (-1, 0, 1) for z in range(-4, 5)}
    posts = {(x, y, z): (17, 1) for x in (-2, 2) for z in (-4, 0, 4) for y in (-1, 0, 1)} | {(x, 2, z): (188, 0) for x in (-2, 2) for z in (-4, 0, 4)}
    beams = {(x, 0, z): (17, 5) for x in (-1, 0, 1) for z in (-4, 0, 4)}
    net = {(2, 3, 0): (188, 0), (2, 3, 4): (188, 0), **{(2, 3, z): (188, 0) for z in (1, 2, 3)}, **{(2, 2, z): (101, 0) for z in (1, 2, 3)}}
    return recipe("object", deck=deck, beams=beams, posts=posts, net=net, lamp={(-2, 3, -4): (TORCH, 5)})


def stair():
    """The temple stair, 7 wide, from the beach at z -7 to the terrace at z 6: two flights, a landing, and the walls that hold the
    cliff back on both sides. y 0 is the course over the beach."""
    top = lambda z: min(8, max(0, z + 6 if z < -1 else 4 if z < 2 else z + 3))       # what stands before a player at z
    body, steps, side, caps, posts = {}, {}, {}, {}, {}
    for z in range(-6, 7):
        level = top(z)
        rising = z < -2 or 1 < z < 6
        for x in range(-3, 4):
            for y in range(level):
                body[x, y, z] = masonry(x, y, z)
            if rising:
                steps[x, level, z] = (STEP, SOUTH)
            elif z == -2:
                steps[x, level - 0, z] = None
        for x in (-4, 4):
            high = level + 1 + (1 if rising else 0)
            for y in range(high):
                side[x, y, z] = masonry(x, y, z)
            caps[x, high, z] = CAP
    for z in (-7, 0, 6):
        for x in (-4, 4):
            high = {-7: 2, 0: 6, 6: 10}[z]
            for y in range(high):
                posts[x, y, z] = masonry(x, y, z)
            posts[x, high, z] = WALL
            posts[x, high + 1, z] = (TORCH, 5)
    return recipe("object", body=body, steps=steps, side=side, caps=caps, posts=posts)


def gate():
    """A gate of three bays over the temple way: the middle one 7 wide, each under a roof of its own. The cloth takes the team's colour."""
    posts = {(x, y, 0): BRICK if y == 0 else POST for x, high in ((-8, 6), (-4, 9), (4, 9), (8, 6)) for y in range(high)}
    beams = {(x, 7, 0): BEAM_X for x in range(-3, 4)} | {(x, 5, 0): BEAM_X for a in (-7, 5) for x in range(a, a + 3)} | {(x, 8, 0): JADE for x in range(-3, 4)}
    brace = {(x, 6, 0): (TIMBER, way + 4) for x, way in ((-3, WEST), (3, EAST))}
    roof, trim = {}, {}
    for a, b, y in ((-6, 6, 9), (-10, -5, 6), (5, 10, 6)):
        for x in range(a, b + 1):
            roof[x, y, -1], roof[x, y, 1] = (TIMBER, SOUTH), (TIMBER, NORTH)
            trim[x, y, 0], trim[x, y + 1, 0] = PLANK, JADE if a < x < b else LOW
        for x in (a, b):
            if abs(x) != 5:
                for z in (-1, 1):
                    roof[x, y, z], roof[x, y + 1, z] = PLANK, LOW
    cloth = {(x, y, 0): (35, 0) for x in (-6, 6) for y in (3, 4)}
    return recipe("object", roof=roof, trim=trim, beams=beams, brace=brace, posts=posts, cloth=cloth)


# ── what grows ────────────────────────────────────────────────────────────────────────────────────────────

CANE, CANE_LEAF = (189, 0), (18, 7)


def bamboo(seed, stems=7, reach=3, low=8, high=14):
    """A clump of bamboo: thin stems a block or more apart that lean outward at the top under loose tufts of leaves."""
    draw = random.Random(seed)
    spots = []
    for _ in range(200):
        at = draw.randint(-reach, reach), draw.randint(-reach, reach)
        if math.hypot(*at) <= reach + .3 and all(max(abs(at[0] - a), abs(at[1] - b)) > 1 for a, b in spots):
            spots.append(at)
        if len(spots) == stems:
            break
    cane, leaf = {}, {}
    for x, z in spots:
        tall = draw.randint(low, high)
        sx, sz = draw.choice(SIDES)
        for y in range(tall):
            if y == tall - 3:
                cane[x, y, z] = CANE
                x, z = x + sx, z + sz
            cane[x, y, z] = CANE
        for dy, r in ((-4, 1), (-2, 1), (-1, 2), (0, 1), (1, 0)):
            tuft = {(0, 0)}
            for i, k in sorted(((i, k) for i in range(-r, r + 1) for k in range(-r, r + 1) if 0 < abs(i) + abs(k) <= r), key=lambda p: abs(p[0]) + abs(p[1])):
                if draw.random() < .8 and any((i + a, k + b) in tuft for a, b in SIDES):
                    tuft.add((i, k))
            leaf.update({(x + i, tall + dy, z + k): CANE_LEAF for i, k in tuft})
    return recipe("object", leaf=leaf, cane=cane)


def perch():
    """Where observers wake: a piece of karst in the air, its top course y 0 level, a willow's shade and two pines behind."""
    body = set()
    for x in range(-10, 11):
        for z in range(-10, 11):
            far = math.hypot(x, z * .95)
            for y in range(-15, 1):
                wide = 8.2 * (1 + y / 16) ** .62 if y > -16 else 0
                if far < wide + 1.1 * bumps(61, x, y, z, 4, 8) * (y < 0):
                    body.add((x, y, z))
    lowest = eased({(x, -y, z) for x, y, z in body})
    body = {(x, -y, z) for x, y, z in lowest}
    rock = {p: ANDESITE if bumps(62, *p, 5, 9) > .25 else STONE for p in body}
    turf = {(x, y, z): GRASS for x, y, z in body if (x, y + 1, z) not in body}
    draw = random.Random(4)
    vines = {}
    for x, y, z in sorted(turf):
        for i, k in SIDES:
            if y == 0 and (x + i, 0, z + k) not in body and draw.random() < .35:
                for down in range(draw.randint(2, 7)):
                    if (x, -down, z) not in body or (x + i, -down, z + k) in body:
                        break
                    vines[x + i, -down, z + k] = (106, VINE[-i, -k])
    trees = {**pine((-6, 1, -3), 5, 6), **pine((-5, 1, 4), 9, 5)}
    made = recipe("object", vines=vines, rock=rock, turf=turf, pines=trees, heads={(6, HOLDER, z): (144, 1) for z in (-3, 2)})
    for part in made["parts"]:
        if part["name"] == "heads":                              # over the map's name, beside the head of the author
            part["contents"] = [{"at": [6, HOLDER, z], "head": STUDIO, "turn": 270} for z in (-3, 2)]
    return made


def pad():
    """Three by three in the floor: a beacon to wake on and wool in the colour of the team round it."""
    return recipe("object", light={(0, 0, 0): (138, 0)}, wool={(x, 0, z): (35, 0) for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z})


BUILT = {"iron-house": iron_house, "perch": perch, "pad": pad, "spawn-temple": spawn_temple, "pagoda": pagoda, "bell-house": bell_house, "bell": bell, "lotus": lotus, "stair": stair, "gate": gate, "field-hut": field_hut,
         "buffalo": buffalo, "sampan": sampan, "jetty": jetty, "table": table, "cave-lamp": cave_lamp}


def recipes():
    made = {name: karst(seed, lobes, pines) for name, (seed, lobes, pines) in KARST.items()}
    made["arch"] = half_turned(dressed(7, arch(), pines=5))
    made.update({name: build() for name, build in BUILT.items()})
    made.update({f"bush-{n}": bush(n) for n in range(3)})
    made.update({f"bamboo-{n}": bamboo(n) for n in range(4)})
    return made
