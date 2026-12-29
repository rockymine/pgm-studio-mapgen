"""The ground of Deux Rives as spans a column: the two banks, the Seine, the hill of Montmartre and the two Métro lines.

Only the north bank is stated, z -80 to -1; the half turn makes the south bank. A block b turns to -b-1.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "sculpt"))
from layers import rectangles  # noqa: E402

WEST, EAST, NORTH = -56, 55, -80
STREET, QUAY, WATER, BED, RAIL, HILL = 16, 12, 11, 10, 2, 24     # top courses
VAULT = 8                                                       # the first course over the Métro


def inside(x, z, x0, z0, x1, z1):
    return x0 <= x <= x1 and z0 <= z <= z1


def metro(x, z):
    """The top course under foot in a Métro line, or None. Both lines are alike, mirrored in x."""
    x = min(x, -1 - x)
    if inside(x, z, -46, -23, -31, -21):                        # the stair down from the quay
        return max(RAIL + 1, STREET - (x + 46))
    if inside(x, z, -30, -26, -22, -1):
        return RAIL if x >= -25 else RAIL + 1
    return None


def surface(x, z):
    """The top course under the sky and the theme of a column."""
    if z >= -8:
        return (QUAY, "wall") if x in (WEST, EAST) else (BED, "bed")
    if z >= -13:
        for x0 in (-10, 6, 30):                                 # stairs along the wall from the street to the low quay
            if z == -13 and x0 <= x < x0 + 5:
                return min(STREET, QUAY + 1 + (x - x0)), "quay"
        return QUAY, "quay"
    if inside(x, z, WEST, -78, -35, -57):
        return HILL, "garden"
    if inside(x, z, WEST, -56, -35, -41):                       # the slope below Sacré-Coeur, its stair in the middle
        step = STREET + (-41 - z) // 2 + 1
        return min(HILL, step), "stair" if -49 <= x <= -42 else "garden"
    if inside(x, z, 33, -67, 48, -28):
        return STREET, "court"
    if inside(x, z, -14, -80, 13, -61):
        return STREET, "place"
    if inside(x, z, -10, -50, 9, -28):
        return STREET, "avenue"
    return STREET, "street"


def layers():
    low, high = {}, {}
    for z in range(NORTH, 0):
        for x in range(WEST, EAST + 1):
            top, theme = surface(x, z)
            foot = metro(x, z)
            if foot is None:
                low.setdefault((0, top + 1, theme), set()).add((x, z))
                continue
            low.setdefault((0, foot + 1, "metro"), set()).add((x, z))
            if -33 <= x <= 32:                                  # the stairwell stays open where a player needs the head room
                high.setdefault((VAULT, top + 1 - VAULT, theme), set()).add((x, z))
    out = []
    for name, spans in (("ground", low), ("vault", high)):
        shapes = []
        for (floor, height, theme), cells in sorted(spans.items()):
            for n, (x0, z0, x1, z1) in enumerate(rectangles(cells)):
                shapes.append({"id": f"{name}-{theme}-{floor}-{height}-{n}", "type": "rectangle", "operation": "add", "theme": theme,
                               "min_x": x0, "min_z": z0, "max_x": x1 + 1, "max_z": z1 + 1, "floor": floor, "height": height})
        out.append({"id": name, "name": name.title(), "base_y": 0, "layout": {"shapes": shapes}})
    return out


if __name__ == "__main__":
    for layer in layers():
        print(layer["id"], len(layer["layout"]["shapes"]))
