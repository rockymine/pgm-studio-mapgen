"""The destroy-the-monument and capture-the-wool hybrid with its wool section as a structure: round 4's land, a
marked stair down from the end of a road, a void gap across the section's start, a lane 9 wide floating between
two voids, the wool room at its end, and the whole section walled and roofed in bedrock under dead ground.

    python map_hybrid_r5.py [--handover <dir>] [--version <line>]
        # writes boards/map-hybrid-r5.json, renders/maps/hybrid-r5/ (the per-step maps, the pictures, checks.txt)
        # and the hand-over to the studio's build in handover/map-hybrid-r5/ (and <dir> when given)

The board is round 4 of `map_hybrid.py` (`board(4)`) less its cave, its boxes and the hall's painted path, with
the west road branch ending at the stair's head and the section given to the stepwise build as one held space
(`spaces`, kind `hall`): its footprint is held solid to its roof, the mesh covers it, and step 7e carves it with
its gate and its voids (`hole` openings). What the package has no key for is done here as steps of its own, after
7e, on the drawn half:

    10a  the section's height: the roof follows the ground, two blocks under it, and the inside is cut up to it
    10b  the lane and the room floating: 4 blocks of floor, block 36 at the bottom, void under them
    10c  the two stairs, cut open to the sky: down from the road's end to the gate, up from the room's east gate
    10d  the bedrock box: the wall's middle ring and the roof bedrock, two rings of fill inside, cover outside

The section, in the drawn half (team red), floor block y 10 (a player stands at 11):

    the stair      x -19..-11 from a landing at z 30 (y 10) up to the ground at the road's end, about z 25
    the gate       south wall, x -19..-11, z 31..35, 6 high
    the void gap   x -30..-11, z 36..39: across the whole first arm, 4 long, a build zone
    the lane       9 wide: its first leg x -27..-11, z 40..48, west to the corner at x -27..-19; its second leg
                   x -27..-19, z 49..76, north; void 3 wide beside both legs
    the wool room  x -30..-16, z 77..91 (15 by 15): the lane's mouth on its south, a gate on its east
    the gate 2     east wall, x -15..-11, z 86..90, 4 high
    the stair 2    z 86..90 from a landing at x -10 (y 10) east up to the ground below the spawn
    the box        walls 5 rings round the inside: fill, fill, bedrock, cover, cover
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
from pgmvox.ground.stepwise import spaces as SP  # noqa: E402
from pgmvox.ground.stepwise.board import STAGE_ID, blocks_of  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.read.walk import MoveRules, walk  # noqa: E402

import map_hybrid as MH  # noqa: E402

NAME = "map-hybrid-r5"
L = 10                                   # the section's floor block; a player stands at L + 1
CLEAR = 13                               # the clear height over the lane, at the least
ARMS = (dict(x=(-30, -11), z=(36, 51)),  # the section's inside, inclusive: the first leg's arm, east-west
        dict(x=(-30, -16), z=(36, 91)))  # and the second's with the room, north
INSIDE = dict(x=(-30, -11), z=(36, 91))  # the inside's bounds
LANE_A = dict(x=(-27, -11), z=(40, 48))  # the lane's first leg, from over the gap west to the corner
LANE_B = dict(x=(-27, -19), z=(40, 76))  # its second, from the corner north to the room
LANES = (LANE_A, LANE_B)
LANE = LANE_B
GAP = dict(x=(-30, -11), z=(36, 39))     # the void gap between the gate and the lane, across the whole arm
VOIDS = (dict(x=(-30, -28), z=(40, 76), why="the void west of the lane"),
         dict(x=(-18, -11), z=(49, 51), why="the void north of the lane's first leg"),
         dict(x=(-18, -16), z=(52, 76), why="the void east of the lane's second leg"))
ROOM = dict(x=(-30, -16), z=(77, 91))
GATE = dict(x=(-19, -11), z=(31, 35), height=6)
STAIR = dict(x=(-19, -11), foot=30)      # the landing's row, in front of the gate's cut
INSIDE_POLY = [[-30, 36], [-10, 36], [-10, 52], [-15, 52], [-15, 92], [-30, 92]]
GATE2 = dict(x=(-15, -11), z=(86, 90), height=4)   # the room's second way in, on its east side
STAIR2 = dict(z=(86, 90), foot=-10)      # its landing's column; it climbs east toward the spawn
GATES = (GATE, GATE2)
RINGS = ("fill", "fill", "bedrock", "cover", "cover")
SLAB = 4                                 # the lane's and the room's floor, blocks thick
COVER = 2                                # ground over the roof
BEDROCK, UNBREAKABLE = 1, 2              # the extra layer's codes
MID_BUILD = (-16, 15)                    # the build zone's x over the gap between the teams: the middle third


def _poly(r):
    (x0, x1), (z0, z1) = r["x"], r["z"]
    return [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]


def board():
    b = MH.board(4)
    b["name"] = NAME
    b["notes"] = ("A DTM + CTW hybrid half, half turn, round 4's land; the wool reached by a marked stair, a void gap, "
                  "a lane floating between voids and a room, walled and roofed in bedrock.")
    b.pop("caves")
    b["boxes"] = []
    b["painted"] = []
    main = copy.deepcopy(b["roads"][0])
    main["notes"] = "the main path, from the land's edge at the gap onto the spawn's flat"
    main["knots"].append([11, 24, 88])                       # its end on the spawn's claimed ground
    b["roads"] = [
        main,
        {"notes": "east, onto the monument's plate", "knots": [[-2, 15, 40], [6, 16, 44], [18, 16, 48]]},
        {"notes": "west, from the main path to the head of the stair down to the wool section",
         "knots": [[2, 13, 24], [-6, 14, 22], [-15, 15, 23]]}]
    b["flats"] = [F for F in b["flats"] if F["name"] in ("spawn", "monument")]
    b["crests"] = [c for c in b["crests"] if "east ridge" in c["notes"]] + [
        {"notes": "the west mountain's back, beside the room", "points": [[-46, 86, 46], [-40, 84, 42],
                                                                         [-37, 82, 38]]}]
    holes = [dict(kind="hole", outline=_poly(GAP), why="the void gap")] + [
        dict(kind="hole", outline=_poly(v), why=v["why"]) for v in VOIDS]
    b["spaces"] = [{"name": "wool section", "kind": "hall",
                    "notes": "the lane, its voids, the gap and the room as one space; walls 5 rings",
                    "outline": INSIDE_POLY, "floor": L, "height": CLEAR, "cover": COVER, "wall": len(RINGS),
                    "openings": [dict(kind="gate", side=0, at=5.5, width=9, height=GATE["height"], depth=0,
                                      why="the gate from the stair"),
                                 dict(kind="gate", side=3, at=16.5, width=5, height=GATE2["height"], depth=0,
                                      why="the room's second gate, from the stair up to the spawn's side")] + holes}]
    return b


# ---- the steps after 7e, on the drawn half ---------------------------------------------------------------------
def _rings(V):
    """Each column's ring round the inside (1 .. 5), 0 inside, -1 beyond: a square ring, as the space's wall."""
    I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
    d = dist(I, K)
    d[d > len(RINGS)] = -1
    return d


def dist(x, z):
    """The square distance of a column (or arrays of them) from the inside: 0 inside."""
    out = None
    for r in ARMS:
        dx = np.maximum(r["x"][0] - np.asarray(x), np.asarray(x) - r["x"][1])
        dz = np.maximum(r["z"][0] - np.asarray(z), np.asarray(z) - r["z"][1])
        d = np.maximum(np.maximum(dx, dz), 0)
        out = d if out is None else np.minimum(out, d)
    return out


def _gate_cut(V):
    """Each column's gate cut as (lo, hi) heights open in the wall, or None: a mask and the heights."""
    m = np.zeros((V.nx, V.nz), np.int16)
    for G in GATES:
        m[_box(V, G)] = G["height"]
    return m


def _box(V, r):
    m = np.zeros((V.nx, V.nz), bool)
    m[r["x"][0] - V.x0:r["x"][1] - V.x0 + 1, r["z"][0] - V.z0:r["z"][1] - V.z0 + 1] = True
    return m


def _top(a):
    g = np.isin(a, [A.TERRAIN, A.PATH, A.STONE])
    return np.where(g.any(axis=1), a.shape[1] - 1 - np.argmax(g[:, ::-1, :], axis=1), -1)


def roofs(V):
    """Each column of the inside and its fill and bedrock rings: its roof block, two under the ground, never under
    L + CLEAR + 1."""
    from scipy import ndimage as ndi
    ring = _rings(V)
    top = _top(V.a)
    roof = np.maximum(top - COVER, L + CLEAR + 1)
    roof[ring != 0] = -1
    wall = ndi.grey_dilation(roof, size=(7, 7))             # a wall stands as high as the inside it closes
    roof = np.where((ring >= 1) & (ring <= 3), np.maximum(wall, L + CLEAR + 1), roof)
    roof[(ring < 0) | (ring > 3)] = -1
    return roof


def outer_cover(V, st, roof):
    """The two rings outside the bedrock raised to a block over its roof, so its outer face is under ground."""
    from scipy import ndimage as ndi
    ring = _rings(V)
    want = ndi.grey_dilation(np.where(ring == 3, roof, -1), size=(5, 5)) + 1
    laid = 0
    gate = _gate_cut(V)
    for i, k in np.argwhere((ring >= 4) & (want > 0)):
        col = V.a[i, :, k]
        short = col[:want[i, k] + 1] == A.AIR
        short[:1] = False
        if gate[i, k]:                                       # the gate's cut stays open
            short[L + 1:L + 1 + gate[i, k]] = False
        laid += int(short.sum())
        col[:want[i, k] + 1][short] = A.TERRAIN
        st[i, :want[i, k] + 1, k][short] = STAGE_ID["space"]
    return laid


def step_height(V, st):
    """10a: the ground over the section brought to exactly COVER over a roof that follows it, and the inside cut
    up to the roof. Returns (blocks cut, blocks laid)."""
    ring = _rings(V)
    roof = roofs(V)
    cut = laid = 0
    for i, k in np.argwhere(roof >= 0):
        r = roof[i, k]
        col = V.a[i, :, k]
        want = r + COVER
        above = col[want + 1:] != A.AIR
        cut += int(above.sum())
        col[want + 1:] = A.AIR
        short = col[r + 1:want + 1] == A.AIR
        laid += int(short.sum())
        col[r + 1:want + 1][short] = A.TERRAIN
        st[i, r + 1:want + 1, k][short] = STAGE_ID["space"]
        if ring[i, k] == 0:                                  # the inside: air from the carved top to under the roof
            n = int((col[L + CLEAR + 1:r] != A.AIR).sum())
            col[L + CLEAR + 1:r] = A.AIR
            st[i, L + CLEAR + 1:r, k] = 0
            cut += n
    laid += outer_cover(V, st, roof)
    st[V.a == A.AIR] = 0
    return cut, laid


def step_floating(V, st, extra):
    """10b: the lane's and the room's floor SLAB thick, void under it, and block 36 at y 0 under every floor column,
    which PGM keeps as the mark that the column is ground; the rest of the inside void to the bottom with no mark.
    Returns (floor columns, block-36 blocks)."""
    inside = _rings(V) == 0
    floor = _box(V, LANE_A) | _box(V, LANE_B) | _box(V, ROOM)
    for i, k in np.argwhere(inside):
        col = V.a[i, :, k]
        col[:L + 1] = A.AIR
        st[i, :L + 1, k] = 0
        if floor[i, k]:
            col[L - SLAB + 1:L + 1] = A.TERRAIN
            st[i, L - SLAB + 1:L + 1, k] = STAGE_ID["space"]
            extra[i, 0, k] = UNBREAKABLE
    return int(floor.sum()), int((extra == UNBREAKABLE).sum())


def step_stair(V, st):
    """10c: the stair from a landing at the gate's floor, in front of its cut, up to the ground, a block up a row,
    9 wide, cut open to the sky; the trench's sides are the ground. Returns the rows and the head's (z, y)."""
    x0, x1 = STAIR["x"]
    z, y = STAIR["foot"], L
    top = _top(V.a)
    rows = []
    while True:
        i0, i1 = x0 - V.x0, x1 - V.x0 + 1
        k = z - V.z0
        ground = int(np.median(top[i0:i1, k]))
        V.a[i0:i1, :y + 1, k] = np.where(V.a[i0:i1, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i0:i1, :y + 1, k])
        st[i0:i1, :y + 1, k][st[i0:i1, :y + 1, k] == 0] = STAGE_ID["stair"]
        V.a[i0:i1, y + 1:, k] = A.AIR
        st[i0:i1, y + 1:, k] = 0
        rows.append((z, y))
        if y >= ground:
            break
        z, y = z - 1, y + 1
    return rows


def step_stair2(V, st):
    """10c, the second stair: from a landing at the room's floor in front of its east gate, a block up a column
    eastward until it meets the ground, 5 wide, open to the sky. Returns the columns as (x, y)."""
    z0, z1 = STAIR2["z"]
    x, y = STAIR2["foot"], L
    top = _top(V.a)
    cols = []
    while True:
        i = x - V.x0
        k0, k1 = z0 - V.z0, z1 - V.z0 + 1
        ground = int(np.median(top[i, k0:k1]))
        V.a[i, :y + 1, k0:k1] = np.where(V.a[i, :y + 1, k0:k1] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k0:k1])
        st[i, :y + 1, k0:k1][st[i, :y + 1, k0:k1] == 0] = STAGE_ID["stair"]
        V.a[i, y + 1:, k0:k1] = A.AIR
        st[i, y + 1:, k0:k1] = 0
        cols.append((x, y))
        if y >= ground:
            break
        x, y = x + 1, y + 1
    return cols


def step_bedrock(V, st, extra):
    """10d: the bedrock box. The middle ring of the wall bedrock from y 1 to its roof, the roof bedrock over the
    inside and the two fill rings, the fill rings stone to their roofs; the gate's cut left open. Returns the
    bedrock count."""
    ring = _rings(V)
    roof = roofs(V)
    gate = _gate_cut(V)
    for i, k in np.argwhere((ring >= 0) & (ring <= 3)):
        r = roof[i, k]
        col = V.a[i, :, k]
        if ring[i, k] in (1, 2, 3):                          # the wall: solid from 1 to the roof, bar the gate's cut
            keep = np.zeros(V.ny, bool)
            if gate[i, k]:
                keep[L + 1:L + 1 + gate[i, k]] = True
            fill = (np.arange(V.ny) >= 1) & (np.arange(V.ny) <= r) & ~keep
            col[fill & (col == A.AIR)] = A.TERRAIN
            st[i, :, k][fill & (st[i, :, k] == 0)] = STAGE_ID["space"]
            if ring[i, k] == 3:
                extra[i, 1:r + 1, k][fill[1:r + 1]] = BEDROCK
            else:
                extra[i, r, k] = BEDROCK
        else:
            col[r] = A.TERRAIN
            extra[i, r, k] = BEDROCK
    return int((extra == BEDROCK).sum())


# ---- the world blocks of a step --------------------------------------------------------------------------------
def coloured(built, a, st, extra):
    wa, _x, _z = HO._whole(built, a)
    ws, _x, _z = HO._whole(built, st)
    we, _x, _z = HO._whole(built, extra)
    ids, dat = blocks_of(wa, ws, water=True)
    ids[:, 0, :][wa[:, 0, :] == A.AIR] = 0
    ids[we == BEDROCK], dat[we == BEDROCK] = 7, 0
    ids[we == UNBREAKABLE], dat[we == UNBREAKABLE] = 36, 0
    return ids, dat


def bare(built, a, extra):
    wa, _x, _z = HO._whole(built, a)
    we, _x, _z = HO._whole(built, extra)
    ids, dat = HO.bare(wa)
    ids[we == BEDROCK] = 7
    ids[we == UNBREAKABLE] = 36
    return ids, dat


def place_marks(built, ids, dat, st_rows, cols2=()):
    """1b: the wool section's places marked at their heights in wool over the first step's blocks: the box's
    outline (white), the gap (black), the lane (lime), its voids (light blue), the room (yellow), the stair
    (orange), the gate (red). Both halves."""
    out_i, out_d = ids.copy(), dat.copy()
    S = built.sym
    marks = []
    (ix0, ix1), (iz0, iz1) = INSIDE["x"], INSIDE["z"]
    n = len(RINGS)
    for x in range(ix0 - n, ix1 + n + 1):
        for z in range(iz0 - n, iz1 + n + 1):
            if dist(x, z) == n:
                marks.append((x, L + CLEAR + 1, z, 0))
    for r, colour in ([(v, 3) for v in VOIDS] + [(GAP, 15), (LANE_A, 5), (LANE_B, 5), (ROOM, 4),
                      (dict(x=GATE["x"], z=GATE["z"]), 14), (dict(x=GATE2["x"], z=GATE2["z"]), 14)]):
        for x in range(r["x"][0], r["x"][1] + 1):
            for z in range(r["z"][0], r["z"][1] + 1):
                marks.append((x, L, z, colour))
    for z, y in st_rows:
        for x in range(STAIR["x"][0], STAIR["x"][1] + 1):
            marks.append((x, y, z, 1))
    for x, y in cols2:
        for z in range(STAIR2["z"][0], STAIR2["z"][1] + 1):
            marks.append((x, y, z, 1))
    for x, y, z, c in marks:
        for px, pz in [(x, z)] + ([tuple(map(int, p)) for p in S.images_of(x, z)] if S else []):
            i, k = px - HO.origin_of(built)[0], pz - HO.origin_of(built)[1]
            if 0 <= i < ids.shape[0] and 0 <= k < ids.shape[2]:
                out_i[i, y, k], out_d[i, y, k] = 35, c
    return out_i, out_d


def clicks(built, ids, dat, marks):
    """A step's clicks as wool blocks a block over the height they state, both halves: a flat's frame points pink,
    the first pass's road-edge clicks white and far clicks yellow, a crest's points light grey, the mesh's points
    orange. The pictures draw the same marks as lines on the step's map."""
    x0, z0 = HO.origin_of(built)
    bx0, bz0 = built.board["box"]["x"][0], built.board["box"]["z"][0]
    S = built.sym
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
        for px, pz in [(xi, zi)] + ([tuple(map(int, q)) for q in S.images_of(xi, zi)] if S else []):
            i, k = px - x0, pz - z0
            if 0 <= i < ids.shape[0] and 0 <= k < ids.shape[2] and 0 < yi < ids.shape[1]:
                out_i[i, yi, k], out_d[i, yi, k] = 35, c
    return out_i, out_d


def entrance_marks(built, ids, dat, head, head2):
    """11: each stair's head marked with a line of gold on the ground across it, both halves, over the markers."""
    out_i, out_d = ids.copy(), dat.copy()
    z, y = head
    x0, z0 = HO.origin_of(built)
    S = built.sym
    line = [(x, z - 1) for x in range(STAIR["x"][0] - 1, STAIR["x"][1] + 2)]
    line += [(head2[0] + 1, zz) for zz in range(STAIR2["z"][0] - 1, STAIR2["z"][1] + 2)]
    for x, zz in line:
        if True:
            for px, pz in [(x, zz)] + ([tuple(map(int, p)) for p in S.images_of(x, zz)] if S else []):
                i, k = px - x0, pz - z0
                col = ids[i, :, k]
                g = np.nonzero(col)[0]
                if len(g):
                    out_i[i, g.max() + 1, k], out_d[i, g.max() + 1, k] = 41, 0
    return out_i, out_d


# ---- the checks, by numbers ------------------------------------------------------------------------------------
def checks(built, ids, rows):
    """The section read on the bare ground (both halves, world ids): the lane's clear height and width, the void
    beside it, the box's closure from the sky, the cover over the roof, the walks."""
    lines = []
    x0, z0 = HO.origin_of(built)
    air = ids == 0
    solid = ~air

    def I(x):
        return x - x0

    def K(z):
        return z - z0
    # the lane, leg by leg: clear height over every column, standable floor across every row, void beside it
    legs = (("first leg, east-west", LANE_A, "x", range(LANE_A["x"][0] + 9, LANE_A["x"][1] + 1)),
            ("second leg, north", LANE_B, "z", range(LANE_A["z"][1] + 1, LANE_B["z"][1] + 1)))
    hs = []
    for x in range(LANE_A["x"][0], LANE_A["x"][1] + 1):
        for z in range(LANE_B["z"][0], LANE_B["z"][1] + 1):
            if not any(r["x"][0] <= x <= r["x"][1] and r["z"][0] <= z <= r["z"][1] for r in LANES):
                continue
            col = ids[I(x), :, K(z)]
            above = np.nonzero(col[L + 1:])[0]
            hs.append(int(above[0]) if len(above) else ids.shape[1] - L - 1)
    lines.append(f"the lane, {len(hs)} floor columns: clear height over the floor least {min(hs)}, median "
                 f"{int(np.median(hs))}, most {max(hs)} (wanted at least {CLEAR})")
    for name, lane, axis, rows_ in legs:
        widths, short, n_side = [], [], 0
        across = "z" if axis == "x" else "x"
        lo, hi = lane[across]
        for u in rows_:
            w = 0
            for v in range(lo - 3, hi + 4):
                x, z = (u, v) if axis == "x" else (v, u)
                col = ids[I(x), :, K(z)]
                if col[L] != 0 and col[L + 1] == 0:
                    w += 1
                if v < lo or v > hi:
                    n_side += 1
                    if not air[I(x), :L + CLEAR, K(z)].all():
                        short.append((x, z))
            widths.append(w)
        lines.append(f"the lane's {name}, {len(rows_)} rows across {across} {lo}..{hi}: floor width least {min(widths)}, "
                     f"most {max(widths)} (wanted 9); void beside it: {n_side - len(short)} of {n_side} side columns "
                     f"(3 each side) air from y 0 to {L + CLEAR - 1}" + (f"; not at {short[:6]}" if short else ""))
    floors = [(x, z) for r in (LANE_A, LANE_B, ROOM) for x in range(r["x"][0], r["x"][1] + 1)
              for z in range(r["z"][0], r["z"][1] + 1)]
    floors = sorted(set(floors))
    bad = [(x, z) for x, z in floors
           if not (ids[I(x), 0, K(z)] == 36 and air[I(x), 1:L - SLAB + 1, K(z)].all()
                   and (ids[I(x), L - SLAB + 1:L + 1, K(z)] == 1).all())]
    lines.append(f"under the lane and the room, {len(floors)} floor columns: block 36 at y 0, air from 1 to "
                 f"{L - SLAB}, the floor {L - SLAB + 1}..{L} stone in "
                 + (f"every one" if not bad else f"all but {len(bad)}, e.g. {bad[:6]}"))
    m36 = ids == 36
    lines.append(f"block 36 on the whole board: {int(m36.sum())} blocks, {int(m36[:, 1:, :].sum())} of them above y 0")
    g = [(x, z) for z in range(GAP["z"][0], GAP["z"][1] + 1) for x in range(GAP["x"][0], GAP["x"][1] + 1)
         if not air[I(x), :L + CLEAR, K(z)].all()]
    lines.append(f"the void gap x {GAP['x']}, z {GAP['z']}: "
                 f"{'air from y 0 across its whole width' if not g else f'shut at {g[:6]}'}")
    # the closure: air flooded from the sky and the board's sides, the gate's cut shut; how much inside it reaches
    inside_m = np.zeros(ids.shape, bool)
    for px, pz in [(x, z) for x in range(INSIDE["x"][0], INSIDE["x"][1] + 1)
                   for z in range(INSIDE["z"][0], INSIDE["z"][1] + 1) if dist(x, z) == 0]:
        for qx, qz in [(px, pz)] + [tuple(map(int, p)) for p in built.sym.images_of(px, pz)]:
            inside_m[I(qx), :, K(qz)] = True
    bed = ids == 7                                           # the inside is what lies under each column's roof
    roof_y = np.where(bed.any(axis=1), ids.shape[1] - 1 - np.argmax(bed[:, ::-1, :], axis=1), -1)
    inside_m &= np.arange(ids.shape[1])[None, :, None] < roof_y[:, None, :]
    gate_m = gate_cells(built, ids.shape, GATES)
    for shut in (True, False):
        reach = flood((air & ~gate_m) if shut else air, seeds_of(air))
        n = int((reach & inside_m).sum())
        if shut and n:
            from scipy import ndimage as ndi
            edge = reach & ~inside_m & ndi.binary_dilation(reach & inside_m)
            pts = np.argwhere(edge)[:8]
            lines.append(f"  where the sky's air meets the inside: {[(int(i + x0), int(y), int(k + z0)) for i, y, k in pts]}")
        lines.append(f"air flooded from the sky and the board's sides{' with the gate shut' if shut else ''}: "
                     f"reaches {n} of {int((air & inside_m).sum())} air blocks inside the two sections")
    # the bedrock: every wall-ring column bedrock from 1 to its roof bar the gate, every roof column bedrock
    roof = roofs_of_world(built, ids)
    lines.append(roof)
    # the cover over the roof: solid blocks over the highest bedrock in every column of the inside and fill rings
    cov = []
    for x in range(INSIDE["x"][0] - 3, INSIDE["x"][1] + 4):
        for z in range(INSIDE["z"][0] - 3, INSIDE["z"][1] + 4):
            col = ids[I(x), :, K(z)]
            b = np.nonzero(col == 7)[0]
            if not len(b) or dist(x, z) > 3:
                continue
            cov.append(int(solid[I(x), b.max() + 1:, K(z)].sum()))
    c = np.bincount(cov)
    lines.append(f"cover over the bedrock roof, solid blocks over each column's highest bedrock (inside, fill and "
                 f"bedrock rings, {len(cov)} columns): " + ", ".join(f"{v} blocks at {int(n)}" for v, n in enumerate(c) if n))
    lines.append(f"no bedrock under void: bedrock at y 0 in {int((ids[:, 0, :] == 7).sum())} columns, "
                 f"{int(((ids[:, 0, :] == 7) & (ids[:, 1, :] == 0)).sum())} of them with air over them")
    lines += walks(built, ids, rows)
    lines += sight(built, ids, rows)
    return lines


def sight(built, ids, rows):
    """Whether the spawn sees its way: the line from a player's eye on the spawn to each place, sampled every
    quarter block, and the solid blocks it passes through."""
    bd = built.board
    x0, z0 = HO.origin_of(built)
    sx_, sz_, _sy = bd["places"]["spawn"]

    def ground(x, z):
        return int(np.nonzero(ids[x - x0, :, z - z0])[0].max())
    eye = np.array([sx_ + 0.5, ground(sx_, sz_) + 2.6, sz_ + 0.5])
    mx, mz, _my = bd["places"]["monument"]
    hz, hy = rows[-1]
    hx = (STAIR["x"][0] + STAIR["x"][1]) // 2
    goals = {"the monument (its middle block, 5 over the ground)": (mx, ground(mx, mz) + 5, mz),
             "the head of the stair down": (hx, hy + 1, hz - 1),
             "the road's end at the gap": (0, ground(0, 10) + 1, 10)}
    out = [f"sight from the spawn's eye {tuple(round(float(v), 1) for v in eye)}:"]
    for name, (x, y, z) in goals.items():
        to = np.array([x + 0.5, y + 0.5, z + 0.5])
        n = int(np.linalg.norm(to - eye) * 4)
        hit = set()
        for t in np.linspace(0, 1, n)[1:-1]:
            p = np.floor(eye + t * (to - eye)).astype(int)
            if ids[p[0] - x0, p[1], p[2] - z0] != 0:
                hit.add(tuple(int(v) for v in p))
        out.append(f"  to {name} at ({x}, {y}, {z}): {int(np.linalg.norm(to - eye))} blocks away, "
                   + ("clear" if not hit else f"through {len(hit)} solid blocks, e.g. {sorted(hit)[:3]}"))
    return out


def gate_cells(built, shape, gates):
    """The gates' cuts as a mask over the whole board's blocks, both halves."""
    x0, z0 = HO.origin_of(built)
    m = np.zeros(shape, bool)
    for G in gates:
        for px in range(G["x"][0], G["x"][1] + 1):
            for pz in range(G["z"][0], G["z"][1] + 1):
                for qx, qz in [(px, pz)] + [tuple(map(int, p)) for p in built.sym.images_of(px, pz)]:
                    m[qx - x0, L + 1:L + 1 + G["height"], qz - z0] = True
    return m


SPAWN_CLAIM = dict(x=(11, 19), z=(85, 93))  # the studio's spawn protection round its hall (x 12..17, z 86..91)
PLATE = dict(x=(18, 22), z=(46, 50))       # the monument's bedrock plate under (20, 48)


def road_ends(built, rows):
    """Where each road ends: its last centre-line block and whether it lies on what the road leads to (the main
    road the spawn's claimed ground, the east road the monument's plate, the west road the stair's head row)."""
    out = []
    hz, _hy = rows[-1]
    targets = (("the spawn's claimed ground", SPAWN_CLAIM),
               ("the monument's plate", PLATE),
               ("the stair's head row, less the road's half width", dict(x=STAIR["x"], z=(hz - 2, hz))))
    for r, (what, box) in zip(built.roads, targets):
        c = r["c"]
        bx, bz = int(np.floor(c[-1][0])), int(np.floor(c[-1][2]))
        dx = max(box["x"][0] - bx, bx - box["x"][1], 0)
        dz = max(box["z"][0] - bz, bz - box["z"][1], 0)
        d = max(dx, dz)
        out.append(f"{r['name']} ends at block ({bx}, {round(float(c[-1][1]))}, {bz}): "
                   + (f"on {what}" if d == 0 else f"{d} blocks short of {what}")
                   + f" (x {box['x'][0]}..{box['x'][1]}, z {box['z'][0]}..{box['z'][1]})")
    return out


def roofs_of_world(built, ids):
    x0, z0 = HO.origin_of(built)
    gaps, roofs_open, n_ring = [], [], 0
    for x in range(INSIDE["x"][0] - 3, INSIDE["x"][1] + 4):
        for z in range(INSIDE["z"][0] - 3, INSIDE["z"][1] + 4):
            col = ids[x - x0, :, z - z0]
            d = int(dist(x, z))
            if d > 3:
                continue
            b = np.nonzero(col == 7)[0]
            if d == 3:
                n_ring += 1
                r = b.max() if len(b) else -1
                want = set(range(1, r + 1))
                for G in GATES:
                    if G["x"][0] <= x <= G["x"][1] and G["z"][0] <= z <= G["z"][1]:
                        want -= set(range(L + 1, L + 1 + G["height"]))
                if r < 0 or not want <= set(b.tolist()):
                    gaps.append((x, z))
            elif not len(b):
                roofs_open.append((x, z))
    return (f"bedrock: the wall's ring ({n_ring} columns) bedrock from y 1 to the roof bar the gate's cut: {'every column' if not gaps else f'not at {gaps[:6]}'}"
            f"; the roof bedrock over the inside and the fill: {'every column' if not roofs_open else f'open at {roofs_open[:6]}'}")


def seeds_of(air):
    """The sky's air: the top layer, and every air block on the four sides of the world."""
    s = np.zeros(air.shape, bool)
    s[:, -1, :] = True
    s[0], s[-1], s[:, :, 0], s[:, :, -1] = True, True, True, True
    return s & air


def flood(passable, seeds):
    from scipy import ndimage as ndi
    lab, _n = ndi.label(passable)
    keep = np.unique(lab[seeds & passable])
    keep = keep[keep > 0]
    return np.isin(lab, keep)


def walks(built, ids, rows):
    """The walks on foot, with the void gap and the gap between the teams bridged as build zones: from the spawn to
    the monument, to the stair's head, down the stair and along the lane to the wool room."""
    bd = built.board
    x0, z0 = HO.origin_of(built)
    sx, sy, sz = ids.shape
    m = np.zeros((sx, sz), bool)
    g = bd["gap"]
    m[MID_BUILD[0] - x0:MID_BUILD[1] - x0 + 1, -g - z0:g - z0] = True
    for px in range(GAP["x"][0], GAP["x"][1] + 1):
        for pz in range(GAP["z"][0], GAP["z"][1] + 1):
            for qx, qz in [(px, pz)] + [tuple(map(int, p)) for p in built.sym.images_of(px, pz)]:
                m[qx - x0, qz - z0] = True
    rules = MoveRules(build=(m, (L + 1, 14)), max_drop=3)
    sxp, szp, syp = bd["places"]["spawn"]
    top = lambda x, z: int(np.nonzero(ids[x - x0, :, z - z0])[0].max()) + 1  # noqa: E731
    start = [(sxp, top(sxp, szp), szp)]
    d = walk(ids, start, x0, z0, rules)
    plain = walk(ids, start, x0, z0, MoveRules(max_drop=3))
    mx, mz, _my = bd["places"]["monument"]

    def near(dist, x, z, y=None, r=2):
        best = None
        for xx in range(x - r, x + r + 1):
            for zz in range(z - r, z + r + 1):
                ys = range(sy) if y is None else range(y - 1, y + 2)
                for yy in ys:
                    v = dist[xx - x0, yy, zz - z0]
                    if v >= 0 and (best is None or v < best):
                        best = v
        return best
    hz, hy = rows[-1]
    hx = (STAIR["x"][0] + STAIR["x"][1]) // 2
    rx, rz = (ROOM["x"][0] + ROOM["x"][1]) // 2, (ROOM["z"][0] + ROOM["z"][1]) // 2
    out = [f"walks from the spawn ({sxp}, {start[0][1]}, {szp}), on foot, dropping at most 3, the void gap and the middle third of the "
           f"teams' gap bridged:",
           f"  to the monument's flat by ({mx}, {mz}): {near(d, mx, mz, r=3)} moves (unbridged {near(plain, mx, mz, r=3)})",
           f"  to the stair's head ({hx}, {hy + 1}, {hz}): {near(d, hx, hz, hy + 1)} moves",
           f"  to the gate's foot ({hx}, {L + 1}, {GATE['z'][1]}): {near(d, hx, GATE['z'][1], L + 1)} moves",
           f"  to the lane's start over the gap ({hx}, {L + 1}, {LANE_A['z'][0]}): {near(d, hx, LANE_A['z'][0], L + 1, r=0)} "
           f"moves (unbridged {near(plain, hx, LANE_A['z'][0], L + 1, r=0)}: the gap is 4 long, so unbridged it is "
           f"reached back from the room)",
           f"  to the lane's corner ({(LANE_B['x'][0] + LANE_B['x'][1]) // 2}, {L + 1}, 44): "
           f"{near(d, (LANE_B['x'][0] + LANE_B['x'][1]) // 2, 44, L + 1, r=0)} moves",
           f"  to the wool room's middle ({rx}, {L + 1}, {rz}): {near(d, rx, rz, L + 1)} moves"]
    ex, ez = -1 - rx, -1 - rz
    out.append(f"  to the enemy's wool room ({ex}, {L + 1}, {ez}), across the teams' gap: {near(d, ex, ez, L + 1)} moves")
    shut = ids.copy()
    shut[gate_cells(built, ids.shape, (GATE2,))] = 1
    d2 = walk(shut, start, x0, z0, rules)
    out.append(f"  to the wool room's middle with its second gate shut, by the stair, the gap and the lane alone: "
               f"{near(d2, rx, rz, L + 1)} moves")
    foe = [(-1 - sxp, top(-1 - sxp, -1 - szp), -1 - szp)]
    df = walk(ids, foe, x0, z0, rules)
    df2 = walk(shut, foe, x0, z0, rules)
    out.append(f"from the enemy's spawn {foe[0]} to this wool room: {near(df, rx, rz, L + 1)} moves; by the lane alone "
               f"{near(df2, rx, rz, L + 1)}")
    cross = [(0, top(0, g), g)]
    dc = walk(ids, cross, x0, z0, rules)
    out.append(f"from the crossing {cross[0]} (the main road at the land's edge) to this wool room: "
               f"{near(dc, rx, rz, L + 1)} moves (WL19 wants at least 59, WL18 25 to 130); to the monument's flat "
               f"{near(dc, mx, mz, r=3)}")
    return out


# the package's step names where this board's reader needs to know what else the step shows
RENAME = {SW.STEPS[5]: "6 the mesh: its points and triangles; the wool section's held volume stands solid in magenta",
          SW.STEPS[14]: "7e the wool section carved: its inside, its two gates, the void gap and the voids beside the lane"}


# ---- the build ----------------------------------------------------------------------------------------------------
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
    lines += SP.check(built)
    names = [s[0] for s in built.shots]
    i7e = names.index(SW.STEPS[14])
    _n, a, _m, st = built.shots[i7e]
    a, st = a.copy(), st.copy()
    extra = np.zeros(a.shape, np.uint8)
    V = A.Volume(x0=built.board["box"]["x"][0], z0=0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a)
    mine = []
    n_cut, n_laid = step_height(V, st)
    lines.append(f"10a the section's height: {n_cut} blocks cut over the section and inside it, {n_laid} laid, the "
                 f"roof two under the ground")
    mine.append(("10a the wool section's height: its roof two blocks under the ground over it", V.a.copy(), st.copy(),
                 extra.copy()))
    nf, n36 = step_floating(V, st, extra)
    lines.append(f"10b the lane and the room floating: {nf} floor columns {SLAB} thick, {n36} blocks of block 36 at y 0 "
                 f"under them (one half)")
    mine.append(("10b the lane and the wool room floating over the void, block 36 at y 0 under them", V.a.copy(), st.copy(), extra.copy()))
    rows = step_stair(V, st)
    lines.append(f"10c the stair: {len(rows)} rows from z {rows[0][0]} (stand at {rows[0][1] + 1}) to z {rows[-1][0]} "
                 f"(stand at {rows[-1][1] + 1}), x {STAIR['x']}")
    cols2 = step_stair2(V, st)
    lines.append(f"10c the second stair: {len(cols2)} columns from x {cols2[0][0]} (stand at {cols2[0][1] + 1}) to x "
                 f"{cols2[-1][0]} (stand at {cols2[-1][1] + 1}), z {STAIR2['z']}")
    mine.append(("10c the stairs: down from the road's end to the gate, and up from the room to the spawn's side", V.a.copy(), st.copy(), extra.copy()))
    nb = step_bedrock(V, st, extra)
    lines.append(f"10d the bedrock box: {nb} blocks of bedrock (one half)")
    mine.append(("10d the bedrock box: walls, roof, fill inside, cover outside", V.a.copy(), st.copy(), extra.copy()))
    # the pond's water and the markers, as steps 8 and 9 laid them, over the section's steps
    a_w = built.shots[names.index(SW.STEPS[10])][1]
    a_m = built.shots[names.index(SW.STEPS[12])][1]
    fin = V.a.copy()
    fin[(a_w == A.WATER) & (fin == A.AIR)] = A.WATER
    with_marks = fin.copy()
    mk = np.isin(a_m, (A.MONUMENT, A.SPAWN))
    with_marks[mk] = a_m[mk]

    # the steps as the hand-over has them
    steps = []
    for j, (nm, a_, mk_, st_) in enumerate(built.shots[:i7e + 1]):
        ids, dat = coloured(built, a_, st_, np.zeros(a_.shape, np.uint8))
        ids, dat = clicks(built, ids, dat, mk_)
        steps.append(HO.step(RENAME.get(nm, nm), ids, dat, "ground"))
        if j == 0:
            mi, md = place_marks(built, ids, dat, rows, cols2)
            steps.append(HO.step("1b the wool section's places marked: box, gap, gate, lane, its voids, room, stair",
                                 mi, md, "marks"))
    steps[3]["kind"] = "marks"                              # 3: the first pass's clicks lay nothing
    for nm, a_, st_, ex_ in mine:
        ids, dat = coloured(built, a_, st_, ex_)
        steps.append(HO.step(nm, ids, dat, "ground"))
    ids, dat = coloured(built, with_marks, st, extra)
    ids, dat = entrance_marks(built, ids, dat, rows[-1], cols2[-1])
    steps.append(HO.step("11 the spawn, the monument and the stair's head marked", ids, dat, "marks"))
    bids, bdat = bare(built, fin, extra)
    steps.append(HO.step("12 the bare ground the build stands on", bids, bdat, "ground"))
    lines += checks(built, bids, rows)
    lines += road_ends(built, rows)

    places, objectives = handover_docs(built, rows, cols2)
    targets = [os.path.join(HANDOVER, NAME)] + list(handover_dirs)
    for t in targets:
        g = HO.write(t, built, steps, places, objectives, name=NAME, version=version)
        with open(os.path.join(t, "READY"), "w", encoding="utf8") as f:
            f.write("\n".join([t, f"board {NAME}" + (f", version {version}" if version else "")
                               + " (the hybrid hand-over; boards/map-hybrid-r4.json is the walked round 4 and stays)",
                               "the studio stands on the last ground step; places.json and objectives.json are team "
                               "red's half (z >= 0), team blue's follows by rot_180",
                               f"size {g['size']} origin {g['origin']} symmetry {g['symmetry']} centre {g['centre']}",
                               *[f"{s['file']} {s['kind']} {s['name']}" for s in g["steps"]]]) + "\n")

    renders(built, steps, mine, out, rows)
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return built, steps


def slug_(text):
    return HO.slug(text)


def handover_docs(built, rows, cols2):
    bd = built.board
    hz, hy = rows[-1]
    h2x, h2y = cols2[-1]
    extra = [
        dict(id="wool-section", name="the wool section's inside, walled and roofed in bedrock", shape="ring",
             kind="hall", floor=L, points=INSIDE_POLY),
        dict(id="wool-stair", name="stair down to the wool lane", shape="box", kind="stair", floor=L,
             points=[[STAIR["x"][0], hz], [STAIR["x"][1], STAIR["foot"] + 3]]),
        dict(id="wool-gate", name="the gate into the wool section", shape="box",
             points=[[GATE["x"][0], GATE["z"][0]], [GATE["x"][1], GATE["z"][1]]]),
        dict(id="wool-stair-2", name="stair up from the wool room to the spawn's side", shape="box", kind="stair",
             floor=L, points=[[STAIR2["foot"], STAIR2["z"][0]], [h2x, STAIR2["z"][1]]]),
        dict(id="wool-gate-2", name="the wool room's second gate", shape="box",
             points=[[GATE2["x"][0], GATE2["z"][0]], [GATE2["x"][1], GATE2["z"][1]]]),
        dict(id="void-gap", name="the void gap where the ground changes to the wool section", shape="box",
             points=[[GAP["x"][0], GAP["z"][0]], [GAP["x"][1], GAP["z"][1]]]),
        dict(id="wool-lane-1", name="wool lane, its first leg, west from over the gap", shape="box", kind="lane",
             floor=L, points=[[LANE_A["x"][0], LANE_A["z"][0]], [LANE_A["x"][1], LANE_A["z"][1]]]),
        dict(id="wool-lane-2", name="wool lane, its second leg, from the corner north to the room", shape="box",
             kind="lane", floor=L, points=[[LANE_B["x"][0], LANE_B["z"][0]], [LANE_B["x"][1], LANE_B["z"][1]]]),
    ] + [dict(id=slug_(v["why"]), name=v["why"], shape="box",
              points=[[v["x"][0], v["z"][0]], [v["x"][1], v["z"][1]]]) for v in VOIDS] + [
        dict(id="wool-room", name="wool room", shape="box", kind="room", floor=L,
             points=[[ROOM["x"][0], ROOM["z"][0]], [ROOM["x"][1], ROOM["z"][1]]])]
    bd2 = copy.deepcopy(bd)
    bd2["spaces"] = []                                       # the section is stated by the places above
    P = HO.places_of(bd2, extra)
    names = {"road": "the road", "road-2": "the road to the monument", "road-3": "the road to the stair down"}
    for p in P["places"]:
        if p["id"] in names:
            p["name"] = names[p["id"]]
        if p["shape"] == "point" and p["id"] in ("spawn", "monument", "wool-slot"):
            p["name"] = {"spawn": "the spawn", "monument": "the monument", "wool-slot": "the wool's monument"}[p["id"]]
    rx, rz = (ROOM["x"][0] + ROOM["x"][1]) // 2, (ROOM["z"][0] + ROOM["z"][1]) // 2
    g = bd["gap"]
    x0, x1 = bd["box"]["x"]
    O = HO.objectives_of(bd, mode="dtm+ctw")
    O["spawn"]["flat"] = "spawn-flat"
    for m in O["monuments"]:
        m["flat"] = "monument-flat"
    O["wools"] = [dict(at=[rx, L + 1, rz + 4], room="wool-room",
                       room_box=[[ROOM["x"][0], L, ROOM["z"][0]], [ROOM["x"][1], L + CLEAR + 1, ROOM["z"][1]]],
                       doors=[dict(at=[(LANE["x"][0] + LANE["x"][1]) // 2, L, ROOM["z"][0]], faces=[0, -1],
                                   width=LANE["x"][1] - LANE["x"][0] + 1, height=CLEAR,
                                   why="the lane's mouth"),
                              dict(at=[GATE2["x"][0], L, (GATE2["z"][0] + GATE2["z"][1]) // 2], faces=[1, 0],
                                   width=GATE2["z"][1] - GATE2["z"][0] + 1, height=GATE2["height"],
                                   why="the second gate, to the stair up to the spawn's side")])]
    O["entrances"] = [dict(at=[(STAIR["x"][0] + STAIR["x"][1]) // 2, hy, hz], place="wool-stair", faces=[0, 1],
                           why="the stair's head, where the road to the stair down ends"),
                      dict(at=[h2x, h2y, (STAIR2["z"][0] + STAIR2["z"][1]) // 2], place="wool-stair-2", faces=[1, 0],
                           why="the second stair's head, beside the main road below the spawn")]
    O["build_zones"] = [dict(box=[[MID_BUILD[0], -g], [MID_BUILD[1], g - 1]], over="void",
                             why="the middle third of the gap between the teams"),
                        dict(box=[[GAP["x"][0], GAP["z"][0]], [GAP["x"][1], GAP["z"][1]]], over="void",
                             y=[L + 1, L + 1], why="the void gap at the wool section's start, bridged at the lane's floor")]
    O["void"] = [dict(box=[[x0, -g], [x1, g - 1]], why="the gap between the teams"),
                 dict(box=[[GAP["x"][0], GAP["z"][0]], [GAP["x"][1], GAP["z"][1]]],
                      why="the gap where the DTM ground meets the wool section"),
                 ] + [dict(box=[[v["x"][0], v["z"][0]], [v["x"][1], v["z"][1]]], why=v["why"]) for v in VOIDS]
    O["bedrock_box"] = dict(inside=INSIDE_POLY, floor=L,
                            rings=list(RINGS), roof="two blocks under the ground, at least y %d" % (L + CLEAR + 1),
                            openings=["wool-gate", "wool-gate-2"])
    O["drawn"] = "team red's half; team blue's follows by rot_180 about (-0.5, -0.5)"
    return P, O


def renders(built, steps, mine, out, rows):
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    for nm, a, _st, _ex in mine:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", [], X0, Z0,
                bd["box"]["floor"])
    x0, z0 = HO.origin_of(built)
    sec = (max(INSIDE["x"][0] - 8, x0), INSIDE["z"][0] - 18, INSIDE["x"][1] + 24, INSIDE["z"][1] + 6)
    for s in steps:
        stem = s["name"].split()[0]
        ids8 = np.minimum(s["ids"], 255).astype(np.uint8)
        iso_(ids8, s["dat"], x0, z0, os.path.join(out, f"{stem}-iso.png"), scale=3, corner="se", ymin=1)
        if stem[:2] in ("10", "11", "12") or stem == "1b":
            iso_(ids8, s["dat"], x0, z0, os.path.join(out, f"{stem}-section-se.png"), scale=6, corner="se", ymin=0,
                 box=sec)
    near = steps[-2]                                         # the marked step: the stairs and their heads
    ids8 = np.minimum(near["ids"], 255).astype(np.uint8)
    for stem, box in (("stair", (STAIR["x"][0] - 10, rows[-1][0] - 12, STAIR["x"][1] + 10, GATE["z"][1] + 8)),
                      ("stair2", (GATE2["x"][0] - 6, STAIR2["z"][0] - 12, STAIR2["foot"] + 22, STAIR2["z"][1] + 6))):
        for corner in ("sw", "nw", "ne", "se"):
            iso_(ids8, near["dat"], x0, z0, os.path.join(out, f"near-{stem}-{corner}.png"), scale=9, corner=corner,
                 ymin=0, box=(max(box[0], x0), box[1], box[2], box[3]))
    last = steps[-1]
    ids8 = np.minimum(last["ids"], 255).astype(np.uint8)
    for corner in ("se", "sw", "ne"):
        iso_(ids8, last["dat"], x0, z0, os.path.join(out, f"xray-section-{corner}.png"), scale=6, corner=corner,
             box=sec, xray=True)
    iso_(ids8, last["dat"], x0, z0, os.path.join(out, "open-section-se.png"), scale=6, corner="se", box=sec,
         ymin=0, ymax=L + CLEAR)
    from pgmvox.core.world import World
    w = World(x0, z0, last["ids"].shape[0], last["ids"].shape[2], sy=last["ids"].shape[1])
    w.ids[:], w.dat[:] = last["ids"], last["dat"]
    cx = (LANE_B["x"][0] + LANE_B["x"][1]) // 2
    sx_ = (STAIR["x"][0] + STAIR["x"][1]) // 2
    hz = rows[-1][0]
    RR.cutaway(w, os.path.join(out, "cutaway-along.png"), [(sx_, hz - 6), (sx_, 44), (cx, 44), (cx, INSIDE["z"][1] + 8)],
               ymin=0, ymax=50, scale=6, title="along the way in: the road's end, the stair, the gate, the gap, the lane's "
                                                "first leg west, its corner, its second leg north, the room")
    RR.cutaway(w, os.path.join(out, "cutaway-across.png"), [(INSIDE["x"][0] - 9, 58), (INSIDE["x"][1] + 12, 58)],
               ymin=0, ymax=50, scale=8, title="across the lane at z 58: the bedrock box, the voids, the lane floating")
    RR.cutaway(w, os.path.join(out, "cutaway-first-leg.png"), [(-14, hz - 6), (-14, 60)], ymin=0, ymax=50, scale=8,
               title="across the lane's first leg at x -14: the stair, the gate, the gap, the leg, the void north of it")
    RR.cutaway(w, os.path.join(out, "cutaway-room.png"), [(INSIDE["x"][0] - 9, 84), (INSIDE["x"][1] + 12, 84)],
               ymin=0, ymax=50, scale=8, title="across the wool room at z 84")


def iso_(ids, dat, x0, z0, path, **kw):
    RR.iso(ids, dat, x0, z0, path, **kw)
    RR.trim(path)


def main():
    dirs = [sys.argv[sys.argv.index("--handover") + 1]] if "--handover" in sys.argv else []
    version = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else None
    build(dirs, version)


if __name__ == "__main__":
    main()
