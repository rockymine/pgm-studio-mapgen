"""The parts a tree is put together from: the Tree itself, trunk, branches, leaf tufts, feet and half blocks.

A tree is grown round (0, 0) with its lowest blocks at height 0. `Tree.recipe()` is what a map states: a recipe of
kind `blocks` with the parts `foot`, `trunk` and `crown`, placed by a piece of kind `tree`. The families built from
these parts are in `tree_families.py`; a kind of your own starts the same way:

    from tree_parts import Tree, BARK, LEAVES, trunk, spread, spray, near_wood

    t = Tree(BARK["oak"], LEAVES["oak"], seed=3)
    trunk(t, 8)
    tip, _ = spread(t, (0, 5, 0), 1.2, 5, 8)        # a branch from the trunk, 5 long, its tip at height 8
    spray(t, tip, 2.5, 2)                           # an airy tuft of leaves at its end
    spray(t, (0, 9, 0), 3, 2.5)
    near_wood(t)                                    # no leaf far from wood
    recipes["my-oak"] = t.recipe()
"""
import itertools, math, random

FACES = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))                      # the four ways in plan

# The bark block of each wood and the leaves that never decay, as (id, data).
BARK = {"oak": (17, 12), "spruce": (17, 13), "birch": (17, 14), "jungle": (17, 15), "acacia": (162, 12), "dark oak": (162, 13)}
LEAVES = {"oak": (18, 4), "spruce": (18, 5), "birch": (18, 6), "jungle": (18, 7), "acacia": (161, 4), "dark oak": (161, 5)}
WOOD_SLAB = {(17, 12): 0, (17, 13): 1, (17, 14): 2, (17, 15): 3, (162, 12): 4, (162, 13): 5}   # the data of block 126


def beside(p):
    """The six blocks touching p by a face."""
    x, y, z = p
    return [(x + i, y + j, z + k) for i, j, k in FACES]


def noise(seed, x, y, z):
    """A number in 0..1 that is always the same for one seed and place."""
    return random.Random(hash((seed, x, y, z))).random()

def line(a, b):
    """The blocks from a to b, each touching the last by a face."""
    p = [round(v) for v in a]; q = [round(v) for v in b]
    d = [q[i] - p[i] for i in range(3)]; n = [0, 0, 0]; out = [tuple(p)]
    while p != q:
        i = min((i for i in range(3) if p[i] != q[i]), key=lambda i: (n[i] + .5) / abs(d[i]))
        p[i] += 1 if d[i] > 0 else -1; n[i] += 1; out.append(tuple(p))
    return out

class Tree:
    """A tree being grown: `logs` and `leaves` are sets of places, `trim` maps a place to a half block.
    `wood` and `leaf` are (id, data), see `BARK` and `LEAVES`; `seed` settles every choice."""

    def __init__(self, wood, leaf, seed):
        self.wood, self.leaf, self.r, self.seed = wood, leaf, random.Random(seed), seed
        self.logs, self.leaves = set(), set()
        self.branches, self.spine = [], {}                      # spine: height -> (x, z) of the trunk
        self.loose = False                                      # leaves may hold on by an edge or a corner
        self.trim = {}                                          # half blocks, fences and gates, by place
        self.mix = (leaf, 0)                                    # a second leaf and its share
        self.blossom = False                                    # pink wool turned partly into glass and panes
    def limb(self, a, b, thick=1):
        """Wood from a to b, `thick` blocks wide in x and z."""
        for x, y, z in line(a, b):
            for dx in range(thick):
                for dz in range(thick):
                    self.logs.add((x + dx, y, z + dz))
    def clump(self, c, rx, ry, rough=.3, under=.6):
        """A leaf mass round c, ragged at the edge and flatter below."""
        cx, cy, cz = c
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            for y in range(int(cy - ry * under) - 1, int(cy + ry) + 2):
                for z in range(int(cz - rx) - 1, int(cz + rx) + 2):
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / (ry if y >= cy else ry * under)) ** 2 + ((z - cz) / rx) ** 2
                    if d <= 1 + rough * (noise(self.seed, x, y, z) * 2 - 1.2):
                        self.leaves.add((x, y, z))
    def hang(self, outside, share, long):
        """Strands of leaves below the rim of the crown."""
        low = {}
        for x, y, z in self.leaves: low[x, z] = min(y, low.get((x, z), y))
        for (x, z), y in sorted(low.items()):
            if math.hypot(x, z) > outside and self.r.random() < share:
                for d in range(1, self.r.randint(2, max(3, long))):
                    if y - d >= 2: self.leaves.add((x, y - d, z))
    def cover(self, above):
        """Leaves on every open face of the wood over a height."""
        for x, y, z in list(self.logs):
            if y >= above:
                self.leaves.update({p for p in beside((x, y, z)) if p[1] >= y})
    def blocks(self):
        """Every block as [x, y, z, id, data]. A leaf no chain of faces ties to wood is left out, unless `loose`
        lets it hold by an edge or a corner. Nothing under height 0 is kept."""
        seen, todo = set(self.logs), list(self.logs)
        while todo:
            x, y, z = todo.pop()
            steps = itertools.product((-1, 0, 1), repeat=3) if self.loose else FACES
            for dx, dy, dz in steps:
                p = (x + dx, y + dy, z + dz)
                if p in self.leaves and p not in seen:
                    seen.add(p)
                    todo.append(p)
        rows = [[*p, *self.wood] for p in sorted(self.logs) if p[1] >= 0]
        rows += [[*p, *b] for p, b in sorted(self.trim.items()) if p[1] >= 0]
        mix, share = self.mix
        rows += [[*p, *(mix if noise(self.seed + 7, p[0] // 2, p[1] // 2, p[2] // 2) < share else self.leaf)]
                 for p in sorted(self.leaves & seen) if p not in self.logs and p not in self.trim and p[1] >= 0]
        if self.blossom:
            self.open_blossom(rows)
        return rows

    def recipe(self):
        """The recipe a map states. `foot` is the lowest course, `trunk` the wood standing under the lowest leaf or
        stacked straight up from the foot, `crown` everything else."""
        rows = self.blocks()
        wood = {(r[0], r[1], r[2]) for r in rows if (r[0], r[1], r[2]) in self.logs}
        low = min(r[1] for r in rows)
        under = min((r[1] for r in rows if (r[0], r[1], r[2]) not in self.logs), default=math.inf)
        parts = {"foot": [], "trunk": [], "crown": []}
        for row in rows:
            x, y, z = row[:3]
            if y == low:
                part = "foot"
            elif (x, y, z) in wood and (y < under or all((x, h, z) in wood for h in range(low, y))):
                part = "trunk"
            else:
                part = "crown"
            parts[part].append(row)
        return {"kind": "blocks", "parts": [{"name": name, "blocks": blocks} for name, blocks in parts.items() if blocks]}

    def open_blossom(self, rows):
        """Turns wool with open faces into stained glass or panes, the more open the likelier."""
        full = {(r[0], r[1], r[2]) for r in rows}
        for r in rows:
            if r[3] != 35: continue
            x, y, z = r[:3]
            open_ = sum(p not in full for p in beside((x, y, z)))
            roll = self.r.random()
            if open_ >= 4 and roll < .7: r[3] = 160
            elif open_ >= 2 and roll < .6: r[3] = 95

def around(angle, far, y):
    """The place `far` from the trunk at (0, 0) toward `angle` (radians), at height y."""
    return (math.cos(angle) * far, y, math.sin(angle) * far)

def roots(t, width, long):
    """Four roots running `long` blocks out from a trunk `width` wide."""
    for k in range(4):
        a = k * math.pi / 2 + t.r.uniform(-.5, .5); c = (width - 1) / 2
        t.limb((c + math.cos(a) * width / 2, t.r.randint(0, 1), c + math.sin(a) * width / 2),
               (c + math.cos(a) * (width / 2 + long), 0, c + math.sin(a) * (width / 2 + long)))

def walk(a, b):
    """A branch that loosens toward its end: blocks touch by a face at first, then by an edge, at the tip by a corner."""
    n = max(1, math.ceil(max(abs(q - p) for p, q in zip(a, b))))
    out = [tuple(round(p) for p in a)]
    for i in range(1, n + 1):
        p = tuple(round(p + (q - p) * i / n) for p, q in zip(a, b)); last = out[-1]
        allowed = 1 if i <= n * .45 else 2 if i <= n * .75 else 3
        step = list(last)
        for axis in (1, 0, 2):                      # fill in until the next block touches closely enough
            if sum(u != v for u, v in zip(step, p)) <= allowed: break
            if step[axis] != p[axis]:
                step[axis] = p[axis]; out.append(tuple(step))
        out.append(p)
    return out

def bough(t, a, b, twig=False):
    """A branch one block thick. With `twig` the wood stops short of the end and the leaves cover the rest."""
    path = walk(a, b)
    kept = [p for i, p in enumerate(path) if not twig or i <= len(path) * .85]
    t.logs.update(kept); t.branches.append(kept)
    return kept

def crowds(t, path, start):
    """How many blocks of a new branch, away from where it starts, come next to an earlier one."""
    old = {p for b in t.branches for p in b}
    return sum(1 for p in path if math.dist(p, start) > 2.3 and
               any(max(abs(p[i] - q[i]) for i in range(3)) <= 1 for q in old))

def spread(t, start, angle, far, top):
    """A branch toward `angle`, turned or shortened until it keeps its distance from the others."""
    best = None
    for shorter in (1, .8):
        for off in (0, .25, -.25, .5, -.5):
            tip = (start[0] + math.cos(angle + off) * far * shorter, top, start[2] + math.sin(angle + off) * far * shorter)
            c = crowds(t, walk(start, tip), start)
            if best is None or c < best[0]: best = (c, tip)
            if not c: break
        if not best[0]: break
    return best[1], bough(t, start, best[1], True)

def foot(t, cells, high):
    """A foot that is wider on some sides than others, each side to its own height."""
    sides = [(x + dx, z + dz) for x, z in cells for dx, dz in SIDES if (x + dx, z + dz) not in cells]
    t.r.shuffle(sides)
    for k, (x, z) in enumerate(sides[:t.r.randint(2, 3)]):
        for y in range(max(1, high - k)): t.logs.add((x, y, z))

def trunk(t, top, thick_to=0, wander=0):
    """One column, three blocks in plan up to `thick_to`, that steps sideways now and then."""
    x = z = 0; t.spine = {}
    for y in range(int(top) + 1):
        if wander and y > 2 and y % wander == 0 and y < top - 1:
            px, pz = x, z
            if t.r.random() < .5: x += t.r.choice((-1, 1))
            else: z += t.r.choice((-1, 1))
            t.logs.add((x, y - 1, z))
        t.logs.add((x, y, z)); t.spine[y] = (x, z)
        if y < thick_to: t.logs.update({(x + 1, y, z), (x, y, z + 1)})
        if y < thick_to * .55: t.logs.add((x + 1, y, z + 1))
    return x, z

def puff(t, c, extra):
    """A 2x2x2 cube of leaves, a corner or two taken out, a few blocks set round it, now and then a strand below."""
    x, y, z = (math.floor(v) for v in c)
    cube = [(x + i, y + j, z + k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    t.r.shuffle(cube)
    t.leaves.update(cube[t.r.randint(0, 2):])
    ring = [(x + i, y + j, z + k) for i in (-1, 0, 1, 2) for j in (-1, 0, 1, 2) for k in (-1, 0, 1, 2)
            if sum(v in (-1, 2) for v in (i, j, k)) in (1, 2) and not (j == 2 and t.r.random() < .5)]
    t.leaves.update(t.r.sample(ring, extra))
    if t.r.random() < .3:
        hx, hz = x + t.r.choice((-1, 0, 1, 2)), z + t.r.choice((-1, 0, 1, 2))
        t.leaves.update((hx, y - d, hz) for d in range(0, t.r.randint(2, 3)) if y - d > 2)

def spray(t, c, r, ry, keep=.6):
    """An airy tuft of leaves: blocks of a small ellipsoid, each there by chance, holding on by edges and corners."""
    for x in range(int(c[0] - r) - 1, int(c[0] + r) + 2):
        for y in range(int(c[1] - ry) - 1, int(c[1] + ry) + 2):
            for z in range(int(c[2] - r) - 1, int(c[2] + r) + 2):
                if ((x - c[0]) / r) ** 2 + ((y - c[1]) / ry) ** 2 + ((z - c[2]) / r) ** 2 <= 1 and t.r.random() < keep:
                    t.leaves.add((x, y, z))

def near_wood(t, far=3.2):
    """Drops every leaf farther than `far` from all wood."""
    wood = list(t.logs)
    t.leaves = {p for p in t.leaves if min(math.dist(p, w) for w in wood) <= far}

STAIR, FENCE, GATE = 164, (191, 0), 186                             # dark oak

def dress(t):
    """Rounds the branches with half blocks: slabs and stairs at edge steps, fences and gates at the ends.
    The slabs take the tree's wood; stairs, fences and gates are dark oak, so it suits dark trunks."""
    low_slab = (126, WOOD_SLAB[t.wood])
    top_slab = (126, WOOD_SLAB[t.wood] + 8)
    def put(p, block):
        if p not in t.logs and p not in t.trim and p[1] > 0: t.trim[p] = block
    for path in t.branches:
        for a, b in zip(path, path[1:]):
            d = [b[i] - a[i] for i in range(3)]
            if not d[1] or sum(v != 0 for v in d) != 2: continue      # only up or down, never sideways
            if t.r.random() > .65: continue                           # a targeted touch, not every step
            low, high = (a, b) if d[1] > 0 else (b, a)
            over = (low[0], high[1], low[2]); under = (high[0], low[1], high[2])
            put(over, low_slab)                                           # half a block on top of the lower one
            if t.r.random() < .35:                                    # an upside down stair under the higher one
                dx, dz = low[0] - high[0], low[2] - high[2]
                put(under, (STAIR, 4 + (0 if dx > 0 else 1 if dx < 0 else 2 if dz > 0 else 3)))
            else: put(under, top_slab)
        if len(path) < 3: continue
        end, before = path[-1], path[-2]
        dx, dz = end[0] - before[0], end[2] - before[2]
        ux, uz = ((1 if dx > 0 else -1), 0) if abs(dx) >= abs(dz) and dx else (0, 1 if dz > 0 else -1)
        out = (end[0] + ux, end[1], end[2] + uz)
        roll = t.r.random()
        if roll < .3: put(out, FENCE)
        elif roll < .55: put(out, (GATE, 0 if ux else 1))
        else: put(out, top_slab); put((out[0] + ux, out[1], out[2] + uz), low_slab)
        if len(path) >= 4 and t.r.random() < .6:                      # a twig to the side, set back from the end
            at = path[-t.r.randint(2, 3)]
            side = t.r.choice((-1, 1)); sx, sz = -uz * side, ux * side
            first = (at[0] + sx, at[1], at[2] + sz)
            if first not in t.logs and first not in t.trim:
                put(first, FENCE)
                if t.r.random() < .5: put((first[0] + sx, first[1], first[2] + sz), (GATE, 0 if sx else 1))
