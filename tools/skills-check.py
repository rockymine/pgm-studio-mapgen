#!/usr/bin/env python3
"""Every route, field, rule and example a skill names has to exist in the studio.

    python3 tools/skills-check.py [--studio URL] [folder]

The four lists are the studio's own: GET /openapi/v1.json, /rules and /examples. The studio is PGM_STUDIO_API
where no --studio is given. The folder is .claude/skills where none is given. Exit 1 where a name is not there.

What counts as a name, inside backticks and outside code blocks:
  a route    a token with a path that starts with / or …/, with or without a verb
  a rule     every token in a list under a "Checks" heading, and `?rule=<name>`
  a field    a camelCase or snake_case word and a key of `key: value` or "key":
  a word     a bare word under "State it", which any sentence of the API may state
  an example `example `name``, and ?name= or ?group= of /examples
A skill's own name is one too.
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
VERBS = ("get", "post", "put", "patch", "delete")


def read(studio, path):
    with urllib.request.urlopen(f"{studio.rstrip('/')}{path}", timeout=120) as answer:
        return json.load(answer)


class Studio:
    def __init__(self, document, rules, examples):
        self.paths = [(verb, segments(path)) for path, verbs in document["paths"].items()
                      for verb in verbs if verb in VERBS]
        self.fields, self.words = set(), set()
        collect(document, self.fields, self.words)
        self.fields |= NOT_FIELDS
        self.rules = {row[key].lower() for row in rules for key in ("name", "rule") if row.get(key)}
        self.examples = {row["name"] for row in examples}
        self.groups = {row["group"] for row in examples}

    def route(self, verb, path):
        elided = path.startswith("…") or not verb
        asked = segments(path.lstrip("…"))
        for known_verb, known in self.paths:
            if verb and known_verb != verb.lower():
                continue
            tail = known[len(known) - len(asked):] if elided else known
            if len(tail) == len(asked) and all(same(a, b) for a, b in zip(tail, asked)):
                return True
        return False


def segments(path):
    parts = [part for part in path.split("?")[0].split("/") if part]
    return parts[1:] if parts[:1] == ["api"] else parts


def same(known, asked):
    return known == asked or known.startswith("{") or re.fullmatch(r"[<{].*[>}]", asked) is not None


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
BARE = re.compile(r"^[a-z][A-Za-z_]*$")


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
    for line, heading, token, before in names(text):
        route = ROUTE.match(token)
        if route:
            verb, path = route.groups()
            bare = "/" + "/".join(segments(path.lstrip("…")))
            query = urllib.parse.parse_qs(path.partition("?")[2])
            if bare not in NOT_ROUTES and not studio.route(verb, path):
                yield line, "route", token
            elif segments(path)[-1:] == ["examples"]:
                for asked, known in (("name", studio.examples), ("group", studio.groups)):
                    for word in query.get(asked, []):
                        if not word.startswith("<") and word not in known:
                            yield line, "example", word
            for word in query.get("rule", []):
                if not word.startswith("<") and word.lower() not in studio.rules:
                    yield line, "rule", word
            continue
        if re.search(r"\bexample\s+$", before, re.IGNORECASE):
            if token not in studio.examples:
                yield line, "example", token
        elif token in skills:
            continue
        elif heading == "Checks":
            if token.lower() not in studio.rules and token not in studio.fields:
                yield line, "rule", token
        else:
            keys = [a or b for a, b in KEY.findall(token)]
            # A bare word may be a value as well as a field, so a sentence of the API stating it is enough.
            if CAMEL.match(token) or (heading == "State it" and BARE.match(token) and token not in studio.words):
                keys.append(token)
            for key in keys:
                if key not in studio.fields:
                    yield line, "field", key


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("folder", nargs="?", default=".claude/skills")
    ask.add_argument("--studio", default=os.environ.get("PGM_STUDIO_API"))
    args = ask.parse_args()
    if not args.studio:
        sys.exit("no studio: give --studio or set PGM_STUDIO_API")

    studio = Studio(read(args.studio, "/openapi/v1.json"), read(args.studio, "/rules"),
                    read(args.studio, "/examples"))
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
