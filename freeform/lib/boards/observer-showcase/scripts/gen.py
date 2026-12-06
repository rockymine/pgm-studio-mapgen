"""Observer spawns, six ways: each one built for a board of this repository, in that board's materials, and each
carrying the two signs every observer spawn exists for, the map's name over its game mode and the people who made it.
No objectives and no match: it is a swatch book.

    python3 gen.py <build-dir>

    core sample     Map Snow R8: a drill core lifted out of the snowfield, its beds dipping, a spruce on its top and
                    the roots it was pulled with still hanging under it
    lookout         Map Bowl CTW: a masonry tower on a crag of the board's stone, the observer on its roof inside the
                    crown, the signs on the crown
    name terrace    Riad: a terrace of red sandstone whose floor spells the map's name in tile, read from where the
                    observer stands, over a root of banded clay
    arch            Map Hybrid R5: a natural arch between two rock buttresses, the observer at its crown
    model           Brittlebush III: the board itself at an eighth of its size on a table, the observer on the walk
                    round it
    tree deck       Overgrowth: a deck of jungle planks round a jungle tree's bare trunk, under its crown, edged in the
                    board's mossy cobble, the signs on the trunk

Each observer stands where `STANDS` says, facing its signs; the world's spawn is the first of them.
"""
import math
import os
import sys

import numpy as np

from pgmvox import B, World, rng
from pgmvox.built import facade
from pgmvox.scenery import forms, trees
from pgmvox.surface import terrain

BOARD = "observer-showcase"
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
STEP = 52                                       # the specimens stand STEP apart along x
FLOOR = 40                                      # the height an observer stands about
STANDS = {}                                     # specimen -> (x, y, z, yaw) where its observer stands

# the wall sign's data for the way it faces, and the reader's right hand as they read it
SIGN = {"n": 2, "s": 3, "w": 4, "e": 5}
STEP_OF = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}
YAW = {"n": 0, "s": 180, "w": -90, "e": 90}     # the yaw of a reader who looks at a sign facing that way


def signs(w, x, y, z, facing, name, mode, authors, back=None):
    """The two signs: the map's name over its mode at (x, y, z), and who made it beside it on the reader's right
    hand, each on a wall sign facing `facing` and hung on `back`, the block behind it where that is air (left as it
    stands where None). Returns the yaw a reader in front of them looks along."""
    fx, fz = STEP_OF[facing]
    right = (fz, -fx)                           # the reader looks along (-fx, -fz); their right is that turned
    for k, lines in enumerate([["===", f"[{mode}]", name, "==="], ["made by"] + list(authors)[:3]]):
        sx, sz = x + right[0] * k, z + right[1] * k
        if back is not None and w.id(sx - fx, y, sz - fz) == B.AIR:
            w.set(sx - fx, y, sz - fz, *back)
        w.sign(sx, y, sz, lines, wall_facing=SIGN[facing])
    return YAW[facing]


def disc(cx, cz, r):
    return [(x, z) for x in range(math.floor(cx - r), math.ceil(cx + r) + 1)
            for z in range(math.floor(cz - r), math.ceil(cz + r) + 1)
            if (x + 0.5 - cx) ** 2 + (z + 0.5 - cz) ** 2 <= r * r]


def mask_of(w, cells):
    mask = np.zeros((w.sx, w.sz), dtype=bool)
    for x, z in cells:
        mask[x - w.x0, z - w.z0] = True
    return mask


def root(w, cells, under, paint, cone=1.6, seed=0):
    """A floating floor's root under `cells`, its top course at `under`, painted by paint(k) k blocks down."""
    mask = mask_of(w, cells)
    depth = terrain.root_depth(mask, cone=cone, power=0.9, rough=0.4, seed=seed)
    terrain.underside(w, mask, under + 1, depth=depth, paint=lambda k, x, z: paint(k), rng=rng(BOARD, f"root{seed}"))


# ---- core sample: Map Snow R8 ------------------------------------------------------------------------------------
def core_sample(cx, cz, w):
    """A drill core of the snowfield, eleven across and fifteen deep, its beds dipping to the east, cut clean round
    its side and hung with the roots it was pulled with."""
    top, depth, radius = FLOOR - 1, 15, 5.5
    beds = [(B.STONE, 0), (B.STONE, 5), (B.PACKED_ICE, 0), (B.STONE, 0), (B.GRAVEL, 0), (B.STONE, 6),
            (B.STONE, 0), (B.PACKED_ICE, 0), (B.STONE, 5), (B.HARDENED_CLAY, 0)]
    thickness = [3, 2, 1, 2, 1, 2, 3, 1, 2, 2]
    course = [bed for bed, n in zip(beds, thickness) for _ in range(n)]
    cells = disc(cx + 0.5, cz + 0.5, radius)
    for x, z in cells:
        dip = round((x - cx) * 0.45 + (z - cz) * 0.15)
        for y in range(top - depth, top - 2):
            w.set(x, y, z, *course[(y - (top - depth) + dip) % len(course)])
        w.set(x, top - 2, z, B.DIRT, 0)
        w.set(x, top - 1, z, B.DIRT, 0)
        w.set(x, top, z, B.SNOW, 0)
    for x in range(cx - 5, cx + 6):             # the trail across the field, trodden into the snow
        if (x + 0.5 - cx - 0.5) ** 2 + 0.25 <= radius ** 2:
            w.set(x, top, cz + 2, B.PACKED_ICE, 0)
    root(w, cells, top - depth, lambda k: (B.DIRT, 0) if k < 2 else (B.STONE, 0), cone=1.3, seed=1)
    spruce = trees.kinds(trees.library())["tiny-spruce"][0]
    trees.plant(w, cx - 3, cz - 3, spruce)
    for x, z in cells:                          # the snow lies on the top as the board's does
        if w.id(x, top + 1, z) == B.AIR:
            w.set(x, top + 1, z, B.SNOW_LAYER, 0)
    yaw = signs(w, cx, top + 2, cz - 4, "s", "Map Snow R8", "DTM", ["the dtm-plot study"], back=(B.LOG, 1))
    for x in (cx, cx + 1):                      # the sign board's post, one log under it
        w.set(x, top + 1, cz - 5, B.LOG, 1)
    STANDS["core sample"] = (cx + 0.5, top + 1, cz + 0.5, yaw)


# ---- lookout: Map Bowl CTW ---------------------------------------------------------------------------------------
def lookout(cx, cz, w):
    """A masonry tower seven across on a crag of the board's grey stone, the observer on its roof inside the crown."""
    crag_top = FLOOR - 13
    forms.tower(w, cx, cz, crag_top - 14, crag_top, 6.0, lambda y, b: (B.STONE, 5 if (y + int(b)) % 5 == 0 else 0),
                rng(BOARD, "crag"), taper=(0.45, 1.0), ledge_every=5, crown=(B.GRASS, 0), crown_r=0.9, vines=0,
                through=(0,))
    for x, z in disc(cx + 0.5, cz + 0.5, 5.5):  # the crag's top levelled for the tower's footing
        for y in range(crag_top - 3, crag_top + 1):
            w.set(x, y, z, B.STONE, 0)
        w.set(x, crag_top, z, B.GRASS, 0)
    height = FLOOR - crag_top - 1
    forms.masonry_tower(w, cx - 3, cz - 3, cx + 3, cz + 3, crag_top, height, door_side="s",
                        rng=rng(BOARD, "tower"), ladder_on="n")
    roof = crag_top + height
    for x in (cx, cx + 1):                      # the crown raised a course on the north side to carry the signs
        w.set(x, roof + 2, cz - 3, B.STONEBRICK, 3)
    yaw = signs(w, cx, roof + 2, cz - 2, "s", "Map Bowl CTW", "CTW", ["Opus 5.5"])
    STANDS["lookout"] = (cx + 0.5, roof + 1, cz + 1.5, yaw)


# ---- name terrace: Riad ------------------------------------------------------------------------------------------
def name_terrace(cx, cz, w):
    """A terrace of smooth red sandstone in a clay border, the map's name inlaid in its floor in blue and white
    tile, read from the south end where the observer stands; a parapet at the north end carries the signs."""
    name, top = "RIAD", FLOOR - 1
    x0, x1, z0, z1 = cx - 17, cx + 17, cz - 9, cz + 9
    cells = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
    for x, z in cells:
        edge = x in (x0, x1) or z in (z0, z1)
        w.set(x, top - 1, z, B.RED_SANDSTONE, 0)
        w.set(x, top, z, *((B.STAINED_CLAY, 1) if edge else (B.RED_SANDSTONE, 2)))
    letters = [facade.LETTERS[ch] for ch in name]
    scale = 2
    width = sum(len(rows[0]) * scale for rows in letters) + scale * (len(letters) - 1)
    lx = cx - width // 2
    for rows in letters:
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                for dx in range(scale):
                    for dz in range(scale):
                        x, z = lx + c * scale + dx, cz - 6 + r * scale + dz
                        colour = (B.STAINED_CLAY, 11) if cell == "#" else (B.STAINED_CLAY, 0)
                        w.set(x, top, z, *colour)
        lx += len(rows[0]) * scale + scale
    bands = [(B.STAINED_CLAY, d) for d in (1, 0, 1, 14, 4, 1, 12, 0, 1)]
    root(w, cells, top - 2, lambda k: bands[k % len(bands)] if k < 9 else (B.RED_SANDSTONE, 0), cone=1.1, seed=3)
    for x in range(x0, x1 + 1):                 # the parapet along the north edge, its ends stepped down
        h = 2 if abs(x - cx) < 8 else 1
        for y in range(top + 1, top + 1 + h):
            w.set(x, y, z0, B.RED_SANDSTONE, 2)
        w.set(x, top + 1 + h, z0, B.RED_SANDSTONE_SLAB, 0)
    for x in (x0 + 1, x1 - 1):                  # olives in the two south corners
        trees.plant(w, x, z1 - 1, trees.kinds(trees.library())["small-olive"][0])
    for x in (cx - 3, cx + 4):
        w.set(x, top + 1, z0 + 1, B.FLOWER_POT, 0)
    yaw = signs(w, cx, top + 2, z0 + 1, "s", "Riad", "KOTF", ["Claude (freeform", "generator)"])
    STANDS["name terrace"] = (cx + 0.5, top + 1, z1 - 1.5, yaw)


# ---- arch: Map Hybrid R5 -----------------------------------------------------------------------------------------
def arch(cx, cz, w):
    """A natural arch thirteen blocks across between two rock buttresses, three wide, grass on its deck; the
    observer stands at the crown and reads the signs on a stone post at its north edge."""
    crown, span = FLOOR - 1, 7

    def rock(x, y, z, k):
        if k == 0:
            return (B.GRASS, 0)
        if k < 3:
            return (B.DIRT, 1)
        return (B.STONE, 5) if (y + x // 3) % 4 == 0 else (B.STONE, 0)
    for side in (-1, 1):                        # the buttresses
        bx = cx + side * (span + 2)
        forms.tower(w, bx, cz, crown - 24, crown - 5, 3.6, lambda y, b: (B.STONE, 5 if y % 4 == 0 else 0),
                    rng(BOARD, f"buttress{side}"), taper=(0.35, 1.1), ledge_every=6, crown=(B.GRASS, 0), crown_r=0.95,
                    vines=0, through=(0,))
    cells = [(x, z) for x in range(cx - span - 3, cx + span + 4) for z in range(cz - 1, cz + 2)]
    t = {(x, z): min(1.0, abs(x - cx) / (span + 3)) for x, z in cells}
    forms.arch(w, cells, t, deck=(crown, crown - 4, 2.2), thick=(2, 7, 1.6), rock=rock, clear=3)
    for x in (cx, cx + 1):                      # the sign post off the deck's north edge
        w.set(x, crown, cz - 2, B.STONE, 0)
        w.set(x, crown + 1, cz - 2, B.COBBLE_WALL, 1)
    yaw = signs(w, cx, crown + 2, cz - 1, "s", "Map Hybrid R5", "CTW/DTM", ["the dtm-plot study"],
                back=(B.STONE, 6))
    STANDS["arch"] = (cx + 0.5, crown + 1, cz + 1.5, yaw)


# ---- model: Brittlebush III ----------------------------------------------------------------------------------------------
def model(cx, cz, w):
    """Brittlebush III at a sixth of its size on a table: each six-by-six of the board one column, as high as the
    board's middle top there over its low ground, in a sixth of the height, topped with the commonest top block
    in the six-by-six. Where the board is void the table shows through. A walk two wide runs round it, and the
    signs stand on its south rim."""
    sys.path.insert(0, os.path.join(REPO, "tools"))
    import anvil
    board = anvil.World(os.path.join(REPO, "maps", "ctw", "brittlebush_iii", "region"))
    cols = board.columns()
    bx0, _, bz0, bx1, _, bz1 = board.bounds()
    cell, squash = 6, 6
    tops = {}
    for (x, z), runs in cols.items():
        y, i, d = runs[-1]
        if i in (B.LEAVES, B.LEAVES2, B.TALLGRASS, B.DOUBLE_PLANT, B.FLOWER, B.DANDELION, B.SNOW_LAYER):
            solid = [r for r in runs if r[1] not in (B.LEAVES, B.LEAVES2, B.TALLGRASS, B.DOUBLE_PLANT, B.FLOWER,
                                                      B.DANDELION, B.SNOW_LAYER)]
            if not solid:
                continue
            leafy = i in (B.LEAVES, B.LEAVES2)
            y, i, d = (y, B.LEAVES, 4) if leafy else solid[-1]
        tops[(x, z)] = (y, i, d)
    low = sorted(y for y, _, _ in tops.values())[len(tops) // 10]
    mx0, mz0 = (bx0 // cell), (bz0 // cell)
    sx, sz = bx1 // cell - mx0 + 1, bz1 // cell - mz0 + 1
    table = FLOOR - 3
    tx0, tz0 = cx - sx // 2, cz - sz // 2
    walk = [(x, z) for x in range(tx0 - 3, tx0 + sx + 3) for z in range(tz0 - 3, tz0 + sz + 3)]
    for x, z in walk:
        inner = tx0 <= x < tx0 + sx and tz0 <= z < tz0 + sz
        rim = not (tx0 - 2 <= x < tx0 + sx + 2 and tz0 - 2 <= z < tz0 + sz + 2)
        w.set(x, table, z, *((B.QUARTZ, 0) if inner else (B.STONE, 0)))
        if rim:
            w.set(x, table + 1, z, B.DSLAB, 8)
            w.set(x, table + 2, z, B.SLAB, 0)
        elif not inner:
            w.set(x, table + 1, z, B.QUARTZ, 1)
    for mx in range(sx):
        for mz in range(sz):
            group = [tops[(x, z)] for x in range((mx0 + mx) * cell, (mx0 + mx + 1) * cell)
                     for z in range((mz0 + mz) * cell, (mz0 + mz + 1) * cell) if (x, z) in tops]
            if len(group) < cell * cell // 3:
                continue
            high = sorted(y for y, _, _ in group)[len(group) // 2]
            block = max({(i, d) for _, i, d in group}, key=lambda k: sum(1 for _, i, d in group if (i, d) == k))
            h = max(1, 1 + round((high - low) / squash))
            x, z = tx0 + mx, tz0 + mz
            for y in range(table + 1, table + h):
                w.set(x, y, z, B.STONE, 0)
            w.set(x, table + h, z, *block)
    root(w, walk, table - 1, lambda k: (B.STONE, 0) if k % 4 else (B.STONE, 6), cone=0.9, seed=5)
    for x, z in walk:
        w.set(x, table - 1, z, B.STONE, 0)
    rim_z = tz0 + sz + 2                        # the south rim: a board of two stone blocks, the signs on its face
    for x in (cx, cx + 1):
        w.set(x, table + 2, rim_z, B.STONE, 0)
        w.set(x, table + 3, rim_z, B.STONE, 6)
    yaw = signs(w, cx, table + 3, rim_z - 1, "n", "Brittlebush III", "CTW", ["rockymine", "Claude (pgmvox)"])
    STANDS["model"] = (cx + 1.0, table + 2, rim_z - 2.5, yaw)


# ---- tree deck: Overgrowth ---------------------------------------------------------------------------------------
def tree_deck(cx, cz, w):
    """A jungle tree on a small floating island of the board's podzol and mossy rock, and a deck of jungle planks
    round its bare trunk under the crown, edged in mossy cobble with a rail of fence; the signs hang on the trunk."""
    deck = FLOOR - 1
    ground = deck - 4
    cells = disc(cx + 0.5, cz + 0.5, 6.5)
    speckle = rng(BOARD, "podzol")
    for x, z in cells:
        w.set(x, ground - 2, z, B.DIRT, 0)
        w.set(x, ground - 1, z, B.DIRT, 0)
        w.set(x, ground, z, *((B.GRASS, 0) if speckle.random() < 0.3 else (B.DIRT, 2)))
    root(w, cells, ground - 3, lambda k: (B.DIRT, 0) if k < 2 else ((B.MOSSY, 0) if k % 3 == 0 else (B.STONE, 0)),
         cone=1.5, seed=6)
    jungle = trees.kinds(trees.library())["jungle"][0]
    trees.plant(w, cx, cz, jungle)
    trunk = [(x, z) for x in range(cx - 4, cx + 5) for z in range(cz - 4, cz + 5)
             if w.id(x, deck, z) in (B.LOG, B.LOG2)]
    tcx = sum(x for x, _ in trunk) / max(1, len(trunk)) + 0.5
    tcz = sum(z for _, z in trunk) / max(1, len(trunk)) + 0.5
    for x, z in disc(tcx, tcz, 4.6):
        if (x, z) in trunk:
            continue
        edge = (x + 0.5 - tcx) ** 2 + (z + 0.5 - tcz) ** 2 > 3.6 ** 2
        w.set(x, deck, z, *((B.MOSSY, 0) if edge else (B.PLANKS, 3)))
        for y in range(deck + 1, deck + 4):
            if w.id(x, y, z) in (B.LEAVES, B.LEAVES2, B.VINE):
                w.set(x, y, z, B.AIR, 0)
        if edge:
            w.set(x, deck + 1, z, B.JUNGLE_FENCE, 0)
    south = max(trunk, key=lambda c: (c[1], -c[0])) if trunk else (cx, cz)
    yaw = signs(w, south[0], deck + 2, south[1] + 1, "s", "Overgrowth", "TDM", ["Claude (freeform", "generator,",
                                                                                "on pgmvox)"], back=(B.LOG, 15))
    STANDS["tree deck"] = (south[0] + 1.0, deck + 1, south[1] + 3.5, yaw)


SPECIMENS = [("core sample", core_sample), ("lookout", lookout), ("name terrace", name_terrace), ("arch", arch),
             ("model", model), ("tree deck", tree_deck)]


def main(build):
    w = World(-30, -30, STEP * len(SPECIMENS) + 10, 60, sy=72)
    for k, (_name, make) in enumerate(SPECIMENS):
        make(k * STEP, 0, w)
    first = STANDS[SPECIMENS[0][0]]
    w.save(build, "Observer Showcase", (round(first[0]), first[1], round(first[2])))
    with open(os.path.join(build, "stands.txt"), "w") as handle:
        for name, (x, y, z, yaw) in STANDS.items():
            handle.write(f"{name:14} stands at ({x}, {y}, {z}) yaw {yaw}\n")
    print(f"saved: {int(np.count_nonzero(w.ids))} blocks")
    for name, (x, y, z, yaw) in STANDS.items():
        print(f"  {name:14} ({x}, {y}, {z}) yaw {yaw}")


if __name__ == "__main__":
    main(sys.argv[1])
