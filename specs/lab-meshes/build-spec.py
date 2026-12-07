#!/usr/bin/env python3
"""Writes lab-meshes.layout.json and .intent.json: six plots of the same lobed massif with spurs and gullies, each
breaking the open mesh in front of it another way, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-meshes "Lab Meshes"

Every plot carries lab-massifs' plot 2: the lobed massif along the back, a crest down each lobe and a gully
between each pair. Plot 1 leaves the mesh as it is, the baseline. Plot 2 states twenty points inside the mesh, each
a course or two proud of or under the plane round it. Plot 3 strews low lumps, 1 to 2 high and 8 to 16 across.
Plot 4 lays one octave of broad noise, 24 blocks across and 2 high. Plot 5 warps the mesh by up to 6 blocks in
swirls 24 across. Plot 6 lays the noise the method has been driven with, 9 across, two octaves and 6 high, for the
comparison. Every modifier is masked to its own plot and fades in from the held lofts and crests.
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
spec = importlib.util.spec_from_file_location("massifs", os.path.join(os.path.dirname(HERE), "lab-massifs", "build-spec.py"))
massifs = importlib.util.module_from_spec(spec); spec.loader.exec_module(massifs)

SLUG, NAME = "lab-meshes", "Lab Meshes"
PROUD = [[6, 10, 9.5], [16, 6, 8.5], [26, 12, 10], [38, 7, 9], [50, 12, 10], [10, 22, 12], [21, 26, 10],
         [32, 20, 11.5], [44, 24, 10.5], [53, 28, 12], [4, 34, 13], [15, 36, 11.5], [26, 32, 13], [36, 36, 11],
         [47, 40, 13.5], [8, 44, 12.5], [30, 42, 14], [41, 46, 12], [20, 46, 13], [52, 46, 12.5]]


def area(i):
    x0, _ = lab.origin(i)
    return {"mirror": False, "areas": [{"kind": "polygon", "points": [[x0, 0], [x0 + lab.W, 0], [x0 + lab.W, lab.D], [x0, lab.D]]}]}


def shapes():
    out = []
    for i in range(6):
        out.append(lab.plot_land(f"n{i + 1}", i, massifs.SIDE, massifs.BACK, massifs.SIDE, inner=PROUD if i == 1 else ()))
        out.append(massifs.lobed_massif(f"n{i + 1}", i))
        out += massifs.spurs_and_gullies(f"n{i + 1}", i)
    return out


def modifiers():
    return [
        {"id": "n3-lumps", "op": "lumps", "count": 14, "across": [8, 16], "heights": [1, 2], "seed": 5, "mask": area(2)},
        {"id": "n4-broad-noise", "op": "noise", "sizes": [{"cell": 24, "octaves": 1, "rise": 2}], "seed": 7, "mask": area(3)},
        {"id": "n5-warp", "op": "warp", "amount": 6, "cell": 24, "seed": 3, "mask": area(4)},
        {"id": "n6-noise", "op": "noise", "sizes": [{"cell": 9, "octaves": 2, "rise": 6}], "seed": 7, "mask": area(5)},
    ]


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes(), modifiers())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
