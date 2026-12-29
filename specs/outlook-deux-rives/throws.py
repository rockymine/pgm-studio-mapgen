"""Finds the throw of every pad against the blocks the spec lays, and writes `pads.json`."""
import json
import os

import made
import pads
from ground import BED, EAST, NORTH, WEST, surface

HERE = os.path.dirname(os.path.abspath(__file__))


def world():
    """Every block a player can touch: the ground's top two courses and all that stands, with its half turn."""
    solid = set()
    for x in range(WEST, EAST + 1):
        for z in range(NORTH, 0):
            top = surface(x, z)[0]
            solid |= {(x, y, z) for y in range(max(BED, top - 5), top + 1)}
    for model in (made.arc(), made.sacre_coeur(), made.moulin(), made.louvre(), made.pyramid(), made.boat(), made.bridge(-4, 3), made.bridge(-44, -37, True),
                  made.bridge(36, 43, True), *(m for m, _ in made.city().values()), made.street()):
        solid |= set(model)
    solid |= {(-x - 1, y, -z - 1) for x, y, z in solid}
    return solid | set(made.tower())


if __name__ == "__main__":
    solid = world()
    found = pads.solve(solid)
    for name, ((good, off), throw) in found.items():
        print(f"{name:12} {throw} lands {good} of 10, off by {-off / 10:.1f}")
    json.dump({name: throw for name, (_, throw) in found.items()}, open(os.path.join(HERE, "pads.json"), "w"), indent=1)
    for push in (0, .02):
        print("lift", max(p[1] for p in pads.flight((0, 17, 0), pads.LIFT, solid - {(x, y, z) for x in (-1, 0) for z in (-1, 0) for y in (16,)}, push)[0]))
