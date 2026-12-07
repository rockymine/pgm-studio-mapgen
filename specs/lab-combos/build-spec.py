#!/usr/bin/env python3
"""Writes lab-combos.layout.json and .intent.json: six plots that combine what the four earlier labs found to
read well, each a small landscape rather than one technique, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-combos "Lab Combos"

Plot 1 is a valley between two lobed massifs, one along each side edge, a road on its floor and a gully beside
it. Plot 2 is a basin: a level place at y7 below the walkway, contour crests rising round it to a lofted rim
along the back, and a road falling into it. Plot 3 is hill country of low rounded spurs, crests 1.5 wide that
stand at most 4 courses over the mesh round them, each ending on a small level place. Plot 4 is a cliff band
whose top is a shelf at y15 that runs back to a lobed massif's foot, a road ramping up through a gap in the
band. Plot 5 is a broad hill of contour crests with a lofted knoll on its top and a level place beside it.
Plot 6 is the lobed massif with three low lofted knolls in front of it and eight stated points a course or two
proud of the mesh, to break the plain without noise.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lab-massifs"))
import lab  # noqa: E402

SLUG, NAME = "lab-combos", "Lab Combos"


def lobed(front_pts, back_pts, foot_h, shoulder, ridge, sid, i):
    """A massif from its lobed front, the back line it stands against, and two inner frames."""
    ring = front_pts + back_pts
    heights = foot_h + [p[2] for p in back_pts]
    return lab.loft(sid, i, [[x, z] for x, z, *_ in ring], heights, [shoulder, ridge])


def side_massif(sid, i, west):
    """A lobed massif along the plot's west (or east) edge, its spurs reaching into the valley."""
    sign, edge = (1, 0) if west else (-1, 56)
    lobes = [(14, 1.0), (36, 1.2), (58, 0.8)]
    def reach(z, base, amp):
        return base + amp * sum(s * math.exp(-((z - lz) / 6.5) ** 2) for lz, s in lobes)
    zs = list(range(6, 71, 4))
    front = [[edge + sign * reach(z, 16, 9), z] for z in zs]
    foot_h = [10 + z / 18 for z in zs]
    back = [[edge, 72, 26], [edge, 4, 18]]
    shoulder = [[edge + sign * reach(z, 10, 5), z, round(17 + z / 10 + 1.5 * math.sin(z / 6), 1)] for z in range(8, 69, 5)] + \
               [[edge + sign * 1, 70, 26], [edge + sign * 1, 6, 18]]
    ridge = [[edge + sign * (4 + 1.2 * math.sin(z / 5)), z, round(22 + z / 8 + 2 * math.cos(z / 4), 1)] for z in range(10, 67, 6)] + \
            [[edge + sign * (6.5 + 1.2 * math.sin(z / 5)), z, round(20 + z / 8, 1)] for z in range(64, 9, -6)]
    if not west:
        front.reverse(); foot_h.reverse()
    front = [[round(x, 1), z] for x, z in front]
    return lobed(front, back if west else list(reversed(back)), [round(h, 1) for h in foot_h],
                 [[round(x, 1), z, h] for x, z, h in shoulder], [[round(x, 1), z, h] for x, z, h in ridge], sid, i)


def shapes():
    out = []
    # 1. a valley between two massifs
    out.append(lab.plot_land("c1", 0, [16, 20, 24, 27], [22, 18, 16, 18, 24], [16, 20, 24, 27]))
    out.append(side_massif("c1-west", 0, True))
    out.append(side_massif("c1-east", 0, False))
    out.append(lab.road("c1-road", 0, [[28, 1, 8], [26, 18, 9], [30, 36, 11], [27, 54, 13], [28, 70, 15]], 1.5,
                        {"left": lab_side([3, 5], [0, 2]), "right": lab_side([3, 5], [0, 2])}, 19))
    out.append(lab.crest("c1-gully", 0, [[34, 70, 14], [35, 50, 11.5], [33, 30, 9.5], [35, 10, 8.5]], 1))
    # 2. a basin
    out.append(lab.plot_land("c2", 1, [9, 12, 16, 20], [22, 24, 25, 24, 22], [9, 12, 16, 20]))
    out.append(lab.flat("c2-floor", 1, [[18, 22], [32, 18], [42, 26], [40, 38], [26, 42], [16, 34]], 7))
    for k, (grow, h) in enumerate([(5, 9), (10, 12), (16, 15)]):
        ring = lab.ring_around(29, 30, 13 + grow, 11 + grow, 9, h, wobble=[1, .92, 1.06, 1, .9, 1.08, .95, 1.04, 1])
        ring = [p for p in ring if 2 < p[0] < 54 and p[1] > 6] + []
        out.append(lab.crest(f"c2-contour-{k}", 1, ring, 0.5))
    rim = [[0, 58], [14, 54], [28, 58], [42, 53], [56, 57], [56, 72], [0, 72]]
    out.append(lab.loft("c2-rim", 1, rim, [17, 17, 18, 17, 17, 22, 22],
                        [[[4, 62, 21], [16, 60, 23], [28, 63, 22], [40, 59, 24], [52, 62, 21], [52, 70, 24], [4, 70, 24]],
                         [[10, 66, 25], [24, 66, 24], [40, 65, 26], [46, 68, 26], [24, 69, 25]]]))
    out.append(lab.road("c2-road", 1, [[44, 1, 8], [44, 8, 8], [42, 16, 7.5], [36, 22, 7]], 1.5,
                        {"left": lab_side([3, 4], [1, 2]), "right": lab_side([3, 4], [1, 2])}, 23))
    # 3. hill country of low rounded spurs
    out.append(lab.plot_land("c3", 2, [8, 10, 13, 16], [16, 18, 19, 18, 17], [8, 11, 14, 16],
                             inner=[[28, 40, 12], [10, 52, 14], [46, 52, 14]]))
    for k, spur in enumerate([[[6, 66, 18], [10, 52, 17], [8, 38, 14], [12, 26, 12]],
                              [[24, 68, 19], [26, 56, 18], [30, 44, 16], [27, 32, 14], [30, 20, 12]],
                              [[46, 66, 18], [48, 54, 17], [44, 42, 15], [48, 30, 12]]]):
        out.append(lab.crest(f"c3-spur-{k}", 2, spur, 1.5))
        x, z, h = spur[-1]
        out.append(lab.flat(f"c3-end-{k}", 2, [[x - 4, z - 3], [x + 4, z - 4], [x + 5, z + 2], [x - 3, z + 3]], h))
    # 4. a cliff band, a shelf behind it, a massif at the back, a ramp through a gap
    out.append(lab.plot_land("c4", 3, [8, 10, 15, 22], [24, 26, 25, 27, 24], [8, 10, 15, 22]))
    shelf = lab.flat("c4-shelf", 3, [[0, 32], [22, 30], [22, 46], [0, 46]], 15)
    shelf2 = lab.flat("c4-shelf-e", 3, [[34, 30], [56, 32], [56, 46], [34, 46]], 15)
    out += [shelf, shelf2]
    for k, line in enumerate([[[0, 28, 10], [10, 26, 10], [20, 27, 10]], [[36, 27, 10], [46, 25, 10], [56, 28, 10]]]):
        cliff = lab.crest(f"c4-cliff-{k}", 3, line, 1)
        cliff.update({"stroke_seed": 5 + k, "sides": {"left": {"setback": [2, 3], "rise": [4, 5], "dramatic": True}}})
        out.append(cliff)
    out.append(lab.road("c4-ramp", 3, [[28, 1, 8], [28, 14, 10], [28, 26, 13], [28, 38, 15], [28, 46, 15]], 2,
                        {"left": lab_side([2, 3], [0, 1]), "right": lab_side([2, 3], [0, 1])}, 31))
    out.append(lab.loft("c4-massif", 3, [[0, 50], [12, 46], [24, 52], [34, 47], [46, 52], [56, 48], [56, 72], [0, 72]],
                        [16, 15.5, 16, 15.5, 16, 15.5, 24, 24],
                        [[[4, 56, 21], [14, 54, 22], [26, 58, 21], [36, 54, 23], [52, 56, 21], [52, 70, 27], [4, 70, 26]],
                         [[10, 63, 27], [24, 64, 26], [38, 61, 29], [48, 64, 27], [30, 68, 28]]]))
    # 5. a broad hill of contours with a knoll and a place
    out.append(lab.plot_land("c5", 4, [8, 9, 11, 12], [12, 13, 14, 13, 12], [8, 9, 11, 12]))
    for k, (r, h) in enumerate([(26, 10), (20, 13), (14, 16), (9, 18)]):
        ring = lab.ring_around(28, 40, r, r * 0.85, 11, h, wobble=[1, .9, 1.1, .95, 1.05, 1, .88, 1.08, 1, .94, 1.04], turn=0.3 * k)
        ring = [p for p in ring if 1 < p[0] < 55 and 2 < p[1] < 71]
        out.append(lab.crest(f"c5-contour-{k}", 4, ring + ring[:1] if len(ring) == 11 else ring, 0.5))
    knoll = lab.ring_around(24, 42, 6, 5, 8, 18)
    out.append(lab.loft("c5-knoll", 4, [[x, z] for x, z, _ in knoll], [18] * 8,
                        [lab.ring_around(24, 42, 3, 2.5, 6, 20), lab.ring_around(24.5, 42, 1, 1, 4, 21)]))
    out.append(lab.flat("c5-place", 4, [[32, 36], [38, 36], [39, 44], [32, 45]], 18))
    # 6. a massif with low lofted knolls and proud points in front
    out.append(lab.plot_land("c6", 5, [8, 10, 14, 20], [22, 26, 24, 27, 23], [8, 10, 14, 20],
                             inner=[[8, 14, 9.5], [20, 8, 9], [34, 16, 10], [48, 10, 9.5], [14, 30, 12], [40, 28, 12.5],
                                    [28, 24, 11], [52, 22, 11]]))
    import importlib.util
    spec = importlib.util.spec_from_file_location("massifs", os.path.join(os.path.dirname(HERE), "lab-massifs", "build-spec.py"))
    massifs = importlib.util.module_from_spec(spec); spec.loader.exec_module(massifs)
    out.append(massifs.lobed_massif("c6", 5))
    out += massifs.spurs_and_gullies("c6", 5)
    for k, (cx, cz, h) in enumerate([(12, 20, 13), (40, 18, 12.5), (26, 30, 14)]):
        ring = lab.ring_around(cx, cz, 6, 4.5, 9, 10, wobble=[1, .85, 1.1, .95, 1.05, .9, 1, 1.1, .9], turn=k)
        out.append(lab.loft(f"c6-knoll-{k}", 5, [[x, z] for x, z, _ in ring], [10] * 9,
                            [lab.ring_around(cx + .5, cz, 3, 2.2, 7, h - 1.5), lab.ring_around(cx + .8, cz, 1, 0.8, 4, h)]))
    return out


def lab_side(setback, rise):
    return {"setback": setback, "rise": rise}


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
