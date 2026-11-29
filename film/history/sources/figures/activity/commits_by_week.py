#!/usr/bin/env python3
"""Commits per ISO week (Monday, UTC) per repository. Author date, each commit once, up to 28 Nov 2026."""
import subprocess, csv, datetime, collections
REPOS = [
 ("CTW-Layout-Generator","/home/user/rockymine/CTW-Layout-Generator","all"),
 ("MinecraftLayoutEditor","/home/user/rockymine/MinecraftLayoutEditor","all"),
 ("ctwanalysis","/home/user/rockymine/ctwanalysis","all"),
 ("pgm-map-studio","/home/user/rockymine/pgm-map-studio","all"),
 ("pgm-studio","/home/user/pgm-studio","remotes"),
 ("pgm-studio-mapgen","/home/user/pgm-studio-mapgen","remotes-no-film"),
 ("pgm-studio-mobile","/home/user/rockymine/pgm-studio-mobile","all"),
]
END = datetime.datetime(2026,11,29,tzinfo=datetime.timezone.utc)
def refs(path, mode):
    if mode=="all": return ["--all"]
    out = subprocess.check_output(["git","-C",path,"for-each-ref","--format=%(refname)","refs/remotes"],text=True).split()
    out = [r for r in out if not r.endswith("/HEAD")]
    if mode=="remotes-no-film": out=[r for r in out if r!="refs/remotes/origin/mappies-film"]
    return out
def week(ts):
    d = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).date()
    return d - datetime.timedelta(days=d.weekday())
counts = collections.defaultdict(int); totals={}
for name,path,mode in REPOS:
    shas = subprocess.check_output(["git","-C",path,"log","--format=%H %at"]+refs(path,mode),text=True).splitlines()
    seen=set(); n=0
    for line in shas:
        sha,ts=line.split()
        if sha in seen: continue
        seen.add(sha)
        if datetime.datetime.fromtimestamp(int(ts),datetime.timezone.utc)>=END: continue
        counts[(week(int(ts)),name)]+=1; n+=1
    totals[name]=n
rows=sorted(counts.items())
with open("commits-by-week.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["week_start","repo","commits"])
    for (wk,name),c in rows: w.writerow([wk.isoformat(),name,c])
first=min(wk for (wk,_) in counts); last=datetime.date(2026,11,23)
names=[r[0] for r in REPOS]
with open("commits-by-week-wide.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["week_start"]+names+["total"])
    wk=first
    while wk<=last:
        vals=[counts.get((wk,n),0) for n in names]; w.writerow([wk.isoformat()]+vals+[sum(vals)])
        wk+=datetime.timedelta(days=7)
print(totals, sum(totals.values()))
