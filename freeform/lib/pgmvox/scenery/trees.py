"""Trees: hand-built trees planted whole, from the studio's tree library or a board's own cut.

    lib = library()                                  # the studio's copied trees, by name ("oak-3", "birch-7")
    by = kinds(lib)                                  # {"oak": [...], "birch": [...], "tiny-oak": [...]}
    plant(w, x, z, by["birch"][2], turn=1)           # one tree, its foot on the ground at (x, z)
    scatter(w, zone, by, {"oak": 0.3, "birch": 0.7}, rng, planted=placed)   # a wood, crowns spaced

**A tree is planted whole, as its author built it, or not at all.** Its blocks are offsets from its foot, the
lowest wood block, and every block on that lowest row rests on the ground: the tree stands on the lowest ground
under that row, as the studio's own stamp seats it. A block that would land in anything but air or plants refuses
the whole tree, except ground and rock, which a crown meeting a hillside gives way to. Leaves are written with the
no-decay bit, so a crown never rots.

**A turned tree turns its blocks with it.** A quarter turn moves every offset and turns each block's data with
`orient.turn_data`, so a lying log's axis and a stair's facing follow the body rather than staying as cut.

**A wood is scattered with its crowns apart.** Two trees stand no nearer than `spacing` times the sum of their
crown radii, so a wood reads as trees and not one mass of leaves; a spacing under one lets crowns touch.
"""
import json
import math
import os
import re
from dataclasses import dataclass

import numpy as np

from pgmvox.core.blocks import B
from pgmvox.core.orient import turn_data
from pgmvox.core.world import studio_root

LEAVES = (B.LEAVES, B.LEAVES2)
WOOD = (B.LOG, B.LOG2)
PLANTS = {B.AIR, B.TALLGRASS, B.FLOWER, B.DANDELION, B.DOUBLE_PLANT, B.LEAVES, B.LEAVES2, B.VINE}
GIVES_WAY = {B.GRASS, B.DIRT, B.STONE, B.COBBLE, B.GRAVEL}      # a crown meeting a hillside: the hill wins
NO_DECAY = 4


@dataclass(frozen=True)
class Tree:
    name: str
    kind: str                     # the name without its number: "oak", "tiny-spruce"
    blocks: tuple                 # ((dx, dy, dz, id, data), ...) from the foot
    crown: int                    # the leaves' reach from the foot, in blocks
    height: int
    builder: str | None = None


def _tree(name, kind, rows, builder=None):
    rows = tuple(tuple(int(v) for v in r[:5]) for r in rows if len(r) >= 5 and r[3] != B.AIR)
    leaves = [max(abs(r[0]), abs(r[2])) for r in rows if r[3] in LEAVES]
    ys = [r[1] for r in rows]
    return Tree(name, kind, rows, max(leaves) if leaves else 0, max(ys) - min(ys) + 1 if ys else 0, builder)


def library(path=None):
    """The studio's copied trees, {name: Tree}, from its Library/trees.json (path overrides where)."""
    path = path or os.path.join(studio_root(), "src", "PgmStudio.Minecraft", "Library", "trees.json")
    with open(path) as f:
        doc = json.load(f)
    out = {}
    for name, entry in doc["trees"].items():
        style = entry["style"]
        if style.get("body"):
            out[name] = _tree(name, re.sub(r"-\d+$", "", name), style["body"], style.get("builder"))
    return out


def load(path):
    """A board's own cut, {kind: [{"blocks": [...]}, ...]}, as {name: Tree} named kind-1, kind-2, ..."""
    with open(path) as f:
        doc = json.load(f)
    return {f"{kind}-{i + 1}": _tree(f"{kind}-{i + 1}", kind, t["blocks"])
            for kind, ts in doc.items() for i, t in enumerate(ts)}


def kinds(lib):
    """{kind: [Tree, ...]} in name order."""
    out = {}
    for name in sorted(lib, key=lambda n: (lib[n].kind, int(re.findall(r"\d+$", n)[0]) if re.findall(r"\d+$", n) else 0)):
        out.setdefault(lib[name].kind, []).append(lib[name])
    return out


def turned(tree, turn):
    """The tree's blocks after `turn` quarter turns clockwise seen from above (x, z) -> (-z, x)."""
    out = []
    for dx, dy, dz, i, d in tree.blocks:
        for _ in range(turn % 4):
            dx, dz = -dz, dx
            d = turn_data(i, d, "cw")
        out.append((dx, dy, dz, i, d))
    return out


def plant(w, x, z, tree, turn=0, allowed=None, through=PLANTS, gives_way=GIVES_WAY, ground=None):
    """Plant `tree` with its foot at (x, z), turned `turn` quarter turns. allowed(x, z) may refuse a column any
    block of it would stand in. `ground(x, z)` is the surface it stands on (the column's top where None), so a
    tree can stand under an overhang. Returns True if it stood, False (and nothing written) if it was refused."""
    body = turned(tree, turn)
    if not body:
        return False
    rest = min(b[1] for b in body)
    top = ground or w.top
    tops = [top(x + dx, z + dz) for dx, dy, dz, _, _ in body if dy == rest]
    if min(tops) < 0:
        return False
    base = min(tops) + 1 - rest
    cells = []
    for dx, dy, dz, i, d in body:
        X, Y, Z = x + dx, base + dy, z + dz
        if not w.inside(X, Y, Z) or (allowed is not None and not allowed(X, Z)):
            return False
        cur = w.id(X, Y, Z)
        if cur in gives_way:
            continue
        if cur not in through:
            return False
        cells.append((X, Y, Z, i, (d & 3) | NO_DECAY if i in LEAVES else d))
    for X, Y, Z, i, d in cells:
        if i in LEAVES and w.id(X, Y, Z) in LEAVES:
            continue                                            # a crown meeting a crown keeps the first
        w.set(X, Y, Z, i, d)
    for dx, dy, dz, i, _ in body:
        if dy == rest and i in WOOD and w.id(x + dx, base - 1 + rest, z + dz) == B.GRASS:
            w.set(x + dx, base - 1 + rest, z + dz, B.DIRT)        # no grass under a trunk
    return True


def claims(placed, x, z, crown):
    """DR-CLAIM, the studio's spacing: a trunk stands outside every other tree's crown, so two trunks are the
    larger crown apart. `placed` is [(x, z, crown, ...), ...], crowns as `Tree.crown` (the farthest leaf)."""
    return all(math.hypot(x - p[0], z - p[1]) >= max(crown, p[2]) for p in placed)


def scatter(w, zone, by_kind, weights, rng, spacing=0.85, tries=4000, planted=None, ok=None, allowed=None,
            ground=None, claim=False):
    """Plant a wood over zone (a mask over the world's columns): up to `tries` shuffled cells, each a tree of a
    kind drawn by `weights` ({kind: share}), a random one of that kind and a random quarter turn, kept only if its
    crown is `spacing` of the crown radii clear of every tree in `planted` [(x, z, radius), ...] (which it adds
    to) and ok(x, z, tree) allows it; `ground` is passed to plant. With `claim` the spacing is the studio's
    DR-CLAIM instead (`claims`), and `planted` holds whole crowns. Returns how many stood."""
    planted = [] if planted is None else planted
    X, Z = w.grid()
    names = list(weights)
    p = np.array([weights[k] for k in names], float)
    p /= p.sum()
    cells = np.argwhere(zone)
    rng.shuffle(cells)
    n = 0
    for i, k in cells[:tries]:
        x, z = int(X[i, k]), int(Z[i, k])
        group = by_kind[names[int(rng.choice(len(names), p=p))]]
        t = group[int(rng.integers(len(group)))]
        c = t.crown if claim else t.crown * 0.5
        if claim:
            if not claims(planted, x, z, c):
                continue
        elif any((x - px) ** 2 + (z - pz) ** 2 < ((c + pc) * spacing) ** 2 for px, pz, pc in planted):
            continue
        if ok is not None and not ok(x, z, t):
            continue
        if plant(w, x, z, t, int(rng.integers(4)), allowed, ground=ground):
            planted.append((x, z, c))
            n += 1
    return n


def dead_tree(w, x, y, z, rng, h, log=B.LOG2, kind=1):
    """A bare tree on the floor at y: a trunk h high, three to five arms leaning out of its upper half, each ending
    in a stub. No leaves. An arm fills only air and low plants."""
    import math
    for k in range(1, h + 1):
        w.set(x, y + k, z, log, kind)
    n = int(rng.integers(3, 6))
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        dx, dz = round(math.cos(a)), round(math.sin(a))
        if (dx, dz) == (0, 0):
            dx = 1
        y0 = y + int(rng.integers(max(2, h // 2), h))
        reach = int(rng.integers(2, 4))
        for s in range(1, reach + 1):
            bx, bz, by = x + dx * s, z + dz * s, y0 + (s // 2)
            if w.id(bx, by, bz) in (B.AIR, B.TALLGRASS, B.DEADBUSH):
                w.set(bx, by, bz, log, (kind | (4 if abs(dx) >= abs(dz) else 8)) if s < reach else kind)
        if rng.random() < 0.5:
            w.set(x + dx * reach, y0 + reach // 2 + 1, z + dz * reach, log, kind)


# ---- a board's trees: a forest with clearings, copses, a shore, a knoll ---------------------------------------
class Stand:
    """The trees of one board, planted under DR-CLAIM where `ok` (a mask over the world's columns) allows a trunk.
    `placed` is [(x, z, crown, name), ...] in planting order and `stats` counts them by where they stand.
    `gives_way` is the ground a crown meeting a hillside gives way to; a ground of sand or clay names its own."""

    def __init__(self, w, ok, rng, where=("forest", "fringe", "copse", "shore", "knoll"), gives_way=GIVES_WAY):
        self.w, self.ok, self.rng, self.gives_way = w, ok, rng, gives_way
        self.placed = []
        self.stats = {k: 0 for k in where}

    def put(self, x, z, tree, where):
        """Plant `tree` at (x, z) with a random quarter turn, if the column allows a trunk and DR-CLAIM holds."""
        w = self.w
        i, k = x - w.x0, z - w.z0
        if not (0 <= i < w.sx and 0 <= k < w.sz) or not self.ok[i, k] or not claims(self.placed, x, z, tree.crown):
            return False
        if plant(w, x, z, tree, int(self.rng.integers(4)), lambda X_, Z_: True, gives_way=self.gives_way):
            self.placed.append((x, z, tree.crown, tree.name))
            self.stats[where] = self.stats.get(where, 0) + 1
            return True
        return False


def forest_area(w, box, land, deg, seed, slack=(8, 0, 0, 0), ragged=7.0, inset=3.0, max_deg=42, least=120,
                edge_cell=14):
    """Where a forest stands: the box (x0, z0, x1, z1) with an edge bitten `ragged` blocks either way by fbm, on
    `land` under `max_deg`, opened once and kept only in pieces of `least` columns. `slack` (west, east, north,
    south) pushes a side's edge out past the box, for a side that is the board's own edge rather than the wood's."""
    from scipy import ndimage
    X, Z = w.grid()
    x0, z0, x1, z1 = box
    sw, se, sn, ss = slack
    edge = _fbm((w.sx, w.sz), edge_cell, 3, seed)
    inside = (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)
    d_box = np.minimum.reduce([X - x0 + sw, x1 - X + se, Z - z0 + sn, z1 - Z + ss]).astype(float)
    forest = inside & (d_box + ragged * edge > inset) & (deg < max_deg) & land
    forest = ndimage.binary_opening(forest, iterations=1)
    lab, n = ndimage.label(forest)
    if n:                                                           # the wood and any large piece of it, no specks
        size = ndimage.sum(forest, lab, range(1, n + 1))
        forest = np.isin(lab, 1 + np.nonzero(size >= least)[0])
    return forest


def _fbm(shape, cell, octaves, seed):
    from pgmvox.geom import noise
    return noise.fbm(shape, cell, octaves, seed=seed)


def forest(stand, area, by_kind, canopy, gaps, deg, radii=(5, 4), apart=22, canopy_apart=13, fringe=4,
           density=1.0, heart_off=None, clearing_depth=6, clearing_deg=22, log=(B.LOG2, 0)):
    """Fill a forest `area` from its heart out: up to len(`radii`) clearings deep in it, the `canopy` kind first
    (never on the fringe, `fringe` blocks deep, and `canopy_apart` from another of its kind), then the `gaps` kind
    wherever DR-CLAIM still allows one. `density` under 1 keeps that share of the trees that would stand. A log
    pile at each clearing's heart, of `log` lying along x, and three stumps round it. `heart_off` (a mask) keeps
    clearings off part of the area, such as its outer edge. Returns the clearings, their mask and the props."""
    from scipy import ndimage
    w, rng, ok = stand.w, stand.rng, stand.ok
    X, Z = w.grid()
    depth = ndimage.distance_transform_edt(area)
    heart = area & (depth >= clearing_depth) & (deg < clearing_deg) & ok
    if heart_off is not None:
        heart &= ~heart_off
    heart = np.argwhere(heart)
    rng.shuffle(heart)
    clearings = []
    for i, k in heart:
        x, z = int(X[i, k]), int(Z[i, k])
        if all(math.hypot(x - a, z - b) >= apart for a, b, _r in clearings):
            clearings.append((x, z, radii[len(clearings)]))
        if len(clearings) == len(radii):
            break
    clear = np.zeros_like(area)
    for cx, cz, r in clearings:
        clear |= np.hypot(X - cx, Z - cz) <= r
    wood = area & ~clear
    cells = np.argwhere(wood)
    rng.shuffle(cells)
    order = sorted(cells.tolist(), key=lambda c: -depth[c[0], c[1]] + rng.normal(0, 4))   # fill from the heart
    for kind in (canopy, gaps):                     # the canopy first, then its gaps
        group = by_kind[kind]
        for i, k in order:
            edge = depth[i, k] < fringe
            if kind == canopy and kind != gaps and (edge or any(
                    math.hypot(X[i, k] - px, Z[i, k] - pz) < canopy_apart
                    for px, pz, _c, nm in stand.placed if nm.rsplit("-", 1)[0] == canopy)):
                continue                    # the edge is the gaps kind's, and the canopy stands out of it, apart
            t = group[int(rng.integers(len(group)))]
            if density < 1 and rng.random() >= density:
                continue
            stand.put(int(X[i, k]), int(Z[i, k]), t, "fringe" if edge else "forest")
    props = []
    lid, ld = log
    for cx, cz, r in clearings:                     # a log pile at the heart of each clearing, stumps round it
        hm = w.heightmap()
        g = lambda x, z: int(hm[x - w.x0, z - w.z0])                                         # noqa: E731
        y = max(g(cx + a, cz + b) for a in (-1, 0, 1) for b in (0, 1)) + 1
        for a in (-1, 0, 1):
            for b in (0, 1):
                for yy in range(g(cx + a, cz + b) + 1, y + 1):
                    w.set(cx + a, yy, cz + b, lid, ld | 4)               # logs lying along x, bedded to the slope
        for a in (-1, 0):
            w.set(cx + a, y + 1, cz, lid, ld | 4)                        # two more on top
        props.append(("log pile", cx, cz))
        for _ in range(3):
            for _try in range(20):
                t, d = rng.uniform(0, 2 * math.pi), rng.uniform(2.5, r - 0.5)
                x, z = int(round(cx + d * math.cos(t))), int(round(cz + d * math.sin(t)))
                if all(abs(x - px) + abs(z - pz) > 2 for _n, px, pz in props):
                    break
            w.set(x, g(x, z) + 1, z, lid, ld)
            if rng.random() < 0.4:
                w.set(x, g(x, z) + 2, z, lid, ld)
            props.append(("stump", x, z))
    return dict(clearings=clearings, clear=clear, props=props)


def pick_kind(rng, weights):
    """A kind from [(kind, share), ...]: one uniform draw against the running total, so (a, 0.5), (b, 0.5) is
    `a if rng.random() < 0.5 else b`."""
    r, acc = rng.random(), 0.0
    total = sum(s for _k, s in weights)
    for kind, share in weights:
        acc += share / total
        if r < acc:
            return kind
    return weights[-1][0]


def copses(stand, centres, by_kind, weights, count=(3, 6), spread=4, tries=60):
    """A handful of trees round each centre: `count` (lo, hi) of them, a normal `spread` about it, kinds by
    `weights` [(kind, share), ...]."""
    rng = stand.rng
    for cx, cz in centres:
        want = int(rng.integers(*count))
        for _ in range(tries):
            if want == 0:
                break
            x, z = int(round(cx + rng.normal(0, spread))), int(round(cz + rng.normal(0, spread)))
            group = by_kind[pick_kind(rng, weights)]
            want -= stand.put(x, z, group[int(rng.integers(len(group)))], "copse")


def shore(stand, wet, trees, n=2, band=(7, 10), side="north"):
    """`n` trees on a lake's `side` shore, `band` blocks back from the water and further than their own crown, so
    the crowns reach the bank and not the water. `trees` is the list to draw from."""
    from scipy import ndimage
    if not wet.any() or not trees:
        return
    w, rng, ok = stand.w, stand.rng, stand.ok
    X, Z = w.grid()
    dw = ndimage.distance_transform_edt(~wet)
    side_m = {"north": Z < Z[wet].mean(), "south": Z > Z[wet].mean(), "west": X < X[wet].mean(),
              "east": X > X[wet].mean(), "any": np.ones_like(wet)}[side]
    done = 0
    for i, k in sorted(np.argwhere(ok & side_m & (dw >= band[0]) & (dw <= band[1])).tolist(),
                       key=lambda c: dw[c[0], c[1]]):
        if done >= n:
            break
        t = trees[int(rng.integers(len(trees)))]
        if dw[i, k] > t.crown:
            done += stand.put(int(X[i, k]), int(Z[i, k]), t, "shore")


def knoll(stand, top, deg, tree, away=None, window=9, around=21, max_deg=22, margin=0):
    """One tree alone on the most prominent knoll that is open ground: the highest column in a `window` square,
    ranked by how far it rises over the mean of an `around` square; `away` masks ground it keeps off (a forest).
    `margin` keeps the knoll that many blocks inside the volume's sides, where a board's highest ground is its
    edge and a crown there would leave the volume."""
    from scipy import ndimage
    w, ok = stand.w, stand.ok
    X, Z = w.grid()
    hm = top.astype(float)
    prom = hm - ndimage.uniform_filter(hm, around)
    m = (hm == ndimage.maximum_filter(hm, window)) & ok & (deg < max_deg)
    if away is not None:
        m &= ~away
    if margin:
        inner = np.zeros_like(m)
        inner[margin:-margin, margin:-margin] = True
        m &= inner
    for i, k in sorted(np.argwhere(m).tolist(), key=lambda c: -prom[c[0], c[1]]):
        if stand.put(int(X[i, k]), int(Z[i, k]), tree, "knoll"):
            return True
    return False


def snow_on_crowns(w, placed, rng, share=0.7, layer=(B.SNOW_LAYER, 0)):
    """A layer of snow on the top leaf of `share` of every crown's columns, as hoarfrost-reach lays it."""
    ids = w.ids
    n = 0
    for x, z, crown, *_ in placed:
        for dx in range(-crown, crown + 1):
            for dz in range(-crown, crown + 1):
                i, k = x + dx - w.x0, z + dz - w.z0
                if not (0 <= i < w.sx and 0 <= k < w.sz):
                    continue
                col = ids[i, :, k]
                ys = np.nonzero(np.isin(col, LEAVES))[0]
                if len(ys):
                    y = int(ys.max())
                    if y + 1 < w.sy and col[y + 1] == 0 and rng.random() < share:
                        w.set(w.x0 + i, y + 1, w.z0 + k, *layer)
                        n += 1
    return n
