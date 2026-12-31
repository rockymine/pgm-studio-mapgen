"""The things on the picnic blanket, each a function that answers the parts of a recipe: name -> {(x, y, z): (id, data)}."""
import math
import random

WHITE, ORANGE, YELLOW, LIME, PINK, GRAY, BLUE, BROWN, GREEN, RED, BLACK = 0, 1, 4, 5, 6, 7, 11, 12, 13, 14, 15
WOOL, CLAY, GLASS, PANE = 35, 159, 95, 160
QUARTZ, IRON, SMOOTH = (155, 0), (42, 0), (43, 8)


def ball(cx, cy, cz, r, block, ry=None, rz=None, test=None):
    ry, rz = ry or r, rz or r
    out = {}
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                if ((x - cx) / r) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1 and (not test or test(x, y, z)):
                    out[x, y, z] = block(x, y, z) if callable(block) else block
    return out


def disc(cx, y, cz, r, block, inner=0):
    out = {}
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
            d = math.hypot(x - cx, z - cz)
            if inner <= d <= r:
                out[x, y, z] = block(x, y, z) if callable(block) else block
    return out


def above(blocks, floor=0):
    return {p: b for p, b in blocks.items() if p[1] >= floor}


def line(a, b, block, r=0):
    """Blocks from a to b that touch by faces, `r` thick to each side."""
    out, (x, y, z) = {}, a
    n = max(abs(b[i] - a[i]) for i in range(3)) * 4 or 1
    last = None
    for k in range(n + 1):
        p = [round(a[i] + (b[i] - a[i]) * k / n) for i in range(3)]
        steps = [tuple(p)]
        if last and last != tuple(p):
            q = list(last)
            for i in (1, 0, 2):
                if q[i] != p[i]:
                    q[i] = p[i]
                    steps.append(tuple(q))
        for (x, y, z) in steps:
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    out[x + dx, y, z + dz] = block
        last = tuple(p)
    return out


# ── the cake ──────────────────────────────────────────────────────────────────────────────────

GAP = math.radians(38)      # the slices that are gone, counted from +z toward +x
CAKE_IN, CAKE_OUT, CAKE_HIGH = 9.0, 17.0, 9


def cake():
    """A ring cake on 0, 0 that is its own half turn: two slices gone, two tunnels that ants have eaten."""
    crust, crumb, glaze, sugar = {}, {}, {}, {}
    mid, half = (CAKE_IN + CAKE_OUT) / 2, (CAKE_OUT - CAKE_IN) / 2
    ax, az = math.sin(GAP), math.cos(GAP)
    solid = {}
    for x in range(-20, 20):
        for z in range(-20, 20):
            px, pz = x + .5, z + .5
            r, turn = math.hypot(px, pz), math.atan2(px, pz)
            along, side = px * ax + pz * az, px * az - pz * ax
            if abs(side) < 4.6 or r < CAKE_IN - 1:
                continue
            flute = .75 * math.cos(14 * turn)
            d = (r - mid) / (half + (flute if r > mid else 0))
            if abs(d) > 1:
                continue
            top = CAKE_HIGH * (1 - abs(d) ** 3.2) ** (1 / 2.2)
            for y in range(0, max(1, round(top))):
                if abs(along) < 2.6 and y < (5 if abs(along) < 1.6 else 4):
                    continue                                     # the eaten way through
                solid[x, y, z] = (r, turn, abs(side), abs(along), top)
    tops = {}
    for (x, y, z) in solid:
        tops[x, z] = max(tops.get((x, z), 0), y)
    for (x, y, z), (r, turn, side, along, top) in solid.items():
        open_side = any((x + dx, y, z + dz) not in solid for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        cut = side < 6.2 or (along < 4.1 and y < 6)
        drip = 5.6 + 1.7 * math.sin(9 * turn + 1) + .9 * math.sin(23 * turn)
        if y >= drip and (open_side or y == tops[x, z]) and not (cut and side < 5.6 and y < tops[x, z]):
            glaze[x, y, z] = (CLAY, BROWN)
        elif cut:
            swirl = math.hypot(r - mid + 1.2 * math.sin(y), y - 3.6)
            crumb[x, y, z] = (CLAY, BROWN) if 1.7 < swirl < 3.0 else (24, 2)
        else:
            crust[x, y, z] = (CLAY, ORANGE) if (y + int(turn * 7)) % 5 else (172, 0)
    rnd = random.Random(4)
    spots = [(x, z) for (x, z), y in tops.items() if y >= 7 and x >= 0 and (x, y, z) in glaze]
    for x, z in rnd.sample(sorted(spots), 26):
        colour = rnd.choice((PINK, YELLOW, WHITE, LIME))
        for px, pz in ((x, z), (-x - 1, -z - 1)):
            if (px, tops.get((px, pz), 0), pz) in glaze:
                sugar[px, tops[px, pz], pz] = (WOOL, colour)
    return {"crust": crust, "crumb": crumb, "glaze": glaze, "sprinkles": sugar}


def cake_server():
    """A silver cake server that leans on the cake: a ramp 5 wide, half a block a step, its foot at z 19 and its top at z 0."""
    blade, rim, grip = {}, {}, {}
    for k in range(20):
        level = k + 1                                  # in half blocks
        y, z = level // 2, 19 - k
        for x in range(-2, 3):
            handle = k < 7
            if handle and abs(x) == 2:
                continue
            slab = ((126, 5) if handle else (44, 7)) if level % 2 else ((126, 13) if handle else (44, 15))
            place = grip if handle else blade
            place[x, y if level % 2 else y - 1, z] = slab
            if level % 2 and y:
                place[x, y - 1, z] = (126, 13) if handle else (44, 15)
    return {"blade": blade, "grip": grip}


# ── bread, biscuits, fruit ────────────────────────────────────────────────────────────────────

def sandwich():
    """Half a sandwich, a triangle whose point looks west (-x) and whose long crust lies east. Both ends are bitten into steps."""
    fill, crust = {}, {}
    layers = [(24, 2), (24, 2), (WOOL, LIME), (WOOL, RED), (WOOL, YELLOW), (24, 2)]
    for x in range(0, 9):
        reach = x + 1
        for z in range(-reach - 1, reach + 1):
            pz = abs(z + .5)
            bite = 6
            if x >= 5 and pz > 4.5:
                bite = max(1, 6 - int((pz - 4.5) + (0 if x > 6 else 1)))
            for y in range(min(6, bite)):
                block = layers[y]
                if x == 8 and block[0] == 24:
                    crust[x, y, z] = (CLAY, BROWN)
                else:
                    fill[x, y, z] = block
    # lettuce hangs over the cut sides
    for x in range(0, 6):
        for z in (-x - 3, x + 2):
            if (x * 5 + z) % 3 and x > 0:
                fill[x, 2, z] = (WOOL, LIME)
    return {"filling": fill, "crust": crust}


def biscuit(r=5):
    """A stack of three biscuits, each pushed aside: a stair of three discs."""
    parts = {"dough": {}, "chips": {}}
    rnd = random.Random(9)
    for level, (dx, dz) in enumerate(((0, 0), (1, -1), (2, -2))):
        rr = r - level * .8
        for y in (level * 2, level * 2 + 1):
            d = disc(dx, y, dz, rr if y % 2 == 0 else rr - .6, (CLAY, YELLOW))
            parts["dough"].update(d)
            for p in sorted(d):
                if rnd.random() < .13:
                    parts["chips"][p] = (CLAY, BROWN)
    return parts


def leaning_biscuit():
    """One round biscuit on its edge, two thick, a wall with a curved top."""
    dough, chips = {}, {}
    rnd = random.Random(3)
    for x in range(-5, 6):
        for y in range(0, 10):
            if math.hypot(x, y - 4.6) <= 5.1:
                for z in (0, 1):
                    (chips if rnd.random() < .14 else dough)[x, y, z] = (CLAY, BROWN) if False else (CLAY, YELLOW)
    chips = {p: (CLAY, BROWN) for p in chips}
    return {"dough": dough, "chips": chips}


def strawberry():
    """A strawberry on its side, its leaves toward +z."""
    body, seeds, leaf = {}, {}, {}
    for z in range(-5, 5):
        r = 3.6 * math.sqrt(max(0, 1 - ((z - 1.5) / (6.6 if z < 1.5 else 3.8)) ** 2))
        for x in range(-4, 5):
            for y in range(0, 8):
                if math.hypot(x, y - 3.2) <= r:
                    body[x, y, z] = (WOOL, RED)
                    if (x * 3 + y * 5 + z * 7) % 9 == 0:
                        seeds[x, y, z] = (WOOL, YELLOW)
    for x, y in ((0, 3), (1, 3), (-1, 3), (0, 4), (0, 2), (2, 4), (-2, 4), (2, 2), (-2, 2), (1, 4), (-1, 4), (1, 2), (-1, 2),
                 (3, 5), (2, 5), (-2, 5), (-3, 5), (0, 5), (0, 6), (1, 5), (-1, 5)):
        leaf[x, y, 5] = (WOOL, GREEN)
    leaf[0, 3, 6] = leaf[0, 3, 7] = (WOOL, GREEN)
    return {"body": body, "seeds": seeds, "leaf": leaf}


def grapes():
    """A bunch of grapes, balls of purple in a heap that can be climbed, with the stalk."""
    out, shine, stalk = {}, {}, {}
    spots = [(-5, 2, -3), (0, 2, -5), (5, 2, -3), (-3, 2, 2), (2, 2, 2), (0, 2, 7), (-2, 6, -1), (3, 6, -2), (0, 6, 3), (0, 9, 0)]
    for k, (x, y, z) in enumerate(spots):
        tone = ((WOOL, 10), (CLAY, 11), (WOOL, 10), (CLAY, 11))[(k * 7) % 4]
        out.update(above(ball(x, y, z, 2.6, tone)))
    for x, y, z in spots:
        top = max((p[1] for p in out if p[0] == x and p[2] == z), default=y)
        shine[x, top, z] = (WOOL, 2)
    top = max(p[1] for p in out)
    stalk.update({(1, top + 1, 0): (17, 12), (1, top + 2, 0): (17, 12), (2, top + 2, 0): (17, 12), (3, top + 2, 0): (17, 12)})
    return {"grapes": out, "shine": shine, "stalk": stalk}


def sugar():
    """A sugar box on its side, open to -z, with cubes that rolled out."""
    box, print_, cubes = {}, {}, {}
    for x in range(-5, 6):
        for y in range(0, 7):
            for z in range(0, 9):
                if abs(x) == 5 or y in (0, 6) or z == 8:
                    box[x, y, z] = (WOOL, 3) if (y in (2, 3, 4) and (abs(x) == 5 or z == 8)) or (y == 6 and 2 < z < 6) else (WOOL, WHITE)
    for sx, sy, sz in ((-4, 1, 4), (-1, 1, 4), (2, 1, 5), (-3, 1, 1), (2, 1, 1), (-4, 0, -4), (1, 0, -5), (4, 0, -3), (-2, 0, -9), (1, 3, -5)):
        for x in range(3):
            for y in range(3):
                for z in range(3):
                    if (sx + x, sy + y, sz + z) not in box:
                        edge = sum(v in (0, 2) for v in (x, y, z)) >= 2
                        cubes[sx + x, sy + y, sz + z] = QUARTZ if not edge else (155, 1)
    return {"box": box, "cubes": cubes}


# ── glass and china ───────────────────────────────────────────────────────────────────────────

def bottle():
    """A lemonade bottle on its side along z, neck toward -z: a tunnel 5 wide with both ends open and a label round it."""
    glass, label, lemon = {}, {}, {}
    for z in range(-13, 13):
        if z < -7:
            r = 3.4
        elif z < -2:
            r = 3.4 + (z + 7) * .28
        else:
            r = 4.9
        for x in range(-6, 7):
            for y in range(0, 12):
                d = math.hypot(x, y - 3.7)
                if r - 1.05 <= d <= r + .1:
                    if y == 0 or (y == 1 and abs(x) < 3):
                        glass[x, y, z] = (GLASS, GREEN)
                    elif 2 <= z <= 8:
                        label[x, y, z] = (WOOL, YELLOW) if z in (2, 8) else (WOOL, WHITE)
                        if 3 <= z <= 7 and math.hypot(z - 5, y - 4) < 2.3 and abs(x) > 3:
                            lemon[x, y, z] = (WOOL, YELLOW)
                    else:
                        glass[x, y, z] = (GLASS, LIME) if z > -12 else (GLASS, GREEN)
    # the floor inside is level, one step up from the blanket
    floor = {(x, 0, z): (GLASS, GREEN) for z in range(-13, 13) for x in range(-2 if z < -4 else -2, 3)}
    glass = {p: b for p, b in glass.items() if not (p[1] in (1,) and abs(p[0]) <= 2)}
    glass.update(floor)
    return {"glass": glass, "paper": label, "lemon": lemon}


def jam_jar():
    """A jam jar without its lid, its foot at 0, 0, half full of jam that carries a player."""
    glass, jam, label = {}, {}, {}
    for y in range(0, 10):
        r = 5.4 if y < 8 else 4.8
        ring = disc(0, y, 0, r, (GLASS, WHITE), r - 1.1)
        glass.update(ring)
        if y == 9:
            glass.update(disc(0, y, 0, 5.4, (GLASS, WHITE), 3.9))
        if y < 6:
            jam.update(disc(0, y, 0, r - 1.1, (CLAY, RED) if (y % 2) else (WOOL, RED)))
    for x, z, top in ((-1, 3, 6), (0, 3, 6), (1, 3, 7), (2, 3, 7), (2, 2, 7), (3, 2, 8), (3, 1, 8)):   # smeared up to the rim, a way out
        for y in range(6, top + 1):
            jam[x, y, z] = (CLAY, RED) if y % 2 else (WOOL, RED)
    for (x, y, z), b in list(glass.items()):
        if 2 <= y <= 6 and z > 2 and abs(x) <= 3:
            label[x, y, z] = (WOOL, WHITE) if y not in (2, 6) else (WOOL, RED)
    label = {p: ((WOOL, RED) if p[1] == 4 and abs(p[0]) <= 1 else b) for p, b in label.items()}
    return {"jam": jam, "glass": glass, "paper": label}


def spoon():
    """A spoon as a ramp 3 wide up to a rim 9 high: foot at z 18, tip at z 0, half a block a step, its bowl on the ground end."""
    metal = {}
    for k in range(19):
        level = k + 1
        y, z = level // 2, 18 - k
        wide = 2 if k < 5 else 1
        for x in range(-wide, wide + 1):
            metal[x, y if level % 2 else y - 1, z] = (44, 7) if level % 2 else (44, 15)
            if level % 2 and y:
                metal[x, y - 1, z] = (44, 15)
    return {"metal": metal}


def teacup():
    """A cup of tea on a saucer, its handle toward +x, with a blue band. The tea can be walked on."""
    china, band, tea = {}, {}, {}
    china.update(disc(0, 0, 0, 8.4, QUARTZ))
    band.update(disc(0, 0, 0, 8.4, (WOOL, BLUE), 7.4))
    for y in range(1, 8):
        r = 3.4 + min(2.2, (y - 1) * .75)
        china.update(disc(0, y, 0, r, QUARTZ, 0 if y == 1 else r - 1.2))
        if 1 < y < 6:
            tea.update(disc(0, y, 0, r - 1.2, (CLAY, ORANGE)))
        if y == 6:
            band.update(disc(0, y, 0, r, (WOOL, BLUE), r - 1.2))
    for p in ((6, 6, 0), (7, 6, 0), (8, 6, 0), (8, 5, 0), (8, 4, 0), (7, 3, 0), (8, 3, 0), (6, 3, 0), (5, 3, 0)):
        china[p] = QUARTZ
        china[p[0], p[1], -1] = QUARTZ
    return {"china": china, "tea": tea, "band": band}


def fork():
    """A fork flat on the blanket along z, its four tines toward -z, bent up in the middle."""
    metal = {}
    for z in range(-14, 15):
        y = 0 if z > 8 or z < -11 else (1 if z > 5 or z < -8 else 0)
        rows = range(-1, 2) if z > -3 else range(-3, 4)
        for x in rows:
            if z < -6 and x % 2 == 0:
                continue
            if z > 0 and abs(x) > (1 if z > 5 else 0):
                continue
            metal[x, 0, z] = SMOOTH
            if z <= -6 or 5 < z < 12:
                metal[x, 1, z] = (44, 0)
    return {"metal": metal}


# ── the meadow ────────────────────────────────────────────────────────────────────────────────

def blade(high, lean, turn, seed):
    """One blade of grass that bends over: wide at the foot, one block at the tip."""
    rnd, out = random.Random(seed), {}
    n = high * 3
    ux, uz = math.sin(turn), math.cos(turn)
    last = None
    for k in range(n + 1):
        t = k / n
        y = round(high * math.sin(t * 1.9) / math.sin(1.57) * .98)
        reach = lean * t ** 1.8
        x, z = round(ux * reach), round(uz * reach)
        tone = (CLAY, GREEN) if t < .22 else (CLAY, LIME) if t < .6 else (WOOL, LIME)
        half = 1 if t < .4 else 0
        cells = [(x, y, z)]
        if last and last != (x, y, z):
            q = list(last)
            for i in (1, 0, 2):
                if q[i] != cells[0][i]:
                    q[i] = cells[0][i]
                    cells.append(tuple(q))
        for (a, b, c) in cells:
            for w in range(-half, half + 1):
                p = (a + round(w * uz), max(0, b), c - round(w * ux))
                out[p] = tone
        last = (x, y, z)
    return out


def tuft(seed, count=3, high=(11, 19)):
    """A few long blades from one root that arch away from each other."""
    rnd, out = random.Random(seed), {}
    start = rnd.random() * 6.28
    for k in range(count):
        turn = start + k * 6.28 / count + rnd.uniform(-.4, .4)
        sx, sz = round(math.sin(turn) * 1.6), round(math.cos(turn) * 1.6)
        one = blade(rnd.randint(*high), rnd.uniform(6, 10), turn, seed * 9 + k)
        out.update({(x + sx, y, z + sz): b for (x, y, z), b in one.items()})
    out.update(disc(0, 0, 0, 2.3, (CLAY, GREEN)))
    return {"blades": out}


def by_faces(cells, stock):
    """`cells` with one more block at each place where two parts meet only at an edge or a corner, so that all hold by their faces."""
    cells = dict(cells)
    while True:
        first = next(iter(cells)); seen, todo = {first}, [first]
        while todo:
            x, y, z = todo.pop()
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if q in cells and q not in seen:
                    seen.add(q); todo.append(q)
        rest = [p for p in cells if p not in seen]
        if not rest:
            return cells
        a, b = min(((p, q) for p in rest for q in seen), key=lambda t: sum(abs(i - j) for i, j in zip(*t)))
        axis = next(i for i in range(3) if a[i] != b[i])
        cells[tuple(a[i] + (1 if b[i] > a[i] else -1) if i == axis else a[i] for i in range(3))] = cells.get(a, stock)


def daisy(high, seed):
    """A daisy with a stem, two leaves and a head that is open to the sky."""
    rnd = random.Random(seed)
    stem, petal, eye = {}, {}, {}
    ex, ez = rnd.randint(-3, 3), rnd.randint(-3, 3)
    stem.update(line((0, 0, 0), (ex // 3, high // 2, ez // 3), (CLAY, GREEN)))
    stem.update(line((ex // 3, high // 2, ez // 3), (ex, high, ez), (CLAY, GREEN)))
    for x, z in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        stem[x, 0, z] = (CLAY, GREEN)
    a = rnd.random() * 6.28
    for s in (0, math.pi):
        out = blade(5, 6, a + s, seed)
        stem.update({p: (WOOL, GREEN) for p in out})
    for k in range(10):
        b = k * 2 * math.pi / 10
        for step in range(8, 27):
            r = step / 4
            x, z = ex + round(math.sin(b) * r), ez + round(math.cos(b) * r)
            y = high + (0 if r < 5 else -1)
            petal[x, y, z] = (WOOL, WHITE)
            if r >= 4.5:
                petal[x, high, z] = petal.get((x, high, z), (WOOL, WHITE))
    for (x, y, z), b in disc(ex, high, ez, 2.4, (WOOL, YELLOW)).items():
        eye[x, y, z] = b
        petal.pop((x, y, z), None)
    eye.update(disc(ex, high + 1, ez, 1.5, (WOOL, YELLOW)))
    eye[ex, high + 1, ez] = (WOOL, ORANGE)
    whole = by_faces({**petal, **eye}, (WOOL, WHITE))
    petal.update({p: (WOOL, WHITE) for p in whole if p not in eye})
    return {"stem": stem, "petals": petal, "eye": eye}


def clover(seed):
    """Three clover leaves on short stalks."""
    rnd = random.Random(seed)
    leaf, stem = {}, {}
    for k in range(3):
        a = k * 2.1 + rnd.random()
        cx, cz, h = round(math.sin(a) * 5), round(math.cos(a) * 5), rnd.randint(4, 7)
        stem.update(line((0, 0, 0), (cx, h, cz), (CLAY, GREEN)))
        for j in range(3):
            b = j * 2.094 + a
            leaf.update(disc(cx + round(math.sin(b) * 2), h, cz + round(math.cos(b) * 2), 2.2, (WOOL, GREEN)))
        for j in range(3):
            b = j * 2.094 + a
            leaf[cx + round(math.sin(b) * 2), h, cz + round(math.cos(b) * 2)] = (WOOL, LIME)
        leaf[cx, h, cz] = (WOOL, LIME)
    return {"stem": stem, "leaf": leaf}


def ant(load=None, seed=0):
    """An ant 11 long that walks toward -z: three body parts, six legs, feelers and eyes. `load` is what it carries over its back."""
    body, legs, eye, carried = {}, {}, {}, {}
    dark = (CLAY, BLACK)
    body.update(ball(0, 3, 3.6, 2.4, dark, 2.1, 3.0))
    body.update(ball(0, 3, -.4, 1.3, dark, 1.3, 1.9))
    body.update(ball(0, 3.2, -3.6, 2.1, dark, 1.9, 1.9))
    for s in (-1, 1):
        for z, out in ((-2, -3), (0, 0), (1, 3)):
            legs.update(line((s, 3, z), (s * 4, 4, z + out // 2), (CLAY, GRAY)))
            legs.update(line((s * 4, 4, z + out // 2), (s * 5, 0, z + out), (CLAY, GRAY)))
        legs.update(line((s, 5, -4), (s * 2, 7, -6), (CLAY, GRAY)))
        eye[s * 2, 4, -4] = QUARTZ
        eye[s, 4, -5] = QUARTZ
        body.pop((s * 2, 4, -4), None)
    if load == "leaf":
        for z in range(-5, 7):
            w = 1 + round(2.6 * math.sin((z + 5) / 11 * math.pi))
            for y in range(w * 2):
                carried[0, 6 + y, z] = (WOOL, WHITE)
        for y in range(5, 7):
            carried[0, y, 0] = (WOOL, WHITE)
    elif load == "crumb":
        carried.update({p: b for p, b in ball(0, 7.4, 0, 2.7, lambda x, y, z: (5, 2) if (x + y * 2 + z) % 4 else (CLAY, ORANGE)).items()})
        carried[0, 5, 0] = (5, 2)
    return {"legs": legs, "body": body, "eye": eye, "load": carried}


def ladybird():
    """A ladybird that sits on the ground and looks toward -z."""
    shell, spot, head = {}, {}, {}
    shell.update(above(ball(0, 0, 1, 4.4, (WOOL, RED), 4.6, 5.2)))
    for x, y, z in list(shell):
        if x == 0 or (abs(x) in (2, 3) and z in (-1, 0, 3, 4)):
            if (x, y + 1, z) not in shell or abs(x) == 3:
                spot[x, y, z] = (CLAY, BLACK)
    head.update(above(ball(0, 1.4, -4.6, 2.4, (CLAY, BLACK), 2.2, 2)))
    for s in (-1, 1):
        head[s * 2, 2, -5] = QUARTZ
        head[s, 4, -5] = head[s, 3, -5] = (CLAY, BLACK)
    return {"shell": shell, "spots": spot, "head": head}


def basket():
    """The picnic basket, 19 along z and 13 along x, its lid half open; a hole in the wicker of the -x side is the way in."""
    wicker, frame, lid, cloth = {}, {}, {}, {}
    for x in range(-6, 7):
        for z in range(-9, 10):
            for y in range(0, 9):
                edge = abs(x) == 6 or abs(z) == 9
                if edge:
                    corner = abs(x) == 6 and abs(z) == 9
                    if y in (0, 8) or corner:
                        frame[x, y, z] = (17, 13)
                    else:
                        run = z if abs(x) == 6 else x
                        wicker[x, y, z] = (5, 1) if ((run // 2) + y) % 2 else (5, 0)
                elif y == 0:
                    wicker[x, y, z] = (5, 1) if (x // 2 + z // 2) % 2 else (5, 0)
            if abs(x) <= 6 and z <= -1:                         # half of the lid lies on
                lid[x, 9, z] = (17, 13) if abs(x) == 6 or z in (-9, -1) else ((5, 1) if (x // 2 + z // 2) % 2 else (5, 0))
    for y in range(0, 10):                                       # the other half stands open
        for x in range(-6, 7):
            lid[x, 9 + y, 0] = (17, 13) if abs(x) == 6 or y in (0, 9) else ((5, 1) if (x // 2 + y) % 2 else (5, 0))
    for z in range(2, 7):                                        # the hole
        for y in range(1, 6):
            if y < 5 or 2 < z < 6:
                wicker.pop((-6, y, z), None)
        frame.pop((-6, 0, z), None)
        wicker[-6, 0, z] = (126, 1)
    for x in range(-4, 5):                                       # a cloth hangs over the +z end
        for y in range(3, 9):
            if y > 3 + abs(x) // 2:
                cloth[x, y, 10] = (WOOL, 3) if (x + y) % 2 else (WOOL, WHITE)
        cloth[x, 9, 9] = cloth[x, 9, 10] = (WOOL, 3) if x % 2 else (WOOL, WHITE)
    apple = above(ball(2, 3, -5, 2.7, lambda x, y, z: (WOOL, RED) if (x + z) % 4 else (WOOL, YELLOW)), 1)
    apple.update(above(ball(-3, 3, -6, 2.4, (WOOL, LIME)), 1))
    return {"wicker": wicker, "frame": frame, "lid": lid, "cloth": cloth, "apples": apple}


def cherry():
    """A cherry with its stalk, three blocks across."""
    fruit = ball(0, 1, 0, 1.75, (WOOL, RED))
    fruit[1, 2, 1] = (WOOL, PINK)
    return {"cherry": above(fruit), "stalk": {(0, 3, 0): (159, 13), (0, 4, 0): (159, 13), (0, 5, 0): (159, 13)}}


def ant_hill():
    """The hill a team comes out of: a dome of earth over a round room, a way out toward -z and one toward +x."""
    rnd, earth, light = random.Random(12), {}, {}
    for x in range(-14, 15):
        for z in range(-13, 14):
            d = math.hypot(x, z)
            wave = .8 * math.sin(3 * math.atan2(x, z) + .6)
            top = 13.5 * (1 - (d / (13.6 + wave)) ** 1.5) if d < 13.4 + wave else 0
            for y in range(0, max(0, round(top))):
                room = (d / 7.4) ** 2 + (y / 6.4) ** 2 < 1
                front = abs(x) <= 2.5 - (1 if y > 3 else 0) and z < 0 and y < 5
                side = abs(z) <= 2.5 - (1 if y > 3 else 0) and x > 0 and y < 5
                if not (room or front or side):
                    v = rnd.random()
                    earth[x, y, z] = (3, 0) if v < .45 else (3, 1) if v < .8 else (CLAY, BROWN)
    # roots hang from the roof, and stores lie along the wall: crumbs, a leaf, eggs
    root, store, eggs = {}, {}, {}
    for x, z, long in ((-3, 1, 2), (2, 3, 1), (0, -3, 1), (3, -1, 2)):
        top = min((y for (a, y, b) in earth if a == x and b == z), default=0)
        for y in range(top - long, top):
            root[x, y, z] = (188, 0)
    for x, y, z in ((-5, 0, -2), (-5, 0, -1), (-6, 0, -1), (-5, 1, -1), (-6, 1, -1), (-6, 0, 0), (-5, 0, 0)):
        store[x, y, z] = (24, 2)
    for x, y, z in ((-4, 0, 4), (-3, 0, 5), (-4, 0, 5), (-2, 0, 6), (-3, 1, 5), (3, 0, 5), (4, 0, 4)):
        eggs[x, y, z] = QUARTZ
    for x, z in ((-4, -4), (4, -4), (5, 3)):
        light = {**light, (x, 0, z): (85, 0), (x, 1, z): (50, 5)}
    inner = {**root, **store, **eggs, **light}
    earth = {p: b for p, b in earth.items() if p not in inner}
    return {"earth": earth, "roots": root, "store": store, "eggs": eggs, "light": light}


def crumb(r, seed):
    """A bread crumb as cover: an uneven lump two or three high."""
    rnd = random.Random(seed)
    body = ball(0, r * .55, 0, r, lambda x, y, z: (24, 2) if rnd.random() < .5 else (5, 2), r * .95, r * .85)
    return {"crumb": above(body)}


def butterfly():
    """The butterfly over the middle that spectators stand on. It looks toward -z; course 0 is the back they stand on."""
    body, wing, edge, mark = {}, {}, {}, {}
    for z in range(-7, 9):
        r = 3 if z <= 3 else 1
        for x in range(-r - 1, r + 1):
            for y in range(-2, 1):
                body[x, y, z] = (CLAY, BLACK) if (z // 2) % 2 else (CLAY, BROWN)
    for x in range(-2, 2):
        for z in range(-10, -7):
            for y in range(-2, 2):
                body[x, y, z] = (CLAY, BLACK)
    for s, ex in ((1, 1), (-1, -2)):
        body[ex, 0, -11] = body[ex, -1, -11] = QUARTZ
        body.update(line((ex, 2, -9), (ex + s * 3, 6, -14), (CLAY, BLACK)))
    for s in (1, -1):
        for u in range(3, 25):
            for v in range(-16, 17):
                front = ((u - 13) / 11.5) ** 2 + ((v + 6 + (u - 13) * .28) / 8.2) ** 2
                back = ((u - 10) / 8.5) ** 2 + ((v - 8 - (u - 10) * .2) / 6.4) ** 2
                d = min(front, back)
                if d > 1 and not (u <= 4 and -4 <= v <= 6):
                    continue
                y = round((u - 3) * .42)
                x = u - 1 if s > 0 else -u
                block = (WOOL, BLACK) if d > .74 and u > 4 else (WOOL, ORANGE) if d > .28 else (WOOL, YELLOW)
                part = edge if d > .74 and u > 4 else wing
                part[x, y, v] = block
                if u > 3 and round((u - 4) * .42) != y:
                    part[x, y - 1, v] = block
                if d > .8 and (u * 3 + v) % 7 == 0:
                    mark[x, y, v] = (WOOL, WHITE)
    return {"body": body, "wing": wing, "edge": edge, "marks": mark}
