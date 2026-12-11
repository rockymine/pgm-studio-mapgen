"""Which faces of each wool room meet the void, read from the built worlds.

A room is found from its map.xml (the room cuboid holding a wool's location, else the location alone) or, for a
pgmvox board written without one, from its board JSON's wool boxes and their turned copies. From each face of the
room the scan walks straight out, column by column, until it meets a void column: one with no block at y 2 or
above. A face is on the void when at least half of its columns meet the void within REACH blocks.

    python scan.py [--only name,...] [--out report.md]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))
from anvil import World  # noqa: E402

SERVER = "C:/Users/Michael Ganske/Desktop/Minecraft Build Server/BuildServer-1.8"
BOARDS = os.path.join(REPO, "freeform", "lib", "studies", "dtm-plot", "boards")
# pgmvox worlds on the build server written without a map.xml, and the board each was built from
BOARD_WORLDS = {"dtm-hybrid": "map-hybrid.json", "dtm-ctw": "map-ctw.json", "dtm-isles": "map-isles.json"}

REACH = 3          # a face is on the void when its columns meet the void within this many blocks: the wall and a step
WALK = 24          # how far a face is walked before it is called ground
VOID_FROM_Y = 2    # a column with nothing at or above this y is void (markers at y 0 and 1 are left out)
DIRS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


class Columns:
    """The top block of a column at or above VOID_FROM_Y, read straight from the chunk sections."""

    def __init__(self, world: World):
        self.world = world
        self.cache: dict[tuple[int, int], int | None] = {}

    def top(self, x: int, z: int) -> int | None:
        key = (x, z)
        if key in self.cache:
            return self.cache[key]
        level = self.world._chunks.get((x >> 4, z >> 4))
        found = None
        if level is not None:
            column = ((z & 15) << 4) | (x & 15)
            for section in sorted(level.get("Sections") or (), key=lambda s: -s.get("Y", 0)):
                blocks = section.get("Blocks")
                if blocks is None:
                    continue
                base = section.get("Y", 0) << 4
                add = section.get("Add")
                for ly in range(15, -1, -1):
                    y = base + ly
                    if y < VOID_FROM_Y:
                        break
                    index = (ly << 8) | column
                    block = blocks[index]
                    if not block and add is not None:
                        a = add[index >> 1]
                        block = (a >> 4) if (index & 1) else (a & 0x0F)
                    if block:
                        found = y
                        break
                if found is not None:
                    break
        self.cache[key] = found
        return found


def face_reading(cols: Columns, rect, floor_y: int, face: str):
    """For one face: per column of its span, the distance to the first void column (None past WALK)."""
    x0, x1, z0, z1 = rect
    dx, dz = DIRS[face]
    if face in "NS":
        span = [(x, z0 - 1 if face == "N" else z1 + 1) for x in range(x0, x1 + 1)]
    else:
        span = [(x0 - 1 if face == "W" else x1 + 1, z) for z in range(z0, z1 + 1)]
    out = []
    for sx, sz in span:
        hit = None
        for d in range(0, WALK):
            if cols.top(sx + dx * d, sz + dz * d) is None:
                hit = d + 1
                break
        out.append(hit)
    on_void = sum(1 for d in out if d is not None and d <= REACH)
    share = on_void / len(out)
    near = sorted(d for d in out if d is not None)
    median = near[len(near) // 2] if len(near) * 2 >= len(out) else None
    kind = "void" if share >= 0.5 else ("part" if share >= 0.2 else "ground")
    anywhere = near[len(near) // 2] if near else None
    return {"kind": kind, "share": round(share, 2), "median": median, "anywhere": anywhere}


def read_room(cols: Columns, rect, floor_y: int):
    faces = {f: face_reading(cols, rect, floor_y, f) for f in DIRS}
    void = sum(1 for r in faces.values() if r["kind"] == "void")
    return faces, void


# ---- rooms from a map.xml ----------------------------------------------------------------------------------

def _xyz(text):
    parts = [float(p) for p in re.split(r"\s*,\s*", text.strip())]
    return parts if len(parts) == 3 else None


def rooms_from_xml(xml_path: str):
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError as error:
        return None, f"xml does not parse: {error}"
    cuboids = []
    for el in root.iter("cuboid"):
        lo, hi = el.get("min"), el.get("max")
        if not lo or not hi:
            continue
        a, b = _xyz(lo), _xyz(hi)
        if not a or not b:
            continue
        cuboids.append((el.get("id") or "", [min(a[i], b[i]) for i in range(3)], [max(a[i], b[i]) for i in range(3)]))
    # a rectangle is a cuboid over every height
    for el in root.iter("rectangle"):
        lo, hi = el.get("min"), el.get("max")
        if not lo or not hi:
            continue
        a = [float(p) for p in lo.split(",")]
        b = [float(p) for p in hi.split(",")]
        if len(a) != 2 or len(b) != 2:
            continue
        cuboids.append((el.get("id") or "", [min(a[0], b[0]), -999, min(a[1], b[1])], [max(a[0], b[0]), 999, max(a[1], b[1])]))
    rooms, seen = [], set()
    for wool in root.iter("wool"):
        loc = wool.get("location")
        if not loc:
            continue
        p = _xyz(loc)
        if not p:
            continue
        x, y, z = int(p[0] // 1), int(p[1] // 1), int(p[2] // 1)
        holding = [c for c in cuboids
                   if c[1][0] <= x + 0.5 <= c[2][0] and c[1][2] <= z + 0.5 <= c[2][2] and c[1][1] - 3 <= y <= c[2][1] + 3
                   and (c[2][0] - c[1][0]) <= 40 and (c[2][2] - c[1][2]) <= 40]
        roomish = ([c for c in holding if "room" in c[0].lower()]
                   or [c for c in holding if "wool" in c[0].lower() and "spawn" not in c[0].lower()]
                   or [c for c in holding if "spawn" not in c[0].lower() and "build" not in c[0].lower()])
        if roomish:
            name, lo, hi = min(roomish, key=lambda c: (c[2][0] - c[1][0]) * (c[2][2] - c[1][2]))
            rect = (int(lo[0]), int(hi[0]) - 1, int(lo[2]), int(hi[2]) - 1)
            source = f"cuboid {name or '(no id)'}"
        else:
            rect = (x, x, z, z)
            source = "wool location only"
        if (rect, y) in seen:
            continue
        seen.add((rect, y))
        rooms.append({"wool": wool.get("color") or wool.get("id") or "?", "team": wool.get("team") or wool.get("owner") or "",
                      "rect": rect, "floor": y - 1, "source": source, "stated": None})
    return rooms, None


# ---- rooms from a board JSON -------------------------------------------------------------------------------

def _footprint(at, size, turn):
    w, d = size[0], size[1]
    if turn % 180 == 90:
        w, d = d, w
    x0 = round(at[0] - (w - 1) / 2)
    z0 = round(at[1] - (d - 1) / 2)
    return (x0, x0 + w - 1, z0, z0 + d - 1)


def rooms_from_board(board_path: str):
    board = json.load(open(board_path, encoding="utf-8"))
    rooms = []
    for box in board.get("boxes", []):
        wool = box.get("wool")
        if not wool:
            continue
        x0, x1, z0, z1 = _footprint(box["at"], box["size"], box.get("turn", 0))
        stated = sum(1 for v in (box.get("faces") or {}).values() if v == "void")
        rooms.append({"wool": wool.get("color", "?"), "team": "drawn half", "rect": (x0, x1, z0, z1),
                      "floor": box["floor"], "source": f"board box '{box['name']}'", "stated": stated})
        # the turned copy round (-0.5, -0.5)
        rooms.append({"wool": wool.get("image", "?"), "team": "turned half", "rect": (-1 - x1, -1 - x0, -1 - z1, -1 - z0),
                      "floor": box["floor"], "source": f"board box '{box['name']}', turned", "stated": stated})
    return rooms


# ---- the worlds ---------------------------------------------------------------------------------------------

def targets():
    out = []
    maps = os.path.join(REPO, "maps")
    for mode in sorted(os.listdir(maps)):
        mode_dir = os.path.join(maps, mode)
        if not os.path.isdir(mode_dir):
            continue
        for name in sorted(os.listdir(mode_dir)):
            d = os.path.join(mode_dir, name)
            xml = os.path.join(d, "map.xml")
            if os.path.isfile(xml) and os.path.isdir(os.path.join(d, "region")):
                if "<wool" in open(xml, encoding="utf-8", errors="replace").read():
                    out.append({"label": f"{mode}/{name}", "region": os.path.join(d, "region"), "xml": xml})
    repo_names = {t["label"].split("/")[1] for t in out}
    # agent worlds on the build server that the repository does not hold
    try:
        registry = open(os.path.join(SERVER, "plugins", "BuildLog", "maps.yml"), encoding="utf-8").read()
    except OSError:
        registry = ""
    authors = dict(re.findall(r"^  ([^\s:][^:]*):\s*\n    author:\s*(.+)$", registry, re.M))
    for name, author in sorted(authors.items()):
        if not re.search(r"claude|agent", author, re.I) or name.endswith("-stages") or name in repo_names:
            continue
        d = os.path.join(SERVER, name)
        xml = os.path.join(d, "map.xml")
        if name in BOARD_WORLDS:
            out.append({"label": f"server/{name}", "region": os.path.join(d, "region"),
                        "board": os.path.join(BOARDS, BOARD_WORLDS[name])})
        elif os.path.isfile(xml) and "<wool" in open(xml, encoding="utf-8", errors="replace").read():
            out.append({"label": f"server/{name}", "region": os.path.join(d, "region"), "xml": xml})
    return out


def scan(target):
    if "xml" in target:
        rooms, error = rooms_from_xml(target["xml"])
        if error:
            return target["label"], [], error
    else:
        rooms = rooms_from_board(target["board"])
    if not rooms:
        return target["label"], [], "no wool with a location"
    cols = Columns(World(target["region"]))
    for room in rooms:
        room["faces"], room["void"] = read_room(cols, room["rect"], room["floor"])
    return target["label"], rooms, None


def verdict(void):
    return {0: "ground on every side", 1: "one face on void"}.get(void, f"{void} faces on void")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="")
    parser.add_argument("--out", default=os.path.join(HERE, "report.md"))
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    todo = targets()
    if args.only:
        keep = set(args.only.split(","))
        todo = [t for t in todo if t["label"] in keep or t["label"].split("/")[-1] in keep]
    results = []
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for label, rooms, error in pool.map(scan, todo):
            results.append((label, rooms, error))
            worst = min((r["void"] for r in rooms), default=None)
            print(f"{label}: {error or f'{len(rooms)} rooms, fewest void faces {worst}'}", flush=True)
    write_report(results, args.out)


def face_text(f):
    r = f
    if r["kind"] == "void":
        return f"void {r['median']}"
    if r["kind"] == "part":
        return f"part {int(r['share'] * 100)}%"
    return f"ground, void {r['anywhere']}" if r["anywhere"] else f"ground past {WALK}"


def write_report(results, path):
    rows, errors = [], []
    for label, rooms, error in results:
        if error:
            errors.append((label, error))
        for r in rooms:
            rows.append((label, r))
    rows.sort(key=lambda lr: (lr[1]["void"], lr[0]))
    count = {}
    for _, r in rows:
        count[r["void"]] = count.get(r["void"], 0) + 1
    maps_by = {}
    for label, r in rows:
        maps_by.setdefault(r["void"], set()).add(label)
    lines = ["# Wool rooms and the void", "",
             f"{len(rows)} wool rooms on {len({l for l, _ in rows})} worlds. A face is on the void when half its columns "
             f"meet a void column (nothing at y {VOID_FROM_Y} or above) within {REACH} blocks, walking straight out "
             "from the room. The number after void is the median distance.", "",
             "| void faces | rooms | worlds |", "|---|---|---|"]
    for k in sorted(count):
        lines.append(f"| {k} | {count[k]} | {len(maps_by[k])} |")
    lines += ["", "| world | wool | team | room x | room z | floor y | N | E | S | W | void faces | stated | from |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, r in rows:
        x0, x1, z0, z1 = r["rect"]
        f = r["faces"]
        lines.append(f"| {label} | {r['wool']} | {r['team']} | {x0}..{x1} | {z0}..{z1} | {r['floor']} | "
                     f"{face_text(f['N'])} | {face_text(f['E'])} | {face_text(f['S'])} | {face_text(f['W'])} | "
                     f"**{r['void']}** | {'' if r['stated'] is None else r['stated']} | {r['source']} |")
    if errors:
        lines += ["", "## Not read", ""] + [f"- {label}: {error}" for label, error in errors]
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
