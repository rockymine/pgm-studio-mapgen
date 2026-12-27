"""The small orange four-legged figure Claude Code shows at its start, with a hammer.

The body is that figure's own block characters, two by two dots each, a dot twice as high as wide.
"""
import math

from PIL import Image, ImageDraw

FIGURE = [" ▐▛███▜▌ ", "▝▜█████▛▘", "  ▘▘ ▝▝  "]
DOTS = {" ": "0000", "█": "1111", "▐": "0101", "▌": "1010", "▛": "1110", "▜": "1101", "▝": "0100", "▘": "1000"}
ORANGE, EYE = (217, 119, 87, 255), (30, 22, 20, 255)
WOOD, IRON, LIGHT, SPARK = (122, 82, 46, 255), (92, 98, 110, 255), (150, 158, 172, 255), (255, 206, 84, 255)
WIDE, TALL, GROUND, LEFT = 36, 30, 29, 3
CYCLE = 12                                  # frames from one blow to the next
BLOW = 7                                    # the frame of a cycle on which the hammer lands


def body(draw, lift, legs, blink, arms):
    """The figure with its feet `lift` dots over the ground; arms: `both` up, or `left` alone, the other holding on."""
    top = GROUND - 9 - lift
    for row, line in enumerate(FIGURE):
        for column, mark in enumerate(line):
            for dot, on in enumerate(DOTS[mark]):
                x, y = LEFT + column * 2 + dot % 2, top + (row * 2 + dot // 2) * 2
                if row == 1 and (x - LEFT < 3 or x - LEFT > 14) and arms == "both":
                    y -= 3
                foot = legs[(column + dot) % 2] - 1 if row == 2 and lift else 0
                if on == "1":
                    draw.rectangle([x, y, x, y + 1 + foot], fill=ORANGE)
    for x in (LEFT + 5, LEFT + 12):
        draw.rectangle([x, top + 2, x, top + 3], fill=ORANGE)
        draw.rectangle([x, top + (3 if blink else 2), x, top + 3], fill=EYE)


def hammer(picture, lift, angle):
    """The hammer in the right hand; 0 stands upright and 90 lies to the right."""
    turn, (x, y) = math.radians(angle), (LEFT + 17, GROUND - 5 - lift)
    along, across = (math.sin(turn), -math.cos(turn)), (math.cos(turn), math.sin(turn))
    draw = ImageDraw.Draw(picture)
    for step in range(0, 18):
        draw.point((round(x + along[0] * step / 2), round(y + along[1] * step / 2)), fill=WOOD)
    for a in range(14, 23):
        for b in range(-6, 7):
            at = (round(x + along[0] * a / 2 + across[0] * b / 2), round(y + along[1] * a / 2 + across[1] * b / 2))
            draw.point(at, fill=LIGHT if b > 4 else IRON)


def picture(frame, does="hammer", dot=6):
    """The mascot on a frame of the film: `hammer`, `cheer` or `stand`."""
    small = Image.new("RGBA", (WIDE, TALL))
    draw = ImageDraw.Draw(small)
    blink = frame % 70 in (0, 1, 2)
    if does == "hammer":
        beat = frame % CYCLE
        angle = -35 + 5 * beat if beat < 3 else -20 + (112 * ((beat - 3) / (BLOW - 3)) ** 2 if beat < BLOW else 0)
        if beat >= BLOW:
            angle = 92 - (beat - BLOW) * 25
        draw.rectangle([LEFT + 23, GROUND - 3, LEFT + 30, GROUND], fill=WOOD)
        draw.line([LEFT + 23, GROUND - 3, LEFT + 30, GROUND - 3], fill=(164, 116, 70, 255))
        body(draw, 1 if 2 <= beat < BLOW - 1 else 0, (1, 1), blink, "left")
        hammer(small, 1 if 2 <= beat < BLOW - 1 else 0, angle)
        if beat in (BLOW, BLOW + 1, BLOW + 2):
            far = beat - BLOW + 1
            for dx, dy in ((-2, -2), (0, -3), (2, -2), (3, -1)):
                draw.point((LEFT + 27 + dx * far, GROUND - 5 + dy * far), fill=SPARK)
    elif does == "cheer":
        beat = frame % 14
        lift = round(7 * math.sin(math.pi * beat / 10)) if beat < 10 else 0
        body(draw, lift, (1, 2) if beat % 4 < 2 else (2, 1), False, "both")
    else:
        body(draw, 0, (1, 1), blink, "left")
    return small.resize((WIDE * dot, TALL * dot), Image.NEAREST)


def sit(page, frame, does, right, ground, dot=6):
    """Puts the mascot on a page with its feet on `ground` and its right end at `right`."""
    shown = picture(frame, does, dot)
    page.paste(shown, (round(right) - shown.width, round(ground) - (GROUND + 1) * dot), shown)
