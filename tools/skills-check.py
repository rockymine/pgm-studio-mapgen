#!/usr/bin/env python3
"""Every route, field, rule and example a skill names has to exist in the studio.

    python3 tools/skills-check.py [--studio URL] [folder]

The lists are the studio's own: GET /openapi/v1.json, /rules, /examples and /blocks. The studio is PGM_STUDIO_API
where no --studio is given. The folder is .claude/skills where none is given. Exit 1 where a name is not there.

What counts as a name, inside backticks:
  a route      a token with a path that starts with / or …/, with or without a verb; only <…>, {…} or … fill a slot
  a parameter  a word after ? in a route, held to that route, and a lone `word=value`, held to any route
  a rule       every token under a "Checks" heading, a phrase of several words anywhere, and `?rule=<name>`
  a field      a camelCase or snake_case word and a key of `key: value` or "key":
  a word       a lone word: a field, a part of a route, or a word of any sentence of the API
  a block      its name in small letters, one word or several
  an example   `example `name``, and ?name= or ?group= of /examples
A skill's own name is one too. In a code block the "key": words are read, as fields.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

NOT_ROUTES = {"/api-docs", "/openapi/v1.json"}
# Said by the web framework and by no list of the studio's.
NOT_FIELDS = {"null", "true", "false", "serializerErrors"}
# Programs a skill runs, and words of Minecraft that no list of the studio's states.
NOT_WORDS = {"jq", "grep", "plates", "aqua", "light purple", "dark purple", "dark aqua", "dark green", "dark red",
             "dark blue", "dark gray"}
VERBS = ("get", "post", "put", "patch", "delete")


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
    print(f"{len(files)} skill file(s), {len(found)} name(s) the studio does not have")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
