#!/usr/bin/env python3
"""Updates the data of the page "Map overview": `tools/check/overview.py PAGE.html OUT [mode/name ...]`.
OUT receives index.html and new or named maps' pictures under img/. Sentences come from maps/SENTENCES.tsv.
A map whose spec folder holds the large render of its map.png also gets it under img/large/. Needs Pillow."""
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
PAGE = "https://claude.ai/artifact/YWftDqNPG6yqikgMxfoffT"
BLOCK = re.compile(r'(<script type="application/json" id="data">)(.*?)(</script>)', re.S)


def added_times():
    """When each map.xml was first committed, keyed by mode/name."""
    log = subprocess.run(
        ["git", "log", "--diff-filter=A", "--format=@%ct", "--name-only", "--", "maps/*/*/map.xml"],
        cwd=ROOT, capture_output=True, text=True, check=True).stdout
    times, time = {}, 0
    for line in log.splitlines():
        if line.startswith("@"):
            time = int(line[1:])
        elif line:
            times[line.split("/", 1)[1].rsplit("/", 1)[0]] = time
    return times


def sentences():
    lines = (ROOT / "maps/SENTENCES.tsv").read_text(encoding="utf-8").splitlines()
    return dict(line.split("\t", 1) for line in lines if line)


def gamemodes(xml_path):
    """What a map is played for: the studio's rule (PgmStudio.Vocabulary.Gamemodes.From) read off the objective
    modules, plus the declared modes no module implies."""
    root = ElementTree.fromstring(xml_path.read_text(encoding="utf-8-sig").encode())

    def goals(container, item, show="true"):
        for block in root.iter(container):
            stack = [(block, block.get("show", show))]
            while stack:
                element, shown = stack.pop()
                for child in element:
                    stated = child.get("show", shown)
                    if child.tag == item and stated != "false":
                        yield child
                    stack.append((child, stated))

    has = lambda tag: root.find(f".//{tag}") is not None
    modes = []
    if next(goals("wools", "wool"), None) is not None:
        modes.append("ctw")
    if next(goals("destroyables", "destroyable"), None) is not None:
        modes.append("dtm")
    if has("cores/core") or has("cores/cores"):
        modes.append("dtc")
    if has("control-points"):
        modes.append("cp")
    elif has("king"):
        modes.append("koth")
    if has("flags"):
        modes.append("ctf")
    if any((e.text or "0").strip() != "0" for tag in ("kills", "deaths") for e in root.findall(f"score/{tag}")):
        modes.append("tdm")
    modes += [tag for tag in ("blitz", "rage") if has(tag)]
    declared = {(e.text or "").strip().lower() for e in root.findall("gamemode")}
    return modes + sorted(declared & {"ad", "arcade", "ffa", "kotf", "payload", "scorebox"})


def large_renders():
    """The large render of each map's picture, where the spec that built the map keeps one."""
    table = (ROOT / "maps/INDEX.md").read_text(encoding="utf-8")
    renders = {}
    for key, built_by in re.findall(r"^\| `([^`]+)` \| `([^`]+)` \|", table, re.M):
        render = ROOT / "specs" / built_by / f"{built_by}.png"
        if render.exists() and (ROOT / "maps" / key / "map.png").exists():
            renders[key] = render
    return renders


def cropped(picture, width, height):
    """The picture cut about its middle to the given proportions."""
    wide = min(picture.width, round(picture.height * width / height))
    tall = min(picture.height, round(picture.width * height / width))
    left, top = (picture.width - wide) // 2, (picture.height - tall) // 2
    return picture.crop((left, top, left + wide, top + tall))


def same_view(render, picture):
    """Whether the render still shows what map.png shows; a spec folder can hold an older one. The two share
    their width, and a wide render covers the middle band of map.png only."""
    small = Image.open(picture).convert("RGB")
    large = Image.open(render).convert("RGB")
    height = min(small.height, round(large.height * small.width / large.width))
    shrunk = cropped(large.resize((small.width, round(large.height * small.width / large.width)), Image.LANCZOS),
                     small.width, height)
    band = cropped(small, small.width, height)
    return sum(ImageStat.Stat(ImageChops.difference(band, shrunk)).mean) / 3 < 12


def same_shape(render, picture):
    a, b = Image.open(render), Image.open(picture)
    return abs(a.width / a.height - b.width / b.height) < 0.02


def labels(entries):
    """The name to copy: the map's name, with its folder where two maps share it."""
    names = [entry["n"] for entry in entries]
    for entry in entries:
        shared = names.count(entry["n"]) > 1
        entry["c"] = f'{entry["n"]} ({entry["m"]}/{entry["f"]})' if shared else entry["n"]


def main(page_path, out_path, *refresh):
    html = Path(page_path).read_text(encoding="utf-8")
    known = {f'{e["m"]}/{e["f"]}': e for e in json.loads(BLOCK.search(html).group(2))}
    times, said, renders = added_times(), sentences(), large_renders()
    out, entries, pictures, unsaid = Path(out_path), [], [], []
    (out / "img/large").mkdir(parents=True, exist_ok=True)

    for xml_path in sorted(ROOT.glob("maps/*/*/map.xml")):
        folder = xml_path.parent
        mode, name = folder.parent.name, folder.name
        key = f"{mode}/{name}"
        entry = known.get(key)
        new = entry is None
        if new:
            xml = xml_path.read_text(encoding="utf-8-sig")
            title = re.search(r"<name>(.*?)</name>", xml).group(1)
            created = re.search(r"<created>(.*?)</created>", xml)
            entry = {"m": mode, "f": name, "n": title, "i": None, "k": None,
                     "d": created.group(1) if created else None, "s": "created"}
        picture = folder / "map.png"
        render = renders.get(key)
        if render and not same_view(render, picture):
            render = None
        if picture.exists() and (new or not entry["i"] or key in refresh):
            entry["i"] = f"img/{mode}__{name}.png"
            if render and same_shape(render, picture):
                card = cropped(Image.open(render).convert("RGB"), 870, 738)
                card.resize((870, 738), Image.LANCZOS).save(out / entry["i"], optimize=True)
            else:
                shutil.copyfile(picture, out / entry["i"])
            pictures.append(entry["i"])
            entry.pop("b", None)
        if render and not entry.get("b"):
            entry["b"] = f"img/large/{mode}__{name}.jpg"
            Image.open(render).convert("RGB").save(out / entry["b"], quality=90)
            pictures.append(entry["b"])
        if new:
            entry["t"] = times.get(key, 0)
        entry["g"] = gamemodes(xml_path)
        entry["z"] = said.get(key)
        if not entry["z"] and (entry["d"] or "") >= "2026-12-18":
            unsaid.append(key)
        entries.append(entry)

    labels(entries)
    data = json.dumps(entries, ensure_ascii=False).replace("</", "<\\/")
    (out / "index.html").write_text(BLOCK.sub(lambda m: m.group(1) + data + m.group(3), html), encoding="utf-8")
    added = sorted({f'{e["m"]}/{e["f"]}' for e in entries} - set(known))
    print(f"{len(entries)} maps, {len(added)} new: {' '.join(added)}")
    print(f"pictures to publish to {PAGE}: {' '.join(pictures) or 'none'}")
    print(f"without a sentence in maps/SENTENCES.tsv: {' '.join(unsaid) or 'none'}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
