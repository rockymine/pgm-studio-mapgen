"""The boulder brush's parameters, swept one at a time on a test field, as Arceon 0.3.1 builds a boulder.

    python boulders.py                  # renders/boulders/
    python boulders.py <world-dir>      # and the world: every boulder with a sign giving its command

`pgmvox.ground.arceon.rock` is the brush as its bytecode reads (RockBrush, IcoSphere): the lumpy sphere, whole-number
sizes drawn from their ranges, -a tilting by the look's pitch, the yaw turn on every click, -f stacking each column on
the ground. Each boulder is clicked on the ground's top block, as a player clicks the ground, so it sits half sunk.

The sheets:
1. size against smoothness
2. the same click four times, and sizes drawn from a range
3. height and width: round, flat, long, standing
4. -a: a flat slab at pitches -60..60 and three yaws
5. -f on a slope: placed, falling, and tilted to the slope
"""
from __future__ import annotations

import math
import os
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from pgmvox.ground import arceon as A  # noqa: E402

OUTDIR = os.path.join(HERE, "..", "renders", "boulders")
GROUND = 10                     # the floor's top block
NY = 48
CELL = 24
GRASS, STONE, DIRT = 2, 1, 3


def sheets():
    """(title, rows of cells); a cell: (label lines, kwargs for rock, the ground under it or None)."""
    S = []
    S.append(("1 size against smoothness", [
        [([f"size {s}", f"smooth {sm}"], dict(size=s, smoothness=sm), None) for s in (3, 5, 8, 12)]
        for sm in (0, 1, 2, 3, 5)]))
    S.append(("2 the same click again", [
        [([f"size 6 smooth 2", f"click {k + 1}"], dict(size=6, smoothness=2), None) for k in range(4)],
        [([f"size 4,9 smooth 2", f"click {k + 1}"], dict(size=(4, 9), smoothness=2), None) for k in range(4)],
        [([f"size 6 smooth 0", f"click {k + 1}"], dict(size=6, smoothness=0), None) for k in range(4)]]))
    shapes = [("round", 8, 8, 8), ("flat round", 10, 4, 10), ("slab", 12, 3, 12), ("long flat", 6, 3, 12),
              ("standing", 5, 10, 5), ("egg", 8, 5, 6)]
    S.append(("3 height and width", [
        [([nm, f"s{s} h{h} w{w}", f"smooth {sm}"], dict(size=s, height=h, width=w, smoothness=sm), None)
         for nm, s, h, w in shapes] for sm in (1, 3)]))
    S.append(("4 -a: a slab tilted by the look", [
        [([f"-a pitch {p}", f"yaw {y}", "s10 h3 w10"], dict(size=10, height=3, width=10, smoothness=2, angled=True,
                                                            pitch=p, yaw=y), None) for p in (-60, -30, 0, 30, 60)]
        for y in (0, 45, 90)]))
    S.append(("5 -f on a slope (rising toward +z, 1 in 2)", [
        [(["placed", "s6 smooth 2"], dict(size=6, smoothness=2), "slope"),
         (["-f falling", "s6 smooth 2"], dict(size=6, smoothness=2, falling=True), "slope"),
         (["placed", "slab s10 h3 w10"], dict(size=10, height=3, width=10, smoothness=2), "slope"),
         (["-f falling", "slab s10 h3 w10"], dict(size=10, height=3, width=10, smoothness=2, falling=True), "slope"),
         (["-a pitch 27", "slab, to the slope"], dict(size=10, height=3, width=10, smoothness=2, angled=True,
                                                     pitch=27, yaw=180), "slope")]]))
    return S


def build():
    S = sheets()
    widths = [max(len(r) for r in rows) * CELL for _t, rows in S]
    depths = [len(rows) * CELL for _t, rows in S]
    nx = sum(widths) + 12 * (len(S) - 1)
    nz = max(depths) + 8
    V = A.Volume(x0=0, z0=0, nx=nx, nz=nz, ny=NY)
    V.a[:, :GROUND + 1, :] = A.TERRAIN
    base = V.a.copy()
    signs, report, cells_at = [], [], []
    rng = np.random.default_rng(7)
    x0 = 0
    for (title, rows), W, D in zip(S, widths, depths):
        report.append(title)
        for r, row in enumerate(rows):
            for c, (label, kw, ground) in enumerate(row):
                cx, cz = x0 + c * CELL + CELL // 2, 6 + r * CELL + CELL // 2
                if ground == "slope":                         # one slope along the row, rising 1 in 2 toward +z
                    for i in range(c * CELL, (c + 1) * CELL):
                        for k in range(r * CELL + 6, (r + 1) * CELL + 6):
                            y = GROUND + (k - r * CELL - 6) // 2
                            V.a[x0 + i, :y + 1, k] = A.TERRAIN
                top = int(np.max(np.nonzero(V.a[cx, :, cz])[0]))
                before = V.a.copy()
                n = A.rock(V, (cx, top, cz), A.STONE, rng=rng, **kw)
                new = (V.a == A.STONE) & (before != A.STONE)
                cols = new.any(axis=1)
                ys = np.nonzero(new.any(axis=(0, 2)))[0]
                foot = int(cols.sum())
                tall = int(ys.max()) - top if len(ys) else 0
                span = 2 * math.sqrt(foot / math.pi)
                report.append(f"  {' / '.join(label):40s} {n:5d} blocks set, footprint {foot:4d} columns "
                              f"(about {span:.0f} across), top {tall:+d} over the ground clicked, "
                              f"height/across {tall / max(span, 1):.2f}")
                signs.append((cx, cz - CELL // 2 + 1, label))
                cells_at.append((cx, cz, label))
        x0 += W + 12
    return V, base, signs, report, cells_at, S


def blocks(V, base):
    ids = np.zeros(V.a.shape, np.uint16)
    dat = np.zeros(V.a.shape, np.uint8)
    ground = V.a == A.TERRAIN
    ids[ground] = DIRT
    h = V.top()
    for i in range(V.nx):
        for k in range(V.nz):
            y = h[i, k]
            if V.a[i, y, k] == A.TERRAIN:
                ids[i, y, k] = GRASS
    ids[V.a == A.STONE] = STONE
    return ids, dat


def label_map(V, cells_at, path, s=4):
    """Top down, shaded by height, each boulder's parameters written beside it."""
    h = V.top().astype(float)
    stone = (V.a == A.STONE).any(axis=1)
    img = np.zeros((V.nz, V.nx, 3))
    gx, gz = np.gradient(h)
    sh = np.clip(0.85 + 0.12 * (gx - gz), 0.5, 1.2)
    for i in range(V.nx):
        for k in range(V.nz):
            b = np.array((150, 150, 150)) if stone[i, k] else np.array((110, 160, 90))
            img[k, i] = b * (0.6 + 0.4 * min(1, (h[i, k] - GROUND) / 12)) * sh[i, k]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((V.nx * s, V.nz * s), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for x, z, label in cells_at:
        for j, line in enumerate(label):
            d.text(((x - CELL // 2 + 1) * s, (z + 4) * s + 10 * j), line, fill=(0, 0, 0))
    im.save(path)


def main():
    V, base, signs, report, cells_at, S = build()
    os.makedirs(OUTDIR, exist_ok=True)
    label_map(V, cells_at, os.path.join(OUTDIR, "boulders-labelled.png"))
    ids, dat = blocks(V, base)
    import textured as TX
    TX.shoot_blocks(ids, dat, 0, 0, os.path.join(OUTDIR, "textured"), "boulders")
    x0 = 0
    for (title, rows) in S:                                  # each sheet on its own, closer
        W = max(len(r) for r in rows) * CELL
        n = title.split()[0]
        TX.shoot_blocks(ids[x0:x0 + W], dat[x0:x0 + W], x0, 0, os.path.join(OUTDIR, "textured"), f"sheet{n}")
        x0 += W + 12
    open(os.path.join(OUTDIR, "boulders.txt"), "w", encoding="utf8").write("\n".join(report) + "\n")
    print("\n".join(report))
    if len(sys.argv) > 1:
        from pgmvox import World
        sys.path.insert(0, HERE)
        from world import write
        w = World(0, -2, V.nx, V.nz + 2, sy=NY)
        w.ids[:, :, 2:] = ids
        w.dat[:, :, 2:] = dat
        for x, z, label in signs:
            top = int(np.max(np.nonzero(w.ids[x, :, z + 2])[0])) + 1
            w.sign(x, top, z, (list(label) + ["", "", "", ""])[:4], rot=8)
        tmp = tempfile.mkdtemp(prefix="boulders-")
        w.save(tmp, "Boulder brush test field", (4, GROUND + 1, 2))
        print(write(tmp, sys.argv[1]))


if __name__ == "__main__":
    main()
