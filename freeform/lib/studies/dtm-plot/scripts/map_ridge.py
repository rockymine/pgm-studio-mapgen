"""A designed destroy-the-monument board with big height: a low valley, a shelf 20 over it and a crag 40 over it,
joined by two designed walls of 20 blocks and a stepped cliff, a pre-fitted hall in the front wall whose stair is
the way up from below to the monument, cave mouths in both walls, and flats of clearly different sizes and shapes.

    PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_ridge.py [round] [--bare]
                    # round 1, 2, 3 ... (default: the last); writes boards/map-ridge-r<n>.json and, for the last
                    # round, boards/map-ridge.json, boards/finish/map-ridge.json and renders/maps/ridge/
                    # (earlier rounds: renders/maps/ridge-r<n>/); --bare skips the finish

The board is one half turned 180 degrees round the middle, 120 blocks across and 116 deep, so the whole is 120 by
232. The levels are the valley at 24, the shelf at 44 and the crag at 64, with mountains to the mid 70s behind.

Works round what the package does not do for this board (see maps/RIDGE.md, "What the package lacked"); the
package itself (`freeform/lib/pgmvox/`) is not touched.
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)
sys.path.insert(0, HERE)
os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")
BOARDS = os.path.join(HERE, "..", "boards")
RENDERS = os.path.join(HERE, "..", "renders", "maps")

from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import shaped as SH  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import boxes as BX  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise import spaces as SP  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.scenery import finish as F  # noqa: E402
from pgmvox.surface import theme as TH  # noqa: E402

from feature_boards_c import shape_lines, step_map  # noqa: E402

LAST = 6
SY = 104                      # the volume raised so a spruce on the crag and the clouds fit
V_, S_, H_ = 24, 44, 64       # the valley, the shelf, the crag


# ---- geometry helpers -------------------------------------------------------------------------------------------
def strip(line, d0, d1, step=2.0, ends=(0.0, 0.0)):
    """The polygon between offsets d0 and d1 to the left of a polyline as it is walked (negative: the right), its
    two ends drawn in by `ends` blocks along the line."""
    p = SH.resample(line, step)
    n = SH.normals(p)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    keep = (s >= ends[0]) & (s <= s[-1] - ends[1])
    p, n = p[keep], n[keep]
    a = p + n * d0
    b = p + n * d1
    return [[round(float(x), 1), round(float(z), 1)] for x, z in list(a) + list(b[::-1])]


def offset_line(line, d, step=2.0):
    p = SH.resample(line, step)
    q = p + SH.normals(p) * d
    return [[round(float(x), 1), round(float(z), 1)] for x, z in q]


# ---- the board, round by round ----------------------------------------------------------------------------------
W1 = [[-66, 26], [-48, 27], [-32, 25.5], [-16, 26.5], [-4, 25.5], [10, 24]]          # the front wall, walked east
W2 = [[-58, 40], [-42, 48], [-28, 58], [-15, 68], [0, 74], [14, 78]]                  # the crag wall, walked NE
MON = [-2, 62]
PTS = {}                      # where the monument's approaches arrive from, read by `routes`; set by each round


def board(rnd):
    b = {"name": f"map-ridge-r{rnd}",
         "notes": ("A DTM board with big height: a valley at 24, a shelf at 44 behind a 20-block front wall with a "
                   "hall in it, a crag at 64 behind a second 20-block wall; one monument a team on the shelf, its "
                   "approaches round the open shelf, from the crag above, from the hall's stair below and through "
                   "the village. Half turn, 120 across and 116 deep a half.")}
    b["box"] = {"x": [-60, 59], "z": [0, 115], "floor": 4, "height": 88}
    b["relief"] = "dramatic"
    b["road"] = [[-0.5, 24, -0.5], [8, 24, 10], [18, 25, 20], [28, 28, 30], [36, 32, 40], [38, 36, 50],
                 [34, 40, 60], [28, 44, 68], [26, 46, 78], [28, 50, 86], [31, 53, 92]]
    b["places"] = {"middle": [0, 2, 24], "spawn": [31, 96, 54], "monument": [MON[0], MON[1], S_]}
    b["middle"] = {"y": 24, "rows": [[[-10, 0, 1], [-6, 0, 0], [0, 0, 0], [6, 0, 0], [10, 0, 1]],
                                     [[-9, 3.5, 1], [-4, 4, 0], [3, 3.5, 0], [8, 3, 1]],
                                     [[-5, 6.5, 0], [4, 6, 0]]]}
    b["flats"] = [
        {"name": "forecourt", "notes": "the big valley floor in front of the hall's gate, 60 by 18",
         "outline": [[-54, 9], [-30, 6], [-10, 9], [2, 15], [4, 21], [-10, 23.5], [-30, 23], [-50, 23.5],
                     [-57, 17]], "base": V_},
        {"kind": "wall", "name": "front wall", "notes": "valley to shelf, walked east, the shelf on its left (north)",
         "line": W1, "low": V_, "high": S_, "run": 3, "taper": 10, "end": 0.3},
        {"name": "shelf", "notes": "the monument's plateau, a wedge between the front wall's lip and the crag wall",
         "outline": [[-46, 32], [-30, 31], [-12, 32], [6, 31]] + [[6, 66]] +
                    offset_line(W2, -3)[::-1][2:-3] + [[-50, 38]],
         "base": S_},
        {"kind": "wall", "name": "crag wall", "notes": "shelf to crag, walked north-east, the crag on its left",
         "line": W2, "low": S_, "high": H_, "run": 3, "taper": 10, "end": 0.3},
        {"name": "crag walk", "notes": "a long narrow terrace along the crag wall's top, the way above the monument",
         "outline": strip(W2, 5.5, 12, ends=(10, 8)), "base": H_},
        {"name": "village green", "notes": "an L: the village's ground east of the monument",
         "outline": [[9, 36], [26, 40], [28, 52], [19, 52], [19, 70], [9, 70]], "base": S_ + 1},
        {"name": "lookout", "notes": "a small shelf on the east slope, falling to the east",
         "outline": [[42, 20], [51, 18], [53, 27], [44, 29]], "base": 31, "tilt": {"toward": [1, 0], "fall": 0.25}},
        {"name": "spawn", "outline": [[22, 88], [36, 84], [44, 90], [42, 102], [30, 106], [20, 100]], "base": 54},
        {"kind": "cliff", "name": "south-west cliff", "notes": "the shelf's west end up to the crag, stepped",
         "line": [[-64, 38], [-56, 40], [-50, 43]], "base": S_, "rises": [5, 5, 4, 4, 2], "ledges": 1.4,
         "top": 2.0}]
    b["spaces"] = [
        {"name": "hall", "kind": "hall",
         "notes": "L-shaped, 30 by 22, set into the front wall, its gate on the forecourt, its east arm to the stair",
         "outline": [[-40, 32], [-10, 32], [-10, 54], [-22, 54], [-22, 44], [-40, 44]],
         "floor": V_, "height": 13, "cover": 3,
         "openings": [{"kind": "gate", "side": 0, "at": 0, "width": 14, "height": 10, "depth": 4},
                      {"kind": "door", "side": 2, "at": -0.5, "width": 4, "height": 5, "to": "stair"}]},
        {"name": "stair", "kind": "stair", "notes": "from the hall up 20 into the stair house on the shelf",
         "outline": [[-19, 55], [-12, 55], [-12, 62], [-19, 62]], "from": V_, "to": S_, "width": 2,
         "entry": [0, -1], "into": "stair house"}]
    b["boxes"] = [{"name": "stair house", "at": [-16, 58.5], "size": [11, 10, 6], "turn": 0, "floor": S_,
                   "kind": "room", "faces": {"front": "open", "back": "open", "left": "open", "right": "open"},
                   "doors": [{"face": "right", "at": 0, "width": 3, "height": 3}],
                   "notes": "the stair's head on the shelf, its door east toward the monument"}]
    b["caves"] = {
        "headroom": 4, "cover": 3, "max_slope": 0.5,
        "mouths": {"C1": {"kind": "wall", "at": [-38, 46.5], "y": S_, "face": [0.58, -0.81],
                          "why": "a cleft at the crag wall's foot on the shelf"},
                   "C2": {"kind": "shaft", "at": [-50, 70], "y": H_ + 2,
                          "why": "comes up behind the crag walk"},
                   "C3": {"kind": "wall", "at": [-50, 27], "y": V_, "face": [0, -1],
                          "why": "a mouth in the front wall west of the hall, on the valley"},
                   "C4": {"kind": "shaft", "at": [-47, 38], "y": S_,
                          "why": "comes up on the shelf's west end, under the stepped cliff"}},
        "passages": {"climb": {"mouths": ["C1", "C2"],
                               "knots": [[-38, 44, 46], [-44, 48, 52], [-50, 53, 56], [-55, 57, 62], [-54, 62, 68],
                                         [-50, 66, 70]]},
                     "under": {"mouths": ["C3", "C4"],
                               "knots": [[-50, 24, 27], [-55, 27, 32], [-56, 31, 40], [-52, 35, 45],
                                         [-46, 39, 44], [-47, 44, 38]]}}}
    b["band"] = {"east": [[0, 4, 0], [20, 5, 1], [40, 5, 2], [60, 4, 2], [115, 4, 1]],
                 "west": [[0, 4, 0], [20, 5, 1], [40, 5, 2], [60, 4, 2], [115, 4, 1]]}
    b["crests"] = [{"notes": "the back mountains", "points": [[-70, 100, 76], [-52, 98, 74], [-38, 96, 72]]},
                   {"notes": "the west mountain", "points": [[-70, 64, 70], [-62, 62, 68]]},
                   {"notes": "the east shoulder over the lookout", "points": [[70, 30, 40], [60, 32, 38]]},
                   {"notes": "the east range behind the spawn", "points": [[70, 96, 66], [58, 100, 62]]}]
    b["edges"] = {"east": [[0, 26], [20, 32], [40, 38], [60, 46], [80, 54], [115, 62]],
                  "west": [[0, 30], [20, 40], [40, 58], [60, 66], [115, 72]],
                  "back": [[-60, 74], [-30, 72], [0, 70], [20, 62], [40, 60], [59, 62]]}
    b["landforms"] = {"items": [
        {"notes": "the back ridge over the crag", "op": "ridge", "line": [[-56, 104], [-30, 100], [-6, 98]],
         "half": 10, "rise": 6, "rough": 1.5, "seed": 81},
        {"notes": "the west mountain's shoulder", "op": "ridge", "line": [[-58, 50], [-56, 80]], "half": 6,
         "rise": 5, "rough": 1.2, "seed": 82},
        {"notes": "a knoll on the crag behind the walk", "op": "hill", "at": [-24, 88], "radius": [8, 6],
         "rise": 5, "power": 1.4, "jag": 0.12, "seed": 83},
        {"notes": "the east shoulder", "op": "hill", "at": [52, 48], "radius": [8, 12], "rise": 6, "power": 1.5,
         "jag": 0.12, "seed": 84},
        {"notes": "the hill east of the spawn", "op": "hill", "at": [52, 104], "radius": 8, "rise": 6,
         "power": 1.6, "jag": 0.12, "seed": 85}]}
    b["basins"], b["knolls"], b["painted"] = [], [], []
    b["seeds"] = {"first pass": 11}
    b["tuning"] = {"road_width": 4, "aim_edge": 15.0, "sliver_flat": 5.0, "white": 5.0}
    PTS.clear()
    PTS.update({"the stair house's door": (-10, S_ + 1, 58),
                "the crag walk over it": (-8, H_ + 1, 74), "the village's front": (14, S_ + 2, 40),
                "the cave C4's shaft": (-47, S_ + 1, 38)})
    for r in range(2, rnd + 1):
        ROUNDS[r](b)
    return b


def _shift(pts, dz, dx=0):
    """Points [x, z, ...] or knots [x, y, z] moved; a 2-list is a ground point, a 3-list a knot."""
    out = []
    for q in pts:
        q = list(q)
        if len(q) == 2:
            out.append([q[0] + dx, q[1] + dz])
        else:
            out.append([q[0] + dx, q[1], q[2] + dz])
    return out


def round2(b):
    """Round 1 held GO4 (57) and GO1 (3.07, at its floor) but GO3 read 172 against a band to 150: the monuments
    stood 124 apart in z and the climb onto the shelf is a detour. The front wall, the hall, the stair and its house,
    the shelf, the crag wall and its walk, the stepped cliff and the caves all move 6 toward the middle, and the
    monument 8 forward and 4 east, still 13 off the stair house. The village green's east side stood 10-13 over the
    road in stray steps of 4+ (orange by the green on the step map): the road moves east, the green becomes a
    clearer L, and a stepped bank of 4, 4, 4 is laid between it and the road. The hall's apron is 5 deep, since a
    4-deep one left the wall face's first row standing as a pillar 6 high in front of the gate. The front wall's
    line starts inside the board (31 loft clicks lay more than 2 outside the land), the mouth in it moves onto the
    wall's foot (its way in was not walkable: ground 28 at the mouth), and the lookout moves off the new road."""
    dz = -6
    b["places"]["monument"] = [2, 54, S_]
    w1 = [[-61, 26], [-48, 27], [-32, 25.5], [-16, 26.5], [-4, 25.5], [10, 24]]
    w1 = _shift(w1, dz)
    w2 = _shift(W2, dz)
    fl = {f["name"]: f for f in b["flats"]}
    fl["front wall"]["line"] = w1
    fl["crag wall"]["line"] = w2
    fl["shelf"]["outline"] = ([[-46, 26], [-30, 25], [-12, 26], [6, 25], [7, 40], [14, 41], [14, 60], [12, 66]]
                              + [p for p in offset_line(w2, -3)[::-1] if p[0] < 10][2:-3] + [[-50, 32]])
    fl["crag walk"]["outline"] = strip(w2, 5.5, 12, ends=(10, 8))
    fl["south-west cliff"]["line"] = _shift(fl["south-west cliff"]["line"], dz)
    fl["village green"].update(outline=[[8, 30], [25, 31], [25, 62], [16, 62], [16, 40], [8, 40]],
                               notes="an L: a front arm along the shelf's edge and an east arm back toward the spawn")
    fl["lookout"]["outline"] = [[46, 5], [55, 4], [57, 13], [48, 15]]
    fl["lookout"]["base"] = 29
    i = [f["name"] for f in b["flats"]].index("village green")
    b["flats"].insert(i + 1, {"kind": "cliff", "name": "village bank",
                              "notes": "the green's east side down to the road, walked north, the green on its left",
                              "line": [[31, 26], [32, 38], [31, 50], [29, 58]], "base": 33, "rises": [4, 4, 4],
                              "ledges": 1.5, "top": 1.0})
    b["road"] = [[-0.5, 24, -0.5], [8, 24, 10], [20, 25, 18], [32, 27, 26], [42, 31, 36], [46, 35, 46],
                 [44, 39, 56], [38, 43, 64], [30, 46, 72], [28, 50, 82], [31, 53, 92]]
    for S in b["spaces"]:
        S["outline"] = _shift(S["outline"], dz)
    b["spaces"][0]["openings"][0]["depth"] = 5
    b["boxes"][0]["at"] = [-16, 52.5]
    cv = b["caves"]
    for k, m in cv["mouths"].items():
        m["at"] = [m["at"][0], m["at"][1] + dz]
    cv["mouths"]["C3"]["at"] = [-50, 19.5]
    for P in cv["passages"].values():
        P["knots"] = _shift(P["knots"], dz)
    cv["passages"]["under"]["knots"][0] = [-50, 24, 19.5]
    PTS.update({"the crag walk over it": (-6, H_ + 1, 69), "the village's front": (12, S_ + 2, 35),
                "the cave C4's shaft": (-47, S_ + 1, 32), "the cave C1's mouth": (-36, S_ + 1, 41)})


def round3(b):
    """Round 2 brought GO3 to 158, still over 150, and GO1 fell to 2.79 (170 over 61). The routes read showed why:
    the crossing reached the monument in 111 moves by the hall's stair and 118 without it, and the spawn took 61 to
    its own monument. So the stair moves to the hall's east end, beside its gate, and its house stands just behind
    the front wall's lip, the climb from below starting 15 moves sooner; the hall's arm turns west under the shelf.
    The spawn comes forward and west to (26, 84), so its walk down to the monument is shorter, and the road ends
    there. The monument moves to (0, 50), between the stair house (15 off) and the crag wall (17 off).
    The green's front stood over the valley's east slope in stray steps (the front wall ended at x 10): the front
    wall now runs on east to x 40 under the green's front, and the bank runs north from its end. The road moves out
    to the east edge to clear both, and the lookout, in its way, becomes a small tilted shelf over the forecourt's
    west end."""
    fl = {f["name"]: f for f in b["flats"]}
    fl["front wall"]["line"] = [[-61, 20], [-48, 21], [-32, 19.5], [-16, 20.5], [-4, 19.5], [10, 19], [24, 20.5],
                                [34, 24], [40, 30]]
    fl["village green"]["outline"] = [[8, 26], [26, 27], [28, 62], [18, 62], [18, 38], [8, 38]]
    fl["village bank"]["line"] = [[35, 31], [35, 42], [34, 52], [32, 60]]
    fl["shelf"]["outline"] = [p for p in fl["shelf"]["outline"] if not (6 < p[0] < 15 and 30 < p[1] < 62)]
    fl["shelf"]["outline"] = [[-46, 26], [-30, 25], [-12, 26], [6, 25.5], [6, 40], [16, 40], [16, 60]] + \
        fl["shelf"]["outline"][7:]
    fl["lookout"].update(outline=[[-58, 3], [-50, 2], [-48, 10], [-57, 12]], base=27,
                         tilt={"toward": [1, 0], "fall": 0.3},
                         notes="a small shelf over the forecourt's west end, falling east toward it")
    fl["spawn"]["outline"] = [[16, 76], [30, 72], [38, 78], [36, 90], [24, 94], [14, 88]]
    b["places"]["spawn"] = [26, 84, 54]
    b["places"]["monument"] = [0, 50, S_]
    b["road"] = [[-0.5, 24, -0.5], [8, 24, 10], [22, 25, 13], [36, 27, 17], [46, 30, 25], [50, 34, 37],
                 [49, 38, 49], [44, 42, 59], [38, 46, 67], [31, 51, 75], [27, 53, 81]]
    hall, stair = b["spaces"]
    hall["outline"] = [[-40, 26], [-14, 26], [-14, 40], [-28, 40], [-28, 50], [-40, 50]]
    hall["notes"] = "L-shaped, 26 by 24, set into the front wall, its gate on the forecourt, its arm west under the shelf"
    hall["openings"] = [{"kind": "gate", "side": 0, "at": 0, "width": 14, "height": 10, "depth": 5},
                        {"kind": "door", "side": 1, "at": -3, "width": 4, "height": 5, "to": "stair"}]
    stair.update(outline=[[-13, 27], [-6, 27], [-6, 34], [-13, 34]], entry=[-1, 0])
    b["boxes"][0].update(at=[-10, 30.5], doors=[{"face": "front", "at": 0, "width": 3, "height": 3}],
                         notes="the stair's head just behind the front wall's lip, its door north toward the monument")
    PTS.clear()
    PTS.update({"the stair house's door": (-10, S_ + 1, 37), "the crag walk over it": (-6, H_ + 1, 69),
                "the village's front": (12, S_ + 2, 32), "the cave C4's shaft": (-47, S_ + 1, 32),
                "the cave C1's mouth": (-36, S_ + 1, 41)})


def round4(b):
    """Round 3 held GO3 (144) and GO4 (57), and the stray 4+ fell to 31 with no fault, but GO1 read 2.88 (164 over
    57): the spawn's walk to its monument went round the crag wall's north-east end. The crag wall now ends at x 6,
    and the spawn stands at (16, 82) on a plateau north-east of the monument, its walk down shorter; the road ends
    there. The crag wall's south-west end overlapped the stepped cliff (strays where they met): the wall now starts
    where the cliff ends. The bank's foot at 33 lay under the road's first pass north of z 48 (strays between the
    bank and the road): the bank stops at z 48 and stands from 32."""
    w2 = [[-47, 38], [-36, 46], [-26, 54], [-15, 62], [-4, 67], [6, 70]]
    fl = {f["name"]: f for f in b["flats"]}
    fl["crag wall"]["line"] = w2
    fl["crag walk"]["outline"] = strip(w2, 5.5, 12, ends=(8, 6))
    fl["shelf"]["outline"] = ([[-46, 26], [-30, 25], [-12, 26], [6, 25.5], [6, 40], [16, 40], [16, 60], [6, 64]]
                              + [p for p in offset_line(w2, -3)[::-1] if p[0] < 4][1:-2] + [[-48, 33]])
    fl["south-west cliff"]["line"] = [[-64, 31], [-56, 33], [-49, 36]]
    fl["village bank"].update(line=[[35, 30], [35, 40], [34, 48]], base=32, rises=[4, 4, 5])
    fl["spawn"]["outline"] = [[6, 74], [22, 70], [30, 76], [28, 90], [16, 94], [4, 88]]
    b["places"]["spawn"] = [16, 82, 54]
    b["road"] = [[-0.5, 24, -0.5], [8, 24, 10], [22, 25, 13], [36, 27, 17], [46, 30, 25], [50, 34, 37],
                 [49, 38, 49], [44, 42, 59], [37, 46, 66], [29, 50, 72], [21, 53, 78]]
    cv = b["caves"]
    cv["mouths"]["C1"]["at"] = [-37.4, 43.7]
    k = cv["passages"]["climb"]["knots"]
    k[0], k[1] = [-37.4, 44, 43.7], [-43, 47, 48]
    PTS["the crag walk over it"] = (-12, H_ + 1, 72)
    PTS["the cave C1's mouth"] = (-36, S_ + 1, 42)


def round5(b):
    """Round 4 held every band (GO4 46, GO1 3.70, GO3 143) and left 17 stray steps of 4+ in six places, the largest
    the shaft of cave C4 (10 columns, a hole by design). Two were the crag's north-east end coming down onto the
    spawn plateau in a slope of 10 over 3 blocks: a stepped cliff of 4, 3, 3 now lifts the crag from the spawn's
    west side, a second stepped cliff on the board. The south-west cliff starts inside the board (17 loft clicks
    lay more than 2 outside the land)."""
    fl = {f["name"]: f for f in b["flats"]}
    fl["south-west cliff"]["line"] = [[-61, 31.5], [-56, 33], [-49, 36]]
    i = [f["name"] for f in b["flats"]].index("spawn")
    b["flats"].insert(i + 1, {"kind": "cliff", "name": "spawn cliff",
                              "notes": "the crag's east end over the spawn, walked north, the crag on its left",
                              "line": [[4, 70], [2, 80], [2, 90], [5, 98]], "base": 54, "rises": [4, 3, 3],
                              "ledges": 1.5, "top": 1.5})


def round6(b):
    """Round 5 held every band and left 14 stray steps of 4+ in four places, one a fault of 6 where the south-west
    cliff's rounded end met the crag wall's tapered start. The cliff's ends are no longer lowered, so it meets the
    wall at full height. The cave under the shelf's west end ran 2 blocks from the board's side and showed as a hole
    in the turned half's cut face: its western knots move 3 in. The cutaway through the gate still showed the face's
    first row as a lump 2 high in front of it, so the apron is 6 deep. Finished, the look said the rest: the lone pine stood
    on the stair house's roof, snow lay in pillars beside the trunks, and a cloud hid the far front wall (the
    finish's changes, in `finish`)."""
    fl = {f["name"]: f for f in b["flats"]}
    fl["south-west cliff"]["ends"] = [0, 0, 0, 0, 0]
    k = b["caves"]["passages"]["under"]["knots"]
    b["caves"]["passages"]["under"]["knots"] = [[x + 3 if x < -52 else x, y, z] for x, y, z in k]
    b["spaces"][0]["openings"][0]["depth"] = 6


ROUNDS = {2: round2, 3: round3, 4: round4, 5: round5, 6: round6}


# ---- readings -----------------------------------------------------------------------------------------------------
def ground(V):
    a = np.where(np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)), A.AIR, V.a)
    return A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny, a=a).top().astype(int)


def heights(built):
    """The height profile: each flat's columns' heights, the walls' foot and top read off the ground."""
    bd = built.board
    V = built.final()
    h = ground(V)
    from pgmvox.geom.shapes import inside
    I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
    out = []
    for Fl in bd["flats"]:
        if "outline" in Fl and not Fl.get("kind"):
            m = inside(I + 0.5, K + 0.5, Fl["outline"]) & (h > bd["box"]["floor"])
            if m.any():
                out.append(f"  {Fl['name']}: {int(m.sum())} columns, heights {int(h[m].min())}..{int(h[m].max())}, "
                           f"median {int(np.median(h[m]))}")
        if Fl.get("kind") == "wall":
            lo, hi = [], []
            for (x, z), (nx, nz) in zip(SH.resample(Fl["line"], 2.0), SH.normals(SH.resample(Fl["line"], 2.0))):
                a = (int(round(x - nx * 3)) - V.x0, int(round(z - nz * 3)) - V.z0)
                c = (int(round(x + nx * 7)) - V.x0, int(round(z + nz * 7)) - V.z0)
                if 0 <= a[0] < V.nx and 0 <= a[1] < V.nz and 0 <= c[0] < V.nx and 0 <= c[1] < V.nz:
                    lo.append(h[a]), hi.append(h[c])
            d = np.array(hi) - np.array(lo)
            out.append(f"  {Fl['name']}: foot 3 out median {int(np.median(lo))}, top 7 in median {int(np.median(hi))}"
                       f"; difference across 10 blocks median {int(np.median(d))}, max {int(d.max())}, "
                       f"{int((d >= 18).sum())} of {len(d)} stations 18+")
    land = h > bd["box"]["floor"]
    out.append(f"  the drawn half: lowest ground {int(h[land].min())}, highest {int(h[land].max())}")
    return ["height profile (ground under the markers):"] + out


def strays(built, least=4):
    """Every stray step of `least`+ (off the designed faces, the road and the markers), grouped into places: where
    each group stands and its largest step."""
    from scipy import ndimage as ndi
    V = built.final()
    h = ground(V)
    road = (V.a == A.PATH).any(axis=1)
    des = built.designed
    m = np.zeros(h.shape, bool)
    big = np.zeros(h.shape, int)
    for di, dk in ((1, 0), (0, 1)):
        a, c = h[di:, dk:], h[:h.shape[0] - di, :h.shape[1] - dk]
        d = np.abs(a - c)
        bad = (d >= least) & (a > 4) & (c > 4)
        bad &= ~(des[di:, dk:] | des[:h.shape[0] - di, :h.shape[1] - dk])
        bad &= ~(road[di:, dk:] | road[:h.shape[0] - di, :h.shape[1] - dk])
        for sl in ((slice(di, None), slice(dk, None)), (slice(0, h.shape[0] - di), slice(0, h.shape[1] - dk))):
            m[sl] |= bad
            big[sl] = np.maximum(big[sl], np.where(bad, d, 0))
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    out = []
    for j in range(1, n + 1):
        ii, kk = np.nonzero(lab == j)
        out.append((int(ii.mean()) + V.x0, int(kk.mean()) + V.z0, len(ii), int(big[ii, kk].max())))
    out.sort(key=lambda t: -t[2])
    return [f"stray steps of {least}+ by place (x, z, columns, largest): {len(out)} places " + str(out[:14])]


def surroundings(w, places, r=11):
    """What stands within r of the monument's centre over the ground (its flat and 4+ more), and its float."""
    x, z, _ = places["monument"]
    ids = w.ids
    i, k = x - w.x0, z - w.z0
    col = ids[i, :, k]
    ys = np.nonzero(col == 49)[0]
    if not len(ys):
        return ["monument: no obsidian found"]
    below = col[:ys.min()]
    g = int(np.nonzero(below != 0)[0].max())
    lines = [f"monument at ({x}, {z}): obsidian y {ys.min()}..{ys.max()}, ground {g}, air under it "
             f"{int(ys.min() - g - 1)}"]
    n = 0
    for di in range(-r, r + 1):
        for dk in range(-r, r + 1):
            if math.hypot(di, dk) > r or not (0 <= i + di < ids.shape[0] and 0 <= k + dk < ids.shape[2]):
                continue
            c = ids[i + di, :, k + dk]
            if (di, dk) == (0, 0):
                continue
            if (c[g + 2:] != 0).any() and math.hypot(di, dk) <= 4 + 1.5:
                n += 1
    lines.append(f"  columns within 5.5 of it with anything over its ground + 1: {n}")
    hh = np.array([[int(np.nonzero(ids[i + di, :, k + dk] != 0)[0].max()) if (ids[i + di, :, k + dk] != 0).any()
                    else -1 for dk in range(-6, 7)] for di in range(-6, 7)])
    lines.append(f"  ground within 6: {int(hh.min())}..{int(hh.max())} (its own {g})")
    return lines


def _shut(w, cells):
    from pgmvox.core.world import World
    from pgmvox.core.blocks import B
    s = World(w.x0, w.z0, w.sx, w.sz, sy=w.sy)
    s.ids[:], s.dat[:] = w.ids, w.dat
    for x, y, z in cells:
        for cx, cz in ((x, z), (-1 - x, -1 - z)):
            if s.inside(cx, y, cz):
                s.set(cx, y, cz, B.STONE)
    return s


def routes(built, w, O):
    """The monument's approaches by walking: the crossing to the monument and back, and the same walk with the
    hall's stair shut and with each cave shut, so the moves each route saves show; then the moves from the
    monument to the places its approaches arrive from."""
    from pgmvox.read.layout import Reader
    from pgmvox.ground.stepwise.objectives import Destroyable, Spawn, _ground
    bd = built.board
    mid = bd["places"]["middle"]
    cr = [(x, _ground(w, x, z) + 1, z) for x, z in ((mid[0], mid[1]), (-1 - mid[0], -1 - mid[1]))]
    M = [m for m in O.of(Destroyable) if m.team == "red-team"][0]
    sp = [s for s in O.of(Spawn) if s.team == "red-team"][0]
    r = Reader(w, O, cr)
    lines = ["the monument's approaches (moves, red half):",
             f"  crossing to the monument {r.d('crossing', M)}, the monument to the crossing {r.d(M, 'crossing')}, "
             f"the spawn to the crossing {r.d(sp, 'crossing')}"]
    stair = [S for S in SP.spaces(bd) if S.kind == "stair"]
    shuts = [("the stair shut", set(stair[0].cells()) if stair else set())]
    names = [nm for nm, *_ in built.shots]
    i7a = next(j for j, n in enumerate(names) if n.startswith("7a"))
    i7b = next(j for j, n in enumerate(names) if n.startswith("7b"))
    carved = (built.shots[i7a][1] != A.AIR) & (built.shots[i7b][1] == A.AIR)
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    ii, yy, kk = np.nonzero(carved)
    from pgmvox.ground.stepwise import caves as CV
    cs = CV.courses(bd["caves"], bd["seeds"]["courses"])
    for nm in cs:
        pts = np.array([(x, z) for x, _y, z, *_r in CV.course(cs, nm, 1.0)[0]])
        d = np.min(np.hypot(ii[:, None] + X0 - pts[None, :, 0], kk[:, None] + Z0 - pts[None, :, 1]), axis=1)
        sel = d < 4
        shuts.append((f"cave {nm} shut", {(int(a + X0), int(b), int(c + Z0)) for a, b, c in
                                          zip(ii[sel], yy[sel], kk[sel])}))
    for what, cells in shuts:
        rs = Reader(_shut(w, cells), O, cr)
        lines.append(f"  with {what}: crossing to the monument {rs.d('crossing', M)}, GO3 "
                     f"{rs._near(M, [o for o in O.of(Destroyable) if o.team != M.team])}")
    mx, mz, my = bd["places"]["monument"]
    for nm, p in ROUTE_POINTS(bd):
        lines.append(f"  {nm} {p}: from the monument {r.to(M, p)}, from the crossing {r.to('crossing', p)}, "
                     f"from the spawn {r.to(sp, p)}")
    return lines


def ROUTE_POINTS(bd):
    """Where the monument's approaches arrive from: the stair house's door, the crag walk above it, the village's
    front, the road's arrival on the shelf."""
    pts = [(nm, tuple(p)) for nm, p in PTS.items()]
    return pts


def iso(w, path, **kw):
    RR.iso(w.ids.astype(np.uint8), w.dat, w.x0, w.z0, path, **kw)
    RR.trim(path)


# ---- the finish ---------------------------------------------------------------------------------------------------
RIDGE_PATHS = {
    "says": ("the walks a player makes, painted: from the road along the green to a worn plaza round the monument, "
             "from the stair house's door to the plaza, to both mouths of the caves on the shelf, from the valley's "
             "road to the hall's gate, the cave under's mouth and the lookout, and on the crag from the walk to the "
             "climbing cave's shaft"),
    "width": 3, "max_grade": 0.3, "max_step": 1, "wander": 2.5, "wander_length": 14, "seed": 6565,
    "places": {"the road on the shelf": [38, 64], "the hamlet": [21, 36], "stair house door": [-10, 38],
               "cave climb's mouth": [-34, 40], "cave under's shaft": [-44, 30], "hall gate": [-27, 16],
               "cave under's mouth": [-50, 17], "lookout": [-53, 7], "crag walk": [-12, 72],
               "cave climb's shaft": [-47, 62]},
    "plaza": {"at": "monument", "radius": 9, "rough": 0.35, "level": 1, "seed": 6666, "keep": 4},
    "branches": [["the road to the monument", "the road on the shelf", "monument"],
                 ["the hamlet", "the hamlet", "network"],
                 ["the stair house", "stair house door", "monument"],
                 ["the cave climb", "cave climb's mouth", "network"],
                 ["the cave under's shaft", "cave under's shaft", "network"],
                 ["the hall gate", "hall gate", "network"],
                 ["the cave under", "cave under's mouth", "network"],
                 ["the lookout", "lookout", "network", 2],
                 ["the crag walk", "crag walk", "network"],
                 ["the climbing cave's shaft", "cave climb's shaft", "crag walk", 2]]}
RIDGE_ROCKS = {"gap": 2, "seed": 6800, "items": [
    {"what": "big flat rock", "at": [-40, 12], "brush": {"size": 6, "height": 2, "smoothness": 2, "lie": True},
     "why": "a slab on the forecourt west of the gate, cover on the open valley"},
    {"what": "cluster", "ring": {"centre": [-20, 5], "radius": 4, "angles": [20, 140, 260]},
     "brush": {"size": [2, 3], "smoothness": 2}, "why": "three rounded rocks on the valley, apart"},
    {"what": "mouth rock", "at": [-55, 17], "brush": {"size": 3, "smoothness": 2},
     "why": "beside the cave under's mouth, west"},
    {"what": "mouth rock", "at": [-45, 16], "brush": {"size": 2, "smoothness": 2},
     "why": "beside the cave under's mouth, east"},
    {"what": "mouth rock", "at": [-41, 43], "brush": {"size": 3, "smoothness": 2},
     "why": "beside the cave climb's mouth on the shelf"},
    {"what": "scree", "at": [-6, 17], "brush": {"size": 4, "height": 2, "smoothness": 2, "lie": True},
     "why": "the front wall's foot east of the gate"},
    {"what": "scree", "at": [-36, 16], "brush": {"size": 3, "height": 2, "smoothness": 2, "lie": True},
     "why": "the front wall's foot west of the gate"},
    {"what": "scree", "at": [-24, 51], "brush": {"size": 4, "height": 2, "smoothness": 2, "lie": True},
     "why": "the crag wall's foot on the shelf"},
    {"what": "rounded rock", "at": [-30, 92], "brush": {"size": 4, "smoothness": 3},
     "why": "on the crag behind the walk"},
    {"what": "rounded rock", "at": [44, 100], "brush": {"size": 3, "smoothness": 3},
     "why": "on the hill east of the spawn"}]}


def finish_plan():
    return {
        "board": "map-ridge",
        "notes": ("Where map-ridge's finish stands: a quarrymen's hamlet of five houses round the L-shaped green east "
                  "of the monument, on paths from the green's corner; a spruce forest over the crag behind the crag "
                  "walk, the cover an attacker crosses from the climbing cave's shaft to the walk above the "
                  "monument; copses on the east slope, by the lookout, on the west mountain and the east hill; a "
                  "lone pine on the most prominent knoll; snow on the back mountains above 67. Read off the drawn "
                  "half (x -60..59, z 0..115)."),
        "title": "map-ridge finished, temperate with snow on the peaks",
        "seed": 6464,
        "hamlet": {
            "says": ("a quarrymen's hamlet of five houses round the L-shaped green east of the monument: the "
                     "quarry office and the mason's on the front arm, a smithy, the long house and a cottage on the "
                     "east arm, the walls they cut standing over them"),
            "start": [21, 36],
            "houses": [
                ["quarry office", 13, 29.5, 0, 7, 5, 1, 1, "on the front arm's south edge, door north onto the green"],
                ["mason", 22, 29.5, 0, 7, 5, 2, 1, "beside it, two storeys, door north onto the green"],
                ["smithy", 25, 41, 90, 7, 5, 1, 1, "on the east arm's east edge, door west onto the green"],
                ["long house", 25.5, 51, 90, 9, 6, 2, 1, "the largest, on the east arm, door west onto the green"],
                ["cottage", 20, 60, 0, 7, 5, 1, -1, "at the east arm's north end, door south down the green"]]},
        "forest": {"box": [-58, 70, -6, 112], "slack": [4, 0, 0, 4], "seed": 6464, "clearings": [5, 4],
                   "says": "over the crag behind the crag walk"},
        "copses": [[44, 8], [54, 44], [-52, 18], [-56, 56], [52, 104], [40, 92]],
        "buildings": {"stair house": "gatehouse"},
        "interiors": {"hall": "hall", "stair": "sober"},
        "shore": {"side": "south", "n": 0},
        "knoll": {"margin": 10},
        "keep": {"monument": 12, "spawn": 12, "seam": 10},
        "biomes": {"high_above": 58},
        "clouds": {"pad": 24, "clear": 20,
                   "spots": [[-70, -80, 94, 0], [70, -20, 96, 1], [-70, 60, 92, 2], [70, 100, 95, 3]]},
        "paths": RIDGE_PATHS,
        "rocks": RIDGE_ROCKS,
        "views": {"ymin": 10, "close": [
            ["gate", [-52, 2, 6, 44], "nw", 7], ["gate-ne", [-52, 2, 6, 44], "ne", 7],
            ["monument", [-26, 26, 28, 72], "ne", 6], ["monument-se", [-26, 26, 28, 72], "se", 6],
            ["village", [0, 20, 40, 70], "ne", 7], ["crag", [-60, 28, 10, 90], "ne", 5],
            ["spawn", [-4, 58, 40, 104], "nw", 6], ["valley", [-60, 0, 59, 40], "nw", 4]]}}


SNOW_LINE = 67


def snow(w, m, sn, done, seed=2121):
    """The snowy theme's smooth snow (`terrain.smooth_snow`) over the land above the line, laid after the trees as
    `finish.snow` lays it, but off every column within 2 of a trunk or a crown and at most a block deep: the smoothing
    reads the crowns' tops as ground, and beside a trunk it stood snow in pillars up to the canopy."""
    from scipy import ndimage as ndi
    from pgmvox.geom import noise
    from pgmvox.surface import terrain as T
    tree = np.isin(w.ids, (17, 18, 161, 162)).any(axis=1)
    walked = m["road"] | m["small"] | done["paved"]
    bend = noise.fbm((w.sx, w.sz), sn.get("bend_cell", 14), 2, seed=seed)
    land = m["has"] & ~m["wet"]
    mask = land & (m["top"] + sn.get("bend", 4) * bend >= SNOW_LINE) & ~walked & ~ndi.binary_dilation(tree, iterations=2)
    n = T.smooth_snow(w, smoothness=sn["smoothness"], mask=mask, on=sn["on"], added=sn["added"],
                      jitter=sn["jitter"], max_depth=1, seed=seed)
    return dict(columns=n, crowns=0, line=float(SNOW_LINE))


def finish(built, out):
    """The board finished by `pgmvox.scenery.finish`'s pieces in its order, in the temperate theme with the snowy
    theme's snow laid on the back mountains above SNOW_LINE (a share of the land's heights, as the theme reads it);
    the held box built as a gatehouse and the hall and the stair dressed (`volume.dress`), each claimed in the
    provenance before the paths and the paint, the stair opened through its floor again before the dressing."""
    import finish_hybrid as FH
    from pgmvox.volume.held import HeldBox
    os.makedirs(out, exist_ok=True)
    bd = built.board
    box = bd["box"]
    from pgmvox.core import provenance as PV
    a, st, carved = FH.shot_8b(built)
    places = {k: tuple(v) for k, v in bd["places"].items()}
    plan = finish_plan()
    with open(os.path.join(BOARDS, "finish", "map-ridge.json"), "w", encoding="utf8") as f:
        json.dump(plan, f, indent=1)
    names = {v: k for k, v in SW.STAGE_ID.items()}
    th = TH.load("temperate")
    rock_lines = ["rocks laid on the finish's copy of step 8b (stepwise's place_rocks, the board untouched):"]
    rock_lines += FH.rocks(built, a, st, carved, plan["rocks"], plan["rocks"]["seed"])
    x0, z0 = box["x"][0], box["z"][0]
    cols = F.columns(a, st, SW.STAGE_ID, origin=(x0, z0))
    cols["prov"].claim_cells([places["monument"][:2]], PV.STRUCTURE, "destroyable", "monument")
    FH.claim_held(cols["prov"], bd, plan)                    # the gatehouse, the hall's gate, the stair: before paint
    cols, paths = F.lay_paths(cols, plan, places, x0, z0, keep=FH.held_mask(bd, cols["has"].shape, x0, z0))
    FH.record_underground(cols["routes"], bd)
    top0 = cols["top"].copy()
    ids, dat, m = F.paint(cols, th)
    land = m["has"]
    share = float((m["top"][land] < SNOW_LINE).mean())
    sn = dict(TH.load("snowy")["snow"], above=round(share, 3), crowns=0,
              on=tuple(TH.block(n)[0] for n in ("GRASS", "DIRT", "STONE", "COBBLE")))
    w = F.world(ids, dat, box["x"][0], box["z"][0], SY + 20)  # the clouds 20 over the peaks at 79 fit
    F.ends_at_stamps(m)
    # the stair house built as a gatehouse over the stair, the hall and the stair dressed, each in the claims
    # `claim_held` made before the paths were found
    lines = FH.boxes(w, bd, plan, m["prov"]) + FH.interiors(w, bd, plan, m["prov"])
    rng = np.random.default_rng(plan["seed"])
    held = [HeldBox(b_) for b_ in bd["boxes"]]
    orig = F.keep_off

    def keep_off(m_, w_, foot, paved, places_, keep=None):
        """`finish.keep_off`, and no trunk on or within 3 of a held box (a box is not a flat area to it)."""
        out_ = orig(m_, w_, foot, paved, places_, keep)
        for hb in held:
            m_["tree_ok"][max(hb.x0 - 3 - w_.x0, 0):hb.x1 + 4 - w_.x0, max(hb.z0 - 3 - w_.z0, 0):hb.z1 + 4 - w_.z0] = False
        return out_
    F.keep_off = keep_off
    try:
        done = F.dress(w, m, th, plan, places, rng)
    finally:
        F.keep_off = orig
    done["snow"] = snow(w, m, sn, done)
    x, z, _ = places["monument"]
    y = int(m["top"][x - w.x0, z - w.z0])
    w.ids[x - w.x0, y + 4:y + 7, z - w.z0] = 49              # the monument, as the board's markers stand it
    wi, wdt, wb = F.half_turn(w)
    sky_w, pad, cl = F.sky(w, wi, wdt, plan, th, m)
    lines = F.report(m, th, plan, done, cl, names, plan["title"]) + lines + rock_lines
    _p, least = F.cloud_floor(plan, m["top"], m["has"])
    lines.append(f"clouds: every base at least {plan['clouds']['clear']} over the highest ground "
                 f"({int(m['top'][m['has']].max())}), so at y {least} or over")
    roofs = np.zeros(m["has"].shape, bool)
    for h in done["houses"]:
        roofs |= h.get("roof", roofs)
    planned = cols["small"] | cols["worn"] | done["paved"]
    lines += paths["lines"] + F.paint_lines(w, m, th, planned, roofs) + m["routes"].lines(m["prov"]) \
        + m["paint"].lines()
    mx, mz = places["monument"][:2]
    X_, Z_ = w.grid()
    ring = (np.hypot(X_ - mx, Z_ - mz) <= 4) & ~((X_ == mx) & (Z_ == mz))
    hm = w.heightmap()
    lines.append(f"monument: columns within 4 of it whose ground changed height in the finish: "
                 f"{int((ring & (hm != top0)).sum())} of {int(ring.sum())}; the plaza round it "
                 f"{int(cols['worn'].sum())} columns")
    lines.append(f"snow: the snowy theme's smoothing, above y {SNOW_LINE} (the {share:.3f} share of the land's heights), "
                 f"on grass, dirt, stone and cobble, off 2 round every tree, at most a block deep, none on crowns")
    lines.append("each house's floor and its rise under the footprint: " + ", ".join(
        f"{h['name']} {h['floor']} (rise {h['rise']})" for h in done["houses"]))
    X, Z = w.grid()
    cover = (0, 31, 32, 175, 37, 38, 49, 78)
    near = np.hypot(X - x, Z - z) <= 4 + 3
    tall = [(int(X[i, k]), int(Z[i, k])) for i, k in np.argwhere(near)
            if (~np.isin(w.ids[i, int(m["top"][i, k]) + 1:, k], cover)).any()]
    lines.append(f"monument: columns within 7 of its centre (its 3 x 3 and 4 more) with a trunk, a crown, a house or "
                 f"a rock over the ground: {len(tall)}" + (f" {tall[:6]}" if tall else ""))
    t = [(px, pz) for px, pz, _c, _n in done["woods"]["placed"]]
    dist = sorted(int(math.hypot(px - x, pz - z)) for px, pz in t)
    lines.append(f"the nearest trunks to the monument: {dist[:4]}; houses: " + ", ".join(
        f"{h['name']} {int(math.hypot(h['at'][0] - x, h['at'][1] - z))}" for h in done["houses"]))
    F.pictures(out, w, sky_w, pad, wi, wdt, wb, th, plan, done["woods"]["forest"])
    RR.cutaway(w, os.path.join(out, "cutaway-north.png"), [(-25, 0), (-25, 115)], ymin=10, ymax=96, scale=6,
               title="finished, north along x -25: valley 24, the gate and hall, shelf 44, crag wall, crag 64")
    RR.cutaway(w, os.path.join(out, "cutaway-stair.png"), [(-27, 10), (-27, 36), (-10, 30), (-10, 44), (0, 50)],
               ymin=14, ymax=60, scale=8, title="finished: the gate, the hall, the stair, its house, the monument")
    interior_views(w, out)
    with open(os.path.join(out, "paint.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def interior_views(w, out):
    """The dressed hall and stair seen with their ceilings taken off, and the stair house from two corners."""
    iso(w, os.path.join(out, "open-hall-sw.png"), scale=9, corner="sw", box=(-41, 25, -5, 51), ymin=23, ymax=37)
    iso(w, os.path.join(out, "open-hall-ne.png"), scale=9, corner="ne", box=(-41, 25, -5, 51), ymin=23, ymax=37)
    iso(w, os.path.join(out, "xray-hall-se.png"), scale=7, corner="se", box=(-46, 14, 0, 56), ymax=50, xray=True)
    iso(w, os.path.join(out, "stair-house-ne.png"), scale=10, corner="ne", box=(-20, 20, 0, 42), ymin=36)
    iso(w, os.path.join(out, "stair-house-sw.png"), scale=10, corner="sw", box=(-20, 20, 0, 42), ymin=36)
    RR.cutaway(w, os.path.join(out, "cutaway-hall-wall.png"), [(-39, 27), (-39, 49)], ymin=20, ymax=42, scale=14,
               title="finished: along the hall's west arm at x -39, a block in from its wall")


# ---- one round ----------------------------------------------------------------------------------------------------
def build(rnd, do_finish=True):
    b = board(rnd)
    names = [f"map-ridge-r{rnd}"] + (["map-ridge"] if rnd == LAST else [])
    for nm in names:
        with open(os.path.join(BOARDS, f"{nm}.json"), "w", encoding="utf8") as f:
            json.dump(dict(b, name=nm), f, indent=1)
    path = os.path.join(BOARDS, f"map-ridge-r{rnd}.json")
    out = os.path.join(RENDERS, "ridge" if rnd == LAST else f"ridge-r{rnd}")
    os.makedirs(out, exist_ok=True)
    lines = []
    with contextlib.redirect_stdout(io.StringIO()):
        built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0, fl = bd["box"]["x"][0], bd["box"]["z"][0], bd["box"]["floor"]
    lines += built.report + SW.closing_lines(built)
    lines += shape_lines(built, built.final())
    lines += strays(built)
    lines += heights(built)
    lines += BX.check(built)
    lines += SP.check(built)
    w = OB.world(built)
    O = OB.emit(bd, w)
    O.stamp(w)
    lines += OB.readings(built, w, O)
    lines += surroundings(w, bd["places"])
    lines += routes(built, w, O)
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", marks, X0, Z0, fl)
    for stem, title, a, marks in built.maps:
        top_map(a, os.path.join(out, f"{stem}.png"), f"{bd['name']}, {title}", marks, X0, Z0, fl)
    step_map(built, os.path.join(out, "steps-map.png"), f"{bd['name']}, the steps of the drawn half")
    iso(w, os.path.join(out, "stage-iso-se.png"), scale=3, corner="se", ymin=fl)
    iso(w, os.path.join(out, "stage-iso-sw.png"), scale=3, corner="sw", ymin=fl)
    half = (w.x0, 0, w.x0 + w.sx - 1, w.z0 + w.sz - 1)
    iso(w, os.path.join(out, "stage-half-se.png"), scale=4, corner="se", ymin=fl, box=half)
    iso(w, os.path.join(out, "stage-half-sw.png"), scale=4, corner="sw", ymin=fl, box=half)
    crop = (-46, 14, 0, 56)                                   # the hall, the stair and the stair house
    iso(w, os.path.join(out, "xray-hall-se.png"), scale=7, corner="se", box=crop, xray=True)
    iso(w, os.path.join(out, "xray-hall-sw.png"), scale=7, corner="sw", box=crop, xray=True)
    m = bd["places"]["monument"]
    iso(w, os.path.join(out, "stage-near-monument.png"), scale=7, corner="se", ymin=20,
        box=(m[0] - 24, m[1] - 20, m[0] + 24, m[1] + 22))
    RR.cutaway(w, os.path.join(out, "cutaway-north.png"), [(-25, 0), (-25, 115)], ymin=10, ymax=84, scale=6,
               title="north along x -25: the valley, the hall's gate in the front wall, the hall, the shelf, "
                     "the crag wall, the crag and the back")
    RR.cutaway(w, os.path.join(out, "cutaway-monument.png"), [(-2, 0), (-2, 62), (-30, 100)], ymin=10, ymax=84,
               scale=6, title="from the middle north to the monument, then north-west up over the crag wall")
    RR.cutaway(w, os.path.join(out, "cutaway-stair.png"), [(-27, 10), (-27, 36), (-10, 30), (-10, 44), (0, 50)],
               ymin=14, ymax=60, scale=8, title="in through the gate, across the hall, up the stair into its "
                                                "house, out to the monument")
    RR.cutaway(w, os.path.join(out, "cutaway-hall-long.png"), [(-44, 34), (-10, 34)], ymin=14, ymax=60, scale=8,
               title="the hall along z 34, west to east: the hall 13 clear, the stair well at its east end")
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"== round {rnd}")
    print("\n".join(lines))
    if do_finish:
        print("\n".join(finish(built, os.path.join(out, "finished"))))
    return built, w, O


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rnd = int(args[0]) if args else LAST
    build(rnd, do_finish="--bare" not in sys.argv)


if __name__ == "__main__":
    main()
