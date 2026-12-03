"""A snowy destroy-the-monument map with a large lake across the middle, designed as a map: the paths, the causeway,
the flat areas, the stepped cliff and the stepped pit laid first, the mountains fed to the mesh as landforms, then
read, then finished in the snowy theme.

    PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_snow.py [round]
        # round 1, 2, 3 ... (default: the last); writes boards/map-snow-r<n>.json and, for the last round,
        # boards/map-snow.json, renders/maps/snow/ (earlier rounds: renders/maps/snow-r<n>/); the finish plan is
        # boards/finish/map-snow.json and its pictures go to <renders>/finish/

One half turned 180 degrees, one monument a team. The lake is two basins either side of the centre, each the turned
copy of the other, with a lobe each (round 6), so the water lies across the whole middle but for a causeway 12
blocks wide that carries the main path over it: the land, never the water, joins the teams. Each basin is listed
with its turned copy, because the mesh keeps only the drawn half's points and turns them. No world is written and
textured.py is not run; the board's own finish steps are `pgmvox.scenery.finish`'s, called in its order.
"""
from __future__ import annotations

import copy
import json
import os
import sys

import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)
sys.path.insert(0, HERE)
os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")
BOARDS = os.path.join(HERE, "..", "boards")
RENDERS = os.path.join(HERE, "..", "renders", "maps")

from pgmvox.core.blocks import B  # noqa: E402
from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.play.objectives import Destroyable, Spawn  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.read.layout import Reader  # noqa: E402
from pgmvox.read.walk import MoveRules  # noqa: E402
from pgmvox.scenery import finish as F  # noqa: E402
from pgmvox.surface import theme as TH  # noqa: E402

from explore_boards import ring  # noqa: E402  a closed ring of clicks with a notch (the stepped pit's)
from map_hybrid import cliff, disc  # noqa: E402  the stepped cliff and a flat disc, as the hybrid map wrote them

LAST = 8
SY = 100


# ---- the board, round by round ----------------------------------------------------------------------------------
def pit(name, cx, cz, base, toward, scale=1.0):
    """The stepped pit of explore-pit: a floor, risers of 4, 3 and 2 with ledges between, each halved on the side
    facing `toward` (degrees, x east, z south) so it can be walked into."""
    steps = [(5.0, 0, 0), (5.3, 4, 2), (7.8, 4, 2), (8.1, 7, 4), (10.6, 7, 4), (10.9, 9, 5), (12.4, 9, 5)]
    s = scale
    out = [dict(name=f"{name} floor", cx=cx, cz=cz, turn=0, base=base,
                frames=[[[-5.5 * s, -4 * s, 0], [5.5 * s, -4 * s, 0]], [[-6 * s, 0, 0], [6 * s, 0, 0]],
                        [[-5.5 * s, 4 * s, 0], [5.5 * s, 4 * s, 0]]])]
    for j, ((r0, d0, n0), (r1, d1, n1)) in enumerate(zip(steps, steps[1:])):
        kind = "riser" if d1 != d0 else "ledge"
        out.append(dict(name=f"{name} {kind} {j + 1}", cx=cx, cz=cz, turn=0, base=base, fill=False,
                        frames=[ring(r0 * s, d0, notch=(toward, 30, n0)), ring(r1 * s, d1, notch=(toward, 30, n1))]))
    return out


def board(rnd):
    b = {"name": f"map-snow-r{rnd}",
         "notes": "A snowy DTM half, half turn, one monument a team; a lake across the middle cut by a causeway."}
    b["box"] = {"x": [-47, 46], "z": [0, 117], "floor": 4, "height": 64}
    b["symmetry"] = "half"
    b["road"] = [[-0.5, 11, -0.5], [1, 11, 10], [-3, 12, 20], [-6, 14, 30], [-3, 15, 40], [3, 17, 50],
                 [2, 19, 60], [-4, 21, 70], [-8, 23, 80], [-6, 25, 90], [-2, 27, 98], [-4, 28, 103]]
    b["places"] = {"middle": [0, 3, 12], "monument": [14, 64, 19], "spawn": [-4, 106, 28]}
    b["middle"] = {"y": 11, "notes": "the causeway: 12 across, the lake either side of it",
                   "rows": [[[-6, 0, 0], [0, 0, 0], [6, 0, 0]], [[-6, 4, 0], [6, 4, 0]], [[-5, 8, 0], [5, 8, 0]]]}
    cl, u_top, h_top = cliff(-16, 48, 16, 12)
    b["flats"] = [disc("spawn", -4, 106, 28, 6, turn=10, rim=1),
                  disc("monument", 14, 64, 19, 7, turn=-20),
                  dict(disc("hamlet", 26, 22, 12, 8, turn=5), notes="the fishing hamlet's green, on the lake shore")]
    b["flats"] += cl + [dict(name="west plateau", notes="the high ground over the stepped cliff",
                             cx=-16 + u_top - 5, cz=48, turn=0, base=16 + h_top,
                             frames=[[[4.5, -12, 0], [-4.5, -12, 0]], [[5, 0, 0], [-5, 0, 0]],
                                     [[4.5, 12, 0], [-4.5, 12, 0]]])]
    b["flats"] += pit("pit", 27, 46, 9, 180, scale=0.9)
    b["band"] = {"east": [[0, 3, 0], [20, 5, 1], [40, 5, 1], [60, 5, 2], [80, 5, 2], [100, 5, 1], [117, 4, 1]],
                 "west": [[0, 3, 0], [20, 5, 1], [40, 4, 1], [60, 4, 2], [80, 5, 2], [100, 5, 1], [117, 4, 1]]}
    b["crests"] = [
        {"notes": "0 the west lake's shore mountain", "points": [[-58, 6, 32], [-48, 10, 27], [-41, 14, 22]]},
        {"notes": "1 the east lake's shore mountain", "points": [[58, 6, 32], [48, 10, 27], [41, 14, 22]]},
        {"notes": "2 the west range behind the plateau", "points": [[-58, 52, 44], [-48, 50, 38], [-40, 52, 33]]},
        {"notes": "3 the back west peak", "points": [[-58, 100, 50], [-46, 98, 44], [-36, 96, 38]]},
        {"notes": "4 the east range over the forest", "points": [[58, 78, 44], [48, 80, 38], [40, 84, 32]]},
        {"notes": "5 the back east peak", "points": [[56, 124, 50], [46, 116, 44], [38, 110, 38]]}]
    b["edges"] = {"east": [[0, 24], [14, 22], [30, 18], [50, 24], [80, 34], [117, 40]],
                  "west": [[0, 24], [14, 24], [40, 30], [60, 36], [90, 42], [117, 46]],
                  "back": [[-47, 46], [0, 40], [46, 40]]}
    b["basins"] = [{"notes": "the west half of the lake", "at": [-23, -0.5], "bed": 5, "radius": 14, "water": 10},
                   {"notes": "the east half of the lake, the turned copy", "at": [22, -0.5], "bed": 5, "radius": 14,
                    "water": 10}]
    b["landforms"] = {"notes": "ridges on every crest, a shoulder over the monument to bridge from, a knoll",
                      "fade": [3, 10], "seam": [4, 12], "every": 2, "clear": 1.2, "items": [
                          {"op": "ridge", "crest": 0, "half": 10, "rise": [12, 4], "power": 2.0, "wander": 3,
                           "rough": 2.0, "rough_seed": 77},
                          {"op": "ridge", "crest": 1, "half": 10, "rise": [12, 4], "power": 2.0, "wander": 3,
                           "rough": 2.0, "rough_seed": 78},
                          {"op": "ridge", "crest": 2, "half": 12, "rise": [16, 6], "power": 2.0, "wander": 4,
                           "rough": 2.5, "rough_seed": 79},
                          {"op": "ridge", "crest": 3, "half": 13, "rise": [20, 7], "power": 1.4, "wander": 4,
                           "rough": 2.5, "rough_seed": 80},
                          {"op": "ridge", "crest": 4, "half": 12, "rise": [16, 6], "power": 2.0, "wander": 4,
                           "rough": 2.5, "rough_seed": 81},
                          {"op": "ridge", "crest": 5, "half": 12, "rise": [18, 6], "power": 1.2, "wander": 4,
                           "rough": 2.5, "rough_seed": 82},
                          {"notes": "the shoulder north-east of the monument: a flat top to bridge from",
                           "op": "hill", "at": [27, 82], "radius": [8, 6], "turn": 20, "rise": 7, "power": 3.0,
                           "jag": 0.1, "seed": 60},
                          {"notes": "a knoll on the back west slope", "op": "hill", "at": [-26, 84],
                           "radius": [7, 5], "turn": -30, "rise": 6, "power": 1.0, "jag": 0.12, "seed": 61}]}
    b["knolls"] = []
    b["painted"] = [
        {"notes": "to the hamlet", "knots": [[0, 11, 13], [8, 12, 17], [15, 12, 20], [20, 12, 22]]},
        {"notes": "to the monument, from the road", "knots": [[2, 19, 61], [5, 19, 63], [8, 19, 64]]},
        {"notes": "down into the pit, by its walked side", "knots": [[-2, 15, 42], [5, 14, 45], [12, 12, 46]]}]
    b["seeds"] = {"first pass": 11}
    b["tuning"] = {"road_width": 4, "aim_edge": 20.0, "sliver_flat": 6.0, "white": 6.0}
    for r in range(2, rnd + 1):
        ROUNDS[r](b)
    return b


def round2(b):
    """Round 1 held every band (GO4 48, GO1 3.54, GO3 128) and the water joined nobody, but the lake was 1,344
    columns, about 6% of the board, and the mountains stood as white knobs on the edges over a long valley. So the lake
    grows to radius 18 (its bowl's easing reaching z 25, so the hamlet's green moves back to z 30), the edges and the
    crests rise 6 to 10, and a second stepped cliff (4-3-2) lifts a high shelf west of the road behind the plateau,
    between it and the back west peak."""
    for bs, x in zip(b["basins"], (-25, 24)):
        bs.update(at=[x, -0.5], radius=18)
    hm = next(Fl for Fl in b["flats"] if Fl["name"] == "hamlet")
    hm.update(cx=27, cz=30)
    b["edges"] = {"east": [[0, 28], [14, 26], [34, 22], [50, 30], [80, 42], [117, 48]],
                  "west": [[0, 28], [14, 30], [40, 36], [60, 44], [90, 50], [117, 54]],
                  "back": [[-47, 54], [0, 46], [46, 48]]}
    b["crests"][0]["points"] = [[-58, 4, 38], [-48, 10, 32], [-42, 16, 26]]
    b["crests"][1]["points"] = [[58, 4, 38], [48, 10, 32], [42, 16, 26]]
    b["crests"][2]["points"] = [[-58, 52, 52], [-48, 50, 46], [-40, 52, 38]]
    b["crests"][3]["points"] = [[-58, 102, 58], [-46, 100, 52], [-34, 98, 44]]
    b["crests"][4]["points"] = [[58, 78, 52], [48, 80, 46], [40, 84, 38]]
    b["crests"][5]["points"] = [[56, 124, 58], [46, 116, 52], [36, 110, 44]]
    cl2, u2, h2 = cliff(-17, 80, 22, 8)
    for Fl in cl2:
        Fl["name"] = Fl["name"].replace("west cliff", "west cliff, upper")
    b["flats"] += cl2 + [dict(name="west shelf", notes="the high shelf over the upper cliff", cx=-17 + u2 - 4,
                              cz=80, turn=0, base=22 + h2,
                              frames=[[[3.5, -8, 0], [-3.5, -8, 0]], [[4, 0, 0], [-4, 0, 0]],
                                      [[3.5, 8, 0], [-3.5, 8, 0]]])]
    b["painted"][0]["knots"] = [[0, 11, 13], [8, 12, 19], [15, 12, 25], [21, 12, 29]]


def bend(flats, prefix, bow, turn):
    """A cliff written by `cliff()` bowed and turned: its middle click on every row pushed `bow` blocks out (toward
    the low side) and the whole turned `turn` degrees, so it reads as a hillside's edge rather than a ruled wall."""
    for Fl in flats:
        if Fl["name"].startswith(prefix):
            Fl["turn"] = turn
            for fr in Fl["frames"]:
                fr[1][0] += bow


def round3(b):
    """Round 2 read every band (GO4 46, GO1 3.70, GO3 128) with 2,054 columns of water, but the finish showed the
    lake as two round ponds, the hamlet's houses standing in the water where the green had been, the forest's box on
    ground too steep for a trunk (4 trees in 307 columns), and the two cliffs and their tops as ruled rectangles. So
    the lake grows to radius 20, the green moves to (24, 30) and the pit to (31, 51) clear of it, the east range
    starts further out, and each cliff is bowed and turned and its top made a rounded shape."""
    for bs, x in zip(b["basins"], (-26, 25)):
        bs.update(at=[x, -0.5], radius=20)
    fl = {Fl["name"]: Fl for Fl in b["flats"]}
    fl["hamlet"].update(cx=24, cz=30)
    fl["hamlet"]["frames"] = disc("hamlet", 24, 30, 12, 7, turn=5)["frames"]
    b["flats"] = [Fl for Fl in b["flats"] if not Fl["name"].startswith("pit")] + pit("pit", 31, 51, 9, 180, 0.9)
    b["painted"][0]["knots"] = [[0, 11, 13], [6, 12, 20], [12, 12, 26], [18, 12, 29]]
    b["painted"][2]["knots"] = [[-3, 16, 46], [6, 15, 49], [14, 14, 51], [20, 12, 51]]
    b["crests"][4]["points"] = [[58, 82, 50], [49, 84, 44], [42, 88, 36]]
    bend(b["flats"], "west cliff, upper", 1.8, 12)
    bend([Fl for Fl in b["flats"] if not Fl["name"].startswith("west cliff, upper")], "west cliff", 2.5, -8)
    fl["west plateau"]["frames"] = [[[3.0, -12, 0], [-1, -13, 0], [-4.5, -11, 0]], [[5, -4, 0], [-5, -5, 0]],
                                    [[5.5, 4, 0], [-5, 5, 0]], [[3.5, 12, 0], [-1, 13.5, 0], [-4, 11, 0]]]
    fl["west plateau"]["turn"] = -8
    fl["west shelf"]["frames"] = [[[2.5, -8, 0], [-3.5, -7, 0]], [[4, -1, 0], [-4, 0, 0]],
                                  [[3, 7, 0], [0, 8.5, 0], [-3.5, 6, 0]]]
    fl["west shelf"]["turn"] = 12


def round4(b):
    """Round 3 read every band (GO4 49, GO1 3.47, GO3 128) and 2,394 columns of water, but 25 stray steps of 4+
    stood where the lake's bowl met the end of the east shore mountain (one of 10 at (43, 14)), and the finish
    planted only 10 trees in a forest of 638 columns: the east range climbed 30 blocks in 25, past the 40 degrees a
    trunk may stand on. So the two lake-shore mountains end at the board's edge, the east range is lower and further
    back with its edge eased, and the ground between the monument and the range becomes a long slope a forest can
    stand on."""
    b["crests"][0]["points"] = [[-60, 2, 36], [-52, 8, 32], [-47, 13, 28]]
    b["crests"][1]["points"] = [[60, 2, 36], [52, 8, 32], [47, 13, 28]]
    b["crests"][4]["points"] = [[60, 88, 44], [52, 90, 38], [46, 92, 33]]
    b["edges"]["east"] = [[0, 28], [14, 26], [34, 22], [50, 25], [70, 28], [90, 34], [117, 46]]
    lf = b["landforms"]["items"]
    lf[4].update(half=10, rise=[10, 4])
    lf[6].update(at=[29, 82], rise=6)


def round5(b):
    """Round 4 cut the stray steps of 4+ from 25 to 11 (all but one where the lake meets the mountain at the board's
    east edge) and every band still held, but the forest was 837 columns with 13 trees, two thirds of design 16's,
    and design 16's was already called too thin. The east range drops again and its edge eases, so the slope from the
    monument's level to the back east corner is a long one under 40 degrees: the forest's ground."""
    b["crests"][4]["points"] = [[60, 88, 40], [52, 90, 34], [47, 92, 30]]
    b["edges"]["east"] = [[0, 28], [14, 26], [34, 22], [50, 24], [70, 26], [90, 30], [117, 40]]
    b["landforms"]["items"][4].update(half=9, rise=[8, 3])


def round6(b):
    """Round 5's forest held 30 trees in 1,591 columns once the board set the trees' roles, and every band held, but
    the lake still read as two round ponds of 1,263 columns a half either side of the causeway. So the water rises a
    block to 11 and the causeway with it to 12, and a lobe on each lake's landward side, toward its team's own
    plateau, makes the shore an irregular one."""
    for bs in b["basins"]:
        bs["water"] = 11
    b["basins"] += [{"notes": "the west lake's lobe toward the plateau", "at": [-30, 16], "bed": 6, "radius": 8,
                     "water": 11},
                    {"notes": "its turned copy, the east lake's lobe on the far side", "at": [29, -17], "bed": 6,
                     "radius": 8, "water": 11}]
    b["middle"]["y"] = 12
    b["places"]["middle"][2] = 13
    b["road"][1][1] = 12


def round7(b):
    """Round 6 made the water 3,062 columns with every band holding, but the rise to 11 left the hamlet's green one
    block over the lake and the boathouse's floor a block under it (the finish sites each house at the median ground
    under it). The green rises to 13 and the path to it with it."""
    fl = {Fl["name"]: Fl for Fl in b["flats"]}
    fl["hamlet"]["base"] = 13
    b["painted"][0]["knots"] = [[0, 12, 13], [6, 12, 20], [12, 13, 26], [18, 13, 29]]


def round8(b):
    """Round 7 put every house two or three blocks over the water and held every band; 11 of the 13 stray steps of
    4+ still stood where the lake's east end meets the shore mountain against the board's edge, a face of 4 and 5
    over 8 columns. The two lake-shore mountains come down 6 and their edges with them, so the shore climbs out of
    the water instead of standing up from it."""
    b["crests"][0]["points"] = [[-60, 4, 30], [-52, 10, 26], [-47, 16, 22]]
    b["crests"][1]["points"] = [[60, 4, 30], [52, 10, 26], [47, 16, 22]]
    for side in ("east", "west"):
        e = dict((z, y) for z, y in b["edges"][side])
        e[0], e[14] = 22, 22
        b["edges"][side] = [[z, y] for z, y in sorted(e.items())]
    for j in (0, 1):
        b["landforms"]["items"][j].update(rise=[10, 4])


ROUNDS = {2: round2, 3: round3, 4: round4, 5: round5, 6: round6, 7: round7, 8: round8}


# ---- the readings -----------------------------------------------------------------------------------------------
def steps4(built):
    """Where the steps of 4+ stand: the stepped cliff and the pit (risers of 4 are their design), a lake's shore,
    or anywhere else (the ones to look at)."""
    bd = built.board
    V = built.final()
    h = V.top().astype(int)
    h[h <= bd["box"]["floor"]] = -1
    marks = np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    cl = [Fl for Fl in bd["flats"] if Fl["name"].startswith("west cliff")]
    zs = [Fl["cz"] + p[1] for Fl in cl for fr in Fl["frames"] for p in fr]
    xs = [Fl["cx"] + p[0] for Fl in cl for fr in Fl["frames"] for p in fr]
    pits = [(Fl["cx"], Fl["cz"]) for Fl in bd["flats"] if Fl["name"].endswith("floor")]
    groups = {"cliff": 0, "pit": 0, "elsewhere": []}
    for a, b2, di, dk in ((h[1:], h[:-1], 1, 0), (h[:, 1:], h[:, :-1], 0, 1)):
        for i, k in np.argwhere((np.abs(a - b2) >= 4) & (a >= 0) & (b2 >= 0)):
            x, z = i + V.x0, k + V.z0
            if marks[i, k] or marks[i + di, k + dk]:
                continue
            if min(xs) - 1 <= x <= max(xs) + 1 and min(zs) - 1 <= z <= max(zs) + 1:
                groups["cliff"] += 1
            elif any(np.hypot(x - px, z - pz) < 13 for px, pz in pits):
                groups["pit"] += 1
            else:
                groups["elsewhere"].append((int(x), int(z), int(abs(a[i, k] - b2[i, k]))))
    e = groups["elsewhere"]
    return (f"steps of 4+ by where they stand: the stepped cliff {groups['cliff']}, the pit {groups['pit']}, "
            f"elsewhere {len(e)}" + (f" {e[:14]}" if e else ""))


def lake_lines(built, w):
    """The lake on the whole board: its columns and bodies, its extent, the causeway's land across the middle rows,
    and how near the water comes to the main path's line (and its turned copy)."""
    wet = (w.ids == B.WATER).any(axis=1)
    lab, n = ndi.label(wet)
    sizes = sorted([int((lab == j).sum()) for j in range(1, n + 1)], reverse=True)
    X, Z = np.meshgrid(np.arange(w.sx) + w.x0, np.arange(w.sz) + w.z0, indexing="ij")
    span = f"x {X[wet].min()}..{X[wet].max()}, z {Z[wet].min()}..{Z[wet].max()}" if wet.any() else "none"
    d = ndi.distance_transform_edt(~wet)
    near = []
    for x, _y, z in built.road_c[::3]:
        for sx, sz in ((x, z), (-1 - x, -1 - z)):
            i, k = int(round(sx)) - w.x0, int(round(sz)) - w.z0
            if 0 <= i < w.sx and 0 <= k < w.sz:
                near.append(d[i, k])
    ci = -w.x0
    land = [int((~wet[ci - 16:ci + 16, z - w.z0]).sum()) for z in (-1, 0, 1)]
    return [f"water: {int(wet.sum())} columns on the whole board in {n} bodies {sizes[:4]}, {span}; the causeway's "
            f"land across rows z -1..1 within 16 of the centre: {land} columns; the main path's line at least "
            f"{min(near):.1f} from the water"]


def dry_world(w):
    """The world with every wet column cut to nothing, so a walk cannot swim: water then joins nobody."""
    d = copy.deepcopy(w)
    wet = (d.ids == B.WATER).any(axis=1)
    d.ids[wet[:, None, :].repeat(d.sy, axis=1)] = B.AIR
    return d


def readings(built, w, O):
    lines = OB.readings(built, w, O)
    mid = built.board["places"]["middle"]
    crossing = [(x, OB._ground(w, x, z) + 1, z) for x, z in ((mid[0], mid[1]), (-1 - mid[0], -1 - mid[1]))]
    sp = O.of(Spawn)
    mons = O.of(Destroyable)
    r = Reader(w, O, crossing)
    dw = dry_world(w)
    rd = Reader(dw, O, crossing, rules=MoveRules(kill_y=3))
    lines.append(f"spawn to the enemy spawn: {r.d(sp[0], sp[1])} walked (swimming allowed), {rd.d(sp[0], sp[1])} "
                 f"with the lake cut out (no swimming); monument to the enemy monument {r.d(mons[0], mons[1])} / "
                 f"{rd.d(mons[0], mons[1])}; spawn to the crossing {r.d(sp[0], 'crossing')}")
    return lines


# ---- the finish -------------------------------------------------------------------------------------------------
def shore_ice(w, m, seed=31):
    """Ice on the open lake within about two blocks of its shore, its edge bent by noise: the lake stays open water
    so it joins nobody, and still reads as a cold one."""
    from pgmvox.geom import noise
    wet = m["wet"]
    if not wet.any():
        return 0
    d = ndi.distance_transform_edt(wet)
    bend = noise.fbm(wet.shape, 6, 2, seed=seed)
    pick = wet & (d + 1.6 * bend <= 2.2)
    wt = (w.ids == B.WATER)
    ny = wt.shape[1]
    top = ny - 1 - np.argmax(wt[:, ::-1, :], axis=1)
    n = 0
    for i, k in np.argwhere(pick):
        if wt[i, top[i, k], k]:
            w.ids[i, top[i, k], k], w.dat[i, top[i, k], k] = B.ICE, 0
            n += 1
    return n


# The snowy theme's pair stands a large pine (crowns to 9) as the forest's canopy, and under DR-CLAIM nothing else
# stands within a large crown of one, so round 5's forest of 1,591 columns held 18 trees, one per 88 columns. The
# board keeps the theme's species and swaps their roles: the tall spruce (crowns 5-8) is the canopy, the tiny spruce
# fills its gaps, and the large pine stands in the copses, alone on the knoll and nowhere in the forest.
TREES = {"canopy": "tall-spruce", "canopy_max_crown": 7, "canopy_apart": 9,
         "copse": [["tiny-spruce", 0.5], ["tall-spruce", 0.25], ["large-pine", 0.25]]}


def finish(built, plan_path, out):
    """The board finished in the snowy theme by `pgmvox.scenery.finish`, its pieces called in its order, with the
    lake left open (the theme freezes it whole) and ice laid along the shore before the board is made whole."""
    os.makedirs(out, exist_ok=True)
    shot = next((s for s in built.shots if s[0].startswith("8b")), None) or next(
        s for s in built.shots if s[0].startswith("8 "))
    _n, a, _m, st = shot
    box = built.board["box"]
    places = {k: tuple(v) for k, v in built.board["places"].items()}
    plan = F.load_plan(plan_path)
    names = {v: k for k, v in SW.STAGE_ID.items()}
    th = TH.load("snowy")
    th = dict(th, water_surface=None, trees=dict(th["trees"], **TREES))
    cols = F.columns(a, st, SW.STAGE_ID)
    ids, dat, m = F.paint(cols, th)
    w = F.world(ids, dat, box["x"][0], box["z"][0], SY)
    rng = np.random.default_rng(plan.get("seed", 1616))
    done = F.dress(w, m, th, plan, places, rng)
    ice = shore_ice(w, m)
    wi, wdt, wb = F.half_turn(w)
    sky_w, pad, cl = F.sky(w, wi, wdt, plan, th)
    lines = F.report(m, th, plan, done, cl, names, plan.get("title", "map-snow finished"))
    level = max((bs[4] or 0) for bs in built.board["basins"])
    lines.append("each house's floor over the lake's level (" + str(level) + "): " + ", ".join(
        f"{h['name']} {h['floor'] - level:+d}" for h in done["houses"]))
    lines.append(f"the trees' roles set by the board, not the theme: {TREES}")
    lines.append(f"the lake left open (the theme's water_surface ICE set aside), ice on {ice} columns along its "
                 f"shore (one half)")
    F.pictures(out, w, sky_w, pad, wi, wdt, wb, th, plan, done["woods"]["forest"])
    with open(os.path.join(out, "paint.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    return lines, done


# ---- one round --------------------------------------------------------------------------------------------------
def iso(w, path, **kw):
    RR.iso(w.ids.astype(np.uint8), w.dat, w.x0, w.z0, path, **kw)
    RR.trim(path)


def build(rnd, do_finish=True):
    b = board(rnd)
    names = [f"map-snow-r{rnd}"] + (["map-snow"] if rnd == LAST else [])
    for nm in names:
        with open(os.path.join(BOARDS, f"{nm}.json"), "w", encoding="utf8") as f:
            json.dump(dict(b, name=nm), f, indent=1)
    path = os.path.join(BOARDS, f"map-snow-r{rnd}.json")
    out = os.path.join(RENDERS, "snow" if rnd == LAST else f"snow-r{rnd}")
    os.makedirs(out, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0, fl = bd["box"]["x"][0], bd["box"]["z"][0], bd["box"]["floor"]
    lines += built.report + SW.closing_lines(built)
    lines.append(steps4(built))
    w = OB.world(built)
    O = OB.emit(bd, w)
    O.stamp(w)
    lines += lake_lines(built, w)
    lines += readings(built, w, O)
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", marks, X0, Z0, fl)
    iso(w, os.path.join(out, "stage-se.png"), scale=3, corner="se", ymin=fl)
    iso(w, os.path.join(out, "stage-sw.png"), scale=3, corner="sw", ymin=fl)
    half = (w.x0, 0, w.x0 + w.sx - 1, w.z0 + w.sz - 1)
    iso(w, os.path.join(out, "half-se.png"), scale=5, corner="se", ymin=fl, box=half)
    m = bd["places"]["monument"]
    iso(w, os.path.join(out, "near-monument.png"), scale=7, corner="nw", ymin=fl,
        box=(m[0] - 18, m[1] - 26, m[0] + 22, m[1] + 22))
    iso(w, os.path.join(out, "near-causeway.png"), scale=5, corner="se", ymin=fl, box=(-46, -24, 45, 24))
    if do_finish:
        plan = os.path.join(BOARDS, "finish", "map-snow.json")
        fl_lines, _d = finish(built, plan, os.path.join(out, "finish"))
        lines.append("the finish (renders .../finish/paint.txt):")
        lines += ["  " + ln for ln in fl_lines]
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"== round {rnd}")
    print("\n".join(lines))
    return built, w, O


def main():
    rnd = int(sys.argv[1]) if len(sys.argv) > 1 else LAST
    build(rnd, do_finish="--bare" not in sys.argv)


if __name__ == "__main__":
    main()
