#!/usr/bin/env python3
"""A film of how a map was built: its objects block by block on a bench, the board step by step, and a flight round it.

    python film/build-film/buildfilm.py <slug or video file> [--by PLAYER] [--model NAME] [--out DIR] [--draft N] [--silent]

Every picture comes from the studio: an object from `POST /preview` with the blocks laid so far, the board from
`GET /map/{slug}/record?did=stands&to=<step>`, the flight from `GET /map/{slug}/render/eye`. README.md beside this
script says how a video file is written; a slug alone makes one from the map. `--draft N` draws every Nth picture of a camera and holds it.
"""
import base64
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import threading
import urllib.parse
import urllib.request
import wave
from bisect import bisect_right
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "film", "goal-walk"))
import goalwalk as walk  # noqa: E402
import mascot  # noqa: E402
import score  # noqa: E402
from written import WIDE as SIDE, Column, Written  # noqa: E402

walk.W, walk.H, walk.FPS = W, H, FPS = 1920, 1080, 24
FOV = 55                                    # degrees across the picture
BENCH, BENCH_TOP = 26, 4                    # half the bench's least side, and the course an object stands on
MARGIN, FOOT = 30, 26                       # the edge and the foot line of a picture of the record
PAPER, DARK, SOFT = (247, 247, 244), (38, 42, 50), (120, 122, 126)
HOLD, LEAD, REVEAL = 36, 30, 3               # frames a text stays, a chapter waits, and lines a frame adds
TURN = 150                                  # frames the second half takes to come
GLOW, GLOW_FRAMES = np.array([255, 176, 32], np.float32), 5
WORKERS = 3


drawing = defaultdict(threading.Lock)       # one a path, so that a picture asked twice is drawn once


def cached(path, draw):
    with drawing[path]:
        if not os.path.exists(path):
            data = draw()
            with open(path + ".part", "wb") as handle:
                handle.write(data)
            os.replace(path + ".part", path)
    return Image.open(path).convert("RGB")


def ahead(jobs):
    """The pictures of the jobs in order, a few drawn at a time."""
    with ThreadPoolExecutor(WORKERS) as pool:
        waiting = []
        for job in jobs:
            waiting.append(pool.submit(job))
            if len(waiting) > 4 * WORKERS:
                yield waiting.pop(0).result()
        for left in waiting:
            yield left.result()


def eased(share):
    return share * share * (3 - 2 * share)


def camera(target, distance, yaw, pitch, fov=FOV):
    y, p = math.radians(yaw), math.radians(pitch)
    look = (-math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p))
    eye = ",".join(f"{t - d * distance:.3f}" for t, d in zip(target, look))
    return urllib.parse.urlencode({"eye": eye, "yaw": f"{yaw:.3f}", "pitch": f"{pitch:.3f}", "fov": fov,
                                   "width": W, "height": H})


def words(image, title, line="", ink=DARK, soft=SOFT, left=SIDE + 48):
    draw = ImageDraw.Draw(image)
    draw.text((left, 48), title, font=walk.font(58, "Bold"), fill=ink)
    if line:
        draw.text((left + 2, 124), line, font=walk.font(36, "Medium"), fill=soft)
    return draw


def claude(size):
    return Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "claude.png")).resize((size, size), Image.LANCZOS)


def on_title(layer, title, middle, frame, does):
    """The mascot standing on the last letters of a title."""
    draw, face = ImageDraw.Draw(layer), walk.font(150, "Black")
    left, top, right, _ = draw.textbbox((W / 2, middle), title, font=face, anchor="mm")
    mascot.sit(layer, frame, does, min(W - 40, right + (10 if does == "hammer" else 60)), top, 5)


def first_card(image, title, lines, share, frame):
    shown = card(image, title, lines, share)
    layer = shown.copy()
    logo = claude(190)
    layer.paste(logo, ((W - 190) // 2, 170), logo)
    on_title(layer, title, H / 2 - 70, frame, "hammer")
    return Image.blend(shown, layer, share)


def card(image, title, lines, share, dark=0.58):
    """The words of a title over a darkened picture; share is how far they have come in."""
    shade = Image.blend(image, Image.new("RGB", image.size, (12, 16, 26)), dark * share)
    layer = shade.copy()
    draw = ImageDraw.Draw(layer)
    draw.text((W / 2, H / 2 - 70), title, font=walk.font(150, "Black"), fill=(255, 255, 255), anchor="mm")
    for n, text in enumerate(lines):
        draw.text((W / 2, H / 2 + 60 + n * 56), text, font=walk.font(40, "Medium"), fill=(214, 222, 236), anchor="mm")
    return Image.blend(shade, layer, share)


# ---------------------------------------------------------------- the credits

# Anthropic's mark on a field of 24 by 24, the last ring its hole.
MARK = [[(17.304, 3.541), (13.632, 3.541), (20.328, 20.459), (24, 20.459)],
        [(6.696, 3.541), (0, 20.459), (3.744, 20.459), (5.114, 16.906), (12.119, 16.906), (13.488, 20.459), (17.232, 20.459),
         (10.536, 3.541)], [(6.325, 13.764), (8.616, 7.819), (10.908, 13.764)]]


def mark(size):
    mask = Image.new("L", (size * 4, size * 4), 0)
    draw = ImageDraw.Draw(mask)
    for n, ring in enumerate(MARK):
        draw.polygon([(x * size / 6, y * size / 6) for x, y in ring], fill=0 if n == 2 else 255)
    picture = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    picture.putalpha(mask.resize((size, size), Image.LANCZOS))
    return picture


def skin_of(player, folder):
    """The skin a player wears, from Mojang, or None where it cannot be read."""
    path = os.path.join(folder, f"skin-{player}.png")
    if not os.path.exists(path):
        read = lambda url: urllib.request.urlopen(url, timeout=20).read()
        try:
            found = json.loads(read("https://api.mojang.com/users/profiles/minecraft/" + urllib.parse.quote(player)))
            profile = json.loads(read("https://sessionserver.mojang.com/session/minecraft/profile/" + found["id"]))
            worn = json.loads(base64.b64decode(profile["properties"][0]["value"]))["textures"]["SKIN"]["url"]
            data = read(worn.replace("http:", "https:"))
        except (OSError, ValueError, KeyError) as missing:
            print(f"   no skin of {player}: {missing}")
            return None
        with open(path, "wb") as handle:
            handle.write(data)
    return Image.open(path).convert("RGBA")


def head_of(skin, size):
    """A player's head as a cube seen from its front right, with the hat round it."""
    side = size * 0.43
    x, y, z = np.array([0.866 * side, -0.5 * side]), np.array([0, side]), np.array([0.866 * side, 0.5 * side])
    picture, corner = Image.new("RGBA", (size, size)), np.array([size / 2 - 0.866 * side, size / 2 - side / 2])

    def face(at, across, down, origin, light):
        tile = skin.crop((at[0], at[1], at[0] + 8, at[1] + 8))
        shade = Image.merge("RGBA", [band.point(lambda v: int(v * light)) for band in tile.split()[:3]] + [tile.split()[3]])
        turn = np.linalg.inv(np.array([[across[0], down[0]], [across[1], down[1]]]) / 8)
        shift = -turn @ origin
        picture.alpha_composite(shade.transform((size, size), Image.AFFINE, (*turn[0], shift[0], *turn[1], shift[1]), Image.NEAREST))

    for column, grown in ((0, 1.0), (32, 1.125)):
        a, b, c = x * grown, y * grown, z * grown
        start = corner + (x + y + z - a - b - c) / 2
        if column:
            face((column + 24, 8), -a, b, start + a, 0.45)
        face((column + 8, 0), a, c, start, 1.0)
        face((column + 8, 8), c, b, start, 0.86)
        face((column + 16, 8), a, b, start + c, 0.66)
    return picture


def credits(video, folder, player, model):
    """The rows of the last card: a picture, what was done, and who did it."""
    rows = []
    if player:
        skin = skin_of(player, folder)
        rows.append((head_of(skin, 210) if skin else None, "Directed by", player))
    rows.append((claude(170), "Built by", model))
    return rows


def last_card(image, end, rows, share, frame=0):
    shown = card(image, "", [], share, 0.74)
    layer = shown.copy()
    draw = ImageDraw.Draw(layer)
    draw.text((W / 2, 300), end["title"], font=walk.font(150, "Black"), fill=(255, 255, 255), anchor="mm")
    draw.text((W / 2, 420), "   ".join(end["lines"]), font=walk.font(40, "Medium"), fill=(214, 222, 236), anchor="mm")
    small, large = walk.font(34, "Medium"), walk.font(58, "Bold")
    wide = [200 + max(draw.textlength(did, font=small), draw.textlength(who, font=large)) for _, did, who in rows]
    x = (W - sum(wide) - 140 * (len(rows) - 1)) / 2
    for (picture, did, who), width in zip(rows, wide):
        if picture:
            layer.paste(picture, (round(x + 85 - picture.width / 2), 680 - picture.height // 2), picture)
        draw.text((x + 200, 640), did, font=small, fill=(190, 200, 218), anchor="lm")
        draw.text((x + 200, 700), who, font=large, fill=(255, 255, 255), anchor="lm")
        x += width + 140
    foot, sign, face = end.get("foot", "Claude by Anthropic   ·   Made in pgm-studio"), mark(56), walk.font(32, "Medium")
    x = (W - draw.textlength(foot, font=face) - 76) / 2
    layer.paste(sign, (round(x), 902), sign)
    draw.text((x + 76, 930), foot, font=face, fill=(190, 200, 218), anchor="lm")
    on_title(layer, end["title"], 300, frame, "cheer")
    return Image.blend(shown, layer, share)


# ---------------------------------------------------------------- the objects

def in_order(style, order):
    """(part, block) of a recipe: `courses` lays it from the ground up, `parts` one part after the other."""
    rows = [(part["name"], block, n) for n, part in enumerate(style["parts"]) for block in part["blocks"]]
    if order == "courses":
        return [row[:2] for row in sorted(rows, key=lambda row: (row[1][1], row[2], row[1][2], row[1][0]))]
    return [row[:2] for row in sorted(rows, key=lambda row: (row[2], row[1][1], row[1][2], row[1][0]))]


def bench(style, laid, lift=0):
    """The laid blocks on a square of ground that reaches two blocks past the whole object, since one that hangs over the edge is declined."""
    half = max(BENCH, *(abs(block[axis]) + 3 for part in style["parts"] for block in part["blocks"] for axis in (0, 2)))
    parts = {}
    for name, block in laid:
        parts.setdefault(name, []).append(block)
    ground = {"id": "bench", "type": "rectangle", "operation": "add", "min_x": -half, "max_x": half,
              "min_z": -half, "max_z": half, "floor": 0, "height": BENCH_TOP}
    sketch = {"layers": [{"id": "bench", "name": "Bench", "base_y": 0, "layout": {"shapes": [ground]}}]}
    if parts:
        made = dict(style, label="object", parts=[{"name": name, "blocks": blocks} for name, blocks in parts.items()])
        sketch["dressing"] = {"styles": {"made": made}, "props": [
            {"id": "made", "kind": "recipe", "style": "made", "x": 0, "z": 0, "height": {"over": lift}}]}
    return sketch


def object_frames(emit, spec, style, work, draft):
    rows = in_order(style, spec.get("order", "courses"))
    low, high = ([edge(row[1][axis] for row in rows) for axis in range(3)] for edge in (min, max))
    middle = [(a + b + 1) / 2 for a, b in zip(low, high)]
    lift = max(0, -low[1])                  # what hangs below its own floor stands clear of the bench
    middle[1] += BENCH_TOP + lift
    reach = math.dist(low, [b + 1 for b in high]) / 2
    upright = math.atan(math.tan(math.radians(FOV / 2)) * H / W)
    distance = reach / math.sin(upright) * spec.get("room", 0.95)
    count = round(spec["seconds"] * FPS)
    building = round(count * 0.8)
    yaw, turn = spec.get("yaw", 110), spec.get("turn", 50)
    folder = os.path.join(work, "object-" + spec["recipe"])
    os.makedirs(folder, exist_ok=True)

    status, said, _ = walk.drive._exchange("POST", "/preview?format=text", json.dumps(bench(style, rows, lift)).encode())
    if status >= 300 or b"object:made" not in said.split(b"complaints")[0]:
        raise SystemExit(f"{spec['recipe']} does not stand on its bench: {status} {said.decode()[:500]}")

    def job(n):
        n -= n % draft
        laid = min(len(rows), round(len(rows) * n / building))
        query = camera(middle, distance, yaw + turn * n / count, spec.get("pitch", 20))

        def draw():
            status, data, _ = walk.drive._exchange("POST", "/preview?" + query, json.dumps(bench(style, rows[:laid], lift)).encode())
            if status >= 300:
                raise SystemExit(f"{spec['recipe']} with {laid} blocks: {status} {data[:500]}")
            return data
        return cached(os.path.join(folder, f"{n:04d}.png"), draw), laid

    column, beside, shown = Column(H), None, None
    for n, (picture, laid) in enumerate(ahead([lambda n=n: job(n) for n in range(count)])):
        part = rows[laid - 1][0] if laid else rows[0][0]
        name = spec.get("parts", {}).get(part, "") if spec.get("order") == "parts" and laid < len(rows) else ""
        if laid != shown:
            beside, shown = column.blocks(spec["recipe"], rows, laid), laid
        picture = Image.fromarray(np.roll(np.asarray(picture), SIDE // 2, axis=1))
        picture.paste(beside, (0, 0))
        draw = words(picture, spec["title"], name or spec.get("line", ""), (255, 255, 255), (232, 238, 248))
        draw.text((W - 64, 60), f"{laid} / {len(rows)}", font=walk.font(44, "Bold"), fill=(255, 255, 255), anchor="ra")
        mascot.sit(picture, n, "hammer" if laid < len(rows) else "cheer", W - 56, H - 48, 7)
        emit(picture)


# ---------------------------------------------------------------- the board

ROW = re.compile(r"^ *(\d+)  (\S+(?: \S+)?) +(lay|solve|change|place|paint|overlay) +(\S.*?)(?:  +|$)")


def steps_of(slug, words=""):
    text = walk.get(f"/map/{slug}/record{words}", raw=True).decode()
    return [(int(row[1]), row[2].strip(), row[4].strip()) for row in map(ROW.match, text.splitlines()) if row]


def answers_of(slug, box=""):
    """What came of each step: its number, stage and piece, how many blocks, and which."""
    answers, number = {}, None
    asked = [walk.get(f"/map/{slug}/record{words}{box}", raw=True).decode() for words in ("?format=text", "?did=painted", "?did=laid")]
    for text in "\n".join(asked).splitlines():
        row = ROW.match(text)
        if row:
            number = int(row[1])
            counts = re.findall(r"\d+", text[row.end():])[:3]
            done = ", ".join(f"{many} {word}" for many, word in zip(counts, ("laid", "painted", "removed")) if many != "0")
            answers[number] = [f"step {number}: {row[4].strip()}", *([done] if done else [])]
        elif number and text.strip():
            if "===" not in text:
                answers[number].append(text.strip())
            number = None
    return answers


def unit(piece):
    """A piece without its copy. The blocks a layered thing brings with it are one material each, and count as one."""
    return re.sub(r"^(paint:material:.*)-\d+$", r"\1", re.sub(r"#\d+.*| (fill|surface|wall)$", "", piece))


def last_of(steps, until):
    """The last step of a stage, a kind or a piece, or None; a number is itself."""
    if isinstance(until, int):
        return until
    staged = any(stage == until for _, stage, _ in steps)
    return max((number for number, stage, piece in steps
                if (stage == until if staged else until in (unit(piece), piece.split(":")[0]))), default=None)


def cuts(steps, chapter, after, among=None):
    """The steps of a chapter to draw: the last of each piece with its copies, thinned to `pictures`."""
    last = last_of(steps, chapter["until"])
    if last is None:
        raise SystemExit(f"no step of the record is of '{chapter['until']}'")
    held = [step for step in among or steps if after < step[0] <= last]
    if not held:
        raise SystemExit(f"the chapter until '{chapter['until']}' shows no step")
    ends = [step[0] for n, step in enumerate(held) if n + 1 == len(held) or unit(held[n + 1][2]) != unit(step[2])]
    want = chapter.get("pictures", len(ends))
    if len(ends) > want:
        ends = [ends[round((n + 1) * len(ends) / want) - 1] for n in range(want)]
    elif len(ends) < want:
        ends = sorted({held[round((n + 1) * len(held) / want) - 1][0] for n in range(min(want, len(held)))} | set(ends))
    return ends, last


def half_of(slug, steps, symmetry):
    """The volume that holds the first of the copies a symmetric map is built in, and how many there are; None for one."""
    copies = 4 if symmetry.get("mode") == "rot_90" else 2 if symmetry.get("mode") in ("rot_180", "mirror_x", "mirror_z") else 1
    if copies == 1:
        return None, 1
    spread = [0, 0]
    places = {}
    for text in walk.get(f"/map/{slug}/record?did=laid", raw=True).decode().splitlines():
        row = ROW.match(text)
        spans = re.findall(r"(-?\d+)\.\.(-?\d+)", text[row.end():]) if row else []
        if len(spans) == 3:
            places[row[4].strip()] = [(int(a) + int(b)) / 2 for a, b in spans[1:]]
    for piece, at in places.items():
        other = places.get(piece.replace("#0", "#1")) if "#0" in piece else None
        if other:
            spread = [far + abs(a - b) for far, a, b in zip(spread, at, other)]
    middle = [int(symmetry.get("centerX") or 0), int(symmetry.get("centerZ") or 0)]
    cut = [copies == 4 or spread[0] > spread[1], copies == 4 or spread[0] <= spread[1]]
    x, z = (at if there else 9999 for at, there in zip(middle, cut))
    return (-9999, 0, -9999, x, 256, z), copies


class Board:
    """The pictures of the record laid on one another. A symmetric map shows the half that lies farther from the camera,
    and the pale ground the studio draws of the rest is cut away. A picture is framed by the blocks it holds."""

    def __init__(self, slug, work, halved=True):
        self.slug, self.folder = slug, os.path.join(work, "board")
        os.makedirs(self.folder, exist_ok=True)
        self.symmetry = walk.get(f"/map/{slug}/sketch").get("symmetry") or {}
        self.box, self.copies = half_of(slug, steps_of(slug), self.symmetry) if halved else (None, 1)
        self.words = "&box=" + ",".join(map(str, self.box)) if self.box else ""
        everything, _ = self.reached("")
        whole = [run for _, _, step, _ in everything if step for run in step[2]]
        self.low = [min(run[key] for run in whole) for key in ("MinX", "floor", "Z")]
        self.high = [max(run[key] for run in whole) for key in ("MaxX", "top", "Z")]
        half = self.reached(self.words)[0] if self.box else everything
        rows = sorted(half + [row for row in everything if self.box and row[1] in ("ground", "fluids")], key=lambda row: row[0])
        ground = {(x, run["Z"]) for row in everything if row[1] == "ground" and row[2] for run in row[2][2] for x in range(run["MinX"], run["MaxX"] + 1)}
        copied = {row[3].split("#")[0] for row in everything if "#1" in row[3]}
        beside = {row[3]: row[2][2] for row in everything if row[2] and row[1] != "ground" and row[3].split("#")[0] not in copied
                  and not any((x, run["Z"]) in ground for run in row[2][2] for x in range(run["MinX"], run["MaxX"] + 1))}
        self.aside = [run for piece, runs in beside.items() if not piece.startswith(("outline", "zoneWater")) for run in runs]    # what floats beside the land, once
        shown = [row[2] for row in half if not (self.box and (row[3].startswith(("observer", "outline")) or row[3] in beside and "zoneWater" not in row[3]))]
        self.numbers, reach, self.cube = [row[0] for row in rows], [row[2] for row in rows], 1
        for cube in range(1, 9):
            left, right, top, bottom = self.framed(shown, cube)[-1]
            if (right - left) * 0.72 <= W - SIDE - 72 and (bottom - top) * 0.72 <= H - 230:
                self.cube = cube
        self.edges = self.framed(reach, self.cube)
        self.seen = self.framed(shown, self.cube)[-1]
        self.share = min(1.0, (W - SIDE - 72) / (self.seen[1] - self.seen[0]), (H - 230) / (self.seen[3] - self.seen[2]))
        self.kept = self.outline(shown) if self.box else None

    def reached(self, words):
        """[(number, stage, (least and most x - z, the runs of blocks) or None, piece)] of the steps that lay blocks."""
        steps = walk.get(f"/map/{self.slug}/record?did=laid&format=json{words}")["steps"]
        rows = []
        for (number, stage, piece), step in zip(steps_of(self.slug, "?did=laid" + words), steps):
            runs = [run for part in step.get("laid") or [] for run in part["blocks"]]
            rows.append((number, stage, (min(run["MinX"] - run["Z"] for run in runs), max(run["MaxX"] - run["Z"] for run in runs),
                                         runs) if runs else None, piece))
        return rows, len(steps)

    def outline(self, reach):
        """Where the blocks of the half stand on its picture, all steps together."""
        left, _, top, _ = self.seen
        mask = Image.new("L", (self.seen[1] - left, self.seen[3] - top))
        draw, cube, down = ImageDraw.Draw(mask), self.cube, max(1, self.cube // 2)
        for step in reach:
            for run in step[2] if step else []:
                a, b, z, low, high = run["MinX"], run["MaxX"] + 1, run["Z"], run["floor"] * cube, (run["top"] + 1) * cube
                across = lambda x, z: (x - z) * cube - left
                along = lambda x, z, y: (x + z) * down - y - top
                draw.polygon([(across(a, z + 1), along(a, z + 1, low)), (across(a, z + 1), along(a, z + 1, high)),
                              (across(a, z), along(a, z, high)), (across(b, z), along(b, z, high)),
                              (across(b, z), along(b, z, low)), (across(b, z + 1), along(b, z + 1, low))], fill=255)
        return mask.filter(ImageFilter.MaxFilter(3))

    @staticmethod
    def framed(reach, cube):
        """The edges of the picture after each step that lays blocks, as the studio frames one at this scale."""
        down, edges = max(1, cube // 2), []
        left, right, top, bottom = 9**9, -9**9, 9**9, -9**9
        for step in reach:
            if step:
                least, most, runs = step
                left, right = min(left, (least - 1) * cube), max(right, (most + 1) * cube)
                top = min(top, min((run["MinX"] + run["Z"]) * down - run["top"] * cube for run in runs) - cube)
                bottom = max(bottom, max((run["MaxX"] + run["Z"]) * down - run["floor"] * cube for run in runs) + 2 * down)
            edges.append((left, right, top, bottom))
        return edges

    def file(self, step):
        name = f"{step}-{self.cube}{'-half' if self.box else ''}.png"
        return cached(os.path.join(self.folder, name), lambda: walk.get(
            f"/map/{self.slug}/record?did=stands&to={step}&format=png&scale={self.cube}{self.words}", raw=True))

    def picture(self, step):
        """The board after a step, in the space beside the column."""
        drawn = self.file(step)
        left, right, _, bottom = self.edges[max(0, bisect_right(self.numbers, step) - 1)]
        top = bottom - (drawn.height - 2 * MARGIN - FOOT)
        page = Image.new("RGB", (self.seen[1] - self.seen[0], self.seen[3] - self.seen[2]), PAPER)
        page.paste(drawn.crop((MARGIN, MARGIN, MARGIN + right - left, MARGIN + bottom - top)), (left - self.seen[0], top - self.seen[2]))
        if self.kept:
            page = Image.composite(page, Image.new("RGB", page.size, PAPER), self.kept)
        page = page.resize((round(page.width * self.share), round(page.height * self.share)), Image.LANCZOS)
        beside = Image.new("RGB", (W, H), PAPER)
        beside.paste(page, (SIDE + (W - SIDE - page.width) // 2, H - 96 - page.height))
        return beside

    def above(self):
        """The finished map from straight above, its centre in the middle and its longer side across; and its half on it."""
        wide, high = W - SIDE, H
        middle = [float(self.symmetry.get("centerX") or 0), float(self.symmetry.get("centerZ") or 0)]
        reach = [max(self.high[axis] - at, at - self.low[axis]) + 4 for axis, at in ((0, middle[0]), (2, middle[1]))]
        across, yaw = (reach, 180) if reach[0] >= reach[1] else (reach[::-1], 270)
        fov = 30                                    # the narrowest the studio draws, so that walls stay upright
        far = round(self.high[1] + max(across[0], across[1] * wide / (H - 280)) / math.tan(math.radians(fov / 2)))
        query = urllib.parse.urlencode({"eye": f"{middle[0]},{far},{middle[1]}", "yaw": yaw, "pitch": 90, "fov": fov,
                                        "width": wide, "height": high})
        whole = cached(os.path.join(self.folder, "above.png"), lambda: walk.get(f"/map/{self.slug}/render/eye?{query}", raw=True))
        sky = np.abs(np.asarray(whole, np.int16) - np.asarray(whole.getpixel((1, 1)), np.int16)).sum(2) < 6
        y, x = np.mgrid[0:high, 0:wide]
        block = math.tan(math.radians(fov / 2)) * (far - self.high[1]) / (wide / 2)
        x, z = (x - wide / 2, y - high / 2) if yaw == 180 else (high / 2 - y, x - wide / 2)
        x, z = x * block, z * block
        first = (x < 0 if self.box[3] < 9999 else True) & (z < 0 if self.box[5] < 9999 else True)
        for run in self.aside:
            near = (far - self.high[1]) / (far - run["top"])
            first &= ~((x > (run["MinX"] - middle[0]) * near - 3) & (x < (run["MaxX"] - middle[0]) * near + 4)
                       & (abs(z - (run["Z"] - middle[1]) * near) < 4))
        cut = whole.convert("RGBA")
        cut.putalpha(Image.fromarray(np.where(sky, 0, 255).astype(np.uint8)))
        half = cut.copy()
        half.putalpha(Image.fromarray(np.where(sky | ~first, 0, 255).astype(np.uint8)))
        return cut, half, self.box[3] < 9999 if yaw == 180 else self.box[5] < 9999


def turned(half, copy, share, mirrored, level):
    """A copy of the half on its way: it lifts off, turns or folds over the middle, and lands."""
    lift, t = math.sin(math.pi * share), eased(share)
    wide, high = half.size
    if mirrored:
        flat = math.cos(math.pi * t) or 1e-3
        flat = math.copysign(max(abs(flat), 0.02), flat)
        a, e = (1 / flat, 1 / (1 + 0.1 * lift)) if level else (1 / (1 + 0.1 * lift), 1 / flat)
        moved = half.transform(half.size, Image.AFFINE, (a, 0, wide / 2 * (1 - a), 0, e, high / 2 * (1 - e)), Image.BILINEAR)
    else:
        angle, grown = -math.radians(copy * t), 1 / (1 + 0.12 * lift)
        c, d = math.cos(angle) * grown, math.sin(angle) * grown
        moved = half.transform(half.size, Image.AFFINE, (c, d, wide / 2 - c * wide / 2 - d * high / 2,
                                                         -d, c, high / 2 + d * wide / 2 - c * high / 2), Image.BILINEAR)
    shadow = Image.new("RGBA", half.size, (30, 34, 44, 0))
    shadow.putalpha(moved.getchannel("A").point(lambda v: round(v * 0.35 * lift)).filter(ImageFilter.GaussianBlur(9)))
    return moved, shadow, round(26 * lift)


def bars(draw, count, index, share):
    """The line at the foot: one bar a chapter, filled as far as the film has come."""
    wide = (W - SIDE - 112 - 8 * (count - 1)) / count
    for k in range(count):
        x = SIDE + 48 + k * (wide + 8)
        draw.rectangle([x, H - 40, x + wide, H - 32], fill=(222, 222, 217))
        filled = 1 if k < index else share if k == index else 0
        if filled:
            draw.rectangle([x, H - 40, x + wide * filled, H - 32], fill=(222, 140, 20))


def turn_frames(emit, board, last, steps, chapters):
    """The half becomes the map: seen from above, each copy lifts off it, turns and lands."""
    cut, half, level = board.above()
    mode, column = board.symmetry["mode"], Column(H)
    mirrored = mode.startswith("mirror")
    copies = sum(1 for _, _, piece in steps if re.search(r"#[1-9]", piece))
    answer = [f"{'the mirrored' if mirrored else 'the turned'} copies: {copies} of {len(steps)} steps",
              "Each one is built right after the piece it copies."]
    ground = Image.new("RGBA", cut.size, (*PAPER, 255))
    alone = Image.alpha_composite(ground, half)
    moves = board.copies - 1
    for n in range(TURN):
        if n < 16:
            page = Image.new("RGB", (W, H), PAPER)
            page.paste(alone.convert("RGB"), (SIDE, 0))
            page = Image.blend(last, page, (n + 1) / 16)
        else:
            share = min(1.0, max(0.0, (n - 34) / (TURN - 34 - 40)))
            view = alone
            for move in range(moves):
                own = min(1.0, max(0.0, share * moves - move))
                if own:
                    moved, shadow, drop = turned(half, 360 / board.copies * (move + 1), own, mirrored, level)
                    under = Image.new("RGBA", cut.size)
                    under.paste(shadow, (drop, drop))
                    view = Image.alpha_composite(Image.alpha_composite(view, under), moved)
            if share == 1:
                view = Image.blend(view, Image.alpha_composite(ground, cut), min(1.0, (n - (TURN - 40)) / 10))
            page = Image.new("RGB", (W, H), PAPER)
            page.paste(view.convert("RGB"), (SIDE, 0))
        draw = words(page, "The other half" if board.copies == 2 else "The other three", "Nobody writes it. The studio "
                     + ("mirrors it." if mirrored else "turns it."))
        page.paste(column.entries([("symmetry", board.symmetry)], answer, n), (0, 0))
        bars(draw, chapters + 1, chapters, (n + 1) / TURN)
        mascot.sit(page, emit.frames, "hammer" if n < TURN - 40 else "cheer", W - 56, H - 62, 7)
        emit(page)


def board_frames(emit, video, board):
    steps = steps_of(video["slug"])
    total, plan, after, chapters = steps[-1][0], [], 0, video["board"]
    shown_steps = steps_of(video["slug"], board.words.replace("&", "?"))
    for chapter in chapters:
        numbers, after = cuts(steps, chapter, after, shown_steps)
        plan += [(chapter, number, n, len(numbers)) for n, number in enumerate(numbers)]
    print(f"   {len(plan)} pictures of {total} steps", flush=True)
    written = Written(walk.get(f"/map/{video['slug']}/sketch"), walk.get(f"/map/{video['slug']}/intent"))
    answers, column, piece, since, typed, beside = answers_of(video["slug"], board.words), Column(H), None, HOLD, 0, None
    whole = {step[0]: step[2] for step in steps}
    before = np.asarray(Image.new("RGB", (W, H), PAPER), np.float32)
    for (chapter, step, n, of), page in zip(plan, ahead([lambda s=row[1]: board.picture(s) for row in plan])):
        frames = round(chapter["seconds"] * FPS * (n + 1) / of) - round(chapter["seconds"] * FPS * n / of) + (0 if n else LEAD)
        now = np.asarray(page, np.float32)
        fresh = (np.abs(now - before).sum(2) > 6)[..., None] * float(chapter.get("glow", 0.75))
        for frame in range(frames):
            left = max(0.0, 1 - frame / GLOW_FRAMES)
            if since >= HOLD or not n and not frame:
                fresh_entry = written.of(whole[step])
                if piece is None or fresh_entry != piece[1]:
                    since, typed = 0, 0
                piece = (step, fresh_entry)
            since += 1
            if typed < 80:
                typed += REVEAL
                beside = column.entries(piece[1], answers[piece[0]], typed)
            shown = Image.fromarray((now + (GLOW - now) * fresh * left).astype(np.uint8)) if left else page.copy()
            draw = words(shown, chapter["title"], chapter.get("line", ""))
            draw.text((W - 64, 60), video["step"].format(step=step, total=total), font=walk.font(34, "Bold"), fill=DARK, anchor="ra")
            shown.paste(beside, (0, 0))
            bars(draw, len(chapters) + bool(board.box), chapters.index(chapter), (n + (frame + 1) / max(1, frames)) / of)
            mascot.sit(shown, emit.frames, "hammer", W - 56, H - 62, 7)
            emit(shown)
        before = now
    if board.box:
        turn_frames(emit, board, page, steps, len(chapters))


# ---------------------------------------------------------------- the flight

def flight(slug, spec, work, draft):
    """The pictures of the way between the stated camera points, `[share, distance, yaw, pitch]` each."""
    folder, count, points = os.path.join(work, "flight"), round(spec["seconds"] * FPS), spec["points"]
    os.makedirs(folder, exist_ok=True)

    def job(n):
        n -= n % draft
        share = n / count
        k = max(i for i, point in enumerate(points[:-1]) if point[0] <= share)
        a, b = points[k], points[k + 1]
        t = (share - a[0]) / (b[0] - a[0])
        distance, yaw, pitch = (a[i] + (b[i] - a[i]) * (t if i == 2 else eased(t)) for i in (1, 2, 3))
        query = camera(spec["target"], distance, yaw, pitch, spec.get("fov", 50))
        return cached(os.path.join(folder, f"{n:04d}.png"), lambda: walk.get(f"/map/{slug}/render/eye?{query}", raw=True))
    return count, [lambda n=n: job(n) for n in range(count)]


# ---------------------------------------------------------------- a film of any map

CHAPTERS = [("shape", "The first shapes", "Every level is drawn as a flat piece"), ("ground", "The ground", "Hills, stairs and smoothed edges"),
            ("game pieces", "The game", "Spawns, goals and walls"), ("paint", "The colours", "Every surface gets its blocks"),
            ("caves", "Underground", "Tunnels and chambers are dug"), ("fluids", "Water and roads", "Laid once the digging is done")]
STANDING = {"house": ("The houses", ""), "chest": ("The chests", ""), "boulder": ("The rocks", ""), "tree": ("The trees", ""),
            "object": ("The things", "All that somebody made or left here"), "flora": ("Grass and flowers", ""),
            "cloud": ("The clouds", ""), "snow": ("The snow", "")}
TRACKS = [{"file": "lobby_muzak.wav", "at": "title", "loop": -1, "volume": 0.6},
          {"score": "workshop", "at": "board", "volume": 0.6}, {"file": "hero.wav", "at": "flight", "volume": 0.85}]


def recipes_of(video):
    """The recipes of the stored map, and over them those of the Python file the video names."""
    held = (walk.get(f"/map/{video['slug']}/refinement").get("dressing") or {}).get("styles") or {}
    recipes = {name: style for name, style in held.items() if style.get("kind") == "recipe"}
    if "recipes" in video:
        source = importlib.util.spec_from_file_location("recipes", os.path.join(ROOT, video["recipes"]))
        module = importlib.util.module_from_spec(source)
        source.loader.exec_module(module)
        recipes.update(module.ALL)
    return recipes


def video_of(slug, board):
    """The video file of a map nobody wrote one for."""
    title, steps, chapters, after = walk.get(f"/map/{slug}")["name"], steps_of(slug), [], 0
    stages, among = list(CHAPTERS), steps_of(slug, board.words.replace("&", "?"))
    standing, seen = [step for step in steps if step[1] == "populate"], []
    for n, (number, _, piece) in enumerate(standing):
        kind, following = piece.split(":")[0], standing[n + 1][2].split(":")[0] if n + 1 < len(standing) else ""
        if kind in seen or kind not in STANDING:
            break
        if following != kind:
            seen.append(kind)
            stages.append((number, *STANDING[kind]))
    stages.append(("populate", "The rest", "Higher ground, and the last details"))
    for until, words_, line in stages:
        last = last_of(steps, until)
        if last is None or last <= after:
            continue
        chapter = {"until": until, "title": words_, "line": line, "pictures": 64 if until == "shape" else 44}
        if not any(after < step[0] <= last for step in among):
            continue
        ends, after = cuts(steps, chapter, after, among)
        chapters.append(dict(chapter, pictures=len(ends), seconds=round(min(11, max(2, len(ends) * 0.18)), 1),
                             glow=0.3 if until in ("paint", "fluids") else 0.75))
    recipes, used = recipes_of({"slug": slug}), Counter(
        prop.get("style") for prop in (walk.get(f"/map/{slug}/refinement").get("dressing") or {}).get("props") or [])
    size = {name: sum(len(part["blocks"]) for part in style["parts"]) for name, style in recipes.items()
            if used[name] and style.get("label") != "tree"}
    objects, houses = [], 0
    for name in sorted(size, key=size.get, reverse=True):
        houses += recipes[name].get("label") == "house"
        if size[name] >= 30 and len(objects) < 6 and not (recipes[name].get("label") == "house" and houses > 2):
            objects.append({"recipe": name, "title": name.replace("-", " ").replace("_", " ").capitalize(),
                            "seconds": round(min(10, max(4, 3 + size[name] / 160)), 1), "yaw": 110, "turn": 55, "pitch": 19})
    wide = math.hypot(board.high[0] - board.low[0], board.high[2] - board.low[2]) / 2
    middle = [(a + b + 1) / 2 for a, b in zip(board.low, board.high)]
    return {"slug": slug, "step": "Step {step} of {total}",
            "title": {"title": title.upper(), "lines": ["How a map is made", "Block by block, step by step"], "seconds": 4},
            "objects": objects, "board": chapters,
            "flight": {"target": [round(value, 1) for value in middle], "seconds": 22, "fov": 50,
                       "points": [[0, round(2.25 * wide), 125, 30], [0.5, round(1.25 * wide), 225, 27], [1, round(2 * wide), 335, 28]]},
            "end": {"title": title.upper(), "lines": [f"{steps[-1][0]} steps"], "seconds": 7}, "music": TRACKS}


# ---------------------------------------------------------------- the sound

def tracks(video, folder):
    """The folder with the tracks of the video, made by the first film's generator where they are missing."""
    if not video.get("music"):
        return None
    sys.path.insert(0, os.path.join(ROOT, "film", "prompt-a-map", "audio", "gen"))
    wanted = [track["file"] for track in video["music"] if "file" in track]
    missing = [file for file in wanted if not os.path.exists(os.path.join(folder, file))]
    if missing:
        try:
            import music
            import synth
        except ImportError as absent:
            print(f"   no music: {absent}")
            return None
        os.makedirs(folder, exist_ok=True)
        for file in missing:
            print("   making", file, flush=True)
            kept(np.asarray(getattr(music, file[:-4])()[0]), os.path.join(folder, file), synth.SR)
    return folder


def kept(sound, path, rate):
    with wave.open(path, "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes((sound * 0.6 / np.abs(sound).max() * 32767).astype("<i2").tobytes())


def composed(video, folder, begin, end):
    """The piece made for the board: its beats on the blows of the mascot, its crashes on the chapters."""
    sys.path.insert(0, os.path.join(ROOT, "film", "prompt-a-map", "audio", "gen"))
    import synth
    frames, chapters = 0, []
    for chapter in video["board"]:
        chapters.append(frames / FPS)
        frames += round(chapter["seconds"] * FPS) + LEAD
    if frames / FPS < end - begin - 1:
        chapters.append(frames / FPS)
    blow = (mascot.BLOW - round(begin * FPS)) % mascot.CYCLE / FPS
    path = os.path.join(folder, "workshop.wav")
    kept(score.workshop(synth, end - begin, blow, chapters), path, synth.SR)
    return path


def with_music(video, silent, target, folder, starts, length):
    inputs, chain, names = [], [], []
    for n, track in enumerate(video["music"]):
        begin = starts[track["at"]]
        end = min([length] + [starts[other["at"]] for other in video["music"][n + 1:]]) + 1.0
        path, out = os.path.join(folder, track.get("file", "")), 1.6
        if "score" in track:
            path, end, out = composed(video, os.path.dirname(silent), begin, end - 1.0), end - 1.0 + score.TAIL, 0.1
        inputs += ["-stream_loop", str(track.get("loop", 0)), "-i", path]
        chain.append(f"[{n + 1}:a]atrim=0:{end - begin:.2f},afade=t=in:d=0.6,afade=t=out:st={end - begin - out:.2f}:d={out},"
                     f"volume={track.get('volume', 0.7)},adelay={int(begin * 1000)}:all=1[a{n}]")
        names.append(f"[a{n}]")
    chain.append(f"{''.join(names)}amix=inputs={len(names)}:normalize=0,apad,atrim=0:{length:.2f}[a]")
    subprocess.run([walk.ffmpeg(), "-y", "-loglevel", "error", "-i", silent, *inputs, "-filter_complex", ";".join(chain),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", target], check=True)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    stated = lambda word, other: sys.argv[sys.argv.index(word) + 1] if word in sys.argv else other
    asked, out, draft = sys.argv[1], stated("--out", os.path.join(ROOT, "out", "build-film")), int(stated("--draft", 1))
    name = os.path.splitext(os.path.basename(asked))[0]
    work = os.path.join(out, name + (".work" if draft == 1 else f".draft{draft}"))
    os.makedirs(work, exist_ok=True)
    if asked.endswith(".json"):
        with open(asked, encoding="utf-8") as handle:
            video = json.load(handle)
        board = Board(video["slug"], work, video.get("half", True))
    else:
        board = Board(asked, work)
        video = video_of(asked, board)
        with open(os.path.join(out, name + ".json"), "w", encoding="utf-8") as handle:
            json.dump(video, handle, indent=2, ensure_ascii=False)
        print(f"   {os.path.join(out, name + '.json')} states this film; change it and name it to cut another")
    recipes = recipes_of(video)
    music = None if "--silent" in sys.argv else stated("--music", None) or tracks(video, os.path.join(out, "music"))

    count, flown = flight(video["slug"], video["flight"], work, draft)
    silent, starts = os.path.join(work, "silent.mp4"), {"title": 0.0}
    reel = walk.Reel(silent)
    first = flown[0]()
    seconds = round(video["title"]["seconds"] * FPS)
    for n in range(seconds):
        reel(first_card(first, video["title"]["title"], video["title"]["lines"], min(1.0, (n + 1) / 14), n))
    starts["objects"] = reel.frames / FPS
    for spec in video["objects"]:
        print("==", spec["recipe"], flush=True)
        object_frames(reel, spec, recipes[spec["recipe"]], work, draft)
    starts["board"] = reel.frames / FPS
    print("== the board", flush=True)
    board_frames(reel, video, board)
    starts["flight"] = reel.frames / FPS
    print("== the flight", flush=True)
    closing = round(video["end"]["seconds"] * FPS)
    rows = credits(video, out, stated("--by", video.get("by")), stated("--model", "Claude"))
    for n, picture in enumerate(ahead(flown)):
        left = count - n
        reel(last_card(picture, video["end"], rows, min(1.0, (closing - left) / 20), n) if left < closing else picture)
    reel.close()
    length, target = reel.frames / FPS, os.path.join(out, name + ".mp4")
    if music:
        with_music(video, silent, target, music, starts, length)
    else:
        os.replace(silent, target)
    print(f"wrote {target} ({length:.0f} s, {starts})")


if __name__ == "__main__":
    main()
