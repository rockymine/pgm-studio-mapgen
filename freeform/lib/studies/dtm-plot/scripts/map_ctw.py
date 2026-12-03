"""A capture-the-wool map composed as an ordinary board: a walked valley, a shelf 20 blocks above it behind a designed
wall, Fire and Ice's underground let into that wall, and two wools a team reached two different ways.

    python map_ctw.py [round] [--no-finish]   # round 1 .. 5 (default: the last); writes boards/map-ctw-r<n>.json
                                              # and, for the last round, boards/map-ctw.json, renders/maps/ctw/ and
                                              # its finish in renders/maps/ctw/finished/ (earlier: renders/maps/ctw-r<n>/)

The half (x -64..63, z 0..127, turned 180 degrees about the middle):

- **the middle:** a neck of ground 28 wide at the seam at y 30, void on both flanks between the teams.
- **the valley:** the walked level at y 30-32, a large forecourt west of the road (about 56 by 36), the road climbing
  the east of the valley to the spawn at y 42.
- **the shelf:** high ground at y 50 over the back west, its front a `wall` 20 high and its east side a stepped
  `cliff`, a ridge to 58 over the hall; a tilted ramp climbs to it from the spawn's L-shaped plateau.
- **the hall:** L-shaped, 26 by 30, 13 clear, set into the wall with a gate 16 wide onto the forecourt.
- **the wool lane:** 14 wide and 13 clear under the shelf along the west edge, its west side open to the void, an 8
  by 8 hole through its floor; a gate 6 wide in the wall onto the forecourt and an arm 13 wide from the hall.
- **wool A:** in a room on the shelf in the back west corner (three faces on void, a notch east of it), reached from
  below by a spiral stair from the lane's end and on the surface across a neck 12 wide.
- **wool B:** in a room on a promontory at the east edge, three faces on void (the edge, a bay 18 across in front of
  it, the cut corner behind), its door onto a neck 10 wide from a court at y 38; a long ramp up the east edge climbs to a
  terrace at y 50 on the bay's far side.
- **defence walls:** bedrock across the lane before the stair door and across each wool's neck, stamped on the read
  world after the readings (the stepwise package has no defence-wall key).

Works round, each named where it is done: a stub crest (`edge_points` fails with none), the defence walls (no key),
the east terrace split in two (a `wall` has one height), the finish's bedrock floor under the void and the lane's
hole, and trees on the shelf's middle (the finish keeps every trunk off a flat).
"""
from __future__ import annotations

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

from pgmvox.core.blocks import B  # noqa: E402
from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import boxes as BX  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise import spaces as SP  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402

import feature_boards_c as FC  # noqa: E402  (its step map and shaped-flat lines)

LAST = 5


def edges_at(outline, ys):
    """`edges.outline` from a height at every corner of the outline: [[share of the length, y], ...]."""
    pts = [tuple(p) for p in outline] + [tuple(outline[0])]
    lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    tot, s, out = sum(lens), 0.0, []
    for y, L in zip(ys, lens):
        out.append([round(s / tot, 3), y])
        s += L
    out.append([1, ys[0]])
    return out


# ---- the board, round by round ----------------------------------------------------------------------------------
# the outline's corners with the ground's height at each, from the seam's west end clockwise
CORNERS = [([-14, 0], 30), ([14, 0], 30), ([26, 14], 31), ([56, 18], 34), ([62, 26], 38), ([62, 66], 38),
           ([46, 67], 36), ([43, 76], 36), ([46, 86], 38), ([62, 86], 38), ([62, 96], 38), ([46, 96], 38),
           ([44, 104], 40), ([40, 112], 42), ([34, 124], 42), ([-62, 124], 50), ([-62, 63], 50), ([-62, 58], 30),
           ([-62, 20], 30), ([-26, 14], 30)]


def board(rnd):
    outline = [c for c, _y in CORNERS]
    b = {"name": f"map-ctw-r{rnd}",
         "notes": ("An ordinary composed CTW half: a valley at 30, a shelf at 50 behind a 20-block wall with the hall "
                   "and the wool lane let into it, wool A on the shelf over a stair from the lane, wool B on a "
                   "promontory at the east edge behind a bay. Relief dramatic.")}
    b["box"] = {"x": [-64, 63], "z": [0, 127], "floor": 4, "height": 90}
    b["relief"] = "dramatic"
    b["outline"] = outline
    b["road"] = [[-0.5, 30, -0.5], [6, 30, 12], [14, 31, 26], [20, 32, 40], [22, 34, 54], [20, 36, 68],
                 [17, 38, 82], [14, 40, 96], [13, 42, 106]]
    b["places"] = {"middle": [0, 2, 30], "spawn": [16, 110, 42], "wool slot": [6, 118, 42],
                   "wool slot 2": [24, 118, 42]}
    b["middle"] = {"y": 30, "rows": [[[-12, 0, 1], [-6, 0, 0], [0, 0, 0], [6, 0, 0], [12, 0, 1]],
                                     [[-11, 4, 1], [-4, 4.5, 0], [4, 4, 0], [10, 3.5, 1]],
                                     [[-6, 7.5, 0], [5, 7, 0]]]}
    b["flats"] = [
        {"name": "forecourt", "notes": "the valley floor before the wall, about 56 by 36, the hall's and the lane's "
                                       "gates on its north side",
         "outline": [[-60, 22], [-30, 18], [-10, 24], [-4, 36], [-6, 50], [-12, 56], [-40, 57], [-60, 56]],
         "base": 30},
        {"kind": "wall", "name": "great wall", "notes": "walked east, the shelf on its left (north): 30 to 50 over 3",
         "line": [[-63, 58], [-40, 57], [-20, 58], [0, 58]], "low": 30, "high": 50, "run": 3, "taper": 4,
         "end": 0.4},
        {"name": "shelf", "notes": "the high ground over the back west, wool A's room in its far corner",
         "outline": [[-62, 63], [-12, 63], [-10, 74], [-10, 102], [-24, 104], [-24, 124], [-62, 124]], "base": 50},
        {"kind": "cliff", "name": "shelf east cliff", "notes": "walked north, rising west from the valley to the shelf",
         "line": [[-2, 62], [-1, 80], [-2, 100]], "base": 38, "rises": [4, 4, 4], "ledges": [1.6, 1.6, 1.6],
         "top": 2.0},
        {"name": "back ramp", "notes": "from the spawn's plateau up 8 to the shelf, falling east",
         "outline": [[-24, 104], [-6, 104], [-6, 123], [-24, 123]], "base": 46,
         "tilt": {"toward": [1, 0], "fall": 0.44}},
        {"name": "spawn", "notes": "an L: the back arm along the edge, the front arm toward the road",
         "outline": [[-6, 114], [6, 114], [6, 100], [28, 100], [28, 123], [-6, 123]], "base": 42},
        {"kind": "cliff", "name": "terrace cliff", "notes": "walked north, rising east from the road to the terrace",
         "line": [[36, 22], [38, 42], [39, 64]], "base": 31, "rises": [3, 2, 2], "ledges": [1.4, 1.4, 1.4],
         "side": "right"},
        {"name": "east terrace", "notes": "the long terrace up the east edge, ending at the bay across from wool B",
         "outline": [[42, 22], [54, 21], [60, 28], [60, 64], [48, 64], [44, 44]], "base": 38},
        {"name": "court", "notes": "the defended ground before wool B's neck",
         "outline": [[30, 76], [44, 78], [46, 96], [40, 100], [32, 96]], "base": 38}]
    b["band"] = {"east": [[0, 4, 0], [30, 5, 1], [60, 5, 2], [90, 4, 1], [127, 4, 0]],
                 "west": [[0, 4, 0], [30, 5, 0], [60, 5, 1], [90, 4, 1], [127, 4, 0]]}
    b["crests"] = [{"notes": "a stub far past the board: edge_points fails with no crests (gap)",
                    "points": [[96, 150, 40], [94, 148, 40]]}]
    b["edges"] = {"outline": edges_at(outline, [y for _c, y in CORNERS])}
    b["basins"], b["knolls"], b["painted"] = [], [], []
    b["seeds"] = {"first pass": 11}
    b["tuning"] = {"road_width": 4, "aim_edge": 15.0, "sliver_flat": 5.0, "white": 5.0}
    b["boxes"] = [
        {"name": "wool room A", "at": [-57, 118.5], "size": [11, 10, 7], "turn": 180, "floor": 50, "kind": "room",
         "faces": {"front": "open", "back": "void", "left": "open", "right": "void"},
         "doors": [{"face": "front", "at": 0, "width": 3, "height": 3}],
         "wool": {"color": "lime", "image": "magenta", "at": [-57, 118]},
         "blocks": {"floor": [5, 1], "post": [17, 1]},
         "notes": "the front faces the middle (-z) onto the shelf; its back (z 123) and its right (x -62) on the void"},
        {"name": "wool room B", "at": [55.5, 90.5], "size": [10, 12, 7], "turn": 90, "floor": 38, "kind": "room",
         "faces": {"front": "open", "back": "void", "left": "void", "right": "void"},
         "doors": [{"face": "front", "at": 0, "width": 3, "height": 3}],
         "wool": {"color": "yellow", "image": "light_blue", "slot": "wool slot 2"},
         "blocks": {"floor": [5, 1], "post": [17, 1]},
         "notes": "the front faces west onto the neck; east on the edge, south on the bay, north on the cut corner"}]
    b["spaces"] = [
        {"name": "hall", "kind": "hall", "notes": "L-shaped, 26 by 30, set into the great wall, its gate on the forecourt",
         "outline": [[-36, 62], [-10, 62], [-10, 76], [-22, 76], [-22, 92], [-36, 92]],
         "floor": 30, "height": 13, "cover": 3,
         "openings": [{"kind": "gate", "side": 0, "at": 0, "width": 16, "height": 10, "depth": 3}]},
        {"name": "lane", "kind": "lane",
         "notes": "the wool lane: 14 wide along the west edge from its gate in the wall to the stair, an arm 13 wide "
                  "east to the hall",
         "outline": [[-62, 62], [-48, 62], [-48, 70], [-37, 70], [-37, 83], [-48, 83], [-48, 114], [-62, 114]],
         "floor": {"along": [[-38, 76, 30], [-55, 76, 30], [-55, 113, 16]]}, "height": 13, "cover": 3,
         "openings": [{"kind": "gate", "side": 0, "at": 0, "width": 6, "height": 6, "depth": 3},
                      {"kind": "door", "side": 3, "width": 7, "height": 8, "to": "hall"},
                      {"kind": "void", "side": 7},
                      {"kind": "hole", "outline": [[-60, 94], [-52, 94], [-52, 102], [-60, 102]]},
                      {"kind": "door", "side": 6, "at": 1, "width": 5, "height": 5, "to": "stair"}]},
        {"name": "stair", "kind": "stair", "notes": "the stair tower to wool room A, Fire and Ice's 2 wide",
         "outline": [[-60, 115], [-53, 115], [-53, 122], [-60, 122]], "from": 16, "to": 50, "width": 2,
         "entry": [0, -1], "into": "wool room A"}]
    for f in (None, round2, round3, round4, round5)[1:rnd]:
        b = f(b)
    if rnd == LAST:
        b = undersides(b)
    return b


def undersides(b):
    """The wool rooms off their stone towers: rock under each shaped like an island's underside, the land within 7
    eased into it (`boxes.undersides`, opt-in by `under`); the stair tower and the lane under room A keep theirs."""
    for x in b["boxes"]:
        x["under"] = {"taper": [3, 1.1], "reach": 7}
    return b


def flat(b, name):
    return next(F for F in b["flats"] if F["name"] == name)


R2_EDGES = [((62, 26), 36), ((62, 66), 50), ((46, 67), 50), ((43, 76), 40)]


def round2(b):
    """Round 1's readings: 5 loft clicks inside wool room A (the shelf's outline ran under it), the lane's two
    corner columns at the gate by the void with no cover (the wall's west taper), and the east side only 8 over the
    road. The shelf is notched round the room, the wall's taper shortened, and the east terrace raised into a
    tilted ramp from 34 at the front to 50 over the bay, a wall between it and the road."""
    sh = flat(b, "shelf")
    sh["outline"] = [[-62, 63], [-12, 63], [-10, 74], [-10, 102], [-24, 104], [-24, 124], [-51, 124], [-51, 113],
                     [-62, 113]]
    gw = flat(b, "great wall")
    gw["taper"] = 1.5
    b["flats"] = [F for F in b["flats"] if F["name"] != "terrace cliff"]
    et = flat(b, "east terrace")
    et.update(outline=[[48, 51], [60, 50], [60, 64], [49, 64]], base=50,
              notes="the long terrace's top, over the bay at 50, across from wool B's roof")
    i = b["flats"].index(et)
    b["flats"][i:i] = [
        {"name": "east ramp", "notes": "the long terrace's ramp up the east edge, from 34 at the front to 50",
         "outline": [[44, 22], [54, 19], [60, 26], [60, 50], [48, 51]], "base": 42,
         "tilt": {"toward": [0, -1], "fall": 0.53}},
        {"kind": "wall", "name": "terrace wall",
         "notes": "walked north, the terrace on its right (east): from the road at 34 to the terrace at 50",
         "line": [[44, 49], [44, 57], [45, 66]], "low": 35, "high": 50, "run": 3, "taper": 4, "end": 0.4,
         "side": "right"}]
    # the outline's heights round the terrace's top and the bay's west side
    b["edges"] = {"outline": edges_at(b["outline"], [dict(R2_EDGES).get(tuple(c), y) for c, y in CORNERS])}
    return b


def round3(b):
    """Round 2's readings: no faults, 14 stray steps of 4+, ten of them where the shelf's corner (flat at 50) met the
    back ramp's south rim (44 to 50); the shelf a single flat of 2,757 columns with nothing on it. The shelf is drawn
    back from the ramp, and its east part over the hall is left to the mesh with a ridge on it to 64, so the hall's
    gate stands under a mountain and the shelf is a shelf, not a table."""
    sh = flat(b, "shelf")
    sh["outline"] = [[-62, 63], [-36, 63], [-36, 74], [-32, 96], [-28, 100], [-28, 124], [-51, 124], [-51, 113],
                     [-62, 113]]
    sh["notes"] = "the high ground over the back west, wool A's room in its far corner, the ridge east of it"
    b["crests"] = [{"notes": "the ridge over the hall, between the shelf and the east cliff",
                    "points": [[-12, 94, 58], [-19, 84, 64], [-24, 74, 61], [-26, 67, 56]]}]
    b["tuning"]["white"] = 4.0
    return b


def round4(b):
    """Round 3's readings: 6 stray steps of 4+, no faults, no leak; but wool A's surface approach had no seam for a
    defence wall (the room stood in the shelf's corner with the shelf open before it), so its line fell back to the
    room's face. The outline is notched east of the room (16 across, 9 deep), which puts three of its faces on void
    and its front onto a neck 12 wide; the lane is shortened by two rows and the stair and room moved with it."""
    corners = [(c, y) for c, y in CORNERS]
    i = next(j for j, (c, _y) in enumerate(corners) if c == [-62, 124])
    corners[i:i + 1] = [([-35, 124], 50), ([-35, 113], 50), ([-51, 113], 50), ([-51, 122], 50), ([-62, 122], 50)]
    b["outline"] = [c for c, _y in corners]
    edge = dict(R2_EDGES)
    b["edges"] = {"outline": edges_at(b["outline"], [edge.get(tuple(c), y) for c, y in corners])}
    sh = flat(b, "shelf")
    sh["outline"] = [[-62, 63], [-36, 63], [-36, 74], [-32, 96], [-28, 100], [-28, 124], [-35, 124], [-35, 113],
                     [-51, 113], [-51, 111], [-62, 111]]
    room = next(x for x in b["boxes"] if x["name"] == "wool room A")
    room["at"] = [-57, 116.5]
    room["wool"]["at"] = [-57, 116]
    room["notes"] = ("the front faces the middle (-z) onto the neck; its back (z 121), its right (x -62) and its left "
                     "(x -52, past the notch) on the void")
    room["faces"]["left"] = "void"
    lane = next(x for x in b["spaces"] if x["name"] == "lane")
    lane["outline"] = [[-62, 62], [-48, 62], [-48, 70], [-37, 70], [-37, 83], [-48, 83], [-48, 112], [-62, 112]]
    lane["floor"] = {"along": [[-38, 76, 30], [-55, 76, 30], [-55, 111, 16]]}
    st = next(x for x in b["spaces"] if x["name"] == "stair")
    st["outline"] = [[-60, 113], [-53, 113], [-53, 120], [-60, 120]]
    WALLS["wool A's neck"] = ([(x, 109) for x in range(-62, -50)] + [(-51, 110), (-51, 111)], None)
    WALLS["lane, before the stair door"] = ([(x, 107) for x in range(-62, -48)], 25)
    return b


def round5(b):
    """Round 4's finish: the ridge over the hall rose 14 over 12 blocks, so the paint's 30-45 degree band laid it as
    a cone of bare dirt on the shelf. It is lowered to 58 and run longer, so its sides fall at about 30 degrees and
    keep their grass, and the hall keeps a cover of at least 6."""
    b["crests"] = [{"notes": "the ridge over the hall, between the shelf and the east cliff, a long low back",
                    "points": [[-12, 98, 55], [-18, 88, 58], [-22, 78, 58], [-26, 68, 55]]}]
    return b


# defence walls: (name, [(x, z), ...] columns, cap y or None); the cap keeps the ground read under the lane's roof
# (its floor there is 17-18, its roof 31-32)
WALLS = {
    "lane, before the stair door": ([(x, 109) for x in range(-62, -48)], 25),
    "wool B's neck": ([(47, z) for z in range(86, 96)], None),
}


def defence_walls(w, middle=True):
    """Bedrock across each approach, on both halves: from 3 under the walked ground to 2 over it. Not a key of the
    stepwise package (gap); stamped on the read world after the readings, so the walk measures the ground."""
    out = []
    for name, (cols, cap) in WALLS.items():
        n = 0
        for x, z in cols:
            for cx, cz in ((x, z), (-1 - x, -1 - z)) if middle else ((x, z),):
                if not w.inside(cx, 1, cz):
                    continue
                g = OB._ground(w, cx, cz, cap)
                for y in range(max(g - 3, 1), g + 3):
                    w.set(cx, y, cz, B.BEDROCK, 0)
                    n += 1
        out.append(f"defence wall {name}: {len(cols)} columns, bedrock from 3 under the ground to 2 over it ({n} "
                   f"blocks{' on both halves' if middle else ', this half'})")
    return out


def steps_by_place(built):
    """The stray steps of 4+ grouped by what stands next to them: a box, a space's shell, the outline's cut edge,
    or elsewhere (the ones to look at)."""
    bd = built.board
    V = built.final()
    h = FC.ground(V)
    land = h > bd["box"]["floor"]
    des = built.designed
    marks = np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    groups = {}
    where = []
    for a, b2, di, dk in ((h[1:], h[:-1], 1, 0), (h[:, 1:], h[:, :-1], 0, 1)):
        for i, k in np.argwhere((np.abs(a - b2) >= 4)):
            i2, k2 = i + di, k + dk
            if not (land[i, k] and land[i2, k2]) or marks[i, k] or marks[i2, k2]:
                continue
            if des[i, k] or des[i2, k2]:
                groups["designed"] = groups.get("designed", 0) + 1
                continue
            where.append((int(i + V.x0), int(k + V.z0), int(abs(int(a[i, k]) - int(b2[i, k])))))
    return [f"stray steps of 4+ (not on a designed face): {len(where)}" + (f", worst {sorted(where, key=lambda t: -t[2])[:14]}"
                                                                         if where else "")]


def flats_lines(built):
    """Each flat's area, so the sizes are on the record."""
    out = []
    from pgmvox.geom.shapes import inside
    V = built.final()
    I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
    for F in built.board["flats"]:
        if "outline" in F and not F.get("kind"):
            xs, zs = [p[0] for p in F["outline"]], [p[1] for p in F["outline"]]
            n = int(inside(I, K, F["outline"]).sum())
            out.append(f"  {F['name']}: {n} columns, {max(xs) - min(xs)} by {max(zs) - min(zs)}, base {F['base']}"
                       + (", tilted" if F.get("tilt") else ""))
    return ["flat areas by size:"] + out


def iso(w, path, **kw):
    RR.iso(w.ids.astype(np.uint8), w.dat, w.x0, w.z0, path, **kw)
    RR.trim(path)


def renders(built, w, out):
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    FC.step_map(built, os.path.join(out, "steps-map.png"), f"{bd['name']}, the steps of the drawn half")
    iso(w, os.path.join(out, "iso-se.png"), scale=3, corner="se", ymin=1)
    iso(w, os.path.join(out, "iso-sw.png"), scale=3, corner="sw", ymin=1)
    half = (w.x0, 0, w.x0 + w.sx - 1, w.z0 + w.sz - 1)
    iso(w, os.path.join(out, "half-se.png"), scale=5, corner="se", ymin=1, box=half)
    iso(w, os.path.join(out, "half-nw.png"), scale=5, corner="nw", ymin=1, box=half)
    under = (-64, 50, -4, 127)                               # the hall, the lane, the stair and wool room A
    for corner in ("sw", "ne", "se"):
        iso(w, os.path.join(out, f"xray-{corner}.png"), scale=6, corner=corner, box=under, xray=True)
    # the wall faces the middle (-z), so it is seen from the north corners; the lane's void side faces west
    iso(w, os.path.join(out, "near-wall-ne.png"), scale=6, corner="ne", box=(-64, 40, 10, 127), ymin=1)
    iso(w, os.path.join(out, "near-lane-sw.png"), scale=6, corner="sw", box=(-64, 50, -20, 127), ymin=1)
    iso(w, os.path.join(out, "near-woolB-ne.png"), scale=7, corner="ne", box=(20, 56, 63, 127), ymin=1)
    iso(w, os.path.join(out, "near-woolB-nw.png"), scale=7, corner="nw", box=(20, 56, 63, 127), ymin=1)
    RR.cutaway(w, os.path.join(out, "cutaway-hall-lane.png"),
               [(-23, 50), (-23, 70), (-29, 77), (-55, 77), (-55, 113), (-57, 118), (-57, 126)], ymin=1, ymax=66,
               scale=5, title="the forecourt, the hall's gate, the hall, the arm, the lane north and up the stair")
    RR.cutaway(w, os.path.join(out, "cutaway-lane-gate.png"), [(-55, 44), (-55, 126)], ymin=1, ymax=66, scale=5,
               title="along the lane at x -55: its gate in the wall, the lane falling north, the hole, the stair")
    RR.cutaway(w, os.path.join(out, "cutaway-across.png"), [(-66, 98), (-14, 98)], ymin=1, ymax=66, scale=7,
               title="across the lane at z 98: the void side, the hole, the shelf over it")
    RR.cutaway(w, os.path.join(out, "cutaway-woolB.png"), [(14, 86), (63, 90)], ymin=10, ymax=60, scale=7,
               title="wool B's approach: the road, the court, the neck and its wall, the room over the void")


# ---- the finish: pgmvox's temperate theme ----------------------------------------------------------------------
def finish(built, out):
    """The last round finished by `finish_hybrid.finish` in the temperate theme. Before the dressing: the bedrock
    the paint lays on every column's floor block taken out where the board has none (under the void and under the
    lane's hole, which `scenery.finish.paint` closes with bedrock at y 0), and the defence walls stamped."""
    import finish_hybrid as FH
    from pgmvox.core.provenance import STRUCTURE
    from pgmvox.scenery import finish as F
    from pgmvox.surface import theme as TH
    plan = F.load_plan(os.path.join(BOARDS, "finish", "map-ctw.json"))
    a, _st, _c = FH.shot_8b(built)

    def before(w, m):
        open_floor = a[:, 0, :] == A.AIR
        w.ids[:, 0, :][open_floor] = B.AIR
        w.dat[:, 0, :][open_floor] = 0
        # trees on the shelf's open middle: scenery.finish keeps every trunk off a flat area (gap), so the shelf's
        # columns away from wool A's room, the lane's gate and the wall's lip are given back to the dressing
        X, Z = w.grid()
        shelf_open = (X >= -48) & (X <= -36) & (Z >= 72) & (Z <= 100)
        m["flats"] = m["flats"] & ~shelf_open
        for name, (cols, cap) in WALLS.items():              # each defence wall on the surface a structure in the
            if cap is None:                                  # provenance; the lane's stands under the shelf
                F.claim(m, w, cols, STRUCTURE, "wall", name)
        return ([f"trees allowed on {int(shelf_open.sum())} columns of the shelf's middle (a flat carries none by "
                 f"default)", f"bedrock at y 0 taken out on {int(open_floor.sum())} columns the board leaves open (the void, the "
                 f"lane's hole): the paint closes every column's floor"] + defence_walls(w, middle=False))
    lines, w, m, done = FH.finish(built, TH.load("temperate"), plan, out, sy=110,
                                  title="map-ctw finished in the temperate theme", before_dress=before)
    RR.cutaway(w, os.path.join(out, "cutaway-hall-lane.png"),
               [(-23, 50), (-23, 70), (-29, 77), (-55, 77), (-55, 111), (-57, 116), (-57, 124)], ymin=1, ymax=72,
               scale=5, title="finished: the forecourt, the hall, the arm, the lane, the stair to wool A")
    RR.cutaway(w, os.path.join(out, "cutaway-across.png"), [(-66, 98), (-14, 98)], ymin=1, ymax=72, scale=7,
               title="finished: across the lane at z 98, the void side, the hole, the ridge")
    RR.cutaway(w, os.path.join(out, "cutaway-woolB.png"), [(14, 86), (63, 90)], ymin=10, ymax=70, scale=7,
               title="finished: the road, the court, the neck and its wall, wool B's room over the void")
    interior_views(w, out)
    with open(os.path.join(out, "finish.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def interior_views(w, out):
    """The dressed underground seen without its ground (x-ray) and in close sections, and the wool rooms' keeps."""
    under = (-64, 50, -4, 127)
    for corner in ("sw", "ne"):                              # under the shelf's lip, so no tree reads as a roof
        iso(w, os.path.join(out, f"xray-{corner}.png"), scale=6, corner=corner, box=under, ymax=46, xray=True)
    # the ceilings taken off: each place cut level just under its ceiling and seen from above
    iso(w, os.path.join(out, "open-hall-sw.png"), scale=9, corner="sw", box=(-37, 61, -10, 92), ymin=29, ymax=43)
    iso(w, os.path.join(out, "open-hall-ne.png"), scale=9, corner="ne", box=(-37, 61, -10, 92), ymin=29, ymax=43)
    # the lane seen through its side open to the void, its north end cut level under its ceiling
    iso(w, os.path.join(out, "open-lane-sw.png"), scale=8, corner="sw", box=(-64, 60, -46, 112), ymin=12, ymax=46)
    iso(w, os.path.join(out, "open-lane-north-sw.png"), scale=10, corner="sw", box=(-64, 90, -46, 112), ymin=12,
        ymax=28)
    iso(w, os.path.join(out, "open-lane-arm-nw.png"), scale=9, corner="nw", box=(-62, 62, -34, 86), ymin=24,
        ymax=43)
    RR.cutaway(w, os.path.join(out, "cutaway-hall-wall.png"), [(-35, 64), (-35, 90)], ymin=26, ymax=48, scale=14,
               title="finished: along the hall's west side at x -35, a block in from its wall")
    RR.cutaway(w, os.path.join(out, "cutaway-lane-wall.png"), [(-49, 64), (-49, 111)], ymin=12, ymax=48, scale=10,
               title="finished: along the lane's east side at x -49, a block in from its wall")
    RR.cutaway(w, os.path.join(out, "cutaway-woolA.png"), [(-57, 100), (-57, 126)], ymin=1, ymax=64, scale=10,
               title="finished: north through wool A's neck, its keep, the stair tower and the rock under it")


def build(rnd, quiet=False):
    b = board(rnd)
    names = [f"map-ctw-r{rnd}"] + (["map-ctw"] if rnd == LAST else [])
    for nm in names:
        with open(os.path.join(BOARDS, f"{nm}.json"), "w", encoding="utf8") as f:
            json.dump(dict(b, name=nm), f, indent=1)
    path = os.path.join(BOARDS, f"map-ctw-r{rnd}.json")
    out = os.path.join(RENDERS, "ctw" if rnd == LAST else f"ctw-r{rnd}")
    os.makedirs(out, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    lines += built.report + SW.closing_lines(built)
    lines += steps_by_place(built)
    lines += FC.shape_lines(built, built.final())
    lines += flats_lines(built)
    lines += BX.check(built)
    lines += SP.check(built)
    w = OB.world(built)
    O = OB.emit(built.board, w)
    O.stamp(w)
    lines += OB.readings(built, w, O)
    lines += defence_walls(w)
    renders(built, w, out)
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    if not quiet:
        print(f"== round {rnd}")
        print("\n".join(lines))
    if rnd == LAST and "--no-finish" not in sys.argv:
        fl = finish(built, os.path.join(out, "finished"))
        if not quiet:
            print("\n".join(fl))
    return built, w, O


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rnd = int(args[0]) if args else LAST
    build(rnd)


if __name__ == "__main__":
    main()
