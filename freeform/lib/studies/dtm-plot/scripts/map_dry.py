"""A dry square destroy-the-monument board with two monuments a team, designed as a map: the roads and the places
laid first, the mesa's and the canyon's stepped cliffs, the stepped buttes and the dry pit as flat areas, the
table mountains fed to the mesh as landforms, the land lofted round them, then read and finished in the dry theme.

    PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_dry.py [round]
                    # round 1, 2, 3 ... (default: the last); writes boards/map-dry-r<n>.json and, for the last
                    # round, boards/map-dry.json, boards/finish/map-dry.json and renders/maps/dry/
                    # (earlier rounds: renders/maps/dry-r<n>/)

The board is one half turned 180 degrees, 144 blocks across and 72 deep, so the whole is a square of 144 facing
its copy across a void gap of 2 x 9 with a build zone over the whole width. Each team's spawn stands in its back
east corner; on the half turn the two spawns are on the square's diagonal, the longest line the board has.

Works round what the package does not do for this board (see maps/DRY.md, "What the package lacked"):
`objectives.world` and `emit` make a gap board whole only with a `middle`; `emit` emits only the place `monument`,
not `monument 2`; the walk readings do not cross the build zone; the finish keeps trees off `monument` only.
"""
from __future__ import annotations

import contextlib
import io
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)
os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")
BOARDS = os.path.join(HERE, "..", "boards")
RENDERS = os.path.join(HERE, "..", "renders", "maps")

from pgmvox.core.orient import turn_world  # noqa: E402
from pgmvox.core.world import World  # noqa: E402
from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.play.objectives import Box, Destroyable  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.read.layout import Reader, monument_room  # noqa: E402
from pgmvox.read.walk import MoveRules  # noqa: E402
from pgmvox.scenery import finish as F  # noqa: E402
from pgmvox.surface import theme as TH  # noqa: E402

LAST = 6
SY = 96


# ---- shapes written as flat areas -------------------------------------------------------------------------------
def _normals(pts):
    """Unit left normals of an open polyline at its vertices (walking along it, the left hand)."""
    p = np.asarray(pts, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return np.column_stack([-d[:, 1], d[:, 0]])


def _resample(pts, step=2.5):
    p = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(2, int(round(s[-1] / step)) + 1)
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])


def stepped(name, line, base, rises=(4, 3, 2), ledge=1.6, ends=(1, 2, 2), riser=0.35, foot=1.2, top=0.0):
    """A stepped cliff along an open foot line, rising on the left of the way the line is walked: a foot strip
    at `base`, then for each rise a riser `riser` deep and a ledge `ledge` wide. The two ends of every row stand
    lower by `ends`, so the cliff rounds off into the slopes beside it. `top` widens the last ledge into a rim.
    Frames are written in world clicks (cx = cz = 0, turn 0). Returns the flat areas."""
    p = _resample(line)
    n = _normals(p)

    def row(off, dh, de):
        q = p + n * off
        out = [[round(float(x), 2), round(float(z), 2), dh] for x, z in q]
        out[0][2], out[-1][2] = de, de
        return out
    flats = [dict(name=f"{name} foot", cx=0, cz=0, turn=0, base=base,
                  frames=[row(-foot, 0, 0), row(0.0, 0, 0)])]
    u, h, he = 0.0, 0, 0
    for j, r in enumerate(rises):
        hn, hen = h + r, he + max(r - ends[j], 1)
        flats.append(dict(name=f"{name} riser {j + 1}", cx=0, cz=0, turn=0, base=base,
                          frames=[row(u, h, he), row(u + riser, hn, hen)]))
        u += riser
        w = ledge + (top if j == len(rises) - 1 else 0.0)
        flats.append(dict(name=f"{name} ledge {j + 1}", cx=0, cz=0, turn=0, base=base,
                          frames=[row(u, hn, hen), row(u + w, hn, hen)]))
        u += w
        h, he = hn, hen
    return flats


def _ring(cx, cz, rx, rz, turn, dh, n=20, low=None):
    a0 = math.radians(turn)
    out = []
    for k in range(n + 1):
        t = 2 * math.pi * k / n
        u, v = rx * math.cos(t), rz * math.sin(t)
        x = cx + u * math.cos(a0) - v * math.sin(a0)
        z = cz + u * math.sin(a0) + v * math.cos(a0)
        h = dh
        if low is not None:                                   # a lowered arc: the way up or in
            a, half, by = low
            dd = abs((math.degrees(t) - a + 180) % 360 - 180)
            if dd < half:
                h = dh * by
        out.append([round(x, 2), round(z, 2), round(h)])
    return out


def butte_rings(name, cx, cz, rx, rz, turn, base, rises=(4, 3, 2), ledge=1.5, riser=0.35, low=None):
    """A stepped butte: rings laid as flat areas from the foot inward and up (risers `riser` deep, ledges `ledge`
    wide), a filled top inside the last ring. `low` (angle, half width, share) lowers an arc of every riser to a
    share of its height: the side the butte is climbed from. The stepped pit's rings, turned outside in."""
    flats, r, h = [], 0.0, 0
    for j, rise in enumerate(rises):
        flats.append(dict(name=f"{name} riser {j + 1}", cx=0, cz=0, turn=0, base=base, fill=False,
                          frames=[_ring(cx, cz, rx - r, rz - r, turn, h, low=low),
                                  _ring(cx, cz, rx - r - riser, rz - r - riser, turn, h + rise, low=low)]))
        r += riser
        h += rise
        if j < len(rises) - 1:
            flats.append(dict(name=f"{name} ledge {j + 1}", cx=0, cz=0, turn=0, base=base, fill=False,
                              frames=[_ring(cx, cz, rx - r, rz - r, turn, h, low=low),
                                      _ring(cx, cz, rx - r - ledge, rz - r - ledge, turn, h, low=low)]))
            r += ledge
    flats.append(dict(name=f"{name} top", cx=0, cz=0, turn=0, base=base + h,
                      frames=[_ring(cx, cz, rx - r, rz - r, turn, 0),
                              _ring(cx, cz, (rx - r) * 0.35, (rz - r) * 0.35, turn, 0, n=8)]))
    return flats


def pit_rings(name, cx, cz, r0, base, rises=(4, 3, 2), ledge=2.5, riser=0.35, low=None):
    """The stepped dry pit (explore-pit's): a floor at `base`, then risers and ledges outward and up."""
    flats = [dict(name=f"{name} floor", cx=cx, cz=cz, turn=0, base=base,
                  frames=[[[-r0 + 0.5, -r0 * 0.7, 0], [r0 - 0.5, -r0 * 0.7, 0]], [[-r0, 0, 0], [r0, 0, 0]],
                          [[-r0 + 0.5, r0 * 0.7, 0], [r0 - 0.5, r0 * 0.7, 0]]])]
    r, h = r0, 0
    for j, rise in enumerate(rises):
        flats.append(dict(name=f"{name} riser {j + 1}", cx=0, cz=0, turn=0, base=base, fill=False,
                          frames=[_ring(cx, cz, r, r, 0, h, low=low), _ring(cx, cz, r + riser, r + riser, 0, h + rise,
                                                                             low=low)]))
        r += riser
        h += rise
        flats.append(dict(name=f"{name} ledge {j + 1}", cx=0, cz=0, turn=0, base=base, fill=False,
                          frames=[_ring(cx, cz, r, r, 0, h, low=low), _ring(cx, cz, r + ledge, r + ledge, 0, h,
                                                                             low=low)]))
        r += ledge
    return flats


def ribbon(name, knots, half):
    """A long flat area along a line of (x, y, z) knots, `half` blocks either side: a canyon's or a wash's bed.
    Frames square to the line at each knot, each at its knot's height."""
    p = np.array([[k[0], k[2]] for k in knots], float)
    n = _normals(p)
    base = min(k[1] for k in knots)
    frames = []
    for (x, y, z), (nx, nz) in zip(knots, n):
        frames.append([[round(x - nx * half, 2), round(z - nz * half, 2), y - base], [x, z, y - base],
                       [round(x + nx * half, 2), round(z + nz * half, 2), y - base]])
    return dict(name=name, cx=0, cz=0, turn=0, base=base, frames=frames)


def disc(name, cx, cz, base, r, turn=0, rim=0):
    """A flat area of radius about r: four frames, the outer rows `rim` higher at their ends."""
    return dict(name=name, cx=cx, cz=cz, turn=turn, base=base, frames=[
        [[-0.6 * r, -r, 0], [0.6 * r, -r, 0]],
        [[-r, -0.4 * r, 0], [0, -0.3 * r, 0], [r, -0.4 * r, 0]],
        [[-r, 0.4 * r, 0], [0, 0.3 * r, 0], [r, 0.4 * r, rim]],
        [[-0.6 * r, r, rim], [0.6 * r, r, rim]]])


# ---- the board, round by round ----------------------------------------------------------------------------------
def board(rnd):
    b = {"name": f"map-dry-r{rnd}",
         "notes": "A dry square DTM board, two monuments a team: half turn, 144 across and 72 deep a half, a void "
                  "gap of 2 x 9 between the teams with a build zone over it; the spawns on the square's diagonal."}
    b["box"] = {"x": [-72, 71], "z": [0, 71], "floor": 4, "height": 64}
    b["symmetry"] = "half"
    b["gap"] = 9
    b["underside"] = {"taper": [5, 0.8], "rough": 1.5, "seed": 9}
    b["edges"] = {"east": [[0, 12], [9, 12], [16, 13], [30, 18], [42, 24], [56, 27], [71, 28]],
                  "west": [[0, 13], [9, 13], [22, 18], [32, 28], [50, 32], [71, 34]],
                  "back": [[-72, 34], [-40, 34], [-24, 30], [-16, 26], [-9, 22], [-3, 26], [10, 27], [40, 27],
                           [71, 28]]}
    b["roads"] = [
        {"notes": "the main path, from the land's edge at the gap through the outpost and up to the spawn",
         "knots": [[-0.5, 12, 9], [4, 12, 15], [10, 13, 21], [17, 14, 26], [25, 14, 31], [32, 16, 35],
                   [38, 19, 40], [43, 21, 45], [48, 23, 50], [52, 25, 55], [55, 26, 58]]},
        {"notes": "east through the outpost's street to the wash monument", "knots": [[25, 14, 31], [31, 14, 27],
                                                                                    [37, 14, 25], [42, 13, 24]]},
        {"notes": "the ramp onto the mesa, to the mesa monument", "knots": [[38, 19, 40], [35, 21, 46],
                                                                           [31, 23, 51], [25, 25, 55],
                                                                           [18, 26, 59]]}]
    b["places"] = {"spawn": [56, 60, 26], "monument": [10, 60, 26], "monument 2": [49, 23, 13]}
    b["flats"] = (
        [disc("spawn", 56, 60, 26, 6, turn=10, rim=1),
         disc("monument", 10, 60, 26, 6.5, turn=-15),
         disc("monument 2", 49, 23, 13, 6.5, turn=20),
         dict(disc("outpost", 31, 23, 14, 7, turn=-15), notes="the waystation's yard where the road meets the wash"),
         ribbon("the wash", [[51, 11, 9], [50, 12, 14], [49, 13, 17]], 5),
         ribbon("the wash, above the monument", [[53, 13, 28], [55, 14, 31], [57, 15, 33]], 3.5),
         ribbon("the canyon", [[-9, 12, 9], [-10, 13, 18], [-10, 15, 30], [-9, 16, 42], [-9, 17, 52],
                               [-9, 18, 62]], 4)]
        + stepped("mesa cliff", [[-3, 71], [-3, 62], [-4, 54], [-2, 48], [4, 44], [13, 42.5], [22, 43.5]], 17)
        + stepped("west mesa cliff", [[-19, 26], [-18, 38], [-17, 50], [-17, 60], [-18, 71]], 15, rises=(5, 4, 3),
                  ledge=1.8)
        + butte_rings("lookout butte", -46, 24, 8, 6.5, 20, 13)
        + butte_rings("east butte", 65, 16, 5.5, 6.5, 0, 14)
        + pit_rings("the pit", 59, 38, 3.5, 9))
    b["band"] = {"east": [[0, 4, 0], [20, 5, 1], [40, 4, 1], [60, 4, 1], [71, 4, 1]],
                 "west": [[0, 4, 0], [20, 5, 1], [40, 4, 1], [60, 4, 1], [71, 4, 1]]}
    b["crests"] = [{"notes": "a stub past the back west corner, at the edge's height: the mesh fails on no crests",
                    "points": [[-80, 79, 34], [-77, 76, 34]]}]
    b["basins"] = []
    b["landforms"] = {"items": [
        {"notes": "the west table mountain: a broad flat top", "op": "butte", "at": [-50, 54], "radius": [14, 9],
         "turn": 10, "top": 33, "cliff": 2, "talus": 5, "jag": 0.12, "seed": 71},
        {"notes": "a small butte on the west mesa's front", "op": "butte", "at": [-62, 32], "radius": 4.5,
         "top": 27, "cliff": 1.5, "talus": 4, "jag": 0.15, "seed": 72},
        {"notes": "a hoodoo by the canyon's mouth", "op": "spire", "at": [-27, 17], "radius": 2.2, "top": 24,
         "taper": 0.6, "jag": 0.1, "seed": 73},
        {"notes": "rolling badlands in the front west", "op": "hill", "at": [-62, 16], "radius": [6, 5],
         "rise": 4, "power": 1.4, "jag": 0.12, "seed": 74},
        {"notes": "a low rise east of the canyon mouth", "op": "hill", "at": [-24, 34], "radius": [5, 7],
         "turn": 20, "rise": 3, "power": 1.6, "jag": 0.12, "seed": 75},
        {"notes": "a table on the spawn plateau's east edge", "op": "butte", "at": [66, 46], "radius": 4,
         "height": 5, "cliff": 1.5, "talus": 3, "jag": 0.12, "seed": 76}]}
    b["knolls"] = []
    b["painted"] = [
        {"notes": "into the canyon, from the main path to the mesa's west foot",
         "knots": [[2, 12, 13], [-4, 12, 15], [-9, 13, 22], [-10, 15, 34], [-9, 16, 46], [-8, 17, 56]]},
        {"notes": "the outpost's lane down to the pit", "knots": [[37, 14, 25], [44, 15, 30], [52, 16, 34]]}]
    b["seeds"] = {"first pass": 11}
    b["tuning"] = {"road_width": 3, "aim_edge": 15.0, "sliver_flat": 5.0, "white": 5.0}
    for r in range(2, rnd + 1):
        ROUNDS[r](b)
    return b


def round2(b):
    """Round 1 held every band (GO4 45 and 49, GO1 3.22 and 3.12, GO2 47 and 62, GO3 105 and 121), so round 2
    fixes what the seam, the step counts and the height table showed, and adds the approach from below. The land's
    front edge stood 14-17 in the west against 11-12 in the east, so the facing edges across the gap differed by
    up to 4: the west edge comes down to 12, the front-west hill moves back from the gap and the wash's mouth
    rises to 12. The front between the gap and the outpost was one flat plain at 12-15, so a low rise goes on it.
    And monument A had no way in from below: a cave runs from a mouth at the canyon's east foot, under the mesa's
    rim, up to a shaft on the mesa top 10 blocks from the monument."""
    b["edges"]["west"] = [[0, 12], [9, 12], [16, 13], [24, 18], [32, 28], [50, 32], [71, 34]]
    b["edges"]["east"] = [[0, 12], [9, 12], [16, 13], [30, 18], [42, 24], [56, 27], [71, 28]]
    lf = b["landforms"]["items"]
    lf[3].update(at=[-58, 26])
    lf.append({"notes": "a low rise between the gap and the outpost: the plain is not one flat", "op": "hill",
               "at": [18, 14], "radius": [8, 4], "turn": 10, "rise": 3, "power": 1.6, "jag": 0.12, "seed": 77})
    for F in b["flats"]:
        if F["name"] == "the wash":
            F.update(ribbon("the wash", [[51, 12, 9], [50, 12, 14], [49, 13, 17]], 5))
    b["caves"] = {
        "headroom": 4, "cover": 3,
        "mouths": {"C1": {"kind": "wall", "at": [-5, 52], "y": 17, "face": [-1, 0.2],
                          "why": "the old working's mouth at the canyon's east foot, under the mesa"},
                   "C2": {"kind": "shaft", "at": [1, 65], "y": 25,
                          "why": "the working's shaft on the mesa top, 10 from the monument"}},
        "passages": {"working": {"mouths": ["C1", "C2"], "amp": 1.2,
                                 "knots": [[-5, 17, 52], [1, 17, 51], [6, 18, 53], [7, 19, 58], [4, 21, 62],
                                           [1, 24, 65]]}}}


def round3(b):
    """Round 2 held the bands again and the cave read clean (rock over its roof least 4, no hole to the sky), but
    the facing edges across the gap still differed by up to 5. The gap side carries no edge points, so the mesh
    there leans on the turned half's buttes across the void: knolls at 12 along the land's first rows hold it.
    The east butte's foot stood on the gap edge (18 there), so it moves back. The pit's top ledge ran to z 50 at
    18 and met the spawn's disc at 26 in a wall of 4-8: it is made smaller and set down by the wash, and the
    second wash ribbon, which ran into it, goes. The ramp onto the mesa left the main path at its steepest and
    stood 5 over the first pass beside it, so it leaves higher up; the mesa's south cliff runs 6 blocks further
    east to meet it."""
    b["knolls"] = [[x, 10, 12] for x in range(-68, 69, 8) if not (-16 <= x <= 4 or 44 <= x <= 58)] + \
                  [[x, 14, 13] for x in range(-66, 69, 12) if not (-16 <= x <= 8 or 40 <= x <= 60)]
    fl = [F for F in b["flats"] if not F["name"].startswith(("east butte", "the pit", "mesa cliff",
                                                             "the wash, above"))]
    fl += stepped("mesa cliff", [[-3, 71], [-3, 62], [-4, 54], [-2, 48], [4, 44], [13, 42.5], [22, 43.5],
                                 [28, 45.5]], 17)
    fl += butte_rings("east butte", 64, 21, 5.5, 6.5, 0, 14)
    fl += pit_rings("the pit", 61, 33, 3, 8, ledge=1.4)
    b["flats"] = fl
    b["roads"][2]["knots"] = [[43, 21, 45], [38, 23, 49], [32, 25, 53], [25, 26, 57], [18, 26, 59]]
    b["painted"][1]["knots"] = [[37, 14, 25], [44, 15, 29], [51, 15, 32]]


def round4(b):
    """Round 3 brought the facing edges to worst 2 and the stray 4+ steps to 4, but with the big pit gone the
    spawn's walk down to the wash monument shortened to 39, under GO4's 40. The spawn moves 2 back and 1 east, its
    road's end with it. The 4 stray steps were the ramp's first pass at 24 meeting the main path's at 19: the ramp
    lofted 5 out and 1 up on its south side, toward the main path, so the ramp takes a band of its own, 3 out and
    level."""
    b["places"]["spawn"] = [57, 62, 26]
    for F in b["flats"]:
        if F["name"] == "spawn":
            F.update(disc("spawn", 57, 62, 26, 6, turn=10, rim=1))
    b["roads"][0]["knots"][-1] = [56, 26, 60]
    b["roads"][2]["band"] = {"east": [[0, 3, 0], [71, 3, 0]], "west": [[0, 3, 0], [71, 3, 0]]}


def round5(b):
    """Round 4 held every band but three of them at their very ends: the wash monument's GO4 40 (band from 40),
    its GO1 4.00 (band to 4) and its GO2 65 (band to 65). The defenders walked straight down the open slope from
    the spawn to the wash in 40. The spawn plateau's south edge becomes a stepped rim of 4, 3 and 1 east of the
    main path, so the way down is the road's switchback or a drop; the table landform that stood on that edge goes.
    The mesa monument moves 2 east toward the ramp's end, so the walk up from the wash is shorter."""
    b["flats"] += stepped("plateau rim", [[51, 47.5], [57, 46], [64, 46], [71, 47]], 18, rises=(4, 3, 1),
                          ledge=1.6, ends=(1, 2, 1))
    b["landforms"]["items"] = [it for it in b["landforms"]["items"] if it["at"] != [66, 46]]
    b["places"]["monument"] = [12, 60, 26]
    for F in b["flats"]:
        if F["name"] == "monument":
            F.update(disc("monument", 12, 60, 26, 6.5, turn=-15))


def round6(b):
    """Round 5's rim did not lengthen the walk down from the spawn, since a walk drops off any edge: the wash
    monument's GO4 read 41, and the rim's foot at 18 stood 4 over the ground at 16 in 17 stray steps. So the wash
    monument itself moves 4 west and 3 south, down the wash toward the gap, with the wash's bed, the street's end and
    the outpost (3 west) moving with it. The ramp onto the mesa now leaves the main path at the outpost's top, at
    (32, 35), and climbs behind a mesa cliff that ends at x 22 again, so the walk from the wash up to the mesa is
    shorter. The rim's foot comes down to 16 with risers of 4, 4 and 2, and it starts 5 blocks east of the main path,
    where it had met the road's side at 22 in steps of 6 and 7."""
    b["places"]["monument 2"] = [45, 20, 13]
    fl = [F for F in b["flats"] if not F["name"].startswith(("monument 2", "outpost", "the wash", "plateau rim",
                                                             "mesa cliff"))]
    fl += [disc("monument 2", 45, 20, 13, 6.5, turn=20),
           dict(disc("outpost", 28, 23, 14, 7, turn=-15), notes="the waystation's yard where the road meets the wash"),
           ribbon("the wash", [[50, 12, 9], [48, 12, 11], [46, 13, 13.5]], 5)]
    fl += stepped("mesa cliff", [[-3, 71], [-3, 62], [-4, 54], [-2, 48], [4, 44], [13, 42.5], [22, 43.5]], 17)
    fl += stepped("plateau rim", [[56, 46], [64, 46], [71, 47]], 16, rises=(4, 4, 2), ledge=1.6, ends=(1, 2, 1))
    b["flats"] = fl
    b["roads"][1]["knots"] = [[25, 14, 31], [30, 14, 27], [35, 14, 23], [38, 13, 21]]
    b["roads"][2]["knots"] = [[32, 16, 35], [30, 19, 41], [27, 22, 46], [23, 25, 52], [19, 26, 58]]
    b["painted"][1]["knots"] = [[35, 14, 23], [42, 14, 28], [51, 15, 32]]


ROUNDS = {2: round2, 3: round3, 4: round4, 5: round5, 6: round6}


# ---- the whole world, the objectives and the readings ------------------------------------------------------------
def restage(built):
    """The first pass along a branch road is named "the first pass, road 2, east ..." and `board.stage_of` reads
    "road" in that name as the path's stage, so a branch's side lofts carry the path's stage and the finish would
    pave them. Every block of the path's stage that is not the path itself, in a column holding no path block, is
    given back to the first pass, in every shot."""
    sid, fid = SW.STAGE_ID["path"], SW.STAGE_ID["first pass"]
    n = 0
    for j, (nm, a, marks, st) in enumerate(built.shots):
        st = st.copy()
        no_path = ~(a == A.PATH).any(axis=1)
        wrong = (st == sid) & (a != A.PATH) & no_path[:, None, :]
        st[wrong] = fid
        n = int(wrong.sum())
        built.shots[j] = (nm, a, marks, st)
    return n


def whole_world(built):
    """Both halves of the gap board: the drawn half and its half-turn image (objectives.world does this only for a
    board with a middle)."""
    h = OB.half_world(built)
    w = World(h.x0, h.z0 - h.sz, h.sx, 2 * h.sz, sy=h.sy)
    w.ids[:, :, h.sz:], w.dat[:, :, h.sz:] = h.ids, h.dat
    turn_world(w, "half", lambda x, z: z >= h.z0)
    return w


def emit(bd, w):
    """The objectives: `objectives.emit` for the spawn and the first monument (given the board with `middle` set,
    so it fans each to the turned half), and the second monument added the same way (emit knows only `monument`)."""
    O = OB.emit(dict(bd, middle=True), w)
    x, z, _y = bd["places"]["monument 2"]
    ys = np.nonzero(w.ids[x - w.x0, :, z - w.z0] == 49)[0]
    if len(ys):
        O.add(Destroyable("red-monument-2", "Red Monument 2", "red-team", Box(x, int(ys.min()), z, x, int(ys.max()), z)))
    return O


def bridged_rules(w, built):
    """The walk with the build zone over the gap bridged, at the land's edge heights."""
    m = np.zeros((w.sx, w.sz), bool)
    for x0, z0, x1, z1 in built.build_zone.areas:
        m[x0 - w.x0:x1 - w.x0 + 1, z0 - w.z0:z1 - w.z0 + 1] = True
    V = built.final()
    h = V.top()
    g = built.board["gap"]
    edge = h[:, g - V.z0]
    edge = edge[edge > built.board["box"]["floor"]]
    return MoveRules(build=(m, (int(edge.min()) + 1, int(edge.max()) + 2))), (int(edge.min()), int(edge.max()))


def readings(built, w, O):
    lines = [f"objectives: {', '.join(type(o).__name__ + ' ' + str(getattr(o, 'id', '')) for o in O.items)}"]
    probs = O.check(w)
    lines.append("objectives' own checks: " + ("none wrong" if not probs else "; ".join(probs)))
    for m in O.of(Destroyable):
        lines.append(monument_room(w, m))
    rules, (lo, hi) = bridged_rules(w, built)
    lines.append(f"walked with the build zone bridged (feet {rules.build[1][0]}..{rules.build[1][1]}; the land's "
                 f"edge at the gap is {lo}..{hi} high)")
    r = Reader(w, O, rules=rules)
    lines += r.dtm()
    sp = O.of(OB.Spawn)
    lines.append(f"spawn to the enemy spawn, bridged: {r.d(sp[0], sp[1])}")
    return lines


DESIGNED = ("cliff", "rim", "butte", "pit", "monument", "spawn", "outpost")


def steps4(built):
    """Where the steps of 4+ stand: on a designed face (a stepped cliff's, a butte's or the pit's risers, a disc's
    rim), on a landform's cliff, or anywhere else (the ones to look at)."""
    bd = built.board
    V = built.final()
    h = V.top().astype(int)
    h[h <= bd["box"]["floor"]] = -1
    marks = np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    from scipy import ndimage as ndi
    from pgmvox.ground.stepwise.flats import flat_frames
    pts = [p for Fl in bd["flats"] if any(k in Fl["name"] for k in DESIGNED) for fr in flat_frames(Fl) for p in fr]
    des = np.zeros(h.shape, bool)
    for x, _y, z in pts:
        i, k = int(round(x)) - V.x0, int(round(z)) - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz:
            des[i, k] = True
    des = ndi.binary_dilation(des, iterations=2)
    lf = np.zeros(h.shape, bool)
    I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
    for it in (bd.get("landforms") or {}).get("items", []):
        if it["op"] in ("butte", "spire"):
            r = it["radius"] if isinstance(it["radius"], (int, float)) else max(it["radius"])
            lf |= np.hypot(I - it["at"][0], K - it["at"][1]) < r + 4
    groups = {"designed": 0, "landform": 0, "elsewhere": []}
    for a, b2, di, dk in ((h[1:], h[:-1], 1, 0), (h[:, 1:], h[:, :-1], 0, 1)):
        for i, k in np.argwhere((np.abs(a - b2) >= 4) & (a >= 0) & (b2 >= 0)):
            if marks[i, k] or marks[i + di, k + dk]:
                continue
            if des[i, k] or des[i + di, k + dk]:
                groups["designed"] += 1
            elif lf[i, k] or lf[i + di, k + dk]:
                groups["landform"] += 1
            else:
                groups["elsewhere"].append((int(i + V.x0), int(k + V.z0), int(abs(a[i, k] - b2[i, k]))))
    e = groups["elsewhere"]
    return (f"steps of 4+ by where they stand: designed faces {groups['designed']}, landform cliffs "
            f"{groups['landform']}, elsewhere {len(e)}" + (f" {e[:12]}" if e else ""))


def steepest(built):
    """The steepest single step on each designed cliff, and the most a landform butte's edge drops in one block:
    how sharp each came out."""
    bd = built.board
    V = built.final()
    h = V.top().astype(int)
    out = []
    I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
    d = np.maximum(np.abs(np.diff(h, axis=0, prepend=h[:1])), np.abs(np.diff(h, axis=1, prepend=h[:, :1])))
    for it in (bd.get("landforms") or {}).get("items", []):
        if it["op"] != "butte":
            continue
        r = it["radius"] if isinstance(it["radius"], (int, float)) else max(it["radius"])
        ring = (np.hypot(I - it["at"][0], K - it["at"][1]) < r + 4) & (h > bd["box"]["floor"])
        if ring.any():
            out.append(f"landform butte at {it['at']}: steepest step {int(d[ring].max())}, top "
                       f"{int(h[ring].max())}, columns of 3+ steps {int((d[ring] >= 3).sum())}")
    return out


def iso(w, path, **kw):
    RR.iso(w.ids.astype(np.uint8), w.dat, w.x0, w.z0, path, **kw)
    RR.trim(path)


# ---- the finish ---------------------------------------------------------------------------------------------------
def finish_plan():
    return {
        "board": "map-dry",
        "notes": "Where map-dry's finish stands: the waystation's four houses round the outpost yard where the "
                 "road from the crossing meets the wash, a thin acacia wood on the west table mountain's lower "
                 "slopes, copses at the canyon mouth, by the pit, under the lookout butte and on the spawn "
                 "plateau's edge, clouds over the long edges. Read off the drawn half (x -72..71, z 0..71).",
        "title": "map-dry finished",
        "seed": 7171,
        "hamlet": {
            "says": "a waystation of four white-plastered houses on the outpost yard, at the ford where the road "
                    "from the crossing meets the wash: a cistern house, a trader's, a stable and a watch house",
            "start": [26, 24],
            "houses": [
                ["cistern", 22.5, 19, 0, 7, 5, 1, 1, "the cistern house on the yard's gap side, its door onto the yard"],
                ["trader", 29, 17.5, 0, 9, 6, 2, 1, "the trader's, the largest, on the yard's gap side, its door onto the yard"],
                ["stable", 17.5, 28, 90, 7, 5, 1, -1, "the stable on the yard's west, door east onto the yard"],
                ["watch", 33, 30.5, 0, 7, 5, 2, -1, "the watch house above the street, looking down the wash, door to the street"]]},
        "forest": {"box": [-66, 36, -24, 70], "slack": [0, 0, 0, 8], "seed": 7171, "clearings": [5],
                   "says": "on the west table mountain's slopes"},
        "copses": [[-20, 14], [-36, 14], [64, 32], [42, 58], [66, 66], [-54, 20], [20, 40]],
        "shore": {"side": "south", "n": 0},
        "knoll": {"margin": 10},
        "keep": {"monument": 12, "spawn": 12, "seam": 12},
        "biomes": {"high_share": 0.75},
        "clouds": {"pad": 24, "spots": [[-70, -40, 84, 0], [70, -10, 86, 1], [-70, 30, 82, 2], [70, 60, 85, 3]]},
        "views": {"ymin": 10, "close": [
            ["near-wash-monument", [14, 9, 71, 50], "nw", 6], ["near-outpost", [12, 9, 50, 38], "ne", 8],
            ["near-mesa-monument", [-14, 34, 34, 71], "ne", 6], ["near-mesa-back", [-14, 34, 34, 71], "sw", 6],
            ["near-canyon", [-34, 9, 6, 71], "ne", 6], ["near-spawn", [36, 36, 71, 71], "nw", 6],
            ["near-lookout", [-72, 9, -24, 40], "ne", 6]]}}


def _keep_off_both(mon2):
    """`finish.keep_off` keeps trunks off the place `monument` only; this keeps them off `monument 2` too."""
    orig = F.keep_off

    def keep_off(m, w, foot, paved, places, keep=None):
        out = orig(m, w, foot, paved, places, keep)
        X, Z = w.grid()
        r = (keep or {}).get("monument", 14)
        near = np.hypot(X - mon2[0], Z - mon2[1])
        m["tree_ok"] &= near > r
        m["monument_ring"] |= near <= 9
        return out
    return orig, keep_off


def finish(built, out):
    bd = built.board
    _n, a, _m, st = next(s for s in built.shots if s[0].startswith("8b"))
    box = bd["box"]
    places = {k: tuple(v) for k, v in bd["places"].items()}
    plan = finish_plan()
    with open(os.path.join(BOARDS, "finish", "map-dry.json"), "w", encoding="utf8") as f:
        json.dump(plan, f, indent=1)
    names = {v: k for k, v in SW.STAGE_ID.items()}
    cols = F.columns(a, st, SW.STAGE_ID)
    orig, patched = _keep_off_both(places["monument 2"])
    orig_dress = F.dress

    def dress(w, m, th, plan, places, rng):
        """The plan's `marker` stands one column over one place; both monuments are stood here, 3 of obsidian with
        3 of air under them, as `stepwise.flats.markers` stands them on the board, before the half is turned."""
        done = orig_dress(w, m, th, plan, places, rng)
        for nm in ("monument", "monument 2"):
            x, z, _ = places[nm]
            y = int(m["top"][x - w.x0, z - w.z0])
            w.ids[x - w.x0, y + 4:y + 7, z - w.z0] = 49
        return done
    F.keep_off, F.dress = patched, dress
    try:
        lines, w, m, done = F.finish(cols, TH.load("dry"), plan, places, box["x"][0], box["z"][0], SY,
                                     "map-dry finished in the dry theme", names, out=out)
    finally:
        F.keep_off, F.dress = orig, orig_dress
    # what stands within 4 of each monument's ground, trees and houses (the cover may)
    X, Z = w.grid()
    cover = (0, 31, 32, 175, 37, 38, 49)                 # air, the cover plants, flowers, the monument itself
    for nm in ("monument", "monument 2"):
        mx, mz, _ = places[nm]
        near = np.hypot(X - mx, Z - mz) <= 11
        tall = []
        for i, k in np.argwhere(near):
            t = int(m["top"][i, k])
            above = w.ids[i, t + 1:, k]
            if (~np.isin(above, cover)).any():
                tall.append((int(X[i, k]), int(Z[i, k])))
        lines.append(f"{nm}: columns within 11 of its centre (its disc and 4 more) with a trunk, a crown or a house "
                     f"over the ground: {len(tall)}" + (f" {tall[:6]}" if tall else ""))
    with open(os.path.join(out, "paint.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    return lines, w


def build(rnd, do_finish=True):
    b = board(rnd)
    names = [f"map-dry-r{rnd}"] + (["map-dry"] if rnd == LAST else [])
    for nm in names:
        with open(os.path.join(BOARDS, f"{nm}.json"), "w", encoding="utf8") as f:
            json.dump(dict(b, name=nm), f, indent=1)
    path = os.path.join(BOARDS, f"map-dry-r{rnd}.json")
    out = os.path.join(RENDERS, "dry" if rnd == LAST else f"dry-r{rnd}")
    os.makedirs(out, exist_ok=True)
    lines = []
    with contextlib.redirect_stdout(io.StringIO()):
        built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    lines += built.report + SW.closing_lines(built)
    lines.append(f"blocks of a branch's first pass given back from the path's stage to the first pass's: "
                 f"{restage(built)}")
    lines.append(steps4(built))
    lines += steepest(built)
    w = whole_world(built)
    O = emit(bd, w)
    O.stamp(w)
    lines += readings(built, w, O)
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    fl = bd["box"]["floor"]
    iso(w, os.path.join(out, "stage-iso-se.png"), scale=3, corner="se", ymin=fl)
    iso(w, os.path.join(out, "stage-iso-sw.png"), scale=3, corner="sw", ymin=fl)
    half = (w.x0, 0, w.x0 + w.sx - 1, w.z0 + w.sz - 1)
    iso(w, os.path.join(out, "stage-half-se.png"), scale=4, corner="se", ymin=fl, box=half)
    for nm in ("monument", "monument 2"):
        x, z, _ = bd["places"][nm]
        iso(w, os.path.join(out, f"stage-near-{nm.replace(' ', '-')}.png"), scale=6, corner="ne", ymin=10,
            box=(x - 20, max(z - 20, 9), x + 20, min(z + 14, 71)))
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"== round {rnd}")
    print("\n".join(lines))
    if do_finish:
        fl_lines, _w = finish(built, out)
        print("\n".join(fl_lines))
    return built, w, O


def main():
    rnd = int(sys.argv[1]) if len(sys.argv) > 1 else LAST
    build(rnd, do_finish="--no-finish" not in sys.argv)


if __name__ == "__main__":
    main()
