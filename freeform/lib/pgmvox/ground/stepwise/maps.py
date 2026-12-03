"""The height-line map of a step: the board from above, shaded by height, height lines every 2 blocks, the path in
brown, the places in gold, and the step's clicks and lines drawn over it."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from pgmvox.ground import arceon as A

# the first pass's far clicks, by how each was chosen
COL = {"on a flat area's rim": (255, 80, 200), "past the board's edge": (60, 200, 255),
       "at the band's distance": (255, 220, 0), "in a bay": (120, 255, 120),
       "across a flat area to the board's edge": (170, 120, 255)}


def top_map(a, path, title, marks, x0, z0, floor=4, s=6, head=""):
    """Write the map of block array `a` to `path`. marks: ("pink", frames), ("frames", frames, hows),
    ("crest", crests), ("mesh", points, triangles), ("lines", [(points, colour)]), ("spots", [(x, z, label,
    colour, direction)])."""
    solid = a != 0
    road = (a == A.PATH).any(axis=1)
    mk = np.isin(a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    g = solid & ~np.isin(a, (A.MARK, A.MONUMENT, A.SPAWN))
    h = np.where(g.any(axis=1), a.shape[1] - 1 - np.argmax(g[:, ::-1, :], axis=1), 0)
    nx, nz = h.shape
    gx, gz = np.gradient(h.astype(float))
    sh = np.clip(0.8 + 0.1 * (gx - gz), 0.5, 1.15)
    base = np.where(road[:, :, None], np.array((180, 105, 70)), np.array((150, 150, 150)))
    img = base * (0.5 + 0.5 * np.clip((h - 4) / 40, 0, 1))[:, :, None] * sh[:, :, None]
    img[mk] = (240, 200, 40)
    im = Image.fromarray(np.clip(img[::-1], 0, 255).astype(np.uint8)).resize((nz * s, nx * s), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for i in range(nx):                                      # height lines every 2 blocks
        for k in range(nz - 1):
            if h[i, k] > floor and h[i, k + 1] > floor and h[i, k] // 2 != h[i, k + 1] // 2:
                X, Y = (k + 1) * s, (nx - 1 - i) * s
                d.line([X, Y, X, Y + s], fill=(40, 40, 40))
    for i in range(nx - 1):
        for k in range(nz):
            if h[i, k] > floor and h[i + 1, k] > floor and h[i, k] // 2 != h[i + 1, k] // 2:
                X, Y = k * s, (nx - 1 - i) * s
                d.line([X, Y, X + s, Y], fill=(40, 40, 40))

    def P(x, z):
        return ((z - z0 + 0.5) * s, (nx - 1 - (x - x0) + 0.5) * s)
    for kind, *rest in marks:
        if kind == "crest":
            for line in rest[0]:
                q = [P(x, z) for x, z, _y in line]
                d.line(q, fill=(255, 255, 255), width=2)
                for (x, z, y), (X_, Y_) in zip(line, q):
                    d.ellipse([X_ - 4, Y_ - 4, X_ + 4, Y_ + 4], fill=(255, 255, 255), outline=(0, 0, 0))
                    d.text((X_ + 5, Y_ - 6), str(int(y)), fill=(255, 255, 255))
        elif kind == "mesh":
            Pm, simp = rest
            for t in simp:
                q = [P(Pm[j][0] + x0, Pm[j][1] + z0) for j in t]
                d.line(q + [q[0]], fill=(255, 150, 60), width=1)
            for x, z, _y in Pm:
                X_, Y_ = P(x + x0, z + z0)
                d.ellipse([X_ - 2, Y_ - 2, X_ + 2, Y_ + 2], fill=(255, 255, 255))
        elif kind == "lines":
            for pts, col in rest[0]:
                d.line([P(x, z) for x, z in pts], fill=col, width=3)
        elif kind == "spots":
            for x, z, label, col, dirn in rest[0]:
                X_, Y_ = P(x, z)
                if dirn is not None:
                    X2, Y2 = P(x + 5 * dirn[0], z + 5 * dirn[1])
                    d.line([X_, Y_, X2, Y2], fill=col, width=3)
                d.ellipse([X_ - 6, Y_ - 6, X_ + 6, Y_ + 6], fill=col, outline=(0, 0, 0))
                d.text((X_ + 8, Y_ - 7), str(label), fill=(0, 0, 0))
        elif kind == "pink":
            for f in rest[0]:
                pts = [P(p[0], p[2]) for p in f]
                d.line(pts, fill=(255, 120, 200), width=1)
                for X, Y in pts:
                    d.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill=(255, 120, 200), outline=(0, 0, 0))
        elif kind == "frames":
            frames, hows = rest
            for f, how in zip(frames, hows):
                a_, b_ = P(f[0][0], f[0][2]), P(f[1][0], f[1][2])
                d.line([a_, b_], fill=COL[how], width=1)
                d.ellipse([a_[0] - 2, a_[1] - 2, a_[0] + 2, a_[1] + 2], fill=(255, 255, 255), outline=(0, 0, 0))
                d.ellipse([b_[0] - 3, b_[1] - 3, b_[0] + 3, b_[1] + 3], fill=COL[how], outline=(0, 0, 0))
    out = Image.new("RGB", (nz * s, nx * s + 58), (24, 24, 30))
    out.paste(im, (0, 58))
    dr = ImageDraw.Draw(out)
    dr.text((8, 6), f"{head}{title}. Left z {z0} (the middle), right z {z0 + nz - 1} (the back); top east. "
                    f"Height lines every 2.", fill=(255, 255, 255))
    x = 8
    for how, c in COL.items():
        dr.ellipse([x, 30, x + 10, 40], fill=c)
        dr.text((x + 16, 29), f"far click {how}", fill=(220, 220, 220))
        x += 190
    dr.text((x, 29), "white: the click on the road's edge; gold: the places", fill=(220, 220, 220))
    out.save(path)
