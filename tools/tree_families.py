"""Fifteen tree families. A family is a few rules; a member is the family at a size h with a seed.

    from tree_families import family

    recipes["oak-a"] = family("oak", 14, seed=1)          # a recipe for `dressing.recipes`
    pieces.append({"id": "t1", "kind": "tree", "recipe": "oak-a", "x": 20, "z": -8, "turn": 0})

`h` is about the height in blocks, `SIZES` names four sizes of each family, and every seed is another tree.
To change a kind, copy its function and build on the parts in `tree_parts.py`.
"""
import math
from tree_parts import SIDES, Tree, around, bough, dress, foot, near_wood, noise, puff, roots, spray, spread, trunk

def oak(h, seed):
    """A trunk two wide, a few rising limbs that fork once, and small leaf puffs toward the outside."""
    t = Tree((17, 12), (18, 4), seed); t.loose = True
    fork = max(3, int(h * .4))
    lean = t.r.choice(SIDES)
    cells = [(0, 0), (1, 0), (0, 1), (1, 1)]
    thin = t.r.choice(cells)
    t.spine = {}
    for y in range(fork + 3):
        step = 0 if h < 12 else int(y >= fork * .6)
        ox, oz = lean[0] * step, lean[1] * step
        if h < 12: use = cells[:3] if y < fork * .6 else cells[:2] if y <= fork else cells[:1]
        else: use = cells if y < fork else [c for c in cells if c != thin] if y < fork + 2 else cells[:1]
        t.logs.update((x + ox, y, z + oz) for x, z in use)
        if y and step and y - 1 < fork * .6: t.logs.update((x + ox, y - 1, z + oz) for x, z in use)
        t.spine[y] = (ox, oz)
    foot(t, cells if h >= 12 else cells[:3], 3 if h >= 16 else 2)
    ox, oz = t.spine[fork]; mid = (ox + .5, h * .66, oz + .5); rx, up = h * .46, h * .32
    turn = t.r.uniform(0, 6.3); n = 3 if h < 12 else 4 if h < 18 else 5
    ends = []
    for k in range(n):
        a = turn + k * 2 * math.pi / n + t.r.uniform(-.2, .2)
        y = max(2, fork - k % 3); bx, bz = t.spine[y]
        start = (bx + (math.cos(a) > 0), y, bz + (math.sin(a) > 0))
        tip, path = spread(t, start, a, rx * .85, h * t.r.uniform(.62, .72)); ends.append(tip)
        if h >= 12:
            j = path[int(len(path) * .5)]
            side = 1 if k % 2 else -1
            stip, _ = spread(t, j, a + side * .9, rx * .45, j[1] + h * t.r.uniform(.14, .2)); ends.append(stip)
    top = (mid[0] + 2 * lean[0], h * .78, mid[2] + 2 * lean[1])
    bough(t, (ox, fork + 2, oz), top); ends.append(top)
    extra = 8 if h < 12 else 11
    for c in ends:
        puff(t, c, extra)
        a = math.atan2(c[2] - mid[2], c[0] - mid[0])
        for side, rise in ((1.6, 1), (-1.6, -1), (0, 2))[:1 if h < 12 else 2 if h < 16 else 3]:
            far = t.r.uniform(2.2, 3.2)
            p = (c[0] + math.cos(a + side) * far, c[1] + rise, c[2] + math.sin(a + side) * far)
            bough(t, max(t.logs, key=lambda w: (-math.dist(w, c), w)), p, True)     # wood runs out into the puff
            puff(t, (p[0] - .5, p[1], p[2] - .5), extra)
    if h >= 12:                                          # round the crown off above
        for k in range(3 if h < 18 else 5):
            a = turn + 1 + k * 6.283 / (3 if h < 18 else 5)
            p = (top[0] + math.cos(a) * rx * .34, top[1] + t.r.uniform(-.5, 1.5), top[2] + math.sin(a) * rx * .34)
            bough(t, max(t.logs, key=lambda w: (-math.dist(w, top), w)), p, True)
            puff(t, (p[0] - .5, p[1], p[2] - .5), extra)
    wood = list(t.logs)                                  # no leaf stands far from wood
    t.leaves = {p for p in t.leaves if min(math.dist(p, w) for w in wood) <= 3.5}
    return t

def birch(h, seed):
    """A straight thin trunk, a few short branches of one or two blocks, each in its own direction."""
    t = Tree((17, 14), (18, 6), seed)
    trunk(t, h * .72)
    cells = [(0, 0), (1, 0)] if t.r.random() < .5 else [(0, 0), (0, 1)]
    for y in range(t.r.randint(1, 2) + (h >= 14)): t.logs.update({(x, y, z) for x, z in cells})
    foot(t, cells, 2)
    wide = max(2.2, h * .21)
    t.clump((0, h * .74, 0), wide, h * .25, .7, .9)
    n = 3 if h < 11 else 4 if h < 14 else 6 if h < 17 else 8
    ways = [(1, 0), (-1, -1), (0, 1), (1, -1), (-1, 0), (1, 1), (0, -1), (-1, 1)]
    for k in range(n):
        dx, dz = ways[k]; y = int(h * (.45 + .25 * k / n))
        far = 1 if dx and dz else 2
        t.branches.append([(dx * i, y + (i > 1 or dx * dz != 0), dz * i) for i in range(1, far + 1)])
        t.logs.update(t.branches[-1])
        t.clump((dx * wide * .8, y + 1.5, dz * wide * .8), max(1.6, h * .11), max(1.6, h * .12), .8, .9)
    t.hang(wide * .6, .3, max(2, h // 5))
    t.cover(h * .45)
    return t

def spruce(h, seed):
    """One straight trunk. Branches of uneven length, in whorls that shrink upward and droop at the end."""
    t = Tree((17, 13), (18, 5), seed); thick = 2 if h >= 18 else 1
    t.limb((0, 0, 0), (0, h - 3, 0), thick)
    if thick == 2: t.logs = {p for p in t.logs if p[1] < h - 6 or p[0] == 0 == p[2]}
    if thick == 2: roots(t, 2, 1)
    y, turn, k = h * t.r.uniform(.22, .32), t.r.uniform(0, 6.3), 0
    while y < h - 2:
        reach = (h - y) * .34 + .8
        if k % 2: reach *= .65
        for b in range(7):
            a = turn + b * 2 * math.pi / 7 + t.r.uniform(-.3, .3); far = reach * t.r.uniform(.65, 1.15)
            for s in range(1, int(far * 2) + 1):
                d = s / 2; yy = round(y - (1 if d > far * .6 else 0))
                x, z = round(math.cos(a) * d), round(math.sin(a) * d)
                t.leaves.add((x, yy, z))
                if d < far * .55: t.leaves.update({(x + 1, yy, z), (x, yy, z + 1), (x, yy + 1, z)})
        y += 2 if k % 2 else 1.5 + (h > 18) * .5; k += 1; turn += .5
    for yy in range(round(y) - 1, h + 1):
        t.leaves.add((0, yy, 0))
        if yy < h - 1: t.leaves.update({(1, yy, 0), (-1, yy, 0), (0, yy, 1), (0, yy, -1), (1, yy, 1) if thick == 2 else (0, yy, 0)})
    return t

def darkoak(h, seed):
    """A trunk two wide that leans a little, big roots, and a low broad roof of leaves."""
    t = Tree((162, 13), (161, 5), seed); fork = round(h * .4)
    lean = t.r.choice(SIDES); far = 1 if h < 12 else 2
    for y in range(fork + 2):
        k = min(far, y * (far + 1) // (fork + 2))
        x, z = lean[0] * k, lean[1] * k
        t.limb((x, y, z), (x, y, z), 2)
        if y and k != min(far, (y - 1) * (far + 1) // (fork + 2)): t.limb((x, y - 1, z), (x, y - 1, z), 2)
    roots(t, 2, max(1, h // 6))
    cx, cz = lean[0] * far, lean[1] * far
    bough(t, (cx, fork, cz), (cx + lean[0], h * .7, cz + lean[1]))
    t.clump((cx + .5, h * .7, cz + .5), h * .34, h * .28, .25, .5)
    turn = t.r.uniform(0, 6.3); n = 3 if h < 10 else 4 if h < 13 else 5 if h < 18 else 6
    for k in range(n):
        a = turn + k * 2 * math.pi / n + t.r.uniform(-.2, .2)
        reach = h * t.r.uniform(.38, .5)
        tip, path = spread(t, (cx, fork - k % 2, cz), a, reach, h * t.r.uniform(.55, .66))
        t.clump(tip, h * .19, h * .13, .35, .5)
        if h >= 18 and len(path) > 5:
            j = path[int(len(path) * .55)]
            stip, _ = spread(t, j, a + (1 if k % 2 else -1) * 1.1, reach * .4, j[1] + h * .1)
            t.clump(stip, h * .13, h * .1, .35, .5)
    return t

def acacia(h, seed):
    """A short bent trunk and two or three low arms under one wide, flat crown in layers."""
    t = Tree((162, 12), (161, 4), seed); a = t.r.uniform(0, 6.3)
    bend = around(a, h * .14, h * .38)
    t.limb((0, 0, 0), (0, h * .2, 0)); t.limb((0, h * .2, 0), bend)
    foot(t, [(0, 0)], 2)
    n = 3 if h < 10 else 4
    for k in range(n):
        turn = a + k * 2 * math.pi / n + t.r.uniform(-.5, .5)
        far = h * t.r.uniform(.38, .55); up = h * t.r.uniform(.62, .86)
        tip = (bend[0] + math.cos(turn) * far, up, bend[2] + math.sin(turn) * far)
        bough(t, bend, tip)
        t.clump((tip[0], tip[1] + .5, tip[2]), h * t.r.uniform(.34, .46), 1.6, .7, .5)
    return t

def willow(h, seed):
    """A thin trunk with a lopsided foot, a few high boughs that arch out, and hanging strands."""
    t = Tree((162, 13), (18, 4), seed)
    cx, cz = trunk(t, h * .72, h * .2 if h >= 13 else 0, 6)
    foot(t, [(0, 0)], 3)
    t.clump((cx, h * .84, cz), h * .2, h * .16, .7)
    turn = t.r.uniform(0, 6.3)
    for k in range(4 + h // 8):
        a = turn + k * 2.4 + t.r.uniform(-.3, .3); y = h * (.5 + .035 * k)
        far = h * t.r.uniform(.3, .46)
        knee = (cx + math.cos(a) * far * .6, h * t.r.uniform(.76, .9), cz + math.sin(a) * far * .6)
        tip = (cx + math.cos(a) * far, knee[1] - h * .1, cz + math.sin(a) * far)
        bx, bz = t.spine[min(int(y), max(t.spine))]
        bough(t, (bx, int(y), bz), knee); bough(t, knee, tip)
        t.clump(tip, max(2, h * .16), max(1.5, h * .11), .7)
        t.clump(knee, max(2, h * .15), max(1.5, h * .1), .7)
    t.hang(h * .18, .4, int(h * .5))
    return t

def jungle(h, seed):
    """A bent trunk, roots and knots, short rising branches from a third of the way up, an upright airy crown."""
    t = Tree((17, 15), (18, 7), seed); t.loose = True; t.mix = ((18, 4), .45)
    wide = 1 if h < 16 else 2
    lean = t.r.choice(SIDES)
    t.spine = {}; top = int(h * .86)
    cells = [(0, 0)] if wide == 1 else [(0, 0), (1, 0), (0, 1), (1, 1)]
    ox = oz = 0
    for y in range(top + 1):
        bow = round(math.sin(min(1, y / top) * math.pi * 1.1) * max(1, h * .08))     # out and back again
        nx, nz = lean[0] * bow, lean[1] * bow
        use = cells if y < h * .6 else cells[:2] if (wide == 2 and y < h * .72) else cells[:1]
        t.logs.update((x + nx, y, z + nz) for x, z in use)
        if y and (nx, nz) != (ox, oz): t.logs.update((x + nx, y - 1, z + nz) for x, z in use)
        ox, oz = nx, nz; t.spine[y] = (nx, nz)
    foot(t, cells, 2)
    for k in range(wide + 1):                                                         # knots low on the trunk
        y = t.r.randint(3, max(4, int(h * .3))); bx, bz = t.spine[y]; dx, dz = t.r.choice(SIDES)
        t.logs.add((bx + dx * (wide if dx > 0 else 1), y, bz + dz * (wide if dz > 0 else 1)))
    n = 3 + h // 4; turn = t.r.uniform(0, 6.3)
    for k in range(n):
        f = k / (n - 1); y = int(h * (.34 + .48 * f)); a = turn + k * 2.39996
        bx, bz = t.spine[y]
        reach = h * .26 * math.sin(math.pi * (.22 + .66 * f)) * t.r.uniform(.9, 1.05)
        tip = (bx + math.cos(a) * reach, y + h * .08, bz + math.sin(a) * reach)
        bough(t, (bx, y, bz), tip, True)
        tuft = min(3.2, max(2.2, h * .13))
        spray(t, tip, tuft, tuft * .7, .38)
        spray(t, ((bx + tip[0]) / 2, y + 1.5, (bz + tip[2]) / 2), tuft, tuft * .7, .4 if h < 15 else .34)
    bx, bz = t.spine[top]; spray(t, (bx, top + 1, bz), max(2.4, h * .13), max(2, h * .11), .45)
    near_wood(t)
    return t

def sequoia(h, seed):
    """A very tall straight trunk, thick at the foot, bare below, short level branches with flat airy sprays."""
    t = Tree((162, 12), (18, 6), seed); t.loose = True
    four = [(0, 0), (1, 0), (0, 1), (1, 1)]
    for y in range(h - 1):
        low, mid = (.68, .8) if h >= 36 else (.3, .45)
        use = four if y < h * low else [(0, 0), (1, 0), (0, 1)] if y < h * mid else [(0, 0)]
        t.logs.update((x, y, z) for x, z in use)
    foot(t, four, max(3, h // 9) if h >= 36 else 2)
    if h >= 36: roots(t, 2, 1)
    if h >= 36:                                                                       # buttresses, each its own height
        for x, z in ((-1, 0), (-1, 1), (2, 0), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)):
            t.logs.update((x, y, z) for y in range(int(h * t.r.uniform(.04, .26))))
    if h >= 36:                                                                       # two stubs, far apart
        t.logs.add((-1, int(h * .2), 0)); t.logs.add((1, int(h * .31), 2))
    turn = t.r.uniform(0, 6.3); y = h * .38; k = 0
    while y < h - 3:
        f = (y - h * .38) / (h * .62)
        reach = h * .2 * math.sin(math.pi * (.3 + .6 * f)) * t.r.uniform(.75, 1.2) + 1
        a = turn + k * 2.39996
        start = (1 if math.cos(a) > 0 else 0, int(y), 1 if math.sin(a) > 0 else 0)
        tip = (start[0] + math.cos(a) * reach, y + 1, start[2] + math.sin(a) * reach)
        if h < 36: start = (0, int(y), 0)
        if h >= 36 or k % 2 == 0: bough(t, start, tip, True)              # small ones: wood in every other tier
        else: bough(t, start, ((start[0] + tip[0]) / 2, y + .5, (start[2] + tip[2]) / 2))
        r = max(2.2, reach * .55)
        spray(t, tip, r, 1.6, .48)
        spray(t, ((start[0] + tip[0]) / 2, y + 1.5, (start[2] + tip[2]) / 2), r * .7, 1.3, .35)
        y += h * .033; k += 1
    spray(t, (.5, h - 2, .5), max(2.5, h * .08), max(2.5, h * .09), .5)
    spray(t, (.5, h - 6, .5), max(3, h * .11), 2.5, .4)
    near_wood(t)
    return t

def pine(h, seed):
    """A thin straight trunk with uneven tiers of drooping branches, the wood seen between airy tufts."""
    t = Tree((162, 13), (18, 5), seed); t.loose = True; t.mix = ((18, 6), .35)
    t.limb((0, 0, 0), (0, h - 3, 0))
    if h >= 22: t.limb((1, 0, 0), (1, int(h * .4), 0))
    foot(t, [(0, 0)], 2)
    y, k = max(3, h * .18), 0
    while y < h - 3:
        f = y / h
        reach = (h - y) * .34 * t.r.uniform(.8, 1.1) + 1.2
        ways = [0, 2, 3, 5, 6] if f < .4 else [1, 4, 6, 7] if f < .65 else [0, 3, 5]
        if h < 20: ways = ways[:4]
        for n_, way in enumerate(ways):
            a = (way + k * 3) * math.pi / 4 + t.r.uniform(-.15, .15)        # each tier turned against the last
            yy = int(y) + (n_ % 2)
            far = reach * t.r.uniform(.75, 1.1)
            tip = (math.cos(a) * far, yy - 1, math.sin(a) * far)
            bough(t, (0, yy, 0), tip, True)
            spray(t, (tip[0], yy - .2, tip[2]), max(1.8, reach * .3), 1.2, .68)
            spray(t, (tip[0] * .6, yy + .3, tip[2] * .6), 1.4, .9, .5)
        y += max(3, h * .13); k += 1
    spray(t, (0, h - 2, 0), 2.2, 1.8, .65); spray(t, (0, h, 0), 1.1, 1.6, .8)
    near_wood(t, 2.8)
    dress(t)
    return t

def olive(h, seed):
    """A short twisted trunk that splits low into crooked limbs, and a wide crown that comes close to the ground."""
    t = Tree((162, 13), (161, 5), seed); t.loose = True
    a = t.r.uniform(0, 6.3)
    base = [(0, 0), (1, 0), (0, 1), (1, 1)] if h >= 10 else [(0, 0), (1, 0), (0, 1)]
    t.logs.update((x, 0, z) for x, z in base); t.logs.update((x, 1, z) for x, z in base[:3])
    foot(t, base, 2)
    n = 2 if h < 9 else 3
    for k in range(n):
        turn = a + k * 2 * math.pi / n + t.r.uniform(-.4, .4)
        knee = (math.cos(turn) * h * .24, h * .32, math.sin(turn) * h * .24)
        tip = (math.cos(turn + .8) * h * .42, h * t.r.uniform(.55, .72), math.sin(turn + .8) * h * .42)
        t.limb((0, 1, 0), knee)
        bough(t, tuple(round(v) for v in knee), tip, True)
        spray(t, tip, max(2.4, h * .26), max(1.8, h * .2), .5)
        spray(t, (tip[0] * .6, tip[1] + 1, tip[2] * .6), max(2.2, h * .22), max(1.6, h * .18), .45)
    near_wood(t)
    return t

def baobab(h, seed):
    """A huge swollen trunk, a few short thick arms at its head, and rounded leaf masses on them."""
    t = Tree((162, 12), (18, 5), seed); t.loose = True; t.mix = ((18, 6), .45)
    top = int(h * .58); wide = h * .16
    for y in range(top + 1):
        f = y / top
        r = wide * (1.25 - .55 * f + .22 * math.sin(f * math.pi)) if y > 1 else wide * 1.5
        for x in range(int(-r) - 1, int(r) + 2):
            for z in range(int(-r) - 1, int(r) + 2):
                if math.hypot(x, z) <= r + .45 * (noise(seed, x, y // 3, z) - .5): t.logs.add((x, y, z))
    a = t.r.uniform(0, 6.3); n = 3 if h < 22 else 5
    for k in range(n):
        turn = a + k * 2 * math.pi / n + t.r.uniform(-.3, .3)
        tip = (math.cos(turn) * h * .42, h * t.r.uniform(.74, .86), math.sin(turn) * h * .42)
        knee = (math.cos(turn) * h * .2, top + h * .1, math.sin(turn) * h * .2)
        t.limb((0, top - 2, 0), knee, 2)
        bough(t, tuple(round(v) for v in knee), tip, True)
        spray(t, tip, h * .19, h * .14, .33)
        spray(t, ((tip[0] + knee[0]) / 2, tip[1], (tip[2] + knee[2]) / 2), h * .15, h * .12, .25)
    t.limb((0, top, 0), (0, h * .82, 0)); spray(t, (0, h * .86, 0), h * .2, h * .13, .33)
    near_wood(t)
    return t

def palm(h, seed):
    """A thin trunk that curves as it climbs, and fronds that rise from the head and fall at their ends."""
    t = Tree((17, 15), (18, 7), seed); t.loose = True
    a = t.r.uniform(0, 6.3); lean = h * t.r.uniform(.15, .28); head = h - 3
    last = (0, 0, 0)
    for y in range(head + 1):
        d = lean * (y / head) ** 2
        p = (round(math.cos(a) * d), y, round(math.sin(a) * d))
        t.logs.add(p)
        if y and (p[0], p[2]) != (last[0], last[2]): t.logs.add((p[0], y - 1, p[2]))
        last = p
    foot(t, [(0, 0)], 2)
    cx, cy, cz = last
    n = 5 if h < 13 else 6 if h < 18 else 7
    reach = max(4, h * .34)
    for k in range(n):
        turn = a + k * 2 * math.pi / n + t.r.uniform(-.2, .2)
        path = [(cx + math.cos(turn) * reach * s / 12, cy + 1 + math.sin(s / 12 * math.pi * 1.25) * reach * .34 - (s / 12) ** 3 * reach * .25,
                 cz + math.sin(turn) * reach * s / 12) for s in range(13)]
        for s, p in enumerate(path):
            q = tuple(round(v) for v in p); t.leaves.add(q)
            if 2 < s < 9 and s % 2:                                              # leaflets to both sides
                for side in (1.57, -1.57):
                    t.leaves.add((round(p[0] + math.cos(turn + side)), q[1] - 1, round(p[2] + math.sin(turn + side))))
    t.leaves.update({(cx, cy + 1, cz), (cx + 1, cy, cz), (cx - 1, cy, cz), (cx, cy, cz + 1), (cx, cy, cz - 1), (cx, cy + 2, cz)})
    return t

def cypress(h, seed):
    """A tall narrow flame of leaves that starts just above the ground, the trunk hidden."""
    t = Tree((17, 13), (18, 5), seed); t.loose = True
    t.limb((0, 0, 0), (0, h - 4, 0))
    foot(t, [(0, 0)], 1)
    for y in range(2, h + 1):
        f = (y - 2) / (h - 2)
        r = max(.6, h * .13 * math.sin(math.pi * (.2 + .8 * f) ** .85) * (1 + .15 * math.sin(y * 1.7 + seed)))
        if f < .8: r = max(r, 1.05)                                       # the trunk stays covered
        if y >= h - 1: r = .6
        for x in range(int(-r) - 2, int(r) + 3):
            for z in range(int(-r) - 2, int(r) + 3):
                d = math.hypot(x, z)
                if d <= 1.05 and y < h - 1 and f >= .8: t.leaves.add((x, y, z))
                elif d <= r - .7 or d <= 1.05 and f < .8: t.leaves.add((x, y, z))
                elif d <= r + .5 and t.r.random() < .42: t.leaves.add((x, y, z))
    t.leaves.update({(0, h - 1, 0), (0, h, 0), (0, h + 1, 0)})
    return t

def cherry(h, seed):
    """A short forked trunk and a broad, light crown of pink and white with strands that hang."""
    t = Tree((162, 13), (35, 6), seed); t.loose = True; t.blossom = True
    t.limb((0, 0, 0), (0, h * .3, 0), 2 if h >= 12 else 1)
    foot(t, [(0, 0), (1, 0), (0, 1), (1, 1)] if h >= 12 else [(0, 0)], 2)
    a = t.r.uniform(0, 6.3); n = 3 if h < 10 else 4 if h < 14 else 5
    for k in range(n):
        turn = a + k * 2 * math.pi / n + t.r.uniform(-.3, .3)
        tip, _ = spread(t, (0, int(h * .3), 0), turn, h * t.r.uniform(.45, .55), h * t.r.uniform(.66, .78))
        spray(t, tip, max(2.3, h * .2), max(1.6, h * .13), .55)
        spray(t, (tip[0] * .55, tip[1] + 1, tip[2] * .55), max(2.2, h * .18), max(1.6, h * .13), .5)
    spray(t, (0, h * .84, 0), h * .22, h * .14, .5)
    near_wood(t)
    t.hang(h * .22, .18, max(2, h // 4))
    dress(t)
    return t

def deadtree(h, seed):
    """The cherry's forked frame without its blossom."""
    t = cherry(h, seed)
    t.wood, t.blossom = (162, 12), False
    t.leaves, t.trim = set(), {}                           # dark oak half blocks do not match grey wood
    return t

FAMILIES = {"oak": oak, "birch": birch, "spruce": spruce, "dark oak": darkoak, "acacia": acacia, "willow": willow,
            "jungle": jungle, "sequoia": sequoia, "pine": pine, "olive": olive, "baobab": baobab, "palm": palm,
            "cypress": cypress, "cherry": cherry, "dead tree": deadtree}

SIZES = {"oak": (9, 12, 16, 22), "birch": (9, 12, 15, 18), "spruce": (11, 16, 21, 28), "dark oak": (9, 12, 15, 19),
         "acacia": (8, 9, 11, 12), "willow": (8, 11, 14, 17), "jungle": (12, 15, 19, 26), "sequoia": (26, 31, 38, 46),
         "pine": (14, 18, 22, 27), "olive": (7, 8, 10, 12), "baobab": (16, 20, 25, 30), "palm": (9, 12, 15, 19),
         "cypress": (12, 16, 20, 25), "cherry": (8, 11, 13, 16), "dead tree": (8, 11, 14, 18)}


def family(name, h, seed):
    """The recipe of one tree of a family."""
    return FAMILIES[name](h, seed).recipe()
