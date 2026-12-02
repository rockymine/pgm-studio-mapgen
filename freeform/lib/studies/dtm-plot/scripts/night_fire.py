"""The loft's fire particles pulled out of the author's screenshots (`night/inputs/loft-fire-*.png`): every pixel
of the particles' orange kept bright, the rest dimmed to a quarter, so the frames' grid stands out.

    python night_fire.py      # night/renders/fire-*.png
"""
import os

import numpy as np
from PIL import Image

import night_common as C


def main():
    for n in ("between-roads", "mountain-wall", "loop"):
        a = np.asarray(Image.open(os.path.join(C.NIGHT, "inputs", f"loft-fire-{n}.png")).convert("RGB")).astype(int)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        fire = (r > 200) & (g > 110) & (g < 235) & (b < 120) & (r - b > 120)
        fire[:160, :300] = False                      # the debug text
        fire[950:, :] = False                         # the chat and the hotbar
        out = (a * 0.25).astype(np.uint8)
        out[fire] = [255, 190, 40]
        im = Image.fromarray(out)
        im.thumbnail((1100, 1100))
        im.save(os.path.join(C.RENDERS, f"fire-{n}.png"), optimize=True)
        print(n, int(fire.sum()), "particle pixels")


if __name__ == "__main__":
    main()
