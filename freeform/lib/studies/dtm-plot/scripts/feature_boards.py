"""The four layouts the stepwise package learned, each proved on a small board made from design 14's file.

    python feature_boards.py            # writes boards/feat-*.json, builds each, renders/features/<board>/

- **mirror:** the half mirrored across the seam (`"symmetry": "mirror_z"`) instead of turned; the path crosses the
  seam square to it, at the first knot's x.
- **roads:** a road tree (`"roads"`): the main path from the middle, and a branch from it to each of two monuments.
- **gap:** no middle section; the land begins 9 blocks from the seam (`"gap": 9`), so the halves face each other
  across 18 blocks of void, and the build zone over it is given as `play.rules.Build` areas.
- **gap-edge:** the gap board with an `underside`, so the land facing the void is a cliff with rock tapering under
  it, not a wall standing on the floor.
- **lake:** no middle section; a basin centred on the board's centre, about 30 across, filled from the whole board.
- **quarter:** a quarter turn (`"symmetry": "cw"`) for four teams, the file drawing one square quadrant.

Writes for each board: the height-line map of every step, isometric views of the whole board in stage colours
(`pgmvox.read.render.iso`), and `checks.txt` with the method's checks and the readings the feature asks for.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.join(HERE, "..", "boards")
OUT = os.path.join(HERE, "..", "renders", "features")
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))   # this checkout's pgmvox first

from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.plan.raster import Symmetry  # noqa: E402
from pgmvox.surface.terrain import slope_deg  # noqa: E402


def base():
    with open(os.path.join(BOARDS, "design14.json"), encoding="utf8") as f:
        return json.load(f)


def flats_of(b):
    return {F["name"]: F for F in b["flats"]}


def mirror():
    b = base()
    b["name"] = "feat-mirror"
    b["notes"] = ("Design 14 mirrored across the seam instead of turned: the path crosses the seam square to it at "
                  "x 3, the middle's rows run square to the seam, and the other half is this one mirrored in z.")
    b["symmetry"] = "mirror_z"
    b["road"] = [[3, 10, -0.5]] + b["road"][1:]
    b["middle"] = {"y": 9, "rows": [[[-11, 0, 1], [-6, 0, 0], [0, 0, 0], [5, 0, 0], [9, 0, 1]],
                                    [[-10, 3.5, 1], [-4, 4, 0], [3, 3.5, 0], [7, 3, 1]],
                                    [[-5, 6.5, 0], [4, 6, 0]]]}
    return b


def roads():
    b = base()
    b["name"] = "feat-roads"
    b["notes"] = ("A road tree: the main path from the middle to the spawn, and two branches from it, one to each of "
                  "the team's two monuments, each laid as the main path is and seen by the first pass on both sides.")
    b["roads"] = [{"notes": "the main path", "knots": b.pop("road")},
                  {"notes": "west, to the first monument", "knots": [[-8, 13, 27], [-13, 13, 31], [-17, 14, 35]]},
                  {"notes": "east, to the second monument", "knots": [[6, 15, 44], [11, 15, 41], [16, 15, 39],
                                                                      [20, 16, 39]]}]
    b["places"] = {"middle": [0, 2, 10], "monument": [-19, 37, 14], "monument 2": [21, 38, 16], "spawn": [3, 66, 18],
                   "village": [-20, 17, 12]}
    fl = flats_of(b)
    fl["monument"].update(cx=-20, cz=37, turn=40, base=14)
    m2 = dict(fl["monument"], name="monument 2", cx=22, cz=38, turn=-30, base=16)
    b["flats"] = [fl["spawn"], fl["monument"], m2, fl["village"]]
    b["basins"] = []
    b["crests"] = [c for c in b["crests"] if c[0][1] != 52]       # the east crest stood where monument 2 is
    b["painted"] = [p for p in b["painted"] if "camp" in p["notes"]]
    return b


def gap():
    b = base()
    b["name"] = "feat-gap"
    b["notes"] = ("A void between the halves: no middle section, the land begins 9 blocks from the seam, so the two "
                  "halves face each other across 18 blocks of void; the path starts at the land's edge.")
    b["symmetry"] = "half"
    b["gap"] = 9
    b["middle"] = None
    b["road"] = [[-0.5, 10, 9], [4, 11, 15], [-5, 12, 21]] + b["road"][4:]
    b["places"] = {k: v for k, v in b["places"].items() if k != "middle"}
    fl = flats_of(b)
    fl["village"].update(cx=-21, cz=20)
    b["places"]["village"] = [-20, 20, 12]
    b["edges"] = {"east": [[0, 13], [36, 20], [71, 24]], "west": [[0, 13], [36, 18], [71, 28]],
                  "back": b["edges"]["back"]}
    b["crests"] = [c for c in b["crests"] if c[0][1] != 4]        # the crest at the seam's corner
    return b


def gap_edge():
    b = gap()
    b["name"] = "feat-gap-edge"
    b["notes"] = ("The gap board with its cut edges given an underside: the land facing the void is a cliff 5 blocks "
                  "deep, the rock under it tapering in 0.8 a block, so the edge reads as a cliff over the void and "
                  "not as a block standing on the floor.")
    b["underside"] = {"taper": [5, 0.8], "rough": 1.5, "seed": 9}
    return b


def lake():
    b = base()
    b["name"] = "feat-lake"
    b["notes"] = ("A lake about 30 across in the middle: a basin centred on the board's centre, eased and filled on "
                  "the whole board; no middle section, the path starts at the lake's shore.")
    b["symmetry"] = "half"
    b["middle"] = None
    b["road"] = [[4, 11, 17], [-5, 12, 22]] + b["road"][4:]
    b["places"] = {k: v for k, v in b["places"].items() if k != "middle"}
    b["basins"] = [{"notes": "the lake in the middle, across the seam", "at": [-0.5, -0.5], "bed": 5, "radius": 13,
                    "water": 9}]
    b["crests"] = [c for c in b["crests"] if c[0][1] != 4]
    b["painted"] = [p for p in b["painted"] if "pond" not in p["notes"]]
    return b


def quarter():
    b = base()
    b["name"] = "feat-quarter"
    b["notes"] = ("A quarter-turn board for four teams: the file draws the square quadrant x >= 0, z >= 0, seams "
                  "along both axes; the path runs from the centre to the spawn and on through the centre to the "
                  "opposite team, and the middle is the half-turn middle laid with its quarter turn.")
    b["symmetry"] = "cw"
    b["box"] = {"x": [0, 59], "z": [0, 59], "floor": 4, "height": 64}
    b["road"] = [[-0.5, 10, -0.5], [8, 10, 6], [14, 11, 14], [16, 12, 24], [24, 13, 30], [34, 14, 34],
                 [42, 16, 42], [46, 17, 50]]
    b["middle"] = {"y": 9, "rows": [[[-6, 0, 1], [-3, 0, 0], [0, 0, 0], [3, 0, 0], [6, 0, 1]],
                                    [[-5, 3.5, 1], [-2, 4, 0], [2, 3.5, 0], [5, 3, 1]]]}
    fl = flats_of(b)
    fl["spawn"].update(cx=47, cz=51, turn=45, base=18)
    fl["monument"].update(cx=36, cz=20, turn=10, base=15)
    fl["village"].update(cx=14, cz=36, turn=0, base=13)
    b["flats"] = [fl["spawn"], fl["monument"], fl["village"]]
    b["places"] = {"middle": [0, 0, 10], "monument": [36, 20, 15], "spawn": [47, 51, 18], "village": [14, 36, 13]}
    b["band"] = {"east": [[0, 4, 0], [30, 5, 1], [59, 4, 2]], "west": [[0, 4, 0], [30, 5, 1], [59, 4, 2]]}
    b["crests"] = [[[66, 32, 28], [58, 30, 24], [53, 27, 20]], [[24, 66, 30], [22, 58, 26], [22, 52, 22]]]
    b["edges"] = {"notes": "no west edge: the quadrant's x 0 side is a seam",
                  "east": [[0, 14], [30, 20], [59, 26]], "back": [[0, 14], [30, 20], [59, 26]]}
    b["basins"] = [{"notes": "a pond between the road and the back", "at": [34, 50], "bed": 10, "radius": 5, "water": 13}]
    b["painted"] = []
    return b


def readings(b, built):
    """The feature's own readings on the whole board."""
    lines = []
    a, _st, x0, z0 = built.whole()
    V = A.Volume(x0=x0, z0=z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a)
    h = V.top().astype(int)
    land = h >= 0
    lines.append(f"the whole board: {a.shape[0]} x {a.shape[2]} columns from ({x0}, {z0}), land {int(land.sum())}")
    if built.sym is not None:
        op = built.sym.name
        S = Symmetry(op)
        lines.append(f"the whole board's heights equal their {op} image: {np.array_equal(h, S.image(h))}")
    if b["name"] == "feat-mirror":                          # the same board as mirror_x: laid on its side
        bx = dict(b, symmetry="mirror_x")
        ax, _s, xx, zx = SW.build(SW.load(bx), say=lambda line: None).whole()
        hx = A.Volume(x0=xx, z0=zx, nx=ax.shape[0], nz=ax.shape[2], ny=ax.shape[1], a=ax).top()
        lines.append(f"built as mirror_x: the whole board {ax.shape[0]} x {ax.shape[2]} from ({xx}, {zx}), its heights "
                     f"equal their mirror_x image: {np.array_equal(hx, Symmetry('mirror_x').image(hx))}, and are the "
                     f"mirror_z board's turned a quarter: {np.array_equal(hx, np.rot90(h, 1))}")
    if b["name"] == "feat-roads":
        for r in built.roads:
            c = r["c"]
            L = float(np.sum(np.hypot(np.diff(c[:, 0]), np.diff(c[:, 2]))))
            lines.append(f"{r['name']}: from {c[0, 0]:.1f}, {c[0, 2]:.1f} to {c[-1, 0]:.1f}, {c[-1, 2]:.1f}, "
                         f"{L:.0f} blocks along its line")
        sx, sz, _ = b["places"]["spawn"]
        for nm in ("monument", "monument 2"):
            mx, mz, _ = b["places"][nm]
            lines.append(f"{nm}: {np.hypot(mx - sx, mz - sz):.0f} blocks straight from the spawn; to the enemy's "
                         f"(turned) {nm}, {np.hypot(-1 - mx - sx, -1 - mz - sz):.0f}")
    if b["name"].startswith("feat-gap"):
        g = b["gap"]
        void = ~land[:, (-g - z0):(g - z0)]
        lines.append(f"rows z {-g}..{g - 1}: {int(void.sum())} of {void.size} columns void")
    if b["name"].startswith("feat-gap") and b.get("underside"):    # the cut edge: a cliff, rock tapering under it
        g = b["gap"]
        solid = (a != A.AIR) & (a != A.WATER)
        low = np.where(solid.any(axis=1), np.argmax(solid, axis=1), -1)
        k = g - z0                                           # the land's first row facing the gap, and rows in
        rows = [(n, low[:, k + n][land[:, k + n]]) for n in (0, 4, 8, 12)]
        lines.append("the land facing the gap, its lowest block by rows in from the edge: "
                     + ", ".join(f"{n} in: y {int(np.median(r))} (median), {int(r.min())}..{int(r.max())}"
                                 for n, r in rows))
    if b["name"] == "feat-lake":
        wet = (a == A.WATER).any(axis=1)
        xs, zs = np.nonzero(wet)
        if len(xs):
            lines.append(f"the lake: {int(wet.sum())} columns, x {xs.min() + x0}..{xs.max() + x0} "
                         f"({xs.max() - xs.min() + 1} across), z {zs.min() + z0}..{zs.max() + z0} "
                         f"({zs.max() - zs.min() + 1} across); it crosses the seam: {bool(zs.min() + z0 < 0 <= zs.max() + z0)}")
        else:
            lines.append("the lake: no water")
    return lines


def main():
    os.makedirs(OUT, exist_ok=True)
    for make in (mirror, roads, gap, gap_edge, lake, quarter):
        b = make()
        path = os.path.join(BOARDS, f"{b['name']}.json")
        with open(path, "w", encoding="utf8") as f:
            json.dump(b, f, indent=1)
        out = os.path.join(OUT, b["name"].replace("feat-", ""))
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
        lines.append(f"the drawn half: land columns {int(land.sum())}; ground over 30 degrees "
                     f"{100 * float((deg[m] > 30).mean()):.1f}%, over 45 {100 * float((deg[m] > 45).mean()):.1f}%; "
                     f"heights {int(h[m].min())}..{int(h[m].max())}")
        hows = {}
        for mk in built.shots[2][2]:
            if mk[0] == "frames":
                for hw in mk[2]:
                    hows[hw] = hows.get(hw, 0) + 1
        lines.append("the first pass's frames by how the far click was chosen: "
                     + ", ".join(f"{k} {v}" for k, v in sorted(hows.items())))
        lines += readings(b, built)
        for nm, a, marks, _st in built.shots:
            top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{b['name']}, {nm}", marks, X0, Z0,
                    bd["box"]["floor"])
        from pgmvox.read import render as RR
        a_, st_, x0, z0 = built.whole()
        top_map(a_, os.path.join(out, "whole-map.png"), f"{b['name']}, the whole board", [], x0, z0,
                bd["box"]["floor"])
        ids, dat = SW.blocks_of(a_, st_)
        ids[:, 0, :] = 0
        for corner in ("se", "nw"):
            p = os.path.join(out, f"iso-{corner}.png")
            RR.iso(ids.astype(np.uint8), dat, x0, z0, p, scale=5, corner=corner, ymin=bd["box"]["floor"])
            RR.trim(p)
        with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"== {b['name']}")
        print("\n".join(lines))


if __name__ == "__main__":
    main()
