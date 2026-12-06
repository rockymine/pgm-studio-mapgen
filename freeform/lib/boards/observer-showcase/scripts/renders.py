"""The showcase's renders: every specimen from the south-east, drawn by the studio's own renderer where the 1.8.9
client jar is in MINECRAFT_JAR, framed with its title, what it is built of, what its two signs say and a compass.
The renderer draws a sign's board and not its text, so the text is the legend's.

    python3 renders.py <build-dir> <board-dir>
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

import gen
from pgmvox.read import render

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# specimen -> (file, half of its box, what it is, what its signs say)
SHOTS = {
    "core sample": ("10-core-sample.png", 9, "Map Snow R8: a drill core of the snowfield, eleven across, beds dipping east",
                    "[DTM] Map Snow R8 · made by the dtm-plot study — on a spruce board at the core's north rim"),
    "lookout": ("11-lookout.png", 9, "Map Bowl CTW: a masonry tower seven across on a crag, the observer on its roof",
                "[CTW] Map Bowl CTW · made by Opus 5.5 — on the inside of the crown, north side"),
    "name terrace": ("12-name-terrace.png", 19, "Riad: a red sandstone terrace with the map's name inlaid in its floor",
                     "[KOTF] Riad · made by Claude (freeform generator) — on the parapet at the north end"),
    "arch": ("13-arch.png", 16, "Map Hybrid R5: a natural arch between two buttresses, the observer at its crown",
             "[CTW/DTM] Map Hybrid R5 · made by the dtm-plot study — on a stone post at the crown's north edge"),
    "thin island": ("14-thin-island.png", 8, "Brittlebush III: the board's grammar as thin as its edge, ten by ten round the middle",
                    "[CTW] Brittlebush III · made by rockymine, Claude (pgmvox) — on a dark-oak holder toward each of the four teams"),
    "tree deck": ("15-tree-deck.png", 10, "Overgrowth: a deck of jungle planks round a jungle tree's trunk, under its crown",
                  "[TDM] Overgrowth · made by Claude (freeform generator, on pgmvox) — on the trunk, south face"),
}


def frame(path, title, built, says, stands):
    """The picture under a title, with two legend lines and a compass for a view from the south-east."""
    shot = Image.open(path).convert("RGB")
    title_font, text_font, mark_font = ImageFont.truetype(BOLD, 28), ImageFont.truetype(FONT, 20), ImageFont.truetype(BOLD, 20)
    lines = [f"built: {built}", f"signs: {says}", f"the observer {stands}"]
    width = int(max(shot.width, 40 + max(text_font.getlength(line) for line in lines), 40 + title_font.getlength(title)))
    head, foot = 64, 20 + 30 * len(lines)
    page = Image.new("RGB", (width, head + shot.height + foot), (248, 247, 243))
    page.paste(shot, ((width - shot.width) // 2, head))
    draw = ImageDraw.Draw(page)
    draw.text((20, 16), title, font=title_font, fill=(20, 20, 20))
    for k, line in enumerate(lines):
        draw.text((20, head + shot.height + 10 + 30 * k), line, font=text_font, fill=(30, 30, 30))
    cx, cy, reach = width - 70, head + 60, 38        # the eye looks north-west: north is up and to the right
    for word, (dx, dy) in {"N": (0.6, -0.8), "S": (-0.6, 0.8), "E": (0.8, 0.6), "W": (-0.8, -0.6)}.items():
        draw.line((cx, cy, cx + dx * reach, cy + dy * reach), fill=(200, 40, 40) if word == "N" else (120, 120, 130),
                  width=5 if word == "N" else 2)
        draw.text((cx + dx * (reach + 16), cy + dy * (reach + 16)), word, font=mark_font, fill=(30, 30, 30), anchor="mm")
    page.save(path, optimize=True)


def main(build, board):
    out = os.path.join(board, "renders")
    os.makedirs(out, exist_ok=True)
    stands = {}
    for line in open(os.path.join(build, "stands.txt")):
        name, rest = line[:14].strip(), line[14:].strip()
        stands[name] = rest
    shots = []
    for k, (name, _make) in enumerate(gen.SPECIMENS):
        file, half, _built, _says = SHOTS[name]
        cx = k * gen.STEP
        shots.append(dict(out=os.path.join(out, file), box=(cx - half, 8, -half, cx + half, 70, half),
                          yaw=150, pitch=26, w=1000, h=760, breathing=0.85))
    render.textured(build, shots)
    for name, (file, _half, built, says) in SHOTS.items():
        frame(os.path.join(out, file), f"Observer spawn: {name}", built, says, stands[name])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
