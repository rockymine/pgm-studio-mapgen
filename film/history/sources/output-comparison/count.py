#!/usr/bin/env python3
"""Count maps added to the two public Overcast map repositories in 2026 against the boards this
repository built, by date, and write maps-2025-2026.csv and maps-2025-2026-monthly.csv beside this file.

    python3 count.py                      # uses the default clone locations below
    PGM_REPO=... COMMUNITY=... PUBLIC=... python3 count.py

Reads git history only (never the working trees), so a clone with an emptied working tree is fine.
Run `git fetch` in all three repositories first; the README says what depth was available.
"""
import csv, datetime as dt, collections, os, re, subprocess, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("PGM_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
COMMUNITY = os.environ.get("COMMUNITY", "/home/user/OvercastCommunity/CommunityMaps")
PUBLIC = os.environ.get("PUBLIC", "/home/user/OvercastCommunity/PublicMaps")
MATCH_DIR = os.path.join(HERE, "..", "match-status")
WINDOW_START = dt.date(2025, 1, 1)
WINDOW_END = dt.date(2026, 11, 28)
UTC = dt.timezone.utc


def git(cwd, *args, check=True):
    out = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=cwd, capture_output=True, check=check)
    return out.stdout.decode("utf-8", "replace")


def show(cwd, rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=cwd, capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def read_oids(cwd, oids):
    """Read blobs by object id. The two public clones are partial (blobs arrive on demand, one round
    trip each), so the absent ones are fetched in batches first and all are then read in one call."""
    oids = list(dict.fromkeys(o for o in oids if o))
    absent = []
    for k in range(0, len(oids), 1000):
        r = subprocess.run(["git", "cat-file", "--batch-check"], cwd=cwd, capture_output=True,
                           input="\n".join(oids[k:k + 1000]).encode() + b"\n",
                           env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
        absent += [line.split()[0] for line in r.stdout.decode().splitlines() if line.endswith(" missing")]
    for k in range(0, len(absent), 300):
        subprocess.run(["git", "-c", "fetch.negotiationAlgorithm=noop", "fetch", "origin", "--no-tags",
                        "--no-write-fetch-head", "--recurse-submodules=no", "--filter=blob:none", "--stdin"],
                       cwd=cwd, input="\n".join(absent[k:k + 300]).encode() + b"\n", capture_output=True)
    r = subprocess.run(["git", "cat-file", "--batch"], cwd=cwd, capture_output=True,
                       input="\n".join(oids).encode() + b"\n")
    data, pos, out = r.stdout, 0, {}
    for oid in oids:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode().split()
        if header[-1] == "missing":
            out[oid] = None
            pos = nl + 1
            continue
        size = int(header[2])
        out[oid] = data[nl + 1:nl + 1 + size].decode("utf-8", "replace")
        pos = nl + 1 + size + 1
    return out


def head_oids(cwd, rev="HEAD"):
    """path -> blob id for every map.xml in the tree at rev."""
    out = {}
    for line in git(cwd, "ls-tree", "-r", "--full-tree", rev).splitlines():
        meta, path = line.split("\t", 1)
        if os.path.basename(path) == "map.xml":
            out[path] = meta.split()[2]
    return out


def utc_date(iso):
    return dt.datetime.fromisoformat(iso).astimezone(UTC)


def norm(name):
    name = name.lower().replace("’", "'")
    return re.sub(r"[^a-z0-9]+", "", name)


# ---------------------------------------------------------------- history

def history(cwd, pathspec, base="map.xml", rev=None):
    """Follow every map.xml through renames. Returns identities (one per map ever added)."""
    args = ["log", "--reverse", "--raw", "--no-abbrev", "-M", "--format=@%H|%aI|%an|%s"]
    if rev:
        args.append(rev)
    args += ["--", pathspec]
    text = git(cwd, *args)
    active = {}          # path -> identity
    idents = []
    commit = None
    for line in text.splitlines():
        if line.startswith("@"):
            h, d, an, subj = line[1:].split("|", 3)
            commit = (h, utc_date(d), an, subj)
            continue
        if not line.strip():
            continue
        meta, _, rest = line.partition("\t")
        newoid = meta.split()[3] if meta.startswith(":") else None
        parts = [meta.split()[4]] + rest.split("\t")
        st = parts[0][0]
        if st == "A" and os.path.basename(parts[1]) == base:
            p = parts[1]
            ident = dict(first=commit, first_path=p, path=p, moves=[], deleted=None, last_touch=commit,
                         first_oid=newoid, last_oid=newoid, oids=[(commit[1], newoid)])
            active[p] = ident
            idents.append(ident)
        elif st == "R" and os.path.basename(parts[2]) == base:
            old, new = parts[1], parts[2]
            ident = active.pop(old, None)
            if ident is None:
                ident = dict(first=commit, first_path=new, path=new, moves=[], deleted=None, last_touch=commit,
                             first_oid=newoid, last_oid=newoid, oids=[(commit[1], newoid)])
                idents.append(ident)
            ident["moves"].append((commit[1], old, new, commit[3]))
            ident["path"] = new
            ident["last_oid"] = newoid
            ident["oids"].append((commit[1], newoid))
            active[new] = ident
        elif st == "D" and os.path.basename(parts[1]) == base:
            ident = active.pop(parts[1], None)
            if ident:
                ident["deleted"] = commit
        elif st == "M" and os.path.basename(parts[1]) == base:
            if parts[1] in active:
                active[parts[1]]["last_touch"] = commit
                active[parts[1]]["last_oid"] = newoid
                active[parts[1]]["oids"].append((commit[1], newoid))
    return idents


# ---------------------------------------------------------------- map.xml reading

def parse(text):
    if text is None:
        return {}
    info = dict(name="", created="", gamemodes=[], credits=[], raw=text)
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError:
        root = None
    if root is not None:
        n = root.find("name")
        info["name"] = " ".join((n.text or "").split()) if n is not None else ""
        c = root.find("created")
        info["created"] = (c.text or "").strip() if c is not None else ""
        info["gamemodes"] = [(g.text or "").strip() for g in root.findall("gamemode")]
        for group in ("authors", "contributors"):
            g = root.find(group)
            if g is None:
                continue
            for el in g:
                who = (el.text or "").strip() or el.get("username") or el.get("uuid") or "?"
                info["credits"].append((group[:-1], who, el.get("contribution", "")))
    else:
        m = re.search(r"<name>(.*?)</name>", text, re.S)
        info["name"] = " ".join(m.group(1).split()) if m else ""
        m = re.search(r"<created>(.*?)</created>", text, re.S)
        info["created"] = m.group(1).strip() if m else ""
        info["gamemodes"] = re.findall(r"<gamemode>(.*?)</gamemode>", text)
        for kind, el in re.findall(r"<(author|contributor)\b([^>]*)>", text):
            pass
        for kind, attrs, who in re.findall(r"<(author|contributor)\b([^>]*?)>([^<]*)</", text):
            contrib = re.search(r'contribution="([^"]*)"', attrs)
            info["credits"].append((kind, who.strip(), contrib.group(1) if contrib else ""))
    return info


def credit_str(info):
    out = []
    for kind, who, contrib in info.get("credits", []):
        out.append(f"{who} ({contrib})" if contrib else who)
    return "; ".join(out)


MODEL_WORDS = re.compile(
    r"grok|gpt|chatgpt|claude|gemini|copilot|\bai\b|\bllm\b|muse|opus|sonnet|haiku|fable|anthropic|openai|"
    r"deepseek|mapgen|pgm-studio|studio|artificial|generated|bot\b", re.I)


def model_hits(raw):
    if not raw:
        return []
    hits = []
    for m in MODEL_WORDS.finditer(raw):
        s = max(0, m.start() - 50)
        hits.append(" ".join(raw[s:m.end() + 50].split()))
    return hits


# ---------------------------------------------------------------- credits, classes

MODEL_CREDIT = re.compile(
    r"grok|gpt|gemini|copilot|claude|\bllm\b|anthropic|openai|opus|sonnet|haiku|fable|mapgen|\bai\b|\bmuse\b|deepseek|intelligence",
    re.I)

# decided from research/12 (who decided what), research/15 §5-6, research/20 §10 and the record cited in the README
PERSON_WITH_STUDIO = {
    "pillars": "a person's map; Claude Sonnet 4 credited for \"intelligence\" (the XML) from 29 May 2025 to 13 June 2026 (research/20 §10), not made through the studio",
    "bridgidii": "layout drawn in the browser studio with Ruediger, XML from the browser studio (research/12 §3.3)",
    "vauxite": "person's map, XML made in the browser studio (research/11 §1, research/12 §3.2)",
    "drasticchangeii": "person's map; Claude named it and wrote its XML, Ruediger reviewed (research/12 §3.2, research/15 §5)",
    "capturethewoolctw": "person's map, XML made in the browser studio (research/11 §1, match-status ai-maps list)",
    "noblocksplaced": "person's design in the browser studio, studio solved and painted the rest (research/12 row 4, category 2)",
    "countryside": "person's map, XML made in the browser studio (match-status ai-maps list; 'Remastered XML' credit)",
    "helloworldmicro": "studio plan credited to a person (research/06 counts, research/07 §5)",
    "kuusepuuctc": "person's old map; Claude Opus 5 credited for the CTC conversion, the author counts it as an ordinary map (research/12 row 7, category 3)",
}
# studio boards that were uploaded to a public repository: credits name the project's own models
UPLOADED_BOARDS = {"millrace", "viridian", "thornwake"}
PLAYED_UNKNOWN_BEFORE = dt.date(2026, 5, 31)   # the match files begin here


def uuid_names(infos):
    """uuid -> display name, read from the `<!-- name -->` comments authors carry in map.xml."""
    names = {}
    for info in infos:
        for uuid, who in re.findall(r'uuid="([0-9a-f-]{36})"[^>]*>\s*<!--\s*([^<>]*?)\s*-->', info.get("raw", "")):
            names.setdefault(uuid, who)
    return names


def credit_text(info, names, only_models=False, limit=140):
    out = []
    for kind, who, contrib in info.get("credits", []):
        label = names.get(who, who[:8] if re.fullmatch(r"[0-9a-f-]{36}", who) else who)
        if only_models and not MODEL_CREDIT.search(who + " " + contrib):
            continue
        out.append(f"{label} ({contrib})" if contrib else label)
    text = "; ".join(out)
    return text if len(text) <= limit else text[:limit - 1] + "\u2026"


def gamemode_of(info, path):
    modes = [g for g in info.get("gamemodes", []) if g]
    return "+".join(dict.fromkeys(modes)) if modes else path.split("/")[0]


def load_matches():
    by_name = collections.defaultdict(list)
    for fname, col in (("match-status-2026-06-01_2026-11-27.csv", "posted_utc"),
                       ("api-matches-not-in-match-status.csv", "started_utc")):
        with open(os.path.join(MATCH_DIR, fname), newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                when = (row.get(col) or row.get("created_utc") or "")[:19]
                by_name[norm(row["map"])].append(when)
    return by_name


def played(names, matches):
    dates = sorted(d for n in names for d in matches.get(norm(n), []))
    return dates


def main():
    matches = load_matches()
    # ---- public repositories
    public = []
    for repo, cwd in (("CommunityMaps", COMMUNITY), ("PublicMaps", PUBLIC)):
        idents = history(cwd, "*map.xml")
        heads = head_oids(cwd)
        for ident in idents:
            ident["repo"], ident["cwd"] = repo, cwd
            ident["head_oid"] = None if ident["deleted"] else heads.get(ident["path"])
        need = [i["first_oid"] for i in idents] + [i["head_oid"] for i in idents]
        for ident in idents:
            if WINDOW_START <= ident["first"][1].date() <= WINDOW_END:
                need += [o for _, o in ident["oids"]]
        blobs = read_oids(cwd, need)
        for ident in idents:
            ident["add"] = parse(blobs[ident["first_oid"]])
            ident["head"] = parse(blobs[ident["head_oid"]]) if ident["head_oid"] else None
            ident["revs"] = [parse(blobs[o]) for _, o in ident["oids"] if o in blobs]
            info = ident["head"] or ident["add"]
            ident["name"] = info.get("name") or ident["add"].get("name") or os.path.basename(os.path.dirname(ident["path"]))
            ident["key"] = norm(ident["add"].get("name") or ident["name"])
        public += idents
    public.sort(key=lambda i: i["first"][1])
    corpus_names = {i["key"] for i in public}
    names = uuid_names([i["add"] for i in public] + [i["head"] for i in public if i["head"]])
    groups = collections.defaultdict(list)
    for ident in public:
        groups[ident["key"]].append(ident)

    rows, excluded = [], []
    for key, group in groups.items():
        first = group[0]
        d0 = first["first"][1].date()
        if not (WINDOW_START <= d0 <= WINDOW_END):
            late = [g for g in group if WINDOW_START <= g["first"][1].date() <= WINDOW_END]
            for g in late:
                excluded.append((g["repo"], g["first_path"], g["first"][1].date().isoformat(), g["name"],
                                 f"same map as {first['repo']}:{first['first_path']} added {d0}"))
            continue
        alive = [g for g in group if not g["deleted"]]
        rep = min(alive, key=lambda g: (g["first"][1], len(g["path"]))) if alive else first
        info_add, info_head = rep["add"], rep["head"] or rep["add"]
        all_revs = [r for g in group for r in g["revs"]]
        models = []
        for r in all_revs:
            for kind, who, contrib in r.get("credits", []):
                if MODEL_CREDIT.search(who + " " + contrib):
                    models.append(credit_text({"credits": [(kind, who, contrib)]}, names))
        models = list(dict.fromkeys(models))
        also = sorted({f"{g['repo']}:{g['path']}" for g in group if g["repo"] != first["repo"]})
        note = []
        if len(group) > 1:
            note.append("same map counted once: " + "; ".join(f"{g['repo']}:{g['first_path']} {g['first'][1].date()}" for g in group if g is not rep))
        if rep["moves"]:
            note.append("moved: " + "; ".join(f"{m[0].date()} {m[1]} -> {m[2]}" for m in rep["moves"]))
        if rep["deleted"]:
            note.append(f"deleted again {rep['deleted'][1].date()}")
        created = info_head.get("created") or info_add.get("created") or ""
        year = d0.year
        if created[:4].isdigit() and int(created[:4]) < year - 0 and int(created[:4]) <= year - 1:
            note.append(f"created {created[:4]}, added {year}")
        if rep["first"][3].startswith(("Add Towers", )):
            note.append("one of the Towers variant map.xml files")
        credit_now = credit_text(info_head, names)
        credit_add = credit_text(info_add, names)
        cls, basis = "person", "no model in the credits at any revision; no studio trace on record"
        norm_name = key
        if norm_name in PERSON_WITH_STUDIO:
            cls, basis = "person_with_studio", PERSON_WITH_STUDIO[norm_name]
        elif norm_name in UPLOADED_BOARDS:
            cls, basis = "studio_board", "board built through the studio and uploaded; credits name " + (", ".join(models) or "the project's models") + " (research/06 counts, research/11)"
        elif models:
            cls = "model_other"
            basis = "map.xml credits a model outside this project: " + "; ".join(models)
        credit = credit_text({"credits": [(k, w, c) for k, w, c in info_head.get("credits", [])]}, names) if cls == "person" or not models else "; ".join(models)
        if cls in ("person_with_studio", "studio_board") and models:
            credit = "; ".join(models)
        if credit_add != credit_now and cls == "person":
            credit += f" [at add: {credit_add}]"
        rows.append(dict(
            date_added=d0.isoformat(), source=rep["repo"] if rep is first or first["deleted"] is None or True else first["repo"],
            path=rep["path"], name=rep["name"], gamemode=gamemode_of(info_head, rep["path"]), created=created,
            **{"class": cls}, credit=credit, basis=basis, also_in="; ".join(also), key=key,
            names=[g["name"] for g in group] + [g["add"].get("name", "") for g in group], note="; ".join(note),
            first_date=d0))
        rows[-1]['source'] = first['repo']
        rows[-1]['path'] = rep['path'] if rep['repo'] == first['repo'] else first['path']

    # ---- this repository's boards
    boards = board_rows()
    byname = {r["key"]: r for r in rows}
    for board in boards:
        hit = byname.get(board["key"])
        if hit:
            if board["first_date"] >= hit["first_date"]:
                hit["also_in"] = "; ".join(x for x in [hit["also_in"], "pgm-studio-mapgen:" + board["path"]] if x)
            hit["names"].append(board["name"])
            if board["first_date"] < hit["first_date"]:
                hit["date_added"], hit["first_date"] = board["first_date"].isoformat(), board["first_date"]
                hit["also_in"] = "; ".join(x for x in [f"{hit['source']}:{hit['path']}", hit["also_in"]] if x)
                hit["also_in"] = hit["also_in"].replace("; pgm-studio-mapgen:" + board["path"], "")
                hit["source"], hit["path"] = "pgm-studio-mapgen", board["path"]
            hit["note"] = "; ".join(x for x in [hit["note"], f"board first committed {board['first_date']}"] if x)
            continue
        if board["key"] in corpus_names:
            board["note"] = "; ".join(x for x in [board["note"], "name shared with a map in the public repositories: played not matched"] if x)
            board["nomatch"] = True
        if board.get("deleted") and not board.get("twins"):
            board["nomatch"] = True
            board["note"] = "; ".join(x for x in [board["note"], "deleted board: a later match of the same name is not taken to be this board"] if x)
        board["also_in"] = ""
        rows.append(board)

    window = [r for r in rows if WINDOW_START <= r["first_date"] <= WINDOW_END]
    for r in window:
        dates = [] if r.get("nomatch") else played(set(r["names"]), matches)
        if dates:
            r["played"], r["first_match"], r["matches"] = "yes", dates[0][:10], len(dates)
            r["first_ts"] = dates[0]
        else:
            r["played"] = "unknown" if r["first_date"] < PLAYED_UNKNOWN_BEFORE else "no"
            r["first_match"], r["matches"] = "", 0
    private_rows(window, matches, corpus_names)
    window = [r for r in window if WINDOW_START <= r["first_date"] <= WINDOW_END]
    window.sort(key=lambda r: (r["first_date"], r["name"].lower()))
    write_outputs(window, excluded)


# PrivateMaps cannot be read; what went into it is read from the #maps-changelog feed of its commits.
PRIVATE_ONLY = [
    # name, class, gamemode, path in PrivateMaps (where the changelog names it), commit hash prefix, basis
    ("Base 2-Island", "person_with_studio", "ctw", "ctw/base-2island", "711e539",
     "never in a readable repository; played 2 Jul 2026 on server-2 (match API); the changelog shows ctw/base-2island deleted from PrivateMaps on 12 Aug; layout drawn by the author, built by Claude Opus 4.8 through the studio (research/07, research/12 row 6). Date is the RuedigerLP PrivateMaps commit 2 minutes before the first match; its message names another map"),
    ("Base 2-Wool", "person_with_studio", "ctw", "ctw/base-2wool", "711e539",
     "as Base 2-Island (research/07 §1: studio test seed of 2 Jul, Claude Opus 4.8)"),
    ("Base 4-Team", "person_with_studio", "ctw", "ctw/base-4team", "711e539",
     "as Base 2-Island (research/07 §1: studio test seed of 2 Jul, Claude Opus 4.8)"),
    ("Wandering U", "person_with_studio", "ctw", "ctw/wandering_u", "c591326",
     "never in a readable repository; PrivateMaps commit 'Wandering U: added' by RuedigerLP, deleted 12 Aug; the author's text, studio plan, Claude wrote the XML (research/12 row 5)"),
    ("Reedmere", "model_other", "ctw", "", "47fac8e",
     "in the author's zip of 27 Sep and played that evening (research/15 §1, research/16 §4); credited to 'Muse Spark', not a model of this project; how it was made is not on record, so it is classed by its credit"),
    ("Copper Wash", "model_other", "dtm+dtc", "", "47fac8e",
     "as Reedmere; won by a team named 'Claude' (research/16 §4)"),
    ("Come Summertime", "person", "", "", "f05d9a1",
     "PrivateMaps commit 'Come Summertime & Come Halloweentime: added' by RuedigerLP; played from 1 Jun 2026; no model on record (not classed by research/12)"),
    ("Come Halloweentime", "person", "", "", "f05d9a1",
     "as Come Summertime"),
]


def private_commits():
    out = []
    path = os.path.join(MATCH_DIR, "..", "maps-changelog", "maps-changelog-2026.csv")
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            m = re.search(r"\[PrivateMaps:([^\]]+)\] (\d+) new commits? ([0-9a-f]{7}) (.*?) - (\S+)", row["text"])
            if m and m.group(5) == "RuedigerLP":
                out.append(dict(ts=row["posted_utc"][:19], hash=m.group(3), msg=m.group(4)))
    return out


def private_rows(rows, matches, corpus_names):
    commits = private_commits()
    by_hash = {c["hash"]: c for c in commits}
    # a studio board played on the server but in neither public repository went in through PrivateMaps
    for r in rows:
        if r["class"] != "studio_board" or r.get("first_ts") is None or r["source"] != "pgm-studio-mapgen":
            continue
        if "CommunityMaps:" in r["also_in"] or "PublicMaps:" in r["also_in"]:
            continue
        ts = dt.datetime.fromisoformat(r["first_ts"][:19])
        fit = [c for c in commits if dt.datetime.fromisoformat(c["ts"]) <= ts
               and ts - dt.datetime.fromisoformat(c["ts"]) < dt.timedelta(hours=36)]
        tag = "PrivateMaps (inferred"
        if fit:
            c = max(fit, key=lambda c: c["ts"])
            tag += f"; RuedigerLP commit {c['hash']} {c['ts'].replace('T', ' ')}Z '{c['msg']}'"
        else:
            tag += "; no fitting commit in the changelog"
        r["also_in"] = "; ".join(x for x in [r["also_in"], tag + ")"] if x)
        r["note"] = "; ".join(x for x in [r["note"], "private upload inferred from the match record"] if x)
    for name, cls, mode, path, h, basis in PRIVATE_ONLY:
        if norm(name) in {x["key"] for x in rows}:
            continue
        c = by_hash[h]
        dates = played({name}, matches)
        stamp = dt.date.fromisoformat(c["ts"][:10])
        rows.append(dict(
            date_added=stamp.isoformat(), source="PrivateMaps (inferred)", path=path, name=name, gamemode=mode, created="",
            **{"class": cls}, credit="", basis=basis, also_in="", key=norm(name), names=[name],
            note=f"private-repository inference; commit {c['hash']} '{c['msg']}' {c['ts'].replace('T', ' ')}Z",
            first_date=stamp, played="yes" if dates else "no", first_match=dates[0][:10] if dates else "",
            matches=len(dates)))


def board_rows():
    ids = history(REPO, "maps/*map.xml", rev="--remotes")
    slug = lambda p: os.path.basename(os.path.dirname(p))
    tips = collections.defaultdict(list)
    for br in git(REPO, "branch", "-r").split():
        if "->" in br or br.endswith("/HEAD") or br == "->":
            continue
        for line in git(REPO, "ls-tree", "-r", "--full-tree", br, "--", "maps").splitlines():
            meta, path = line.split("\t", 1)
            if re.fullmatch(r"maps/[^/]+/[^/]+/map\.xml", path):
                tips[slug(path)].append((br, path, meta.split()[2]))
    byslug = collections.defaultdict(list)
    for ident in ids:
        for sl in {slug(ident["first_path"])} | {slug(m[1]) for m in ident["moves"]} | {slug(m[2]) for m in ident["moves"]}:
            byslug[sl].append(ident)
    out = {}
    for sl, where in tips.items():
        main = [w for w in where if w[0] == "origin/main"] or where
        br, path, oid = main[0]
        out[sl] = dict(slug=sl, path=path[:-len("/map.xml")], oid=oid, deleted=None, only=None if any(w[0] == "origin/main" for w in where) else br)
    for ident in ids:
        if ident["deleted"] and slug(ident["path"]) not in out:
            sl = slug(ident["path"])
            out[sl] = dict(slug=sl, path=ident["path"][:-len("/map.xml")], oid=ident["last_oid"], deleted=ident["deleted"][1].date(), only=None)
    blobs = {}
    for sl, b in out.items():
        r = subprocess.run(["git", "cat-file", "blob", b["oid"]], cwd=REPO, capture_output=True)
        b["info"] = parse(r.stdout.decode("utf-8", "replace"))
        b["first"] = min((i["first"] for i in byslug[sl]), key=lambda c: c[1])
    named = {}
    for sl, b in sorted(out.items(), key=lambda kv: kv[1]["first"][1]):
        key = norm(b["info"]["name"] or sl)
        if key in named:
            named[key]["twins"].append(b["path"])
            continue
        b["key"], b["twins"] = key, []
        named[key] = b
    rows = []
    for key, b in named.items():
        info = b["info"]
        note = []
        if b["only"]:
            note.append(f"only on branch {b['only']}")
        if b["deleted"]:
            note.append(f"deleted again {b['deleted']}")
        if b["twins"]:
            note.append("same name, counted once: " + "; ".join(b["twins"]))
        if re.search(r"probe|biome_test|pattern_test|map_experiment", b["slug"]):
            note.append("test or probe world")
        if "reconstruction" in (info.get("name") or "").lower():
            note.append("reconstruction of an existing map")
        credit = credit_text(info, {}) or "(no credit in map.xml)"
        rows.append(dict(
            deleted=b["deleted"], twins=b["twins"],
            date_added=b["first"][1].date().isoformat(), source="pgm-studio-mapgen", path=b["path"], name=info["name"] or b["slug"],
            gamemode=gamemode_of(info, b["path"].split("/", 1)[1]), created=info.get("created", ""),
            **{"class": "studio_board"}, credit=credit,
            basis="world built by a model through the studio, committed under maps/ (git history of this repository begins 13 Aug 2026)",
            also_in="", key=key, names=[info["name"] or b["slug"]], note="; ".join(note), first_date=b["first"][1].date()))
    return rows


FIELDS = ["date_added", "source", "path", "name", "gamemode", "created", "class", "credit", "basis", "also_in",
          "played", "first_match", "matches", "note"]
CLASSES = ["person", "person_with_studio", "model_other", "studio_board"]


def write_outputs(window, excluded):
    with open(os.path.join(HERE, "maps-2025-2026.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, FIELDS, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(window)
    months, month = [], dt.date(WINDOW_START.year, WINDOW_START.month, 1)
    while month <= WINDOW_END:
        months.append(month)
        month = dt.date(month.year + (month.month == 12), month.month % 12 + 1, 1)
    header = ["month"] + [f"{c}" for c in CLASSES] + [f"{c}_total" for c in CLASSES] + [
        "studio_boards_played_cumulative", "people_maps_played_cumulative",
        "person_with_studio_played_cumulative", "model_other_played_cumulative"]
    running = collections.Counter()
    with open(os.path.join(HERE, "maps-2025-2026-monthly.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        for month in months:
            nxt = dt.date(month.year + (month.month == 12), month.month % 12 + 1, 1)
            inmonth = [r for r in window if month <= r["first_date"] < nxt]
            counts = collections.Counter(r["class"] for r in inmonth)
            running.update(counts)
            end = (nxt - dt.timedelta(days=1)).isoformat()
            cum = {c: sum(1 for r in window if r["class"] == c and r["first_match"] and r["first_match"] <= end) for c in CLASSES}
            wr.writerow([month.strftime("%Y-%m")] + [counts[c] for c in CLASSES] + [running[c] for c in CLASSES] +
                        [cum["studio_board"], cum["person"], cum["person_with_studio"], cum["model_other"]])
    print("excluded as earlier appearances:")
    for e in excluded:
        print("  ", e)
    tot = collections.Counter((r["date_added"][:4], r["class"]) for r in window)
    print(sorted(tot.items()), len(window))


if __name__ == "__main__":
    main()
