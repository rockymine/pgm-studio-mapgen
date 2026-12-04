"""The destroy-the-monument and capture-the-wool hybrid with its wool section as a structure designed before the
ground round it: a flat-roofed bedrock box under a hill, entered by the attackers' flight from a plateau at its
north face and by the defenders' flight from a flat place on its east side, a 9-wide lane solid down to the
bottom with void beside it, and the wool room in the end wall.

    python map_hybrid_r5.py [--handover <dir>] [--version <line>]
        # writes boards/map-hybrid-r5.json, renders/maps/hybrid-r5/ (the per-step maps, the pictures, checks.txt)
        # and the hand-over to the studio's build in handover/map-hybrid-r5/ (and <dir> when given)

The land is round 4 of `map_hybrid.py` less its cave, its boxes and its side roads, with the flats the section
needs (the forecourt plateau at y 14, the defenders' flat place at y 17, the spawn's level at y 24), its west side
out to the map's edge at x -37 beside the section, crests that raise a hill over the section, thick over its north
face, and land east of the wide gap and west of the attackers' flight, and one main road that keeps east of the
section and of the wall beside the ramp. Only the section's floor is drawn (`PLAN`); `pgmvox.ground.stepwise.section` derives
the rest from it and lays it as steps of their own after the package's last step, on the drawn half:

    10a  the floor: the block the outline stands for, solid up to the land over it, never under the roof's cover
         and 4 or 5 blocks over it along the north face; the lane, the landing and the crossing cut into it
    10b  the void: 3 round the inside floor, the wide gap beside the attackers' flight, the two west openings
    10c  the bands: 2 of fill round floor and void, 1 of bedrock round the fill, ending 3 past each entry's face
    10d  the roof at y 24 with 2 of cover, and a lip 3 deep over each entry, the attackers' from wall to wall
    10e  the wool room in the end wall: its own bedrock box, its door the lane's width
    10f  the flights: the attackers' down from the forecourt, the defenders' down from their flat place, the ramp
         from the spawn's level down onto that flat place
    10g  the five cheek walls, the land met against a hidden face as a steep cut where it comes lower, and every
         run of 4 or more one-block steps within 12 of the outline broken

The section, in the drawn half (team red), a floor's height the top block a player stands on:

    the attackers' flight  x -27..-14, z 20..33, y 14 at its head down to 8, steps 2 deep; the landing x -27..-14,
                           z 34..43 at y 7; the wide void beside it x -13..-6, z 20..46
    the lane               x -27..-19, z 44..80: y 7 to z 49, a block up every 2 rows over z 50..55, y 10 from z 56
    the defenders' flight  x 1 down to -12, z 62..70, y 17 at its head down to 11, steps 2 deep, then the crossing
                           x -18..-13 over the east void at y 10, onto the lane 11 blocks north of the room
    the wool room          x -27..-19, z 84..92, floor 10, 6 clear; its door z 81..83 through the end wall
    the roof               underside y 24 over every roofed column, cover y 25..26; lips y 21..23, the attackers'
                           x -27..-6 at z 31..33 over the flight and the wide gap
    the cheek walls        red, as structure: the attackers' x -30..-28 and x -5..-3 at z 20..30, cut from y 30
                           at the face to 14; the defenders' x -9..1 at z 59..61 and 71..73; the wall x 12..14,
                           z 59..87 at y 25, ending the defenders' flat place and running beside the ramp x 2..11
    the west openings      x -37..-31, z 44..52 and z 62..70, the pillar between them on a bedrock core
"""
from __future__ import annotations

import copy
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)
sys.path.insert(0, HERE)
BOARDS = os.path.join(HERE, "..", "boards")
RENDERS = os.path.join(HERE, "..", "renders", "maps")
HANDOVER = os.path.join(HERE, "..", "handover")

from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import handover as HO  # noqa: E402
from pgmvox.ground.stepwise.board import blocks_of  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.ground.stepwise.section import BEDROCK, Section  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.read.walk import MoveRules, walk  # noqa: E402

import map_hybrid as MH  # noqa: E402

NAME = "map-hybrid-r5"


def R(x0, x1, z0, z1, **kw):
    return dict(x=(x0, x1), z=(z0, z1), **kw)


ROOF = 24
COVER = 2
PLAN = dict(
    roof=ROOF, cover=COVER, ground=ROOF + COVER, proud=[R(-37, -3, 31, 32, over=4)], seed=9, void=3, fill=2, bed=1, lip=3,
    floor=[R(-27, -14, 34, 43, y=7, kind="landing", name="the landing inside the attackers' entry"),
           R(-27, -19, 44, 49, y=7, kind="run", name="the lane, low"),
           R(-27, -19, 50, 55, y=dict(along="z", **{"from": 50}, y=8, step=1, deep=2), kind="run",
             name="the lane's one change, 3 up"),
           R(-27, -19, 56, 80, y=10, kind="run", name="the lane, high"),
           R(-18, -13, 62, 70, y=10, kind="cross", name="the crossing over the east void"),
           R(-27, -14, 20, 33, y=dict(along="z", **{"from": 20}, y=14, step=-1, deep=2), kind="flight",
             name="the attackers' flight"),
           R(-12, 1, 62, 70, y=dict(along="x", **{"from": 1}, sign=-1, y=17, step=-1, deep=2), kind="flight",
             name="the defenders' flight")],
    no_void=[R(-37, 36, 81, 97, why="the end wall and the room"),
             R(-37, 36, 0, 33, why="none across the attackers' entry"),
             R(-37, -28, 0, 43, why="none on the edge side of the attackers' flight")],
    void_add=[R(-13, -6, 20, 46, why="the wide gap east of the attackers' flight, running into the inside void")],
    openings=[R(-37, -31, 44, 52, why="the west opening on the lane's corner"),
              R(-37, -31, 62, 70, why="the west opening in line with the defenders' flight")],
    keep=[R(-37, 36, 31, 80)], keep_not=[R(-9, 36, 50, 97)],
    cores=[R(-37, -34, 56, 58, why="the pillar's core")],
    room=R(-27, -19, 84, 92, floor=10, clear=6, door=R(-27, -19, 81, 83)),
    lips=[R(-27, -6, 31, 33, why="over the attackers' entry, its flight and the wide gap, wall to wall"), R(-12, -10, 62, 70, why="over the defenders' entry")])
RAMP = R(2, 11, 74, 87, y=dict(along="z", **{"from": 87}, sign=-1, y=24, step=-1, deep=2),
         name="the ramp from the spawn's level down onto the defenders' flat place")
PLAN["cheeks"] = [R(-9, 1, 59, 61, along="x", face=-10, head=1, face_y=27, head_y=17, why="the defenders', north"),
                  R(-9, 1, 71, 73, along="x", face=-10, head=1, face_y=27, head_y=17, why="the defenders', south"),
                  R(-30, -28, 20, 30, along="z", face=31, head=20, face_y=30, head_y=14, why="the attackers', west"),
                  R(-5, -3, 20, 30, along="z", face=31, head=20, face_y=30, head_y=14,
                    why="the attackers', east, on the wide gap's east edge"),
                  R(12, 14, 59, 87, along="z", face=59, head=87, face_y=25, head_y=25,
                    why="the wall ending the defenders' flat place on its east and running beside the ramp, its top a "
                        "block over the ramp's top")]
OUTLINE = [[-34, 0], [34, 0], [34, 18], [36, 40], [36, 74], [31, 97], [-37, 97], [-37, 30], [-34, 16]]
# round 4's outline with its west side out to x -37 beside the section, so the land meets the map's edge there
FRONT = R(-37, -2, 0, 30)                   # the attackers' face reads as a wall: the ground in front is not raised
ENTRIES = (dict(name="the attackers' entry", wall=R(-27, -14, 31, 33), across="x", y=None),
           dict(name="the defenders' entry", wall=R(-12, -10, 62, 70), across="z", y=None))
FLIGHTS = (dict(name="the attackers' flight", r=R(-27, -14, 20, 33), along="z"),
           dict(name="the defenders' flight", r=R(-12, 1, 62, 70), along="x"),
           dict(name="the ramp to the defenders' flat place", r=RAMP, along="z"))
LANE = R(-27, -19, 44, 80)
ROOM = PLAN["room"]
WOOL = (-23, 11, 90)                        # the wool, on the room's floor toward its back wall
SPAWN = (22, 89, 24)                        # x, z, ground
MONUMENT = (22, 48, 20)
SPAWN_CLAIM = R(SPAWN[0] - 3, SPAWN[0] + 5, SPAWN[1] - 3, SPAWN[1] + 5)   # the studio's protection round its hall
PLATE = R(MONUMENT[0] - 2, MONUMENT[0] + 2, MONUMENT[1] - 2, MONUMENT[1] + 2)
MID_BUILD = (-16, 15)                       # the build zone's x over the gap between the teams: the middle third


def _poly(r):
    (x0, x1), (z0, z1) = r["x"], r["z"]
    return [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]


FORECOURT = R(-27, -14, 9, 19)
FLATS = [dict(name="forecourt", outline=_poly(FORECOURT), base=14,
              notes="the attackers' flat place: the flight's width, as deep north of its head as the land allows"),
         dict(name="defenders' flat place", outline=_poly(R(2, 11, 59, 73)), base=17,
              notes="at the head of the defenders' flight; the wall at its east end drops from the spawn's level"),
         dict(name="spawn's level", outline=_poly(R(15, 21, 57, 88)), base=24,
              notes="the top of the wall east of the defenders' flat place, the main road along it"),
         dict(name="ramp head", outline=_poly(R(2, 14, 88, 90)), base=24,
              notes="the spawn's level at the head of the ramp")]
CRESTS = [{"notes": "the west mountain's back, beside the room", "points": [[-46, 86, 46], [-40, 84, 42],
                                                                          [-37, 82, 38]]},
          {"notes": "the hill over the section, from its north-west corner to the west mountain",
           "points": [[-34, 38, 31], [-28, 48, 34], [-22, 62, 37], [-24, 76, 36], [-32, 84, 39]]},
          {"notes": "the shoulder east of the wide gap, rising to the section's north-east corner",
           "points": [[-3, 23, 21], [-1, 33, 29], [-4, 46, 32], [-7, 54, 32]]},
          {"notes": "the shoulder's foot, so it falls to the road as a steep bank and not an even slope",
           "points": [[2, 27, 18], [3, 36, 21], [2, 46, 22], [0, 53, 24]]},
          {"notes": "the land against the east face, south of the defenders' flight",
           "points": [[-7, 76, 31], [-6, 82, 32], [-9, 90, 34]]},
          {"notes": "the hill's front edge, over the attackers' entry, so the roof lies deep under it",
           "points": [[-37, 34, 33], [-28, 35, 35], [-20, 35, 35], [-11, 35, 34], [-4, 34, 31]]},
          {"notes": "the ground west of the attackers' flight, rising to the north face",
           "points": [[-34, 21, 17], [-34, 28, 21]]}]
ROAD = [[-0.5, 12, 9], [4, 13, 18], [10, 15, 28], [12, 17, 38], [13, 19, 47], [16, 22, 56], [17, 24, 63],
        [18, 24, 72], [18, 24, 80], [20, 24, 88]]
PAINTED = [dict(notes="from the main road across the natural ground north of the section onto the forecourt",
                knots=[[2, 13, 15], [-6, 14, 13], [-14, 14, 13], [-20, 14, 15]]),
           dict(notes="from the main road onto the monument's plate", knots=[[12, 19, 48], [16, 20, 48], [20, 20, 48]]),
           dict(notes="from the spawn to the head of the ramp down to the defenders' flat place",
                knots=[[20, 24, 90], [12, 24, 89], [6, 24, 89], [6, 24, 88]])]


def board():
    b = MH.board(4)
    b["name"] = NAME
    b["notes"] = ("A DTM + CTW hybrid half, half turn, round 4's land; the wool in a flat-roofed bedrock section "
                  "under dead ground, entered by an attackers' flight from a forecourt and a defenders' flight from "
                  "a flat place on its east side.")
    b.pop("caves")
    b["boxes"] = []
    b["spaces"] = []
    b["painted"] = copy.deepcopy(PAINTED)
    main = copy.deepcopy(b["roads"][0])
    main["notes"] = "the main road, from the land's edge at the gap along the top of the wall onto the spawn's flat"
    main["knots"] = copy.deepcopy(ROAD)
    b["roads"] = [main]
    b["places"] = {"spawn": [SPAWN[0], SPAWN[1], SPAWN[2]], "monument": [MONUMENT[0], MONUMENT[1], MONUMENT[2]],
                   "wool slot": [SPAWN[0] - 5, SPAWN[1] + 1, SPAWN[2]]}
    b["flats"] = [MH.disc("spawn", SPAWN[0], SPAWN[1], SPAWN[2], 6, turn=10, rim=1),
                  MH.disc("monument", MONUMENT[0], MONUMENT[1], MONUMENT[2], 7, turn=-20)] + copy.deepcopy(FLATS)
    b["crests"] = [c for c in b["crests"] if "east ridge" in c["notes"]] + copy.deepcopy(CRESTS)
    b["outline"] = copy.deepcopy(OUTLINE)
    return b


# ---- the world blocks of a step --------------------------------------------------------------------------------
PART_COLOUR = {1: (35, 5), 2: (35, 12), 3: (35, 13), 4: (35, 2), 5: (35, 4), 6: (35, 14)}
# floor lime, fill brown, the roof's cover green, a lip magenta, the room's floor yellow, a cheek wall red


def coloured(built, a, st, extra, parts=None):
    """A step's blocks in its stages' colours, bedrock as bedrock; with `parts` (`Section.parts`), the section's
    floor lime, its fill brown, the roof's cover green, its lips magenta, the room's floor yellow and the cheek
    walls red."""
    wa, _x, _z = HO._whole(built, a)
    ws, _x, _z = HO._whole(built, st)
    we, _x, _z = HO._whole(built, extra)
    ids, dat = blocks_of(wa, ws, water=True)
    ids[:, 0, :][wa[:, 0, :] == A.AIR] = 0
    if parts is not None:
        wp, _x, _z = HO._whole(built, parts)
        for code, (bid, d) in PART_COLOUR.items():
            m = (wp == code) & (ids != 0)
            ids[m], dat[m] = bid, d
    ids[we == BEDROCK], dat[we == BEDROCK] = 7, 0
    return ids, dat


def bare(built, a, extra):
    wa, _x, _z = HO._whole(built, a)
    we, _x, _z = HO._whole(built, extra)
    ids, dat = HO.bare(wa)
    ids[we == BEDROCK] = 7
    return ids, dat


def _images(built, x, z):
    return [(x, z)] + [tuple(map(int, p)) for p in built.sym.images_of(x, z)]


def place_marks(built, ids, dat, sec):
    """1b: the section's plan marked in wool over the first step's blocks, both halves: floor lime at its height,
    flights orange, void light blue, fill brown and bedrock black at the floor's height, the room yellow, the lips
    magenta and the roof's outline white at the roof's height."""
    out_i, out_d = ids.copy(), dat.copy()
    x0, z0 = HO.origin_of(built)
    marks = []
    for (x, z) in sec.xz(sec.floor):
        marks.append((x, int(sec.H[x - sec.x0, z - sec.z0]), z, 1 if sec.flight[x - sec.x0, z - sec.z0] else 5))
    for m, c, y in ((sec.void, 3, 7), (sec.fill, 12, 7), (sec.bed, 15, 7), (sec.end_fill, 12, 10),
                    (sec.end_bed, 15, 10), (sec.room_bed, 15, 10), (sec.room, 4, 10), (sec.door, 4, 10)):
        marks += [(x, y, z, c) for x, z in sec.xz(m)]
    for lip in sec.lips:
        marks += [(x, ROOF - 1, z, 2) for x, z in sec.xz(lip)]
    edge = sec.roofed & ~np.pad(sec.roofed, 1)[2:, 1:-1] | sec.roofed & ~np.pad(sec.roofed, 1)[:-2, 1:-1] | \
        sec.roofed & ~np.pad(sec.roofed, 1)[1:-1, 2:] | sec.roofed & ~np.pad(sec.roofed, 1)[1:-1, :-2]
    marks += [(x, ROOF, z, 0) for x, z in sec.xz(edge)]
    for x, y, z, c in marks:
        for px, pz in _images(built, x, z):
            i, k = px - x0, pz - z0
            if 0 <= i < ids.shape[0] and 0 <= k < ids.shape[2]:
                out_i[i, y, k], out_d[i, y, k] = 35, c
    return out_i, out_d


def clicks(built, ids, dat, marks):
    """A step's clicks as wool blocks a block over the height they state, both halves: a flat's frame points pink,
    the first pass's road-edge clicks white and far clicks yellow, a crest's points light grey, the mesh's points
    orange."""
    x0, z0 = HO.origin_of(built)
    bx0, bz0 = built.board["box"]["x"][0], built.board["box"]["z"][0]
    pts = []
    for kind, *rest in marks:
        if kind == "pink":
            pts += [(p[0], p[1], p[2], 6) for f in rest[0] for p in f]
        elif kind == "frames":
            for f in rest[0]:
                pts += [(f[0][0], f[0][1], f[0][2], 0), (f[1][0], f[1][1], f[1][2], 4)]
        elif kind == "crest":
            pts += [(x, y, z, 8) for line in rest[0] for x, z, y in line]
        elif kind == "mesh":
            pts += [(x + bx0, y, z + bz0, 1) for x, z, y in rest[0]]
    out_i, out_d = ids.copy(), dat.copy()
    for x, y, z, c in pts:
        xi, zi, yi = int(np.floor(x)), int(np.floor(z)), int(round(y)) + 1
        for px, pz in _images(built, xi, zi):
            i, k = px - x0, pz - z0
            if 0 <= i < ids.shape[0] and 0 <= k < ids.shape[2] and 0 < yi < ids.shape[1]:
                out_i[i, yi, k], out_d[i, yi, k] = 35, c
    return out_i, out_d


def head_marks(built, ids, dat):
    """11: a line of gold across each flight's head on the ground beyond it, and the wool's place as a red wool
    block on the room's floor with a gold block under it, both halves."""
    out_i, out_d = ids.copy(), dat.copy()
    x0, z0 = HO.origin_of(built)
    line = [(x, 19) for x in range(-27, -13)] + [(2, z) for z in range(62, 71)] + [(x, 88) for x in range(2, 11)]
    for x, z in line:
        for px, pz in _images(built, x, z):
            i, k = px - x0, pz - z0
            g = np.nonzero(ids[i, :, k])[0]
            if len(g):
                out_i[i, g.max() + 1, k], out_d[i, g.max() + 1, k] = 41, 0
    wx, wy, wz = WOOL
    for px, pz in _images(built, wx, wz):
        out_i[px - x0, wy, pz - z0], out_d[px - x0, wy, pz - z0] = 35, 14
        out_i[px - x0, wy - 1, pz - z0], out_d[px - x0, wy - 1, pz - z0] = 41, 0
    return out_i, out_d


# ---- the checks, by numbers ------------------------------------------------------------------------------------
def checks(built, ids, sec):
    """The section read off the bare ground (both halves, world ids), each with the coordinates of its worst case."""
    lines = []
    x0, z0 = HO.origin_of(built)
    air = ids == 0

    def col(x, z):
        return ids[x - x0, :, z - z0]

    def step_of(x, z):
        """A flight's step: the block under the first air up from the bottom."""
        return int(np.argmax(col(x, z) == 0)) - 1

    def surface(x, z, below=ROOF):
        c = col(x, z)[:below]
        s = np.nonzero(c)[0]
        return int(s.max()) if len(s) else -1
    # every entry's width at the wall line: columns standable at the floor's height across it, and void across it
    for E in ENTRIES:
        r = E["wall"]
        rows = range(r["z"][0], r["z"][1] + 1) if E["across"] == "x" else range(r["x"][0], r["x"][1] + 1)
        ws, voids = [], []
        for u in rows:
            w = 0
            span = range(r["x"][0] - 3, r["x"][1] + 4) if E["across"] == "x" else range(r["z"][0] - 3, r["z"][1] + 4)
            for v in span:
                x, z = (v, u) if E["across"] == "x" else (u, v)
                c = col(x, z)
                s = surface(x, z, ROOF - 3)
                inside = (r["x"][0] <= x <= r["x"][1]) and (r["z"][0] <= z <= r["z"][1])
                if s > 0 and c[s + 1] == 0 and c[s + 2] == 0 and inside:
                    w += 1
                if inside and not c[:s + 1].all():
                    voids.append((x, z))
            ws.append((w, u))
        least = min(ws)
        lines.append(f"{E['name']} at the wall line ({'z' if E['across'] == 'x' else 'x'} {rows.start}..{rows.stop - 1}): "
                     f"floor width least {least[0]} (at {'z' if E['across'] == 'x' else 'x'} {least[1]}), most "
                     f"{max(ws)[0]}; void across it: {len(voids)} columns" + (f", e.g. {voids[:4]}" if voids else ""))
    # each flight: the height it bridges and its steps' depths, read off the blocks along its middle line
    for F in FLIGHTS:
        r = F["r"]
        mid = (r["x"][0] + r["x"][1]) // 2 if F["along"] == "z" else (r["z"][0] + r["z"][1]) // 2
        us = range(r["z"][0], r["z"][1] + 1) if F["along"] == "z" else range(r["x"][0], r["x"][1] + 1)
        hs = [step_of(mid, u) if F["along"] == "z" else step_of(u, mid) for u in us]
        runs, n = [], 1
        for a, b_ in zip(hs, hs[1:]):
            if a == b_:
                n += 1
            else:
                runs.append(n)
                n = 1
        runs.append(n)
        rises = sorted({abs(b_ - a) for a, b_ in zip(hs, hs[1:]) if a != b_})
        lines.append(f"{F['name']}, along {F['along']} {us.start}..{us.stop - 1} at {'x' if F['along'] == 'z' else 'z'} "
                     f"{mid}: heights {hs[0]}..{hs[-1]}, bridges {max(hs) - min(hs)} (at most 7), rises {rises}, step "
                     f"depths {runs[1:-1]} between a head of {runs[0]} and a foot of {runs[-1]}")
    # the floor solid to the bottom: air under the surface of every floor column of the section
    holes, n_cols = [], 0
    floor = sec.floor | sec.room | sec.door
    for x, z in sec.xz(floor):
        i, k = x - sec.x0, z - sec.z0
        h = int(sec.H[i, k]) if sec.floor[i, k] else ROOM["floor"]
        for px, pz in _images(built, x, z):
            n_cols += 1
            holes += [(px, int(y), pz) for y in np.nonzero(col(px, pz)[:h + 1] == 0)[0]]
    lines.append(f"the floor solid to the bottom: {len(holes)} air blocks under the surface of {n_cols} floor columns "
                 f"(the lane, the landing, the crossing, the flights, the door and the room, both halves)"
                 + (f", e.g. {holes[:4]}" if holes else ""))
    # the roof: its underside's height in every roofed column, and the ground over it
    unders, covers = {}, {}
    for x, z in sec.xz(sec.roofed):
        c = col(x, z)
        b = np.nonzero(c == 7)[0]
        y = int(b.max()) if len(b) else -1
        unders.setdefault(y, []).append((x, z))
        covers.setdefault(int((c[y + 1:] != 0).sum()) if y >= 0 else -1, []).append((x, z))
    lines.append(f"the roof over {int(sec.roofed.sum())} roofed columns: bedrock at y "
                 + ", ".join(f"{y} in {len(v)}" + (f" (e.g. {v[:3]})" if len(unders) > 1 else "") for y, v in sorted(unders.items()))
                 + f"; ground over it: least {min(covers)} blocks (at {covers[min(covers)][0]}), most {max(covers)}")
    # the clear height over the lane
    hs = []
    for x, z in sec.xz(sec.M(LANE)):
        s = surface(x, z, ROOF - 3)
        above = np.nonzero(col(x, z)[s + 1:])[0]
        hs.append((int(above[0]) if len(above) else -1, (x, s, z)))
    lines.append(f"the clear height over the lane, {len(hs)} columns: least {min(hs)[0]} (at {min(hs)[1]}), most "
                 f"{max(hs)[0]} (at {max(hs)[1]})")
    # the fill: every stone block under the roof that is neither floor nor bedrock, and how far it lies (square
    # distance, along its own layer) from the hall's side, its air or its floor; 2 means a run of 2 to the bedrock
    from scipy import ndimage as ndi
    worst, n_fill = (0, None), 0
    rf = np.zeros((ids.shape[0], ids.shape[2]), bool)
    fl = np.zeros_like(rf)
    for x, z in sec.xz(sec.roofed):
        for px, pz in _images(built, x, z):
            rf[px - x0, pz - z0] = True
    for x, z in sec.xz(floor):
        for px, pz in _images(built, x, z):
            fl[px - x0, pz - z0] = True
    lp = np.zeros_like(rf)                                   # the lips: the opening's edge, neither fill nor floor
    for lip in sec.lips:
        for x, z in sec.xz(lip):
            for px, pz in _images(built, x, z):
                lp[px - x0, pz - z0] = True
    for y in range(1, ROOF):
        lay = ids[:, y, :]
        fl_ = fl | lp if y >= ROOF - PLAN["lip"] else fl
        hall = rf & ((lay == 0) | fl_)
        stone = rf & ~fl_ & (lay != 0) & (lay != 7)
        if not stone.any():
            continue
        d = ndi.distance_transform_cdt(~hall, metric="chessboard")
        n_fill += int(stone.sum())
        dm = np.where(stone, d, 0)
        if dm.max() > worst[0]:
            i, k = np.unravel_index(np.argmax(dm), dm.shape)
            worst = (int(dm.max()), (int(i) + x0, y, int(k) + z0))
    lines.append(f"the fill under the roof, {n_fill} stone blocks neither floor nor bedrock: the farthest lies "
                 f"{worst[0]} from the hall's air or floor (at {worst[1]}; at most 2)")
    # the outside ground against the hidden faces: columns beside the outline whose ground stops below the cover
    shown = []
    from scipy import ndimage as ndi
    ring = ndi.binary_dilation(sec.outline, np.ones((3, 3), bool)) & ~sec.outline & ~sec.M(FRONT) & ~sec.floor \
        & ~sec.void & ~sec.M(RAMP)
    for x, z in sec.xz(ring):
        if x < -36 or surface(x, z, 64) < 0:              # the map's edge, and the void past the land's outline
            continue
        s = surface(x, z, 64)
        if s < ROOF + 1:
            shown.append((s, (x, z)))
    lines.append(f"the hidden faces: {int(ring.sum())} columns a block outside the outline (bar the north face's front, the flights, the voids "
                 f"and the map's edge), {len(shown)} with ground below y {ROOF + 1}"
                 + (f"; lowest {min(shown)[0]} at {min(shown)[1]}, e.g. {sorted(shown)[:6]}" if shown else ""))
    # the ground round the section: no regular terrace, the land over the roof, the forecourt, the land east of the gap
    h = np.full((sec.nx, sec.nz), -1)
    for i in range(sec.nx):
        for k in range(sec.nz):
            h[i, k] = surface(i + sec.x0, k + sec.z0, 64)
    dist = ndi.distance_transform_cdt(~sec.outline, metric="chessboard")
    skip = ((sec.flight | sec.void) & ~sec.roofed) | sec.M(RAMP) | sec.cheeks() | (h < 1)
    near = (dist <= 12) & ~skip
    best = (0, None)
    for axis in (0, 1):
        H2, N2 = (h, near) if axis == 0 else (h.T, near.T)
        for j in range(H2.shape[1]):
            run, sign, start = 0, 0, 0
            for i in range(1, H2.shape[0]):
                dd = int(H2[i, j] - H2[i - 1, j])
                if N2[i, j] and N2[i - 1, j] and abs(dd) == 1 and (dd == sign or run == 0):
                    if run == 0:
                        start = i - 1
                    run, sign = run + 1, dd
                else:
                    run, sign = (1, dd) if N2[i, j] and N2[i - 1, j] and abs(dd) == 1 else (0, 0)
                    start = i - 1
                if run > best[0]:
                    a_, b_ = (start, j), (i, j)
                    if axis == 1:
                        a_, b_ = (j, start), (j, i)
                    best = (run, (a_[0] + sec.x0, a_[1] + sec.z0), (b_[0] + sec.x0, b_[1] + sec.z0))
    lines.append(f"one-block steps in a row, along x or z, within 12 of the outline (flights, ramp, cheek walls and voids "
                 f"left out): the longest run is {best[0]}" + (f", from {best[1]} to {best[2]}" if best[1] else "")
                 + " (fewer than 4 wanted)")
    ro = sec.roofed
    hr = np.where(ro, h, 999)
    i, k = np.unravel_index(np.argmin(hr), hr.shape)
    i2, k2 = np.unravel_index(np.argmax(np.where(ro, h, -1)), hr.shape)
    lines.append(f"the ground over the roof: least {int(h[i, k])} at ({i + sec.x0}, {k + sec.z0}), most {int(h[i2, k2])} "
                 f"at ({i2 + sec.x0}, {k2 + sec.z0}), median {int(np.median(h[ro]))}")
    fc = sec.M(FORECOURT)
    lines.append(f"the forecourt plateau x {FORECOURT['x'][0]}..{FORECOURT['x'][1]}, z {FORECOURT['z'][0]}..{FORECOURT['z'][1]}"
                 f" ({FORECOURT['x'][1] - FORECOURT['x'][0] + 1} by {FORECOURT['z'][1] - FORECOURT['z'][0] + 1}): "
                 f"ground {sorted(set(h[fc].tolist()))}")
    ea = sec.M(R(-5, 10, 20, 46)) & ~sec.outline
    he = np.where(ea, h, 999)
    i, k = np.unravel_index(np.argmin(he), he.shape)
    lines.append(f"the land east of the wide gap, x -5..10, z 20..46 outside the outline: least ground {int(h[i, k])} at "
                 f"({i + sec.x0}, {k + sec.z0}), median {int(np.median(h[ea]))}, most {int(h[ea].max())}")
    # the lip over the attackers' entry: its x extent, row by row, from the wall west of the flight to the gap's east
    lo_ = PLAN["lip"]
    xs = {}
    for z in range(31, 34):
        xs[z] = [x for x in range(-40, 10) if (x - x0) in range(ids.shape[0])
                 and all(ids[x - x0, y, z - z0] != 0 for y in range(ROOF - lo_, ROOF))]
    lipm = sec.lips[0]
    lx = sorted({x for x, _z in sec.xz(lipm)})
    holes = sorted({(x, z) for z, v in xs.items() for x in range(-27, -5) if x not in v})
    walls = all(x in xs[z] for z in xs for x in (-28, -5))
    lines.append(f"the lip over the attackers' entry: drawn x {lx[0]}..{lx[-1]}, z 31..33, solid y {ROOF - lo_}..{ROOF - 1}; "
                 f"columns across the opening x -27..-6 (the flight x -27..-14, the wide gap x -13..-6) not solid there: "
                 f"{len(holes)}{' ' + str(holes[:6]) if holes else ''}; meets solid wall at x -28 and x -5 in every row: "
                 f"{'yes' if walls else 'no'}")
    # the ground over the roof near the north face
    nf = sec.roofed & sec.M(R(-40, 40, 31, 36))
    hn = np.where(nf, h, 999)
    i, k = np.unravel_index(np.argmin(hn), hn.shape)
    lines.append(f"the ground over the roof within 6 of the north face (z 31..36): least {int(h[i, k]) - ROOF} above the "
                 f"roof (ground {int(h[i, k])}) at ({i + sec.x0}, {k + sec.z0}), median {int(np.median(h[nf])) - ROOF}, "
                 f"over {int(nf.sum())} columns")
    # the west edge: every x -37 column over the outline, bar the openings, has ground over the roof
    bare_ = []
    for k in range(sec.nz):
        z = k + sec.z0
        i = -37 - sec.x0
        if not (0 <= i < sec.nx) or not sec.outline[i, k] or any(sec.M(o)[i, k] for o in PLAN["openings"]):
            continue
        if h[i, k] <= ROOF + COVER:
            bare_.append((z, int(h[i, k])))
    n37 = sum(1 for k in range(sec.nz) if 0 <= -37 - sec.x0 < sec.nx and sec.outline[-37 - sec.x0, k])
    lines.append(f"the west edge, x -37: {n37} columns over the outline, {len(bare_)} outside the two openings with no "
                 f"ground above the roof's cover" + (f": {bare_[:12]}" if bare_ else "") + " (0 wanted)")
    lines.append(f"no bedrock under void: bedrock at y 0 in {int((ids[:, 0, :] == 7).sum())} columns, "
                 f"{int(((ids[:, 0, :] == 7) & (ids[:, 1, :] == 0)).sum())} of them with air over them")
    lines.append(f"block 36 on the whole board: {int((ids == 36).sum())}")
    lines += walks(built, ids, sec)
    return lines


def walks(built, ids, sec):
    """The walks on foot, dropping at most 3, the middle third of the teams' gap bridged: from the spawn and from
    the middle to the wool room by each entry (the other shut), and from the spawn to the monument."""
    bd = built.board
    x0, z0 = HO.origin_of(built)
    sx, sy, sz = ids.shape
    m = np.zeros((sx, sz), bool)
    g = bd["gap"]
    m[MID_BUILD[0] - x0:MID_BUILD[1] - x0 + 1, -g - z0:g - z0] = True
    rules = MoveRules(build=(m, (11, 14)), max_drop=3)
    top = lambda x, z: int(np.nonzero(ids[x - x0, :, z - z0])[0].max()) + 1  # noqa: E731

    def near(d, x, z, y=None, r=1):
        best = None
        for xx in range(x - r, x + r + 1):
            for zz in range(z - r, z + r + 1):
                for yy in (range(sy) if y is None else range(y - 1, y + 2)):
                    v = d[xx - x0, yy, zz - z0]
                    if v >= 0 and (best is None or v < best):
                        best = v
        return best

    def shut(E):
        out = ids.copy()
        r = E["wall"]
        for x in range(r["x"][0], r["x"][1] + 1):
            for z in range(r["z"][0], r["z"][1] + 1):
                for px, pz in _images(built, x, z):
                    out[px - x0, :ROOF, pz - z0] = 1
        return out
    starts = {"the spawn": (SPAWN[0], top(SPAWN[0], SPAWN[1]), SPAWN[1]), "the middle": (0, top(0, g), g)}
    wx, wy, wz = WOOL
    out = ["walks on foot, dropping at most 3, the middle third of the teams' gap bridged:"]
    for name, s in starts.items():
        d_all = walk(ids, [s], x0, z0, rules)
        parts = [f"to the monument's flat {near(d_all, MONUMENT[0], MONUMENT[1], r=3)}",
                 f"to the wool {near(d_all, wx, wz, wy)}"]
        for E, other in ((ENTRIES[0], ENTRIES[1]), (ENTRIES[1], ENTRIES[0])):
            d = walk(shut(other), [s], x0, z0, rules)
            parts.append(f"by {E['name']} alone {near(d, wx, wz, wy)}")
        out.append(f"  from {name} {s}: " + "; ".join(parts) + " moves")
    foe = (-1 - SPAWN[0], top(-1 - SPAWN[0], -1 - SPAWN[1]), -1 - SPAWN[1])
    d = walk(ids, [foe], x0, z0, rules)
    da = walk(shut(ENTRIES[1]), [foe], x0, z0, rules)
    out.append(f"  from the enemy's spawn {foe}: to this wool {near(d, wx, wz, wy)} moves, by the attackers' entry "
               f"alone {near(da, wx, wz, wy)}")
    return out


def road_end(built):
    """Where the main road ends, and whether it is on the spawn's claimed ground."""
    c = built.roads[0]["c"]
    bx, bz = int(np.floor(c[-1][0])), int(np.floor(c[-1][2]))
    b = SPAWN_CLAIM
    d = max(b["x"][0] - bx, bx - b["x"][1], b["z"][0] - bz, bz - b["z"][1], 0)
    return [f"the main road ends at block ({bx}, {round(float(c[-1][1]))}, {bz}): "
            + ("on" if d == 0 else f"{d} blocks short of") + f" the spawn's claimed ground (x {b['x'][0]}..{b['x'][1]}, "
            f"z {b['z'][0]}..{b['z'][1]})"]


def road_clear(built, sec, flat_cols):
    """The main road's columns inside the section's outline or on the forecourt or the defenders' flat place."""
    a = built.shots[-1][1]
    road = (a == A.PATH).any(axis=1)
    out = []
    for nm, m in (("the section's outline", sec.outline), ("the forecourt and the defenders' flat place", flat_cols)):
        hit = sec.xz(road & m)
        out.append(f"the main road on {nm}: {len(hit)} columns" + (f", e.g. {hit[:4]}" if hit else ""))
    return out


# ---- the build ----------------------------------------------------------------------------------------------------
STEP_NAMES = {
    "a": "10a the section's floor: the lane with its one change, the landing and the crossing cut into the block "
         "the outline stands for, the land over it kept",
    "b": "10b the void: 3 round the inside floor, the wide gap beside the attackers' flight, the two west openings",
    "c": "10c the bands: 2 of fill round floor and void, 1 of bedrock round the fill, ending 3 past each entry's face",
    "d": "10d the flat roof at y 24 with 2 of cover, and a lip 3 deep over each entry",
    "e": "10e the wool room in the end wall: its own bedrock box, its door the lane's width",
    "f": "10f the flights: the attackers' from the forecourt, the defenders' from their flat place, the ramp from the "
         "spawn's level",
    "g": "10g the cheek walls beside the flights, and the land met against the hidden faces as a steep cut"}


def _flat_mask(sec, names):
    m = np.zeros((sec.nx, sec.nz), bool)
    for F in FLATS:
        if F["name"] in names:
            (a, b), (c, d) = (F["outline"][0][0], F["outline"][1][0] - 1), (F["outline"][0][1], F["outline"][2][1] - 1)
            m |= sec.M(R(a, b, c, d))
    return m


def build(handover_dirs=(), version=None):
    b = board()
    path = os.path.join(BOARDS, f"{NAME}.json")
    with open(path, "w", encoding="utf8") as f:
        json.dump(b, f, indent=1)
    out = os.path.join(RENDERS, "hybrid-r5")
    os.makedirs(out, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    lines += built.report + SW.closing_lines(built)
    names = [s[0] for s in built.shots]
    base = names.index(SW.STEPS[11])                         # 8b: the land with its water and painted paths
    _n, a, _m, st = built.shots[base]
    a, st = a.copy(), st.copy()
    extra = np.zeros(a.shape, np.uint8)
    V = A.Volume(x0=built.board["box"]["x"][0], z0=0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a)
    sec = Section(PLAN, V.x0, V.z0, V.nx, V.nz)
    mine = []

    def shot(key, line):
        lines.append(f"{STEP_NAMES[key].split(':')[0]}: {line}")
        mine.append((STEP_NAMES[key], V.a.copy(), st.copy(), extra.copy()))
    nfl, glo, ghi = sec.lay_floor(V, st, extra)
    shot("a", f"{nfl} floor columns under the roof; the outline {int(sec.outline.sum())} columns, its ground {glo}..{ghi}")
    shot("b", f"{sec.lay_void(V, st, extra)} void columns")
    nf, nb = sec.lay_bands(V, st, extra)
    shot("c", f"{nf} fill columns, {nb} bedrock columns")
    shot("d", f"{sec.lay_roof(V, st, extra)} roofed columns")
    shot("e", f"{sec.lay_room(V, st, extra)} room columns, {int(sec.room_bed.sum())} of its bedrock ring")
    ramp_h = Section(dict(PLAN, floor=[dict(RAMP, kind="flight")]), V.x0, V.z0, V.nx, V.nz)
    shot("f", f"{sec.lay_flights(V, st, extra, more=[(ramp_h.floor, ramp_h.H)])} flight columns")
    road = (V.a == A.PATH).any(axis=1)
    from pgmvox.ground.stepwise.finish import painted_cols
    protect = (road | painted_cols(V, built.board["painted"]) | sec.floor | ramp_h.floor | sec.void
               | _flat_mask(sec, [F["name"] for F in FLATS]) | sec.room | sec.room_bed | sec.door)
    for F in built.board["flats"]:
        if "cx" in F:
            I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
            protect |= (I + 0.5 - F["cx"]) ** 2 + (K + 0.5 - F["cz"]) ** 2 <= 7 ** 2
    laid, nc = sec.lay_outside(V, st, extra, ~sec.M(FRONT), protect)
    out_ = ((sec.flight | sec.void) & ~sec.roofed) | sec.M(RAMP) | sec.cheeks()
    nb_, left = sec.break_runs(V, st, (protect & ~sec.roofed) | out_, leave_out=out_)
    shot("g", f"{laid} blocks laid against the faces, {nc} cheek wall columns, {nb_} columns evened out of a run of "
              f"one-block steps (the longest left {left})")
    st[V.a == A.AIR] = 0
    a_m = built.shots[names.index(SW.STEPS[12])][1]
    fin = V.a.copy()
    with_marks = fin.copy()
    mk = np.isin(a_m, (A.MONUMENT, A.SPAWN))
    with_marks[mk] = a_m[mk]

    # the steps as the hand-over has them: the package's up to 8b, the plan's marks, the section's, the marks, bare
    steps = []
    for j, (nm, a_, mk_, st_) in enumerate(built.shots[:base + 1]):
        ids, dat = coloured(built, a_, st_, np.zeros(a_.shape, np.uint8))
        ids, dat = clicks(built, ids, dat, mk_)
        steps.append(HO.step(nm, ids, dat, "ground"))
        if j == 0:
            mi, md = place_marks(built, ids, dat, sec)
            steps.append(HO.step("1b the wool section's plan marked: floor, flights, void, fill, bedrock, room, lips, "
                                 "the roof's outline", mi, md, "marks"))
    steps[3]["kind"] = "marks"                              # 3: the first pass's clicks lay nothing
    for j in range(4, len(steps)):                          # a step whose blocks are the step before's lays nothing
        if steps[j]["kind"] == "ground" and np.array_equal(steps[j]["ids"] != 0, steps[j - 1]["ids"] != 0):
            steps[j]["kind"] = "marks"
    parts = sec.parts(V.ny)
    for nm, a_, st_, ex_ in mine:
        ids, dat = coloured(built, a_, st_, ex_, parts)
        steps.append(HO.step(nm, ids, dat, "ground"))
    ids, dat = coloured(built, with_marks, st, extra, parts)
    ids, dat = head_marks(built, ids, dat)
    steps.append(HO.step("11 the spawn, the monument, each flight's head and the wool's place marked", ids, dat,
                         "marks"))
    bids, bdat = bare(built, fin, extra)
    steps.append(HO.step("12 the bare ground the build stands on", bids, bdat, "ground"))
    lines += checks(built, bids, sec)
    lines += road_end(built)
    lines += road_clear(built, sec, _flat_mask(sec, ["forecourt", "defenders' flat place"]))

    places, objectives = handover_docs(built, sec)
    targets = [os.path.join(HANDOVER, NAME)] + list(handover_dirs)
    for t in targets:
        os.makedirs(t, exist_ok=True)
        for fn in os.listdir(t):
            if fn.startswith("step-"):
                os.remove(os.path.join(t, fn))
        g = HO.write(t, built, steps, places, objectives, name=NAME, version=version)
        with open(os.path.join(t, "READY"), "w", encoding="utf8") as f:
            f.write("\n".join([t, f"board {NAME}" + (f", version {version}" if version else "")
                               + " (the hybrid hand-over; boards/map-hybrid-r4.json is the walked round 4 and stays)",
                               "the studio stands on the last ground step; places.json and objectives.json are team "
                               "red's half (z >= 0), team blue's follows by rot_180",
                               f"size {g['size']} origin {g['origin']} symmetry {g['symmetry']} centre {g['centre']}",
                               *[f"{s['file']} {s['kind']} {s['name']}" for s in g["steps"]]]) + "\n")
    renders(built, steps, mine, out, sec, fin)
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return built, steps


def handover_docs(built, sec):
    bd = built.board

    def box(r, **kw):
        return dict(shape="box", points=[[r["x"][0], r["z"][0]], [r["x"][1], r["z"][1]]], **kw)
    ring = []                                                # the roof's outline as a ring of corners
    xs = [(k + sec.z0, int(np.nonzero(sec.roofed[:, k])[0].min()) + sec.x0,
           int(np.nonzero(sec.roofed[:, k])[0].max()) + sec.x0) for k in range(sec.nz) if sec.roofed[:, k].any()]
    for z, lo, hi in xs:
        ring.append([hi + 1, z])
        ring.append([hi + 1, z + 1])
    for z, lo, hi in reversed(xs):
        ring.append([lo, z + 1])
        ring.append([lo, z])
    pts = [p for j, p in enumerate(ring) if not (0 < j < len(ring) - 1 and (ring[j - 1][0] == p[0] == ring[j + 1][0]
                                                                           or ring[j - 1][1] == p[1] == ring[j + 1][1]))]
    extra = [dict(id="wool-section", name="the wool section under its flat roof", shape="ring", kind="hall",
                  floor=10, points=pts),
             box(PLAN["floor"][0], id="wool-landing", name="the landing inside the attackers' entry", kind="lane", floor=7),
             box(LANE, id="wool-lane", name="the wool lane: y 7 to z 49, 3 up over z 50..55, y 10 on", kind="lane",
                 floor=10),
             box(FLIGHTS[0]["r"], id="attackers-flight", name="the attackers' flight, from the forecourt", kind="stair",
                 floor=7),
             box(FLIGHTS[1]["r"], id="defenders-flight", name="the defenders' flight, from their flat place",
                 kind="stair", floor=10),
             box(PLAN["floor"][4], id="defenders-crossing", name="the crossing over the east void", kind="lane",
                 floor=10),
             box(RAMP, id="ramp", name="the ramp from the spawn's level onto the defenders' flat place", kind="stair",
                 floor=17),
             box(ROOM, id="wool-room", name="wool room", kind="room", floor=10),
             box(ROOM["door"], id="wool-door", name="the wool room's door through the end wall")]
    extra += [box(v, id=HO.slug(v["why"]), name=v["why"]) for v in PLAN["void_add"] + PLAN["openings"]]
    bd2 = copy.deepcopy(bd)
    P = HO.places_of(bd2, extra)
    for p in P["places"]:
        if p["id"] == "road":
            p["name"] = "the main road"
        if p["shape"] == "point" and p["id"] in ("spawn", "monument", "wool-slot"):
            p["name"] = {"spawn": "the spawn", "monument": "the monument", "wool-slot": "the wool's monument"}[p["id"]]
    g = bd["gap"]
    x0, x1 = bd["box"]["x"]
    O = HO.objectives_of(bd, mode="dtm+ctw")
    O["spawn"]["flat"] = "spawn-flat"
    for m in O["monuments"]:
        m["flat"] = "monument-flat"
    D = ROOM["door"]
    O["wools"] = [dict(at=list(WOOL), room="wool-room",
                       room_box=[[ROOM["x"][0], ROOM["floor"], ROOM["z"][0]],
                                 [ROOM["x"][1], ROOM["floor"] + ROOM["clear"] + 1, ROOM["z"][1]]],
                       doors=[dict(at=[(D["x"][0] + D["x"][1]) // 2, ROOM["floor"], D["z"][0]], faces=[0, -1],
                                   width=D["x"][1] - D["x"][0] + 1, height=ROOM["clear"],
                                   why="the door through the end wall, where the lane arrives")])]
    O["entrances"] = [dict(at=[-21, 14, 20], place="attackers-flight", faces=[0, -1],
                           why="the attackers' flight's head on the forecourt"),
                      dict(at=[1, 17, 66], place="defenders-flight", faces=[1, 0],
                           why="the defenders' flight's head on their flat place"),
                      dict(at=[6, 24, 87], place="ramp", faces=[0, 1], why="the ramp's head on the spawn's level")]
    O["build_zones"] = [dict(box=[[MID_BUILD[0], -g], [MID_BUILD[1], g - 1]], over="void",
                             why="the middle third of the gap between the teams")]
    O["void"] = [dict(box=[[x0, -g], [x1, g - 1]], why="the gap between the teams")] + [
        dict(box=[[v["x"][0], v["z"][0]], [v["x"][1], v["z"][1]]], why=v["why"])
        for v in PLAN["void_add"] + PLAN["openings"]]
    O["bedrock_box"] = dict(outline=pts, roof=ROOF, cover=COVER, bands=dict(void=3, fill=2, bed=1),
                            room=dict(box=[[ROOM["x"][0], ROOM["z"][0]], [ROOM["x"][1], ROOM["z"][1]]],
                                      roof=ROOM["floor"] + ROOM["clear"] + 1),
                            openings=["attackers-flight", "defenders-flight", "wool-door"])
    O["drawn"] = "team red's half; team blue's follows by rot_180 about (-0.5, -0.5)"
    return P, O


# ---- the pictures -------------------------------------------------------------------------------------------------
def annotate(path, x0, z0, nx, nz, s=6, top=58, caption="north is -z (left, toward the middle), south +z (right, the "
                                                          "back), east +x (up), west -x (down, the map's edge)"):
    """Axis numbers every 10 blocks and a compass on a map `top_map` wrote: north is -z (left), east +x (up)."""
    from PIL import Image, ImageDraw
    im = Image.open(path).convert("RGB")
    W, H = im.size
    pad_l, pad_b = 46, 70
    out = Image.new("RGB", (W + pad_l + 170, H + pad_b), (24, 24, 30))
    out.paste(im, (pad_l, 0))
    d = ImageDraw.Draw(out)
    for z in range(z0 - z0 % 10, z0 + nz, 10):
        if z < z0:
            continue
        X = pad_l + (z - z0 + 0.5) * s
        d.line([X, H, X, H + 6], fill=(255, 255, 255))
        d.text((X - 10, H + 8), f"z {z}", fill=(255, 255, 255))
    for x in range(x0 - x0 % 10, x0 + nx, 10):
        if x < x0:
            continue
        Y = top + (nx - 1 - (x - x0) + 0.5) * s
        d.line([pad_l - 6, Y, pad_l, Y], fill=(255, 255, 255))
        d.text((2, Y - 6), f"x {x}", fill=(255, 255, 255))
    cx, cy = W + pad_l + 80, top + 70
    for dx, dy, t in ((-1, 0, "N (-z)"), (1, 0, "S (+z)"), (0, -1, "E (+x)"), (0, 1, "W (-x)")):
        d.line([cx, cy, cx + dx * 34, cy + dy * 34], fill=(255, 255, 255), width=3 if dx < 0 else 1)
        d.text((cx + dx * 36 - (26 if dx < 0 else 0) - (6 if dx > 0 else 14) * (dx >= 0), cy + dy * 46 - 6), t,
               fill=(255, 90, 90) if dx < 0 else (255, 255, 255))
    d.text((pad_l, H + 30), caption, fill=(220, 220, 220))
    out.save(path)


def renders(built, steps, mine, out, sec, fin):
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    nx, nz = fin.shape[0], fin.shape[2]

    def tmap(a, stem, title, marks=()):
        p = os.path.join(out, f"{stem}-map.png")
        top_map(a, p, f"{bd['name']}, {title}", list(marks), X0, Z0, bd["box"]["floor"])
        annotate(p, X0, Z0, nx, nz)
    for fn in os.listdir(out):                               # last round's pictures that no step makes any more
        if fn.endswith(".png"):
            os.remove(os.path.join(out, fn))
    for nm, a, marks, _st in built.shots:
        tmap(a, nm.split()[0], nm, marks)
    for nm, a, _st, _ex in mine:
        tmap(a, nm.split()[0], nm)
    for y in (13, 23):
        cut = fin.copy()
        cut[:, y + 1:, :] = A.AIR
        tmap(cut, f"plan-y{y}", f"the board cut at y {y} and seen from above")
    x0, z0 = HO.origin_of(built)
    secbox = (max(-37, x0), 14, 16, 97)
    for s in steps:
        stem = s["name"].split()[0]
        ids8 = np.minimum(s["ids"], 255).astype(np.uint8)
        iso_(ids8, s["dat"], x0, z0, os.path.join(out, f"{stem}-iso.png"), scale=3, corner="se", ymin=1)
        if stem[:2] in ("10", "11", "12") or stem == "1b":
            iso_(ids8, s["dat"], x0, z0, os.path.join(out, f"{stem}-section-se.png"), scale=6, corner="se", ymin=0,
                 box=secbox)
    last = steps[-3]                                         # 10g: the stages' colours and bedrock, no marks
    ids8 = np.minimum(last["ids"], 255).astype(np.uint8)
    for corner in ("ne", "sw"):
        iso_(ids8, last["dat"], x0, z0, os.path.join(out, f"open-y23-{corner}.png"), scale=6, corner=corner,
             box=secbox, ymin=0, ymax=ROOF - 1)
    iso_(ids8, last["dat"], x0, z0, os.path.join(out, "xray-section-se.png"), scale=6, corner="se", box=secbox,
         xray=True)
    for corner in ("se", "nw", "ne"):
        iso_(ids8, last["dat"], x0, z0, os.path.join(out, f"half-{corner}.png"), scale=4, corner=corner,
             box=(x0, 0, x0 + 73, 97))
    iso_(ids8, last["dat"], x0, z0, os.path.join(out, "face-north.png"), scale=7, corner="nw", box=(x0, 6, 6, 50))
    iso_(ids8, last["dat"], x0, z0, os.path.join(out, "face-east.png"), scale=6, corner="ne", box=(-16, 26, 18, 95))
    marked = steps[-2]
    iso_(np.minimum(marked["ids"], 255).astype(np.uint8), marked["dat"], x0, z0,
         os.path.join(out, "wool-room-open.png"), scale=10, corner="sw", box=(-30, 74, -15, 95), ymin=0, ymax=12)
    from pgmvox.core.world import World
    w = World(x0, z0, last["ids"].shape[0], last["ids"].shape[2], sy=last["ids"].shape[1])
    w.ids[:], w.dat[:] = last["ids"], last["dat"]
    RR.cutaway(w, os.path.join(out, "cutaway-lane.png"), [(-21, 9), (-21, 96)], ymin=0, ymax=40, scale=6,
               title="along the attackers' flight and the lane's centre line, x -21, looking east: the forecourt, the "
                     "flight, the lip, the landing, the change, the end wall, the door, the room")
    RR.cutaway(w, os.path.join(out, "cutaway-defenders.png"), [(-37, 66), (16, 66)], ymin=0, ymax=40, scale=8,
               title="through the defenders' flight, z 66, looking south: the west opening, the lane, the crossing, "
                     "the lip, the flight, the flat place, the wall up to the spawn's level")
    RR.cutaway(w, os.path.join(out, "cutaway-across.png"), [(-37, 58), (10, 58)], ymin=0, ymax=40, scale=8,
               title="across the lane at z 58, looking south: the pillar's core, the west void, the lane, the east "
                     "void, the bands, the risen ground")


def iso_(ids, dat, x0, z0, path, **kw):
    RR.iso(ids, dat, x0, z0, path, **kw)
    RR.trim(path)


def main():
    dirs = [sys.argv[sys.argv.index("--handover") + 1]] if "--handover" in sys.argv else []
    version = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else None
    build(dirs, version)


if __name__ == "__main__":
    main()
