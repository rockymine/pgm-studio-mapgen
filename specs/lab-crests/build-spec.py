#!/usr/bin/env python3
"""Writes lab-crests.layout.json and .intent.json: six plots side by side, each the same mesh with a different
way of stating its crests, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-crests "Lab Crests"

Every plot's edge rises from the walkway at y8 to y14-18 along its back. Plot 1 is the mesh alone, the baseline.
Plot 2 lays one straight one-block crest across it. Plot 3 lays a ridge with spurs that fall toward the walkway, and
a low crest between two spurs as a valley floor. Plot 4 lays the same ridge 2 blocks wide either side. Plot 5 states
a hillside as contour crests, four lines at rising heights that follow one curved contour. Plot 6 lays the plot 3
ridge with a gentle warp over the mesh.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-crests", "Lab Crests"
WEST, NORTH, EAST = [8, 10, 13, 15], [15, 17, 14, 16, 18, 15], [8, 9, 12, 14]


def ridge_with_spurs(i, tag, radius):
    return [
        lab.crest(f"{tag}-ridge", i, [[6, 52, 15], [16, 56, 19], [27, 54, 22], [38, 57, 20], [50, 50, 16]], radius),
        lab.crest(f"{tag}-spur-w", i, [[16, 55, 18], [12, 40, 14], [9, 26, 10]], radius),
        lab.crest(f"{tag}-spur-m", i, [[30, 54, 21], [33, 40, 16], [35, 28, 12], [33, 16, 9]], radius),
        lab.crest(f"{tag}-spur-e", i, [[45, 53, 18], [48, 38, 13]], radius),
        lab.crest(f"{tag}-valley", i, [[22, 47, 13], [22, 34, 10], [21, 20, 8.5]], 1),
    ]


def shapes():
    out = []
    # 1. the mesh alone
    out.append(lab.plot_land("p1", 0, WEST, NORTH, EAST, inner=[[28, 40, 13]]))
    # 2. one straight crest
    out.append(lab.plot_land("p2", 1, WEST, NORTH, EAST))
    out.append(lab.crest("p2-crest", 1, [[6, 30, 12], [50, 50, 18]]))
    # 3. a ridge with spurs and a valley floor
    out.append(lab.plot_land("p3", 2, WEST, NORTH, EAST))
    out += ridge_with_spurs(2, "p3", 0.5)
    # 4. the same ridge, 2 wide either side
    out.append(lab.plot_land("p4", 3, WEST, NORTH, EAST))
    out += ridge_with_spurs(3, "p4", 2)
    # 5. contour crests: one curved contour at four heights, stepping back as they rise
    out.append(lab.plot_land("p5", 4, WEST, NORTH, EAST))
    for k, (dz, h) in enumerate([(14, 10), (26, 13), (38, 16), (50, 19)]):
        line = [[4, dz + 6, h], [14, dz, h], [28, dz + 4 + k, h], [40, dz - 2, h], [52, dz + 5, h]]
        out.append(lab.crest(f"p5-contour-{k}", 4, line))
    # 6. plot 3's ridge, the mesh warped
    out.append(lab.plot_land("p6", 5, WEST, NORTH, EAST))
    out += ridge_with_spurs(5, "p6", 0.5)
    return out


def modifiers():
    x0, _ = lab.origin(5)
    return [{"id": "p6-warp", "op": "warp", "amount": 4, "cell": 18, "seed": 3, "mask": {"mirror": False, "areas": [
        {"kind": "polygon", "points": [[x0, 0], [x0 + lab.W, 0], [x0 + lab.W, lab.D], [x0, lab.D]]}]}}]


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes(), modifiers())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
