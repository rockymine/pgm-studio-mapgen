"""The author's edits to round 2's new layouts E and F, read back from the world and set beside what was built.

    python readback2.py <world-dir>      # renders/round3/edited-<id>.png and changes.txt

Each column's top block is drawn in its own colour, shaded by height, at 4 px a block; the left half of the
sheet is the board as world2.py built it, the right half as the author left it. changes.txt counts, per
board, the columns whose top block or height moved.
"""
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

from world2 import build, PITCH  # noqa: E402
from layouts2 import LAYOUTS2  # noqa: E402

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5, "tools"))
from anvil import World as Anvil  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "round3")
COL = {2: (95, 160, 60), 3: (130, 95, 60), 1: (125, 125, 125), 4: (110, 110, 110), 24: (220, 205, 150),
       98: (150, 150, 150), 159: (200, 90, 80), 20: (170, 215, 235), 41: (240, 200, 40), 49: (30, 20, 40),
       8: (50, 90, 220), 9: (50, 90, 220), 7: (40, 40, 40), 35: (230, 230, 230), 5: (170, 130, 80),
       17: (110, 85, 50), 18: (60, 120, 40), 12: (225, 215, 160), 13: (140, 130, 125), 44: (170, 170, 170),
       43: (170, 170, 170), 109: (150, 150, 150), 67: (110, 110, 110), 128: (220, 205, 150), 139: (110, 110, 110)}
S = 4
X0, Z0, Z1 = -8, -96, 72


def tops_anvil(w, x0, x1):
    cols = w.columns()
    out = {}
    for (x, z), c in cols.items():
        if x0 <= x < x1 and Z0 <= z < Z1 and c:
            y, i, d = c[-1]
            out[(x, z)] = (y, i, d)
    return out


def tops_built(x0, x1):
    w = build()
    out = {}
    for x in range(x0, x1):
        for z in range(Z0, Z1):
            for y in range(63, -1, -1):
                b = w.get(x, y, z)
                i = b[0] if isinstance(b, tuple) else b
                if i:
                    out[(x, z)] = (y, i, b[1] if isinstance(b, tuple) else 0)
                    break
    return out


def draw(img, tops, ox, x0):
    d = ImageDraw.Draw(img)
    for (x, z), (y, i, _) in tops.items():
        r, g, b = COL.get(i, (255, 0, 255))
        f = 0.55 + 0.45 * min(1, max(0, (y - 8) / 24))
        px, pz = ox + (x - x0) * S, (z - Z0) * S
        d.rectangle([px, pz, px + S - 1, pz + S - 1], fill=(int(r * f), int(g * f), int(b * f)))


def main():
    w = Anvil(os.path.join(sys.argv[1], "region"))
    report = []
    for k, key in enumerate(LAYOUTS2):
        x0, x1 = k * PITCH - 8, k * PITCH + 92
        before, after = tops_built(x0, x1), tops_anvil(w, x0, x1)
        width = (x1 - x0) * S
        img = Image.new("RGB", (width * 2 + 16, (Z1 - Z0) * S), (20, 20, 24))
        draw(img, before, 0, x0)
        draw(img, after, width + 16, x0)
        img.save(os.path.join(OUT, f"edited-{key}.png"))
        keys = set(before) | set(after)
        moved = [p for p in keys if before.get(p, (None, 0))[:2] != after.get(p, (None, 0))[:2]]
        dy = Counter()
        for p in moved:
            yb, ya = before.get(p, (None,))[0], after.get(p, (None,))[0]
            dy["new" if yb is None else "gone" if ya is None else ya - yb] += 1
        mats = Counter(after[p][1] for p in moved if p in after)
        report.append(f"{key}: {len(moved)} of {len(keys)} columns changed; height change: "
                      f"{dict(sorted(dy.items(), key=lambda t: -t[1])[:12])}; new top blocks: {dict(mats.most_common(10))}")
    open(os.path.join(OUT, "changes.txt"), "w").write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
