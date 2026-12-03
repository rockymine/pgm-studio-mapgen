"""A destroy-the-monument and capture-the-wool hybrid half, designed as a map: the paths and the points of interest
laid first, the boxes planned with the flat areas, the land lofted round them, then read.

    python map_hybrid.py [round]        # round 1, 2, 3 ... (default: the last); writes boards/map-hybrid-r<n>.json
                                        # and, for the last round, boards/map-hybrid.json and renders/maps/hybrid/
                                        # (earlier rounds: renders/maps/hybrid-r<n>/)

Each team has a spawn at the back east, one monument forward of it on open flat ground, a wool room as a box in the
back west corner inside the west mountain (two faces on the void past the board's edge, its door to a cave), the
lane to it on the surface from the main path to a cave mouth at the mountain's foot and underground from there,
and a hall half inside the east ridge with its door on the walked level. The halves face each other across a void
gap with a build zone over it.

Works round two things the package does not yet do for a gap board (no `middle`): `objectives.world` returns the
drawn half alone and `objectives.emit` gives no symmetry, so both are made whole here; and the walk does not cross
the gap, so the readings walk with the build zone bridged (`read.walk.MoveRules.build`).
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
BOARDS = os.path.join(HERE, "..", "boards")
RENDERS = os.path.join(HERE, "..", "renders", "maps")

from pgmvox.core.orient import turn_world  # noqa: E402
from pgmvox.core.world import World  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import boxes as BX  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.play.objectives import Destroyable  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.read.layout import Reader, monument_room  # noqa: E402
from pgmvox.read.walk import MoveRules  # noqa: E402

LAST = 4


# ---- the board, round by round ----------------------------------------------------------------------------------
def cliff(cx, cz, base, half, rises=(4, 3, 2), ledge=1.6, ends=(1, 2, 2)):
    """A stepped cliff running along z at x = cx, rising to the west: a riser of rises[0], a ledge, rises[1], ...
    Each riser is two frames 0.3 apart; the ends of a riser are lower by `ends` so it rounds off into the slope."""
    out, u, h, he = [], 0.0, 0, 0
    L = half
    def row(u, dh, de, L):
        return [[u, -L, de], [u, 0, dh], [u, L, de]]
    out.append(dict(name="west cliff foot", cx=cx, cz=cz, turn=0, base=base,
                    frames=[row(0.0, 0, 0, L), row(-ledge, 0, 0, L + 0.8)]))
    u = -ledge
    for j, r in enumerate(rises):
        L0 = L + 0.8 * (2 * j + 1)
        hn, hen = h + r, he + max(r - ends[j], 1)
        out.append(dict(name=f"west cliff riser {j + 1}", cx=cx, cz=cz, turn=0, base=base,
                        frames=[row(u, h, he, L0), row(u - 0.35, hn, hen, L0 + 0.8)]))
        u -= 0.35
        if j < len(rises) - 1:
            out.append(dict(name=f"west cliff ledge {j + 1}", cx=cx, cz=cz, turn=0, base=base,
                            frames=[row(u, hn, hen, L0 + 0.8), row(u - ledge, hn, hen, L0 + 1.6)]))
            u -= ledge
        h, he = hn, hen
    return out, u, h


def disc(name, cx, cz, base, r, turn=0, rim=0):
    """A flat area of radius about r: four frames, the outer rows `rim` higher at their ends."""
    return dict(name=name, cx=cx, cz=cz, turn=turn, base=base, frames=[
        [[-0.6 * r, -r, 0], [0.6 * r, -r, 0]],
        [[-r, -0.4 * r, 0], [0, -0.3 * r, 0], [r, -0.4 * r, 0]],
        [[-r, 0.4 * r, 0], [0, 0.3 * r, 0], [r, 0.4 * r, rim]],
        [[-0.6 * r, r, rim], [0.6 * r, r, rim]]])


def board(rnd):
    b = {"name": f"map-hybrid-r{rnd}",
         "notes": "A DTM + CTW hybrid half, half turn, a void gap of 2 x 9 between the teams with a build zone over it."}
    b["box"] = {"x": [-37, 36], "z": [0, 80], "floor": 4, "height": 64}
    b["symmetry"] = "half"
    b["gap"] = 9
    b["outline"] = [[-34, 0], [34, 0], [34, 16], [36, 34], [36, 62], [31, 80], [-35, 80], [-35, 50], [-36, 30],
                    [-34, 14]]
    # heights round the outline by the share of its length from its first corner (front, east, back, west)
    b["edges"] = {"outline": [[0, 12], [0.23, 12], [0.287, 14], [0.348, 18], [0.40, 26], [0.444, 28], [0.505, 30],
                              [0.563, 26], [0.60, 28], [0.645, 36], [0.696, 42], [0.73, 44], [0.83, 38],
                              [0.898, 24], [0.952, 15], [1, 12]]}
    b["roads"] = [
        {"notes": "the main path, from the land's edge at the gap to the spawn",
         "knots": [[-0.5, 12, 9], [4, 12, 15], [2, 13, 22], [-4, 14, 30], [-2, 15, 38], [5, 16, 46], [8, 18, 54],
                   [6, 20, 62], [9, 21, 68], [12, 22, 72]]},
        {"notes": "east, to the monument's flat", "knots": [[-2, 15, 38], [5, 15, 39], [11, 15, 40]]},
        {"notes": "west, the lane's surface part, to the cave mouth at the mountain's foot",
         "knots": [[-4, 14, 30], [-8, 14, 34], [-10, 15, 39]]}]
    b["places"] = {"spawn": [14, 72, 22], "monument": [20, 40, 15], "wool slot": [9, 73, 22]}
    cl, u_top, h_top = cliff(-15, 55, 16, 10)
    b["flats"] = [
        dict(disc("spawn", 14, 72, 22, 6, turn=10, rim=1)),
        dict(disc("monument", 20, 40, 15, 7, turn=-20)),
    ] + cl + [
        dict(name="west shelf", notes="the mountain's shelf over the cliff", cx=-15 + u_top - 4, cz=55, turn=0,
             base=16 + h_top, frames=[[[3.5, -12, 0], [-3.5, -12, 0]], [[4, 0, 0], [-4, 0, 0]],
                                      [[3.5, 12, 0], [-3.5, 12, 0]]])]
    b["band"] = {"east": [[0, 4, 0], [15, 5, 1], [30, 4, 1], [42, 4, 2], [55, 4, 2], [68, 5, 1], [80, 4, 1]],
                 "west": [[0, 4, 0], [15, 5, 0], [28, 5, 1], [40, 4, 2], [55, 4, 2], [68, 4, 2], [80, 4, 1]]}
    b["crests"] = [
        {"notes": "the east ridge, south of the hall", "points": [[46, 46, 30], [39, 48, 28], [34, 47, 25]]},
        {"notes": "the east ridge, north of the hall", "points": [[46, 70, 36], [39, 69, 33], [34, 67, 30]]},
        {"notes": "the west mountain's spine", "points": [[-48, 58, 42], [-40, 60, 40], [-33, 58, 36]]},
        {"notes": "the west mountain's front shoulder", "points": [[-48, 36, 34], [-40, 38, 32], [-32, 40, 28]]}]
    b["basins"] = [{"notes": "the pond below the monument: an entrance from below", "at": [29, 27], "bed": 9,
                    "radius": 5, "water": 13}]
    b["knolls"] = []
    b["painted"] = [{"notes": "from the main path to the hall's door", "knots": [[8, 18, 56], [14, 18, 58],
                                                                               [19, 18, 58]]}]
    b["boxes"] = [
        {"name": "wool room", "at": [-31, 75], "size": [9, 9, 6], "turn": 180, "floor": 27, "kind": "room",
         "faces": {"front": "buried", "back": "void", "left": "buried", "right": "void"},
         "doors": [{"face": "front", "at": 0, "width": 2, "height": 3, "to": "cave"}],
         "bury": {"roof": True, "cover": 3},
         "wool": {"color": "lime", "image": "magenta"},
         "blocks": {"floor": [5, 1], "post": [17, 1]},
         "notes": "x -35..-27, z 71..79: its back (z 79) and its west face (x -35) on the void past the board"},
        {"name": "hall", "at": [27, 58], "size": [12, 9, 7], "turn": 90, "floor": 18, "kind": "room",
         "faces": {"front": "open", "back": "buried", "left": "half", "right": "half"},
         "doors": [{"face": "front", "at": 0, "width": 3, "height": 3}],
         "bury": {"roof": True, "cover": 3},
         "notes": "a mine head half inside the east ridge; u along z (12), the front faces west to the walked level"}]
    b["caves"] = {
        "mouths": {"L1": {"kind": "wall", "at": [-12, 41], "y": 15, "face": [1, -0.4],
                          "why": "the lane's mouth at the west mountain's foot, facing the surface lane"}},
        "passages": {"lane": {"mouths": ["L1", None], "amp": 1.5,
                              "knots": [[-12, 15, 41], [-19, 15, 43], [-25, 17, 46], [-29, 20, 52], [-31, 23, 59],
                                        [-31, 26, 65], [-30.5, 28, 70]]}}}
    b["seeds"] = {"first pass": 11, "mouth faces": 16, "courses": 1616}
    b["tuning"] = {"road_width": 3, "aim_edge": 15.0, "sliver_flat": 5.0, "white": 5.0}
    for r in range(2, rnd + 1):
        ROUNDS[r](b)
    return b


def round2(b):
    """Round 1 read GO4 36 (band 40-90) with GO1 already only 3.31, so the board is made deeper rather than the
    monument moved: the half runs to z 97, the spawn at z 88, the monument at z 48. The pond did not fill (its
    level 13 spilled over the walked level at 12-13), the lane ran under the road branch's lofts (rock over it
    least 1) and came out of the shelf's side 20 blocks short of the room, a second way in nobody planned. So the
    passage runs under the shelf and the mountain's spine, the room is lowered to floor 25, and the pond is set
    at 12 beside the monument's flat."""
    b["box"] = {"x": [-37, 36], "z": [0, 97], "floor": 4, "height": 64}
    b["outline"] = [[-34, 0], [34, 0], [34, 18], [36, 40], [36, 74], [31, 97], [-35, 97], [-35, 60], [-36, 36],
                    [-34, 16]]
    b["edges"] = {"outline": [[0, 12], [0.207, 12], [0.262, 14], [0.329, 18], [0.38, 26], [0.432, 30],
                              [0.504, 32], [0.556, 28], [0.614, 32], [0.66, 40], [0.705, 46], [0.817, 40],
                              [0.89, 24], [0.951, 15], [1, 12]]}
    b["roads"] = [
        {"notes": "the main path, from the land's edge at the gap to the spawn",
         "knots": [[-0.5, 12, 9], [4, 12, 16], [2, 13, 24], [-4, 14, 32], [-2, 15, 40], [4, 16, 48], [8, 17, 56],
                   [7, 19, 64], [4, 20, 72], [8, 22, 80], [12, 24, 86]]},
        {"notes": "east, to the monument's flat", "knots": [[-2, 15, 40], [6, 16, 44], [12, 16, 47]]},
        {"notes": "west, the lane's surface part, to the cave mouth at the mountain's foot",
         "knots": [[-4, 14, 32], [-8, 14, 37], [-11, 15, 43]]}]
    b["places"] = {"spawn": [14, 88, 24], "monument": [20, 48, 16], "wool slot": [9, 89, 24]}
    cl, u_top, h_top = cliff(-16, 64, 17, 11)
    b["flats"] = [disc("spawn", 14, 88, 24, 6, turn=10, rim=1), disc("monument", 20, 48, 16, 7, turn=-20)] + cl + [
        dict(name="west shelf", notes="the mountain's shelf over the cliff", cx=-16 + u_top - 4, cz=64, turn=0,
             base=17 + h_top, frames=[[[3.5, -13, 0], [-3.5, -13, 0]], [[4, 0, 0], [-4, 0, 0]],
                                      [[3.5, 13, 0], [-3.5, 13, 0]]])]
    b["band"] = {"east": [[0, 4, 0], [15, 5, 1], [30, 4, 1], [45, 4, 2], [60, 4, 2], [75, 5, 1], [97, 4, 1]],
                 "west": [[0, 4, 0], [15, 5, 0], [30, 5, 1], [45, 4, 2], [60, 4, 2], [75, 4, 2], [97, 4, 1]]}
    b["crests"] = [
        {"notes": "the east ridge, south of the hall", "points": [[46, 56, 30], [39, 58, 28], [34, 57, 26]]},
        {"notes": "the east ridge, north of the hall", "points": [[46, 82, 38], [39, 80, 35], [34, 78, 31]]},
        {"notes": "the west mountain's front shoulder, over the lane", "points": [[-48, 46, 34], [-40, 48, 32],
                                                                                  [-31, 50, 27]]},
        {"notes": "the west mountain's spine", "points": [[-48, 72, 44], [-40, 73, 41], [-33, 72, 36]]},
        {"notes": "the back spine over the room's approach", "points": [[-46, 86, 46], [-40, 84, 42],
                                                                        [-31, 82, 36]]}]
    b["basins"] = [{"notes": "the pond beside the monument's flat: an entrance from below", "at": [31, 37],
                    "bed": 8, "radius": 4, "water": 12}]
    b["painted"] = [{"notes": "from the main path to the hall's door", "knots": [[7, 19, 66], [13, 20, 68],
                                                                               [19, 20, 68]]}]
    wool, hall = b["boxes"]
    wool.update(at=[-31, 92], floor=25, notes="x -35..-27, z 88..96: its back (z 96) and its west face (x -35) on "
                                              "the void past the board")
    hall.update(at=[27, 68], floor=20)
    b["caves"]["mouths"]["L1"].update(at=[-13, 46], face=[1, -0.5])
    b["caves"]["passages"]["lane"]["knots"] = [[-13, 15, 46], [-19, 15, 48], [-25, 16, 53], [-28, 17, 60],
                                               [-29, 18, 67], [-30, 20, 74], [-31, 23, 81], [-30.5, 26, 87]]


def round3(b):
    """Round 2 held every GO and WL band, so round 3 fixes what the pictures and the step counts showed. The pond
    still did not fill: its bowl reached the east edge (x 35 against the outline at 35.8), so it moves in to
    (27, 34). The passage's last climb (3 in 6) was clamped by the floor's slope limit and met the door 2 low, so
    the climb starts earlier. The spine crest ended against the shelf in a 4-step, so it ends a block further out
    and lower. The west mountain was barely above the walked level from the middle, so its edges rise 4."""
    b["basins"][0].update(at=[27, 34])
    b["caves"]["passages"]["lane"]["knots"] = [[-13, 15, 46], [-19, 15, 48], [-25, 16, 53], [-28, 17, 60],
                                               [-29, 19, 67], [-30, 21, 74], [-31, 24, 81], [-30.5, 26, 87]]
    b["crests"][3]["points"] = [[-48, 72, 46], [-40, 73, 42], [-34, 72, 35]]
    e = dict(b["edges"]["outline"])
    for s in (0.66, 0.705, 0.817):
        e[s] += 4
    b["edges"]["outline"] = sorted([list(p) for p in e.items()])


def round4(b):
    """Round 3 filled the pond (54 blocks of water) and left two stray 4-steps, but moving the spine's end off the
    shelf took the rock off the lane where it passes the shelf's north end (least 2, wanted 3), and the door to the
    cave was shut by one block of passage floor in front of it. The passage there runs a block lower and climbs
    the last 14 blocks at 3 in 7, and the room comes down to floor 24 to meet it."""
    b["boxes"][0]["floor"] = 24
    b["caves"]["passages"]["lane"]["knots"] = [[-13, 15, 46], [-19, 15, 48], [-25, 16, 53], [-28, 17, 60],
                                               [-29, 18, 67], [-30, 19, 73], [-31, 22, 80], [-30.5, 25, 87]]


ROUNDS = {2: round2, 3: round3, 4: round4}


# ---- the whole world, the objectives and the readings ------------------------------------------------------------
def whole_world(built):
    """Both halves of the gap board: the drawn half and its half-turn image (objectives.world does this only for a
    board with a middle)."""
    h = OB.half_world(built)
    w = World(h.x0, h.z0 - h.sz, h.sx, 2 * h.sz, sy=h.sy)
    w.ids[:, :, h.sz:], w.dat[:, :, h.sz:] = h.ids, h.dat
    turn_world(w, "half", lambda x, z: z >= h.z0)
    return w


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


def readings(built, w, O, crossing):
    lines = [f"objectives: {', '.join(type(o).__name__ + ' ' + str(getattr(o, 'team', '')) for o in O.items)}"]
    probs = O.check(w)
    lines.append("objectives' own checks: " + ("none wrong" if not probs else "; ".join(probs)))
    for m in O.of(Destroyable):
        lines.append(monument_room(w, m))
    rules, (lo, hi) = bridged_rules(w, built)
    lines.append(f"walked with the build zone bridged (MoveRules.build over {built.build_zone.areas}, feet "
                 f"{rules.build[1][0]}..{rules.build[1][1]}; the land's edge at the gap is {lo}..{hi} high); the "
                 f"crossing is the main path at the land's edge, {crossing}")
    r = Reader(w, O, crossing, rules=rules)
    lines += r.dtm() + r.ctw()
    plain = Reader(w, O, crossing)
    sp = O.of(OB.Spawn)
    lines.append("without the bridge: spawn to the enemy spawn " + str(plain.d(sp[0], sp[1])) +
                 " (the gap is not walked)")
    return lines


def steps4(built):
    """Where the steps of 4+ (`checks.cliffs`) stand: on a box's wall, on the stepped cliff (risers of 4 are its
    design), at the cave's mouth face, or anywhere else (the ones to look at)."""
    bd = built.board
    V = built.final()
    h = V.top().astype(int)
    h[h <= bd["box"]["floor"]] = -1
    from pgmvox.ground import arceon as A
    marks = np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    near_box = np.zeros(h.shape, bool)
    for F in BX.boxes(bd):
        near_box[max(F.x0 - 1 - V.x0, 0):F.x1 + 2 - V.x0, max(F.z0 - 1 - V.z0, 0):F.z1 + 2 - V.z0] = True
    cl = [F for F in bd["flats"] if F["name"].startswith("west cliff")]
    zs = [F["cz"] + p[1] for F in cl for fr in F["frames"] for p in fr]
    xs = [F["cx"] + p[0] for F in cl for fr in F["frames"] for p in fr]
    groups = {"box walls": 0, "the stepped cliff": 0, "the cave mouth": 0, "elsewhere": []}
    for a, b2, di, dk in ((h[1:], h[:-1], 1, 0), (h[:, 1:], h[:, :-1], 0, 1)):
        for i, k in np.argwhere((np.abs(a - b2) >= 4) & (a >= 0) & (b2 >= 0)):
            x, z = i + V.x0, k + V.z0
            if marks[i, k] or marks[i + di, k + dk]:
                continue                                 # a marker's pillar, not the ground
            if near_box[i, k] or near_box[i + di, k + dk]:
                groups["box walls"] += 1
            elif min(xs) - 1 <= x <= max(xs) + 1 and min(zs) - 1 <= z <= max(zs) + 1:
                groups["the stepped cliff"] += 1
            elif any(np.hypot(x - m["at"][0], z - m["at"][1]) < 8 for m in bd["caves"]["mouths"].values()):
                groups["the cave mouth"] += 1
            else:
                groups["elsewhere"].append((int(x), int(z), int(abs(a[i, k] - b2[i, k]))))
    e = groups["elsewhere"]
    return (f"steps of 4+ by where they stand: box walls {groups['box walls']}, the stepped cliff "
            f"{groups['the stepped cliff']}, the cave mouth {groups['the cave mouth']}, elsewhere {len(e)}"
            + (f" {e[:12]}" if e else ""))


def iso(w, path, **kw):
    RR.iso(w.ids.astype(np.uint8), w.dat, w.x0, w.z0, path, **kw)
    RR.trim(path)


def build(rnd):
    b = board(rnd)
    names = [f"map-hybrid-r{rnd}"] + (["map-hybrid"] if rnd == LAST else [])
    for nm in names:
        bb = dict(b, name=nm)
        with open(os.path.join(BOARDS, f"{nm}.json"), "w", encoding="utf8") as f:
            json.dump(bb, f, indent=1)
    path = os.path.join(BOARDS, f"map-hybrid-r{rnd}.json")
    out = os.path.join(RENDERS, "hybrid" if rnd == LAST else f"hybrid-r{rnd}")
    os.makedirs(out, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    lines += built.report + SW.closing_lines(built)
    lines.append(steps4(built))
    lines += BX.check(built)
    w = whole_world(built)
    O = OB.emit(dict(bd, middle=True), w)
    O.stamp(w)
    k = bd["road"][0]
    cx, cz = int(round(k[0] + 0.5)), int(k[2]) + 1
    crossing = [(x, OB._ground(w, x, z) + 1, z) for x, z in ((cx, cz), (-1 - cx, -1 - cz))]
    lines += readings(built, w, O, crossing)
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{bd['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    for stem, title, a, marks in built.maps:
        top_map(a, os.path.join(out, f"{stem}.png"), f"{bd['name']}, {title}", marks, X0, Z0, bd["box"]["floor"])
    fl = bd["box"]["floor"]
    iso(w, os.path.join(out, "iso-se.png"), scale=3, corner="se", ymin=fl)
    iso(w, os.path.join(out, "iso-sw.png"), scale=3, corner="sw", ymin=fl)
    half = (w.x0, 0, w.x0 + w.sx - 1, w.z0 + w.sz - 1)
    iso(w, os.path.join(out, "half-se.png"), scale=5, corner="se", ymin=fl, box=half)
    iso(w, os.path.join(out, "half-sw.png"), scale=5, corner="sw", ymin=fl, box=half)
    ks = bd["caves"]["passages"]["lane"]["knots"]
    for F in BX.boxes(bd):
        lo_x, hi_x, lo_z, hi_z = F.x0 - 8, F.x1 + 8, F.z0 - 8, F.z1 + 8
        if "wool" in F.b:
            lo_x, hi_x = min(lo_x, min(k[0] for k in ks) - 5), max(hi_x, max(k[0] for k in ks) + 5)
            lo_z, hi_z = min(lo_z, min(k[2] for k in ks) - 5), max(hi_z, max(k[2] for k in ks) + 5)
        crop = (max(int(lo_x), w.x0), max(int(lo_z), 0), min(int(hi_x), w.x0 + w.sx - 1),
                min(int(hi_z), w.z0 + w.sz - 1))
        stem = F.name.replace(" ", "-")
        for corner in ("se", "sw", "nw"):
            iso(w, os.path.join(out, f"xray-{stem}-{corner}.png"), scale=7, corner=corner, box=crop, xray=True)
        iso(w, os.path.join(out, f"near-{stem}.png"), scale=7, corner="se" if "wool" in F.b else "sw", box=crop, ymin=fl)
    m = bd["places"]["monument"]
    iso(w, os.path.join(out, "near-monument.png"), scale=7, corner="se", ymin=fl,
        box=(m[0] - 13, m[1] - 15, m[0] + 13, m[1] + 11))
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"== round {rnd}")
    print("\n".join(lines))
    return built, w, O


def main():
    rnd = int(sys.argv[1]) if len(sys.argv) > 1 else LAST
    build(rnd)


if __name__ == "__main__":
    main()
