#!/usr/bin/env python3
"""Match durations by class and game mode. Writes matches.csv, summary.csv, summary-by-source.csv."""
import csv, re, subprocess, collections, datetime, statistics, os
SRC = "/home/user/pgm-studio-mapgen/film/history/sources"
OUTC = "/home/user/OvercastCommunity"
def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())

# class table
table = {}
for row in csv.DictReader(open(f"{SRC}/output-comparison/maps-2025-2026.csv")):
    table[norm(row["name"])] = row

def table_mode(row):
    tokens = [t.lower() for t in re.split(r'[+/ ,]', row["gamemode"]) if t]
    if not tokens:
        tokens = [row["path"].split("/")[1].lower()] if row["path"].startswith("maps/") else []
    if tokens == ["ctw"]: return "ctw"
    if tokens and all(t in ("dtm", "dtc", "dtcm") for t in tokens): return "dtm/dtc"
    return "other"

# older maps: mode from the folder a map sits in in PublicMaps / CommunityMaps
older = {}
def folder_mode(folder):
    return {"ctw": "ctw", "dtcm": "dtm/dtc"}.get(folder, "other")
def add_older(name, folder, basis):
    older.setdefault(norm(name), (folder_mode(folder), basis))
    # first wins
for repo in ("PublicMaps", "CommunityMaps"):
    root = f"{OUTC}/{repo}"
    paths = subprocess.check_output(["git", "-C", root, "ls-tree", "-r", "HEAD", "--name-only"], text=True).splitlines()
    paths = [p.strip('"') for p in paths if p.endswith("/map.xml")]
    inp = "".join(f"HEAD:{p}\n" for p in paths)
    out = subprocess.run(["git", "-C", root, "cat-file", "--batch"], input=inp.encode(), capture_output=True).stdout
    pos = 0
    for p in paths:
        nl = out.index(b"\n", pos); hdr = out[pos:nl].split(); pos = nl + 1
        if hdr[-1] == b"missing":
            continue
        size = int(hdr[2]); blob = out[pos:pos+size].decode("utf8", "replace"); pos += size + 1
        folder = p.split("/")[0]
        m = re.search(r"<name>([^<]+)</name>", blob)
        if m: add_older(m.group(1), folder, f"{repo} folder {folder}/")
        add_older(p.split("/")[-2], folder, f"{repo} folder {folder}/")

def name_mode(name):
    low = name.lower()
    if re.search(r'\bctw\b', low): return "ctw"
    if re.search(r'\b(dtm|dtc|dtcm)\b', low): return "dtm/dtc"
    return None

def parse_len(s):
    t = 0
    for n, u in re.findall(r'(\d+)([hms])', s): t += int(n) * {"h": 3600, "m": 60, "s": 1}[u]
    return t
def parse_iso(s): return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc)

matches = []
for r in csv.DictReader(open(f"{SRC}/match-status/match-status-2026-06-01_2026-11-27.csv")):
    matches.append(dict(source="match_status", start=parse_iso(r["posted_utc"]), match_id=r["match_id"], map=r["map"],
                        dur=parse_len(r["length"]), part=int(r["participants"].split()[0])))
for r in csv.DictReader(open(f"{SRC}/match-status/api-matches-not-in-match-status.csv")):
    s, e = parse_iso(r["started_utc"]), parse_iso(r["ended_utc"])
    matches.append(dict(source="api_only", start=s, match_id=r["match_id"], map=r["map"],
                        dur=int((e - s).total_seconds()), part=int(r["participants"])))
assert len({m["match_id"] for m in matches}) == len(matches)
matches.sort(key=lambda m: (m["start"], m["match_id"]))

for m in matches:
    row = table.get(norm(m["map"]))
    if row and "a later match of the same name is not taken" in row["note"]:
        row = None
    if row:
        m["class"] = row["class"]; m["mode"] = table_mode(row); m["basis"] = "class table"; m["detail"] = row["gamemode"]
    else:
        m["class"] = "person_older"
        if norm(m["map"]) in older:
            m["mode"], m["basis"] = older[norm(m["map"])]; m["detail"] = ""
        elif name_mode(m["map"]):
            m["mode"], m["basis"] = name_mode(m["map"]), "map name token"; m["detail"] = ""
        else:
            m["mode"], m["basis"], m["detail"] = "unknown", "not found", ""

with open("matches.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date", "start_utc", "match_id", "source", "map", "gamemode", "gamemode_basis", "gamemode_detail", "duration_seconds", "participants", "class"])
    for m in matches:
        w.writerow([m["start"].date().isoformat(), m["start"].strftime("%Y-%m-%dT%H:%M:%SZ"), m["match_id"], m["source"], m["map"], m["mode"],
                    m["basis"], m["detail"], m["dur"], m["part"], m["class"]])

def pct(vals, p):
    v = sorted(vals); k = (len(v) - 1) * p / 100; lo = int(k); hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)
GROUP = {"studio_board": "studio boards", "model_other": "other model maps", "person": "people's maps",
         "person_with_studio": "people's maps", "person_older": "people's maps"}
def summarize(rows, key, fname):
    with open(fname, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["gamemode", "group"] + key + ["matches", "distinct_maps", "median_s", "q1_s", "q3_s", "p10_s", "p90_s", "max_s", "median_participants"])
        for mode in ("ctw", "dtm/dtc", "other", "unknown"):
            for grp in ("studio boards", "other model maps", "people's maps"):
                sub_keys = [()] if not key else sorted({(m["source"],) for m in rows})
                for sk in sub_keys:
                    sel = [m for m in rows if m["mode"] == mode and GROUP[m["class"]] == grp and (not key or (m["source"],) == sk)]
                    if not sel: continue
                    d = [m["dur"] for m in sel]
                    w.writerow([mode, grp] + list(sk) + [len(sel), len({norm(m["map"]) for m in sel}), round(pct(d, 50), 1), round(pct(d, 25), 1),
                               round(pct(d, 75), 1), round(pct(d, 10), 1), round(pct(d, 90), 1), max(d), statistics.median(m["part"] for m in sel)])
cut = datetime.datetime(2026, 6, 1, tzinfo=datetime.timezone.utc)
inwin = [m for m in matches if m["start"] >= cut]
summarize(inwin, [], "summary.csv")
summarize(inwin, ["source"], "summary-by-source.csv")
print(len(matches), len(inwin), collections.Counter(m["basis"] for m in matches), collections.Counter((m["class"]) for m in matches))
print(collections.Counter(m["mode"] for m in matches))
summarize([m for m in inwin if m["part"] >= 30], [], "summary-30plus-players.csv")
