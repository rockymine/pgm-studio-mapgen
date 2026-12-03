"""Terrain at block scale: heights read and painted by slope, rock beds, scenery mountains outside the play, the
undersides of floating ground, and a sea of cloud. The landforms that shape the heights are in `landform`.

    deg = slope_deg(H)                            # each column's slope, as the studio's SurfaceGradient reads it
    beds = beds(Strata(...), bed_offset(H.shape, dip=(0.04, 0), fold=3))
    lay(w, H, mask, top=by_angle([...]), bands=beds)   # columns up to H, painted by slope, rock in beds
    lay(..., paint=[Paint(...), ...], bottom=B)   # a top chosen by slope and place; nothing under each column's B
    fill_water(w, H, level, bed=[Paint(...)])     # a bed under every wet column and water up to its level
    H = mountain_ring(X, Z, clear=120, ...)       # a ring of separate massifs rising outside a clear radius
    underside(w, mask, top_y, root_depth(mask, flutes=4, spires=12))
    cloud_deck(w, y, mask, seed)                  # a deck of cloud with billows and breaks

The numbers that give a board its look stay in the board's plan; nothing here is a recipe.

A finished board's paint (`scenery.finish` drives it from a theme):

    band, raw, deg, counts = slope_bands(top, has, cuts=(30, 45))   # the slope smoothed, the stripes opened away
    paint_tops(ids, dat, top, has, kind, theme["sets"])  # each column's top from its part's set, soil under it
    cumulus(w, [(x, z, y, puff), ...])            # tools/sculpt's cumulus laid as blocks
"""
import os
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter

from pgmvox.geom import noise
from pgmvox.core.blocks import B
from pgmvox.geom.shapes import distance_in, edge_depth


def mountain_ring(X, Z, clear, rise=45.0, base=45.0, relief=45.0, crest=80.0, seed=21, cell=40, ridge_cell=20,
                  massif=0.3, edge=None, smooth=2.5, square=0.0):
    """Heights of a ring of mountains: nothing inside `clear` blocks of the centre, rising over `rise` blocks
    beyond it, broken into separate massifs (more of the ring is valley as `massif` falls), each with ridged
    crests. edge (half-width of the world box) lets the range fall back to nothing at the box's edge, so the world
    does not end in a cliff; square mixes the ring toward the box's own shape (0 round, 1 square)."""
    r = np.maximum(np.abs(X), np.abs(Z)) * square + np.hypot(X, Z) * (1 - square)
    ring = noise.smoothstep(clear, clear + rise, r)
    shape = X.shape
    big = noise.fbm(shape, cell + 6, 3, seed=seed)
    mass = np.clip((noise.fbm(shape, cell, 2, seed=seed + 3) + massif) * 1.3, 0, 1) ** 1.5
    ridge = noise.ridged(shape, ridge_cell, 4, seed=seed + 1)
    fine = noise.fbm(shape, 6, 2, seed=seed + 2)
    h = ring * (mass * (base + relief * (big + 0.5)) + mass ** 2 * crest * ridge ** 2)
    if edge is not None:
        h *= np.clip((edge - np.maximum(np.abs(X), np.abs(Z))) / 30.0, 0, 1)
    h = gaussian_filter(h, smooth) + 3 * fine * (h > 10)
    return h


SLOPE_WINDOW = 2                                  # the studio's SurfaceGradient.Window


def slope_deg(H, mask=None, window=SLOPE_WINDOW):
    """Each column's slope in whole degrees from level, 0 to 89, as the studio's SurfaceGradient reads it: Horn's
    3x3 gradient over the tops `window` cells either side, a neighbour off the board or outside `mask` read as
    level with the column itself, rounded half to even. The window is two because ground quantised to whole
    blocks is a staircase, and one cell reads each step (27 degrees on a riser, 0 on a tread) instead of the grade."""
    H = np.asarray(H).astype(np.int64)
    sx, sz = H.shape
    m = np.ones(H.shape, bool) if mask is None else np.asarray(mask, bool)
    step = max(1, int(window))

    def top(dx, dz):
        out = H.copy()
        a0, a1 = max(0, -dx * step), min(sx, sx - dx * step)
        b0, b1 = max(0, -dz * step), min(sz, sz - dz * step)
        if a0 < a1 and b0 < b1:
            src = H[a0 + dx * step:a1 + dx * step, b0 + dz * step:b1 + dz * step]
            ok = m[a0 + dx * step:a1 + dx * step, b0 + dz * step:b1 + dz * step]
            out[a0:a1, b0:b1] = np.where(ok, src, H[a0:a1, b0:b1])
        return out
    along_x = top(-1, -1) + 2 * top(-1, 0) + top(-1, 1) - top(1, -1) - 2 * top(1, 0) - top(1, 1)
    along_z = top(-1, -1) + 2 * top(0, -1) + top(1, -1) - top(-1, 1) - 2 * top(0, 1) - top(1, 1)
    rise = np.hypot(along_x, along_z) / (8.0 * step)
    deg = np.minimum(89, np.round(np.degrees(np.arctan(rise)))).astype(int)
    return np.where(m, deg, 0)


def _within(v, span):
    lo, hi = span
    return (lo is None or v > lo) and (hi is None or v <= hi)


@dataclass
class Paint:
    """One layer of a ground's top: the block it lays and where. It applies to a column whose slope lies in `slope`
    (lo, hi] degrees, which the mask `where` (over the world grid) holds, and where every (array, lo, hi) of
    `values` has lo < value <= hi; None leaves a side open. `lay` and `fill_water` take a list of layers, and the
    first that applies wins, so a board states its exceptions before its rules."""
    block: tuple
    slope: tuple = None
    where: object = None
    values: tuple = ()

    def applies(self, i, k, deg=None):
        if self.slope is not None and (deg is None or not _within(deg, self.slope)):
            return False
        if self.where is not None and not self.where[i, k]:
            return False
        return all(_within(a[i, k], (lo, hi)) for a, lo, hi in self.values)


def first_paint(paint, i, k, deg=None):
    """The block of the first layer that applies to column (i, k), or None."""
    for layer in paint:
        if layer.applies(i, k, deg):
            return layer.block
    return None


def by_angle(stops):
    """A paint rule from slope stops: [(max_degrees, (id, data)), ...] in rising order; the last answers
    everything steeper."""
    def paint(deg, h):
        for limit, blk in stops:
            if deg <= limit:
                return blk
        return stops[-1][1]
    return paint


class Strata:
    """A sequence of rock beds by height, drawn from weighted choices: each (block, weight, thickest), a bed `thickest`
    blocks at most, 1 for a bed that is only ever one block (the red in a mesa). A weight counts per draw, and no
    bed follows itself, which lifts the rarer beds a little (a weight of 0.04 among four came out 9 in 100). Two
    draws of one block would read as one bed. Below `start` the rock is `below`; past the drawn length the
    sequence repeats."""

    def __init__(self, choices, length=160, seed=0, start=0, below=(B.STONE, 0)):
        rng = np.random.default_rng(seed)
        w = np.array([c[1] for c in choices], float)
        self.seq = []
        while len(self.seq) < length:
            block, _, thickest = choices[int(rng.choice(len(choices), p=w / w.sum()))]
            if self.seq and self.seq[-1] == block:
                continue
            self.seq += [block] * int(rng.integers(1, max(1, thickest) + 1))
        self.start, self.below = start, below

    def __call__(self, y):
        if y < self.start:
            return self.below
        return self.seq[(y - self.start) % len(self.seq)]

    def thicknesses(self):
        """[(block, thickness)] bed by bed, for a legend or a test."""
        out = []
        for b in self.seq:
            if out and out[-1][0] == b:
                out[-1][1] += 1
            else:
                out.append([b, 1])
        return [tuple(o) for o in out]


def bed_offset(shape, dip=(0.0, 0.0), fold=0.0, cell=24, seed=0):
    """How far the beds are lifted at each column: a planar dip (blocks of lift per block east and south) and folds
    of `fold` blocks from noise, so the beds tilt and bend across a cliff instead of running dead level."""
    sx, sz = shape
    X, Z = np.meshgrid(np.arange(sx), np.arange(sz), indexing="ij")
    off = dip[0] * X + dip[1] * Z
    if fold:
        off = off + fold * noise.fbm(shape, cell, 3, seed=seed)
    return np.round(off).astype(int)


def beds(strata, offset=None, flecks=(), seed=0):
    """A column fill for lay(bands=...): the strata at each height, shifted by the column's offset, with flecks:
    [(in_bed, block, chance)], another block now and then inside one bed (cobble in stone, gravel in andesite)."""
    rng = np.random.default_rng(seed)

    def fill(i, k, ys):
        o = 0 if offset is None else int(offset[i, k])
        out = []
        for y in ys:
            b = strata(y - o)
            for bed, other, chance in flecks:
                if b == bed and rng.random() < chance:
                    b = other
                    break
            out.append(b)
        return out
    return fill


SOIL = ((25, 3), (38, 2), (55, 1))                  # (steeper than this, soil this deep): none past the last


def ledge_angle(H, deg, mask=None):
    """The slope a paint should read: a cell exactly level with three or more of its four neighbours reads as a
    ledge, at most 30 degrees, however steep the hill it sits on, so grass holds on it and the rock shows on the
    risers between ledges. Level means level: on an even slope of block steps every cell is within a block of its
    neighbours, and counting those turned whole hillsides into ledges. Cells past 60 degrees are left alone."""
    Hp = np.pad(np.asarray(H).astype(int), 1, mode="edge")
    c = Hp[1:-1, 1:-1]
    flat = sum((Hp[1 + di:Hp.shape[0] - 1 + di, 1 + dj:Hp.shape[1] - 1 + dj] == c).astype(int)
               for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    return np.where((flat >= 3) & (deg < 60), np.minimum(deg, 30), deg)


def soil_depth(deg, soil=SOIL):
    """How deep the soil lies on ground of each slope: `soil` is ((up to degrees, depth), ...) in rising order, and
    ground steeper than the last has none, so a cliff is rock to its face and shows no band of dirt."""
    out = np.zeros(np.shape(deg), int)
    for limit, depth in reversed(soil):
        out = np.where(deg < limit, depth, out)
    return out


def lay(w, H, mask=None, top=None, under=(B.DIRT, 0), rock=(B.STONE, 0), dirt_depth=None, snow_above=None,
        snow=(B.SNOW, 0), bands=None, from_y=1, soil=SOIL, ledges=True, paint=None, bottom=None):
    """Columns of ground up to H (world heights): rock, then soil of `under`, then the top block, which
    `top(deg, h)` chooses by slope (default grass); above snow_above the top is snow with a layer over it.
    bands(i, k, ys) may paint the rock instead.

    The soil's depth follows the slope (`soil`): three blocks on gentle ground, less on steeper, none on a cliff,
    so a cliff face is rock and a terrace's riser is not a band of dirt. With `ledges`, a cell level with its
    neighbours reads as gentle however steep its hill (ledge_angle). `dirt_depth` gives one depth everywhere
    instead.

    `paint` (a list of `Paint`) chooses the top by place as well as slope: the first layer that applies replaces
    what `top` chose. `bottom` (a world-grid array, or one height) is each column's underside: nothing is left
    below it. Returns the slope the paint read."""
    deg = slope_deg(H, mask)
    if ledges:
        deg = ledge_angle(H, deg, mask)
    depth = soil_depth(deg, soil) if dirt_depth is None else np.full(np.shape(H), dirt_depth, int)
    sx, sz = H.shape
    for i in range(sx):
        for k in range(sz):
            if mask is not None and not mask[i, k]:
                continue
            h = int(H[i, k])
            if h < from_y:
                continue
            dd = int(depth[i, k])
            ys = range(from_y, max(from_y, h - dd))
            if bands:
                for y, (bid, d) in zip(ys, bands(i, k, ys)):
                    w.ids[i, y, k], w.dat[i, y, k] = bid, d
            else:
                w.ids[i, from_y:max(from_y, h - dd), k] = rock[0]
                w.dat[i, from_y:max(from_y, h - dd), k] = rock[1]
            w.ids[i, max(from_y, h - dd):h, k] = under[0]
            w.dat[i, max(from_y, h - dd):h, k] = under[1]
            bid, d = top(deg[i, k], h) if top else ((B.GRASS, 0) if dd > 0 else rock)
            if paint:
                bid, d = first_paint(paint, i, k, deg[i, k]) or (bid, d)
            if snow_above is not None and h > snow_above:
                bid, d = snow
                if h + 1 < w.sy:
                    w.ids[i, h + 1, k], w.dat[i, h + 1, k] = B.SNOW_LAYER, 1
            w.ids[i, h, k], w.dat[i, h, k] = bid, d
            if bottom is not None:
                b = max(0, int(bottom if np.isscalar(bottom) else bottom[i, k]))
                w.ids[i, :b, k] = 0
                w.dat[i, :b, k] = 0
    return deg


def fill_water(w, H, level, bed, mask=None):
    """Water in every column whose `level` (a world-grid array of water surfaces, 0 or less where dry) is set: the
    column's top block becomes its bed, `bed` a block or a list of `Paint` (read without a slope), and water fills
    from the block above it up to the level. Returns how many columns are wet."""
    wet = np.asarray(level) > 0
    if mask is not None:
        wet &= mask
    for i, k in np.argwhere(wet):
        top = int(H[i, k])
        blk = first_paint(bed, i, k) if isinstance(bed, list) else bed
        if blk is not None:
            w.ids[i, top, k], w.dat[i, top, k] = blk
        w.ids[i, top + 1:int(level[i, k]) + 1, k] = B.WATER
        w.dat[i, top + 1:int(level[i, k]) + 1, k] = 0
    return int(wet.sum())

def island_bottom(top, land, sheer, taper=(4, 0.9), sheer_taper=(26, 1.2), rough=0.0, floor=0.0):
    """Where a floating island's rock ends under each column, for lay(bottom=): `top` (each column's ground) less a
    thickness that grows with the straight distance from the void, `taper` (blocks at the edge, blocks per block
    in), except beside the void that `sheer` marks (a mask, the rift's side), where it starts at `sheer_taper`'s
    first number and the underside drops sheer. `rough` (a field) is added to both thicknesses and `floor` (a
    height or a field) is as low as the rock goes."""
    void = ~np.asarray(land, bool)
    d_out = distance_in(~(void & ~sheer), "euclid")
    d_sheer = distance_in(~(void & sheer), "euclid")
    thick = np.minimum(taper[0] + taper[1] * d_out + rough, sheer_taper[0] + sheer_taper[1] * d_sheer + rough)
    return np.maximum(top - thick, floor).round().astype(int)


def slab(w, floor, land, bands, root, rng, plate=5, foundation=3, paint=None, rim=None, **lay_args):
    """Floating floors, each at its own height: for every height in `floor` (a world-grid array) over `land`, its
    columns laid from `plate` blocks under it (lay, rock in `bands`, `lay_args` passed on) and its root hung under
    that (underside, `root` the depths, `paint(k, x, z, h)` the blocks k under the plate of a floor at h); then a
    bedrock course `foundation` under every floor away from the rim, and on the rim, with `rim` (block, chance),
    that block now and then in the plate's faces. Draws from rng in that order."""
    for h in np.unique(floor[land]):
        m = land & (floor == h)
        lay(w, np.where(m, h, 0), mask=m, bands=bands, from_y=int(h) - plate, **lay_args)
        underside(w, m, int(h) - plate, depth=root, rng=rng, jitter=1,
                  paint=None if paint is None else (lambda k, x, z, h=int(h): paint(k, x, z, h)))
    ed = edge_depth(land)
    for i, k in np.argwhere(land):
        x, z, h = w.x0 + int(i), w.z0 + int(k), int(floor[i, k])
        if ed[i, k] > 0:
            w.set(x, h - foundation, z, B.BEDROCK)
        elif rim is not None:
            for y in range(h - plate, h - 1):
                if rng.random() < rim[1]:
                    w.set(x, y, z, *rim[0])


def waterfall(w, level, at, toward="east", lip_from=None, to=None, to_y=8):
    """Water falling off a board's edge: in every row of `level` (a grid of water surfaces, 0 where dry, its first
    column at world `at` (x, z)), the wet column furthest `toward` is the lip, and the water falls from its level
    down to `to_y` in each column past it up to `to` (a world coordinate along the way it falls), into air only,
    as flowing water (data 8). A lip short of `lip_from` does not fall. Returns the blocks of water laid."""
    sign = 1 if toward in ("east", "south") else -1
    along_x = toward in ("east", "west")
    grid = np.asarray(level) if along_x else np.asarray(level).T
    first, across0 = (at[0], at[1]) if along_x else (at[1], at[0])
    laid = 0
    for k in range(grid.shape[1]):
        wet = np.nonzero(grid[:, k] > 0)[0]
        if len(wet) == 0:
            continue
        i = wet.max() if sign > 0 else wet.min()
        lip = first + i
        if lip_from is not None and sign * (lip - lip_from) < 0:
            continue
        top = int(grid[i, k])
        for a in range(lip + sign, to + sign, sign):
            for y in range(to_y, top + 1):
                x, z = (a, across0 + k) if along_x else (across0 + k, a)
                if w.id(x, y, z) == 0:
                    w.set(x, y, z, B.WATER_FLOW, 8)
                    laid += 1
    return laid


def root_depth(mask, cone=3.2, power=0.85, rough=0.35, flutes=0.0, flute_cell=5, spires=0.0, spire_cell=18,
               cap=None, seed=0):
    """How far a floating island's underside hangs under each column: a cone deeper inland (cone * edge
    distance ** power), roughened by `rough`, with vertical flutes of `flutes` blocks and spires of up to `spires`
    blocks hanging from it, as the karst islands were cut. An array for underside(depth=...)."""
    d = np.maximum(edge_depth(mask), 0).astype(float) + 1
    shape = mask.shape
    n = noise.fbm(shape, 12, 3, seed=seed)
    out = cone * d ** power * (1 + rough * n)
    if flutes:
        out += flutes * np.abs(noise.fbm(shape, flute_cell, 2, seed=seed + 1))
    if spires:
        sp = noise.fbm(shape, spire_cell, 2, seed=seed + 2)
        out += spires * np.maximum(sp - 0.25, 0) / 0.75
    if cap is not None:
        out = np.minimum(out, cap)
    return np.where(mask, np.maximum(1, np.round(out)), 0).astype(int)


def underside(w, mask, top_y, depth=lambda d: 1 + int(1.6 * min(d, 7) ** 0.9), paint=None, rng=None, jitter=1):
    """Hang a tapering underside below a floating floor: under every column of mask (a (sx, sz) boolean over the
    world), from top_y - 1 down by depth blocks plus a little jitter, painted by paint(k, x, z) for the k-th block
    down (default stone). top_y is one height, or an array (each column's own: islands at several heights in one
    call). depth is a function of the column's edge depth, or an array (root_depth). The underside lies wholly
    inside the floor's outline, so a player falling past an edge never touches it."""
    ed = edge_depth(mask)
    rng = rng or np.random.default_rng(0)
    table = depth if isinstance(depth, np.ndarray) else None
    for i, k in np.argwhere(mask):
        n = (int(table[i, k]) if table is not None else depth(int(ed[i, k]))) + \
            (int(rng.integers(0, jitter + 1)) if jitter else 0)
        ty = int(top_y[i, k]) if isinstance(top_y, np.ndarray) else top_y
        for j in range(1, n + 1):
            y = ty - j
            if y < 0:
                break
            bid, d = paint(j, i + w.x0, k + w.z0) if paint else (B.STONE, 0)
            w.ids[i, y, k], w.dat[i, y, k] = bid, d


def cloud_deck(w, y, mask=None, seed=7, cell=14, puff=9, breaks=-0.25, materials=((B.WOOL, 0), (B.SNOW, 0))):
    """A deck of cloud at height y: billows rising out of it, breaks where the sky below shows. Fills only air,
    so it wraps round mountains' feet instead of cutting into them."""
    n = noise.fbm((w.sx, w.sz), cell, 4, seed=seed)
    m = noise.fbm((w.sx, w.sz), 5, 2, seed=seed + 1)
    for i in range(w.sx):
        for k in range(w.sz):
            if mask is not None and not mask[i, k]:
                continue
            v = n[i, k]
            if v < breaks:
                continue
            top = y + int(max(0.0, v) * puff + m[i, k] * 1.5)
            bot = y - 1 - int(max(0.0, v) * 3)
            mat = materials[0] if m[i, k] > -0.2 or len(materials) == 1 else materials[1]
            col = w.ids[i, bot:top + 1, k]
            air = col == 0
            col[air] = mat[0]
            w.dat[i, bot:top + 1, k][air] = mat[1]


def smooth_snow(w, smoothness=6, mask=None, on=None, added=0.4, overlay=False, max_depth=None, layer=(B.SNOW_LAYER, 0),
                full=(B.SNOW, 0), under=None, keep=(), jitter=0.0, jitter_cell=5, seed=0):
    """Smooth snow, after Arceon's //smoothsnow: the surface (the top of each column's highest solid block, as a
    height in blocks) averaged over a disc `smoothness` blocks across its radius, `added` blocks laid on it, and
    the difference to the real surface filled with snow in eighths: whole blocks of `full` up to the last whole
    block, then a `layer` one to eight eighths high. So snow drifts against the foot of a step and thins over its
    brow, and the slope it lies on is smoother than the ground under it.

    `mask` (a boolean world-grid array) and `on` (block ids the column's top must be) say where it falls; nothing
    falls in water, on a block in `keep` or where the top is not solid. A column whose smoothed surface lies under
    its own still takes one eighth, so no masked column is bare. `overlay` lays only the layer, never a whole block;
    `max_depth` caps the drift in blocks. `jitter` adds smooth noise of that many blocks (either way) to `added`,
    in patches about `jitter_cell` across, so a flat field's eighths do not run in ruled contours. `under` (id, data) replaces the top block it lies on (a grass under snow
    the game draws snowy by itself, so it is rarely needed). Returns the number of columns covered."""
    from scipy import ndimage
    from pgmvox.core.blocks import PASSABLE
    PLANTS = {B.SAPLING, B.TALLGRASS, B.DEADBUSH, B.DANDELION, B.FLOWER, B.DOUBLE_PLANT, B.BROWN_MUSHROOM,
              B.RED_MUSHROOM}
    ids = w.ids
    solid = ~np.isin(ids, list(PASSABLE | {B.LAVA, B.LAVA_FLOW}))
    has = solid.any(axis=1)
    top = np.where(has, w.sy - 1 - np.argmax(solid[:, ::-1, :], axis=1), -1)
    h = np.where(has, top + 1, 0).astype(float)
    r = max(int(round(smoothness)), 0)
    if r:
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        disc = (xx * xx + yy * yy <= r * r + r).astype(float)
        num = ndimage.convolve(np.where(has, h, 0.0), disc, mode="nearest")
        den = ndimage.convolve(has.astype(float), disc, mode="nearest")
        s = np.where(den > 0, num / np.maximum(den, 1e-9), h)
    else:
        s = h.copy()
    target = s + added
    if jitter:
        from pgmvox.geom import noise as N
        f = N.fbm(h.shape, jitter_cell, 2, seed=seed)
        target = target + jitter * f / max(np.abs(f).max(), 1e-9)
    covered = 0
    for i, k in np.argwhere(has):
        t = int(top[i, k])
        if mask is not None and not mask[i, k]:
            continue
        b = int(ids[i, t, k])
        if on is not None and b not in on or b in keep:
            continue
        if t + 1 >= w.sy or ids[i, t + 1, k] in (B.WATER, B.WATER_FLOW):
            continue
        depth = max(target[i, k] - (t + 1), 1 / 8)
        if overlay:
            depth = min(depth, 1.0)
        if max_depth is not None:
            depth = min(depth, max_depth)
        eighths = int(round(depth * 8))
        whole, part = divmod(max(eighths, 1), 8)
        if under is not None:
            ids[i, t, k], w.dat[i, t, k] = under
        y = t + 1
        for _ in range(whole):
            if y >= w.sy or (ids[i, y, k] != 0 and ids[i, y, k] not in PLANTS):
                break
            ids[i, y, k], w.dat[i, y, k] = full
            y += 1
        if part and y < w.sy and (ids[i, y, k] == 0 or ids[i, y, k] in PLANTS):
            ids[i, y, k], w.dat[i, y, k] = layer[0], part - 1
        covered += 1
    return covered


# ---- a finished board's paint: slope bands with the stripes taken out, block sets in cells -------------------
def cell_pattern(blocks, cell, shape, seed):
    """A `#cell[n][...]` pattern as WorldEdit lays it: one draw a cell of `cell` by `cell` columns from `blocks`
    [((id, data), share), ...]. Returns (ids, data) over `shape`."""
    rng = np.random.default_rng(seed)
    sx, sz = shape
    w = np.array([p for _b, p in blocks], float)
    pick = rng.choice(len(blocks), size=(sx // cell + 1, sz // cell + 1), p=w / w.sum())
    full = np.kron(pick, np.ones((cell, cell), int))[:sx, :sz]
    ids = np.array([b[0] for b, _p in blocks])[full]
    dat = np.array([b[1] for b, _p in blocks])[full]
    return ids, dat


def patch_count(mask):
    """How a band's mask reads: its pieces (4-connected) and its one-wide columns, a column whose neighbours either
    side along x, or along z, are both outside it."""
    from scipy import ndimage
    _lab, n = ndimage.label(mask)
    p = np.pad(mask, 1)
    c = p[1:-1, 1:-1]
    thin_x = c & ~p[:-2, 1:-1] & ~p[2:, 1:-1]
    thin_z = c & ~p[1:-1, :-2] & ~p[1:-1, 2:]
    return dict(pieces=int(n), one_wide=int((thin_x | thin_z).sum()), columns=int(mask.sum()))


def slope_bands(top, has, cuts=(30, 45), sigma=1.0, opening=3, min_patch=12, keep=None):
    """Each column's band by its slope, read smoothed and with the stripes taken out: the stripe fix.

    The slope is read as the studio reads it (`slope_deg`), then blurred by a gaussian of `sigma` (in whole degrees,
    as the integer slope blurs), because ground quantised to whole blocks reads 29 and 31 degrees by turns on one
    even hillside and a cut at 30 paints it in stripes.

    A middle band is then opened by an `opening` square, so nothing narrower survives, and its pieces under
    `min_patch` columns go back to the band below. Band 0 is under cuts[0], band n past cuts[-1]. `keep` marks
    columns no middle band may take (water, paths). Returns (band, raw degrees, smoothed degrees, each middle
    band's patch counts on the raw slope and as laid: [(before, after), ...])."""
    from scipy import ndimage
    raw = slope_deg(top)
    deg = gaussian_filter(raw, sigma) if sigma else raw
    keep = np.zeros(top.shape, bool) if keep is None else keep
    band = np.zeros(top.shape, int)
    counts = []
    for j in range(1, len(cuts)):
        lo, hi = cuts[j - 1], cuts[j]
        before = patch_count((raw >= lo) & (raw < hi) & has & ~keep)
        m = (deg >= lo) & (deg < hi) & has & ~keep
        if opening:
            m = ndimage.binary_opening(m, structure=np.ones((opening, opening)))
        lab, n = ndimage.label(m)
        size = ndimage.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.nonzero(size >= min_patch)[0])
        counts.append((before, patch_count(m)))
        band[m] = j
    band[deg >= cuts[-1]] = len(cuts)
    return band, raw, deg, counts


def paint_tops(ids, dat, top, has, kind, sets, seed=160, fill=(B.STONE, 0), ground=None):
    """Lay each column's top from its part's block set, with the part's soil under it.

    `kind` names each column's part (an object array: "grass", "road", ...); `sets` is a theme's {part: {cell,
    blocks, soil, inset}}, each drawn as a `cell_pattern` seeded `seed` plus its place in `sets`. A part with
    `soil` ((id, data), depth) lays that many blocks of it under the top, never at y 0.

    A set's `inset` is a patch inside the ground: a set of its own with a `noise` {cell, above, seed}, taking the
    columns where an fbm field rises over `above`. `ground` (3D) marks the fill, laid first as `fill`, an (id,
    data) or a callable y -> (id, data) such as a `Strata`. Returns {part: (ids, data)} as drawn, so the caller
    can paint the rocks from the same patterns."""
    if ground is not None:
        if callable(fill):
            for y in range(ids.shape[1]):
                g = ground[:, y, :]
                if g.any():
                    b, d = fill(y)
                    ids[:, y, :][g] = b
                    dat[:, y, :][g] = d
        else:
            ids[ground] = fill[0]
            if fill[1]:
                dat[ground] = fill[1]
    drawn = {}
    for j, (name, s) in enumerate(sets.items()):
        bi, bd = cell_pattern(s["blocks"], s["cell"], top.shape, seed + j)
        if s.get("inset"):
            ins = s["inset"]
            ii, idd = cell_pattern(ins["blocks"], ins["cell"], top.shape, seed + 50 + j)
            nz = ins["noise"]
            f = noise.fbm(top.shape, nz["cell"], 2, seed=nz.get("seed", seed + 60 + j))
            m = f > nz["above"]
            bi, bd = np.where(m, ii, bi), np.where(m, idd, bd)
        drawn[name] = (bi, bd)
    for i, k in zip(*np.nonzero(has)):
        y = top[i, k]
        kd = kind[i, k]
        s = sets.get(kd)
        if s is None:
            continue
        if s.get("soil"):
            (sb, sd), depth = s["soil"]
            lo = max(1, y - depth)
            ids[i, lo:y, k], dat[i, lo:y, k] = sb, sd
        ids[i, y, k], dat[i, y, k] = drawn[kd][0][i, k], drawn[kd][1][i, k]
    return drawn


def cumulus(w, spots, scale=0.75, block=(B.WOOL, 0)):
    """Cumulus clouds, `tools/sculpt/models.cumulus`'s four puffs, laid as blocks where the sky is air: `spots`
    [(x, z, y of the base, which puff), ...], each scaled by `scale`. Fills only air, as `cloud_deck` does; pass a
    world widened past the board's edges so a cloud over an edge is not cut. The sculpt tools are found beside
    freeform/, or at PGM_SCULPT. Returns the blocks laid."""
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    sculpt = os.environ.get("PGM_SCULPT") or os.path.normpath(os.path.join(here, "..", "..", "..", "..", "tools",
                                                                            "sculpt"))
    if sculpt not in sys.path:
        sys.path.insert(0, sculpt)
    import models
    n = 0
    for cx, cz, cy, seed in spots:
        cells = {(int(round(x * scale)), int(round(y * scale)), int(round(z * scale))) for x, y, z in models.cumulus(seed)}
        for x, y, z in cells:
            if w.id(cx + x, cy + y, cz + z) == B.AIR:
                w.set(cx + x, cy + y, cz + z, *block)
                n += 1
    return n
