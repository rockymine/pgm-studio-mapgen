"""The board's symmetry: how the part drawn relates to the rest of the board, for every step that looks across a seam.

The geometry is pgmvox's own: `pgmvox.plan.raster.Symmetry` turns points (`point`, `images`) and fields (`image`,
`complete`), `pgmvox.core.orient` holds the operations, `pgmvox.play.rules.areas_across` gives the build zone over a
gap. This module only says which part of the board the file draws and where its seams run.

A board is drawn in its own frame, the seam along z = -0.5 (between blocks -1 and 0) and the land at z >= 0:

    half        a half turn round (-0.5, -0.5); the box's x runs symmetric round -0.5
    mirror_z    the half drawn mirrored across z = -0.5; the box's x may run anywhere
    mirror_x    built as mirror_z, then laid on its side in the world by `world`: the seam runs along x = -0.5
    cw          a quarter turn: the file draws the quadrant x >= 0, z >= 0 of a square board, seams along both axes

`gap` keeps the land `gap` blocks clear of every seam: the halves face each other across 2 * gap blocks of void.
"""
from __future__ import annotations

import numpy as np

from pgmvox.core.orient import turn_xz
from pgmvox.plan.raster import Symmetry

LOCAL = {"half": "half", "mirror_z": "mirror_z", "mirror_x": "mirror_z", "cw": "cw"}


class Sym:
    """A board's symmetry as the steps read it. `name` is the board's word, `op` the operation in the drawn frame."""

    def __init__(self, name, box, gap=0):
        assert name in LOCAL, f"symmetry {name!r} is not one of {sorted(LOCAL)}"
        self.name, self.op = name, LOCAL[name]
        self.S = Symmetry(self.op)
        self.order = self.S.order
        self.axis = self.S.axis
        self.gap = int(gap or 0)
        x0, x1 = box["x"]
        z0, z1 = box["z"]
        assert z0 == 0, "a symmetric board's box starts at z 0, the seam"
        if self.op == "half":
            assert x1 == -1 - x0, "the board's x must run symmetric round the centre"
        if self.op == "cw":
            assert x0 == 0 and x1 == z1, "a quarter-turn board draws the square quadrant x >= 0, z >= 0"
        xs, zs = [], []                                       # the whole board: the box and every image of it
        for x, z in ((x0, z0), (x0, z1), (x1, z0), (x1, z1)):
            for xi, zi in [(x, z)] + self.images_of(x, z):
                xs.append(int(xi))
                zs.append(int(zi))
        self.wx0, self.wx1, self.wz0, self.wz1 = min(xs), max(xs), min(zs), max(zs)
        self.box = (x0, x1, z0, z1)

    # --- points ------------------------------------------------------------------------------------------
    def point(self, x, z):
        """The image of a point under the operation, as `Symmetry.point` gives it."""
        return self.S.point(x, z)

    def images_of(self, x, z):
        """Every image of a block other than itself: one on a two-team board, three under a quarter turn."""
        out, p = [], (x, z)
        for _ in range(self.order - 1):
            p = turn_xz(p[0], p[1], self.op, self.axis)
            out.append(p)
        return out

    def turn_points(self, x, z):
        """Every image of arrays of points (x, z) other than themselves, in the order `images_of` gives
        (`Symmetry.images`)."""
        return self.S.images(x, z)

    # --- the drawn part and its seams --------------------------------------------------------------------
    def drawn(self, x, z):
        """Whether a world point lies on the drawn side of every seam."""
        if self.op == "cw":
            return (np.asarray(x) >= 0) & (np.asarray(z) >= 0)
        return np.asarray(z) >= 0

    def near(self, x, z, d):
        """Whether a world point on the drawn side lies within d of a seam."""
        if self.op == "cw":
            return (np.asarray(x) < d) | (np.asarray(z) < d)
        return np.asarray(z) < d

    # --- fields on the whole board -----------------------------------------------------------------------
    def shape(self):
        return self.wx1 - self.wx0 + 1, self.wz1 - self.wz0 + 1

    def image(self, a):
        """A field over the whole grid, (x, z) or a block volume (x, y, z), turned once (`Symmetry.image`)."""
        a = np.asarray(a)
        if a.ndim == 2:
            return self.S.image(a)
        return self.S.image(a.transpose(0, 2, 1)).transpose(0, 2, 1)

    def embed(self, a, x0, z0, fill=0):
        """A field over the drawn box (origin x0, z0) placed in an empty whole grid; returns it and the drawn mask."""
        nx, nz = self.shape()
        shape = (nx, nz) if a.ndim == 2 else (nx, a.shape[1], nz)
        out = np.full(shape, fill, a.dtype)
        i, k = x0 - self.wx0, z0 - self.wz0
        if a.ndim == 2:
            out[i:i + a.shape[0], k:k + a.shape[1]] = a
        else:
            out[i:i + a.shape[0], :, k:k + a.shape[2]] = a
        m = np.zeros((nx, nz), bool)
        m[i:i + a.shape[0], k:k + a.shape[-1]] = True
        return out, m

    def whole(self, a, x0, z0, fill=0):
        """The whole board's field from the drawn part's (2D (x, z) or 3D (x, y, z)): every column not drawn takes
        its value from the image that lands on it (`Symmetry.complete`)."""
        full, have = self.embed(a, x0, z0, fill)
        if full.ndim == 2:
            return self.S.complete(full, have)
        return np.ascontiguousarray(self.S.complete(full.transpose(0, 2, 1), have).transpose(0, 2, 1))

    def drawn_slice(self, full, x0, z0, nx, nz):
        """The drawn box's part of a whole-grid field."""
        i, k = x0 - self.wx0, z0 - self.wz0
        if full.ndim == 2:
            return full[i:i + nx, k:k + nz]
        return full[i:i + nx, :, k:k + nz]

    def seam_pairs(self, gap=None):
        """The columns that face each other across each seam (or across the gap's void), as whole-grid indices
        (ia, ka, ib, kb): the land's first row on the drawn side of a seam line and the row on the other side."""
        g = self.gap if gap is None else gap
        nx, nz = self.shape()
        xs = np.arange(nx)
        out = [(xs, np.full(nx, g - self.wz0), xs, np.full(nx, -1 - g - self.wz0))]
        if self.op == "cw":
            zs = np.arange(nz)
            out.append((np.full(nz, g - self.wx0), zs, np.full(nz, -1 - g - self.wx0), zs))
        return [np.concatenate(p) for p in zip(*out)]

    def gap_rects(self, land):
        """The build zone over the gap (`play.rules.areas_across`): for every run of facing land edges, the
        rectangle of void between them, (x0, z0, x1, z1) inclusive in the world's frame. `land` is the whole
        board's land mask."""
        from pgmvox.play.rules import areas_across
        g = self.gap
        if g <= 0:
            return []
        rects = areas_across(land, self.wx0, self.wz0, g, -1 - g, "x")
        if self.op == "cw":
            rects += areas_across(land, self.wx0, self.wz0, g, -1 - g, "z")
        return [self.world_rect(r) for r in rects]

    # --- the world's frame -------------------------------------------------------------------------------
    def world(self, a, x0, z0):
        """A whole-board array (x, y, z) at origin (x0, z0) in the world's frame: as it is, or, for mirror_x, the
        board turned a quarter (`orient`'s cw, (x, z) -> (-1 - z, x)) so its seam runs along x = -0.5."""
        if self.name != "mirror_x":
            return a, x0, z0
        nz = a.shape[2]
        nx0, nz0 = turn_xz(x0, z0 + nz - 1, "cw")
        return np.ascontiguousarray(a.transpose(2, 1, 0)[::-1]), nx0, nz0

    def world_rect(self, r):
        if self.name != "mirror_x":
            return r
        (ax, az), (bx, bz) = turn_xz(r[0], r[1], "cw"), turn_xz(r[2], r[3], "cw")
        return (min(ax, bx), min(az, bz), max(ax, bx), max(az, bz))


def of(bd):
    """The board's symmetry, or None for a board that is all drawn."""
    name = bd.get("symmetry")
    if not name:
        return None
    return Sym(name, bd["box"], bd.get("gap", 0))
