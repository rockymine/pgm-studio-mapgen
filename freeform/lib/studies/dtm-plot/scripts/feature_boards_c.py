"""The third part of teaching the stepwise package: flat areas of any size and shape, stepped cliffs and rings as one
entry each, and designed walls of about 20 blocks, each proved on a board of its own.

    python feature_boards_c.py [shapes] [wall] [cliffs]   # writes boards/feat-*.json, renders/features/<board>/

- **feat-shapes:** flats of clearly different sizes and shapes, each an `outline` (`pgmvox.ground.shaped`): a
  plateau 28 by 40 carrying the monument, a terrace 7 wide and 44 long tilted up toward the back, an L 30 by 26,
  and a small shelf tilted 2.5 blocks to the west.
- **feat-wall:** a `wall` of 20 blocks between a high plateau at y 29 and a low basin at y 9, its face 3 blocks of
  run, its ends tapered into the slopes; the board's relief `dramatic`, its steps reported on designed faces and
  stray apart.
- **feat-cliffs:** a `cliff` (risers 4, 3, 2 along a bent foot line), a stepped butte and a pit as `rings`, the
  butte from a centre and the pit from an outline.

The boards are 90 by 90 halves turned about the middle, design 14's middle, band and tuning at a larger size.
Writes for each board: the height-line map of every step, an iso of the whole board in stage colours, a step map
(every column by its largest step to a neighbour, designed faces in blue, stray steps in orange and red) and
`checks.txt`.
"""
from __future__ import annotations

import copy
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)                     # this checkout's pgmvox before any installed copy
BOARDS = os.path.join(HERE, "..", "boards")
OUT = os.path.join(HERE, "..", "renders", "features")

from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402


def base():
    """A 90 by 90 half: design 14's middle and tuning, a road from the middle to the spawn at the back."""
    with open(os.path.join(BOARDS, "design14.json"), encoding="utf8") as f:
        d14 = json.load(f)
    return {
        "box": {"x": [-45, 44], "z": [0, 89], "floor": 4, "height": 72},
        "road": [[-0.5, 10, -0.5], [6, 10, 10], [3, 11, 20], [-4, 12, 30], [-3, 13, 40], [4, 14, 50], [7, 15, 60],
                 [4, 16, 70], [1, 17, 78], [2, 17, 84]],
        "places": {"middle": [0, 2, 10], "spawn": [3, 82, 17]},
        "middle": d14["middle"],
        "flats": [],
        "band": {"east": [[0, 4, 0], [20, 5, 1], [40, 5, 2], [60, 4, 2], [89, 4, 1]],
                 "west": [[0, 4, 0], [20, 5, 0], [40, 6, 1], [60, 5, 2], [89, 4, 1]]},
        "crests": [],
        "edges": {"east": [[0, 14], [45, 20], [89, 26]], "west": [[0, 14], [45, 22], [89, 28]],
                  "back": [[-45, 30], [0, 24], [44, 28]]},
        "basins": [], "knolls": [], "painted": [],
        "seeds": {"first pass": 11},
        "tuning": dict(d14["tuning"]),
    }


def spawn_flat():
    return {"name": "spawn", "outline": [[-4, 78], [4, 76], [10, 80], [9, 87], [1, 89], [-5, 85]], "base": 17}


def feat_shapes():
    b = base()
    b["name"] = "feat-shapes"
    b["notes"] = ("Flats of different sizes and shapes, each an outline with its frames generated across it: a "
                  "plateau 28 by 40, a long terrace tilted up toward the back, an L, and a small tilted shelf.")
    b["places"]["monument"] = [-28, 52, 21]
    b["flats"] = [
        {"name": "plateau", "notes": "28 by 40, the monument's, 8 over the road beside it",
         "outline": [[-42, 32], [-30, 30], [-15, 34], [-13, 50], [-15, 68], [-28, 72], [-42, 70]], "base": 21},
        {"name": "terrace", "notes": "7 wide, 44 long, rising 4 toward the back",
         "outline": [[16, 34], [23, 33], [29, 55], [30, 77], [23, 78], [22, 56]], "base": 16,
         "tilt": {"toward": [0, -1], "fall": 0.09}},
        {"name": "the L", "notes": "an L, 30 by 26: a long arm along the front and a short one up the east edge",
         "outline": [[12, 3], [42, 3], [42, 29], [33, 29], [33, 13], [12, 13]], "base": 12},
        {"name": "shelf", "notes": "a small shelf, falling 2.5 blocks to the west",
         "outline": [[-36, 8], [-26, 7], [-24, 15], [-35, 17]], "base": 13,
         "tilt": {"toward": [-1, 0], "fall": 0.25}},
        spawn_flat()]
    b["crests"] = [[[52, 96, 34], [42, 88, 30], [36, 84, 27]], [[-52, 92, 34], [-44, 84, 31], [-40, 78, 28]],
                   [[52, 44, 28], [44, 44, 26], [37, 42, 24]]]
    return b


def feat_wall():
    b = base()
    b["name"] = "feat-wall"
    b["notes"] = ("A 20-block wall between a high plateau at 29 and a low basin at 9, west of the road: one steep "
                  "lofted face of 3 blocks run, its ends tapered into the slopes. Relief dramatic.")
    b["relief"] = "dramatic"
    b["road"] = [[-0.5, 10, -0.5], [6, 10, 10], [8, 10, 22], [6, 11, 34], [8, 12, 46], [4, 13, 58], [6, 14, 70],
                 [3, 16, 78], [2, 17, 84]]
    b["places"]["monument"] = [-35, 42, 29]
    b["flats"] = [
        {"name": "basin", "notes": "the low ground at the wall's foot, a block under the road",
         "outline": [[-21, 10], [-6, 14], [-3, 30], [-2, 46], [-5, 64], [-21, 70]], "base": 9},
        {"kind": "wall", "name": "scarp", "notes": "walked north, the high side on its left (west)",
         "line": [[-21, 8], [-22, 24], [-21, 40], [-22, 60], [-21, 80]], "low": 9, "high": 29, "run": 3,
         "taper": 12, "end": 0.25},
        {"name": "high plateau", "notes": "its ends drawn in where the wall comes down",
         "outline": [[-44, 14], [-28, 20], [-26, 32], [-26, 50], [-27, 64], [-44, 72]], "base": 29},
        spawn_flat()]
    b["band"] = {"east": [[0, 4, 0], [20, 5, 1], [40, 5, 2], [60, 4, 2], [89, 4, 1]],
                 "west": [[0, 4, 0], [20, 6, 0], [40, 7, 0], [60, 6, 1], [89, 4, 1]]}
    b["edges"] = {"east": [[0, 14], [45, 20], [89, 26]], "west": [[0, 24], [45, 32], [89, 32]],
                  "back": [[-45, 32], [-20, 24], [0, 22], [44, 28]]}
    b["crests"] = [[[52, 96, 34], [42, 88, 30], [36, 84, 27]], [[52, 44, 28], [44, 44, 26], [37, 42, 24]]]
    return b


def feat_cliffs():
    b = base()
    b["name"] = "feat-cliffs"
    b["notes"] = ("A stepped cliff (risers 4, 3, 2) west of the road along a bent foot line, a stepped butte east of "
                  "it from a centre, and a pit from an outline at the back, each one entry among the flats.")
    b["places"]["monument"] = [-30, 48, 21]
    b["flats"] = [
        {"kind": "cliff", "name": "mesa", "notes": "walked north, rising west: risers 4, 3, 2, the top a rim of 4",
         "line": [[-13, 10], [-16, 26], [-13, 42], [-15, 58], [-19, 72]], "base": 12, "rises": [4, 3, 2],
         "ledges": [1.6, 1.8, 2.0], "top": 2.0},
        {"name": "mesa top", "outline": [[-44, 10], [-23, 10], [-25, 26], [-22, 42], [-24, 58], [-28, 72],
                                         [-44, 74]], "base": 21},
        {"kind": "rings", "name": "butte", "way": "butte", "centre": [26, 28], "radius": [10, 8], "turn": 25,
         "base": 12, "rises": [4, 3, 3], "ledges": [1.6, 1.4], "low": [180, 35, 0.4],
         "notes": "climbed from the road's side, west, where its risers stand at 0.4 of their height"},
        {"kind": "rings", "name": "pit", "way": "pit", "base": 8, "rises": [3, 3, 2], "ledges": [2.0, 2.0, 2.5],
         "outline": [[17, 60], [26, 58], [29, 65], [24, 70], [17, 68]], "low": [180, 30, 0.5],
         "notes": "an outline's pit, walked into from the road, west"},
        spawn_flat()]
    b["crests"] = [[[52, 96, 34], [42, 88, 30], [36, 84, 27]], [[52, 44, 28], [45, 44, 26], [40, 44, 24]]]
    return b


def ground(V):
    """The ground's heights, the markers taken off."""
    a = np.where(np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)), A.AIR, V.a)
    return A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny, a=a).top().astype(int)


def step_map(built, path, title):
    """Every column of the drawn half by its largest step to a neighbour: on a designed face blue (2-3 light,
    4+ deep), stray yellow (2-3), orange (4-5) and red (6+); the path brown, flat ground grey by height."""
    V = built.final()
    h = ground(V)
    land = h >= 0
    d = np.zeros(h.shape, int)
    for di, dk in ((1, 0), (0, 1)):
        a, b = h[di:, dk:], h[:h.shape[0] - di, :h.shape[1] - dk]
        s = np.where((a >= 0) & (b >= 0), np.abs(a - b), 0)
        d[di:, dk:] = np.maximum(d[di:, dk:], s)
        d[:h.shape[0] - di, :h.shape[1] - dk] = np.maximum(d[:h.shape[0] - di, :h.shape[1] - dk], s)
    des = built.designed
    road = (V.a == A.PATH).any(axis=1)
    g = np.clip(90 + 4 * (h - h[land].min()), 60, 230)
    img = np.stack([g, g, g], -1).astype(float)
    img[~land] = (20, 20, 26)
    img[road] = (170, 110, 70)
    for lo, hi, on, off in ((2, 4, (120, 170, 255), (240, 220, 60)), (4, 6, (40, 80, 230), (255, 140, 30)),
                            (6, 999, (20, 40, 170), (220, 30, 30))):
        sel = (d >= lo) & (d < hi) & land & ~road
        img[sel & des] = on
        img[sel & ~des] = off
    s = 6
    nx, nz = h.shape
    im = Image.fromarray(img[::-1].astype(np.uint8)).resize((nz * s, nx * s), Image.NEAREST)
    out = Image.new("RGB", (nz * s, nx * s + 40), (24, 24, 30))
    out.paste(im, (0, 40))
    dr = ImageDraw.Draw(out)
    dr.text((8, 4), f"{title}. Left z {V.z0}, right z {V.z0 + nz - 1}; top east.", fill=(230, 230, 230))
    dr.text((8, 20), "largest step to a neighbour. designed: light blue 2-3, blue 4-5, deep blue 6+; stray: yellow "
            "2-3, orange 4-5, red 6+", fill=(200, 200, 200))
    out.save(path)


def shape_lines(built, V):
    """Each shaped flat as built: a flat's columns inside its outline against its plane, a face's steepest step."""
    from pgmvox.geom.shapes import inside
    from pgmvox.ground import shaped as SH
    bd = built.board
    h = ground(V)
    I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
    d = np.zeros(h.shape, int)
    for di, dk in ((1, 0), (0, 1)):
        s = np.abs(h[di:, dk:] - h[:h.shape[0] - di, :h.shape[1] - dk])
        d[di:, dk:] = np.maximum(d[di:, dk:], s)
        d[:h.shape[0] - di, :h.shape[1] - dk] = np.maximum(d[:h.shape[0] - di, :h.shape[1] - dk], s)
    out = []
    for j, F in enumerate(bd["flats"]):
        if not (F.get("kind") or "outline" in F):
            continue
        ps = SH.pieces(F, np.random.default_rng(F.get("seed", bd["seeds"]["shapes"] + j)))
        nfr = sum(len(ch) for p in ps for ch in p["chains"])
        line = f"{F.get('kind', 'flat')} {F['name']}: {len(ps)} pieces, {nfr} frames"
        for p in ps:
            if p["keep"] is not None:                        # a flat: its columns against its plane
                m = inside(I, K, p["keep"]) & (h >= 0)
                want = np.vectorize(SH.plane(F["base"] if p["name"] == F["name"] else p["chains"][0][0][0][1],
                                             F.get("tilt") if p["name"] == F["name"] else None,
                                             SH.centroid(p["keep"])))(I[m], K[m])
                off = h[m] - np.floor(want + 0.5)
                line += (f"; {p['name']}: {int(m.sum())} columns, {100 * float((np.abs(off) <= 1).mean()):.0f}% "
                         f"within 1 of its plane, heights {int(h[m].min())}..{int(h[m].max())}")
            elif p["designed"]:                              # a face: how steep it came out
                cells = [(x - V.x0, z - V.z0) for ch in p["chains"] for x, z in SH.face_cells(ch)
                         if 0 <= x - V.x0 < V.nx and 0 <= z - V.z0 < V.nz]
                if cells:
                    ii, kk = np.array(cells).T
                    line += f"; {p['name']}: steepest step {int(d[ii, kk].max())}"
        out.append(line)
    return out


def build(b):
    path = os.path.join(BOARDS, f"{b['name']}.json")
    with open(path, "w", encoding="utf8") as f:
        json.dump(b, f, indent=1)
    out = os.path.join(OUT, b["name"])
    os.makedirs(out, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    lines += built.report + SW.closing_lines(built)
    lines += shape_lines(built, built.final())
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{b['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    step_map(built, os.path.join(out, "steps-map.png"), f"{b['name']}, the steps of the drawn half")
    a_, st_, x0, z0 = built.whole()
    ids, dat = SW.blocks_of(a_, st_)
    ids[:, 0, :] = 0
    for corner in ("se", "sw"):                          # a half-turned board looks the same from nw as from se
        p = os.path.join(out, f"iso-{corner}.png")
        RR.iso(ids.astype(np.uint8), dat, x0, z0, p, scale=4, corner=corner, ymin=bd["box"]["floor"])
        RR.trim(p)
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"== {b['name']}")
    print("\n".join(lines))


def main():
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1:] or ["shapes", "wall", "cliffs"]
    boards = {"shapes": feat_shapes, "wall": feat_wall, "cliffs": feat_cliffs}
    for key, make in boards.items():
        if key in which:
            build(copy.deepcopy(make()))


if __name__ == "__main__":
    main()
