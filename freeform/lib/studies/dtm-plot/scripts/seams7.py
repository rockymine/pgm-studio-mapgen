"""Seams between lofts on design 7, found by a reading and checked against the seams the author marked in lapis.

    python seams7.py      # renders/design7-steps/seams.png, seams-readings.txt

Every column belongs to the last step that changed its top (design7_steps' copies, in order). Where two neighbouring
columns belong to different lofts, the boundary between them is read three ways:

    step    the two tops differ by 2 or more
    kink    the slope changes across the boundary by 2 or more blocks a block: (h2 - h1) - (h1 - h0), where h0 and
            h2 are a block further into each side
    ditch   both boundary columns lie 1 or more below the columns a block further out on their own side

A boundary block that reads any of them is a seam block; seam blocks are joined into runs per pair of lofts. Two
seams lie inside a single loft and are read apart: straight creases (a frame line showing through, a cliff that stops
square) and the board's edge rows standing off the row inside them (a frame laid on the very edge). The author's lapis
marks are read off the build log, as the server's last save missed them. In the picture: lofts in their own colours,
boundary seams white, creases yellow, edge rows orange, the author's lapis blue.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import design7_steps as T

LOG = os.path.join(os.environ.get("BUILD_SERVER") or sys.exit("set BUILD_SERVER to the build server folder"), "plugins", "BuildLog", "sessions", "2026-12-02_171029.jsonl")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "design7-steps")


def owners(S):
    """For every column, the name of the last step that changed its top, from the copies in order."""
    shots = [s for row in S.rows for s in row]
    prev = None
    own = np.full((S.V.nx, S.V.nz), "", dtype=object)
    for name, a in shots:
        if name == "markers":
            continue
        b = a.copy()
        b[b >= T.WOOL] = 0                                   # the clicks shown in wool are not ground
        solid = b != 0
        top = np.where(solid.any(axis=1), b.shape[1] - 1 - np.argmax(solid[:, ::-1, :], axis=1), -1)
        if prev is not None and (name.endswith("laid") or name.endswith("lofted")):
            own[top != prev] = name.replace(": lofted", "").replace(": laid", "")
        prev = top
    own[own == ""] = "the rectangle"
    return own


def seam_edges(h, own):
    """Boundary edges between different owners that read as a step, a kink or a ditch."""
    nx, nz = h.shape
    edges = []
    for di, dk in ((1, 0), (0, 1)):
        for i in range(nx - di):
            for k in range(nz - dk):
                a, b = own[i, k], own[i + di, k + dk]
                if a == b:
                    continue
                h1, h2 = int(h[i, k]), int(h[i + di, k + dk])
                i0, k0, i3, k3 = i - di, k - dk, i + 2 * di, k + 2 * dk
                h0 = int(h[i0, k0]) if 0 <= i0 < nx and 0 <= k0 < nz else h1
                h3 = int(h[i3, k3]) if 0 <= i3 < nx and 0 <= k3 < nz else h2
                step = abs(h2 - h1) >= 2
                kink = abs((h2 - h1) - (h1 - h0)) >= 2 or abs((h3 - h2) - (h2 - h1)) >= 2
                ditch = h1 <= h0 - 1 and h2 <= h3 - 1
                if step or kink or ditch:
                    edges.append((i, k, i + di, k + dk, tuple(sorted((a, b))), step, kink, ditch))
    return edges


def crease_cells(h, road, least=10):
    """Straight creases inside a loft: the night study's reading (lines of sharp curvature 10+ blocks long)."""
    import night_read as RD
    lines, _ = RD.creases(h, ~road, least=least)
    cm = np.zeros(h.shape, bool)
    for a, b, c, d, _L in lines:
        n = int(max(abs(c - a), abs(d - b))) + 1
        for t in np.linspace(0, 1, n):
            cm[int(round(a + (c - a) * t)), int(round(b + (d - b) * t))] = True
    return cm


def edge_rows(h, road):
    """The board's edge rows standing 2 or more off the row inside them: a frame laid on the very edge."""
    e = np.zeros(h.shape, bool)
    e[:, 0] = np.abs(h[:, 0].astype(int) - h[:, 1]) >= 2
    e[:, -1] = np.abs(h[:, -1].astype(int) - h[:, -2]) >= 2
    e[0, :] = np.abs(h[0, :].astype(int) - h[1, :]) >= 2
    e[-1, :] = np.abs(h[-1, :].astype(int) - h[-2, :]) >= 2
    return e & ~road


def lapis_marks():
    last = {}
    for line in open(LOG, encoding="utf8"):
        r = json.loads(line)
        if r["type"] in ("place", "break"):
            last[(r["x"], r["y"], r["z"])] = r["to"] if r["type"] == "place" else "0:0"
    xo, zo = T.X0 + 16 * 110, T.Z0 + 2 * 190                 # the last copy, the finished board
    return [(x - xo, z - zo) for (x, _y, z), b in last.items() if b == "22:0" and 0 <= x - xo < 94 and 0 <= z - zo < 160]


def main():
    S, _ = T.build()
    final = S.rows[2][-1][1].copy()
    final[final >= T.WOOL] = 0
    solid = final != 0
    h = np.where(solid.any(axis=1), final.shape[1] - 1 - np.argmax(solid[:, ::-1, :], axis=1), -1)
    own = owners(S)
    edges = seam_edges(h, own)
    seam = np.zeros(h.shape, bool)
    pair_at = {}
    for i, k, j, l, pair, *_ in edges:
        if "road" in pair[0] or "road" in pair[1] or "path" in pair[0] or "path" in pair[1]:
            continue                                         # the road's own edge is a boundary by design
        seam[i, k] = seam[j, l] = True
        pair_at[(i, k)] = pair_at[(j, l)] = pair
    lab, n = ndi.label(seam, structure=np.ones((3, 3)))
    runs = []
    for r in range(1, n + 1):
        cells = list(zip(*np.nonzero(lab == r)))
        if len(cells) < 4:
            continue
        pairs = Counter(pair_at[c] for c in cells)
        runs.append((len(cells), pairs.most_common(1)[0][0], cells))
    runs.sort(key=lambda r: -r[0])
    road = (final == T.A.PATH).any(axis=1)
    inside = crease_cells(h, road) & ~seam
    edge = edge_rows(h, road)
    marks = lapis_marks()
    mk = np.zeros(h.shape, bool)
    for i, k in marks:
        mk[i, k] = True
    near_seam = ndi.binary_dilation(seam, iterations=2)
    near_mark = ndi.binary_dilation(mk, iterations=3)
    near_seam = ndi.binary_dilation(seam | inside | edge, iterations=2)
    found = sum(1 for i, k in marks if near_seam[i, k])
    lines = [f"seam blocks between lofts: {int(seam.sum())} in {len(runs)} runs of 4+; straight creases inside a loft: "
             f"{int(inside.sum())} blocks; the board's edge rows off the row inside: {int(edge.sum())} blocks",
             f"the author's lapis: {len(marks)} blocks; {found} lie within 2 of a seam the reading found "
             f"({100 * found / max(len(marks), 1):.0f}%)"]
    lab_m, nm = ndi.label(ndi.binary_dilation(mk, iterations=2))
    for r in range(1, nm + 1):
        ii, kk = np.nonzero((lab_m == r) & mk)
        if not len(ii):
            continue
        hits = Counter(pair_at[c] for c in zip(*np.nonzero(ndi.binary_dilation((lab_m == r) & mk, iterations=2) & seam)))
        zone = ndi.binary_dilation((lab_m == r) & mk, iterations=2)
        if hits:
            who = hits.most_common(1)[0][0]
        elif (zone & (inside | edge)).any():
            kind = "an edge row" if (zone & edge).any() else "a crease"
            who = (f"{kind} inside {Counter(own[c] for c in zip(*np.nonzero(zone & (inside | edge)))).most_common(1)[0][0]}",)
        else:
            who = ("(no seam read here)",)
        lines.append(f"  lapis at x {ii.min() + T.X0}..{ii.max() + T.X0}, z {kk.min()}..{kk.max()} ({len(ii)}): "
                     + " | ".join(who))
    lines.append("the seam runs the reading finds, longest first (on the author's lapis or not):")
    for size, pair, cells in runs[:14]:
        ii = [c[0] for c in cells]; kk = [c[1] for c in cells]
        on = sum(1 for c in cells if near_mark[c])
        lines.append(f"  {size:3d} blocks, x {min(ii) + T.X0}..{max(ii) + T.X0}, z {min(kk)}..{max(kk)}: "
                     f"{pair[0]}  |  {pair[1]}" + ("   << marked" if on else ""))
    open(os.path.join(OUT, "seams-readings.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    s = 5
    nx, nz = h.shape
    img = np.zeros((nz, nx, 3))
    names = sorted(set(own.ravel()))
    rng = np.random.default_rng(3)
    pal = {n_: rng.integers(60, 200, 3) for n_ in names}
    for i in range(nx):
        for k in range(nz):
            f = 0.6 + 0.4 * min(1, max(0, (h[i, k] - 8) / 44))
            img[k, i] = pal[own[i, k]] * f
    img[seam.T] = (255, 255, 255)
    img[inside.T] = (255, 230, 0)
    img[edge.T] = (255, 120, 0)
    img[mk.T] = (30, 60, 255)
    Image.fromarray(img.astype(np.uint8)).resize((nx * s, nz * s), Image.NEAREST).transpose(Image.ROTATE_90).save(
        os.path.join(OUT, "seams.png"))


if __name__ == "__main__":
    main()
