#!/usr/bin/env python3
"""Writes lab-roads.layout.json and .intent.json: six plots of the stepwise order — a road with lofted sides
first, the places it reaches, the mesh, then the crests — each trying the road's sides another way.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-roads "Lab Roads"

Every plot's road runs from the walkway at y8 to a level place at its back. Plot 1's sides rise 0-2, the
placed-moor way. Plot 2's road follows a hillside: its uphill side rises 4-7 and its downhill side falls 1-3, a
terrace road. Plot 3's road runs in a cutting through a lofted hill, its sides rising 2-4 and dramatic. Plot 4's
sides rise and fall, -3 to 4, so the road alternates between a bank and a cutting. Plot 5 is the full stepwise
order: a winding road, a plaza half way and a lookout at the back as places, the mesh, then two crests framing
the road and a gully beside it. Plot 6 is a hairpin climbing 14 courses to a plateau, the plateau a lofted shelf
and the inside of each bend held up by a crest.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-roads", "Lab Roads"
SIDE = [8, 10, 13, 16]
BACK = [16, 18, 17, 19, 16]
WIND = [[28, 1, 8], [24, 14, 9], [32, 28, 11], [26, 42, 13], [30, 54, 14]]


def side(setback, rise, dramatic=False):
    s = {"setback": setback, "rise": rise}
    if dramatic: s["dramatic"] = True
    return s


def landing(tag, i, h=14):
    return lab.flat(f"{tag}-landing", i, [[22, 54], [38, 54], [40, 62], [34, 66], [22, 64]], h)


def shapes():
    out = []
    # 1. sides rising 0-2
    out.append(lab.plot_land("r1", 0, SIDE, BACK, SIDE))
    out.append(landing("r1", 0))
    out.append(lab.road("r1-road", 0, WIND, 2, {"left": side([4, 5], [0, 2]), "right": side([4, 5], [0, 2])}, 13))
    # 2. a terrace road along a hillside
    out.append(lab.plot_land("r2", 1, [10, 14, 18, 22], [22, 24, 23, 22, 21], [8, 9, 10, 12]))
    out.append(lab.flat("r2-landing", 1, [[40, 56], [54, 56], [54, 68], [40, 68]], 16))
    out.append(lab.road("r2-road", 1, [[44, 1, 8], [40, 16, 10], [34, 30, 12], [36, 44, 14], [46, 58, 16]], 2,
                        {"left": side([4, 7], [4, 7]), "right": side([4, 6], [-3, -1])}, 21))
    # 3. a cutting through a lofted hill
    out.append(lab.plot_land("r3", 2, SIDE, BACK, SIDE))
    out.append(landing("r3", 2, 13))
    hill = lab.ring_around(28, 30, 22, 14, 12, 10, wobble=[1, .9, 1.05, 1, .85, 1.1, 1, .95, 1.05, .9, 1, 1.1])
    out.append(lab.loft("r3-hill", 2, [[x, z] for x, z, _ in hill], [h for *_, h in hill],
                        [lab.ring_around(26, 31, 13, 8, 10, [17, 18, 19, 18, 17, 16, 17, 18, 18, 17]),
                         lab.ring_around(25, 32, 4, 3, 6, 21)]))
    out.append(lab.road("r3-road", 2, [[30, 1, 8], [28, 16, 10], [27, 30, 12], [29, 44, 12], [30, 56, 13]], 1.5,
                        {"left": side([3, 5], [2, 4], True), "right": side([3, 5], [2, 4], True)}, 3))
    # 4. a road that alternates bank and cutting
    out.append(lab.plot_land("r4", 3, SIDE, BACK, SIDE, inner=[[10, 36, 14], [46, 30, 15]]))
    out.append(landing("r4", 3))
    out.append(lab.road("r4-road", 3, WIND, 2, {"left": side([4, 6], [-3, 4]), "right": side([4, 6], [-3, 4])}, 17))
    # 5. the full stepwise order
    out.append(lab.plot_land("r5", 4, SIDE, [18, 22, 20, 24, 19], SIDE))
    out.append(lab.flat("r5-plaza", 4, [[30, 22], [40, 20], [44, 28], [36, 33], [29, 30]], 11))
    out.append(lab.flat("r5-lookout", 4, [[8, 58], [18, 56], [22, 64], [14, 70], [6, 66]], 17))
    out.append(lab.road("r5-road", 4, [[28, 1, 8], [24, 12, 9], [30, 20, 11], [24, 38, 13], [16, 52, 15], [14, 58, 17]], 2,
                        {"left": side([4, 6], [0, 3]), "right": side([4, 6], [0, 3])}, 11))
    out.append(lab.crest("r5-crest-e", 4, [[50, 14, 12], [46, 34, 17], [36, 50, 21], [30, 66, 23]], 0.5))
    out.append(lab.crest("r5-crest-w", 4, [[4, 22, 11], [10, 34, 15], [6, 46, 16]], 0.5))
    out.append(lab.crest("r5-gully", 4, [[44, 62, 15], [40, 44, 12], [46, 26, 10], [50, 6, 8.5]], 1))
    # 6. a hairpin climbing to a plateau
    out.append(lab.plot_land("r6", 5, [8, 12, 18, 24], [26, 26, 25, 26, 26], [8, 12, 18, 24]))
    shelf = [[0, 52], [20, 50], [40, 52], [56, 50], [56, 72], [0, 72]]
    out.append(lab.loft("r6-plateau", 5, shelf, [22, 22, 22, 22, 26, 26],
                        [[[4, 56, 23], [28, 54, 22.5], [52, 56, 23], [52, 70, 26], [4, 70, 26]]]))
    out.append(lab.road("r6-road", 5, [[10, 1, 8], [12, 14, 10], [36, 20, 13], [48, 28, 15], [40, 36, 17],
                                        [14, 40, 19], [8, 46, 21], [16, 54, 22]], 2,
                        {"left": side([3, 5], [0, 2]), "right": side([3, 5], [-2, 1])}, 7))
    out.append(lab.crest("r6-bend-e", 5, [[44, 30, 15], [40, 32, 16]], 1))
    out.append(lab.crest("r6-bend-w", 5, [[12, 42, 19.5], [16, 44, 20]], 1))
    return out


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
