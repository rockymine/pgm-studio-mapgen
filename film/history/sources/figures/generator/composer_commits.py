#!/usr/bin/env python3
"""Commits to the composer/generator code in /home/user/pgm-studio, per ISO week (Monday, UTC), author date.
composer code = src/PgmStudio.Pgm/Compose/ + src/PgmStudio.Pgm/Shapes/ + src/PgmStudio.Domain/LayoutRules.cs
behaviour = commits that re-record tools/compose/composer-fingerprints.json (the boards the composer makes moved)
Merge commits are left out of every column. All branches, each commit once, up to 28 Nov 2026."""
import subprocess, csv, datetime, collections
REPO = "/home/user/pgm-studio"
END = datetime.datetime(2026, 11, 29, tzinfo=datetime.timezone.utc)
CODE = ["src/PgmStudio.Pgm/Compose", "src/PgmStudio.Pgm/Shapes", "src/PgmStudio.Domain/LayoutRules.cs"]
FINGERPRINTS = ["tools/compose/composer-fingerprints.json"]
def log(paths):
    cmd = ["git", "-C", REPO, "log", "--all", "--no-merges", "--format=%H %at"] + (["--"] + paths if paths else [])
    seen, out = set(), []
    for line in subprocess.check_output(cmd, text=True).splitlines():
        sha, ts = line.split()
        if sha in seen: continue
        seen.add(sha)
        when = datetime.datetime.fromtimestamp(int(ts), datetime.timezone.utc)
        if when < END: out.append(when.date())
    return out
def monday(d): return d - datetime.timedelta(days=d.weekday())
code, behaviour, repo = (collections.Counter(monday(d) for d in log(p)) for p in (CODE, FINGERPRINTS, None))
first = min(code); last = datetime.date(2026, 11, 23)
with open("composer-commits-by-week.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["week_start", "composer_code_commits", "fingerprint_rerecords", "studio_commits_non_merge"])
    wk = first
    while wk <= last:
        w.writerow([wk.isoformat(), code[wk], behaviour[wk], repo[wk]]); wk += datetime.timedelta(days=7)
print(sum(code.values()), sum(behaviour.values()), sum(repo.values()))
