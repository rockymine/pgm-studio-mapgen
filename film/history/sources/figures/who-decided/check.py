#!/usr/bin/env python3
"""Checks matrix.json: every map has the seven cells, only allowed codes, then prints counts."""
import json, os, sys
from collections import Counter

here = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(here, "matrix.json"), encoding="utf-8"))
DECISIONS = data["decisions"]
DECIDERS, EXECUTORS = {"P", "M", "A"}, {"st", "br", "ms", "ha"}
errors = []
count = Counter()
for entry in data["maps"]:
    label = f'{entry["n"]} {entry["name"]}'
    if set(entry["cells"]) != set(DECISIONS):
        errors.append(f"{label}: cells {sorted(entry['cells'])} != decisions")
    if len(entry["note"].split()) > 12:
        errors.append(f"{label}: note over 12 words")
    for decision in DECISIONS:
        cell = entry["cells"].get(decision)
        if cell is None:
            continue
        where = f"{label}/{decision}"
        if not cell.get("text"):
            errors.append(f"{where}: no text")
        if not set(cell["deciders"]) <= DECIDERS or len(set(cell["deciders"])) != len(cell["deciders"]):
            errors.append(f"{where}: bad deciders {cell['deciders']}")
        if not set(cell["executors"]) <= EXECUTORS:
            errors.append(f"{where}: bad executors {cell['executors']}")
        if cell.get("none") and (cell["deciders"] or cell["executors"] or cell["unknown"]):
            errors.append(f"{where}: none cell not empty")
        if not cell["deciders"] and not cell.get("none") and not cell["unknown"]:
            errors.append(f"{where}: no decider, not unknown, not none")
        if cell.get("none"):
            count["none"] += 1
        elif cell["unknown"] and not cell["deciders"]:
            count["unknown"] += 1
        else:
            count[cell["deciders"][0]] += 1
        if cell["unknown"] and cell["deciders"]:
            count["partly unknown (counted by first decider)"] += 1
if errors:
    print("\n".join(errors))
    sys.exit(1)
total = len(data["maps"]) * len(DECISIONS)
print(f'{len(data["maps"])} maps x {len(DECISIONS)} decisions = {total} cells')
for key in ("P", "M", "A", "unknown", "none"):
    print(f"first decider {key}: {count[key]}")
print(f'partly unknown, counted by first decider: {count["partly unknown (counted by first decider)"]}')
assert sum(count[k] for k in ("P", "M", "A", "unknown", "none")) == total
for decision in DECISIONS:
    column = Counter()
    for entry in data["maps"]:
        cell = entry["cells"][decision]
        column["none" if cell.get("none") else "unknown" if not cell["deciders"] else cell["deciders"][0]] += 1
    print(f"  {decision:11}", dict(column))
