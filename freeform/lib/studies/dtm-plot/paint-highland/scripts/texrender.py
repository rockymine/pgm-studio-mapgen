"""Textured pictures of the painted build, drawn with the 1.8.9 client's own block textures.

The studio checkout on this machine has no textured renderer (render_world.cs names EyeScene and
BlockTextureSet, which it lacks), and a palette's grain cannot be judged in flat colours, so this draws the
build paint.py saved in ../build/ with the game's sprites: a top-down at 16 px a block and an isometric view
from any corner. It knows only the blocks this palette uses; anything else is drawn in its studio colour.

    python texrender.py [plot ...]     # ../renders/<id>-top.png, <id>-iso-se.png, <id>-iso-nw.png, <id>-iso-sw.png
"""
import io
import os
import sys
import zipfile

import numpy as np
from PIL import Image, ImageEnhance

from pgmvox.core.world import World

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.normpath(os.path.join(HERE, "..", "build"))
OUT = os.path.normpath(os.path.join(HERE, "..", "renders"))
JAR = os.environ.get("MINECRAFT_JAR", os.path.join(os.environ.get("APPDATA", ""), ".minecraft", "versions", "1.8.9", "1.8.9.jar"))
PITCH = 80
GRASS_TINT = (0x8A, 0xB6, 0x89)        # Extreme Hills

# (id, data) -> (top texture, side texture); data None matches any
TEX = {
    (1, 0): ("stone", "stone"), (1, 5): ("stone_andesite", "stone_andesite"),
    (1, 6): ("stone_andesite_smooth", "stone_andesite_smooth"), (13, None): ("gravel", "gravel"),
    (4, None): ("cobblestone", "cobblestone"), (7, None): ("bedrock", "bedrock"), (3, 0): ("dirt", "dirt"),
    (3, 1): ("coarse_dirt", "coarse_dirt"), (3, 2): ("dirt_podzol_top", "dirt_podzol_side"),
    (2, None): ("grass_top", "grass_side"), (98, 0): ("stonebrick", "stonebrick"), (43, 5): ("stonebrick", "stonebrick"),
    (98, 1): ("stonebrick_mossy", "stonebrick_mossy"), (98, 2): ("stonebrick_cracked", "stonebrick_cracked"),
    (98, 3): ("stonebrick_carved", "stonebrick_carved"), (5, 1): ("planks_spruce", "planks_spruce"),
    (134, None): ("planks_spruce", "planks_spruce"), (49, None): ("obsidian", "obsidian"),
    (133, None): ("emerald_block", "emerald_block"), (121, None): ("end_stone", "end_stone"),
    (80, None): ("snow", "snow"), (63, None): ("planks_oak", "planks_oak"),
}
PLANTS = {31: {1: "tallgrass", 2: "fern"}}
SNOW_LAYER = 78
TRANSPARENT = {0, 31, 78, 63, 68, 36}


class Sprites:
    def __init__(self):
        self.z = zipfile.ZipFile(JAR)
        self.cache = {}

    def get(self, name, tint=False):
        key = (name, tint)
        if key not in self.cache:
            raw = self.z.read(f"assets/minecraft/textures/blocks/{name}.png")
            im = Image.open(io.BytesIO(raw)).convert("RGBA")
            im = im.crop((0, 0, 16, 16))
            if tint:
                a = np.asarray(im).astype(float)
                a[..., :3] *= np.array(GRASS_TINT) / 255.0
                im = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
            self.cache[key] = im
        return self.cache[key]

    def face(self, bid, dat, side):
        if bid == 17:                                          # spruce log: rings at the ends, bark along
            axis = dat & 12
            if axis == 0:
                return self.get("log_spruce_top" if side == "top" else "log_spruce")
            if axis == 12:
                return self.get("log_spruce")
            along_x = axis == 4
            if side == "top":
                im = self.get("log_spruce")
                return im if not along_x else im.rotate(90)
            end = (side == "east" and along_x) or (side in ("south", "north") and not along_x) or \
                  (side == "west" and along_x)
            return self.get("log_spruce_top") if end else (self.get("log_spruce").rotate(90))
        t = TEX.get((bid, dat)) or TEX.get((bid, None))
        if t is None:
            return None
        name = t[0] if side == "top" else t[1]
        if bid == 2 and side == "top":
            return self.get(name, tint=True)
        if bid == 2:
            base = self.get("grass_side").copy()
            ov = self.get("grass_side_overlay", tint=True)
            base.alpha_composite(ov)
            return base
        return self.get(name)


def shade(im, f):
    return ImageEnhance.Brightness(im).enhance(f)


def top_down(w, x0, z0, out, sp, size=64):
    S = 16
    img = Image.new("RGBA", (size * S, size * S), (30, 34, 46, 255))
    for x in range(size):
        for z in range(size):
            col = w.ids[x0 - w.x0 + x, :, z0 - w.z0 + z]
            ys = np.nonzero(col)[0]
            if not ys.size:
                continue
            y = ys[-1]
            bid, dat = int(col[y]), int(w.dat[x0 - w.x0 + x, y, z0 - w.z0 + z])
            over = None
            if bid in PLANTS or bid == SNOW_LAYER:
                over = (bid, dat)
                y2 = ys[ys < y]
                y = y2[-1]
                bid, dat = int(col[y]), int(w.dat[x0 - w.x0 + x, y, z0 - w.z0 + z])
            t = sp.face(bid, dat, "top")
            if t is None:
                continue
            f = 0.72 + 0.012 * y
            # a shadow where the ground to the north-west stands higher
            for dx, dz in ((-1, 0), (0, -1), (-1, -1)):
                xx, zz = x + dx, z + dz
                if 0 <= xx < size and 0 <= zz < size:
                    c2 = np.nonzero(w.ids[x0 - w.x0 + xx, :, z0 - w.z0 + zz])[0]
                    if c2.size and c2[-1] > y + 1:
                        f *= 0.8
                        break
            tile = shade(t, f)
            if over:
                if over[0] == SNOW_LAYER:
                    tile = shade(sp.get("snow"), f)
                else:
                    tile = tile.copy()
                    tile.alpha_composite(shade(sp.get(PLANTS[31].get(over[1], "tallgrass"), tint=True), f))
            img.paste(tile, (x * S, z * S))
    img.save(out)


def _affine(T, du, dv):
    """PIL inverse affine coefficients for a 16 px texture whose u and v axes land on screen vectors du, dv
    (pixels per whole block), origin at the bounding box's offset returned with the size."""
    pts = np.array([[0, 0], du, dv, np.add(du, dv)], float)
    lo = pts.min(axis=0)
    size = tuple(int(np.ceil(v)) for v in pts.max(axis=0) - lo)
    M = np.array([[du[0], dv[0]], [du[1], dv[1]]], float) / 16.0
    Mi = np.linalg.inv(M)
    # out pixel p (relative to box) -> screen s = p + lo -> tex = Mi @ s
    a, b = Mi[0]; d, e = Mi[1]
    c = a * lo[0] + b * lo[1]
    f = d * lo[0] + e * lo[1]
    return size, (a, b, c, d, e, f), lo


def iso(w, x0, z0, out, sp, corner="se", size=64, T=10, ymin=0):
    """Every visible face of every block, from a corner, the camera looking down at about 30 degrees."""
    ids = w.ids[x0 - w.x0:x0 - w.x0 + size, :, z0 - w.z0:z0 - w.z0 + size]
    dat = w.dat[x0 - w.x0:x0 - w.x0 + size, :, z0 - w.z0:z0 - w.z0 + size]
    # turn the box so the camera always stands at +x +z
    k = {"se": 0, "sw": 1, "nw": 2, "ne": 3}[corner]
    ids = np.rot90(ids, k, axes=(0, 2))
    dat = np.rot90(dat, k, axes=(0, 2))
    # side names for the two faces drawn, in the turned frame: +z face and +x face
    sides = [("south", "east"), ("east", "north"), ("north", "west"), ("west", "south")][k]
    sx, sy, sz = ids.shape
    opaque = ~np.isin(ids, list(TRANSPARENT))
    snow_above = np.zeros_like(opaque)
    snow_above[:, :-1, :] = ids[:, 1:, :] == SNOW_LAYER
    W = (sx + sz) * T + 4 * T
    Hh = (sx + sz) * T // 2 + sy * T + 4 * T
    img = Image.new("RGBA", (W, Hh), (238, 236, 230, 255))
    ox, oy = sz * T + 2 * T, sy * T + 2 * T
    faces = {}
    geo = {"top": _affine(T, (T, T / 2), (-T, T / 2)), "pz": _affine(T, (T, T / 2), (0, T)),
           "px": _affine(T, (T, -T / 2), (0, T))}

    def warp(tex, kind, f):
        key = (id(tex), kind, f)
        if key not in faces:
            size_, coef, lo = geo[kind]
            im = shade(tex, f).transform(size_, Image.AFFINE, coef, resample=Image.NEAREST)
            faces[key] = (im, lo)
        return faces[key]

    def logface(d, kind):
        axis = d & 12
        if k % 2 and axis in (4, 8):
            axis ^= 12
        if axis == 0:
            return sp.get("log_spruce_top") if kind == "top" else sp.get("log_spruce")
        if axis == 12:
            return sp.get("log_spruce")
        if kind == "top":
            return sp.get("log_spruce").rotate(90) if axis == 4 else sp.get("log_spruce")
        end = (kind == "px" and axis == 4) or (kind == "pz" and axis == 8)
        return sp.get("log_spruce_top") if end else sp.get("log_spruce").rotate(90)

    def scr(X, Y, Z):
        return ox + (X - Z) * T, oy + (X + Z) * T / 2 - Y * T

    occ = np.pad(opaque, 1, constant_values=False)
    order = sorted(((x + z, y, x, z) for x, y, z in zip(*np.nonzero(opaque)) if y >= ymin))
    for _, y, x, z in order:
        bid, d = int(ids[x, y, z]), int(dat[x, y, z])
        top_open = not occ[x + 1, y + 2, z + 1]
        pz_open = not occ[x + 1, y + 1, z + 2]
        px_open = not occ[x + 2, y + 1, z + 1]
        if not (top_open or pz_open or px_open):
            continue
        if top_open:
            t = sp.get("snow") if snow_above[x, y, z] else (logface(d, "top") if bid == 17 else sp.face(bid, d, "top"))
            if t is not None:
                im, lo = warp(t, "top", 1.0)
                sxp, syp = scr(x, y + 1, z)
                img.alpha_composite(im, (int(round(sxp + lo[0])), int(round(syp + lo[1]))))
        if pz_open:
            t = logface(d, "pz") if bid == 17 else sp.face(bid, d, sides[0])
            if t is not None:
                im, lo = warp(t, "pz", 0.8)
                sxp, syp = scr(x, y + 1, z + 1)
                img.alpha_composite(im, (int(round(sxp + lo[0])), int(round(syp + lo[1]))))
        if px_open:
            t = logface(d, "px") if bid == 17 else sp.face(bid, d, sides[1])
            if t is not None:
                im, lo = warp(t, "px", 0.62)
                sxp, syp = scr(x + 1, y + 1, z + 1)
                img.alpha_composite(im, (int(round(sxp + lo[0])), int(round(syp + lo[1]))))
    bbox = Image.eval(img.convert("L"), lambda v: 255 if v < 230 else 0).getbbox()
    if bbox:
        img = img.crop((max(0, bbox[0] - 20), max(0, bbox[1] - 20), bbox[2] + 20, bbox[3] + 20))
    img.convert("RGB").save(out)


def section(w, x0, cut, out, sp, axis="z", size=64, ymax=36, S=12):
    """A true-scale section through the plot, looking north (axis z: the cut at z = cut) or west (axis x),
    the cut blocks at full light and what stands behind the cut, out to 24 blocks, dimmed by distance."""
    img = Image.new("RGBA", (size * S, ymax * S), (214, 226, 236, 255))
    for i in range(size):
        for y in range(ymax):
            for dep in range(0, 24):
                if axis == "z":
                    x, z = x0 + i, cut - dep
                else:
                    x, z = x0 + cut - dep, (size - 1 - i)
                if not (0 <= z - w.z0 < w.sz and 0 <= x - w.x0 < w.sx):
                    break
                bid = int(w.ids[x - w.x0, y, z - w.z0])
                if bid in (0, 36):
                    continue
                d = int(w.dat[x - w.x0, y, z - w.z0])
                if bid in PLANTS:
                    t = sp.get(PLANTS[31].get(d, "tallgrass"), tint=True)
                elif bid == SNOW_LAYER:
                    t = sp.get("snow")
                else:
                    t = sp.face(bid, d, "south" if axis == "z" else "east")
                if t is None:
                    break
                f = 1.0 if dep == 0 else max(0.35, 0.75 - dep * 0.025)
                img.alpha_composite(shade(t, f).resize((S, S), Image.NEAREST), (i * S, (ymax - 1 - y) * S))
                break
    img.convert("RGB").save(out)


SECTIONS = {"A": [("x", 15), ("z", 23)], "B": [("z", 7)], "C": [("x", 41), ("z", 22)], "D": [("z", 33), ("z", 41)]}


def main():
    keys = sys.argv[1:] or list("ABCD")
    os.makedirs(OUT, exist_ok=True)
    w = World.load(BUILD)
    sp = Sprites()
    for k, key in enumerate("ABCD"):
        if key not in keys:
            continue
        x0 = k * PITCH
        top_down(w, x0, 0, os.path.join(OUT, f"{key}-top.png"), sp)
        for c in ("se", "nw", "sw"):
            iso(w, x0, 0, os.path.join(OUT, f"{key}-iso-{c}.png"), sp, corner=c)
        for axis, cut in SECTIONS[key]:
            section(w, x0, cut, os.path.join(OUT, f"{key}-section-{axis}{cut}.png"), sp, axis=axis)
        print("drew", key)


if __name__ == "__main__":
    main()
