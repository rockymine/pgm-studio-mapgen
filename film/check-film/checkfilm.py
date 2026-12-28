"""A film of the checks of a studio, drawn over the map Cadenza: what a mask finds, and four mistakes with their complaints.

    python film/check-film/checkfilm.py [--by PLAYER] [--model NAME] [--out DIR] [--draft N] [--at SECOND,SECOND]

It stores the map and its variants in the studio, draws the film in three processes and joins them. `--at` saves single pictures instead.
`cadenza.py` states the map and its mistakes. The blocks of a mask, of a piece and of a
complaint come from the studio. This script draws them: clear faces, full edges, fainter where something stands before them."""
import json
import math
import os
import subprocess
import sys
import textwrap
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import maximum_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "build-film")]
import buildfilm as film  # noqa: E402
import mascot  # noqa: E402
from cadenza import source  # noqa: E402
from written import code_font  # noqa: E402

API = os.environ.get("PGM_STUDIO_API", "http://localhost:7895/api")
W, H, FPS, C, SMALL = 1920, 1080, 24, 24, 8
PARTS = 3                                                                                    # processes that draw, each about 2 GB
PAPER = (244, 244, 240)
RED, ORANGE, YELLOW, BLUE, GREEN, VIOLET = (226, 32, 48), (255, 122, 20), (247, 200, 24), (38, 120, 238), (24, 172, 84), (150, 60, 212)
MONO = code_font(25)


def ask(path, body=None):
    request = urllib.request.Request(API + path, None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"}, method="PUT" if body else "GET")
    return urllib.request.urlopen(request, timeout=110).read()


def store(slug, *faults, **more):
    ask(f"/map/{slug}/source", source(faults, **more))


def complaint(slug, name):
    """What the studio says of the copy in front, and the words without its lists."""
    rows = json.loads(ask(f"/map/{slug}/preflight"))["findings"]
    return next((row for row in rows if row["name"] == name and any("#1" in piece for piece in row.get("subjects", []))), next(row for row in rows if row["name"] == name))


@lru_cache(None)
def blocks(slug, asked):
    out = set()
    for step in json.loads(ask(f"/map/{slug}/record?did=stands&format=json&" + asked))["steps"]:
        for part in step.get("laid") or []:
            for row in part["blocks"]:
                out |= {(x, y, row["Z"]) for x in range(row["MinX"], row["MaxX"] + 1) for y in range(row["floor"], row["top"] + 1)}
    return frozenset(out)


def picked(slug, *masks, piece=None):
    return blocks(slug, urllib.parse.urlencode({"masks": json.dumps(masks)} if masks else {"piece": piece}))


PAVING = {"kind": "blocks", "blocks": ["smooth sandstone", "sandstone", "birch planks"]}


def off_spawn(cells):
    """The cells on the high ground, without the floor of a drum, which is paved like a road."""
    return {(x, y, z) for x, y, z in cells if y > 17 and math.hypot(x + 9, z - 49) > 9 and math.hypot(x - 8, z + 50) > 9 and abs(x) < 16}


def paved(slug):
    """The blocks of the paths. The record names no path, so they are asked for by their paving."""
    return off_spawn(picked(slug, PAVING, {"kind": "depth", "to": 1}))


# ---------------------------------------------------------------- the picture of a world

LEFT, TOP = -66, -76                                                                        # the canvas, in cubes: x - z, and half of x + z less y
WIDE, TALL = 146, 140
SIDES = (((0, 1, 0), lambda x, y, z: ((x, y + 1, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)), ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)), 1),
         ((0, 0, 1), lambda x, y, z: ((x, y + 1, z + 1), (x + 1, y + 1, z + 1), (x + 1, y, z + 1), (x, y, z + 1)), ((0, 1, 0), (1, 0, 0), (0, -1, 0), (-1, 0, 0)), .8),
         ((1, 0, 0), lambda x, y, z: ((x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x + 1, y, z + 1), (x + 1, y, z)), ((0, 1, 0), (0, 0, 1), (0, -1, 0), (0, 0, -1)), .64))


def on(x, y, z, cube=C):
    return (x - z - LEFT) * cube, ((x + z) / 2 - y - TOP) * cube


def faces(world):
    return [(at, side) for at in sorted(world, key=sum) for side in range(3) if tuple(a + b for a, b in zip(at, SIDES[side][0])) not in world]


class World:
    """A stored map as a large picture with a depth at every point."""

    def __init__(self, slug):
        self.slug, self.blocks = slug, blocks(slug, "")
        seen = faces(self.blocks)
        shown = Image.open(BytesIO(ask(f"/map/{slug}/render/isometric?scale={SMALL}"))).convert("RGB")
        left, top = min(x - z for x, _, z in self.blocks) - 1, min((x + z) / 2 - y for x, y, z in self.blocks) - 1
        index = Image.new("I", shown.size, -1)
        draw = ImageDraw.Draw(index)
        for n, (at, side) in enumerate(seen):
            draw.polygon([(30 + (x - z - left) * SMALL, 30 + ((x + z) / 2 - y - top) * SMALL) for x, y, z in SIDES[side][1](*at)], fill=n)
        ids, pixels = np.asarray(index).ravel(), np.asarray(shown).reshape(-1, 3).astype(float)
        kept = ids >= 0
        count = np.bincount(ids[kept], minlength=len(seen))
        self.colours = np.stack([np.bincount(ids[kept], pixels[kept, band], len(seen)) for band in range(3)], 1) / np.maximum(count, 1)[:, None]
        self.faces, self.count = seen, count
        self.image, self.depth = self.paint([n for n in range(len(seen)) if count[n]])

    def paint(self, which):
        image, depth = Image.new("RGB", (WIDE * C, TALL * C), PAPER), Image.new("I", (WIDE * C, TALL * C), -9999)
        one, two = ImageDraw.Draw(image), ImageDraw.Draw(depth)
        for n in which:
            at, side = self.faces[n]
            ring = [on(*corner) for corner in SIDES[side][1](*at)]
            one.polygon(ring, fill=tuple(int(v) for v in self.colours[n]))
            two.polygon(ring, fill=sum(at))
        return np.asarray(image), np.asarray(depth).astype(np.int16)

    def sprite(self, piece):
        """A piece alone, to be moved: its corner on the canvas, its picture and its depth."""
        own = picked(self.slug, piece=piece) & self.blocks
        image, depth = self.paint([n for n, (at, _) in enumerate(self.faces) if at in own and self.count[n]])
        return cropped(image, depth, depth > -9999)


def cropped(image, depth, held):
    rows, columns = np.where(held.any(1))[0], np.where(held.any(0))[0]
    part = np.s_[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
    return (columns[0], rows[0]), image[part].copy(), depth[part].copy()


class Veil:
    """Blocks as clear faces with full edges, over a world."""

    def __init__(self, world, cells, colour, fill=.42, hidden=.14, line=5):
        cells = set(cells)
        self.size = len(cells)
        face, edge, depth = Image.new("RGB", (WIDE * C, TALL * C)), Image.new("L", (WIDE * C, TALL * C)), Image.new("I", (WIDE * C, TALL * C), -9999)
        one, two, three = (ImageDraw.Draw(picture) for picture in (face, edge, depth))
        for at, side in faces(cells):
            normal, corners, beside, light = SIDES[side]
            ring = [on(*corner) for corner in corners(*at)]
            one.polygon(ring, fill=tuple(int(v * light) for v in colour))
            two.polygon(ring, fill=0)
            three.polygon(ring, fill=sum(at))
            for n, step in enumerate(beside):
                there = tuple(a + b for a, b in zip(at, step))
                if there not in cells or tuple(a + b for a, b in zip(there, normal)) in cells:
                    two.line([ring[n], ring[(n + 1) % 4]], fill=255, width=line)
        deep, lines = np.asarray(depth).astype(np.int16), np.asarray(edge).astype(np.float32) / 255
        held = (deep > -9999) | (lines > 0)
        rows, columns = np.where(held.any(1))[0], np.where(held.any(0))[0]
        self.part = np.s_[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
        lines, inside = lines[self.part], (deep > -9999)[self.part]
        seen = maximum_filter(deep[self.part], 7) >= world.depth[self.part]
        body = inside * np.where(seen, fill, hidden)
        rim = lines * np.where(seen, 1, min(1, hidden * 2.6))
        dark = np.array([v * .72 for v in colour], np.float32)
        alpha = body * (1 - rim) + rim
        mixed = np.asarray(face)[self.part].astype(np.float32) * (body * (1 - rim))[..., None] + dark * rim[..., None]
        self.alpha, self.mixed = np.rint(alpha * 255).astype(np.uint8)[..., None], np.rint(mixed).clip(0, 255).astype(np.uint8)

    def over(self, canvas, share):
        if share <= 0:
            return
        under = canvas[self.part].astype(np.float32)
        canvas[self.part] = (under * (1 - self.alpha * np.float32(share / 255)) + self.mixed * np.float32(share)).clip(0, 255).astype(np.uint8)


def moved(canvas, depth, sprite, by):
    """Lays a piece over the canvas, moved by some blocks, behind what stands before it."""
    (left, top), image, deep = sprite
    dx, dy = round((by[0] - by[2]) * C), round(((by[0] + by[2]) / 2 - by[1]) * C)
    part = np.s_[top + dy:top + dy + image.shape[0], left + dx:left + dx + image.shape[1]]
    front = (deep > -9999) & (deep + sum(by) >= depth[part] - .01)
    canvas[part][front] = image[front]


# ---------------------------------------------------------------- the words

def eased(share):
    share = min(1, max(0, share))
    return share * share * (3 - 2 * share)


def heading(image, title, line, share=1.0):
    if share <= 0:
        return
    one, two = film.walk.font(56, "Bold"), film.walk.font(32, "Medium")
    wide = max(one.getlength(title), two.getlength(line)) + 64
    layer = sheet(image, 48, 40, wide, 146)
    draw = ImageDraw.Draw(layer)
    draw.text((78, 54), title, font=one, fill=(38, 42, 50, 255))
    draw.text((80, 128), line, font=two, fill=(110, 112, 118, 255))
    laid(image, layer, share)


def sheet(image, left, top, wide, high):
    """A clear layer with an empty white card on it."""
    layer = Image.new("RGBA", image.size)
    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle([left + 4, top + 6, left + wide + 4, top + high + 6], 14, fill=(30, 34, 44, 40))
    draw.rounded_rectangle([left, top, left + wide, top + high], 14, fill=(255, 255, 255, 240))
    return layer


def laid(image, layer, share):
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * eased(share))))
    image.paste(layer, (0, 0), layer)


def panel(image, rows, colour, share=1.0, at=(48, 862), wide=1240):
    """A card of words: each row is a kind and a text."""
    if share <= 0:
        return
    faces_ = {"name": (film.walk.font(38, "Bold"), (32, 36, 44), 50), "text": (film.walk.font(29, "Medium"), (70, 74, 84), 40), "code": (MONO, (52, 60, 76), 36)}
    high = 36 + sum(faces_[kind][2] for kind, _ in rows)
    left, top = at[0], at[1] + 170 - high + round((1 - eased(share)) * 40)
    layer = sheet(image, left, top, wide, high)
    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle([left, top, left + 12, top + high], 6, fill=(*colour, 255))
    y = top + 18
    for kind, text in rows:
        face, ink, step = faces_[kind]
        draw.text((left + 38, y), text, font=face, fill=(*ink, 255))
        y += step
    laid(image, layer, share)


def legend(image, rows, share=1.0):
    """What the colours are; each row comes in with its colour."""
    here = [row for row in rows if row[2] > 0]
    if not here or share <= 0:
        return
    face = film.walk.font(28, "Medium")
    layer = sheet(image, 48, 202, max(face.getlength(text) for _, text, _ in rows) + 110, 22 + 46 * len(here))
    draw = ImageDraw.Draw(layer)
    for n, (colour, text, _) in enumerate(here):
        y = 216 + n * 46
        draw.rectangle([70, y, 102, y + 32], fill=tuple(int(v * .55 + 115) for v in colour) + (255,), outline=tuple(int(v * .72) for v in colour) + (255,), width=4)
        draw.text((120, y - 2), text, font=face, fill=(60, 64, 74, 255))
    laid(image, layer, share * max(there for _, _, there in here))


def wrapped(text, wide=84, most=4):
    return [("text", row) for row in textwrap.wrap(text, wide)[:most]]


# ---------------------------------------------------------------- the scenes

class Film:
    def __init__(self, draft, moments):
        self.scenes, self.draft, self.moments = [], draft, moments

    def scene(self, seconds, draw, camera):
        self.scenes.append((round(seconds * FPS), draw, camera))

    def frames(self):
        n, held = 0, None
        for length, draw, camera in self.scenes:
            for k in range(length):
                if self.moments is None or n in self.moments:
                    if k % self.draft == 0 or held is None:
                        t = k / FPS
                        held = draw(t, length / FPS, lambda canvas: looked(canvas, camera(t / (length / FPS))), n)
                    yield n, held
                n += 1

    def length(self):
        return sum(length for length, _, _ in self.scenes)


def looked(canvas, view):
    """The canvas as a camera sees it: the place in the middle, and the size of a cube on the screen."""
    x, y, zoom = view
    scale = C / zoom
    left, top = x * C - W * scale / 2, y * C - H * scale / 2
    box = (left, top, left + W * scale, top + H * scale)
    pad = [max(0, math.ceil(-box[0])), max(0, math.ceil(-box[1])), max(0, math.ceil(box[2]) - canvas.shape[1]), max(0, math.ceil(box[3]) - canvas.shape[0])]
    x0, y0, x1, y1 = max(0, int(box[0])), max(0, int(box[1])), min(canvas.shape[1], math.ceil(box[2])), min(canvas.shape[0], math.ceil(box[3]))
    page = Image.new("RGB", (x1 - x0 + pad[0] + pad[2], y1 - y0 + pad[1] + pad[3]), PAPER)
    page.paste(Image.fromarray(canvas[y0:y1, x0:x1]), (pad[0], pad[1]))
    ox, oy = x0 - pad[0], y0 - pad[1]
    return page.resize((W, H), Image.BILINEAR, box=(max(0, box[0] - ox), max(0, box[1] - oy), min(page.width, box[2] - ox), min(page.height, box[3] - oy)))


def view(x, y, z, zoom, lower=0.0):
    """A camera on a block of the map; lower moves it down the screen by a share of the height."""
    a, b = on(x, y, z, 1)
    return a, b - lower * H / zoom, zoom


def way(*stops):
    """A camera that goes from stop to stop, each a share of the scene and a view."""
    def at(share):
        for (a, one), (b, two) in zip(stops, stops[1:]):
            if share <= b:
                s = eased((share - a) / (b - a)) if b > a else 1
                return tuple(p + (q - p) * s for p, q in zip(one[:2], two[:2])) + (one[2] * (two[2] / one[2]) ** s,)
        return stops[-1][1]
    return at


def ramp(t, begin, long=.5):
    return min(1, max(0, (t - begin) / long))


def made(film_):
    clean = World("cadenza")
    whole, base = view(0, 20, 0, 8.7, -.03), clean.image
    top = {"kind": "depth", "to": 1}

    def opening(t, _, look, n):
        return film.first_card(look(base), "Cadenza", ["How a studio looks for mistakes in a map", "Capture the flag  ·  30 by 50 blocks a side  ·  a gorge, a river and two bridges"], min(1, (t * FPS + 1) / 14) * (1 - ramp(t, 4.2, .6)), n)
    film_.scene(4.8, opening, way((0, view(0, 20, 0, 10)), (1, whole)))

    # -------------------------------- a question about the angle of the ground
    steps = [(a, a + 9 if a < 80 else 90) for a in range(80, 10, -10)]
    tint = lambda a: RED if a >= 50 else ORANGE if a >= 30 else YELLOW
    ground = [{"kind": "blocks", "blocks": ["air", "water"], "side": "above"}]
    slopes = [(a, Veil(clean, cells, tint(a), .6, 0)) for a, b in steps if (cells := picked("cadenza", {"kind": "slope", "from": a, "to": b}, top))]

    def steep(t, long, look, n):
        canvas, found, low = base.copy(), 0, 90
        for k, (a, veil) in enumerate(slopes):
            share = ramp(t, 1.4 + k * .55, .35)
            veil.over(canvas, share * (1 - ramp(t, long - .5)))
            if share > 0:
                found, low = found + veil.size, a
        image = look(canvas)
        heading(image, "Where is the ground steep?", "A mask is a question, and the studio answers with blocks", ramp(t, .1))
        legend(image, [(RED, "50 degrees and more", ramp(t, 1.4)), (ORANGE, "30 to 49 degrees", ramp(t, 3.05)), (YELLOW, "20 to 29 degrees", ramp(t, 4.15))])
        panel(image, [("code", '{"kind": "slope", "from": %d}' % low), ("code", '{"kind": "depth", "to": 1}'), ("name", f"{found} blocks")], ORANGE, ramp(t, .6), wide=700)
        return image
    film_.scene(8, steep, way((0, whole), (.3, view(0, 16, 1, 17, -.02)), (.8, view(0, 16, -2, 18, -.02)), (1, view(0, 18, -14, 14))))

    # -------------------------------- a question about a distance
    road = paved("cadenza")
    roads = Veil(clean, road, YELLOW, .5, 0)
    rings, before = [], set(road)
    for n in (1, 2, 3):
        now = off_spawn(picked("cadenza", {**PAVING, "side": "around", "within": n}, {"kind": "depth", "to": 1}))
        rings.append(Veil(clean, now - before, BLUE, .56 - .1 * n, 0))
        before |= now

    def distance(t, long, look, n):
        canvas, gone, reach = base.copy(), 1 - ramp(t, long - .5), 0
        roads.over(canvas, ramp(t, .5) * gone)
        for k, veil in enumerate(rings):
            share = ramp(t, 2 + k * .8, .4)
            veil.over(canvas, share * gone)
            reach = k + 1 if share > 0 else reach
        image = look(canvas)
        heading(image, "What must stay clear of a path?", "Objects and trees keep three blocks away from every road", ramp(t, .1))
        legend(image, [(YELLOW, "the paths", ramp(t, .5)), (BLUE, "within three blocks", ramp(t, 2))])
        panel(image, [("code", '{"kind": "blocks", "blocks": ["sandstone"],'), ("code", ' "side": "around", "within": %d}' % max(1, reach)), ("name", f"{sum(veil.size for veil in rings[:reach])} blocks kept clear")], BLUE, ramp(t, 1.4), wide=700)
        return image
    film_.scene(7, distance, way((0, view(0, 18, -14, 14)), (.8, view(0, 20, -24, 17, -.02)), (1, view(0, 20, -20, 12))))

    # -------------------------------- every piece in its box
    names = [("the drum: spawn", "house:drum", RED), ("the shell: flag", "object:shell", GREEN), ("the bridges", "object:bridge", BLUE), ("the piano", "object:grand", VIOLET), ("the cello", "object:cello", ORANGE),
             ("the gramophone", "object:gramophone", YELLOW), ("the metronome", "object:metronome", BLUE), ("the organ", "object:organ", RED)]
    boxes = []
    for text, piece, colour in names:
        cells = picked("cadenza", piece=piece)
        cages = set()
        for side in (1, -1):
            half = [b for b in cells if (b[2] >= 0) == (side > 0)] if "bridge" not in piece else [b for b in cells if (b[0] >= 0) == (side > 0)]
            low, high = [min(v) for v in zip(*half)], [max(v) for v in zip(*half)]
            low[1] = max(low[1], 17)
            cages |= {(x, y, z) for x in range(low[0], high[0] + 1) for y in range(low[1], high[1] + 1) for z in range(low[2], high[2] + 1)}
        boxes.append((text, colour, Veil(clean, cages, colour, .3, .3, 6)))

    def pieces(t, long, look, n):
        canvas = base.copy()
        gone = 1 - ramp(t, long - .5)
        for k, (_, _, veil) in enumerate(boxes):
            veil.over(canvas, ramp(t, .5 + k * .42, .3) * gone)
        image = look(canvas)
        heading(image, "What stands where?", "The studio knows every piece and its blocks", ramp(t, .1))
        legend(image, [(colour, text, ramp(t, .5 + k * .42, .3)) for k, (text, colour, _) in enumerate(boxes)])
        return image
    film_.scene(6.4, pieces, way((0, view(0, 20, -20, 12)), (.35, whole), (1, view(0, 20, 0, 9))))

    # -------------------------------- the mistakes
    def mistake(number, title, line, fault, name, piece, by, veils, rows, fixed, spot, zoom, copies=(1, -1)):
        """A piece goes to a wrong place, the check finds it, and it goes back."""
        wrong, empty = World(f"cadenza-{fault}"), World(f"cadenza-no-{piece}")
        good = [(clean.sprite(f"object:{piece}#{n}"), sign) for n, sign in ((0, copies[0]), (1, copies[1]))]
        made_veils = [(Veil(wrong, cells, colour, fill, hidden), begin) for cells, colour, fill, hidden, begin in veils(wrong)]

        def draw(t, long, look, n):
            away = eased(ramp(t, .9, 1.3)) - eased(ramp(t, 6.6, 1.2))
            if 2.2 <= t < 6.6:
                canvas = wrong.image.copy()
            else:
                canvas = empty.image.copy()
                for sprite, sign in good:
                    moved(canvas, empty.depth, sprite, (by[0] * sign * away, by[1] * away, by[2] * sign * away))
            for veil, begin in made_veils:
                veil.over(canvas, ramp(t, begin, .35) * (1 - ramp(t, 6.2, .35)))
            image = look(canvas)
            heading(image, title, line, ramp(t, .1))
            panel(image, [("name", name), *rows], RED, ramp(t, 3.1) * (1 - ramp(t, 6.3, .3)))
            panel(image, [("name", "Fixed"), ("text", fixed)], GREEN, ramp(t, 7.9), wide=760)
            mascot.sit(image, n, "cheer" if t > 7.9 else "hammer" if .8 < t < 2.2 or t > 6.5 else "stand", 1860, 1020, 6)
            return image
        film_.scene(9.8, draw, way((0, view(*spot, zoom * .8)), (.16, view(*spot, zoom)), (.85, view(*spot, zoom * 1.06)), (1, view(*spot, zoom * .85))))

    def floating(wrong):
        own = picked(wrong.slug, piece="object:gramophone#1") & wrong.blocks
        low = min(y for _, y, _ in own)
        foot = {(x, z) for x, y, z in own if y == low}
        air = {(x, y, z) for x, z in foot for y in range(15, low) if (x, y, z) not in wrong.blocks and any((x, k, z) in wrong.blocks for k in range(low - 6, y + 1))}
        return [(air, BLUE, .42, .3, 3.0), (own, RED, .3, .1, 2.4)]
    probe = complaint("cadenza-floating", "piece held")
    air_line = probe["message"].split(": ", 1)[1].split(".")[0]
    mistake(1, "A gramophone in the air", "Check: does every piece rest on something?", "floating", "piece held", "gramophone", (0, 5, 0), floating,
            [("text", f"object:gramophone: {air_line}."), ("text", f"{probe['blocks']['count']} blocks round ({probe['blocks']['places'][0]['at'][0]}, {probe['blocks']['places'][0]['at'][1]})")], "It stands on the grass again.", (-1, 26, -18), 27)

    def sunk(wrong):
        whole_piece = {(x, y - 5, z) for x, y, z in picked("cadenza", piece="object:grand#1")}
        there = picked(wrong.slug, piece="object:grand#1") & wrong.blocks
        return [(whole_piece - there, VIOLET, .5, .42, 2.5), (there, RED, .25, .1, 2.5)]
    cut_off = next(row for row in json.loads(ask("/map/cadenza-sunk/preflight?verdict=report"))["findings"] if row["name"] == "prop cut off")
    lost = cut_off["message"].split(", ")
    mistake(2, "A piano in the ground", "Check: is the whole piece in the world?", "sunk", "prop cut off", "grand", (0, -5, 0), sunk,
            [*wrapped(f"{lost[0]}, {lost[-1]}.", 72)], "All 251 blocks are there.", (-3, 23, -28), 27)

    def blocked(wrong):
        said = complaint(wrong.slug, "road keeps its width")
        low, high = said["blocks"]["min"], said["blocks"]["max"]
        lane = {b for b in paved(wrong.slug) if -36 < b[2] < -8 and b[0] < -4}
        inside = {b for b in lane if low[2] <= b[2] <= high[2] and low[0] <= b[0] <= high[0]}
        own = picked(wrong.slug, piece="object:cello#1") & wrong.blocks
        return [(lane, BLUE, .5, .2, 2.5), (own, RED, .34, .1, 2.9), (inside, RED, .6, .4, 2.9)]
    said = complaint("cadenza-blocked", "road keeps its width")["message"].split(": ", 1)[1].split(", at least")[0]
    mistake(3, "A cello on the road", "Check: is the road wide enough to run along?", "blocked", "road keeps its width", "cello", (-4, 0, -6), blocked, wrapped(said + ".", 84), "The road is open again.", (-10, 24, -24), 26)

    # -------------------------------- a hill on a road
    hills = [clean] + [World(f"cadenza-rise-{n}") for n in range(1, 6)] + [World("cadenza-bump")]
    bump = complaint("cadenza-bump", "path walked along")
    high = hills[-1]
    lane = Veil(high, {b for b in paved("cadenza-bump") if -34 < b[2] < -8 and b[0] > 3}, BLUE, .45, .15)
    tall = Veil(high, {b for b in picked("cadenza-bump", {"kind": "slope", "from": 40}, top) if b[2] < -9 and b[0] > 1 and b[1] > 19}, ORANGE, .5, 0)
    spots = Veil(high, {tuple(b) for b in bump["blocks"]["listed"]}, RED, .85, .6, 7)

    def hill(t, long, look, n):
        rise = 6 * (eased(ramp(t, .9, 1.3)) - eased(ramp(t, 6.6, 1.2)))
        canvas = hills[round(rise)].image.copy()
        shown = 1 - ramp(t, 6.2, .35)
        lane.over(canvas, ramp(t, 2.4, .35) * shown)
        tall.over(canvas, ramp(t, 2.8, .35) * shown)
        spots.over(canvas, ramp(t, 3.2, .35) * shown)
        image = look(canvas)
        heading(image, "A hill on the road", "Check: can a player walk the whole path?", ramp(t, .1))
        legend(image, [(BLUE, "the path", ramp(t, 2.4) * shown), (ORANGE, "40 degrees and more", ramp(t, 2.8) * shown), (RED, "a step too high", ramp(t, 3.2) * shown)])
        cause = bump["causes"][0]["piece"]
        panel(image, [("name", "path walked along"), *wrapped(bump["message"].split(": ", 1)[-1].split(". ")[0].replace("path walked along fails ", "") + ".", 72, 2), ("text", f"Cause: {cause}")], RED, ramp(t, 3.4) * shown)
        panel(image, [("name", "Fixed"), ("text", "The road is level again.")], GREEN, ramp(t, 7.9), wide=760)
        mascot.sit(image, n, "cheer" if t > 7.9 else "hammer" if .8 < t < 2.2 or t > 6.5 else "stand", 1860, 1020, 6)
        return image
    spot = (8, 22, -20)
    film_.scene(9.8, hill, way((0, view(*spot, 21)), (.16, view(*spot, 27)), (.85, view(*spot, 28)), (1, view(*spot, 20))))

    # -------------------------------- the end
    count = len([row for row in json.loads(ask("/map/cadenza/preflight"))["findings"] if row.get("severity")])
    rules = len(json.loads(ask("/map/cadenza/criteria?limit=1"))["criteria"])
    rows = film.credits({}, film_.out, film_.player, film_.model)

    def ending(t, long, look, n):
        canvas = base.copy()
        green = ramp(t, .5, .4) * (1 - ramp(t, 2.4, .5))
        calm.over(canvas, green)
        image = look(canvas)
        heading(image, f"{count} complaints", f"{rules} rules asked of the finished map", ramp(t, .1) * (1 - ramp(t, 3.3, .3)))
        share = ramp(t, 3.6, .8)
        return film.last_card(image, {"title": "Cadenza", "lines": ["The checks of pgm-studio, seen in the map"]}, rows, share, n) if share > 0 else image
    calm = Veil(clean, set().union(*(picked("cadenza", piece=piece) & clean.blocks for _, piece, _ in names)), GREEN, .5, 0)
    film_.scene(9, ending, way((0, view(0, 20, -10, 13)), (.3, whole), (1, view(0, 20, 0, 9.4))))


def joined(reel, out, whole):
    """The parts as one film with its music."""
    parts = [f"part-{n}.mp4" for n in range(PARTS)]
    with open(os.path.join(out, "parts.txt"), "w") as rows:
        rows.writelines(f"file '{name}'\n" for name in parts)
    silent, target = os.path.join(out, "silent.mp4"), os.path.join(out, "cadenza-checks.mp4")
    subprocess.run([film.walk.ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(out, "parts.txt"), "-c", "copy", silent], check=True)
    lengths = [length / FPS for length, _, _ in reel.scenes]
    video = {"board": [{"seconds": length - film.LEAD / FPS} for length in lengths[1:-1]], "music": film.TRACKS}
    music = film.tracks(video, os.path.join(out, "music"))
    starts = {"title": 0.0, "objects": lengths[0], "board": lengths[0], "flight": sum(lengths[:-1])}
    film.with_music({**video, "music": [track for track in film.TRACKS if track["at"] != "objects"]}, silent, target, music, starts, whole / FPS)
    print(target, whole / FPS)


def store_all():
    """The map, the map with each mistake, the map without each moved piece, and the hill at every height."""
    for fault in ("", "floating", "sunk", "blocked", "bump", "no-gramophone", "no-grand", "no-cello"):
        store("cadenza" + ("-" + fault if fault else ""), *([fault] if fault else []))
    for rise in range(1, 6):
        store(f"cadenza-rise-{rise}", "bump", rise=rise)


def main():
    stated = lambda word, other: sys.argv[sys.argv.index(word) + 1] if word in sys.argv else other
    out, part = stated("--out", os.path.join(HERE, "..", "..", "out", "check-film")), stated("--part", None)
    moments = {round(float(v) * FPS) for v in stated("--at", "").split(",")} if "--at" in sys.argv else None
    os.makedirs(out, exist_ok=True)
    film.walk.W, film.walk.H, film.walk.FPS = W, H, FPS
    if not part:
        store_all()
        if moments is None:
            jobs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), *sys.argv[1:], "--part", f"{n}/{PARTS}"]) for n in range(PARTS)]
            if any([job.wait() for job in jobs]):
                raise SystemExit("a part of the film was not drawn")
    reel = Film(int(stated("--draft", 1)), moments)
    reel.out, reel.player, reel.model = out, stated("--by", ""), stated("--model", "Claude")
    made(reel)
    whole = reel.length()
    if moments is not None:
        for n, image in reel.frames():
            image.save(os.path.join(out, f"at-{n / FPS:05.1f}.png"))
        return
    if not part:
        return joined(reel, out, whole)
    number, count = (int(v) for v in part.split("/"))
    reel.moments = range(whole * number // count, whole * (number + 1) // count)
    pipe = film.walk.Reel(os.path.join(out, f"part-{number}.mp4"))
    for _, image in reel.frames():
        pipe(image)
    pipe.close()


if __name__ == "__main__":
    main()
