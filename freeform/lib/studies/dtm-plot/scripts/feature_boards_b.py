"""The second part of teaching the stepwise package: a box planned with the flat areas, islands with undersides, and
the objectives with their readings, each proved on a board made from design 14's numbers.

    python feature_boards_b.py            # writes boards/feat-*.json, builds each, renders/features/<board>/

- **feat-box:** a room 12 x 9 x 7 half inside the hill east of the road, its back buried, its sides half buried,
  its roof under 3 of cover, one door to the road with a flat apron; detailed afterwards by `placed_box`.
- **feat-islands:** design 14 lifted 16 blocks, its land an outline with a tapered underside, and two floating
  islands beside it with their own; the build zones over the void between them.
- **feat-ctw:** a small capture-the-wool half: the spawn at the back, a wool room as a box in the back west corner
  with two faces on void, its lane a cave passage from a mouth by the road ending at the room's door; the
  objectives emitted and the WL readings walked.

Writes for each board: the height-line map of every step, an iso of the whole board (`pgmvox.read.render.iso`),
an x-ray iso of the box and its lane, and `checks.txt`.
"""
from __future__ import annotations

import copy
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)                     # this checkout's pgmvox before any installed copy
BOARDS = os.path.join(HERE, "..", "boards")
OUT = os.path.join(HERE, "..", "renders", "features")

from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import boxes as BX  # noqa: E402
from pgmvox.ground.stepwise import islands as IS  # noqa: E402
from pgmvox.ground.stepwise import objectives as OB  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402


def base():
    with open(os.path.join(BOARDS, "design14.json"), encoding="utf8") as f:
        return json.load(f)


def feat_box():
    b = base()
    b["name"] = "feat-box"
    b["notes"] = ("A room half inside the hill east of the road at z 44-55: its back buried, its sides half, its roof "
                  "under 3 of cover, one door to the road side with its apron; planned with the flat areas.")
    b["crests"][1] = [[34, 52, 30], [30, 56, 28], [27, 58, 27]]       # the crest's end moved off the room
    b["boxes"] = [{
        "name": "hall", "at": [19, 50], "size": [12, 9, 7], "turn": 90, "floor": 16, "kind": "room",
        "faces": {"front": "open", "back": "buried", "left": "half", "right": "half"},
        "doors": [{"face": "front", "at": 0, "width": 2, "height": 3}],
        "bury": {"roof": True, "cover": 3},
        "notes": "u along z (12), v along x (9); the front faces west, to the road"}]
    return b


def _lift(b, dy):
    """Every height on the board `dy` higher: the land floats over a deeper void."""
    b["box"]["floor"] += dy
    b["box"]["height"] += dy
    b["road"] = [[x, y + dy, z] for x, y, z in b["road"]]
    b["places"] = {k: [x, z, y + dy] for k, (x, z, y) in b["places"].items()}
    b["middle"]["y"] += dy
    for F in b["flats"]:
        F["base"] += dy
    b["crests"] = [[[x, z, y + dy] for x, z, y in c] for c in b["crests"]]
    for B_ in b["basins"]:
        B_["bed"] += dy
        B_["water"] += dy
    for p in b["painted"]:
        p["knots"] = [[x, y + dy, z] for x, y, z in p["knots"]]
    return b


def feat_islands():
    b = _lift(base(), 16)
    b["name"] = "feat-islands"
    b["notes"] = ("Design 14 lifted 16 blocks: its land an outline with a tapered underside, and two floating islands "
                  "beside it, east and behind, with their own undersides; build zones over the void between them.")
    b["box"] = {"x": [-40, 39], "z": [0, 89], "floor": 20, "height": 80}
    b["outline"] = [[-26, 0], [26, 0], [29, 18], [28, 46], [22, 64], [10, 74], [-8, 74], [-24, 64], [-30, 40],
                    [-30, 16]]
    b["edges"] = {"outline": [[0, 30], [0.2, 32], [0.35, 38], [0.5, 42], [0.62, 44], [0.75, 44], [0.9, 34],
                              [1, 30]]}
    b["underside"] = {"taper": [4, 0.9], "rough": 2, "seed": 3}
    b["islands"] = [
        {"notes": "east of the pond", "outline": [[33, 24], [38, 27], [38, 38], [34, 42], [31, 36]], "rim": 34,
         "top": 37, "underside": {"taper": [3, 1.1], "rough": 1.5, "seed": 5}},
        {"notes": "behind the spawn", "outline": [[-14, 78], [-4, 77], [2, 81], [-2, 87], [-12, 87], [-17, 83]],
         "rim": 37, "top": 40, "underside": {"taper": [3, 1.1], "rough": 1.5, "seed": 7}}]
    b["crests"] = [c for c in b["crests"] if c[0][1] < 70 and abs(c[0][0]) < 40]
    return b


def feat_ctw():
    b = base()
    b["name"] = "feat-ctw"
    b["notes"] = ("A small capture-the-wool half: the spawn at the back, the wool room a box in the back west corner "
                  "with two faces on void, its lane a cave passage from a mouth by the road to the room's door.")
    b["outline"] = [[-24, 0], [24, 0], [27, 10], [27, 69], [-27, 69], [-27, 10]]
    b["edges"] = {"outline": [[0, 14], [0.2, 14], [0.24, 18], [0.49, 24], [0.71, 30], [0.8, 30], [0.96, 16],
                              [1, 14]]}
    del b["places"]["monument"]
    b["places"]["wool slot"] = [9, 60, 18]
    b["flats"] = [F for F in b["flats"] if F["name"] != "monument"]
    b["painted"] = [p for p in b["painted"] if "monument" not in p.get("notes", "")]
    b["crests"] = [b["crests"][0], b["crests"][1], [[-34, 50, 30], [-29, 50, 29], [-24, 48, 25]]]
    b["boxes"] = [{
        "name": "wool room", "at": [-23, 64], "size": [9, 9, 6], "turn": 180, "floor": 20, "kind": "room",
        "faces": {"front": "buried", "back": "void", "left": "buried", "right": "void"},
        "doors": [{"face": "front", "at": 0, "width": 2, "height": 3, "to": "cave"}],
        "bury": {"roof": True, "cover": 3},
        "wool": {"color": "lime", "image": "magenta"},
        "blocks": {"floor": [5, 1], "post": [17, 1]},
        "notes": "the front faces the middle (-z); its back (z 68) and right (x -27) stand on the void"}]
    b["caves"] = {
        "mouths": {"L1": {"kind": "wall", "at": [-12, 38], "y": 14, "face": [1, 0], "why": "by the road"}},
        "passages": {"lane": {"mouths": ["L1", None], "amp": 1.5,
                              "knots": [[-12, 15, 38], [-18, 15, 39], [-23, 16, 43], [-25, 18, 50], [-23, 20, 55],
                                        [-22.5, 21, 59]]}}}
    return b


def iso(ids, dat, x0, z0, path, **kw):
    RR.iso(ids.astype(np.uint8), dat, x0, z0, path, **kw)
    RR.trim(path)


def build(b, corner="nw"):
    path = os.path.join(BOARDS, f"{b['name']}.json")
    with open(path, "w", encoding="utf8") as f:
        json.dump(b, f, indent=1)
    out = os.path.join(OUT, b["name"])
    os.makedirs(out, exist_ok=True)
    lines = []
    built = SW.build(path, say=lines.append)
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    lines += built.report + SW.closing_lines(built)
    if bd["boxes"]:
        lines += BX.check(built)
    if bd["islands"]:
        V = built.final()
        land = (V.a != 0).any(axis=1)
        rects = IS.zones(V, land)
        from pgmvox.play.mapxml import Doc
        from pgmvox.play.rules import Build
        doc = Doc(bd["name"], "0.1", "a test of the build zones")
        Build(areas=rects).write(doc)
        with open(os.path.join(out, "build-zones.xml"), "w", encoding="utf8") as f:
            f.write(doc.tostring())
        lines.append(f"build zones over the void (play.rules.void_bridges, written by play.rules.Build to "
                     f"build-zones.xml): {rects}")
        h = V.top()
        for j, m in enumerate(IS.masks(V, bd)):
            bottoms = [int(np.argmax(V.a[i, :, k] != 0)) for i, k in np.argwhere(m & land)]
            tops = [int(h[i, k]) for i, k in np.argwhere(m & land)]
            lines.append(f"island {j + 1}: {len(tops)} columns, ground {min(tops)}..{max(tops)}, underside "
                         f"{min(bottoms)}..{max(bottoms)}, thickest {max(t - u for t, u in zip(tops, bottoms)) + 1}")
    w = OB.world(built)
    O = OB.emit(bd, w)
    O.stamp(w)
    lines += OB.readings(built, w, O)
    for nm, a, marks, _st in built.shots:
        top_map(a, os.path.join(out, f"{nm.split()[0]}-map.png"), f"{b['name']}, {nm}", marks, X0, Z0,
                bd["box"]["floor"])
    ymin = 1 if (bd["islands"] or bd["underside"]) else bd["box"]["floor"]
    iso(w.ids, w.dat, w.x0, w.z0, os.path.join(out, "iso-se.png"), scale=4, corner="se", ymin=ymin)
    iso(w.ids, w.dat, w.x0, w.z0, os.path.join(out, "iso-nw.png"), scale=4, corner="nw", ymin=ymin)
    if bd["islands"] or bd["underside"]:                     # the undersides, seen from below: the world upside down
        iso(w.ids[:, ::-1, :], w.dat[:, ::-1, :], w.x0, w.z0, os.path.join(out, "iso-below.png"), scale=4,
            corner="se")
    for F in BX.boxes(bd):
        lo_x, hi_x, lo_z, hi_z = F.x0 - 8, F.x1 + 8, F.z0 - 8, F.z1 + 8
        if bd["caves"]:
            ks = [k for p in bd["caves"]["passages"].values() for k in p["knots"]]
            lo_x, hi_x = min(lo_x, min(k[0] for k in ks) - 4), max(hi_x, max(k[0] for k in ks) + 4)
            lo_z, hi_z = min(lo_z, min(k[2] for k in ks) - 4), max(hi_z, max(k[2] for k in ks) + 4)
        crop = (max(int(lo_x), w.x0), max(int(lo_z), w.z0), min(int(hi_x), w.x0 + w.sx - 1),
                min(int(hi_z), w.z0 + w.sz - 1))
        stem = F.name.replace(" ", "-")
        iso(w.ids, w.dat, w.x0, w.z0, os.path.join(out, f"xray-{stem}.png"), scale=8, corner=corner, box=crop,
            xray=True)
        iso(w.ids, w.dat, w.x0, w.z0, os.path.join(out, f"near-{stem}.png"), scale=8, corner=corner, box=crop,
            ymin=bd["box"]["floor"])
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"== {b['name']}")
    print("\n".join(lines))


def main():
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1:] or ["box", "islands", "ctw"]
    boards = {"box": (feat_box, "nw"), "islands": (feat_islands, "nw"), "ctw": (feat_ctw, "sw")}  # corner: the box's door
    for key, (make, corner) in boards.items():
        if key in which:
            build(copy.deepcopy(make()), corner)


if __name__ == "__main__":
    main()
