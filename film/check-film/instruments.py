"""The things of Cadenza, each a block recipe: x and z from its middle, y from the ground up."""
import math

QUARTZ, BLACK, LACQUER, GOLD, IRON = (155, 0), (35, 15), (159, 15), (41, 0), (42, 0)
SPRUCE, ACACIA, DARK, BIRCH = (5, 1), (5, 4), (5, 5), (5, 2)
RUST, TEAL, CREAM, RED = (159, 1), (168, 1), (24, 2), (159, 14)
BARS, FENCE = (101, 0), (191, 0)


class Thing(dict):
    """Blocks by place. A later one replaces an earlier one."""

    def box(self, x0, y0, z0, x1, y1, z1, block):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self[x, y, z] = block
        return self

    def recipe(self, label="object"):
        return {"kind": "recipe", "label": label, "parts": [{"name": "all", "blocks": [[*at, *block] for at, block in sorted(self.items(), key=lambda row: (row[0][1], row[0][2], row[0][0]))]}]}


def joined(t):
    """The same blocks with every loose part joined by a face."""
    near = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    while True:
        rest, parts = set(t), []
        while rest:
            heap, part = [rest.pop()], set()
            while heap:
                x, y, z = at = heap.pop()
                part.add(at)
                for a, b, c in near:
                    if (x + a, y + b, z + c) in rest:
                        rest.remove((x + a, y + b, z + c))
                        heap.append((x + a, y + b, z + c))
            parts.append(part)
        if len(parts) == 1:
            return t
        loose = min(parts, key=len)
        _, (ax, ay, az), (bx, by, bz) = min((sum(abs(p - q) for p, q in zip(a, b)), a, b) for a in loose for b in set(t) - loose if max(abs(p - q) for p, q in zip(a, b)) < 4)
        block = t[ax, ay, az]
        while (ax, ay, az) != (bx, by, bz):
            t.setdefault((ax, ay, az), block)
            ax, ay, az = (ax, ay + (by > ay) - (by < ay), az) if ay != by else (ax + (bx > ax) - (bx < ax), ay, az) if ax != bx else (ax, ay, az + (bz > az) - (bz < az))


def bridge():
    """A keyboard to walk on, z -8 to 7, with a harp on its outer side."""
    t = Thing()
    keys = "WBWBWWBWBWBWWBWB"
    for n, key in enumerate(keys):
        z = n - 8
        t.box(-2, 0, z, 2, 0, z, QUARTZ)
        if key == "B":
            t.box(-1, 0, z, 2, 0, z, LACQUER)
        t.box(-3, 0, z, -3, 0, z, DARK).box(3, 0, z, 3, 1, z, DARK)
        rise = round(3.4 * (1 - (abs(z + .5) / 8) ** 2))                                     # the arch under the deck
        t.box(-3, -4 + rise, z, 3, -4 + rise, z, SPRUCE)
        if abs(z + .5) > 5:
            t.box(-3, -4 + rise, z, 3, -1, z, SPRUCE)
    t.box(-3, 1, -8, -3, 12, -8, GOLD)                                                      # the pillar, the neck and the strings of the harp
    neck = lambda z: round(12 - 7.5 * ((z + 8) / 15) ** .7 + 1.6 * math.sin((z + 8) / 15 * math.pi * 1.6))
    for z in range(-8, 8):
        t[-3, neck(z), z] = GOLD
        t[-3, neck(z) + 1, z] = GOLD
        if z > -8 and z % 2:
            t.box(-3, 1, z, -3, neck(z) - 1, z, BARS)
        t[-3, 0, z] = GOLD
    t.box(-3, 13, -8, -3, 14, -7, GOLD)
    return t.recipe("bridge")


def drum():
    """The spawn: a snare drum with a way in on the north, sticks lying across its skin."""
    t, r = Thing(), 5
    ring = lambda x, z: math.hypot(x, z) < r + .45
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if not ring(x, z):
                continue
            edge = not all(ring(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                t.box(x, 0, z, x, 5, z, RED)
                t[x, 0, z] = t[x, 6, z] = t[x, 7, z] = GOLD
                turn = round(math.atan2(z, x) / math.tau * 28) % 4
                t[x, (2, 3, 4, 3)[turn], z] = QUARTZ
            else:
                t[x, 6, z] = QUARTZ
    for x in range(-1, 2):
        for y in range(0, 4):
            t.pop((x, y, -r), None)
    for n in range(-4, 5):
        t[n, 7, round(n * .5) + 1] = BIRCH
        t[n, 8, round(-n * .5) + 1] = BIRCH
        t[n, 7, round(-n * .5) + 1] = BIRCH
    return t.recipe("house")


def shell():
    """The band shell over the flag: open to the north, with a stage door on the west."""
    t = Thing()
    for x in range(-6, 7):
        for z in range(-1, 7):
            for y in range(0, 7):
                far = math.sqrt(x * x + z * z + (y * .95) ** 2)
                if 5.35 <= far < 6.45:
                    t[x, y, z] = (QUARTZ, TEAL, QUARTZ, RUST)[(z + 1) // 2 % 4]
    for y in range(0, 7):
        for x in (-6, 6):
            if (x, y, -1) in t:
                t[x, y, -1] = GOLD
    for at in [at for at in t if at[0] < -4 and 0 <= at[2] <= 2 and at[1] < 3]:
        del t[at]
    return t.recipe()


def grand():
    """A grand piano, its lid open, high enough to run under."""
    t = Thing()
    for x, z in ((-4, 3), (4, 3), (-3, -4)):
        t.box(x, 0, z, x, 2, z, LACQUER)
    wide = {-5: (-4, -1), -4: (-4, 0), -3: (-4, 1), -2: (-4, 1), -1: (-4, 2), 0: (-4, 3), 1: (-4, 4), 2: (-4, 4), 3: (-4, 4)}
    for z, (a, b) in wide.items():
        t.box(a, 3, z, b, 4, z, LACQUER)
        if z not in (-5, 3) and b - a > 2:
            t.box(a + 1, 4, z, b - 1, 4, z, GOLD if z % 2 else ACACIA)
        for x in range(a, b + 1):                                                           # the lid stands up from its left side
            t[-5 + (x - a) // 2, 5 + (x - a), z] = LACQUER
            t[-5 + (x - a) // 2, 6 + (x - a), z] = LACQUER
    for x in range(-4, 5):
        t[x, 3, 4] = QUARTZ
        if (x + 4) % 7 in (1, 2, 4, 5):
            t[x, 4, 3] = BLACK
    t.box(-1, 0, 6, 1, 0, 6, LACQUER).box(-1, 1, 6, 1, 1, 6, RED)
    return joined(t).recipe()


def cello():
    """A cello standing on the grass, the same from both sides."""
    t = Thing()
    half = [2, 3, 4, 4, 4, 3, 2, 2, 3, 3, 3, 2]
    for y, w in enumerate(half):
        t.box(-w, y, -1, w, y, 1, ACACIA)
        t.box(-w, y, 0, w, y, 0, SPRUCE)
    for z in (-1, 1):
        for x in (-2, 2):
            t.box(x, 5, z, x, 7, z, BLACK)
        t.box(-1, 3, z, 1, 3, z, DARK)
        t.box(0, 4, z, 0, 11, z, BLACK)
    t.box(0, 12, 0, 0, 18, 0, LACQUER).box(0, 12, -1, 0, 13, 1, LACQUER)
    t.box(-1, 17, 0, 1, 17, 0, DARK).box(-1, 19, 0, 0, 20, 0, ACACIA)
    return t.recipe()


def gramophone():
    """A gramophone: a case, a record and a horn that opens to the south-east."""
    t = Thing().box(-2, 0, -2, 2, 1, 2, SPRUCE).box(-2, 2, -2, 2, 2, 2, DARK)
    for x in range(-2, 3):
        for z in range(-2, 3):
            if math.hypot(x, z) < 2.4:
                t[x, 3, z] = BLACK
    t[0, 3, 0] = RED
    t.box(-2, 3, -2, -2, 6, -2, GOLD)
    for n in range(0, 9):                                                                   # the horn, wider with each step
        cx, cy, cz, r = -2 + n * .62, 6.5 + n * .42, -2 + n * .62, .5 + (n / 8) ** 1.7 * 3.6
        for x in range(-6, 9):
            for y in range(3, 17):
                for z in range(-6, 9):
                    along = ((x - cx) * .62 + (y - cy) * .42 + (z - cz) * .62) / math.hypot(.62, .42, .62)
                    off = math.sqrt(max(0, (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 - along ** 2))
                    if abs(along) < .62 and r - 1.05 < off <= r:
                        t[x, y, z] = GOLD if n < 7 else RUST
    return joined(t).recipe()


def metronome():
    t = Thing()
    for y in range(0, 9):
        r = 2 if y < 5 else 1
        t.box(-r, y, -r, r, y, r, SPRUCE)
    t.box(-2, 0, -2, 2, 0, 2, DARK)
    for z in (-1, 1):
        t.box(-1, 1, z * 2, 1, 4, z * 2, CREAM)
        t.box(0, 5, z, 0, 7, z, CREAM)
    for n in range(1, 11):                                                                  # the rod leans out to the east
        t[round(n * .42), n, 3] = IRON if n not in (7, 8) else GOLD
        t[round(n * .42 + .3), n, 3] = IRON if n not in (7, 8) else GOLD
    t.box(0, 1, 2, 1, 1, 3, DARK)
    return joined(t).recipe()


def snare(tone):
    t = Thing()
    for x in range(-2, 3):
        for z in range(-2, 3):
            if math.hypot(x, z) < 2.4:
                t.box(x, 0, z, x, 1, z, tone)
                t[x, 2, z] = QUARTZ
    return t.recipe()


def organ():
    """Five organ pipes, the backdrop between the spawn and the flag."""
    t = Thing().box(-2, 0, -1, 2, 1, 1, SPRUCE)
    for x, tall in zip(range(-2, 3), (9, 12, 15, 12, 9)):
        t.box(x, 2, 0, x, tall, 0, IRON if x % 2 else QUARTZ)
        t[x, 3, 0] = LACQUER
        t[x, tall + 1, 0] = GOLD
    return t.recipe()


def note():
    """A quaver as a street lamp."""
    t = Thing()
    t[0, 0, 0] = BLACK
    t.box(0, 1, 0, 0, 4, 0, FENCE)
    t[0, 5, 0] = BLACK
    t[1, 5, 0] = BLACK
    t[1, 4, 0] = BLACK
    t[0, 6, 0] = (50, 5)
    return t.recipe()


def stand():
    t = Thing()
    t.box(0, 0, 0, 0, 1, 0, FENCE).box(-1, 2, 0, 1, 3, 0, QUARTZ)
    t[0, 3, 0] = BLACK
    return t.recipe()


def tree(leaf, r=3):
    t = Thing()
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            for z in range(-r, r + 1):
                if math.sqrt(x * x + (y * 1.15) ** 2 + z * z) < r + .3 - (.45 if (x * 7 + y * 5 + z * 3) % 4 == 0 else 0):
                    t[x, y + 4 + r, z] = leaf
    t.box(0, 0, 0, 0, 4 + r, 0, (17, 12))
    return t.recipe("tree")


def disc():
    """Where observers stand: a record in the air on its spindle."""
    t = Thing()
    for x in range(-8, 9):
        for z in range(-8, 9):
            far = math.hypot(x + .5, z + .5)
            if far < 8:
                t[x, 0, z] = RED if far < 2.9 else LACQUER if round(far) % 2 else BLACK
                if far < 2.2:
                    t[x, -1, z] = t[x, -2, z] = GOLD
    t.box(-1, -5, -1, 0, -3, 0, GOLD)
    return t.recipe()


ALL = {"bridge": bridge(), "drum": drum(), "shell": shell(), "grand": grand(), "cello": cello(), "gramophone": gramophone(), "metronome": metronome(), "snare-teal": snare(TEAL),
       "snare-red": snare(RUST), "organ": organ(), "note": note(), "stand": stand(), "tree": tree((18, 4)), "tree-low": tree((18, 6), 2), "disc": disc()}
