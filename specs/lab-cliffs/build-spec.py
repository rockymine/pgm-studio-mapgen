#!/usr/bin/env python3
"""Writes lab-cliffs.layout.json and .intent.json: six plots of cliffs stated as lines with one lofted side, flats
and lofts, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-cliffs "Lab Cliffs"

Plot 1 is one cliff with a shelf, the mesh behind it stated at the cliff's top so the top meets ground. Plot 2 is
two terraces, flats at y14 and y20 stated first, a cliff under each whose face ends on the terrace's rim, and a
road climbing the two at their west end. Plot 3 is a gorge: a road at y8-10 whose sides rise 8 to 12 within 2 to 4
blocks, walls on both hands. Plot 4 is a cliff that dies out: three runs along one foot whose rise falls from
10-12 to 2-3, so the face sinks into a slope. Plot 5 is an escarpment, a cliff band at a lobed massif's foot.
Plot 6 is a butte, a loft whose second ring stands 2 blocks in and 12 higher, with a flat top.
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
spec = importlib.util.spec_from_file_location("massifs", os.path.join(os.path.dirname(HERE), "lab-massifs", "build-spec.py"))
massifs = importlib.util.module_from_spec(spec); spec.loader.exec_module(massifs)

SLUG, NAME = "lab-cliffs", "Lab Cliffs"


def cliff(sid, i, pts, setback, rise, seed, hand="right", shelf=False, radius=1.5):
    shape = lab.crest(sid, i, pts, radius)
    side = {"setback": setback, "rise": rise, "dramatic": True}
    if shelf: side["shelf"] = True
    shape.update({"stroke_seed": seed, "sides": {hand: side}})
    return shape


def shapes():
    out = []
    # 1. a cliff with a shelf, the ground behind standing at its top
    out.append(lab.plot_land("k1", 0, [8, 9, 20, 22], [21, 22, 23, 22, 21], [8, 9, 20, 22]))
    out.append(cliff("k1-cliff", 0, [[0, 28, 10], [16, 30, 10], [30, 26, 10], [44, 31, 10], [56, 28, 10]], [4, 6], [9, 11], 7, shelf=True))
    # 2. two terraces and a road up them
    out.append(lab.plot_land("k2", 1, [8, 9, 14, 20, 22], [22, 23, 22, 23, 22], [8, 9, 14, 20, 22]))
    out.append(lab.flat("k2-low", 1, [[10, 26], [56, 24], [56, 42], [10, 44]], 14))
    out.append(lab.flat("k2-high", 1, [[16, 50], [56, 48], [56, 72], [16, 72]], 20))
    out.append(cliff("k2-cliff-low", 1, [[12, 18, 8], [30, 16, 8], [44, 19, 8], [56, 17, 8]], [3, 6], [5, 7], 3, radius=1))
    out.append(cliff("k2-cliff-high", 1, [[18, 44, 14], [34, 42, 14], [56, 45, 14]], [3, 5], [5, 7], 4, radius=1))
    out.append(lab.road("k2-road", 1, [[6, 1, 8], [5, 16, 10], [8, 28, 13], [7, 40, 16], [10, 52, 20], [18, 58, 20]], 2,
                        {"left": {"setback": [3, 4], "rise": [0, 1]}, "right": {"setback": [3, 4], "rise": [0, 2]}}, 9))
    # 3. a gorge
    out.append(lab.plot_land("k3", 2, [12, 16, 19, 20], [20, 21, 18, 21, 20], [12, 16, 19, 20]))
    out.append(lab.road("k3-gorge", 2, [[28, 1, 8], [24, 18, 8], [31, 36, 9], [26, 54, 10], [28, 71, 10]], 2,
                        {"left": {"setback": [2, 4], "rise": [8, 12], "dramatic": True},
                         "right": {"setback": [2, 4], "rise": [8, 12], "dramatic": True}}, 5))
    # 4. a cliff that dies out
    out.append(lab.plot_land("k4", 3, [8, 9, 18, 20], [20, 19, 16, 13, 12], [8, 9, 10, 11]))
    for k, (x0, x1, rise) in enumerate([(0, 22, [10, 12]), (20, 40, [6, 8]), (38, 56, [2, 3])]):
        out.append(cliff(f"k4-cliff-{k}", 3, [[x0, 30 - k, 10], [(x0 + x1) / 2, 32 - k, 10], [x1, 30 - k, 10]], [4, 6], rise, 11 + k))
    # 5. an escarpment under a massif
    out.append(lab.plot_land("k5", 4, [8, 9, 16, 22], massifs.BACK, [8, 9, 16, 22]))
    out.append(lab.flat("k5-bench", 4, [[0, 30], [56, 28], [56, 38], [0, 38]], 15))
    out.append(cliff("k5-cliff", 4, [[0, 22, 9], [18, 25, 9], [36, 21, 9], [56, 24, 9]], [3, 5], [5, 6], 2, radius=1))
    massif = massifs.lobed_massif("k5", 4, foot_base=50)
    massif["anchor_heights"] = [max(h, 15) for h in massif["anchor_heights"]]   # the foot stands on the bench
    out.append(massif)
    # 6. a butte
    out.append(lab.plot_land("k6", 5, [8, 10, 12, 14], [14, 15, 16, 15, 14], [8, 10, 12, 14]))
    outer = lab.ring_around(28, 40, 16, 12, 12, 0, wobble=[1, .9, 1.08, .95, 1.1, .92, 1, 1.05, .88, 1.06, .97, 1])
    outer = [[x, z, round(9 + 6 * z / 72)] for x, z, _ in outer]
    inner = [[round(28 + (x - 28) * 0.84, 2), round(40 + (z - 40) * 0.8, 2), 24] for x, z, _ in outer]
    top = [[round(28 + (x - 28) * 0.6, 2), round(40 + (z - 40) * 0.55, 2), 25] for x, z, _ in outer]
    out.append(lab.loft("k6-butte", 5, [p[:2] for p in outer], [p[2] for p in outer], [inner, top]))
    return out


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
