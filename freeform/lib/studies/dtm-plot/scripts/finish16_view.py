"""The isometric picture of design 16 finished, with the biome's tint and the plants drawn small.

pgmvox's `read.render.iso` draws every block in one fixed colour and every plant as a whole cube. Two things a
finish is judged on are lost that way: the biome field, which in the game tints grass, ferns and oak leaves per
column, and ground cover, which reads as a field of green cubes. `iso` here is that renderer with two additions
and nothing else changed: `tint`, an (x, z, 3) multiplier applied to the tinted blocks of each column, and plants
drawn as a small square on their block's floor instead of a cube.

**The tint is an approximation.** The game takes the biome's grass colour and lays it over a grey texture; here
the block's flat colour, which is the Forest biome's grass (#79C05A), is scaled channel by channel by the ratio of
the column's biome colour to that. The ratios are right, the textures are not, and the game blends a column with
its neighbours, which this does not.

**Acacia log is drawn as its bark.** The corpus's spruces are acacia log under birch leaves (corpus/README.md), and
the colour table gives acacia log its orange cut face; on a trunk the bark is what shows, so it is drawn grey.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from pgmvox.core import blocks as K
from pgmvox.read.render import SEE_PAST

PLANT_IDS = (31, 32, 37, 38, 175)              # tall grass and fern, dead bush, flowers, double plants
TINTED = {2: None, 31: None, 175: (2, 3, 10, 11), 18: (0, 3, 4, 7, 8, 11, 12, 15), 161: None}
FOREST_GRASS = np.array((0x79, 0xC0, 0x5A), float)


def biome_tint(biome, colours):
    """(x, z, 3) multipliers: each column's biome grass colour over the Forest grass the colour table uses."""
    out = np.ones(biome.shape + (3,), np.float32)
    for b, hexcol in colours.items():
        rgb = np.array(((hexcol >> 16) & 255, (hexcol >> 8) & 255, hexcol & 255), float)
        out[biome == b] = rgb / FOREST_GRASS
    return out


def _orient(a, corner, axes3=True):
    """The same turn pgmvox's iso makes, so the camera always looks from +x +z."""
    if corner == "sw":
        a = a[::-1]
        a = np.swapaxes(a, 0, 2) if axes3 else np.swapaxes(a, 0, 1)
    elif corner == "nw":
        a = a[::-1, :, ::-1] if axes3 else a[::-1, ::-1]
    elif corner == "ne":
        a = a[:, :, ::-1] if axes3 else a[:, ::-1]
        a = np.swapaxes(a, 0, 2) if axes3 else np.swapaxes(a, 0, 1)
    return a


def iso(ids, dat, x0, z0, out, scale=2, corner="se", box=None, ymin=0, tint=None, plants=True):
    """pgmvox's iso with a per-column tint and small plants; `plants=False` leaves the ground cover out."""
    if box:
        bx0, bz0, bx1, bz1 = box
        sl = (slice(bx0 - x0, bx1 - x0 + 1), slice(None), slice(bz0 - z0, bz1 - z0 + 1))
        ids, dat = ids[sl], dat[sl]
        if tint is not None:
            tint = tint[sl[0], sl[2]]
    ids = ids.copy()
    if ymin:
        ids[:, :ymin, :] = 0
    if not plants:
        ids[np.isin(ids, PLANT_IDS)] = 0
    ids, dat = _orient(ids, corner), _orient(dat, corner)
    if tint is not None:
        tint = np.ascontiguousarray(_orient(tint[:, None, :, :], corner)[:, 0])
    nx, ny, nz = ids.shape
    table = K.COLOURS.astype(np.float32).copy()
    table[162, 0] = table[162, 4] = table[162, 8] = (104, 98, 88)         # acacia log: its grey bark
    trans = np.zeros(256, bool)
    trans[sorted(SEE_PAST)] = True
    solid = ~trans[ids]
    present = (ids > 0) & (ids != 36)
    up = np.ones_like(solid); up[:, :-1, :] = ~solid[:, 1:, :]
    ex = np.ones_like(solid); ex[:-1, :, :] = ~solid[1:, :, :]
    ez = np.ones_like(solid); ez[:, :, :-1] = ~solid[:, :, 1:]
    vis = present & (up | ex | ez)
    X, Y, Z = np.nonzero(vis)
    I, D = ids[X, Y, Z], dat[X, Y, Z]
    col = table[I, D & 15]
    if tint is not None:
        tinted = np.zeros(len(I), bool)
        for bid, datas in TINTED.items():
            tinted |= (I == bid) & (np.isin(D, datas) if datas else True)
        col[tinted] *= tint[X[tinted], Z[tinted]]
    hsh = ((X * 73856093) ^ (Y * 19349663) ^ (Z * 83492791)) & 1023
    col = col * (0.93 + 0.14 * (hsh / 1023.0))[:, None]
    plant = np.isin(I, PLANT_IDS)
    s = scale
    u = (X - Z) * s + (nz - 1) * s
    v = (X + Z) * s // 2 - Y * s + ny * s
    depth = X + Y + Z
    W = (nx + nz) * s + 2 * s
    Hh = ((nx + nz) * s) // 2 + ny * s + 3 * s
    img = np.zeros((Hh, W, 3), np.float32)
    img[:] = (205, 220, 235)
    light = 0.82 + 0.18 * (Y / max(1, ny))
    keys, deps, cols = [], [], []
    half = max(1, s // 2)
    for dy in range(2 * s):
        for dx in range(2 * s):
            shade = 1.0 if dy < s else (0.78 if dx < s else 0.62)
            if s >= 4 and (dx in (0, 2 * s - 1) or dy in (0, 2 * s - 1) or dy == s):
                shade *= 0.82
            # a plant is a small square sitting where its block's floor is: the lower middle of the sprite
            small = (s // 2 <= dx < s // 2 + s) and (s <= dy < s + half)
            pick = ~plant | small
            py, pxx = v + dy, u + dx
            ok = pick & (py >= 0) & (py < Hh) & (pxx >= 0) & (pxx < W)
            keys.append(py[ok] * W + pxx[ok])
            deps.append(depth[ok] * 4 + (0 if dy < s else 1))
            sh = np.where(plant[ok], 0.9, shade)
            cols.append(col[ok] * (sh * light[ok])[:, None])
    keys, deps, cols = np.concatenate(keys), np.concatenate(deps), np.concatenate(cols)
    order = np.argsort(deps, kind="stable")
    flat = img.reshape(-1, 3)
    flat[keys[order]] = cols[order]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out)
    return out
