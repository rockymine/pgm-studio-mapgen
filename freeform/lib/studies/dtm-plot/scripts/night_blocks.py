"""Block renders of a placeholder volume: every exposed face of every block, drawn back to front under an
orthographic camera, so a board reads as blocks in the picture as it would in game.

    from night_blocks import render
    render(V.a, path, box=(x0, x1, z0, z1), yaw=35, pitch=35, scale=6, title="...")

The volume is the night's `arceon.Volume` array, [x, y, z] of placeholder materials. A face is drawn where the
block beside it, in the face's direction, is air (or water, for a solid block under water). Water is drawn by its
top face only, a little transparent. Faces are shaded by their direction, and terrain is tinted by its height, so
a slope reads as a slope with one material. `marks` draws lines and points over the picture in world
coordinates (knots, frames).
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

import night_common as C

A = C.A
BASE = {A.TERRAIN: (150, 150, 145), A.PATH: (214, 132, 112), A.WATER: (60, 110, 220), A.MONUMENT: (25, 20, 35),
        A.SPAWN: (200, 70, 200), A.MARK: (40, 70, 200), A.STONE: (120, 120, 120), A.TREE: (60, 130, 50)}
SHADE = {"top": 1.0, "+x": 0.62, "-x": 0.78, "+z": 0.70, "-z": 0.86}


def camera(yaw, pitch):
    """Right and up vectors and the view direction for a camera turned `yaw` degrees about y from looking along
    +x, and tilted `pitch` degrees down."""
    ya, pa = math.radians(yaw), math.radians(pitch)
    d = np.array([math.cos(pa) * math.cos(ya), -math.sin(pa), math.cos(pa) * math.sin(ya)])
    right = np.array([-math.sin(ya), 0.0, math.cos(ya)])
    up = np.cross(right, d)
    return right, up / np.linalg.norm(up), d


FACES = {  # name: (normal, the four corners of a unit block's face)
    "top": ((0, 1, 0), [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)]),
    "+x": ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
    "-x": ((-1, 0, 0), [(0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)]),
    "+z": ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
    "-z": ((0, 0, -1), [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)]),
}


def render(a, path, box=None, x0=0, z0=0, yaw=35, pitch=35, scale=6, title="", marks=(), ylo=None, hmax=None,
           outline=None, size_limit=2400):
    """a: [x, y, z] materials with world origin (x0, z0); box = (x0, x1, z0, x1) in world coordinates crops it."""
    if box:
        bx0, bx1, bz0, bz1 = box
        a = a[bx0 - x0:bx1 - x0 + 1, :, bz0 - z0:bz1 - z0 + 1]
        x0, z0 = bx0, bz0
    nx, ny, nz = a.shape
    if ylo is None:                                # show the ground a few blocks under the lowest top, not the cut walls
        sol = A.SOLID[a] | (a == A.WATER)
        has = sol.any(axis=1)
        top = np.where(has, a.shape[1] - 1 - np.argmax(sol[:, ::-1, :], axis=1), 0)
        ylo = max(0, int(top[has].min()) - 3) if has.any() else 0
    right, up, d = camera(yaw, pitch)
    solid = A.SOLID[a]
    water = a == A.WATER
    air = (a == A.AIR)
    see_through = air | water
    faces = []                                     # (depth, polygon pts 3d (4,3), colour)
    tops = solid.any(axis=1)
    hi = np.where(tops, ny - 1 - np.argmax(solid[:, ::-1, :], axis=1), 0)
    hmax = hmax or max(int(hi.max()), 1)
    for name, (n, corners) in FACES.items():
        if np.dot(n, -d) <= 1e-6:
            continue                               # faces turned away from the camera
        n = np.array(n)
        nb = np.ones_like(solid)                   # the neighbour in the face's direction is open
        sl_src = [slice(None)] * 3
        sl_dst = [slice(None)] * 3
        axis = int(np.argmax(np.abs(n)))
        if n[axis] > 0:
            sl_src[axis] = slice(1, None); sl_dst[axis] = slice(None, -1)
        else:
            sl_src[axis] = slice(None, -1); sl_dst[axis] = slice(1, None)
        nb[tuple(sl_dst)] = see_through[tuple(sl_src)]
        vis = solid & nb
        vis[:, :ylo, :] = False
        ii, yy, kk = np.nonzero(vis)
        for i, y, k in zip(ii, yy, kk):
            m = int(a[i, y, k])
            c = np.array(BASE.get(m, (255, 0, 255)), float) * SHADE[name]
            if m == A.TERRAIN:
                c = c * (0.78 + 0.42 * min(y / hmax, 1.0))
            faces.append((i, y, k, name, c))
    # water: top faces only
    wtop = water.copy()
    wtop[:, :-1, :] &= a[:, 1:, :] == A.AIR
    ii, yy, kk = np.nonzero(wtop)
    for i, y, k in zip(ii, yy, kk):
        faces.append((i, y, k, "water", np.array(BASE[A.WATER], float)))
    if not faces:
        return
    P = np.array([(f[0], f[1], f[2]) for f in faces], float)
    centre = P + 0.5
    depth = centre @ d
    order = np.argsort(-depth)                     # farthest first
    # screen extent
    corners_all = np.array([[i, y, k] for i in (0, nx) for y in (ylo, hmax + 2) for k in (0, nz)], float)
    sx, sy = corners_all @ right, corners_all @ up
    s = scale
    W = int((sx.max() - sx.min()) * s) + 20
    H = int((sy.max() - sy.min()) * s) + 60
    if W > size_limit:
        s = s * size_limit / W
        W = int((sx.max() - sx.min()) * s) + 20
        H = int((sy.max() - sy.min()) * s) + 60
    ox, oy = -sx.min() * s + 10, sy.max() * s + 50
    img = Image.new("RGB", (W, H), (236, 238, 242))
    dr = ImageDraw.Draw(img, "RGBA")

    def proj(p):
        p = np.asarray(p, float)
        return (float(p @ right * s + ox), float(-(p @ up) * s + oy))
    line_w = 1 if (outline if outline is not None else s >= 7) else 0
    for j in order:
        i, y, k, name, c = faces[j]
        if name == "water":
            pts = [proj((i + a_, y + 0.88, k + b_)) for a_, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]
            dr.polygon(pts, fill=(int(c[0]), int(c[1]), int(c[2]), 200))
            continue
        _n, cs = FACES[name]
        pts = [proj((i + cx, y + cy, k + cz)) for cx, cy, cz in cs]
        col = tuple(int(v) for v in np.clip(c, 0, 255))
        if line_w:
            dr.polygon(pts, fill=col, outline=tuple(int(v * 0.8) for v in col))
        else:
            dr.polygon(pts, fill=col)
    for mk in marks:
        kind = mk.get("kind", "line")
        pts = [proj((x - x0, y + 1.05, z - z0)) for x, y, z in mk["pts"]]
        col = mk.get("color", (255, 210, 0))
        if kind == "line" and len(pts) > 1:
            dr.line(pts, fill=col, width=mk.get("width", 2))
        if kind in ("points", "line") and mk.get("dots", kind == "points"):
            r = mk.get("r", 3)
            ol = mk.get("outline", (0, 0, 0))
            for X, Y in pts:
                dr.ellipse([X - r, Y - r, X + r, Y + r], fill=col, outline=ol)
    dr.rectangle([0, 0, W, 40], fill=(20, 20, 25, 255))
    dr.text((8, 4), title, fill=(255, 255, 255))
    dr.text((8, 20), f"block render: x {x0}..{x0 + nx - 1}, z {z0}..{z0 + nz - 1}; camera yaw {yaw}, pitch {pitch}; "
                     "grey terrain (lighter is higher), pink path, blue water, black monument", fill=(200, 200, 200))
    img.save(path)
    return img


# ---------------------------------------------------------------- the repository's renderer

# the placeholders as real blocks, so pgmvox's renderer draws them in the studio's colours: stone ground, a granite
# road as on the author's slab, water, obsidian monuments, lapis for a sprayed path
AS_BLOCK = {A.TERRAIN: (1, 0), A.PATH: (1, 1), A.WATER: (9, 0), A.MONUMENT: (49, 0), A.SPAWN: (35, 2),
            A.MARK: (22, 0), A.STONE: (4, 0), A.TREE: (18, 1)}


def studio_iso(a, path, x0=0, z0=0, box=None, corner="se", scale=3, ymin=None, title=""):
    """pgmvox.read.render.iso over a placeholder volume; box = (x0, x1, z0, z1) in world coordinates; ymin defaults
    to a few blocks under the lowest top, so the cut walls of a crop do not fill the picture."""
    from pgmvox.read import render as RR
    ids = np.zeros(a.shape, np.uint8)
    dat = np.zeros(a.shape, np.uint8)
    for m, (i, d) in AS_BLOCK.items():
        sel = a == m
        ids[sel] = i
        dat[sel] = d
    rbox = None
    if box:
        rbox = (box[0], box[2], box[1], box[3])
        sub = a[box[0] - x0:box[1] - x0 + 1, :, box[2] - z0:box[3] - z0 + 1]
    else:
        sub = a
    if ymin is None:
        sol = A.SOLID[sub] | (sub == A.WATER)
        has = sol.any(axis=1)
        top = np.where(has, sub.shape[1] - 1 - np.argmax(sol[:, ::-1, :], axis=1), 0)
        ymin = max(0, int(top[has].min()) - 3) if has.any() else 0
    RR.iso(ids, dat, x0, z0, path, scale=scale, corner=corner, box=rbox, ymin=ymin)
    RR.trim(path)
    if title:
        from PIL import Image, ImageDraw
        im = Image.open(path)
        out = Image.new("RGB", (im.width, im.height + 22), (20, 20, 25))
        out.paste(im, (0, 22))
        ImageDraw.Draw(out).text((6, 5), title, fill=(255, 255, 255))
        out.save(path)
