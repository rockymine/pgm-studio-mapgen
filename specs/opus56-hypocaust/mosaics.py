"""The floors of Hypocaust: each open place has one pattern, in a frame, in whole figures, on one height.

`G` is the white ground, `L` the teal line, `D` the dark one, `R` terracotta, `S` cream stone, `T` the team's colour."""
import math

LINE = {0: "###.", 1: "#.#.", 2: "#.##"}                                    # three rows of a running key, four blocks to a turn


def key_band(a, across, length):
    """A running key three blocks wide over `length` = 4n + 3 blocks."""
    return "L" if LINE[across][a % 4] == "#" else "G"


def key_frame(x, z, wide, deep):
    """A key round a field: a dot in each corner, whole turns on each side. None inside it."""
    a, b = min(x, wide - 1 - x), min(z, deep - 1 - z)
    if a < 3 and b < 3:
        return "D" if (a, b) == (1, 1) else "G"
    if b < 3:
        return key_band(x - 3 if z < 3 else wide - 4 - x, b, wide - 6)
    if a < 3:
        return key_band(z - 3 if x >= 3 else deep - 4 - z, a, deep - 6)
    return None


def star(x, z):
    """The round floor under the temple, by the distance from its middle: a compass star in rings."""
    far = math.hypot(x + .5, z + .5)
    if far > 5.7:
        return "G"
    if far > 4.6:
        return "L"
    if far > 3.7:
        return "G"
    u, v = abs(x + .5), abs(z + .5)
    if min(u, v) < 1 or (abs(u - v) < .5 and far < 3):
        return "D" if min(u, v) < 1 else "L"
    return "G"
