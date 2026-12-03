"""A capture-the-wool map on floating islands, designed as a map: the paths and the points of interest laid first,
the boxes planned with the flat areas, the land lofted round them, then read, detailed and finished.

    python map_isles.py [round]         # round 1, 2, 3 ... (default: the last); writes boards/map-isles-r<n>.json
                                        # and, for the last round, boards/map-isles.json, renders/maps/isles/ and
                                        # the finish in renders/maps/isles-finished/ (earlier: renders/maps/isles-r<n>/)

Each team has a main island with its spawn at the back, two wools each kept in a room on a floating island of its
own (west and east), a mine head let into the east mountain of the main island whose back door opens onto a lane
through the mountain to a mouth by the east island, and build zones over the void between the pieces. The halves
are turned 180 degrees and face each other across a void gap with a build zone over it.

Works round four things the package does not do (each named where it is done): a box on an island is cleared with
the island before the mesh (`islands.clear`), and its rim is dropped with the points near an island
(`islands.points`); `objectives.emit` takes one `wool slot` for every wool; `objectives.world` and `readings` do not
make a gap board whole or walk its build zones. The first two are patched for this script's builds only.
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
from pgmvox.core.orient import turn_world  # noqa: E402
from pgmvox.core.world import World  # noqa: E402
from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import boxes as BX  # noqa: E402
from pgmvox.ground.stepwise import islands as IS  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.play.objectives import Box, Objectives, Spawn, Teams, Wool  # noqa: E402
from pgmvox.plan.raster import Symmetry  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.read.layout import Reader  # noqa: E402
from pgmvox.read.walk import MoveRules  # noqa: E402
from pgmvox.volume.held import HeldBox  # noqa: E402

LAST = 4


# ---- work-rounds: a held box standing on an island ------------------------------------------------------------
_clear, _points = IS.clear, IS.points


def _on_island_cols(V, bd):
    """Every box's footprint and door aprons that lie on an island, as a mask."""
    ms = np.any(IS.masks(V, bd), axis=0) if bd["islands"] else np.zeros((V.nx, V.nz), bool)
    m = np.zeros((V.nx, V.nz), bool)
    for b in bd["boxes"]:
        F = HeldBox(b)
        for x, z in F.cols() + F.aprons():
            i, k = x - V.x0, z - V.z0
            if 0 <= i < V.nx and 0 <= k < V.nz and ms[i, k]:
                m[i, k] = True
    return m


def clear_keeping_boxes(cv, bd, floor):
    """`islands.clear` less the boxes: the package clears an island's columns to the floor after the boxes are
    raised (step 5b), which takes a box standing on an island with them. Its footprint and aprons are kept."""
    V = cv.V
    keep = _on_island_cols(V, bd)
    m = np.any(IS.masks(V, bd), axis=0) & ~keep

    def cut():
        V.a[m[:, None, :] & (np.arange(V.ny)[None, :, None] > floor)] = A.AIR
        return int(m.sum())
    cv.step("the islands cleared for the mesh, their boxes kept", cut)


def points_keeping_rims(V, P, bd, near=4):
    """`islands.points` with every island box's rim put back: the package drops every mesh point within 4 of an
    island, the box's rim (`boxes.rim`, added just before) among them, so the island's mesh never meets its box."""
    P = _points(V, P, bd, near)
    ms = np.any(IS.masks(V, bd), axis=0)
    add = []
    for b in bd["boxes"]:
        F = HeldBox(b)
        for x, z, y in F.rim():
            i, k = int(round(x - V.x0)), int(round(z - V.z0))
            if 0 <= i < V.nx and 0 <= k < V.nz and ms[i, k]:
                add.append((x - V.x0, z - V.z0, y))
    return np.vstack([P, np.array(add, float).reshape(-1, 3)])


IS.clear, IS.points = clear_keeping_boxes, points_keeping_rims


# ---- the board, round by round ----------------------------------------------------------------------------------
def disc(name, cx, cz, base, r, turn=0, rim=0):
    """A flat area of radius about r: four frames, the outer rows `rim` higher at their ends."""
    return dict(name=name, cx=cx, cz=cz, turn=turn, base=base, frames=[
        [[-0.6 * r, -r, 0], [0.6 * r, -r, 0]],
        [[-r, -0.4 * r, 0], [0, -0.3 * r, 0], [r, -0.4 * r, 0]],
        [[-r, 0.4 * r, 0], [0, 0.3 * r, 0], [r, 0.4 * r, rim]],
        [[-0.6 * r, r, rim], [0.6 * r, r, rim]]])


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


def room(name, at, floor, faces, door, wool, image):
    return {"name": name, "at": at, "size": [7, 7, 6], "turn": 0, "floor": floor, "kind": "room",
            "faces": faces, "doors": [door], "wool": {"color": wool, "image": image},
            "blocks": {"floor": [5, 1], "post": [17, 1], "roof": [5, 1]}}


def board(rnd):
    b = {"name": f"map-isles-r{rnd}",
         "notes": "A CTW board on floating islands, half turn, a void gap of 2 x 8 between the teams with a build "
                  "zone over it: a main island a team, two wool islands each carrying a wool room as a box, a mine "
                  "head half in the east mountain opening onto a lane through it."}
    b["box"] = {"x": [-40, 39], "z": [0, 72], "floor": 20, "height": 84}
    b["symmetry"] = "half"
    b["gap"] = 8
    b["outline"] = [[-14, 0], [14, 0], [17, 14], [20, 28], [21, 42], [21, 56], [19, 66], [-9, 65], [-17, 58],
                    [-20, 42], [-19, 26], [-16, 12]]
    b["edges"] = {"outline": edges_at(b["outline"], [33, 33, 36, 46, 52, 52, 44, 41, 40, 38, 36, 34])}
    b["underside"] = {"taper": [5, 0.8], "rough": 2, "seed": 3}
    b["roads"] = [
        {"notes": "the main path, from the land's edge at the gap to the spawn",
         "knots": [[-0.5, 33, 8], [4, 34, 15], [-2, 35, 22], [-6, 36, 30], [-3, 37, 38], [2, 38, 44],
                   [-1, 39, 50], [-4, 40, 54]]},
        {"notes": "east, to the mine head's front door", "knots": [[-3, 37, 38], [2, 37, 41], [4, 37, 44]]},
        {"notes": "west, to the bridge head for the west island", "knots": [[-6, 36, 30], [-12, 36, 36],
                                                                           [-16, 37, 42]]}]
    b["places"] = {"spawn": [-4, 57, 40], "wool slot": [-8, 61, 40], "wool slot 2": [0, 61, 40]}
    b["flats"] = [disc("spawn", -4, 57, 40, 5, turn=10)]
    b["band"] = {"east": [[0, 4, 0], [15, 5, 1], [30, 4, 2], [45, 4, 2], [60, 4, 1], [72, 4, 1]],
                 "west": [[0, 4, 0], [15, 5, 0], [30, 5, 1], [45, 4, 1], [60, 4, 1], [72, 4, 1]]}
    b["crests"] = [
        {"notes": "the east mountain, south of the mine head", "points": [[25, 33, 54], [20, 36, 52], [15, 37, 47]]},
        {"notes": "the east mountain, north of the mine head", "points": [[25, 52, 56], [20, 50, 54], [16, 48, 50]]}]
    b["basins"] = []
    b["knolls"] = []
    b["painted"] = []
    mine = {"name": "mine head", "at": [10, 44], "size": [9, 7, 9], "turn": 90, "floor": 37, "kind": "room",
            "faces": {"front": "open", "back": "buried", "left": "half", "right": "half"},
            "doors": [{"face": "front", "at": 0, "width": 3, "height": 3},
                      {"face": "back", "at": 0, "width": 2, "height": 3, "to": "cave"}],
            "notes": "u along z (9), v along x (7): x 7..13, z 40..48; the front faces west to the walked level, the "
                     "back into the mountain with a door to the lane; its roof is open and carries the headframe"}
    b["boxes"] = [
        mine,
        room("west wool room", [-34, 56], 36, {"front": "void", "left": "void", "right": "open", "back": "open"},
             {"face": "right", "at": 0, "width": 2, "height": 3}, "lime", "magenta"),
        room("east wool room", [34, 62], 39, {"front": "void", "right": "void", "left": "open", "back": "open"},
             {"face": "left", "at": 0, "width": 2, "height": 3}, "yellow", "orange")]
    b["islands"] = [
        {"notes": "the west wool island", "outline": [[-35, 30], [-28, 32], [-27, 44], [-28, 52], [-30, 60],
                                                      [-37, 60], [-37, 40]],
         "rim": 35, "top": 37, "underside": {"taper": [8, 1.0], "rough": 1, "seed": 5}},
        {"notes": "the east wool island", "outline": [[28, 38], [34, 37], [38, 44], [38, 66], [30, 66], [27, 56],
                                                      [27, 46]],
         "rim": 38, "top": 40, "underside": {"taper": [8, 1.0], "rough": 1, "seed": 7}}]
    b["caves"] = {
        "mouths": {"L1": {"kind": "wall", "at": [17, 58], "y": 40, "face": [0.2, 1],
                          "why": "the lane's mouth on the mountain's back, toward the east island's bridge"}},
        "passages": {"lane": {"mouths": ["L1", None], "amp": 1.0,
                              "knots": [[17, 40, 58], [18, 40, 54], [19, 39, 50], [19, 38, 45], [17, 38, 41],
                                        [14, 38, 44]]}}}
    b["seeds"] = {"first pass": 11, "mouth faces": 16, "courses": 1616}
    b["tuning"] = {"road_width": 3, "aim_edge": 15.0, "sliver_flat": 5.0, "white": 5.0}
    for r in range(2, rnd + 1):
        ROUNDS[r](b)
    return b


def round2(b):
    """Round 1 read WL19 56 for the west wool (at least 59), both wool rooms' doors facing void a block or two past
    them, the mine head's back door shut by the passage's diagonal approach (9 blocks), its front door by the road
    branch's end a block high, an 11-block cliff where the south crest ended on the walked level, and the facing
    edges across the gap differing by 35 at one place, the outline's two front sides not turned copies. So the west
    island moves 8 back, both rooms take their doors on the back face (toward the middle, onto their island's
    ground), the passage meets the back door square, the branch ends a block short, the south crest ends higher on
    the mountain, and the west front side is the east one's image."""
    b["outline"][-1] = [-17, 14]
    b["edges"] = {"outline": edges_at(b["outline"], [33, 33, 36, 46, 52, 52, 44, 41, 40, 38, 36, 34])}
    b["roads"][1]["knots"] = [[-3, 37, 38], [1, 37, 41], [3, 37, 44]]
    b["crests"][0]["points"] = [[25, 32, 54], [21, 34, 52], [18, 36, 47]]
    isl = b["islands"][0]
    isl["outline"] = [[x, z + 8] for x, z in isl["outline"]]
    west, east = b["boxes"][1], b["boxes"][2]
    west["at"] = [-34, 64]
    for r in (west, east):
        r["faces"]["back"] = "open"
        r["doors"] = [{"face": "back", "at": 0, "width": 2, "height": 3}]
    west["faces"]["right"] = "half"
    east["faces"]["left"] = "half"
    b["caves"]["mouths"]["L1"]["at"] = [17, 59]
    b["caves"]["passages"]["lane"]["knots"] = [[17, 40, 59], [19, 40, 55], [19.5, 39, 50], [19.5, 38, 45.5],
                                               [18.5, 38, 43.5], [14, 38, 44.5]]


def round3(b):
    """Round 2 held every WL band, but the east wool's WL19 read 59, on the band's end, and the lane read a clear
    height of 0 over 15 of its 21 blocks: the main island's underside follows its ground, so under the mountain near
    the east edge the rock ended at y 45 and the passage at 38-40 ran in the air under the island. The lane moves in
    under the mountain's west half and the main underside thickens to 8 at the edge and 1.1 a block in. The mine
    head's front door was shut by the main path, laid a block over the door's floor past it, so the main path moves
    3 west there. The east island and its room move 4 back."""
    b["underside"] = {"taper": [8, 1.1], "rough": 2, "seed": 3}
    r0 = b["roads"][0]["knots"]
    r0[5], r0[6] = [-1, 38, 44], [-3, 39, 50]
    b["caves"]["passages"]["lane"]["knots"] = [[17, 40, 59], [13, 40, 58], [13, 40, 53.5], [16, 39, 50.5],
                                               [16.5, 39, 47], [16.5, 38, 45], [14, 38, 44.5]]
    isl = b["islands"][1]
    isl["outline"] = [[x, z + 4] for x, z in isl["outline"]]
    b["boxes"][2]["at"] = [34, 66]


def round4(b):
    """Round 3 held every band and every gate, with two things left: the rock over the lane read 2 at two columns
    behind the mine head, where the passage runs under the lane mouth's own stepped face (laid ground, so no cover
    point reaches it), and the walked level read flat from every side, the only height on the main island being the
    east mountain. The passage there runs a block lower, and a low ridge on the west front shoulder makes the walked
    level a valley between it and the mountain, short of the west branch to the bridge head. The ridge shortened
    the west wool's way to the crossing to 60, so the west island and its room move 2 further back."""
    b["caves"]["passages"]["lane"]["knots"] = [[17, 40, 59], [13, 39, 58], [13, 39, 53.5], [16, 39, 50.5],
                                               [16.5, 39, 47], [16.5, 38, 45], [14, 38, 44.5]]
    b["crests"].append({"notes": "the west front shoulder", "points": [[-25, 18, 44], [-19, 20, 42],
                                                                     [-15, 22, 40]]})
    isl = b["islands"][0]
    isl["outline"] = [[x, z + 2] for x, z in isl["outline"]]
    b["boxes"][1]["at"] = [-34, 66]


ROUNDS = {2: round2, 3: round3, 4: round4}


# ---- the whole world, the objectives and the readings ------------------------------------------------------------
def whole_world(built, detail_fn=None):
    """Both halves of the gap board: the drawn half (its boxes detailed, and `detail_fn(w)` after) and its half-turn
    image (objectives.world does this only for a board with a middle)."""
    h = OB.half_world(built)
    if detail_fn:
        detail_fn(h)
    w = World(h.x0, h.z0 - h.sz, h.sx, 2 * h.sz, sy=h.sy)
    w.ids[:, :, h.sz:], w.dat[:, :, h.sz:] = h.ids, h.dat
    turn_world(w, "half", lambda x, z: z >= h.z0)
    return w


def ground_at(w, x, z):
    return OB._ground(w, x, z)


def emit(bd, w):
    """The objectives: spawn and every wool room, red keeping this half's rooms and blue capturing them; a wool
    room's slot is the `wool slot` place in its order (`objectives.emit` gives every wool the one `wool slot`)."""
    O = Objectives(Teams(*OB.TEAMS), Symmetry("half"))
    x, z, _y = bd["places"]["spawn"]
    y = ground_at(w, x, z) + 1
    O.add(Spawn("red-team", (x, y, z), yaw=180, area=Box(x - 2, y, z - 2, x + 2, y + 3, z + 2)))
    slots = [bd["places"][k] for k in sorted(k for k in bd["places"] if k.startswith("wool slot"))]
    rooms = [b for b in bd["boxes"] if "wool" in b]
    for b, slot in zip(rooms, slots):
        F = HeldBox(b)
        fx, fz = (F.x0 + F.x1) // 2, (F.z0 + F.z1) // 2
        sx, sz = slot[0], slot[1]
        red_slot = (sx, ground_at(w, sx, sz) + 1, sz)
        blue_slot = (-1 - sx, red_slot[1], -1 - sz)
        O.add(Wool("blue-team", b["wool"]["color"], blue_slot, (fx, F.floor + 1, fz),
                   Box(F.x0 + 1, F.floor + 1, F.z0 + 1, F.x1 - 1, F.roof - 1, F.z1 - 1)),
              color=b["wool"].get("image", "magenta"))
    return O


def zones(built):
    """Every build zone of the whole board: the gap's (`built.build_zone`) and the void bridges between this
    half's pieces (`islands.zones`, `play.rules.void_bridges`) with their half-turn images."""
    V = built.final()
    land = (V.a != A.AIR).any(axis=1)
    half = IS.zones(V, land)
    turned = [(-1 - x1, -1 - z1, -1 - x0, -1 - z0) for x0, z0, x1, z1 in half]
    return list(built.build_zone.areas), half, turned


def bridged_rules(w, built):
    """The walk over every build zone, a player standing in its air between the lowest ground at its ends and two
    over the highest."""
    gapz, half, turned = zones(built)
    m = np.zeros((w.sx, w.sz), bool)
    hm = w.heightmap()
    lo, hi = 999, 0
    for x0, z0, x1, z1 in gapz + half + turned:
        i0, k0, i1, k1 = x0 - w.x0, z0 - w.z0, x1 - w.x0, z1 - w.z0
        m[i0:i1 + 1, k0:k1 + 1] = True
        ring = hm[max(i0 - 1, 0):i1 + 2, max(k0 - 1, 0):k1 + 2]
        ring = ring[ring > 21]
        if ring.size:
            lo, hi = min(lo, int(ring.min())), max(hi, int(ring.max()))
    return MoveRules(build=(m, (lo + 1, hi + 2))), gapz, half, turned


def readings(built, w, O, crossing):
    lines = [f"objectives: {', '.join(type(o).__name__ + ' ' + str(getattr(o, 'team', '')) for o in O.items)}"]
    probs = O.check(w)
    lines.append("objectives' own checks: " + ("none wrong" if not probs else "; ".join(probs)))
    rules, gapz, half, turned = bridged_rules(w, built)
    lines.append(f"build zones: over the gap {gapz}; the void bridges of this half (islands.zones) {half}, turned "
                 f"{turned}; walked with MoveRules.build, feet {rules.build[1][0]}..{rules.build[1][1]}")
    lines.append(f"the crossing is the main path at the land's edge, {crossing}")
    r = Reader(w, O, crossing, rules=rules)
    lines += r.ctw()
    plain = Reader(w, O, crossing)
    sp = O.of(Spawn)
    wl = O.of(Wool)
    lines.append("without the bridges: spawn to the enemy spawn " + str(plain.d(sp[0], sp[1])) + "; red's spawn to "
                 "its own wools " + str([plain.d(sp[0], o) for o in wl if o.keeper_of(O.teams) == "red-team"]))
    return lines


def steps4(built):
    """Where the steps of 4+ stand: on a box's wall, at the cave mouth, on an island's or the land's cut edge
    (the void's own face), or anywhere else (the ones to look at)."""
    bd = built.board
    V = built.final()
    h = V.top().astype(int)
    h[h <= bd["box"]["floor"]] = -1
    marks = np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    near_box = np.zeros(h.shape, bool)
    for F in BX.boxes(bd):
        near_box[max(F.x0 - 1 - V.x0, 0):F.x1 + 2 - V.x0, max(F.z0 - 1 - V.z0, 0):F.z1 + 2 - V.z0] = True
    groups = {"box walls": 0, "the cave mouth": 0, "elsewhere": []}
    for a, b2, di, dk in ((h[1:], h[:-1], 1, 0), (h[:, 1:], h[:, :-1], 0, 1)):
        for i, k in np.argwhere((np.abs(a - b2) >= 4) & (a >= 0) & (b2 >= 0)):
            x, z = i + V.x0, k + V.z0
            if marks[i, k] or marks[i + di, k + dk]:
                continue
            if near_box[i, k] or near_box[i + di, k + dk]:
                groups["box walls"] += 1
            elif any(np.hypot(x - m["at"][0], z - m["at"][1]) < 8 for m in bd["caves"]["mouths"].values()):
                groups["the cave mouth"] += 1
            else:
                groups["elsewhere"].append((int(x), int(z), int(abs(a[i, k] - b2[i, k]))))
    e = groups["elsewhere"]
    return (f"steps of 4+ by where they stand: box walls {groups['box walls']}, the cave mouth "
            f"{groups['the cave mouth']}, elsewhere {len(e)}" + (f" {e[:12]}" if e else ""))


def held_line(built):
    """The box gate's first reading taken from each box's own floor up: `boxes.check` counts from the board's floor,
    so every block an underside cut under a box (air, stage 0) reads as taken by the land."""
    bd = built.board
    st7 = next(s for s in built.shots if s[0].startswith("7 "))[3]
    V = built.final()
    out = []
    for F in BX.boxes(bd):
        n = sum(int((st7[x - V.x0, F.floor + 1:F.roof + 1, z - V.z0] != SW.STAGE_ID["box"]).sum()) for x, z in F.cols())
        out.append(f"box {F.name}: {n} of its blocks from its floor to its roof taken by the land before the hollowing")
    return out


def islands_line(built):
    V = built.final()
    land = (V.a != A.AIR).any(axis=1)
    h = V.top()
    out = []
    for j, (isl, m) in enumerate(zip(built.board["islands"], IS.masks(V, built.board))):
        cells = np.argwhere(m & land)
        bottoms = [int(np.argmax(V.a[i, :, k] != A.AIR)) for i, k in cells]
        tops = [int(h[i, k]) for i, k in cells]
        out.append(f"island {j + 1} ({isl.get('notes', '')}): {len(tops)} columns, ground {min(tops)}..{max(tops)}, "
                   f"underside {min(bottoms)}..{max(bottoms)}, thickest {max(t - u for t, u in zip(tops, bottoms)) + 1}")
    main = land & ~np.any(IS.masks(V, built.board), axis=0)
    bottoms = [int(np.argmax(V.a[i, :, k] != A.AIR)) for i, k in np.argwhere(main)]
    out.append(f"the main island: {int(main.sum())} columns, underside {min(bottoms)}..{max(bottoms)}")
    return out


# ---- the mine head detailed: the grammar's Foundry face and a headframe ------------------------------------------
def mine_head(w, bd):
    """The mine head's open faces dressed with the grammar's Foundry edge face (`grammar.rules.dress` with
    `grammar.foundry.style().faces["edge"]`), and a headframe on its roof poured by `built.facade.extrude`. The
    doors are cut again afterwards, as `volume.held.detail` cuts them. Returns the report lines."""
    from pgmvox.built import facade
    from pgmvox.grammar import foundry
    from pgmvox.grammar import rules as G
    b = next(b for b in bd["boxes"] if b["name"] == "mine head")
    F = HeldBox(b)
    style = foundry.style(dye=14)
    walls = set()
    for face in ("front", "left", "right"):
        if F.faces[face] in ("open", "half"):
            walls |= set(F.wall(face))
    hm = w.heightmap()
    tops = {(x, z): F.roof for x, z in F.cols()}
    for x in range(F.x0 - 2, F.x1 + 3):
        for z in range(F.z0 - 2, F.z1 + 3):
            if (x, z) not in tops and w.inside(x, 1, z):
                tops[(x, z)] = int(hm[x - w.x0, z - w.z0])
    before = (w.ids.copy(), w.dat.copy())
    laid = G.dress(w, tops, style.faces["edge"], where=lambda x, z: (x, z) in walls, rng=np.random.default_rng(7))
    # the headframe: a tower 3 x 3 over the back third of the roof, iron courses and slits, a slotted parapet
    cx, cz = F.x1 - 2, (F.z0 + F.z1) // 2
    cells = [(x, z) for x in range(cx - 1, cx + 2) for z in range(cz - 1, cz + 2)]
    facade.extrude(w, cells, F.roof + 1, F.roof + 7, base=(B.NETHER_BRICK, 0),
                   faces_=[facade.courses(3, (B.IRON_BLOCK, 0)), facade.slits(3, 2, 5)], top="parapet-slotted",
                   top_block=(B.NETHER_BRICK, 0))
    for y in range(F.roof + 1, F.roof + 7):                  # the shaft inside it, open down to the hall
        w.set(cx, y, cz, B.AIR)
    w.set(cx, F.roof, cz, B.IRON_BARS)
    for door in F.doors:
        for x, z in F.door_cols(door):
            for y in range(F.floor + 1, F.door_top(door) + 1):
                w.set(x, y, z, B.AIR)
    n = int(((w.ids != before[0]) | (w.dat != before[1])).sum())
    sides = sorted(set(laid.values()))
    return [f"mine head detailed: grammar.rules.dress laid foundry's edge face on {len(laid)} wall columns facing "
            f"{sides}; built.facade.extrude poured a headframe 3 x 3 from y {F.roof + 1} to {F.roof + 7} at "
            f"({cx}, {cz}); {n} blocks changed"]


# ---- the finish: a mixed theme ----------------------------------------------------------------------------------
def mixed_theme():
    """Temperate below and snowy peaks: pgmvox's temperate theme with the snowy theme's snow, its line raised to the
    top 7 % of the land's heights, laid on the steep band's stone as well as on grass and dirt (the peaks are
    steep), no snow on the crowns (`snow_on_crowns` takes every tree, high or low), and the snowy theme's high biome.
    Made in memory: a theme file of the board's own would have to be written beside pgmvox's."""
    from pgmvox.surface import theme as TH
    th = TH.load("temperate")
    with open(os.path.join(TH.THEMES, "snowy.json")) as f:
        snowy = json.load(f)
    sn = dict(snowy["snow"], above=0.93, crowns=0, bend=3)
    sn["on"] = tuple(TH.block(b)[0] for b in ("GRASS", "DIRT", "STONE", "COBBLE"))
    th["snow"] = sn
    th["biomes"] = dict(th["biomes"], high=snowy["biomes"]["high"])
    th["name"] = "temperate with snowy peaks"
    return th


def finish(built, out):
    """The last round finished by `finish_hybrid.finish` in the mixed theme, the mine head dressed before the
    dressing so no tree stands on it."""
    import finish_hybrid as FH
    from pgmvox.scenery import finish as F
    plan = F.load_plan(os.path.join(BOARDS, "finish", "map-isles.json"))
    lines, w, m, done = FH.finish(built, mixed_theme(), plan, out, sy=100,
                                  title="map-isles finished in temperate with snowy peaks",
                                  before_dress=lambda w, m: mine_head(w, built.board))
    with open(os.path.join(out, "finish.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def iso(w, path, **kw):
    RR.iso(w.ids.astype(np.uint8), w.dat, w.x0, w.z0, path, **kw)
    RR.trim(path)


def build(rnd, quiet=False):
    b = board(rnd)
    names = [f"map-isles-r{rnd}"] + (["map-isles"] if rnd == LAST else [])
    for nm in names:
        with open(os.path.join(BOARDS, f"{nm}.json"), "w", encoding="utf8") as f:
            json.dump(dict(b, name=nm), f, indent=1)
    path = os.path.join(BOARDS, f"map-isles-r{rnd}.json")
    out = os.path.join(RENDERS, "isles" if rnd == LAST else f"isles-r{rnd}")
    os.makedirs(out, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    lines += built.report + SW.closing_lines(built)
    lines.append(steps4(built))
    lines += islands_line(built)
    lines += BX.check(built)
    lines += held_line(built)
    detail_lines = []
    w = whole_world(built, lambda h: detail_lines.extend(mine_head(h, bd)))
    lines += detail_lines
    O = emit(bd, w)
    O.stamp(w)
    k = bd["road"][0]
    cx, cz = int(round(k[0] + 0.5)), int(k[2]) + 1
    crossing = [(x, ground_at(w, x, z) + 1, z) for x, z in ((cx, cz), (-1 - cx, -1 - cz))]
    lines += readings(built, w, O, crossing)
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    for stem, title, a, marks in built.maps:
        top_map(a, os.path.join(out, f"{stem}.png"), f"{bd['name']}, {title}", marks, X0, Z0, bd["box"]["floor"])
    iso(w, os.path.join(out, "iso-se.png"), scale=3, corner="se", ymin=1)
    iso(w, os.path.join(out, "iso-sw.png"), scale=3, corner="sw", ymin=1)
    half = (w.x0, 0, w.x0 + w.sx - 1, w.z0 + w.sz - 1)
    iso(w, os.path.join(out, "half-se.png"), scale=5, corner="se", ymin=1, box=half)
    iso(w, os.path.join(out, "half-nw.png"), scale=5, corner="nw", ymin=1, box=half)
    below = World(w.x0, w.z0, w.sx, w.sz, sy=w.sy)            # the undersides, seen from below: upside down
    below.ids[:], below.dat[:] = w.ids[:, ::-1, :], w.dat[:, ::-1, :]
    iso(below, os.path.join(out, "iso-below.png"), scale=3, corner="se", box=half)
    for F in BX.boxes(bd):
        crop = (max(F.x0 - 9, w.x0), max(F.z0 - 9, 0), min(F.x1 + 9, w.x0 + w.sx - 1), min(F.z1 + 9, w.z0 + w.sz - 1))
        stem = F.name.replace(" ", "-")
        corner = {"mine head": "sw", "west wool room": "se", "east wool room": "sw"}.get(F.name, "se")
        iso(w, os.path.join(out, f"near-{stem}.png"), scale=8, corner=corner, box=crop, ymin=F.floor - 6)
        iso(w, os.path.join(out, f"xray-{stem}.png"), scale=8, corner=corner, box=crop, xray=True)
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    if not quiet:
        print(f"== round {rnd}")
        print("\n".join(lines))
    if rnd == LAST:
        fl = finish(built, os.path.join(RENDERS, "isles-finished"))
        if not quiet:
            print("\n".join(fl))
    return built, w, O


def main():
    rnd = int(sys.argv[1]) if len(sys.argv) > 1 else LAST
    build(rnd)


if __name__ == "__main__":
    main()
