"""Design 14, "Pond": a small board, of the size Minuyo's smallest DTM maps are, made with design 13's steps unchanged.

    python design14.py                  # renders/design14/
    python design14.py <world-dir>      # and the world: one copy per step in one line

Minuyo's DTM maps measured (CommunityMaps, dtcm/): Frog Pond and Reindeer Trails hold about 7,300 columns of land in a
box of 91 x 141 for both teams; the Dream maps 14,000 to 17,000. A half of Frog Pond's size is about 91 x 70, some 3,650
columns. This half is 60 x 72 (4,320 columns), against design 13's 94 x 160.

Only the board's numbers change: its size; a road 3 wide; the first pass 3-6 blocks out; a monument's shelf, a camp,
the spawn's shelf at the road's end; a pond; four short crests; heights scaled to the size. The path to the camp is
not laid: it is painted onto the finished terrain, as every path but the main one is.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import design10 as D10
import design11 as D11
import design12 as D12
import design13 as D13
import design7 as D7
import design9 as D9
import night_design4 as D4

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "renders", "design14")
X0, X1, Z0, Z1 = -30, 29, 0, 71

ROAD = [(-0.5, 10, -0.5), (6, 10, 8), (4, 11, 15), (-5, 12, 21), (-10, 13, 29), (-5, 14, 37), (5, 15, 43), (9, 16, 50),
        (5, 17, 57), (0, 18, 62), (2, 18, 67)]
PLACES = {"middle": (0, 2, 10), "monument": (-15, 46, 15), "spawn": (3, 66, 18), "village": (-20, 17, 12),
          "lookout": (20, 60, 26)}
PAINTED = [                                                            # painted on, never laid
    [(-6, 12, 21), (-10, 12, 20.5), (-14, 12, 19), (-19, 12, 18)],      # to the camp
    [(-9, 14, 31), (-12, 14, 33), (-14, 15, 37), (-15, 15, 41)],        # to the monument, from the road below it
    [(3, 17, 57), (-2, 17, 55.5), (-7, 16, 53), (-12, 15, 50)],         # to the monument, from the road above it
    [(6, 15, 44), (9, 14, 41), (12, 13, 37), (14, 12, 34)],             # down to the pond
]

# the middle section: rows across the road (u across, v along, height over the road) from the centre outward; it is
# laid turned as well, so the middle is the same seen from either half
MIDDLE = dict(y=9, rows=[                                              # y: the road's top block at the centre
    [(-10, 0, 1), (-6, 0, 0), (0, 0, 0), (6, 0, 0), (10, 0, 1)],
    [(-9, 3.5, 1), (-4, 4, 0), (3, 3.5, 0), (8, 3, 1)],
    [(-5, 6.5, 0), (4, 6, 0)],
])

FLATS = [
    dict(name="spawn", cx=4, cz=66, turn=10, base=18, frames=[
        [(-4, -3.5, 0), (4, -4, 0)], [(-6, -1, 0), (1, -0.5, 0), (6, -1.5, 0)],
        [(-6, 2, 0), (0, 2.5, 1), (5, 1.5, 1)], [(-3, 4.5, 1), (3, 4, 1)]]),
    dict(name="monument", cx=-16, cz=46, turn=55, base=15, frames=[
        [(-4, -4, 0), (4, -4.5, 0)], [(-6, -1.5, 0), (0, -0.5, 0), (7, -2, 1)],
        [(-5, 2, 1), (-1, 2.5, 1), (6, 1.5, 1)], [(-3, 4.5, 1), (3, 4, 1)]]),
    dict(name="village", cx=-21, cz=17, turn=-25, base=12, frames=[          # the camp
        [(-4, -4, 0), (4, -4.5, 0)], [(-6, -1.5, 0), (1, -1, 0), (6, -2, 0)],
        [(-5, 1.5, 0), (0, 2.5, 1), (6, 1, 1)], [(-3, 4.5, 1), (3, 4, 1)]]),
]
BAND = {
    "east": [(0, 4, 0), (15, 5, 1), (30, 4, 2), (42, 3, 3), (50, 3, 3), (58, 5, 1), (71, 4, 1)],
    "west": [(0, 4, 0), (12, 5, -1), (24, 6, 0), (36, 5, 1), (48, 4, 2), (60, 4, 2), (71, 4, 1)],
}
CRESTS = [
    [(34, 4, 25), (26, 10, 22), (21, 14, 19)],
    [(34, 52, 30), (26, 55, 27), (21, 50, 23)],
    [(-35, 76, 32), (-27, 66, 28), (-22, 60, 24)],
    [(-35, 30, 26), (-27, 33, 23), (-24, 27, 20)],
]
EDGE = {"east": [(0, 14), (36, 20), (71, 24)], "west": [(0, 14), (36, 18), (71, 28)],     # equal at the seam
        "back": [(-30, 30), (0, 26), (29, 24)]}
BASINS = [(17, 29, 7, 7, 10)]                                          # the pond


def resize():
    """Every module the steps read the board's box from, set to this board."""
    for mod in (D7, D9, D10, D11, D12, D13, D4):
        for name, v in (("X0", X0), ("X1", X1), ("Z0", Z0), ("Z1", Z1)):
            if hasattr(mod, name):
                setattr(mod, name, v)
    D7.ROAD_WIDTH = 3
    D11.MIN_LEN, D11.SLIVER_FLAT, D11.AIM_EDGE, D11.WHITE = 3.0, 5.0, 15.0, 5.0


def main():
    resize()
    D13.ROAD, D13.PLACES, D13.VILLAGE_PATH, D13.FLATS = ROAD, PLACES, [], FLATS
    D13.PAINTED, D13.MIDDLE = PAINTED, MIDDLE
    D13.BAND, D13.CRESTS, D13.EDGE, D13.BASINS = BAND, CRESTS, EDGE, BASINS
    D13.OUTDIR = OUTDIR
    D13.main()


if __name__ == "__main__":
    main()
