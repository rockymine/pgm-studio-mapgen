#!/usr/bin/env python3
"""Which model built each studio board. Reads the record; infers nothing from style.

Inputs (all read-only): sources/output-comparison/maps-2025-2026.csv (studio_board rows), BOARDS-BUILT.md, maps/INDEX.md,
the git history of this repository (all remote branches except mappies-film). Writes boards-by-model.csv and summary.csv.
Run from anywhere:  python3 boards_by_model.py
"""
import csv, re, subprocess, collections, json, os
REPO = "/home/user/pgm-studio-mapgen"
SRC = f"{REPO}/film/history/sources"
OUT = os.path.dirname(os.path.abspath(__file__))
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def git(*args):
    return subprocess.check_output(["git", "-C", REPO, *args], text=True)
refs = [r for r in git("for-each-ref", "--format=%(refname)", "refs/remotes").split()
        if not r.endswith("/HEAD") and not r.endswith("/mappies-film")]

# ---- the model names as the record writes them -> display form
def display(raw):
    r = raw.strip()
    table = {"Opus 5": "Claude Opus 5", "Opus 5.5": "Claude Opus 5.5", "Opus": "Claude Opus (version not stated)",
             "Sonnet": "Claude Sonnet (version not stated)", "Sonnet 4.5": "Claude Sonnet 4.5", "Sonnet 5": "Claude Sonnet 5",
             "Sonnet 5.5": "Claude Sonnet 5.5", "Haiku": "Claude Haiku (version not stated)", "Haiku 4.5": "Claude Haiku 4.5",
             "Fable": "Claude Fable (version not stated)", "Fable 5": "Claude Fable 5", "Fable 5.1": "Claude Fable 5.1", "Grok": "Grok"}
    return table.get(r)
MODEL = re.compile(r"(Opus 5\.5|Opus 5|Opus|Sonnet 5\.5|Sonnet 5|Sonnet 4\.5|Sonnet|Haiku 4\.5|Haiku|Fable 5\.1|Fable 5|Fable|Grok)")

# ---- the class table
boards = [r for r in csv.DictReader(open(f"{SRC}/output-comparison/maps-2025-2026.csv")) if r["class"] == "studio_board"]

# ---- maps/INDEX.md: world -> (board, source)
index = {}
for line in open(f"{REPO}/maps/INDEX.md"):
    m = re.match(r"\| `([^`]+)` \| `([^`]+)` \| `?([^`|]+)`? \|", line)
    if m: index[m.group(1)] = (m.group(2), m.group(3).strip())

# ---- BOARDS-BUILT.md: table rows with an author/model column, and every backticked token with its section heading
rows, mentions = [], collections.defaultdict(list)
head, hdr = "", None
for number, line in enumerate(open(f"{REPO}/BOARDS-BUILT.md").read().split("\n"), 1):
    if line.startswith("#"):
        head, hdr = line.lstrip("# ").strip(), None; continue
    for token in re.findall(r"`([^`]+)`", line):
        mentions[norm(token)].append((head, number))
    if line.startswith("|") and not line.startswith("|---"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] in ("Folder", "Board", "World"): hdr = cells; continue
        if hdr is None: continue
        cell = dict(zip(hdr, cells)); author = cell.get("Author") or cell.get("Model") or ""
        for token in re.findall(r"`([^`]+)`", cells[0]):
            rows.append((norm(token), head, number, author))
rows_by_key = collections.defaultdict(list)
for key, h, n, a in rows: rows_by_key[key].append((h, n, a))

# ---- single-board commits: the earliest commit whose subject begins with the board's name
def subject_commit(name):
    pattern = r"^(Trial board [0-9]+: )?" + re.escape(name) + r"( \([A-Za-z ]+\))?( |:|,)"
    out = git("log", "--format=%H|%at|%s|%(trailers:key=Co-Authored-By,valueonly,separator=;)", "--regexp-ignore-case",
              "-E", f"--grep={pattern}", *refs).strip().splitlines()
    out = [l.split("|", 3) for l in out if l.count("|") >= 3]
    out = [o for o in out if re.match(pattern, o[2], re.I)]
    out.sort(key=lambda o: int(o[1]))
    return out[0] if out else None

# ---- evidence stated in prose that no table row carries (document, claim)
MANUAL = {
    "ctw/thornwake/map.xml": ("Claude Opus 5", "inferred by count: research/03-maps-and-models.md (line 26) says eleven of the fifteen first boards are Opus 5 and four Haiku 4.5; BOARDS-BUILT.md lists the other fourteen, ten Opus 5 and four Haiku 4.5, so the fifteenth, thornwake, is the eleventh", "inferred"),
    "ctw/viridian/map.xml": ("Claude Haiku 4.5", "BOARDS-BUILT.md line 31, section 'The first experiment': `hk1_viridian`, Author Haiku 4.5, 'draft of upstream viridian'; the map.xml credit reads 'haiku'", "stated"),
    "maps/dtcm/ashen_quarry": ("Claude Opus 5", "commit trailer of the commit that added it (Claude Opus 5 (1M context)); BOARDS-BUILT.md 'Hand-authored, before the trial runs' names no model", "stated"),
    "maps/ctw/clayclay_redux": ("Claude Opus 5", "commit 7a6c15c1 'ClayClay, traced from the world' trailer Claude Opus 5 (1M context); reports/clayclay-recreation-report.md is the agent's own account (research/03 §Era 1: Opus 5); BOARDS-BUILT.md 'Hand-authored' names no model", "stated"),
}
for fam, sl in (("Claude Opus (version not stated)", ["cinder-reach", "redwash-mesa", "brassmoor-works", "vinewatch-ruins", "tidewell-canals"]),
                ("Claude Sonnet (version not stated)", ["cinderfall", "tamarisk-wash", "hoarfrost-reach", "overgrowth", "whitecliff-cistern"])):
    for slug in sl:
        MANUAL["freeform:" + slug] = (fam, "analysis/freeform-vs-studio/agent-reports/pgmvox-trial-%s.md lists this slug among the five boards of that trial; the version is not stated (research/03 open question 5: the commits carry the orchestrator's Claude Opus 5.5 trailer)" % ("opus" if "Opus" in fam else "sonnet"), "stated (family only)")

def credit_model(credit):
    m = MODEL.search(credit); return m.group(1) if m else None

result = []
for row in boards:
    path, name = row["path"], row["name"]
    world = path[5:] if path.startswith("maps/") else path.rsplit("/", 1)[0]
    board, source = index.get(world, (None, None))
    keys = {norm(world.split("/")[-1]), norm(name)}
    if board:
        keys.add(norm(board.split("/")[-1]))
        if "/" in board and not board.startswith("freeform"): keys.add(norm(board.split("/")[0]))
    if source and source != "—": keys.add(norm(source.split("/")[-1]))
    slug = (board or world).split("/")[-1]
    kind = "board"
    if re.search(r"(^|/)(probe_|biome_test|pattern_test|map_experiment)", path) or "probe" in path.split("/")[-1]:
        kind = "test or probe world"
    elif "reconstruction" in row["note"] or path.endswith("_reconstruction"):
        kind = "reconstruction"
    model = basis = certainty = None
    conflicts = []
    # 1. an Author/Model cell in a BOARDS-BUILT table
    hits = [(h, n, a) for k in keys for (h, n, a) in rows_by_key.get(k, []) if a]
    cands = {}
    for h, n, a in hits:
        m = MODEL.match(a)
        if m and a.strip() == m.group(1) or (m and a.startswith(m.group(1) + ",")) or (m and a.startswith(m.group(1) + " with")):
            cands.setdefault(display(m.group(1)), (h, n, a))
    if len(cands) == 1:
        model = next(iter(cands)); h, n, a = cands[model]
        basis = f"BOARDS-BUILT.md line {n}, section '{h}', Author column '{a}'"; certainty = "stated"
    elif len(cands) > 1:
        conflicts = sorted(cands)
    # 3. a board with a hand-written ruling
    if not model and path in MANUAL:
        model, basis, certainty = MANUAL[path]
    if not model and "freeform:" + slug in MANUAL:
        model, basis, certainty = MANUAL["freeform:" + slug]
    # 2. the section heading that names the model, for a board named in prose there
    if not model and not conflicts:
        for k in keys:
            for h, n in mentions.get(k, []):
                m = re.match(r"(Opus 5\.5|Opus 5|Sonnet 5\.5|Sonnet 5|Haiku 4\.5|Fable 5\.1|Grok|Opus|Sonnet|Haiku|Fable)\b", h) or re.search(r"— (Opus|Sonnet|Haiku|Fable)\b", h)
                if m and not model:
                    raw = m.group(1); model = display(raw); basis = f"BOARDS-BUILT.md line {n}, section heading '{h}'"; certainty = "stated"
    # 4. the map.xml credit
    if not model and credit_model(row["credit"]):
        model = display(credit_model(row["credit"]))
        basis = f"map.xml credit '{row['credit'][:60]}'"; certainty = "stated"
        if re.match(r"(opus|sonnet|haiku|fable)\d*[a-z]?-", slug):
            basis += f"; spec folder '{slug}'"
    # 5. a spec folder named for the model (the unwritten Opus 5 slugs)
    if not model:
        m = re.match(r"(opus5)-", slug)
        if m: model, basis, certainty = "Claude Opus 5", f"spec folder named '{slug}' (BOARDS-BUILT.md 'Not yet written up'); no table row", "stated"
    # 6. a commit whose subject names the board
    if not model and kind == "board":
        sc = subject_commit(name)
        if sc and sc[3].strip():
            tm = MODEL.search(sc[3]); model = display(tm.group(1)) if tm else None
            if model: basis = f"commit {sc[0][:8]} '{sc[2][:60]}' trailer '{sc[3].strip()[:45]}' (the commit is about this board only)"; certainty = "stated (trailer)"
    if not model:
        model, basis, certainty = "unknown", ("no model named in any source read" + ("; conflicting rows: " + " / ".join(conflicts) if conflicts else "")), "unknown"
    if kind == "test or probe world" and model == "unknown":
        basis = "test or probe world: " + basis
    note = row["note"] if kind != "board" else ""
    cm = credit_model(row["credit"])
    if cm and display(cm) and display(cm) != model and cm not in model:
        note = (note + "; " if note else "") + f"map.xml credit names {cm}, the record above names {model}"
    result.append(dict(note=note, name=name, path=path, date_added=row["date_added"], model=model, basis=basis,
                       played=row["played"], matches=row["matches"], kind=kind, certainty=certainty, board_slug=slug))

with open(f"{OUT}/boards-by-model.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["name", "path", "date_added", "model", "basis", "played", "matches", "kind", "certainty", "board_slug", "note"])
    w.writeheader(); w.writerows(result)

summary = collections.OrderedDict()
for r in result:
    s = summary.setdefault(r["model"], dict(boards=0, played=0, matches=0, boards_excl_test=0, played_excl_test=0))
    s["boards"] += 1; s["played"] += r["played"] == "yes"; s["matches"] += int(r["matches"] or 0)
    if r["kind"] == "board":
        s["boards_excl_test"] += 1; s["played_excl_test"] += r["played"] == "yes"
with open(f"{OUT}/summary.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["model", "boards_built", "boards_played_on_public_servers", "matches", "boards_excluding_test_probe_reconstruction", "played_excluding_test_probe_reconstruction"])
    for m, s in sorted(summary.items(), key=lambda kv: (kv[0] == "unknown", -kv[1]["boards"])):
        w.writerow([m, s["boards"], s["played"], s["matches"], s["boards_excl_test"], s["played_excl_test"]])
    w.writerow(["total", sum(s["boards"] for s in summary.values()), sum(s["played"] for s in summary.values()),
                sum(s["matches"] for s in summary.values()), sum(s["boards_excl_test"] for s in summary.values()), sum(s["played_excl_test"] for s in summary.values())])
print(open(f"{OUT}/summary.csv").read())
