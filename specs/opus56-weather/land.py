"""The two mountains and the island between them, as the heights that the meshes are laid through."""
import math

LOW = 20                                                                    # where the ground layer starts

COAST = [(-25, 21), (-14, 19), (-4, 20), (7, 19), (18, 20), (29, 22), (37, 28), (45, 38), (46, 52), (43, 64), (45, 74),
         (38, 86), (25, 91), (12, 88), (1, 92), (-13, 89), (-24, 92), (-38, 90), (-50, 84), (-52, 73), (-50, 62),
         (-48, 50), (-45, 38), (-36, 27)]
ISLAND = [(-17, 1), (-15, -5), (-8, -8), (0, -9), (8, -9), (14, -6), (17, -1), (15, 5), (8, 8), (0, 9), (-8, 9), (-14, 6)]

MIRROR = (-31, 47)                                                          # the monument in front of the great dome
DOME = (-31, 67)
DISH = (28, 46)                                                             # the bowl and the monument over it
BOWL, DEEP = 12.5, 6                                                        # how wide and how deep the bowl is
SPAWN = (0, 76)
WEST, KNOLL_AT, EAST = (-16, 35), (8, 43), (14, 28)                          # the three small domes
TERRACE, RIM, HOME, KNOLL, WEST_TOP, EAST_TOP = 50, 50, 50, 48, 46, 45                                  # the top block of each level place


def smooth(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3 - 2 * value)


def bump(x, z, cx, cz, rise, wide, power=1.6):
    """A cinder cone: steep in the middle, easing out at `wide`."""
    d = math.hypot(x - cx, z - cz) / wide
    return rise * max(0.0, 1 - d) ** power if d < 1 else 0.0


def top(x, z):
    """The top block of the southern mountain at x, z, as a fraction."""
    h = 44 + 6 * smooth((z - 20) / 44) + .8 * math.sin(x / 9 + z / 13)
    h += bump(x, z, -46, 83, 17, 24) + bump(x, z, 30, 79, 19, 25) + bump(x, z, -10, 93, 10, 16) + bump(x, z, 47, 50, 5, 14)
    h += bump(x, z, -47, 52, 4, 11) + bump(x, z, 2, 33, 3, 10)
    crater = math.hypot(x - 30, z - 79)
    if crater < 6:                                                          # the cone behind the dish has a mouth
        h -= 5 * (1 - crater / 6)
    for (cx, cz), level, flat, ease in ((DOME, TERRACE, 13, 8), (MIRROR, TERRACE, 9, 8), (DISH, RIM, 15.5, 7),
                                        (SPAWN, HOME, 13, 8), (KNOLL_AT, KNOLL, 7, 6),
                                        (WEST, WEST_TOP, 6.5, 5), (EAST, EAST_TOP, 6.5, 5)):
        near = smooth((flat + ease - math.hypot(x - cx, z - cz)) / ease)
        h += (level - h) * near
    if -39 <= x <= -23 and 46 <= z <= 67:
        h = TERRACE
    return h


def bowl(r):
    """The top block of the dish at `r` from its middle."""
    return RIM - DEEP * (1 - (min(r, BOWL) / BOWL) ** 2)


def mountain():
    points = []
    for x in range(-58, 54, 5):
        for z in range(13, 106, 5):
            if math.hypot(x - DISH[0], z - DISH[1]) > BOWL + 3.2:
                points.append([x, z, round(top(x, z) + 1 - LOW, 2)])
    cx, cz = DISH[0] + .5, DISH[1] + .5
    for r in (0, 4, 7, 10, BOWL, BOWL + 1.8):
        for k in range(1 if not r else 20):
            a = k * math.pi / 10 + r
            points.append([round(cx + r * math.cos(a), 2), round(cz + r * math.sin(a), 2), round((bowl(r) if r <= BOWL else RIM) + 1 - LOW, 2)])
    return points


def island():
    """The old cinder cone, its own half turn."""
    points = [[0, 0, 47 + 1 - LOW]]
    for r, h in ((5, 47), (8, 47), (11, 45.4), (15, 44), (20, 43)):
        for k in range(16):
            a = k * math.pi / 8 + r
            points.append([round(1.25 * r * math.cos(a), 2), round(.8 * r * math.sin(a), 2), h + 1 - LOW])
    return points
