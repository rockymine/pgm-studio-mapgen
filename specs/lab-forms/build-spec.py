#!/usr/bin/env python3
"""Writes lab-forms.layout.json and .intent.json: six plots that take the forms of lab-combos a second time,
each changed where the first attempt failed, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-forms "Lab Forms"

Plot 1 is the valley again with lower massifs, ridges at y22-27, and a crest down each lobe to the valley floor.
Plot 2 is the basin again: its contours rise toward the back and stop short of the road, whose sides rise to meet
the mesh. Plot 3 is four drumlins, lofted hills 26 long and 9 wide turned 35 degrees, each steep at its upslope
end and tailing off downslope, its foot at the mesh's height point by point. Plot 4 is a cuesta: a cliff facing the walkway, a shelf half way up, and the dip
slope falling gently away behind its top. Plot 5 is a hill of irregular contours, each ring off-centre, with a
spur crest falling from the summit through them. Plot 6 is the lobed massif with a long foothill under each lobe,
drawn along the lobe rather than round.
"""
import importlib.util, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
spec = importlib.util.spec_from_file_location("massifs", os.path.join(os.path.dirname(HERE), "lab-massifs", "build-spec.py"))
massifs = importlib.util.module_from_spec(spec); spec.loader.exec_module(massifs)

SLUG, NAME = "lab-forms", "Lab Forms"


def runs(points, keep):
    """The points `keep` accepts, split into runs of neighbours."""
    out, run = [], []
    for p in points:
        if keep(p): run.append(p)
        elif run: out.append(run); run = []
    if run: out.append(run)
    return [r for r in out if len(r) >= 2]


def valley(i):
    out = [lab.plot_land("f1", i, [12, 15, 19, 22], [20, 17, 15, 17, 21], [12, 15, 19, 22])]
    lobes = [(20, 1.0), (46, 1.2)]
    west = lambda s, t: (t, s)
    east = lambda s, t: (56 - t, s)
    for tag, frame, lob in (("west", west, lobes), ("east", east, [(30, 1.1), (58, 0.9)])):
        out.append(lab.edge_massif(f"f1-{tag}", frame, 4, 70, lob,
                                   (13, 7, lambda s: 10 + s / 18), (8, 4, lambda s: 15 + s / 14),
                                   (3, 1.5, lambda s: 21 + s / 14 + 1.2 * math.cos(s / 4)), 21))
        for k, (s, strength) in enumerate(lob):
            tip = 13 + 7 * strength
            ax, az = frame(s, tip - 2); cx, cz = frame(s - 4, 25)
            out.append(lab.crest(f"f1-{tag}-spur-{k}", i, [[ax, az, round(11 + s / 18)], [cx, cz, round(9 + s / 30)]], 1.5))
    out.append(lab.road("f1-road", i, [[28, 1, 8], [27, 18, 9], [29, 36, 10], [27, 54, 12], [28, 70, 13]], 1.5,
                        {"left": {"setback": [3, 5], "rise": [0, 2]}, "right": {"setback": [3, 5], "rise": [0, 2]}}, 19))
    return out


def basin(i):
    out = [lab.plot_land("f2", i, [9, 11, 15, 19], [21, 23, 24, 23, 21], [9, 11, 15, 19])]
    out.append(lab.flat("f2-floor", i, [[20, 26], [32, 22], [40, 28], [38, 40], [26, 44], [18, 36]], 7))
    road_angle = math.atan2(10 - 34, 42 - 29)
    for k in range(3):
        r = 13 + 6 * k
        ring = []
        for d in range(0, 360, 15):
            a = math.radians(d)
            if abs((a - road_angle + math.pi) % (2 * math.pi) - math.pi) < math.radians(32): ring.append(None); continue
            h = round(8 + 0.5 * k + (2 + 4 * k) * (1 + math.sin(a)) / 2, 1)
            wob = 1 + 0.07 * math.sin(3 * a + k)
            ring.append([round(29 + r * 1.1 * wob * math.cos(a), 1), round(34 + r * wob * math.sin(a), 1), h])
        start = ring.index(None)
        ring = ring[start:] + ring[:start]
        for j, run in enumerate(runs(ring, lambda p: p is not None and 1 < p[0] < 55 and 2 < p[1] < 71)):
            out.append(lab.crest(f"f2-contour-{k}-{j}", i, run, 0.5))
    out.append(lab.road("f2-road", i, [[44, 1, 8], [44, 9, 8], [41, 16, 7.5], [36, 24, 7]], 1.5,
                        {"left": {"setback": [3, 5], "rise": [1, 3]}, "right": {"setback": [3, 5], "rise": [1, 3]}}, 23))
    return out


def drumlins(i):
    out = [lab.plot_land("f3", i, [8, 10, 13, 16], [16, 18, 17, 18, 16], [8, 10, 13, 16])]
    for k, (cx, cz) in enumerate([(14, 18), (38, 22), (20, 46), (44, 52)]):
        ground = round(9 + 8 * cz / 72)
        sx, sz = math.cos(math.radians(35)) * 4, math.sin(math.radians(35)) * 4
        foot = [[x, z, round(9 + 8 * z / 72)] for x, z, _ in lab.ellipse(cx, cz, 13, 4.5, 35, 12, 0)]
        mid = lab.ellipse(cx + sx, cz + sz, 8, 3, 35, 10, ground + 3)
        top = lab.ellipse(cx + 1.6 * sx, cz + 1.6 * sz, 3.5, 1.8, 35, 6, ground + 4)
        out.append(lab.loft(f"f3-drumlin-{k}", i, [p[:2] for p in foot], [p[2] for p in foot], [mid, top]))
    return out


def cuesta(i):
    out = [lab.plot_land("f4", i, [8, 11, 21, 18, 15], [14, 15, 15, 16, 15], [8, 21, 18, 16, 15])]
    cliff = lab.crest("f4-cliff", i, [[0, 30, 10], [14, 27, 10], [28, 22, 10], [42, 18, 10], [56, 14, 10]], 1.5)
    cliff.update({"stroke_seed": 7, "sides": {"right": {"setback": [4, 6], "rise": [8, 10], "dramatic": True,
                                                         "shelf": True}}})
    out.append(cliff)
    return out


def contour_hill(i):
    out = [lab.plot_land("f5", i, [8, 9, 11, 12], [12, 13, 14, 13, 12], [8, 9, 11, 12])]
    for k, (cx, cz, r, h) in enumerate([(27, 38, 25, 10), (29, 40, 19, 13), (26, 43, 13, 16), (28, 44, 8, 19)]):
        ring = lab.ellipse(cx, cz, r, r * 0.82, 15 * k, 14, h)
        ring = [[p[0] * (1 + 0.0 * k), p[1], p[2]] for p in ring]
        for j, run in enumerate(runs(ring[:13], lambda p: 1 < p[0] < 55 and 2 < p[1] < 71)):
            out.append(lab.crest(f"f5-contour-{k}-{j}", i, run, 0.5))
    knoll = lab.ellipse(28, 45, 4, 3, 20, 8, 19)
    out.append(lab.loft("f5-summit", i, [p[:2] for p in knoll], [19] * 8, [lab.ellipse(28.5, 45, 1.5, 1.2, 20, 6, 21)]))
    out.append(lab.crest("f5-spur", i, [[31, 42, 19], [37, 33, 15.5], [42, 22, 12], [45, 10, 9]], 1.5))
    return out


def foothills(i):
    out = [lab.plot_land("f6", i, massifs.SIDE, massifs.BACK, massifs.SIDE)]
    out.append(massifs.lobed_massif("f6", i))
    for k, (lx, strength) in enumerate(massifs.LOBES):
        tip = 46 - 12 * strength
        foot = lab.ellipse(lx + 1, tip - 4, 4.5, 10, 0, 10, 11)
        out.append(lab.loft(f"f6-foothill-{k}", i, [p[:2] for p in foot], [11] * 10,
                            [lab.ellipse(lx + 1, tip - 2, 3, 6.5, 0, 8, 13), lab.ellipse(lx + 1, tip - 1, 1.8, 3.5, 0, 6, 14)]))
        out.append(lab.crest(f"f6-spur-{k}", i, [[lx + 1, tip - 13, 10], [lx + 2, tip - 20, 9]], 1))
    for k, gx in enumerate([19, 39]):
        out.append(lab.crest(f"f6-gully-{k}", i, [[gx, 48, 12], [gx - 1, 36, 9.5], [gx, 22, 8.5]], 1))
    return out


def shapes():
    return valley(0) + basin(1) + drumlins(2) + cuesta(3) + contour_hill(4) + foothills(5)


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
