"""The column beside the pictures: what is written for a step, and what the studio builds from it.

A step of the record names its piece, and a piece carries the id of its entry in the stored map. `Written.of(piece)`
finds that entry, and `Column` prints it as the JSON it is stored as.
"""
import json
import os
import re

from PIL import Image, ImageDraw, ImageFont

WIDE, EDGE, TOP, LINE = 620, 32, 100, 29     # the column, its margin, its first line and the height of one
LETTERS = 42                                # the longest line of text
BACK, FAINT, TITLE = (24, 25, 29), (112, 116, 126), (217, 119, 87)
KEY, TEXT, NUMBER, MARKS = (232, 160, 128), (158, 206, 130), (138, 180, 255), (150, 154, 164)
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"(?=:)|"(?:[^"\\]|\\.)*"?|-?\d[\d.eE+-]*|true|false|null|[^"\d-]+|-')
ROWS = {"shape": "/layers", "snow": "/layers", "modifier": "/modifiers", "carve": "/modifiers", "caveDressing": "/modifiers",
        "paint": "/paint", "path": "/paint"}
INTENT = {"spawnPoint": "spawns", "ironCube": "spawns", "spawn": "spawns", "woolMonument": "spawns", "woolRoom": "wools", "woolSpawn": "wools",
          "redstoneLine": "structures/redstoneLines wools", "wall": "structures/walls", "chest": "structures/chests", "flagPost": "flags", "destroyable": "destroyables", "core": "cores",
          "controlPoint": "controlPoints", "wool": "wools", "spawner": "spawners", "scoreBox": "scoreBoxes", "observer": "observer",
          "outline": "build"}


def code_font(size):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "JetBrainsMono-400.woff2")
    return ImageFont.truetype(path, size)


def printed(value, room=LETTERS, inside=0):
    """JSON as lines: what fits stays on one line, a list of short things fills its lines."""
    flat = json.dumps(value, ensure_ascii=False)
    if len(flat) + inside <= room or not isinstance(value, (dict, list)) or not value:
        return [flat]
    pad, lines = "  ", []
    if isinstance(value, dict):
        for n, (key, held) in enumerate(value.items()):
            name = json.dumps(key) + ": "
            own = printed(held, room - 2, len(name) + 1)
            own[0] = name + own[0]
            own[-1] += "," if n + 1 < len(value) else ""
            lines += own
        return ["{"] + [pad + line for line in lines] + ["}"]
    parts = [printed(held, room - 2, 1) for held in value]
    for n, own in enumerate(parts):
        own[-1] += "," if n + 1 < len(parts) else ""
        if len(own) == 1 and lines and n and len(parts[n - 1]) == 1 and len(lines[-1]) + len(own[0]) + 1 <= room - 2:
            lines[-1] += " " + own[0]
        else:
            lines += own
    return ["["] + [pad + line for line in lines] + ["]"]


def place_of(entries, names, image):
    """Which entry of a list a piece is: by its id, by the unit its stamp states, or by its number. None for no such entry."""
    if not names:
        return 0 if len(entries) == 1 else None
    same = [n for n, entry in enumerate(entries) if isinstance(entry, dict) and entry.get("id") == names[0]]
    stamps = [(n, entry.get("stamp") or {}) for n, entry in enumerate(entries) if isinstance(entry, dict)]
    same = same or [n for n, stamp in stamps if stamp.get("unit") == names[0]]
    if same:
        wanted = int(image[1]) if image else 0
        return next((n for n in same if (stamps[n][1].get("image") or 0) == wanted), same[0])
    number = re.match(r"\d+", names[0])
    return int(number[0]) if number and int(number[0]) < len(entries) else 0 if len(entries) == 1 else None


class Written:
    """The entries of a stored map by the pieces of its record."""

    def __init__(self, sketch, intent):
        self.sketch, self.intent, self.entries = sketch, intent, {}
        self._gather(sketch, "", [])

    def _gather(self, value, path, names):
        if isinstance(value, dict):
            if isinstance(value.get("id"), str):
                names = names + [value["id"]]
                self.entries.setdefault(value["id"], []).append((path, names, value))
            for key, held in value.items():
                self._gather(held, path + "/" + key, names + [key])
        elif isinstance(value, list):
            for held in value:
                self._gather(held, path, names)

    def of(self, piece):
        """[(where it stands, the entry)], or nothing for a step the studio takes by itself."""
        kind, *names = re.split(r"[# ]", piece)[0].split(":")
        if kind in ("chest", "marker", "house") and len(names) > 1 and names[0] in INTENT:
            kind, *names = names
        themes = self.sketch.get("themes") or {}
        if kind == "biome":
            return [("biome", self.sketch.get("biome"))]
        if kind == "paint" and names and names[-1] in themes:
            return [("themes / " + names[-1], themes[names[-1]])]
        for where in INTENT.get(kind, "").split():
            held = self.intent
            for step in where.split("/"):
                held = (held or {}).get(step)
            at = place_of(held, names, re.search(r"#(\d+)", piece)) if isinstance(held, list) else None
            if held and (at is not None or isinstance(held, dict)):
                entry = held if at is None else held[at]
                return [(" / ".join(["intent", *where.split("/")] + ([] if at is None else [str(at)])),
                         {key: part for key, part in entry.items() if part is not None} if isinstance(entry, dict) else entry)]
        for name in reversed(names):
            found = self.entries.get(name)
            if found:
                home = "/layers" if kind == "paint" and names[0] == "material" else ROWS.get(kind, "/dressing")
                path, way, entry = next((row for row in found if row[0].startswith(home)), found[0])
                shown = [(" / ".join(step for step in way if step != "layout"), entry)]
                styles = (self.sketch.get("dressing") or {}).get("styles") or {}
                if entry.get("style") in styles:
                    shown.append(("dressing / styles / " + entry["style"], styles[entry["style"]]))
                if kind == "paint" and entry.get("theme") in themes:
                    shown = [("themes / " + entry["theme"], themes[entry["theme"]])]
                return shown
        return []


class Column:
    """The column on its own dark ground; `page(...)` is one picture of it."""

    def __init__(self, high):
        self.high, self.code, self.small, self.head = high, code_font(22), code_font(18), code_font(20)
        self.letter = self.code.getlength("0")

    def sheet(self):
        page = Image.new("RGB", (WIDE, self.high), BACK)
        draw = ImageDraw.Draw(page)
        draw.text((EDGE, 44), "WHAT IS WRITTEN", font=self.head, fill=TITLE)
        return page, draw

    def line(self, draw, y, text, faint=1.0):
        for token in TOKEN.finditer(text):
            word = token[0]
            tint = (KEY if text[token.end():token.end() + 1] == ":" else TEXT) if word[0] == '"' else \
                NUMBER if word[0].isdigit() or word[0] == "-" else MARKS
            tint = tuple(round(b + (t - b) * faint) for t, b in zip(tint, BACK))
            draw.text((EDGE + token.start() * self.letter, y), word, font=self.code, fill=tint)

    def answer(self, draw, lines):
        """The foot of the column: what came of it."""
        y = self.high - 176
        draw.line([EDGE, y - 20, WIDE - EDGE, y - 20], fill=(58, 60, 68), width=2)
        draw.text((EDGE, y), "WHAT THE STUDIO BUILDS", font=self.head, fill=TITLE)
        most = int((WIDE - 2 * EDGE) / self.small.getlength("0"))
        rows = []
        for text in lines:
            row = ""
            for word in text.split():
                if len(row) + len(word) >= most:
                    rows.append(row)
                    row = ""
                row = (row + " " + word).strip()
            rows.append(row)
        for n, row in enumerate(rows[:4]):
            draw.text((EDGE, y + 36 + n * 26), row, font=self.small, fill=(214, 217, 224))

    def entries(self, shown, answer, lines):
        """The first `lines` lines of the entries of a piece."""
        page, draw = self.sheet()
        space, y = (self.high - 200 - TOP) // LINE, TOP
        if not shown:
            for n, text in enumerate(("Nothing. The studio takes this", "step by itself.")):
                draw.text((EDGE, y + n * LINE), text, font=self.code, fill=FAINT)
        for n, (where, entry) in enumerate(shown):
            own, room = printed(entry), space - 1 - (6 if n + 1 < len(shown) else 0)
            draw.text((EDGE, y), where[:LETTERS + 2], font=self.small, fill=FAINT)
            kept = own if len(own) <= room else own[:room - 1]
            for k, text in enumerate(kept[:max(0, lines)]):
                self.line(draw, y + (k + 1) * LINE, text)
            if len(kept) < len(own) and lines > len(kept):
                draw.text((EDGE, y + (len(kept) + 1) * LINE), f"… {len(own) - len(kept)} more lines", font=self.small, fill=FAINT)
            used = len(kept) + (len(kept) < len(own)) + 2
            y, space, lines = y + used * LINE, space - used, lines - len(kept)
        self.answer(draw, answer)
        return page

    def blocks(self, name, rows, laid):
        """The blocks of a recipe down to the last one laid, with the part each belongs to."""
        page, draw = self.sheet()
        draw.text((EDGE, TOP), f"dressing / styles / {name} / parts", font=self.small, fill=FAINT)
        draw.text((EDGE, TOP + LINE), "[x, y, z, block, data]", font=self.small, fill=FAINT)
        draw.text((WIDE - EDGE, TOP + LINE), "part", font=self.small, fill=FAINT, anchor="ra")
        room = (self.high - 200 - TOP) // LINE - 3
        first = max(0, laid - room)
        for n, (part, block) in enumerate(rows[first:laid]):
            y, last = TOP + (n + 2) * LINE + 8, first + n + 1 == laid < len(rows)
            if last:
                draw.rectangle([EDGE - 10, y - 1, WIDE - EDGE + 10, y + LINE - 2], fill=(58, 48, 44))
            self.line(draw, y, json.dumps(block) + ",")
            draw.text((WIDE - EDGE, y + 2), part[:18], font=self.small, fill=TITLE if last else FAINT, anchor="ra")
        whole = tally(rows[:laid])
        self.answer(draw, [f"{laid} of {len(rows)} blocks", whole])
        return page


def tally(rows):
    parts = {}
    for part, _ in rows:
        parts[part] = parts.get(part, 0) + 1
    return ", ".join(f"{part} {many}" for part, many in parts.items())
