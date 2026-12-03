"""Large underground spaces on an ordinary composed capture-the-wool half: Fire and Ice's underground at its sizes,
held through the terrain by the stepwise package's space step (`pgmvox.volume.held.HeldSpace`).

    python feature_boards_d.py            # writes boards/feat-underground.json, builds it, renders/features/underground/

- **the board:** a valley at y 28 and a shelf at y 48 behind a 20-block wall, the road climbing the east side from
  the middle at y 24 to the spawn at the shelf's height.
- **the hall:** L-shaped, 26 by 28, 12 clear over its floor at the valley's height, set into the shelf's wall; a
  gate 12 wide and 9 high onto a forecourt.
- **the wool lane:** 14 wide, its arm 27 long from the hall's west door, its floor climbing down from y 28 to y 14
  along it, 13 clear over the walk, its long west side open to the void, an 8 by 8 hole through its floor.
- **the stair:** a spiral 2 wide round a 3 by 3 core in a 7 by 7 well, from the lane's north end at y 14 up 34 to the
  wool room's floor on the shelf.
- **the wool room:** a box on the shelf in the back west corner, two faces on void, its door onto the shelf; the
  lime wool on the stair's core.
- **the second wool:** yellow, kept in the lane itself on its arm, as Fire and Ice keeps its wool on a plinth in
  the lane; each wool captured at its own slot by the spawn.

Writes the height-line map of every step, the iso of both halves in stage colours, the x-ray iso of the spaces
from two corners, cutaways along the lane and across it, and `checks.txt` with the spaces' readings and the closure.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)                     # this checkout's pgmvox before any installed copy
BOARDS = os.path.join(HERE, "..", "boards")
OUT = os.path.join(HERE, "..", "renders", "features", "underground")

from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import boxes as BX  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise import spaces as SP  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402


def rows(z_list, x0, x1, every, dh=0):
    """A flat area's frames over a rectangle: one row of clicks along x at each z, `every` blocks apart."""
    xs = list(range(x0, x1, every)) + [x1]
    return [[[x, z, dh] for x in xs] for z in z_list]


def board():
    return {
        "name": "feat-underground",
        "notes": ("An ordinary composed CTW half with Fire and Ice's underground: a valley at 28, a shelf at 48 behind "
                  "a 20-block wall, a hall set into the wall with its gate on a forecourt, a wool lane under the shelf "
                  "open to the void on the west with a hole in its floor, and a spiral stair up to the wool room."),
        "box": {"x": [-50, 49], "z": [0, 111], "floor": 4, "height": 80},
        "outline": [[-46, 0], [46, 0], [46, 108], [-46, 108]],
        "road": [[-0.5, 24, -0.5], [6, 24, 10], [14, 25, 20], [20, 27, 32], [24, 30, 44], [28, 33, 56],
                 [30, 37, 68], [31, 41, 80], [30, 45, 92], [28, 47, 101]],
        "places": {"middle": [0, 2, 24], "spawn": [31, 101, 47], "wool slot": [22, 103, 47],
                   "wool slot 2": [37, 104, 47]},
        "middle": {"y": 24, "rows": [[[-10, 0, 1], [-6, 0, 0], [0, 0, 0], [6, 0, 0], [10, 0, 1]],
                                     [[-9, 3.5, 1], [-4, 4, 0], [3, 3.5, 0], [8, 3, 1]],
                                     [[-5, 6.5, 0], [4, 6, 0]]]},
        "flats": [
            {"name": "shelf", "notes": "the high ground the wool room stands on, its front the 20-block wall",
             "cx": 0, "cz": 0, "turn": 0, "base": 48,
             "frames": rows([57, 64, 72, 80, 88, 95], -48, 14, 8) + rows([101, 107], -34, 14, 8)},
            {"name": "forecourt", "notes": "the valley floor in front of the hall's gate",
             "cx": 0, "cz": 0, "turn": 0, "base": 28, "frames": rows([38, 44, 50, 56], -30, 12, 7)},
            {"name": "spawn", "cx": 31, "cz": 100, "turn": 0, "base": 47,
             "frames": [[[-8, -6, 0], [0, -7, 0], [7, -6, 0]], [[-9, -1, 0], [0, -1, 0], [8, -1, 0]],
                        [[-9, 4, 0], [0, 4, 0], [8, 4, 0]], [[-8, 8, 0], [7, 8, 0]]]}],
        "band": {"east": [[0, 4, 0], [30, 5, 1], [60, 5, 2], [90, 4, 1], [111, 4, 0]],
                 "west": [[0, 4, 0], [30, 5, 0], [60, 5, 1], [90, 4, 1], [111, 4, 0]]},
        "crests": [[[52, 14, 38], [44, 18, 35], [38, 21, 31]],
                   [[52, 60, 54], [45, 62, 50], [40, 64, 46]],
                   [[-52, 24, 38], [-44, 27, 34], [-37, 30, 31]]],
        "edges": {"outline": [[0, 24], [0.1, 24], [0.2, 27], [0.23, 32], [0.3, 42], [0.4, 46], [0.5, 50], [0.6, 50],
                              [0.73, 50], [0.85, 50], [0.865, 32], [0.95, 28], [1, 24]]},
        "basins": [], "knolls": [], "painted": [],
        "seeds": {"first pass": 11},
        "tuning": {"road_width": 4, "aim_edge": 15.0, "sliver_flat": 5.0, "white": 5.0},
        "boxes": [{
            "name": "wool room", "at": [-41, 102.5], "size": [11, 10, 7], "turn": 180, "floor": 48, "kind": "room",
            "faces": {"front": "open", "back": "void", "left": "open", "right": "void"},
            "doors": [{"face": "front", "at": 0, "width": 3, "height": 3}],
            "wool": {"color": "lime", "image": "magenta", "at": [-41, 102]},
            "blocks": {"floor": [5, 1], "post": [17, 1]},
            "notes": "the front faces the middle (-z) onto the shelf; its back (z 107) and its right (x -46) on the void"}],
        "spaces": [
            {"name": "hall", "kind": "hall", "notes": "L-shaped, set into the shelf's wall, its gate on the forecourt",
             "outline": [[-18, 58], [8, 58], [8, 72], [-4, 72], [-4, 86], [-18, 86]],
             "floor": 28, "height": 12, "cover": 3,
             "openings": [{"kind": "gate", "side": 0, "at": 0, "width": 12, "height": 9, "depth": 3}]},
            {"name": "lane", "kind": "lane",
             "notes": "the wool lane: its arm from the hall's west door, then north under the shelf to the stair",
             "outline": [[-46, 62], [-19, 62], [-19, 76], [-32, 76], [-32, 98], [-46, 98]],
             "floor": {"along": [[-20, 69, 28], [-39, 69, 23], [-39, 97, 14]]}, "height": 13, "cover": 3,
             "openings": [{"kind": "door", "side": 1, "width": 8, "height": 9, "to": "hall"},
                          {"kind": "void", "side": 5},
                          {"kind": "hole", "outline": [[-43, 82], [-35, 82], [-35, 90], [-43, 90]]},
                          {"kind": "door", "side": 4, "at": 2, "width": 5, "height": 5, "to": "stair"}],
             "wool": {"color": "yellow", "image": "light_blue", "slot": "wool slot 2", "at": [-27, 69]}},
            {"name": "stair", "kind": "stair", "notes": "the stair tower to the wool room, Fire and Ice's 2 wide",
             "outline": [[-44, 99], [-37, 99], [-37, 106], [-44, 106]], "from": 14, "to": 48, "width": 2,
             "entry": [0, -1], "into": "wool room"}],
    }


def iso(ids, dat, x0, z0, path, **kw):
    RR.iso(ids.astype(np.uint8), dat, x0, z0, path, **kw)
    RR.trim(path)


def main():
    b = board()
    path = os.path.join(BOARDS, "feat-underground.json")
    with open(path, "w", encoding="utf8") as f:
        json.dump(b, f, indent=1)
    os.makedirs(OUT, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    lines += built.report + SW.closing_lines(built)
    lines += BX.check(built)
    lines += SP.check(built)
    w = OB.world(built)
    O = OB.emit(bd, w)
    O.stamp(w)
    lines += OB.readings(built, w, O)
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(OUT, f"{nm.split()[0]}-map.png"), f"{b['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    iso(w.ids, w.dat, w.x0, w.z0, os.path.join(OUT, "iso-se.png"), scale=3, corner="se", ymin=1)
    iso(w.ids, w.dat, w.x0, w.z0, os.path.join(OUT, "iso-sw.png"), scale=3, corner="sw", ymin=1)
    crop = (-50, 50, 12, 111)                                # the spaces and the wool room, this half
    for corner in ("sw", "ne"):
        iso(w.ids, w.dat, w.x0, w.z0, os.path.join(OUT, f"xray-{corner}.png"), scale=6, corner=corner, box=crop,
            xray=True)
    iso(w.ids, w.dat, w.x0, w.z0, os.path.join(OUT, "near-sw.png"), scale=6, corner="sw", box=crop, ymin=1)
    lane = [(-5, 46), (-5, 69), (-39, 69), (-39, 97), (-41, 102), (-41, 110)]
    RR.cutaway(w, os.path.join(OUT, "cutaway-lane.png"), lane, ymin=1, ymax=64, scale=6,
               title="along the gate, the hall, the lane's arm, the lane and up the stair")
    RR.cutaway(w, os.path.join(OUT, "cutaway-across.png"), [(-50, 86), (-12, 86)], ymin=1, ymax=64, scale=8,
               title="across the lane at z 86: the void side, the hole, the shelf over it")
    with open(os.path.join(OUT, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
