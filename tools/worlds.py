#!/usr/bin/env python3
"""Where a map's world is, `maps/<mode>/<name>/`, as named in `maps/INDEX.md`.
`tools/worlds.py of <slug or folder>` answers its world; `tools/worlds.py place <map.xml>` the folder a new one takes."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORLDS = os.path.join(ROOT, "maps")
INDEX = os.path.join(WORLDS, "INDEX.md")
HEADER = """# Maps

Every world built in this repository: one folder per world holding `map.xml`, `level.dat` and `region/`, under the
game-mode folder `OvercastCommunity/CommunityMaps` files it in (`ctw`, `dtcm`, `koth`, `tdm`, `arcade`, `mixed` and the
rest), named for the map. Copy a folder out and a server
loads it. **Built by** is the studio slug or the freeform folder that builds the world, and **source** is where
its spec or scripts are. `tools/worlds.py` reads and extends this table; `tools/check/maps-check.py` gates it.

| World | Built by | Source |
|---|---|---|
"""


def snake(name):
    """A map's name as a folder name: lower case, every run of other characters one underscore."""
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


MODES = ("ctw", "dtcm", "ctf", "kotf", "koth", "tdm", "ffa", "blitz", "scorebox", "arcade", "touchdown", "bridge",
         "5cp", "mixed", "other")
MODIFIERS = {"rage", "ad"}                                  # a tag that changes how a mode plays, not which mode
TAGGED = {"ctw": "ctw", "dtm": "dtcm", "dtc": "dtcm", "ctf": "ctf", "kotf": "kotf", "koth": "koth"}
NEEDS = {"ctw": r"<wools", "dtcm": r"<destroyables|<cores", "ctf": r"<flags", "kotf": r"<flags",
         "koth": r"<hills|<control-points"}


def bucket(map_xml):
    """The game-mode folder a map.xml is filed under: `arcade` and `blitz` by the author's tag, else by its objectives
    (two modes make `mixed`), else by its tag, its scoring or `other`."""
    tags = {t.lower() for t in re.findall(r"<gamemode>\s*([^<\s]+)\s*</gamemode>", map_xml)} - MODIFIERS
    if "arcade" in tags:
        return "arcade"
    if tags & {"blitz", "br"}:
        return "blitz"
    claimed = {TAGGED[t] for t in tags if t in TAGGED and re.search(NEEDS[TAGGED[t]], map_xml)}
    shown = {m for m in ("ctw", "dtcm", "koth") if re.search(NEEDS[m], map_xml)}
    if re.search(NEEDS["ctf"], map_xml):
        shown.add("ctf" if "<score" in map_xml else "kotf")
    objective = claimed or shown or {TAGGED[t] for t in tags if t in TAGGED}
    if len(objective) > 1:
        return "mixed"
    if objective:
        return objective.pop()
    for mode in ("tdm", "scorebox", "ffa", "touchdown", "bridge", "5cp"):
        if mode in tags:
            return mode
    if tags:
        return "other"
    if "<blitz" in map_xml:
        return "blitz"
    if "<players" in map_xml:
        return "ffa"
    return "tdm" if "<score" in map_xml else "other"


def rows():
    """The index as (world, built_by, source) triples, world relative to `maps/`."""
    if not os.path.isfile(INDEX):
        return []
    found = []
    for line in open(INDEX, encoding="utf-8"):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 3:
            continue
        world, built_by = cells[0].strip("`"), cells[1].strip("`")
        if "/" in world and not world.startswith("-"):
            source = "" if cells[2] == "—" else cells[2]
            if re.fullmatch(r"`[^`]*`", source):
                source = source[1:-1]                      # a cell with a remark after the path is kept whole
            found.append((world, built_by, source))
    return found


def _key(built_by):
    """A slug or folder as the index names it: a slug stays a slug, a folder is made relative to the repository."""
    if os.path.isabs(built_by) or os.sep in built_by.rstrip(os.sep):
        return os.path.relpath(os.path.abspath(built_by), ROOT)
    return built_by


def of(built_by):
    """The absolute world folder `built_by` writes to, or None where the index names none."""
    key = _key(built_by)
    for world, named, _ in rows():
        if named == key:
            return os.path.join(WORLDS, world)
    return None


def place(map_xml):
    """`<mode>/<name>` for a world with this map.xml text, or None where the map states no name."""
    name = re.search(r"<name>([^<]+)</name>", map_xml)
    return f"{bucket(map_xml)}/{snake(name.group(1))}" if name else None


def register(world, built_by, source):
    """Add a world to the index, refusing a folder another slug holds."""
    key = _key(built_by)
    taken = {named: held for held, named, _ in rows()}
    for held, named, _ in rows():
        if held == world and named != key:
            raise SystemExit(f"maps/{world} is {named}'s world; name this one another way (--world <name>)")
    if taken.get(key) == world:
        return
    entries = [row for row in rows() if row[1] != key] + [(world, key, source)]
    write(entries)


def write(entries):
    with open(INDEX, "w", encoding="utf-8") as handle:
        handle.write(HEADER)
        for world, built_by, source in sorted(entries):
            cell = source if "`" in source else f"`{source}`" if source else "—"
            handle.write(f"| `{world}` | `{built_by}` | {cell} |\n")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "of":
        found = of(sys.argv[2])
        if found is None:
            raise SystemExit(f"no world in maps/INDEX.md for {sys.argv[2]}")
        print(found)
    elif len(sys.argv) == 3 and sys.argv[1] == "place":
        print(place(open(sys.argv[2], encoding="utf-8").read()) or "")
    else:
        raise SystemExit(__doc__)
