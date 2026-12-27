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
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "film", "goal-walk"))
import goalwalk as walk  # noqa: E402
import mascot  # noqa: E402
from written import WIDE as SIDE, Column, Written  # noqa: E402

walk.W, walk.H, walk.FPS = W, H, FPS = 1920, 1080, 24
FOV = 55                                    # degrees across the picture
BENCH, BENCH_TOP = 26, 4                    # half the bench's side, and the course an object stands on
MARGIN, FOOT = 30, 26                       # the edge and the foot line of a picture of the record
PAPER, DARK, SOFT = (247, 247, 244), (38, 42, 50), (120, 122, 126)
HOLD, LEAD, REVEAL = 36, 30, 3               # frames a text stays, a chapter waits, and lines a frame adds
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


def bench(style, laid):
    parts = {}
    for name, block in laid:
        parts.setdefault(name, []).append(block)
    ground = {"id": "bench", "type": "rectangle", "operation": "add", "min_x": -BENCH, "max_x": BENCH,
              "min_z": -BENCH, "max_z": BENCH, "floor": 0, "height": BENCH_TOP}
    sketch = {"layers": [{"id": "bench", "name": "Bench", "base_y": 0, "layout": {"shapes": [ground]}}]}
    if parts:
        made = dict(style, label="object", parts=[{"name": name, "blocks": blocks} for name, blocks in parts.items()])
        sketch["dressing"] = {"styles": {"made": made}, "props": [
            {"id": "made", "kind": "recipe", "style": "made", "x": 0, "z": 0, "height": {"over": 0}}]}
    return sketch


def object_frames(emit, spec, style, work, draft):
    rows = in_order(style, spec.get("order", "courses"))
    low, high = ([edge(row[1][axis] for row in rows) for axis in range(3)] for edge in (min, max))
    middle = [(a + b + 1) / 2 for a, b in zip(low, high)]
    middle[1] += BENCH_TOP
    reach = math.dist(low, [b + 1 for b in high]) / 2
    upright = math.atan(math.tan(math.radians(FOV / 2)) * H / W)
    distance = reach / math.sin(upright) * spec.get("room", 0.95)
    count = round(spec["seconds"] * FPS)
    building = round(count * 0.8)
    yaw, turn = spec.get("yaw", 110), spec.get("turn", 50)
    folder = os.path.join(work, "object-" + spec["recipe"])
    os.makedirs(folder, exist_ok=True)

    def job(n):
        n -= n % draft
        laid = min(len(rows), round(len(rows) * n / building))
        query = camera(middle, distance, yaw + turn * n / count, spec.get("pitch", 20))

        def draw():
            status, data, _ = walk.drive._exchange("POST", "/preview?" + query, json.dumps(bench(style, rows[:laid])).encode())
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


def answers_of(slug):
    """What came of each step: its number, stage and piece, how many blocks, and which."""
    answers, number = {}, None
    asked = [walk.get(f"/map/{slug}/record{words}", raw=True).decode() for words in ("", "?did=painted", "?did=laid")]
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


def cuts(steps, chapter, after):
    """The steps of a chapter to draw: the last of each piece with its copies, thinned to `pictures`."""
    last = last_of(steps, chapter["until"])
    if last is None:
        raise SystemExit(f"no step of the record is of '{chapter['until']}'")
    held = [step for step in steps if after < step[0] <= last]
    ends = [step[0] for n, step in enumerate(held) if n + 1 == len(held) or unit(held[n + 1][2]) != unit(step[2])]
    want = chapter.get("pictures", len(ends))
    if len(ends) > want:
        ends = [ends[round((n + 1) * len(ends) / want) - 1] for n in range(want)]
    elif len(ends) < want:
        ends = sorted({held[round((n + 1) * len(held) / want) - 1][0] for n in range(min(want, len(held)))} | set(ends))
    return ends, last


class Board:
    """The pictures of the record laid on one another. A picture is framed by the blocks it holds, so the ground's
    own steps say where the frame of each lies."""

    def __init__(self, slug, work):
        self.slug, self.folder = slug, os.path.join(work, "board")
        os.makedirs(self.folder, exist_ok=True)
        self.numbers = [row[0] for row in steps_of(slug, "?did=laid")]
        laid = walk.get(f"/map/{slug}/record?did=laid&format=json")["steps"]
        self.cube, reach = 1, []
        self.low, self.high = [9**9] * 3, [-9**9] * 3
        for step in laid:
            runs = [run for part in step.get("laid") or [] for run in part["blocks"]]
            reach.append((min(run["MinX"] - run["Z"] for run in runs), max(run["MaxX"] - run["Z"] for run in runs),
                          runs) if runs else None)
            for run in runs:
                self.low = [min(a, b) for a, b in zip(self.low, (run["MinX"], run["floor"], run["Z"]))]
                self.high = [max(a, b) for a, b in zip(self.high, (run["MaxX"], run["top"], run["Z"]))]
        for cube in range(1, 9):
            left, right, top, bottom = self.framed(reach, cube)[-1]
            if right - left <= W - 128 and bottom - top <= H - 220:
                self.cube = cube
        self.edges = self.framed(reach, self.cube)
        left, right, top, bottom = self.edges[-1]
        self.at = ((W - (right - left)) // 2 - left, H - 96 - bottom)
        self.share = min(1.0, (W - SIDE - 72) / (right - left), (H - 230) / (bottom - top))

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
        query = urllib.parse.urlencode({"did": "stands", "to": step, "format": "png", "scale": self.cube})
        return cached(os.path.join(self.folder, f"{step}-{self.cube}.png"), lambda: walk.get(f"/map/{self.slug}/record?{query}", raw=True))

    def picture(self, step):
        drawn = self.file(step)
        left, right, _, bottom = self.edges[max(0, bisect_right(self.numbers, step) - 1)]
        top = bottom - (drawn.height - 2 * MARGIN - FOOT)
        page = Image.new("RGB", (W, H), PAPER)
        page.paste(drawn.crop((MARGIN, MARGIN, MARGIN + right - left, MARGIN + bottom - top)),
                   (self.at[0] + left, self.at[1] + top))
        half, up = (W - SIDE) / 2 / self.share, (H - 230) / self.share
        beside = Image.new("RGB", (W, H), PAPER)
        beside.paste(page.resize((W - SIDE, H - 230), Image.LANCZOS, (max(0, W / 2 - half), max(0, H - 96 - up),
                     min(W, W / 2 + half), H - 96)) if half <= W / 2 and up <= H - 96 else self.shrunk(page), (SIDE, 134))
        return beside

    def shrunk(self, page):
        """The page in the space beside the column, where it is wider or higher than the page itself."""
        small = page.resize((round(W * self.share), round(H * self.share)), Image.LANCZOS)
        held = Image.new("RGB", (W - SIDE, H - 230), PAPER)
        held.paste(small, ((held.width - small.width) // 2, held.height - round((H - 96) * self.share)))
        return held


def board_frames(emit, video, board):
    steps = steps_of(video["slug"])
    total, plan, after = steps[-1][0], [], 0
    for chapter in video["board"]:
        numbers, after = cuts(steps, chapter, after)
        plan += [(chapter, number, n, len(numbers)) for n, number in enumerate(numbers)]
    print(f"   {len(plan)} pictures of {total} steps", flush=True)
    written = Written(walk.get(f"/map/{video['slug']}/sketch"), walk.get(f"/map/{video['slug']}/intent"))
    answers, column, piece, since, typed, beside = answers_of(video["slug"]), Column(H), None, HOLD, 0, None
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
            chapters = video["board"]
            wide = (W - SIDE - 112 - 8 * (len(chapters) - 1)) / len(chapters)
            for k, other in enumerate(chapters):
                x = SIDE + 48 + k * (wide + 8)
                draw.rectangle([x, H - 40, x + wide, H - 32], fill=(222, 222, 217))
                share = 1 if k < chapters.index(chapter) else (n + (frame + 1) / max(1, frames)) / of if other is chapter else 0
                if share:
                    draw.rectangle([x, H - 40, x + wide * share, H - 32], fill=(222, 140, 20))
            mascot.sit(shown, emit.frames, "hammer", W - 56, H - 62, 7)
            emit(shown)
        before = now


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
TRACKS = [{"file": "lobby_muzak.wav", "at": "title", "loop": 1, "volume": 0.6},
          {"file": "machine.wav", "at": "board", "loop": 3, "volume": 0.5}, {"file": "hero.wav", "at": "flight", "volume": 0.85}]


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
    stages = list(CHAPTERS)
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
        ends, after = cuts(steps, chapter, after)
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
    wanted = [track["file"] for track in video.get("music", [])]
    missing = [file for file in wanted if not os.path.exists(os.path.join(folder, file))]
    if missing:
        sys.path.insert(0, os.path.join(ROOT, "film", "prompt-a-map", "audio", "gen"))
        try:
            import music
            import synth
        except ImportError as absent:
            print(f"   no music: {absent}")
            return None
        os.makedirs(folder, exist_ok=True)
        for file in missing:
            print("   making", file, flush=True)
            sound = np.asarray(getattr(music, file[:-4])()[0])
            with wave.open(os.path.join(folder, file), "wb") as out:
                out.setnchannels(2)
                out.setsampwidth(2)
                out.setframerate(synth.SR)
                out.writeframes((sound * 0.6 / np.abs(sound).max() * 32767).astype("<i2").tobytes())
    return folder if wanted else None


def with_music(video, silent, target, folder, starts, length):
    inputs, chain, names = [], [], []
    for n, track in enumerate(video["music"]):
        begin = starts[track["at"]]
        end = min([length] + [starts[other["at"]] for other in video["music"][n + 1:]]) + 1.0
        inputs += ["-stream_loop", str(track.get("loop", 0)), "-i", os.path.join(folder, track["file"])]
        chain.append(f"[{n + 1}:a]atrim=0:{end - begin:.2f},afade=t=in:d=0.6,afade=t=out:st={end - begin - 1.6:.2f}:d=1.6,"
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
        board = Board(video["slug"], work)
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
