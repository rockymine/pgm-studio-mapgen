#!/usr/bin/env python3
"""Writes lab-rivers.layout.json and .intent.json: six plots of a river running down a slope from the plot's back
to the walkway, each set among other ground another way, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-rivers "Lab Rivers"

Every plot is a mesh rising from y9 at the walkway to y17 at its back, and every river is a `river` modifier
cut 2 deep with banks over 4 blocks along a meandering line, stepping down in falls where the slope makes it.
Plot 1 is the river alone. Plot 2 adds a bluff crest over each outer bend. Plot 3 lets it leave a lake at the
plot's back. Plot 4 runs it down a valley between two lobed massifs. Plot 5 runs it along the foot of a cliff 6
high, the mesh behind the cliff stated at its top. Plot 6 sets three drumlins beside it, their tails downstream.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-rivers", "Lab Rivers"
COURSE = [[30, 74], [26, 60], [36, 46], [24, 30], [32, 16], [28, -1]]


def ground(x, z):
    return math.ceil(9 + 8 * z / lab.D)


def land(tag, i):
    return lab.plot_land(tag, i, [10, 12, 15, 18], [18, 17, 18], [10, 12, 15, 18])


def river(rid, i, course=COURSE):
    return {"id": rid, "op": "river", "depth": 2, "water": 1, "bank": 4,
            "mask": {"mirror": False, "areas": [{"kind": "line", "points": [p[:2] for p in lab.at(i, course)], "width": 8}]}}


def shapes():
    out = [land(f"r{i + 1}", i) for i in range(6) if i != 4]
    out.append(lab.plot_land("r5", 4, [10, 12, 15, 18], [18, 17, 18, 21, 24], [15, 18, 21, 24]))
    # 2: bluffs over the outer bends
    out.append(lab.crest("r2-bluff-0", 1, [[42, 40, ground(0, 40) + 4], [45, 46, ground(0, 46) + 4], [42, 52, ground(0, 52) + 4]], 1.5))
    out.append(lab.crest("r2-bluff-1", 1, [[16, 24, ground(0, 24) + 4], [14, 30, ground(0, 30) + 4], [16, 36, ground(0, 36) + 4]], 1.5))
    # 4: a valley between two lobed massifs
    for tag, frame, lobes in (("west", lambda s, t: (t, s), [(20, 1.0), (50, 1.1)]),
                              ("east", lambda s, t: (56 - t, s), [(34, 1.0), (60, 0.9)])):
        massif = lab.edge_massif(f"r4-{tag}", lambda s, t, frame=frame: lab.at(3, [frame(s, t)])[0], 4, 70, lobes,
                                 (12, 6, lambda s: 11 + s / 9), (7, 3, lambda s: 16 + s / 10),
                                 (2.5, 1, lambda s: 21 + s / 12), 21)
        out.append(massif)
    # 5: a cliff 6 high beside the river, the mesh behind it stated at its top
    cliff = lab.crest("r5-cliff", 4, [[44, 2, 9], [42, 18, 11], [44, 36, 13], [42, 56, 15], [44, 70, 17]], 1.5)
    cliff.update({"stroke_seed": 51, "sides": {"left": {"setback": [3, 4], "rise": [6, 6], "dramatic": True}}})
    out.append(cliff)
    # 6: drumlins beside the river, tails downstream
    for k, (cx, cz) in enumerate([(12, 52), (44, 32), (12, 18)]):
        out.append(lab.drumlin(f"r6-drumlin-{k}", 5, cx, cz, 18, 8, 90, ground, rise=4))
    return out


def modifiers():
    out = [river(f"r{i + 1}-river", i) for i in (0, 1, 3, 5)]
    x0, _ = lab.origin(2)
    out.append({"id": "r3-lake", "op": "lake", "depth": 2, "shore": 3,
                "mask": {"mirror": False, "areas": [{"kind": "ellipse", "at": [x0 + 28, 58], "rx": 11, "rz": 7, "angle": 10}]}})
    out.append(river("r3-river", 2, [[28, 56], [36, 46], [24, 30], [32, 16], [28, -1]]))
    out.append(river("r5-river", 4, [[22, 74], [20, 56], [24, 36], [20, 18], [22, -1]]))
    return out


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes(), modifiers())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
