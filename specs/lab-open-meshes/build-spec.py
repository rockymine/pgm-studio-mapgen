#!/usr/bin/env python3
"""Writes lab-open-meshes.layout.json and .intent.json: six plots of one open mesh, nothing standing on it, each
roughened another way, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-open-meshes "Lab Open Meshes"

Every plot's edge rises from the walkway at y8 to y16-20 at its back, with two points inside. Plot 1 leaves the mesh
as it is. Plot 2 states twenty points a course or two proud of or under the plane round them. Plot 3 strews lumps
2 to 4 high and 10 to 20 across. Plot 4 lays one octave of noise 24 across and 3 high, plot 5 two octaves 16 across
and 3 high, and plot 6 the noise the method has been driven with, 9 across, two octaves and 6 high.
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
spec = importlib.util.spec_from_file_location("meshes", os.path.join(os.path.dirname(HERE), "lab-meshes", "build-spec.py"))
meshes = importlib.util.module_from_spec(spec); spec.loader.exec_module(meshes)

SLUG, NAME = "lab-open-meshes", "Lab Open Meshes"
SIDE, BACK = [8, 10, 13, 16], [17, 19, 20, 18, 16]
PROUD = [[x, z + 14, h + 3] for x, z, h in meshes.PROUD]


def shapes():
    out = []
    for i in range(6):
        out.append(lab.plot_land(f"o{i + 1}", i, SIDE, BACK, SIDE,
                                 inner=PROUD if i == 1 else [[18, 40, 14], [40, 30, 13]]))
    return out


def modifiers():
    return [
        {"id": "o3-lumps", "op": "lumps", "count": 12, "across": [10, 20], "heights": [2, 4], "seed": 5, "mask": meshes.area(2)},
        {"id": "o4-broad", "op": "noise", "sizes": [{"cell": 24, "octaves": 1, "rise": 3}], "seed": 7, "mask": meshes.area(3)},
        {"id": "o5-middling", "op": "noise", "sizes": [{"cell": 16, "octaves": 2, "rise": 3}], "seed": 7, "mask": meshes.area(4)},
        {"id": "o6-noise", "op": "noise", "sizes": [{"cell": 9, "octaves": 2, "rise": 6}], "seed": 7, "mask": meshes.area(5)},
    ]


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes(), modifiers())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
