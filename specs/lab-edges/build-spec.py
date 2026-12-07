#!/usr/bin/env python3
"""Writes lab-edges.layout.json and .intent.json: seven plots, each a different way of standing a mountain along
a map's back edge, the way a hybrid board's sides and back are, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-edges "Lab Edges"

The plot's back edge (z 72) is the map's edge. Plot 1 is one crest along it at y24-30, the baseline. Plot 2 is a
polygon lofted from its outline through a shoulder ring to a thin ridge ring with two peaks and a saddle. Plot 3
is plot 2 with crest spurs running down from the shoulders into the mesh. Plot 4 is a cliff with a shelf along
z 40, the mesh behind it rising to the edge. Plot 5 is a massif with a smaller lofted foothill standing in front
of it, the two overlapping. Plot 6 is a peak lofted into the north-east corner, its rings drawn off-centre so the
peak leans into the corner, with a spur. Plot 7 is a long lofted ridge whose rings bend, a crescent round a bowl.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-edges", "Lab Edges"
SIDE = [8, 10, 14, 20]          # the plot's west and east edges, walkway to back
BACK = [22, 26, 24, 27, 23]     # the back edge, past which the map ends


def massif(tag, i, z_front=36):
    """A ridge massif along the back edge: outline foot, shoulder ring, ridge ring with peaks and a saddle."""
    foot = [[0, z_front + 4], [12, z_front], [26, z_front + 3], [40, z_front - 1], [56, z_front + 4],
            [56, 72], [40, 72], [26, 72], [12, 72], [0, 72]]
    foot_h = [11, 10, 10, 10, 11, 22, 25, 23, 26, 22]
    shoulder = [[5, 50], [16, 47], [28, 49], [40, 46], [51, 50], [51, 69], [40, 70], [28, 69], [16, 70], [5, 69]]
    shoulder_h = [17, 18, 17, 18, 17, 25, 27, 25, 28, 24]
    ridge = [[10, 61], [18, 58], [27, 60], [37, 57], [47, 61], [37, 64], [27, 63], [18, 64]]
    ridge_h = [27, 31, 26, 32, 27, 31, 26, 30]
    return lab.loft(f"{tag}-massif", i, foot, foot_h,
                    [[[x, z, h] for (x, z), h in zip(shoulder, shoulder_h)],
                     [[x, z, h] for (x, z), h in zip(ridge, ridge_h)]])


def shapes():
    out = []
    # 1. one crest along the back
    out.append(lab.plot_land("e1", 0, SIDE, BACK, SIDE))
    out.append(lab.crest("e1-crest", 0, [[2, 66, 26], [14, 64, 30], [28, 67, 25], [42, 64, 29], [54, 66, 25]]))
    # 2. a lofted massif
    out.append(lab.plot_land("e2", 1, SIDE, BACK, SIDE))
    out.append(massif("e2", 1))
    # 3. the massif with crest spurs down into the mesh
    out.append(lab.plot_land("e3", 2, SIDE, BACK, SIDE))
    out.append(massif("e3", 2))
    out.append(lab.crest("e3-spur-w", 2, [[16, 38, 13], [13, 26, 10.5], [9, 14, 9]], 1))
    out.append(lab.crest("e3-spur-e", 2, [[40, 37, 13], [44, 26, 11], [49, 16, 9.5]], 1))
    # 4. a cliff with a shelf, the mesh behind it
    out.append(lab.plot_land("e4", 3, SIDE, [24, 26, 25, 27, 24], SIDE, inner=[[28, 64, 24]]))
    cliff = lab.crest("e4-cliff", 3, [[0, 34, 10], [14, 38, 10], [30, 33, 10], [44, 39, 10], [56, 35, 10]], 0)
    cliff.update({"stroke_seed": 7, "sides": {"left": {"setback": [4, 7], "rise": [9, 13], "dramatic": True,
                                                        "shelf": True}}})
    out.append(cliff)
    # 5. a massif with a lofted foothill overlapping it
    out.append(lab.plot_land("e5", 4, SIDE, BACK, SIDE))
    out.append(massif("e5", 4, z_front=44))
    hill = lab.ring_around(20, 36, 13, 10, 10, 10, wobble=[1, 0.9, 1.1, 1, 0.85, 1.05, 1, 0.95, 1.1, 0.9])
    out.append(lab.loft("e5-foothill", 4, [[x, z] for x, z, _ in hill], [h for *_, h in hill],
                        [lab.ring_around(21, 38, 7, 5, 8, [16, 17, 18, 17, 16, 15, 15, 16]),
                         lab.ring_around(22, 39, 2.5, 2, 6, 19)]))
    # 6. a corner peak leaning into the corner, with a spur
    out.append(lab.plot_land("e6", 5, SIDE, [20, 22, 24, 28, 32], [8, 12, 20, 30]))
    foot = [[14, 72], [10, 60], [16, 44], [30, 34], [46, 30], [56, 34], [56, 72]]
    out.append(lab.loft("e6-peak", 5, foot, [20, 13, 11, 10, 10, 13, 32],
                        [[[26, 70, 24], [24, 60, 21], [30, 50, 20], [42, 44, 21], [52, 46, 26], [53, 70, 34]],
                         [[40, 68, 32], [40, 60, 30], [46, 56, 31], [52, 60, 35], [50, 68, 36]],
                         [[47, 65, 38], [48, 62, 38], [50, 64, 39]]]))
    out.append(lab.crest("e6-spur", 5, [[30, 46, 19], [24, 34, 14], [18, 22, 10]], 1))
    # 7. a crescent ridge round a bowl
    out.append(lab.plot_land("e7", 6, [8, 12, 18, 24], [26, 28, 30, 28, 26], [8, 12, 18, 24], inner=[[28, 34, 7]]))
    outer = [[0, 20], [6, 46], [18, 62], [28, 64], [38, 62], [50, 46], [56, 20], [56, 72], [0, 72]]
    out.append(lab.loft("e7-crescent", 6, outer, [9, 13, 14, 15, 14, 13, 9, 26, 26],
                        [[[4, 26, 13], [10, 52, 20], [20, 66, 22], [28, 67, 23], [36, 66, 22], [46, 52, 20],
                          [52, 26, 13], [52, 70, 27], [4, 70, 27]],
                         [[6, 34, 18], [12, 58, 25], [28, 70, 28], [44, 58, 25], [50, 34, 18], [28, 71, 28]]]))
    return out


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 7, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
