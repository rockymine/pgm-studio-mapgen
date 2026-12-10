"""Pillar Dash: course segments built from solid elements, generated per difficulty tier.

A runner moves fast across the tops of pillars, blocks and walls, carrying blocks for the moves a jump
cannot make: a short bridge across a wide gap, or a step or two up against an element that stands higher.
A segment sits in a box nine blocks wide (x 0..8) and twenty high (y 0..19) running along +z. It is entered
from the previous segment's exit, a 3x3 block at x 3..5, z -3..-1 with its top block at local y ENTRY_TY,
and ends on its own exit, the same 3x3 block at z length-3..length-1, so any segment chains onto any other.

Every move between two elements is measured from top to top: the gap between their footprints less the
player's width against `move.jump_reach` for the rise. A move with enough slack is a jump. One without is
a bridge or a climb, costed in the blocks a runner places: a block per block of gap a jump cannot cover,
and a block per step up past the first. A tier sets the gaps, rises and element kinds it draws from, the
least slack its jumps keep, and the blocks a segment may ask for.
"""
import math
import random

from pgmvox import B
from pgmvox.core import move as M

WIDTH, HEIGHT = 9, 20
ENTRY_TY = 9                      # top block of the entry element, local y
MIN_TY, MAX_TY = 5, 15
MAX_RISE = 1.25
COMFORT_GAP = 3                   # a flat gap of up to this many blocks is a jump at every tier

COLOUR = {1: 5, 2: 4, 3: 1, 4: 14, 5: 10}            # stained clay: lime, yellow, orange, red, purple
CAP = {1: (B.QUARTZ, 0), 2: (B.QUARTZ, 0), 3: (B.QUARTZ, 0), 4: (B.QUARTZ, 0), 5: (B.QUARTZ, 0)}

# kind: (width x, depth z, block depth range)
KINDS = {
    "pillar1": (1, 1, (5, 7)),
    "pillar2": (2, 2, (6, 9)),
    "cube3": (3, 3, (3, 3)),
    "cube4": (4, 4, (4, 4)),
    "wall": (2, None, (6, 8)),                        # length along z drawn per wall
}

TIERS = {
    1: dict(gaps=(1, 2, 2), rises=(-1, 0, 0, 1), slack=1.6, budget=2, length=(16, 19),
            kinds={"cube3": 3, "cube4": 2, "pillar2": 3, "wall": 1}),
    2: dict(gaps=(1, 2, 3), rises=(-1, 0, 1, 1, 2), slack=1.2, budget=3, length=(16, 20),
            kinds={"cube3": 2, "pillar2": 4, "wall": 2, "cube4": 1}),
    3: dict(gaps=(2, 3, 3), rises=(-2, -1, 0, 1, 2), slack=0.95, budget=4, length=(17, 21),
            kinds={"pillar2": 4, "pillar1": 2, "wall": 3, "cube3": 1}),
    4: dict(gaps=(2, 3, 4), rises=(-2, -1, 0, 1, 2, 3), slack=0.75, budget=6, length=(18, 22),
            kinds={"pillar2": 3, "pillar1": 3, "wall": 3, "cube3": 1}),
    5: dict(gaps=(3, 4, 4, 5), rises=(-2, -1, 0, 1, 2, 3), slack=0.55, budget=8, length=(18, 22),
            kinds={"pillar1": 4, "pillar2": 2, "wall": 3}),
}


class Element:
    """A solid prism: cells x0..x1, z0..z1, its top block at ty and depth blocks deep."""

    def __init__(self, kind, x0, x1, z0, z1, ty, depth, tier):
        self.kind, self.x0, self.x1, self.z0, self.z1 = kind, x0, x1, z0, z1
        self.ty, self.depth, self.tier = ty, depth, tier

    @property
    def rect(self):
        return (self.x0, self.x1 + 1, self.z0, self.z1 + 1)

    @property
    def top(self):
        return self.ty + 1

    def blocks(self):
        body = (B.STAINED_CLAY, COLOUR[self.tier])
        cap = (B.SEA_LANTERN, 0) if self.kind == "exit" else CAP[self.tier]
        out = []
        for x in range(self.x0, self.x1 + 1):
            for z in range(self.z0, self.z1 + 1):
                for y in range(max(0, self.ty - self.depth + 1), self.ty + 1):
                    bid, d = cap if y == self.ty else body
                    out.append((x, y, z, bid, d))
        return out


def rect_gap(a, b):
    gx = max(0.0, max(a[0], b[0]) - min(a[1], b[1]))
    gz = max(0.0, max(a[2], b[2]) - min(a[3], b[3]))
    return gx, gz


def move(a, b, slack_want):
    """(kind, slack, blocks) of the move from a's top to b's: a jump, or the blocks a bridge or climb costs."""
    gx, gz = rect_gap(a.rect, b.rect)
    need = math.hypot(max(0.0, gx - 0.6), max(0.0, gz - 0.6))
    rise = b.top - a.top
    if rise <= MAX_RISE:
        reach = M.jump_reach(rise)
        slack = reach - need
        if reach > 0 and slack >= slack_want:
            return "jump", round(slack, 2), 0
    gap = max(gx, gz)
    if rise >= 2:
        # over void a climb starts from a bridge to within a jump of the element, then a tower to one under its top
        bridge = max(0, math.ceil(gap) - 1)
    else:
        bridge = max(0, math.ceil(gap - COMFORT_GAP))
    climb = max(0, math.ceil(rise) - 1)
    kind = "climb" if climb and not bridge else ("bridge" if bridge and not climb else "bridge+climb")
    return kind, None, max(1, bridge + climb)        # a move no jump makes costs a block at least


ENTRY = Element("exit", 3, 5, -3, -1, ENTRY_TY, 3, 1)


def place(kind, prev, gap, rise, side, rng, tier, room):
    """An element of a kind after prev: gap blocks on in z, its top rise over prev's, on a side of the lane."""
    w, d, (dmin, dmax) = KINDS[kind]
    if kind == "wall":
        d = rng.randint(4, 7)
        x0 = 0 if side == "left" else WIDTH - 2
    else:
        x0 = {"left": rng.randint(0, 1), "right": WIDTH - w - rng.randint(0, 1),
              "centre": (WIDTH - w) // 2}[side]
    z0 = prev.z1 + gap + 1
    if z0 + d - 1 > room:
        return None
    ty = prev.ty + rise
    if not MIN_TY <= ty <= MAX_TY:
        return None
    depth = min(rng.randint(dmin, dmax), ty + 1)
    return Element(kind, x0, x0 + w - 1, z0, z0 + d - 1, ty, depth, tier)


def make_segment(tier, rng):
    """(elements, length, dy, moves, blocks) for a tier; moves is [(kind, slack, blocks, element kind)]."""
    p = TIERS[tier]
    kinds = [k for k, n in p["kinds"].items() for _ in range(n)]
    for _ in range(4000):
        length = rng.randint(*p["length"])
        room = length - 4 - 2                          # the exit's 3 rows and a gap of at least 2 before it
        elements, moves, prev, side, spent = [], [], ENTRY, "centre", 0
        stuck = 0
        while stuck < 40:
            kind = rng.choice(kinds)
            nxt = {"left": ["right", "centre"], "right": ["left", "centre"], "centre": ["left", "right"]}[side]
            new_side = rng.choice(nxt) if kind != "wall" else rng.choice([s for s in nxt if s != "centre"] or nxt)
            el = place(kind, prev, rng.choice(p["gaps"]), rng.choice(p["rises"]), new_side, rng, tier, room)
            if el is None:
                stuck += 1
                continue
            kind_m, slack, blocks = move(prev, el, p["slack"])
            if spent + blocks > p["budget"]:
                stuck += 1
                continue
            elements.append(el)
            moves.append((kind_m, slack, blocks, el.kind))
            spent += blocks
            prev, side = el, new_side
        if len(elements) < 3:
            continue
        exit_el = None
        for dy in sorted(range(-2, 4), key=lambda d: (abs(d - 1), rng.random())):
            cand = Element("exit", 3, 5, length - 3, length - 1, ENTRY_TY + dy, 3, tier)
            if cand.z0 - prev.z1 - 1 < 1:
                break
            kind_m, slack, blocks = move(prev, cand, p["slack"])
            if spent + blocks <= p["budget"]:
                exit_el = cand
                moves.append((kind_m, slack, blocks, "exit"))
                spent += blocks
                break
        if exit_el is None:
            continue
        if tier >= 2 and spent == 0:
            continue                                   # from the second tier on, every segment asks for a block
        elements.append(exit_el)
        return elements, length, exit_el.ty - ENTRY_TY, moves, spent
    raise RuntimeError(f"no segment for tier {tier}")


def blocks_of(elements):
    out = []
    for el in elements:
        out.extend(el.blocks())
    return out


def bounds(blocks):
    xs, ys, zs = zip(*[(b[0], b[1], b[2]) for b in blocks])
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def finish_blocks():
    """The finish: two blocks of gap, then an emerald pad seven wide and five deep with gold posts."""
    out = []
    for x in range(1, WIDTH - 1):
        for z in range(2, 7):
            out.append((x, ENTRY_TY, z, B.EMERALD_BLOCK, 0))
            out.append((x, ENTRY_TY - 1, z, B.GOLD_BLOCK, 0))
    for x in (1, WIDTH - 2):
        for y in range(ENTRY_TY + 1, ENTRY_TY + 5):
            out.append((x, y, 7, B.GOLD_BLOCK, 0))
    for x in range(1, WIDTH - 1):
        out.append((x, ENTRY_TY + 5, 7, B.GOLD_BLOCK, 0))
    return out


def build_all(seed, per_tier):
    """Every template: [(id, tier, elements, length, dy, moves, blocks)], tiers in order, per_tier each."""
    rng = random.Random(seed)
    out = []
    for tier in sorted(TIERS):
        for _ in range(per_tier):
            elements, length, dy, moves, spent = make_segment(tier, rng)
            out.append((len(out), tier, elements, length, dy, moves, spent))
    return out
