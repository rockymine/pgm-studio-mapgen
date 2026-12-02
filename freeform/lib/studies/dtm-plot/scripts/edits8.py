"""The author's hand edits on design 8, read from the saved world against the board as generated.

    python edits8.py      # renders/design8/edits.png, edits-readings.txt

Heights are the top ground block of each column; marker blocks are left out (gold, wool, lapis, the monument and its
pedestal, the spawn pad). A raised column that sat 1+ below at least three of its four neighbours is a hole filled; a
lowered one that stood 1+ above at least three is a block removed; every other change is a reshape, grouped into
areas and named by the loft that had made the ground there.
"""
import os
import pickle
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import design8 as D

HERE = os.path.dirname(os.path.abspath(__file__))
P = pickle.load(open(os.path.join(os.environ["TEMP"], "design8_edited.pkl"), "rb"))
MARK_IDS = {41, 35, 22, 49, 159}


def tops_world(ids, dat):
    g = (ids > 0) & ~np.isin(ids, list(MARK_IDS)) & ~((ids == 1) & (dat == 5))
    return np.where(g.any(axis=1), ids.shape[1] - 1 - np.argmax(g[:, ::-1, :], axis=1), 0)


def tops_mine(a):
    g = (a != 0) & ~np.isin(a, [D.A.MONUMENT, D.A.SPAWN, D.A.STONE, D.A.MARK, D.LAPIS])
    return np.where(g.any(axis=1), a.shape[1] - 1 - np.argmax(g[:, ::-1, :], axis=1), 0)


def pits_bumps(h):
    hp = np.pad(h, 1, mode="edge").astype(int)
    nb = np.stack([hp[:-2, 1:-1], hp[2:, 1:-1], hp[1:-1, :-2], hp[1:-1, 2:]])
    pit = ((nb >= h + 1).sum(axis=0) >= 3)
    bump = ((nb <= h - 1).sum(axis=0) >= 3)
    return pit, bump


def main():
    h0 = tops_mine(P["mine"]).astype(int)
    h1 = tops_world(P["ids"], P["dat"]).astype(int)
    d = h1 - h0
    pit, bump = pits_bumps(h0)
    filled = (d > 0) & pit
    removed = (d < 0) & bump
    reshape = (d != 0) & ~filled & ~removed
    X0 = P["X0"]
    lines = [f"columns changed: {int((d != 0).sum())} of {d.size}; raised {int((d > 0).sum())}, lowered "
             f"{int((d < 0).sum())}; largest change +{int(d.max())} / {int(d.min())}",
             f"  one-block holes filled: {int(filled.sum())} (of {int(pit.sum())} such holes on the generated board)",
             f"  single blocks removed: {int(removed.sum())} (of {int(bump.sum())} such blocks on the generated board)",
             f"  reshaped: {int(reshape.sum())} columns"]
    lab, n = ndi.label(ndi.binary_dilation(reshape, iterations=1) & (d != 0), structure=np.ones((3, 3)))
    areas = []
    for r in range(1, n + 1):
        m = lab == r
        if m.sum() < 6:
            continue
        ii, kk = np.nonzero(m)
        areas.append((int(m.sum()), ii.min() + X0, ii.max() + X0, kk.min(), kk.max(), int(d[m].clip(0).sum()),
                      int((-d[m]).clip(0).sum()), Counter(P["own"][c] for c in zip(ii, kk)).most_common(2)))
    areas.sort(key=lambda a: -a[0])
    lines.append("reshaped areas, largest first: columns, x, z, blocks added / removed, the lofts that made them")
    for a_ in areas[:16]:
        lines.append(f"  {a_[0]:4d}  x {a_[1]}..{a_[2]}  z {a_[3]}..{a_[4]}  +{a_[5]} / -{a_[6]}  " +
                     "; ".join(f"{o} ({c})" for o, c in a_[7]))
    for name, (bid, dd) in (("spawn pad", (159, 14)), ("obsidian", (49, 0))):
        m = (P["ids"] == bid) & ((P["dat"] == dd) if bid == 159 else True)
        ii, yy, kk = np.nonzero(m)
        if len(ii):
            lines.append(f"{name} in the world: x {ii.min() + X0}..{ii.max() + X0}, y {yy.min()}..{yy.max()}, "
                         f"z {kk.min()}..{kk.max()} ({len(ii)} blocks)")
    a = P["mine"]
    for name, code in (("spawn pad", D.A.SPAWN), ("obsidian", D.A.MONUMENT)):
        ii, yy, kk = np.nonzero(a == code)
        lines.append(f"{name} as generated: x {ii.min() + X0}..{ii.max() + X0}, y {yy.min()}..{yy.max()}, z {kk.min()}..{kk.max()}")
    text = "\n".join(lines)
    print(text)
    open(os.path.join(D.OUTDIR, "edits-readings.txt"), "w").write(text + "\n")
    nx, nz = d.shape
    s = 6
    img = np.zeros((nx, nz, 3))
    gx, gz = np.gradient(h1.astype(float))
    sh = np.clip(0.75 + 0.08 * (gx - gz), 0.45, 1.1)
    road = (P["ids"] == 172).any(axis=1)
    for i in range(nx):
        for k in range(nz):
            base = np.array((175, 100, 65)) if road[i, k] else np.array((150, 150, 150))
            img[i, k] = base * (0.55 + 0.45 * min(1, max(0, (h1[i, k] - 8) / 44))) * sh[i, k]
    for m, c in ((reshape & (d > 0), (60, 120, 255)), (reshape & (d < 0), (255, 70, 60)), (filled, (120, 255, 120)),
                 (removed, (255, 220, 0))):
        img[m] = c
    im = Image.fromarray(np.clip(img[::-1], 0, 255).astype(np.uint8)).resize((nz * s, nx * s), Image.NEAREST)
    out = Image.new("RGB", (nz * s, nx * s + 40), (24, 24, 30))
    out.paste(im, (0, 40))
    dr = ImageDraw.Draw(out)
    dr.text((8, 6), "design 8, the author's edits: blue raised, red lowered (reshapes); green one-block holes filled, "
                    "yellow single blocks removed. Left z 0, right z 159; top east.", fill=(255, 255, 255))
    out.save(os.path.join(D.OUTDIR, "edits.png"))


if __name__ == "__main__":
    main()
