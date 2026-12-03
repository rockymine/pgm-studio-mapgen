"""The explorations of the reflection brief, as boards described in data and built by `pgmvox.ground.stepwise`.

    python explore_boards.py            # writes boards/explore-*.json, builds each, renders/explore/<board>/

Each board starts from design 14's file (the small board, Pond) and changes only what the exploration is about:

- **island:** the half board is a polygon turned about 20 degrees off the board's axes, not a rectangle. The first
  pass's frames aim past the outline where it is near, the mesh rises to points pushed 4 blocks past the outline,
  and everything beyond the outline is void.
- **height:** height planned into the layout. West of the road a high plateau stands behind a stepped cliff of 4,
  then 3, then 2 (the author's rule for a cliff); east of it a low meadow lies below the road, with low edges.
- **pit:** a deep, dry, closed basin with stepped sides, laid with the flat areas as rings: a floor, then a riser of
  4, a ledge, 3, a ledge, 2, the rim. On the side facing the road each riser is halved, so the pit can be walked
  into.

Writes for each board: the height-line map of every step, isometric views of both halves joined in stage colours
(pgmvox's renderer), and `checks.txt` with the method's printed checks and the readings this exploration asks for.
"""
from __future__ import annotations

import copy
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.join(HERE, "..", "boards")
OUT = os.path.join(HERE, "..", "renders", "explore")

from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import checks as CK  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.surface.terrain import slope_deg  # noqa: E402


def base():
    with open(os.path.join(BOARDS, "design14.json"), encoding="utf8") as f:
        return json.load(f)


def island():
    b = base()
    b["name"] = "explore-island"
    b["notes"] = ("An island half board: a polygon turned about 20 degrees off the axes, the seam straight along z 0 "
                  "and symmetric round the centre, so the turned copy closes it.")
    b["box"] = {"x": [-40, 39], "z": [0, 81], "floor": 4, "height": 64}
    b["outline"] = [[-26, 0], [26, 0], [34, 14], [37, 34], [29, 56], [13, 74], [-8, 79], [-27, 67], [-38, 45],
                    [-36, 20]]
    b["edges"] = {"outline": [[0, 14], [0.15, 17], [0.3, 22], [0.45, 26], [0.55, 30], [0.7, 30], [0.85, 22],
                              [1, 14]]}
    b["road"] = [[-0.5, 10, -0.5], [6, 10, 8], [10, 11, 18], [5, 12, 27], [-5, 13, 34], [-9, 14, 44],
                 [-3, 15, 52], [-7, 16, 60], [-13, 17, 66], [-15, 17, 70]]
    b["places"] = {"middle": [0, 2, 10], "monument": [18, 44, 16], "spawn": [-15, 70, 18], "camp": [-24, 26, 12]}
    fl = {F["name"]: F for F in b["flats"]}
    fl["spawn"].update(cx=-15, cz=70, turn=-35, base=18)
    fl["monument"].update(cx=18, cz=44, turn=-60, base=16)
    fl["village"].update(cx=-24, cz=26, turn=10, base=12)
    b["flats"] = [fl["spawn"], fl["monument"], fl["village"]]
    b["crests"] = [[[46, 30, 26], [36, 32, 23], [29, 28, 20]],
                   [[30, 74, 30], [21, 66, 27], [15, 62, 24]],
                   [[-50, 44, 28], [-38, 46, 25], [-31, 42, 21]],
                   [[-26, 86, 32], [-20, 76, 29], [-24, 70, 25]]]
    b["basins"] = [{"notes": "the pond", "at": [22, 22], "bed": 7, "radius": 6, "water": 10}]
    b["painted"] = [{"notes": "to the camp", "knots": [[-5, 13, 34], [-12, 12, 31], [-19, 12, 28]]},
                    {"notes": "to the monument", "knots": [[-3, 15, 52], [4, 15, 49], [11, 16, 46]]}]
    return b


def height():
    b = base()
    b["name"] = "explore-height"
    b["notes"] = ("Height planned into the layout: a high plateau west of the road behind a stepped cliff (4, 3, 2), "
                  "a low meadow east of it below the road, the edges high in the west and low in the east.")
    rows = [(0.0, 0), (1.5, 0), (1.8, 4), (4.0, 4), (4.3, 7), (6.5, 7), (6.8, 9), (10.0, 9)]   # (out, rise): a foot first
    frames = []
    for j, (t, dh) in enumerate(rows):
        span = 9.0 + 0.8 * j                                    # each row a little longer: the face rounds off
        end = max(0, dh - 3)                                    # the row's ends lower, so the cliff does not just end
        frames.append([[-t, -span, end], [-t - 0.4 * (dh == 0), 0, dh], [-t, span, end]])
    # one two-frame loft per riser and per ledge, each riser 0.3 wide so no column's centre lands half way up it:
    # a loft through all the rows, or a riser a block wide, rounds the steps into a ramp
    pieces = [dict(name=f"west cliff {j + 1}", cx=-16, cz=28, turn=0, base=14, frames=[f0, f1])
              for j, (f0, f1) in enumerate(zip(frames, frames[1:]))]
    plateau = dict(name="west plateau", notes="the high ground behind the cliff", cx=-28, cz=28, turn=8, base=23,
                   frames=[[[-5, -9, 0], [5, -10, 0]], [[-6, -1, 0], [0, 0, 0], [5, -1, 0]],
                           [[-6, 8, 0], [5, 9, 0]]])
    meadow = dict(name="east meadow", notes="the low ground below the road", cx=19, cz=24, turn=-15, base=8,
                  frames=[[[-6, -6, 0], [6, -7, 0]], [[-8, -1, 0], [0, 0, 0], [7, -1.5, 0]],
                          [[-7, 5, 0], [6, 6, 1]]])
    fl = {F["name"]: F for F in b["flats"]}
    b["flats"] = [fl["spawn"], fl["monument"]] + pieces + [plateau, meadow]
    b["places"] = {k: v for k, v in b["places"].items() if k != "village"}
    b["edges"] = {"east": [[0, 14], [12, 10], [40, 10], [71, 20]], "west": [[0, 14], [14, 25], [40, 26], [71, 28]],
                  "back": [[-30, 30], [0, 26], [29, 20]]}
    b["crests"] = [[[-35, 76, 32], [-27, 66, 28], [-22, 60, 24]]]
    b["basins"] = [{"notes": "a pond in the low meadow's far corner", "at": [20, 42], "bed": 6, "radius": 5,
                    "water": 9}]
    b["painted"] = [{"notes": "down to the meadow", "knots": [[8, 11, 14], [12, 10, 18], [15, 9, 21]]},
                    {"notes": "to the monument, from the road above it", "knots": [[3, 17, 57], [-2, 17, 55.5],
                                                                                    [-7, 16, 53], [-12, 15, 50]]}]
    return b


def ring(r, dh, n=16, notch=None):
    """A closed ring of n clicks; within `notch` (angle, half width, dh) of an angle its rise is that dh instead."""
    pts = []
    for j in range(n + 1):
        a = 2 * math.pi * (j % n) / n
        d = dh
        if notch is not None:
            na, half, ndh = notch
            off = abs((math.degrees(a) - na + 180) % 360 - 180)
            if off <= half:
                d = ndh
        pts.append([round(r * math.cos(a), 2), round(r * math.sin(a), 2), d])
    return pts


def pit():
    b = base()
    b["name"] = "explore-pit"
    b["notes"] = ("A deep dry pit with stepped sides where the pond was: rings laid as flat areas, a floor, risers of "
                  "4, 3 and 2 with ledges between, halved on the side facing the road so it can be walked into.")
    cx, cz, base_y = 17, 29, 6
    toward = math.degrees(math.atan2(0, -1))                   # the road lies west of the pit
    steps = [(5.0, 0, 0), (5.3, 4, 2), (7.8, 4, 2), (8.1, 7, 4), (10.6, 7, 4), (10.9, 9, 5), (12.4, 9, 5)]
    flats = [dict(name="pit floor", cx=cx, cz=cz, turn=0, base=base_y,
                  frames=[[[-5.5, -4, 0], [5.5, -4, 0]], [[-6, 0, 0], [6, 0, 0]], [[-5.5, 4, 0], [5.5, 4, 0]]])]
    for j, ((r0, d0, n0), (r1, d1, n1)) in enumerate(zip(steps, steps[1:])):
        kind = "riser" if d1 != d0 else "ledge"
        flats.append(dict(name=f"pit {kind} {j + 1}", cx=cx, cz=cz, turn=0, base=base_y,
                          fill=False, frames=[ring(r0, d0, notch=(toward, 30, n0)), ring(r1, d1, notch=(toward, 30, n1))]))
    fl = {F["name"]: F for F in b["flats"]}
    b["flats"] = [fl["spawn"], fl["monument"], fl["village"]] + flats
    b["basins"] = []
    b["painted"] = [p for p in b["painted"] if "pond" not in p["notes"]] + [
        {"notes": "down into the pit, by its walked side", "knots": [[6, 15, 44], [8, 14, 38], [8, 12, 31]]}]
    return b


def transect(h, X0, Z0, a, b, n=60):
    """Heights along the line a-b: the steps along it, for reading a cliff or a pit's sides."""
    out = []
    for t in np.linspace(0, 1, n):
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        i, k = int(round(x)) - X0, int(round(z)) - Z0
        if 0 <= i < h.shape[0] and 0 <= k < h.shape[1]:
            if not out or out[-1][0] != (i, k):
                out.append(((i, k), int(h[i, k])))
    ys = [y for _p, y in out]
    steps = [q - p for p, q in zip(ys, ys[1:]) if q != p]
    return ys, steps


def main():
    os.makedirs(OUT, exist_ok=True)
    for make in (island, height, pit):
        b = make()
        path = os.path.join(BOARDS, f"{b['name']}.json")
        with open(path, "w", encoding="utf8") as f:
            json.dump(b, f, indent=1)
        out = os.path.join(OUT, b["name"].replace("explore-", ""))
        os.makedirs(out, exist_ok=True)
        lines = []
        built = SW.build(path, say=lines.append)
        lines += built.report + SW.closing_lines(built)
        bd = built.board
        X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
        V = built.final()
        h = V.top().astype(int)
        land = h >= 0
        deg = slope_deg(np.where(land, h, 0), mask=land)
        road = (V.a == A.PATH).any(axis=1)
        m = land & ~road
        lines.append(f"land columns {int(land.sum())}; ground over 30 degrees {100 * float((deg[m] > 30).mean()):.1f}%, "
                     f"over 45 {100 * float((deg[m] > 45).mean()):.1f}%; heights {int(h[m].min())}..{int(h[m].max())}")
        hows = {}
        for mk in built.shots[2][2]:
            if mk[0] == "frames":
                for hw in mk[2]:
                    hows[hw] = hows.get(hw, 0) + 1
        lines.append("the first pass's frames by how the far click was chosen: "
                     + ", ".join(f"{k} {v}" for k, v in sorted(hows.items())))
        if b["name"] == "explore-island":
            lines.append("the outline: columns inside it " + str(int(land.sum())) + ", outside it void")
        if b["name"] == "explore-height":
            for z in (22, 28, 34):
                ys, st = transect(h, X0, Z0, (-30, z), (-6, z))
                lines.append(f"across the cliff at z {z}, west to east: heights {ys}; steps {st}")
            ys, st = transect(h, X0, Z0, (2, 26), (28, 26))
            lines.append(f"from the road down to the meadow at z 26: heights {ys}; steps {st}")
        if b["name"] == "explore-pit":
            for name, a_, b_ in (("west to east (the walked side first)", (2, 29), (32, 29)),
                                 ("south to north", (17, 14), (17, 44))):
                ys, st = transect(h, X0, Z0, a_, b_)
                lines.append(f"across the pit {name}: heights {ys}; steps {st}")
        for nm, a, marks, _st in built.shots:
            top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{b['name']}, {nm}", marks, X0, Z0,
                    bd["box"]["floor"])
        from pgmvox.read import render as RR
        a_, st_ = built.shots[-1][1], built.shots[-1][3]
        if bd["middle"]:
            a_, st_ = SW.whole(a_, st_)
            z0 = Z0 - built.shots[-1][1].shape[2]
        else:
            z0 = Z0
        ids, dat = SW.blocks_of(a_, st_)
        ids[:, 0, :] = 0
        for corner in ("se", "nw"):
            p = os.path.join(out, f"iso-{corner}.png")
            RR.iso(ids.astype(np.uint8), dat, X0, z0, p, scale=5, corner=corner, ymin=bd["box"]["floor"])
            RR.trim(p)
        with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"== {b['name']}")
        print("\n".join(lines))


if __name__ == "__main__":
    main()
