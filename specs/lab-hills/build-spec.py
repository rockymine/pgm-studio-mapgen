#!/usr/bin/env python3
"""Writes lab-hills.layout.json and .intent.json: six plots of one free-standing hill on the same mesh, each
stating its profile another way, to walk one after another.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/lab-hills "Lab Hills"

Every hill stands at the plot's middle, its foot an ellipse 24 by 18 at the mesh's height point by point and its
summit 6 courses over it. Plot 1 lofts it through two rings, 3 and 6 up, evenly spaced: the stacked baseline.
Plot 2 is convex, its rings wide so the shoulders stay broad. Plot 3 is concave, its rings narrow so the hill
steepens to a peak. Plot 4 states a ring at every course, six of them. Plot 5 is a ridge, a loft 32 by 12 with a
crest along its spine. Plot 6 is no loft at all: seven points inside the mesh, one at the summit and six round it
half way up.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "lab-hills", "Lab Hills"
CX, CZ, RX, RZ, ANGLE, RISE = 28, 38, 12, 9, 25, 6


def ground(x, z):
    return math.ceil(8 + 5 * z / lab.D)


def land(tag, i, inner=()):
    return lab.plot_land(tag, i, [8, 9, 11, 13], [13, 13, 13], [8, 9, 11, 13], inner=inner)


def hill(sid, i, fractions, rx=RX, rz=RZ):
    """A hill lofted through rings at `fractions`: (share of the foot's radii, courses up)."""
    foot = [[x, z, ground(x, z)] for x, z, _ in lab.ellipse(CX, CZ, rx, rz, ANGLE, 16, 0)]
    base = ground(CX, CZ)
    frames = [lab.ellipse(CX, CZ, rx * share, rz * share, ANGLE, max(6, round(16 * share)), base + up)
              for share, up in fractions]
    return lab.loft(sid, i, [p[:2] for p in foot], [p[2] for p in foot], frames)


def shapes():
    out = []
    out += [land("h1", 0), hill("h1-hill", 0, [(0.66, 3), (0.33, 6)])]
    out += [land("h2", 1), hill("h2-hill", 1, [(0.85, 3), (0.5, 6)])]
    out += [land("h3", 2), hill("h3-hill", 2, [(0.5, 2), (0.2, 6)])]
    out += [land("h4", 3), hill("h4-hill", 3, [(0.9, 1), (0.78, 2), (0.66, 3), (0.53, 4), (0.4, 5), (0.25, 6)])]
    out += [land("h5", 4), hill("h5-ridge", 4, [(0.7, 3), (0.45, 5)], rx=16, rz=6)]
    sx, sz = math.cos(math.radians(ANGLE)), math.sin(math.radians(ANGLE))
    top = ground(CX, CZ) + RISE
    out.append(lab.crest("h5-spine", 4, [[CX - 9 * sx, CZ - 9 * sz, top - 1], [CX, CZ, top], [CX + 9 * sx, CZ + 9 * sz, top - 1]], 1.5))
    base = ground(CX, CZ)
    ring = [[x, z, base + 3] for x, z, _ in lab.ellipse(CX, CZ, RX * 0.55, RZ * 0.55, ANGLE, 6, 0)]
    out += [land("h6", 5, inner=[[CX, CZ, base + RISE]] + ring)]
    return out


if __name__ == "__main__":
    layout, intent = lab.board(NAME, 6, shapes())
    lab.wool(layout)
    lab.write(HERE, SLUG, layout, intent)
