"""A player's whole figure, drawn from the skin file Mojang serves."""
import math

import numpy as np
from PIL import Image

TURN, TILT, FINE = 28, 12, 3                # degrees to the side and from above, and how much finer it is drawn first
# a part: its corner at the figure's right, top and front, its width, height and depth, its place in the skin and that of
# the layer over it, and how far that layer stands off
FAR_ARM, NEAR_ARM = ((0, 8, 2), 4, (40, 16), (40, 32), 0.25), ((12, 8, 2), 4, (32, 48), (48, 48), 0.25)
REST = [((4, 20, 2), 4, 12, 4, (0, 16), (0, 32), 0.25), ((8, 20, 2), 4, 12, 4, (16, 48), (0, 48), 0.25),
        ((4, 8, 2), 8, 12, 4, (16, 16), (16, 32), 0.25)]
HEAD = ((4, 0, 0), 8, 8, 8, (0, 0), (32, 0), 0.5)


def whole(skin):
    """A skin in today's form: one of 64 by 32 has no left arm or leg of its own and lends the right ones."""
    if skin.height >= 64:
        return skin
    grown = Image.new("RGBA", (64, 64))
    grown.paste(skin, (0, 0))
    grown.paste(skin.crop((0, 16, 16, 32)), (16, 48))
    grown.paste(skin.crop((40, 16, 56, 32)), (32, 48))
    return grown


def arm(part, slim):
    """An arm, which is three pixels wide on a slim figure."""
    (x, y, z), wide, *rest = part
    return ((x + 1 if slim and x == 0 else x, y, z), 3 if slim else wide, 12, 4, *rest)


def figure(skin, high):
    """The player standing, seen from the front and a little from the left and above, `high` pixels tall."""
    skin = whole(skin.convert("RGBA"))
    slim = skin.getpixel((54, 20))[3] == 0
    turn, tilt = math.radians(TURN), math.radians(TILT)
    across = np.array([math.cos(turn), math.sin(turn) * math.sin(tilt)])
    back = np.array([math.sin(turn), -math.cos(turn) * math.sin(tilt)])
    down = np.array([0, math.cos(tilt)])
    size = high * FINE / (33.5 * down[1] + 10 * across[1] - 9 * back[1])
    wide, tall = math.ceil(size * (17 * across[0] + 9 * back[0])), high * FINE
    zero = np.array([0.5 * across[0] * size, size * (0.75 - 8.5 * back[1])])
    picture = Image.new("RGBA", (wide, tall))

    def face(at, span, right, below, origin, light):
        """One face: its tile in the skin, and the way its width and its height take in the picture."""
        tile = skin.crop((*at, at[0] + span[0], at[1] + span[1]))
        *colours, clear = tile.split()
        tile = Image.merge("RGBA", [band.point(lambda v: round(v * light)) for band in colours] + [clear])
        way = np.linalg.inv(np.array([[right[0] / span[0], below[0] / span[1]], [right[1] / span[0], below[1] / span[1]]]))
        shift = -way @ origin
        picture.alpha_composite(tile.transform(picture.size, Image.AFFINE, (*way[0], shift[0], *way[1], shift[1]), Image.NEAREST))

    for (x, y, z), w, h, d, inner, outer, off in [arm(FAR_ARM, slim), *REST, arm(NEAR_ARM, slim), HEAD]:
        for (u, v), more in ((inner, 0), (outer, off)):
            start = zero + size * ((x - more) * across + (y - more) * down + (z - more) * back)
            a, b, c = ((n + 2 * more) * size * way for n, way in ((w, across), (h, down), (d, back)))
            face((u + d, v), (w, d), a, -c, start + c, 1.0)
            face((u + d + w, v + d), (d, h), c, b, start + a, 0.68)
            face((u + d, v + d), (w, h), a, b, start, 0.92)
    return picture.resize((round(wide / FINE), high), Image.LANCZOS)
