#!/usr/bin/env python3
"""Bring the data of the published page "Map-Übersicht" up to date with the maps in this repository.

    python3 tools/overview.py PAGE.html OUT [mode/name ...]

PAGE.html is the page's current index.html. OUT receives the new index.html and, under img/, the
map.png of every map that is new to the page, or had no picture, or is named on the command line.
Only the page's data block changes. Sentences come from maps/SENTENCES.tsv.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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


def labels(entries):
    """The name to copy: the map's name, with its folder where two maps share it."""
    names = [entry["n"] for entry in entries]
    for entry in entries:
        shared = names.count(entry["n"]) > 1
        entry["c"] = f'{entry["n"]} ({entry["m"]}/{entry["f"]})' if shared else entry["n"]


def main(page_path, out_path, *refresh):
    html = Path(page_path).read_text(encoding="utf-8")
    known = {f'{e["m"]}/{e["f"]}': e for e in json.loads(BLOCK.search(html).group(2))}
    times, said = added_times(), sentences()
    out, entries, pictures, unsaid = Path(out_path), [], [], []
    (out / "img").mkdir(parents=True, exist_ok=True)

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
        if picture.exists() and (new or not entry["i"] or key in refresh):
            entry["i"], entry["k"] = f"img/{mode}__{name}.png", "Übersicht"
            shutil.copyfile(picture, out / entry["i"])
            pictures.append(entry["i"])
        entry["t"] = times.get(key, 0)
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
