"""Pictures of a night board: the half from above with its knots, frames, river and cave drawn on, and sections."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

import night_common as C
import night_layout as L

A = C.A
SECTION_COLOURS = {"west": (255, 150, 40), "valley": (255, 255, 255), "east": (200, 120, 255),
                   "back-west": (120, 255, 160), "back-east": (255, 120, 160)}


def hillshade(h, az=315, alt=45):
    gy, gx = np.gradient(h.astype(float))
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    a, b = np.radians(az), np.radians(alt)
    return np.clip(np.sin(b) * np.sin(slope) + np.cos(b) * np.cos(slope) * np.cos(a - aspect), 0, 1)


def colour(V):
    mat, h = V.top_material()                     # (nx, nz)
    lo, hi = L.FLOOR, 64
    t = np.clip((h - lo) / (hi - lo), 0, 1)
    base = np.stack([110 + 120 * t, 130 + 90 * t, 90 + 110 * t], -1)
    sh = hillshade(h)[..., None]
    img = base * (0.45 + 0.75 * sh)
    for m, c in ((A.PATH, (200, 70, 50)), (A.WATER, (50, 100, 220)), (A.MARK, (40, 60, 200)),
                 (A.MONUMENT, (20, 20, 20)), (A.SPAWN, (230, 60, 230))):
        img[mat == m] = c
    # contours every 4 blocks
    edge = np.zeros(h.shape, bool)
    q = h // 4
    edge[1:, :] |= q[1:, :] != q[:-1, :]
    edge[:, 1:] |= q[:, 1:] != q[:, :-1]
    img[edge & (mat == A.TERRAIN)] *= 0.8
    return np.clip(img, 0, 255).astype(np.uint8)


def top(b, path, title="", s=4, frames=True):
    V = b["V"]
    img = colour(V)                               # [x, z]
    nx, nz = img.shape[:2]
    pad = 40
    im0 = Image.fromarray(np.transpose(img, (1, 0, 2))[::-1].copy())    # rows = x (top = east), cols = z
    im0 = Image.fromarray(np.transpose(img, (0, 1, 2))[::-1].copy()).resize((nz * s, nx * s), Image.NEAREST)
    im = Image.new("RGB", (nz * s, nx * s + pad), (20, 20, 25))
    im.paste(im0, (0, pad))
    d = ImageDraw.Draw(im)

    def P(x, z):
        return ((z - V.z0) * s, (nx - (x - V.x0)) * s + pad)
    if frames:
        for name, f in b["frames"].items():
            col = SECTION_COLOURS[name]
            for fr in f["frames"]:
                d.line([P(x, z) for x, _y, z in fr], fill=col, width=1)
                for x, _y, z in fr:
                    X, Y = P(x, z)
                    d.rectangle([X - 1, Y - 1, X + 1, Y + 1], fill=col)
    for n, r in b["roads"].items():
        c = r["c"]
        d.line([P(x, z) for x, _y, z in c[::4]], fill=(0, 230, 255), width=1)
        for x, y, z in r["knots"]:
            X, Y = P(x + 0.5, z + 0.5)
            d.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill=(255, 230, 0), outline=(0, 0, 0))
        mid = c[len(c) // 2]
        X, Y = P(mid[0], mid[2])
        d.text((X + 5, Y - 14), n, fill=(255, 255, 255))
    for x, y, z in L.RIVER:
        X, Y = P(x + 0.5, z + 0.5)
        d.rectangle([X - 3, Y - 3, X + 3, Y + 3], outline=(0, 255, 255))
    import night_board as B
    for x, y, z in B.CAVE[3 if b.get("version", 3) >= 3 else 1]:
        X, Y = P(x + 0.5, z + 0.5)
        d.ellipse([X - 3, Y - 3, X + 3, Y + 3], outline=(255, 120, 0), width=2)
    d.text((6, 4), f"{title}: the built half from above, z {V.z0}..{V.z0 + nz - 1} left to right, x {V.x0}..{V.x0 + nx - 1}"
                   " bottom to top; contours every 4 blocks", fill=(255, 255, 255))
    d.text((6, 20), "yellow = road knots, cyan line = Arceon's spline, cyan squares = river knots, orange rings = cave "
                    "knots, thin coloured lines = loft frames (one colour per section), red = path, blue = water/sprayed",
           fill=(255, 255, 255))
    im.save(path)


def sections(b, path, title="", zs=(20, 60, 96, 124, 160, 196, 236), s=3):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    V = b["V"]
    fig, axes = plt.subplots(len(zs), 1, figsize=(10, 1.55 * len(zs)), sharex=True)
    xs = np.arange(V.x0, V.x0 + V.nx)
    for ax, z in zip(axes, zs):
        k = z - V.z0
        col = V.a[:, :, k]                        # [x, y]
        img = np.zeros((V.ny, V.nx, 3))
        img[:] = (1, 1, 1)
        for m, c in ((A.TERRAIN, (0.55, 0.55, 0.5)), (A.PATH, (0.8, 0.3, 0.2)), (A.WATER, (0.2, 0.4, 0.9)),
                     (A.MARK, (0.15, 0.2, 0.8)), (A.MONUMENT, (0, 0, 0)), (A.SPAWN, (0.9, 0.2, 0.9))):
            img[(col == m).T] = c
        ax.imshow(img[:70][::-1], extent=(V.x0 - 0.5, V.x0 + V.nx - 0.5, -0.5, 69.5), aspect="auto",
                  interpolation="nearest")
        ax.set_ylim(0, 70)
        ax.set_ylabel(f"z {z}", rotation=0, labelpad=22, fontsize=8)
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.25)
    axes[-1].set_xlabel("x (west -> east), y up; grey terrain, red path, blue water, black monument")
    fig.suptitle(f"{title}: sections across the map", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
