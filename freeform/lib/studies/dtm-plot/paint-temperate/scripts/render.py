"""Pictures of the painted plots through pgmvox's renders, in the studio's colours.

    python render.py              # reads ../build (what gen.py saved), writes ../renders/<id>-*.png

The textured renderer (pgmvox.read.render.textured, data/render_world.cs) needs EyeScene, which this machine's
pgm-studio checkout does not have, so these are flat-colour pictures: they show where each set lies and how the
patches are shaped, not how loud a texture is on the ground. Per plot: the top-down (each column's top, grass
in the River biome's tint, shaded by height), an iso from the south-east and one from the south-west, an
elevation looking north, and a true-scale section through the plot's height change.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from pgmvox.core import blocks as K
from pgmvox.core.world import World
from pgmvox.read.render import cutaway, elevation, iso, trim

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders")
PITCH = 80
RIVER_GRASS = np.array((0x91, 0xBD, 0x59), np.float32)
SECTIONS = {   # plot coordinates: where the height changes that matter are
    "A": [(0, 17), (63, 17)],                     # across both new flights and the raised court
    "B": [(0, 7), (63, 7)],                       # through the monument
    "C": [(6, 24), (55, 24)],                     # the west flight, the court, the cover block, the north-east flight
    "D": [(0, 41), (40, 41)],                     # the court, the grass steps, the lane
}


def colours():
    t = K.COLOURS.astype(np.float32).copy()
    ref = t[2, 0].copy()
    for i, d in ((2, 0), (31, 1), (31, 2)):           # grass and its cover in the biome's tint, not the reference's
        t[i, d] = t[i, d] / np.maximum(ref, 1) * RIVER_GRASS
    return t


def top_down(w, ox, out, scale=10):
    table = colours()
    sub_i = w.ids[ox - w.x0:ox - w.x0 + 64, :, 0 - w.z0:64 - w.z0]
    sub_d = w.dat[ox - w.x0:ox - w.x0 + 64, :, 0 - w.z0:64 - w.z0]
    img = np.zeros((64, 64, 3), np.float32)
    img[:] = (34, 38, 52)
    for x in range(64):
        for z in range(64):
            col = sub_i[x, :, z]
            nz = np.nonzero((col != 0))[0]
            if not len(nz):
                continue
            y = nz[-1]
            c = table[col[y], sub_d[x, y, z] & 15]
            # a plant shows as its colour over the block under it, half and half
            if col[y] in (31, 37, 38) and y > 0:
                c = 0.5 * c + 0.5 * table[col[y - 1], sub_d[x, y - 1, z] & 15]
                y -= 1
            # light from the north-west, so a step reads
            def h(a, b):
                if 0 <= a < 64 and 0 <= b < 64:
                    n = np.nonzero(sub_i[a, :, b])[0]
                    return n[-1] if len(n) else 0
                return 0
            shade = 1.0 + 0.06 * (h(x - 1, z) - y) * -1 + 0.06 * (h(x, z - 1) - y) * -1
            shade = min(1.15, max(0.55, shade)) * (0.85 + 0.15 * y / 30)
            img[z, x] = c * shade
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((64 * scale, 64 * scale), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for k in range(0, 65, 8):
        d.line([(k * scale, 0), (k * scale, 4)], fill=(240, 240, 240))
        d.line([(0, k * scale), (4, k * scale)], fill=(240, 240, 240))
    im.save(out)


def main():
    w = World.load(os.path.join(ROOT, "build"))
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:] or list("ABCD")
    for k, key in enumerate("ABCD"):
        if key not in only:
            continue
        ox = k * PITCH
        top_down(w, ox, os.path.join(OUT, f"{key}-top.png"))
        for corner in ("se", "sw"):
            p = os.path.join(OUT, f"{key}-iso-{corner}.png")
            iso(w.ids, w.dat, w.x0, w.z0, p, scale=5, corner=corner, box=(ox - 1, -1, ox + 64, 64), ymin=8)
            trim(p)
        p = os.path.join(OUT, f"{key}-elevation-north.png")
        elevation(w.ids, w.dat, w.x0, w.z0, p, (ox - 1, -1, ox + 64, 64), 0, 40, look="north", scale=8)
        (ax, az), (bx, bz) = SECTIONS[key]
        cutaway(w, os.path.join(OUT, f"{key}-section.png"), [(ox + ax + 0.5, az + 0.5), (ox + bx + 0.5, bz + 0.5)],
                ymin=0, ymax=40, scale=8, title=f"plot {key}: section z {az} from x {ax} to {bx}, looking north")
        print("drew", key)


if __name__ == "__main__":
    main()
