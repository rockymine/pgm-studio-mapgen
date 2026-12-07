#!/usr/bin/env python3
"""Writes lab-open-ground.layout.json and .intent.json: six plots of the open middle of a board, with no
mountain behind, each made interesting another way without noise, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-open-ground "Lab Open Ground"

Plot 1 is a drumlin field: five lofted drumlins 22 long and 5 high on a mesh given twelve proud points. Plot 2 is a broad soft
valley, a road on its floor whose sides rise 2 to 4 over 6 to 9 blocks into a mesh rising to y18 on both hands.
Plot 3 is a chain of three lofted knolls 24 across and 5 high on a curve, joined at their saddles by crests. Plot 4 is three terraces,
flats stepping up 3 at a time, a cliff 3 high under each and a road climbing them diagonally. Plot 5 is a stream:
a river modifier cut 2 deep along a winding line with banks over 5 blocks, and a bluff crest on the outside of one bend.
Plot 6 is the open mesh through twelve proud points under one octave of noise 16 across and 3 high, with one
drumlin.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-open-ground", "Lab Open Ground"
PROUD = [[8, 12, 9], [22, 8, 8], [40, 14, 10], [50, 24, 11], [12, 30, 11], [30, 26, 9], [44, 40, 12],
         [6, 46, 13], [24, 50, 11], [38, 58, 14], [14, 62, 14], [50, 62, 15]]


def area(i):
    x0, _ = lab.origin(i)
    return {"mirror": False, "areas": [{"kind": "polygon", "points": [[x0, 0], [x0 + lab.W, 0], [x0 + lab.W, lab.D], [x0, lab.D]]}]}


def plane(low, high):
    """The plot's mesh height at depth z, rounded up so a foot stands on it."""
    return lambda x, z: math.ceil(low + (high - low) * z / lab.D)


def drumlin_field(i):
    out = [lab.plot_land("g1", i, [8, 9, 11, 13], [13, 14, 14, 13], [8, 9, 11, 13], inner=PROUD)]
    for k, (cx, cz, angle) in enumerate([(14, 18, 60), (38, 24, 75), (22, 42, 55), (46, 50, 70), (12, 60, 65)]):
        out.append(lab.drumlin(f"g1-drumlin-{k}", i, cx, cz, 22, 9, angle, plane(8, 13), rise=5))
    return out


def soft_valley(i):
    out = [lab.plot_land("g2", i, [10, 13, 16, 18], [18, 16, 15, 16, 18], [10, 13, 16, 18])]
    out.append(lab.road("g2-floor", i, [[28, 1, 8], [24, 16, 9], [31, 32, 10], [26, 48, 11], [29, 62, 12], [28, 71, 13]], 2,
                        {"left": {"setback": [6, 9], "rise": [2, 4]}, "right": {"setback": [6, 9], "rise": [2, 4]}}, 31))
    return out


def knoll_chain(i):
    out = [lab.plot_land("g3", i, [8, 10, 12, 13], [13, 13, 13], [8, 10, 12, 13])]
    ground = plane(8, 13)
    centres = [(14, 20), (28, 38), (43, 54)]
    for k, (cx, cz) in enumerate(centres):
        foot = [[x, z, ground(x, z)] for x, z, _ in lab.ellipse(cx, cz, 12, 9, 30 + 10 * k, 14, 0)]
        base = ground(cx, cz)
        mid = lab.ellipse(cx, cz, 8, 6, 30 + 10 * k, 12, base + 3)
        top = lab.ellipse(cx, cz, 4, 3, 30 + 10 * k, 8, base + 5)
        out.append(lab.loft(f"g3-knoll-{k}", i, [p[:2] for p in foot], [p[2] for p in foot], [mid, top]))
    for k in range(2):
        (ax, az), (bx, bz) = centres[k], centres[k + 1]
        saddle = ground((ax + bx) / 2, (az + bz) / 2) + 3
        out.append(lab.crest(f"g3-saddle-{k}", i, [[ax + (bx - ax) * 0.3, az + (bz - az) * 0.3, saddle],
                                                   [ax + (bx - ax) * 0.7, az + (bz - az) * 0.7, saddle]], 1.5))
    return out


def terraces(i):
    out = [lab.plot_land("g4", i, [8, 11, 14, 17], [17, 17, 17], [8, 11, 14, 17])]
    for k, (z0, z1, h) in enumerate([(18, 34, 11), (38, 54, 14), (58, 72, 17)]):
        out.append(lab.flat(f"g4-terrace-{k}", i, [[0, z0], [56, z0 + 1], [56, z1], [0, z1]], h))
    out.append(lab.road("g4-road", i, [[50, 1, 8], [48, 10, 8], [44, 20, 11], [40, 30, 11], [36, 40, 14], [30, 50, 14],
                                      [26, 60, 17], [20, 69, 17]], 1.5,
                        {"left": {"setback": [2, 3], "rise": [0, 1]}, "right": {"setback": [2, 3], "rise": [0, 1]}}, 17))
    for k, (z, foot) in enumerate([(15, 8), (35, 11), (55, 14)]):
        cliff = lab.crest(f"g4-cliff-{k}", i, [[0, z, foot], [20, z - 1, foot], [38, z + 1, foot], [56, z, foot]], 1)
        cliff.update({"stroke_seed": 40 + k, "sides": {"right": {"setback": [2, 3], "rise": [3, 3], "dramatic": True}}})
        out.append(cliff)
    return out


STREAM = [[16, 1, 4], [22, 14, 4], [36, 24, 4], [38, 38, 4], [24, 50, 4], [22, 62, 4], [30, 71, 4]]


def stream(i):
    out = [lab.plot_land("g5", i, [9, 11, 13, 15], [15, 16, 15], [9, 11, 13, 15])]
    out.append(lab.crest("g5-bluff", i, [[46, 26, 13], [48, 34, 13], [45, 42, 13]], 1.5))
    return out


def rough_open(i):
    out = [lab.plot_land("g6", i, [8, 10, 13, 16], [16, 17, 16], [8, 10, 13, 16], inner=[[x, z, h + 1] for x, z, h in PROUD])]
    out.append(lab.drumlin("g6-drumlin", i, 30, 40, 20, 8, 65, plane(8, 16), rise=3))
    return out


def shapes():
    return drumlin_field(0) + soft_valley(1) + knoll_chain(2) + terraces(3) + stream(4) + rough_open(5)


def modifiers():
    return [
        {"id": "g5-stream", "op": "river", "depth": 2, "water": 1, "bank": 5,
         "mask": {"mirror": False, "areas": [{"kind": "line", "points": [p[:2] for p in lab.at(4, STREAM)], "width": 8}]}},
        {"id": "g6-noise", "op": "noise", "sizes": [{"cell": 16, "octaves": 1, "rise": 3}], "seed": 11, "mask": area(5)},
    ]


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes(), modifiers())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
