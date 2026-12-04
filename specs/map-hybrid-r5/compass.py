"""Draws a compass on each picture the hybrid build writes.

    python3 compass.py < list      one picture a line: <png path> TAB <facing>

A facing is `iso:<corner>` for an isometric view from that corner, `top` for a plan with north up, and
`section:AlongZ` or `section:AlongX` for a cut whose horizontal runs along that axis.
"""

import sys

from PIL import Image, ImageDraw, ImageFont

# Screen direction of each compass point, x right and y down, for an isometric camera at each corner: the face
# on the camera's left is the corner's first side, the face on its right the second.
LEFT, RIGHT, BACK_RIGHT, BACK_LEFT = (-1.0, 0.5), (1.0, 0.5), (1.0, -0.5), (-1.0, -0.5)
ISO = {
    "south-east": {"S": LEFT, "E": RIGHT, "N": BACK_RIGHT, "W": BACK_LEFT},
    "north-east": {"E": LEFT, "N": RIGHT, "W": BACK_RIGHT, "S": BACK_LEFT},
    "north-west": {"N": LEFT, "W": RIGHT, "S": BACK_RIGHT, "E": BACK_LEFT},
    "south-west": {"W": LEFT, "S": RIGHT, "E": BACK_RIGHT, "N": BACK_LEFT},
}
TOP = {"N": (0.0, -1.0), "E": (1.0, 0.0), "S": (0.0, 1.0), "W": (-1.0, 0.0)}
SECTION = {"AlongZ": {"N": (-1.0, 0.0), "S": (1.0, 0.0)}, "AlongX": {"W": (-1.0, 0.0), "E": (1.0, 0.0)}}


def points(facing: str) -> dict:
    kind, _, which = facing.partition(":")
    if kind == "iso":
        return ISO[which]
    if kind == "section":
        return SECTION[which]
    return TOP


def draw(path: str, facing: str) -> None:
    image = Image.open(path).convert("RGB")
    pen = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    reach = 22
    ring = reach + 16
    centre = (image.width - ring - 8, ring + 8)
    pen.ellipse([centre[0] - ring, centre[1] - ring, centre[0] + ring, centre[1] + ring],
                fill=(255, 255, 255), outline=(110, 110, 118))
    for letter, (dx, dy) in points(facing).items():
        length = (dx * dx + dy * dy) ** 0.5
        tip = (centre[0] + dx / length * reach, centre[1] + dy / length * reach)
        colour = (200, 30, 30) if letter == "N" else (60, 60, 70)
        pen.line([centre, tip], fill=colour, width=3 if letter == "N" else 1)
        label = (centre[0] + dx / length * (reach + 8) - 3, centre[1] + dy / length * (reach + 8) - 6)
        pen.text(label, letter, fill=colour, font=font)
    image.save(path)


for line in sys.stdin:
    if line.strip():
        picture, facing = line.rstrip("\n").split("\t")
        draw(picture, facing)
