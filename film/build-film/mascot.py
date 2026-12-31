"""The small orange four-legged figure Claude Code shows at its start, standing still and blinking now and then.

The body is that figure's own block characters, two by two dots each, a dot twice as high as wide.
"""
from PIL import Image, ImageDraw

FIGURE = [" ▐▛███▜▌ ", "▝▜█████▛▘", "  ▘▘ ▝▝  "]
DOTS = {" ": "0000", "█": "1111", "▐": "0101", "▌": "1010", "▛": "1110", "▜": "1101", "▝": "0100", "▘": "1000"}
ORANGE, EYE = (217, 119, 87, 255), (30, 22, 20, 255)
WIDE, TALL = 18, 10                         # its dots; the feet fill the upper half of the last row
BLINK = 96                                  # frames from one blink to the next


def picture(frame, dot=6):
    """The mascot on a frame of the film."""
    small = Image.new("RGBA", (WIDE, TALL))
    draw = ImageDraw.Draw(small)
    for row, line in enumerate(FIGURE):
        for column, mark in enumerate(line):
            for n, on in enumerate(DOTS[mark]):
                x, y = column * 2 + n % 2, (row * 2 + n // 2) * 2
                if on == "1":
                    draw.rectangle([x, y, x, y + 1], fill=ORANGE)
    for x in (5, 12):
        draw.rectangle([x, 2, x, 3], fill=ORANGE)
        draw.rectangle([x, 3 if frame % BLINK in (40, 41, 42) else 2, x, 3], fill=EYE)
    return small.resize((WIDE * dot, TALL * dot), Image.NEAREST)


def sit(page, frame, middle, ground, dot=6):
    """Puts the mascot on a page with its feet on `ground` and its middle at `middle`."""
    shown = picture(frame, dot)
    page.paste(shown, (round(middle - shown.width / 2), round(ground) - shown.height), shown)
