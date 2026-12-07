#!/usr/bin/env python3
"""Writes lab-massifs.layout.json and .intent.json: six plots that take the lofted massif of lab-edges further,
to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-massifs "Lab Massifs"

A massif's rings are drawn with lobes: the foot pushes forward in three spurs and draws back between them, the
shoulder repeats the lobes smaller, and the ridge is a thin ring along the top. Plot 1 is that loft alone. Plot 2
continues each lobe into the mesh as a crest and holds each re-entrant down with a low crest, a gully. Plot 3 is
a diagonal cuesta: a cliff whose foot is a band at y10, a shelf half way up, and the mesh falling gently from
its top to the far corner. Plot 4 is two lofted hills with a pass between them and a road through the pass,
its sides rising into both. Plot 5 is the plot 2 massif with a level terrace cut into its east shoulder at y20,
an override flat, and a path climbing to it. Plot 6 is plot 2's massif with lobes twice as deep.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-massifs", "Lab Massifs"
SIDE = [8, 10, 14, 20]
BACK = [22, 26, 24, 27, 23]
LOBES = [(9, 1.0), (29, 1.3), (48, 0.9)]       # each spur's x and its strength


def front(base, amp, width=6.5, lobes=LOBES, step=4, x0=0, x1=56):
    """A front edge from west to east: z falls toward the walkway by `amp` at each lobe."""
    pts = []
    for x in range(x0, x1 + 1, step):
        pull = sum(s * math.exp(-((x - lx) / width) ** 2) for lx, s in lobes)
        pts.append([x, round(base - amp * pull, 1)])
    return pts


def lobed_massif(tag, i, depth=1.0, foot_base=46, peak=(31, 27, 32)):
    """Foot, shoulder and ridge rings of a massif along the back edge; `depth` scales how far the lobes reach."""
    foot = front(foot_base, 12 * depth)
    foot_h = [10 + 1.5 * (1 - min(1, (foot_base - z) / 12)) for _, z in foot]
    ring = foot + [[56, 72], [0, 72]]
    heights = [round(h, 1) for h in foot_h] + [24, 23]
    shoulder = front(foot_base + 7, 7 * depth, x0=3, x1=53)
    sh = [[x, z, round(19 + 2 * math.sin(x / 7.0), 1)] for x, z in shoulder] + [[53, 70, 27], [3, 70, 25]]
    ridge_west = [[x, 63 - 1.5 * math.sin(x / 5.0)] for x in range(8, 49, 5)]
    ridge_h = [peak[0], peak[1], peak[2]]
    rh = lambda x: ridge_h[0] + (ridge_h[1] - ridge_h[0]) * min(1, x / 28) if x < 28 else ridge_h[1] + (ridge_h[2] - ridge_h[1]) * min(1, (x - 28) / 20)
    ridge = [[x, round(z, 1), round(rh(x) + 1.5 * math.cos(x / 3.0), 1)] for x, z in ridge_west] + \
            [[x, round(z + 4, 1), round(rh(x) - 1, 1)] for x, z in reversed(ridge_west)]
    return lab.loft(f"{tag}-massif", i, ring, heights, [sh, ridge])


def spurs_and_gullies(tag, i, depth=1.0):
    out = []
    for k, (lx, s) in enumerate(LOBES):
        tip = 46 - 12 * depth * s
        out.append(lab.crest(f"{tag}-spur-{k}", i, [[lx, tip + 2, 12], [lx + 2, tip - 8, 10.5], [lx + 1, tip - 18, 9]], 1))
    for k, gx in enumerate([19, 39]):
        out.append(lab.crest(f"{tag}-gully-{k}", i, [[gx, 48, 12], [gx - 1, 36, 9.5], [gx, 22, 8.5]], 1))
    return out


def shapes():
    out = []
    # 1. a lobed massif alone
    out.append(lab.plot_land("m1", 0, SIDE, BACK, SIDE))
    out.append(lobed_massif("m1", 0))
    # 2. the lobes continued by spurs, the re-entrants held down by gullies
    out.append(lab.plot_land("m2", 1, SIDE, BACK, SIDE))
    out.append(lobed_massif("m2", 1))
    out += spurs_and_gullies("m2", 1)
    # 3. a diagonal cuesta
    out.append(lab.plot_land("m3", 2, [8, 9, 10, 11], [12, 14, 18, 22, 25], [9, 14, 20, 24]))
    cliff = lab.crest("m3-cliff", 2, [[0, 40, 10], [12, 36, 10], [24, 26, 10], [36, 20, 10], [48, 10, 10], [56, 8, 10]], 1.5)
    cliff.update({"stroke_seed": 7, "sides": {"left": {"setback": [4, 7], "rise": [8, 12], "dramatic": True,
                                                        "shelf": True}}})
    out.append(cliff)
    # 4. two hills, a pass, a road through it
    out.append(lab.plot_land("m4", 3, SIDE, [20, 24, 18, 24, 20], SIDE))
    for k, (cx, peak) in enumerate([(13, 26), (44, 28)]):
        hill = lab.ring_around(cx, 50, 15, 20, 12, 11, wobble=[1, .9, 1.1, 1, .8, 1.05, 1, .95, 1.1, .85, 1, 1.1])
        out.append(lab.loft(f"m4-hill-{k}", 3, [[x, z] for x, z, _ in hill], [h for *_, h in hill],
                            [lab.ring_around(cx + 1, 54, 9, 12, 10, peak - 7, wobble=[1, .85, 1.1, 1, .9]),
                             lab.ring_around(cx + 2, 57, 3, 4, 8, peak)]))
    out.append(lab.road("m4-road", 3, [[29, 2, 8], [27, 20, 10], [29, 40, 14], [28, 60, 17], [29, 71, 18]], 1.5,
                        {"left": {"setback": [3, 5], "rise": [1, 3]}, "right": {"setback": [3, 5], "rise": [1, 3]}}, 5))
    # 5. a terrace cut into the massif's shoulder, and a path up to it
    out.append(lab.plot_land("m5", 4, SIDE, BACK, SIDE))
    out.append(lobed_massif("m5", 4))
    out += spurs_and_gullies("m5", 4)
    terrace = lab.flat("m5-terrace", 4, [[38, 52], [46, 50], [52, 54], [50, 60], [40, 60]], 20)
    terrace["override"] = True
    out.append(terrace)
    out.append(lab.road("m5-path", 4, [[30, 4, 8], [34, 20, 11], [38, 34, 15], [42, 46, 19], [44, 52, 20]], 1,
                        {"left": {"setback": [2, 4], "rise": [0, 2]}, "right": {"setback": [2, 4], "rise": [-2, 0]}}, 9))
    # 6. deeper lobes
    out.append(lab.plot_land("m6", 5, SIDE, BACK, SIDE))
    out.append(lobed_massif("m6", 5, depth=2.0, foot_base=50))
    out += spurs_and_gullies("m6", 5, depth=1.6)
    return out


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
