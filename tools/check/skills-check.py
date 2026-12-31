#!/usr/bin/env python3
"""Every route, field, rule, block and example a skill names in backticks has to exist in the studio, and a skill in the
new form keeps its headings, length, map names and JSON.
Every skill calls a map a map.
`tools/check/skills-check.py [--studio URL] [folder]`; defaults are `PGM_STUDIO_API` and .claude/skills, and exit 1 means a fault."""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import studio_token

NOT_ROUTES = {"/api-docs", "/openapi/v1.json"}
# Said by the web framework and by no list of the studio's.
# The last three are the keys of the take-over document `drive.py` reads.
NOT_FIELDS = {"null", "true", "false", "serializerErrors", "takeOver", "method", "route"}
# Programs a skill runs, and words of Minecraft that no list of the studio's states.
NOT_WORDS = {"jq", "grep", "plates", "aqua", "light purple", "dark purple", "dark aqua", "dark green", "dark red",
             "dark blue", "dark gray"}
VERBS = ("get", "post", "put", "patch", "delete")
# The skills written in the new form. A step that rewrites a skill adds its folder name here.
NEW_FORM = {"building-blocks", "pgm-map", "map-faults", "map-review", "authoring-run", "objects", "boulders", "houses", "trees", "ground", "painting", "paths", "water", "ground-cover", "caves", "map-idea", "game-modes", "goals", "spawns-and-rooms", "walls-and-crossings", "shops"}
HEADINGS = ["Definition", "Fields", "Usage", "Surroundings", "Check and adjust"]
MOST_WORDS = 900
# The studio's own word `board` is written in backticks; in plain text a map is a map.
OLD_WORD = re.compile(r"\bboards?\b", re.IGNORECASE)
PICTURE = re.compile(r"!\[|<img\b|\.(png|jpe?g|gif|svg|webp)\b", re.IGNORECASE)
# The base every JSON block of a new-form skill is added to, then drawn by POST /preview.
BASE = {
    "layers": [{"id": "ground", "base_y": 0, "layout": {"shapes": [
        {"id": "land", "type": "rectangle", "operation": "add", "min_x": -40, "min_z": -40,
         "max_x": 40, "max_z": 40, "height": 8}]}}],
    "modifiers": [{"id": "base-hill", "op": "mound", "rise": 14, "mask": {"mirror": False, "areas": [
        {"type": "ellipse", "center_x": 20, "center_z": -20, "radius": 14}]}}],
    "dressing": {
        "recipes": {"cairn-3": {"kind": "boulder", "form": "cairn", "size": 3,
                                "rock": {"kind": "solid", "id": 1, "data": 0}},
                    "croft": {"kind": "house", "shell": {"roof": {"form": "gable", "pitch": 1}}}},
        "pieces": [{"id": "mill", "kind": "house", "seed": 1, "recipe": "croft", "front": "north",
                    "wings": [{"corners": [[-20, -20], [-12, -12]]}]}],
    },
}
# Folder names that are ordinary words and therefore no map names.
WORDS_AS_FOLDERS = {"archive", "bridges", "drop", "interchange", "islets", "parts", "spikes", "stratum", "quadrangle"}
SLOTS = ("paint", "mask", "masks", "material", "modifier", "outline", "recipe", "piece", "placement")


def read(studio, path):
    with urllib.request.urlopen(f"{studio.rstrip('/')}{path}", timeout=120) as answer:
        return json.load(answer)


class Studio:
    def __init__(self, document, rules, examples, blocks):
        self.paths = [(verb, segments(path), {parameter.get("name", "") for parameter in operation.get("parameters", [])})
                      for path, verbs in document["paths"].items()
                      for verb, operation in verbs.items() if verb in VERBS]
        self.parameters = {name for _, _, names in self.paths for name in names}
        self.parts = {part for _, path, _ in self.paths for part in path}
        self.fields, self.words = set(), set()
        collect(document, self.fields, self.words)
        self.fields |= NOT_FIELDS
        self.rules = {row[key].lower() for row in rules for key in ("name", "rule") if row.get(key)}
        self.examples = {row["name"] for row in examples}
        self.groups = {row["group"] for row in examples}
        self.blocks = {row["name"].lower() for row in blocks}

    def routes(self, verb, path):
        """The parameters of every route the path may mean, one set each; none where the studio has no such route."""
        elided = path.startswith("…") or not verb
        asked = segments(path.lstrip("…"))
        found = []
        for known_verb, known, parameters in self.paths:
            if verb and known_verb != verb.lower():
                continue
            tail = known[len(known) - len(asked):] if elided else known
            if len(tail) == len(asked) and all(same(a, b) for a, b in zip(tail, asked)):
                found.append(parameters)
        return found


def segments(path):
    parts = [part for part in path.split("?")[0].split("/") if part]
    return parts[1:] if parts[:1] == ["api"] else parts


def same(known, asked):
    if known.startswith("{"):
        return re.fullmatch(r"<.*>|\{.*\}|…", asked) is not None
    return known == asked


def collect(node, into, words):
    """Fill `into` with the properties, parameters and quoted words of the API, and `words` with every word of its
    sentences."""
    if isinstance(node, str):
        into.update(re.findall(r"`([A-Za-z_]+)`", node))
        words.update(re.findall(r"[A-Za-z_]+", node))
    elif isinstance(node, dict):
        into.update(node.get("properties", {}))
        into.update(str(word) for word in node.get("enum", []))
        into.update(parameter.get("name", "") for parameter in node.get("parameters", [])
                    if isinstance(parameter, dict))
        for child in node.values():
            collect(child, into, words)
    elif isinstance(node, list):
        for child in node:
            collect(child, into, words)


ROUTE = re.compile(r"^(?:(GET|POST|PUT|PATCH|DELETE)\s+)?((?:…)?/\S*)$")
CAMEL = re.compile(r"^[a-z]+(?:(?:[A-Z][a-z0-9]*)+|(?:_[a-z0-9]+)+)$")
KEY = re.compile(r'"([A-Za-z_]+)"\s*:|^([A-Za-z_]+):\s')
BARE = re.compile(r"^[a-z]+$")
PHRASE = re.compile(r"^[a-z][a-z']*(?: [a-z']+)+$")
ASSIGNED = re.compile(r"^([a-z][A-Za-z_]*)=\S*$")


def block_keys(text):
    """Each "key": inside a code block with its line."""
    fenced = False
    for number, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced:
            for key in re.findall(r'"([A-Za-z_]+)"\s*:', line):
                yield number, key


def names(text):
    """Each backticked token of a skill with its line and the heading it stands under, code blocks left out."""
    heading, fenced, block, at = "", False, [], 0

    def tokens():
        joined = " ".join(line for _, line in block)
        for match in re.finditer(r"`([^`]+)`", joined):
            yield at, heading, match.group(1), joined[:match.start()]

    for number, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if not line.strip() or line.startswith("#") or re.match(r"\s*([-*]|\d+\.)\s", line) or line.startswith("|"):
            yield from tokens()
            block = []
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        elif line.strip():
            if not block:
                at = number
            block.append((number, line.strip()))
    yield from tokens()


def faults(studio, skills, text):
    for line, key in block_keys(text):
        if key not in studio.fields:
            yield line, "field", key
    for line, heading, token, before in names(text):
        route = ROUTE.match(token)
        if route:
            yield from ((line, kind, name) for kind, name in route_faults(studio, token, *route.groups()))
        elif re.search(r"\bexample\s+$", before, re.IGNORECASE):
            if token not in studio.examples:
                yield line, "example", token
        elif token in skills or token in studio.blocks:
            continue
        elif heading == "Checks":
            if token.lower() not in studio.rules and token not in studio.fields:
                yield line, "rule", token
        elif ASSIGNED.match(token):
            word = ASSIGNED.match(token).group(1)
            if word not in studio.parameters and word not in studio.fields:
                yield line, "parameter", word
        elif PHRASE.match(token):
            if token not in studio.rules and token not in NOT_WORDS:
                yield line, "rule", token
        elif BARE.match(token):
            if not (token in studio.fields or token in studio.words or token in studio.parts
                    or token in NOT_WORDS):
                yield line, "word", token
        else:
            keys = [a or b for a, b in KEY.findall(token)]
            if CAMEL.match(token):
                keys.append(token)
            for key in keys:
                if key not in studio.fields:
                    yield line, "field", key


def map_names(root):
    """The names of the maps and specs of this repository, each as a pattern."""
    folders = [path for path in root.glob("maps/*/*") if path.is_dir()] + [path for path in root.glob("specs/*") if path.is_dir()]
    names = {path.name for path in folders} - WORDS_AS_FOLDERS
    return {name: re.compile(rf"(?<![\w-]){re.escape(name).replace('_', '[_ ]').replace(re.escape('-'), '[- ]')}(?![\w-])", re.IGNORECASE)
            for name in names}


def form_faults(text, names):
    """The faults of a page in the new form, each with its line."""
    last, fenced = -1, False
    for number, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```"):
            if not fenced and line.strip().startswith("```json") and line.strip()[7:].strip() not in SLOTS:
                yield number, f"a JSON block states where it goes, one of {', '.join(SLOTS)}"
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            heading = line[3:].strip()
            at = HEADINGS.index(heading) if heading in HEADINGS else None
            if at is None:
                yield number, f"the heading `{heading}` is none of {', '.join(HEADINGS)}"
            elif at <= last:
                yield number, f"the heading `{heading}` is out of order"
            else:
                last = at
        if PICTURE.search(re.sub(r"`[^`]*`", "", line)):
            yield number, "a skill holds no picture"
        for name, pattern in names.items():
            if pattern.search(line):
                yield number, f"a skill names no map: `{name}`"
    words = len(text.split())
    if words > MOST_WORDS:
        yield 1, f"{words} words, over {MOST_WORDS}"


def word_faults(text):
    """Each line that calls a map by the old word, code left out."""
    fenced = False
    for number, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and OLD_WORD.search(re.sub(r"`[^`]*`", "", line)):
            yield number, "a map is called a map, not a board"


def overview_faults(path, text):
    """The faults of a SKILL.md that introduces other pages: it holds no example."""
    if path.name != "SKILL.md" or not any(page != path for page in path.parent.glob("*.md")):
        return
    for number, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```") or line.startswith("Example:"):
            yield number, "a page that introduces other pages holds no example"
            return


def json_blocks(text):
    """Each JSON block with the line it starts on and the slot its fence states."""
    slot, start, lines = None, 0, []
    for number, line in enumerate(text.split("\n"), 1):
        if slot is None and line.strip().startswith("```json"):
            slot, start, lines = line.strip()[7:].strip(), number, []
        elif slot is not None and line.strip() == "```":
            yield start, slot, "\n".join(lines)
            slot = None
        elif slot is not None:
            lines.append(line)


def sketch_of(slot, value):
    """The base with `value` added where `slot` states."""
    sketch = json.loads(json.dumps(BASE))
    rule = {"id": "sample", "material": {"kind": "solid", "id": 13}}
    if slot == "paint":
        sketch["paint"] = [value]
    elif slot in ("mask", "masks"):
        sketch["paint"] = [{**rule, "masks": value if slot == "masks" else [value]}]
    elif slot == "material":
        sketch["paint"] = [{**rule, "material": value}]
    elif slot == "outline":
        sketch["paint"] = [{**rule, "outline": value}]
    elif slot == "modifier":
        sketch["modifiers"].append(value)
    elif slot == "recipe":
        sketch["dressing"]["recipes"]["sample"] = value
        kind = "object" if value["kind"] == "blocks" else value["kind"]
        sketch["dressing"]["pieces"].append({"id": "sample", "kind": kind, "recipe": "sample", "x": 0, "z": 20, "seed": 1})
    elif slot == "piece":
        sketch["dressing"]["pieces"].append(value)
    elif slot == "placement":
        sketch["dressing"]["placement"] = [value]
    return sketch


# What a studio answers a caller who may not build.
SIGNED_OUT = (401, 403)


class SignedOut(Exception):
    """The studio draws no preview for this caller."""


def findings(studio_url, sketch):
    """The findings POST /preview answers, as a set of lines, and the fault where it refuses the sketch."""
    request = urllib.request.Request(f"{studio_url.rstrip('/')}/preview?format=text", json.dumps(sketch).encode(),
                                     {"Content-Type": "application/json", **studio_token.authorization(studio_url)})
    while True:
        try:
            with urllib.request.urlopen(request, timeout=300) as answer:
                text = answer.read().decode()
                break
        except urllib.error.HTTPError as fault:
            if fault.code in SIGNED_OUT:
                raise SignedOut from None
            if fault.code != 429:
                return set(), f"{fault.code} {fault.read().decode()[:400]}"
            time.sleep(int(fault.headers.get("Retry-After", "5")))
    head = re.search(r"^\d+ complaints?.*$", text, re.MULTILINE)
    return (set(text[head.end():].strip().split("\n")) if head else set()) - {""}, None


def json_faults(studio_url, text, base):
    for line, slot, body in json_blocks(text):
        if slot not in SLOTS:
            continue
        try:
            value = json.loads(body)
        except json.JSONDecodeError as fault:
            yield line, f"no JSON: {fault}"
            continue
        found, refused = findings(studio_url, sketch_of(slot, value))
        if refused:
            yield line, f"POST /preview refuses it: {refused}"
        for added in sorted(found - base):
            yield line, f"POST /preview complains: {added}"


def route_faults(studio, token, verb, path):
    path = path.rstrip(")")
    bare = "/" + "/".join(segments(path.lstrip("…")))
    if bare in NOT_ROUTES:
        return
    routes = studio.routes(verb, path)
    if not routes:
        yield "route", token
        return
    query = urllib.parse.parse_qs(path.partition("?")[2].replace("[", "&").replace("]", ""), keep_blank_values=True)
    for asked in query:
        if re.fullmatch(r"[A-Za-z_]+", asked) and not any(asked in parameters for parameters in routes):
            yield "parameter", f"{asked} of {token}"
    if segments(path)[-1:] == ["examples"]:
        for asked, known in (("name", studio.examples), ("group", studio.groups)):
            for word in query.get(asked, []):
                if word and not word.startswith("<") and word not in known:
                    yield "example", word
    for word in query.get("rule", []):
        if word and not word.startswith("<") and word.lower() not in studio.rules:
            yield "rule", word


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("folder", nargs="?", default=".claude/skills")
    ask.add_argument("--studio", default=os.environ.get("PGM_STUDIO_API"))
    args = ask.parse_args()
    if not args.studio:
        sys.exit("no studio: give --studio or set PGM_STUDIO_API")

    studio = Studio(read(args.studio, "/openapi/v1.json"), read(args.studio, "/rules"),
                    read(args.studio, "/examples"), read(args.studio, "/blocks"))
    files = sorted(Path(args.folder).rglob("*.md"))
    if not files:
        sys.exit(f"no skill under {args.folder}")

    skills = {path.parent.name for path in files} | {path.stem for path in files}
    found = [(path, line, kind, name) for path in files
             for line, kind, name in faults(studio, skills, path.read_text(encoding="utf-8"))]
    for path, line, kind, name in found:
        print(f"{path}:{line}: no {kind} `{name}`")
    names_of_maps = map_names(Path(__file__).resolve().parents[2])
    rewritten = [path for path in files if path.parent.name in NEW_FORM]
    base, drawn = None, True
    wrong = [(path, line, fault) for path in files for line, fault in word_faults(path.read_text(encoding="utf-8"))]
    for path in rewritten:
        text = path.read_text(encoding="utf-8")
        wrong += [(path, line, fault) for line, fault in form_faults(text, names_of_maps)]
        wrong += [(path, line, fault) for line, fault in overview_faults(path, text)]
        if not drawn:
            continue
        try:
            if base is None:
                base, refused = findings(args.studio, BASE)
                if refused:
                    sys.exit(f"POST /preview refuses the base of the check: {refused}")
            wrong += [(path, line, fault) for line, fault in json_faults(args.studio, text, base)]
        except SignedOut:
            drawn = False
    for path, line, fault in wrong:
        print(f"{path}:{line}: {fault}")
    if not drawn:
        print("JSON not checked: the studio draws no preview signed out. Run with PGM_STUDIO_TOKEN or on your own studio.")
    print(f"{len(files)} skill file(s), {len(found)} name(s) the studio does not have, {len(wrong)} fault(s) of form")
    return 1 if found or wrong else 0


if __name__ == "__main__":
    sys.exit(main())
