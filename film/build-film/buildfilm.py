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
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "film", "goal-walk"))
import goalwalk as walk  # noqa: E402
import mascot  # noqa: E402
import score  # noqa: E402
import skin  # noqa: E402
from written import WIDE as SIDE, Column, Written  # noqa: E402

walk.W, walk.H, walk.FPS = W, H, FPS = 1920, 1080, 24
FOV = 55                                    # degrees across the picture
BENCH, BENCH_TOP = 26, 4                    # half the bench's least side, and the course an object stands on
PALE = ((236, 233, 226), (184, 181, 176), (129, 128, 124))    # the three faces of ground outside the asked volume, as of quartz
MARGIN, FOOT = 30, 26                       # the edge and the foot line of a picture of the record
PAPER, DARK, SOFT = (247, 247, 244), (38, 42, 50), (120, 122, 126)
HOLD, LEAD, REVEAL = 60, 30, 2               # frames a text stays, a chapter waits, and lines a frame adds
CARD = 30                                   # frames the last card takes to come
SOFTLY = 14                                 # frames one part of the film takes to give way to the next
TURN = 150                                  # frames the second half takes to come
GLOW, GLOW_FRAMES = np.array([255, 176, 32], np.float32), 9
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


def camera(target, distance, yaw, pitch, fov=FOV, wide=W):
    y, p = math.radians(yaw), math.radians(pitch)
    look = (-math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p))
    eye = ",".join(f"{t - d * distance:.3f}" for t, d in zip(target, look))
    return urllib.parse.urlencode({"eye": eye, "yaw": f"{yaw:.3f}", "pitch": f"{pitch:.3f}", "fov": fov,
                                   "width": wide, "height": H})


def words(image, title, line="", ink=DARK, soft=SOFT, left=SIDE + 48):
    draw = ImageDraw.Draw(image)
    draw.text((left, 48), title, font=walk.font(58, "Bold"), fill=ink)
    if line:
        draw.text((left + 2, 124), line, font=walk.font(36, "Medium"), fill=soft)
    return draw


class Film:
    """The frames of the film, one part giving way softly to the next, out of black and back into it."""

    def __init__(self, path):
        self.reel, self.last = walk.Reel(path), Image.new("RGB", (W, H))
        self.part()

    @property
    def frames(self):
        return self.reel.frames

    def part(self):
        """The next frame begins a new part."""
        self.shown, self.left = self.last, SOFTLY

    def __call__(self, image):
        shown = image.convert("RGB")
        self.last = shown
        if self.left:
            shown = Image.blend(shown, self.shown, self.left / (SOFTLY + 1))
            self.left -= 1
        self.reel(shown)

    def close(self):
        final = self.last
        for n in range(FPS):
            self.reel(Image.blend(final, Image.new("RGB", (W, H)), (n + 1) / FPS))
        self.reel.close()


def first_card(image, title, lines, share, frame):
    """The map's name with the mascot standing on it, and under it what built the map."""
    shown = card(image, title, [], share)
    layer = shown.copy()
    draw = ImageDraw.Draw(layer)
    for n, text in enumerate(lines):
        first = n == 0
        draw.text((W / 2, H / 2 + 74 + n * 66 + (0 if first else 8)), text, font=walk.font(56 if first else 38, "Bold" if first else "Medium"),
                  fill=(255, 255, 255) if first else (206, 215, 230), anchor="mm")
    top = draw.textbbox((W / 2, H / 2 - 70), title, font=walk.font(150, "Black"), anchor="mm")[1]
    mascot.sit(layer, frame, W / 2, top - 22, 12)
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


def last_card(image, end, player, worn, model, share, frame):
    """The map's name, and under it the player who directed it and the mascot for the model that built it, side by side."""
    shown = card(image, "", [], share, 0.74)
    layer = shown.copy()
    draw = ImageDraw.Draw(layer)
    draw.text((W / 2, 190), end["title"], font=walk.font(130, "Black"), fill=(255, 255, 255), anchor="mm")
    draw.text((W / 2, 300), "   ".join(end["lines"]), font=walk.font(40, "Medium"), fill=(214, 222, 236), anchor="mm")
    small, large, ground = walk.font(34, "Medium"), walk.font(58, "Bold"), 850
    rows = [("Directed by", player)] if player else []
    rows.append(("Built by", model))
    held = [worn.width if worn and did == "Directed by" else mascot.WIDE * 13 if did == "Built by" else 0 for did, _ in rows]
    wide = [picture + 48 + max(draw.textlength(did, font=small), draw.textlength(who, font=large)) for picture, (did, who) in zip(held, rows)]
    x = (W - sum(wide) - 150 * (len(rows) - 1)) / 2
    for picture, (did, who), width in zip(held, rows, wide):
        if did == "Built by":
            mascot.sit(layer, frame, x + picture / 2, ground, 13)
        elif worn:
            layer.paste(worn, (round(x), ground - worn.height), worn)
        draw.text((x + picture + 48, ground - 120), did, font=small, fill=(190, 200, 218), anchor="lm")
        draw.text((x + picture + 48, ground - 60), who, font=large, fill=(255, 255, 255), anchor="lm")
        x += width + 150
    foot, sign, face = end.get("foot", "Claude by Anthropic   ·   Built in PGM Studio"), mark(56), walk.font(32, "Medium")
    x = (W - draw.textlength(foot, font=face) - 76) / 2
    layer.paste(sign, (round(x), 942), sign)
    draw.text((x + 76, 970), foot, font=face, fill=(190, 200, 218), anchor="lm")
    return Image.blend(shown, layer, share)


# ---------------------------------------------------------------- the objects

def in_order(recipe, order):
    """(part, block) of a recipe: `courses` lays it from the ground up, `parts` one part after the other."""
    rows = [(part["name"], block, n) for n, part in enumerate(recipe["parts"]) for block in part["blocks"]]
    if order == "courses":
        return [row[:2] for row in sorted(rows, key=lambda row: (row[1][1], row[2], row[1][2], row[1][0]))]
    return [row[:2] for row in sorted(rows, key=lambda row: (row[2], row[1][1], row[1][2], row[1][0]))]


def bench(recipe, laid, lift=0):
    """The laid blocks on a square of ground that reaches two blocks past the whole object, since one that hangs over the edge is declined."""
    half = max(BENCH, *(abs(block[axis]) + 3 for part in recipe["parts"] for block in part["blocks"] for axis in (0, 2)))
    parts = {}
    for name, block in laid:
        parts.setdefault(name, []).append(block)
    ground = {"id": "bench", "type": "rectangle", "operation": "add", "min_x": -half, "max_x": half,
              "min_z": -half, "max_z": half, "floor": 0, "height": BENCH_TOP}
    sketch = {"layers": [{"id": "bench", "name": "Bench", "base_y": 0, "layout": {"shapes": [ground]}}]}
    if parts:
        made = dict(recipe, parts=[{"name": name, "blocks": blocks} for name, blocks in parts.items()])
        sketch["dressing"] = {"recipes": {"made": made}, "pieces": [
            {"id": "made", "kind": "object", "recipe": "made", "x": 0, "z": 0, "height": {"over": lift}}]}
    return sketch


def object_frames(emit, spec, recipe, work, draft):
    rows = in_order(recipe, spec.get("order", "courses"))
    low, high = ([edge(row[1][axis] for row in rows) for axis in range(3)] for edge in (min, max))
    middle = [(a + b + 1) / 2 for a, b in zip(low, high)]
    lift = max(0, -low[1])                  # what hangs below its own floor stands clear of the bench
    middle[1] += BENCH_TOP + lift
    reach = math.dist(low, [b + 1 for b in high]) / 2
    upright = math.atan(math.tan(math.radians(FOV / 2)) * H / W)
    distance = reach / math.sin(upright) * spec.get("room", 0.95)
    count = round(spec["seconds"] * FPS)
    building = round(count * 0.8)
    beside = round(math.degrees(2 * math.atan(math.tan(math.radians(FOV / 2)) * (W - SIDE) / W)), 3)    # what the column leaves free
    yaw, turn = spec.get("yaw", 110), spec.get("turn", 50)
    folder = os.path.join(work, "object-" + spec["recipe"])
    os.makedirs(folder, exist_ok=True)

    status, said, _ = walk.drive._exchange("POST", "/preview?format=text", json.dumps(bench(recipe, rows, lift)).encode())
    if status >= 300 or b"object:made" not in said.split(b"complaints")[0]:
        raise SystemExit(f"{spec['recipe']} does not stand on its bench: {status} {said.decode()[:500]}")

    def job(n):
        n -= n % draft
        laid = min(len(rows), round(len(rows) * n / building))
        query = camera(middle, distance, yaw + turn * n / count, spec.get("pitch", 20), beside, W - SIDE)

        def draw():
            status, data, _ = walk.drive._exchange("POST", "/preview?" + query, json.dumps(bench(recipe, rows[:laid], lift)).encode())
            if status >= 300:
                raise SystemExit(f"{spec['recipe']} with {laid} blocks: {status} {data[:500]}")
            return data
        return cached(os.path.join(folder, f"{n:04d}.png"), draw), laid

    column, written, shown = Column(H), None, None
    for n, (picture, laid) in enumerate(ahead([lambda n=n: job(n) for n in range(count)])):
        part = rows[laid - 1][0] if laid else rows[0][0]
        name = spec.get("parts", {}).get(part, "") if spec.get("order") == "parts" and laid < len(rows) else ""
        if laid != shown:
            written, shown = column.blocks(spec["recipe"], rows, laid), laid
        page = Image.new("RGB", (W, H))
        page.paste(picture, (SIDE, 0))
        page.paste(written, (0, 0))
        draw = words(page, spec["title"], name or spec.get("line", ""), (255, 255, 255), (232, 238, 248))
        draw.text((W - 64, 60), f"{laid} / {len(rows)}", font=walk.font(44, "Bold"), fill=(255, 255, 255), anchor="ra")
        emit(page)


# ---------------------------------------------------------------- the board

ROW = re.compile(r"^ *(\d+)  (\S+(?: \S+)?) +(lay|solve|change|place|paint|overlay) +(\S.*?)(?:  +|$)")


def steps_of(slug, words=""):
    text = walk.get(f"/map/{slug}/record{words}", raw=True).decode()
    return [(int(row[1]), row[2].strip(), row[4].strip(), row[3]) for row in map(ROW.match, text.splitlines()) if row]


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
    staged = any(step[1] == until for step in steps)
    held = [step for step in steps if (step[1] == until if staged else until in (unit(step[2]), step[2].split(":")[0]))]
    built = [step for step in held if step[3] != "change"]      # a later step can mend a piece that stands
    return max((step[0] for step in (held if staged else built or held)), default=None)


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
    and the pale ground the studio draws of the rest is cut away. A picture is framed by the blocks it holds. Until the
    first of the pieces `beyond` is built, it is framed by the map without them, which brings the map closer."""

    def __init__(self, slug, work, halved=True, beyond=()):
        self.slug, self.folder = slug, os.path.join(work, "board")
        os.makedirs(self.folder, exist_ok=True)
        self.symmetry = walk.get(f"/map/{slug}/sketch").get("symmetry") or {}
        self.box, self.copies = half_of(slug, steps_of(slug), self.symmetry) if halved else (None, 1)
        everything, _ = self.reached("")
        if self.box:
            self.box = self.whole_islands([run for row in everything if row[1] == "ground" and row[2] for run in row[2][2]])
        self.words = "&box=" + ",".join(map(str, self.box)) if self.box else ""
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
        held = [row for row in half if not (self.box and (row[3].startswith(("observer", "outline")) or row[3] in beside and "zoneWater" not in row[3]))]
        far = [row[0] for row in half if unit(row[3]) in beyond]
        self.numbers, self.reach, self.from_far = [row[0] for row in rows], [row[2] for row in rows], min(far, default=0)
        # the ground of the other half, which stands before this one: a pale pixel on it is not quartz
        self.before = [(0, 0, [run for run in row[2][2] if run["Z"] >= self.box[5] or run["MaxX"] >= self.box[3]])
                       for row in everything if row[1] == "ground" and row[2]] if self.box else []
        self.far = self.view([row[2] for row in held])
        self.near = self.view([row[2] for row in held if row[0] not in far]) if far else self.far

    def whole_islands(self, ground):
        """The volume of the half, moved over the middle to the first row without ground, so that no island there is cut.
        It stays where it is when no row is free before the other half's own land, a quarter of the way out."""
        box = list(self.box)
        for axis, low, high in ((3, "MinX", "MaxX"), (5, "Z", "Z")):
            if box[axis] < 9999:
                held = {at for run in ground for at in range(run[low], run[high] + 1)}
                box[axis] = next((at for at in range(box[axis], box[axis] + max(held, default=0) // 4) if at not in held), box[axis])
        return tuple(box)

    def view(self, shown):
        """(cube, edges of each picture, edges of the whole, its share of the picture's size, its outline, the other half's ground): how the blocks of
        `shown` fill the space beside the column."""
        chosen = 1
        for cube in range(1, 9):
            left, right, top, bottom = self.framed(shown, cube)[-1]
            if (right - left) * 0.72 <= W - SIDE - 72 and (bottom - top) * 0.72 <= H - 230:
                chosen = cube
        seen = self.framed(shown, chosen)[-1]
        share = min(1.0, (W - SIDE - 72) / (seen[1] - seen[0]), (H - 230) / (seen[3] - seen[2]))
        masks = [np.asarray(self.outline(part, seen, chosen)) > 0 for part in (shown, self.before)] if self.box else None
        return chosen, self.framed(self.reach, chosen), seen, share, masks

    def reached(self, words):
        """[(number, stage, (least and most x - z, the runs of blocks) or None, piece)] of the steps that lay blocks."""
        steps = walk.get(f"/map/{self.slug}/record?did=laid&format=json{words}")["steps"]
        rows = []
        for (number, stage, piece, _), step in zip(steps_of(self.slug, "?did=laid" + words), steps):
            runs = [run for part in step.get("laid") or [] for run in part["blocks"]]
            rows.append((number, stage, (min(run["MinX"] - run["Z"] for run in runs), max(run["MaxX"] - run["Z"] for run in runs),
                                         runs) if runs else None, piece))
        return rows, len(steps)

    @staticmethod
    def outline(reach, seen, cube):
        """Where the blocks of the half stand on its picture, all steps together."""
        left, _, top, _ = seen
        mask = Image.new("L", (seen[1] - left, seen[3] - top))
        draw, down = ImageDraw.Draw(mask), max(1, cube // 2)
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

    def file(self, step, cube):
        name = f"{step}-{cube}{'-half' if self.box else ''}.png"
        return cached(os.path.join(self.folder, name), lambda: walk.get(
            f"/map/{self.slug}/record?did=stands&to={step}&format=png&scale={cube}{self.words}", raw=True))

    def picture(self, step):
        """The board after a step, in the space beside the column."""
        cube, edges, seen, share, masks = self.near if step < self.from_far else self.far
        drawn = self.file(step, cube)
        left, right, _, bottom = edges[max(0, bisect_right(self.numbers, step) - 1)]
        top = bottom - (drawn.height - 2 * MARGIN - FOOT)
        page = Image.new("RGB", (seen[1] - seen[0], seen[3] - seen[2]), PAPER)
        page.paste(drawn.crop((MARGIN, MARGIN, MARGIN + right - left, MARGIN + bottom - top)), (left - seen[0], top - seen[2]))
        if masks:
            kept, before = masks
            shown = np.asarray(page).copy()
            pale = np.any([(shown == tone).all(2) for tone in PALE], axis=0)
            shown[~kept | before & pale] = PAPER
            page = Image.fromarray(shown)
        page = page.resize((round(page.width * share), round(page.height * share)), Image.LANCZOS)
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
    copies = sum(1 for step in steps if re.search(r"#[1-9]", step[2]))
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
    earlier = board.from_far
    whole = {step[0]: step[2] for step in steps}
    before = np.asarray(Image.new("RGB", (W, H), PAPER), np.float32)
    for (chapter, step, n, of), page in zip(plan, ahead([lambda s=row[1]: board.picture(s) for row in plan])):
        frames = round(chapter["seconds"] * FPS * (n + 1) / of) - round(chapter["seconds"] * FPS * n / of) + (0 if n else LEAD)
        now = np.asarray(page, np.float32)
        if step >= board.from_far > earlier:    # the picture steps back
            before = now
            emit.part()
        earlier = step
        fresh = (np.abs(now - before).sum(2) > 6)[..., None] * float(chapter.get("glow", 0.4))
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
            emit(shown)
        before = now
    if board.box:
        turn_frames(emit, board, page, steps, len(chapters))


# ---------------------------------------------------------------- the flight

def flight(slug, spec, work, draft, last):
    """The pictures of the way between the stated camera points, `[share, distance, yaw, pitch]` each. Under the last card,
    from the frame `last` on, a picture is drawn at half its size, since the dark hides the difference."""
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
        if n >= last:
            query = query.replace(f"width={W}&height={H}", f"width={W // 2}&height={H // 2}")
        return cached(os.path.join(folder, f"{n:04d}.png"), lambda: walk.get(f"/map/{slug}/render/eye?{query}", raw=True)).resize((W, H), Image.BICUBIC)
    return count, [lambda n=n: job(n) for n in range(count)]


# ---------------------------------------------------------------- a film of any map

CHAPTERS = [("shape", "The first shapes", "Every level is drawn as a flat piece"), ("ground", "The ground", "Hills, stairs and smoothed edges"),
            ("game pieces", "The game", "Spawns, goals and walls"), ("paint", "The colours", "Every surface gets its blocks"),
            ("caves", "Underground", "Tunnels and chambers are dug"), ("fluids", "Water and roads", "Laid once the digging is done")]
STANDING = {"house": ("The houses", ""), "chest": ("The chests", ""), "boulder": ("The rocks", ""), "tree": ("The trees", ""),
            "object": ("The things", "All that somebody made or left here"), "flora": ("Grass and flowers", ""),
            "cloud": ("The clouds", ""), "snow": ("The snow", "")}
TRACKS = [{"score": "calm", "at": "title"}]
MOST = 6000                                 # the blocks of the largest recipe the bench shows: every picture sends them all


def recipes_of(video):
    """The recipes of the stored map, and over them those of the Python file the video names."""
    held = (walk.get(f"/map/{video['slug']}/refinement").get("dressing") or {}).get("recipes") or {}
    recipes = {name: recipe for name, recipe in held.items() if recipe.get("kind") == "blocks"}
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
    for n, (number, _, piece, _) in enumerate(standing):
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
        chapters.append(dict(chapter, pictures=len(ends), seconds=round(min(14, max(3, len(ends) * 0.26)), 1),
                             glow=0.25 if until in ("paint", "fluids") else 0.4))
    kinds, recipes = {}, recipes_of({"slug": slug})
    for piece in (walk.get(f"/map/{slug}/refinement").get("dressing") or {}).get("pieces") or []:
        kinds.setdefault(piece.get("recipe"), piece.get("kind"))
    size = {name: sum(len(part["blocks"]) for part in recipe["parts"]) for name, recipe in recipes.items()
            if kinds.get(name) in ("object", "house")}
    objects, houses = [], 0
    for name in sorted(size, key=size.get, reverse=True):
        houses += kinds[name] == "house"
        if 30 <= size[name] <= MOST and len(objects) < 6 and not (kinds[name] == "house" and houses > 2):
            objects.append({"recipe": name, "title": name.replace("-", " ").replace("_", " ").capitalize(),
                            "seconds": round(min(10, max(4, 3 + size[name] / 160)), 1), "yaw": 110, "turn": 55, "pitch": 19})
    wide = math.hypot(board.high[0] - board.low[0], board.high[2] - board.low[2]) / 2
    middle = [(a + b + 1) / 2 for a, b in zip(board.low, board.high)]
    return {"slug": slug, "step": "Step {step} of {total}",
            "title": {"title": title.upper(), "lines": ["Built in PGM Studio", "An AI agent ran the studio: {model}"], "seconds": 6},
            "objects": objects, "board": chapters,
            "flight": {"target": [round(value, 1) for value in middle], "seconds": 22, "fov": 50,
                       "points": [[0, round(2.25 * wide), 125, 30], [0.5, round(1.25 * wide), 225, 27], [1, round(2 * wide), 335, 28]]},
            "end": {"title": title.upper(), "lines": [f"{steps[-1][0]} steps"], "seconds": 9}, "music": TRACKS}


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


def composed(video, track, folder, begin, end, starts):
    """The piece made for this film: a bell where each part and each chapter of the board begins."""
    sys.path.insert(0, os.path.join(ROOT, "film", "prompt-a-map", "audio", "gen"))
    import synth
    frames, bells = 0, [starts["objects"], starts["flight"]]
    for chapter in video["board"]:
        bells.append(starts["board"] + frames / FPS)
        frames += round(chapter["seconds"] * FPS) + LEAD
    path = os.path.join(folder, "calm.wav")
    bells = [second - begin for second in bells if begin <= second < end - 4]
    kept(score.calm(synth, end - begin, bells, track.get("key", 0), track.get("voice", "piano")), path, synth.SR)
    return path


def with_music(video, silent, target, folder, starts, length):
    inputs, chain, names = [], [], []
    for n, track in enumerate(video["music"]):
        begin = starts[track["at"]]
        end = min([length] + [starts[other["at"]] for other in video["music"][n + 1:]]) + 1.0
        path, out = os.path.join(folder, track.get("file", "")), 1.6
        if "score" in track:
            end = min(end, length)
            path = composed(video, track, os.path.dirname(silent), begin, end, starts)
        inputs += ["-stream_loop", str(track.get("loop", 0)), "-i", path]
        chain.append(f"[{n + 1}:a]atrim=0:{end - begin:.2f},afade=t=in:d=0.6,afade=t=out:st={end - begin - out:.2f}:d={out},"
                     f"volume={track.get('volume', 0.9)},adelay={int(begin * 1000)}:all=1[a{n}]")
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
        board = Board(video["slug"], work, video.get("half", True), video.get("beyond", ()))
    else:
        board = Board(asked, work)
        video = video_of(asked, board)
        with open(os.path.join(out, name + ".json"), "w", encoding="utf-8") as handle:
            json.dump(video, handle, indent=2, ensure_ascii=False)
        print(f"   {os.path.join(out, name + '.json')} states this film; change it and name it to cut another")
    recipes = recipes_of(video)
    music = None if "--silent" in sys.argv else stated("--music", None) or tracks(video, os.path.join(out, "music"))

    closing = round(video["end"]["seconds"] * FPS)
    count, flown = flight(video["slug"], video["flight"], work, draft, round(video["flight"]["seconds"] * FPS) - closing + CARD)
    silent, starts = os.path.join(work, "silent.mp4"), {"title": 0.0}
    reel = Film(silent)
    first, player, model = flown[0](), stated("--by", video.get("by")), stated("--model", video.get("model", "Claude"))
    seconds = round(video["title"]["seconds"] * FPS)
    lines = [line.format(model=model) for line in video["title"]["lines"]]
    for n in range(seconds):
        reel(first_card(first, video["title"]["title"], lines, min(1.0, (n + 1) / 24), n))
    starts["objects"] = reel.frames / FPS
    for spec in video["objects"]:
        print("==", spec["recipe"], flush=True)
        reel.part()
        object_frames(reel, spec, recipes[spec["recipe"]], work, draft)
    starts["board"] = reel.frames / FPS
    print("== the board", flush=True)
    reel.part()
    board_frames(reel, video, board)
    starts["flight"] = reel.frames / FPS
    print("== the flight", flush=True)
    worn = skin_of(player, out) if player else None
    worn = worn and skin.figure(worn, 420)
    reel.part()
    for n, picture in enumerate(ahead(flown)):
        left = count - n
        reel(last_card(picture, video["end"], player, worn, model, min(1.0, (closing - left) / CARD), n) if left < closing else picture)
    reel.close()
    length, target = reel.frames / FPS, os.path.join(out, name + ".mp4")
    if music:
        with_music(video, silent, target, music, starts, length)
    else:
        os.replace(silent, target)
    print(f"wrote {target} ({length:.0f} s, {starts})")


if __name__ == "__main__":
    main()
