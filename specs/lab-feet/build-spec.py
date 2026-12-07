#!/usr/bin/env python3
"""Writes lab-feet.layout.json and .intent.json: eight plots of the same drumlin field, each meeting the mesh at
the drumlins' feet another way, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-feet "Lab Feet"

Every plot carries five drumlins 22 long and 5 high, their feet at a plane rising from y8 to y13. Plot 1 lays them
on a mesh given twelve proud points, which the plane does not know about. Plot 2 adds a collar: a mesh point at
the plane's height two blocks out from every foot point. Plot 3 lays them on the mesh with no proud points, the
plane and the mesh agreeing. Plot 4 stands every foot one course above the plane, a plinth. Plots 5 and 6 draw every ring of the drumlin
through twice and two thirds as many points as plot 1's twelve, on plot 1's mesh. Plot 7 stands every foot two courses above the plane, and plot 8 puts the collar five blocks
out.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-feet", "Lab Feet"
PROUD = [[8, 12, 9], [22, 8, 8], [40, 14, 10], [50, 24, 11], [12, 30, 11], [30, 26, 9], [44, 40, 12],
         [6, 46, 13], [24, 50, 11], [38, 58, 14], [14, 62, 14], [50, 62, 15]]
FIELD = [(14, 18, 60), (38, 24, 75), (22, 42, 55), (46, 50, 70), (12, 60, 65)]
LENGTH, WIDTH = 22, 9


def plane(lift=0):
    return lambda x, z: math.ceil(8 + 5 * z / lab.D) + lift


def collar(reach=2):
    """Mesh points `reach` blocks out from every drumlin's foot, at the plane's height."""
    points = []
    for cx, cz, angle in FIELD:
        for x, z, _ in lab.ellipse(cx, cz, LENGTH / 2 + reach, WIDTH / 2 + reach, angle, 12, 0):
            if 1 < x < lab.W - 1 and 1 < z < lab.D - 1:
                points.append([x, z, plane()(x, z)])
    return points


def field(tag, i, inner, lift=0):
    out = [lab.plot_land(tag, i, [8, 9, 11, 13], [13, 14, 14, 13], [8, 9, 11, 13], inner=inner)]
    for k, (cx, cz, angle) in enumerate(FIELD):
        out.append(lab.drumlin(f"{tag}-drumlin-{k}", i, cx, cz, LENGTH, WIDTH, angle, plane(lift), rise=5))
    return out


def fine_drumlin(sid, i, cx, cz, angle, ground, points):
    """A drumlin as `lab.drumlin` lays it, its foot, mid and top rings drawn through `points`, `0.8` and `0.5` as many points."""
    sx, sz = math.cos(math.radians(angle)) * LENGTH / 6.5, math.sin(math.radians(angle)) * LENGTH / 6.5
    foot = [[x, z, round(ground(x, z))] for x, z, _ in lab.ellipse(cx, cz, LENGTH / 2, WIDTH / 2, angle, points, 0)]
    base = round(ground(cx, cz))
    mid = lab.ellipse(cx + sx, cz + sz, LENGTH * 0.31, WIDTH * 0.33, angle, round(points * 0.8), base + 4)
    top = lab.ellipse(cx + 1.6 * sx, cz + 1.6 * sz, LENGTH * 0.13, WIDTH * 0.2, angle, round(points * 0.5), base + 5)
    return lab.loft(sid, i, [p[:2] for p in foot], [p[2] for p in foot], [mid, top])


def fine_field(tag, i, inner, points):
    out = [lab.plot_land(tag, i, [8, 9, 11, 13], [13, 14, 14, 13], [8, 9, 11, 13], inner=inner)]
    for k, (cx, cz, angle) in enumerate(FIELD):
        out.append(fine_drumlin(f"{tag}-drumlin-{k}", i, cx, cz, angle, plane(), points))
    return out


def shapes():
    return (field("e1", 0, PROUD) + field("e2", 1, PROUD + collar()) + field("e3", 2, ()) +
            field("e4", 3, PROUD, lift=1) + fine_field("e5", 4, PROUD, 24) + fine_field("e6", 5, PROUD, 8) +
            field("e7", 6, PROUD, lift=2) + field("e8", 7, PROUD + collar(5)))


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 8, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
