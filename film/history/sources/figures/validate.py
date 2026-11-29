#!/usr/bin/env python3
"""Checks every CSV in this folder: no duplicate keys, and the totals the READMEs state equal the files."""
import csv, os, collections
here = os.path.dirname(os.path.abspath(__file__))
def rows(p): return list(csv.DictReader(open(os.path.join(here, p))))
def unique(rs, *cols, name):
    keys = [tuple(r[c] for c in cols) for r in rs]; assert len(keys) == len(set(keys)), f"duplicate key in {name}"

# activity
long_, wide = rows("activity/commits-by-week.csv"), rows("activity/commits-by-week-wide.csv")
unique(long_, "week_start", "repo", name="commits-by-week"); unique(wide, "week_start", name="wide")
per = collections.Counter()
for r in long_: per[r["repo"]] += int(r["commits"])
assert per == {"CTW-Layout-Generator": 5, "MinecraftLayoutEditor": 135, "ctwanalysis": 773, "pgm-map-studio": 166,
               "pgm-studio": 2856, "pgm-studio-mapgen": 1076, "pgm-studio-mobile": 3}, per
assert sum(per.values()) == 5014 == sum(int(r["total"]) for r in wide) and len(wide) == 62
for r in wide:
    assert int(r["total"]) == sum(int(v) for k, v in r.items() if k not in ("week_start", "total"))
# durations
ms = rows("durations/matches.csv"); unique(ms, "match_id", name="matches")
assert len(ms) == 41872 + 388 == 42260
assert collections.Counter(r["source"] for r in ms) == {"match_status": 41872, "api_only": 388}
inwin = [r for r in ms if r["date"] >= "2026-06-01"]; assert len(inwin) == 42216
s = rows("durations/summary.csv"); unique(s, "gamemode", "group", name="summary")
assert sum(int(r["matches"]) for r in s) == len(inwin)
assert sum(int(r["matches"]) for r in rows("durations/summary-by-source.csv")) == len(inwin)
# models
bs = rows("models/boards-by-model.csv"); unique(bs, "path", name="boards-by-model"); assert len(bs) == 284
sm = rows("models/summary.csv"); tot = sm[-1]; assert tot["model"] == "total"
assert sum(int(r["boards_built"]) for r in sm[:-1]) == 284 == int(tot["boards_built"])
assert sum(1 for r in bs if r["played"] == "yes") == 46 == int(tot["boards_played_on_public_servers"])
assert sum(int(r["matches"]) for r in bs) == 63 == int(tot["matches"])
assert sum(1 for r in bs if r["model"] == "unknown") == 23
# generator
g = rows("generator/composer-commits-by-week.csv"); unique(g, "week_start", name="composer")
assert sum(int(r["composer_code_commits"]) for r in g) == 208 and sum(int(r["fingerprint_rerecords"]) for r in g) == 24
assert sum(int(r["studio_commits_non_merge"]) for r in g) == 2384
print("all checks pass")
