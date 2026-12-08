"""Design 10 against the author's own lapis lofts on design 9 (step 4), area by area.

    python against_author10.py     # renders/design10/against-author.txt

The author's lofts are read from the build log (`2026-12-02_195433`, WorldEdit rows, lapis placed on copy 4); the
one loft the author undid is left out. For each of the author's six areas: the mean height difference between the
author's lofted surface and design 9's and design 10's finished ground, over the columns the author lofted.
"""
import json
import os
import sys
from datetime import datetime

import numpy as np
from scipy import ndimage as ndi

import design10 as D10
import design9 as D9
import edits8 as E

LOG = os.path.join(os.environ.get("BUILD_SERVER") or sys.exit("set BUILD_SERVER to the build server folder"), "plugins", "BuildLog", "sessions", "2026-12-02_195433.jsonl")
rows = [json.loads(l) for l in open(LOG, encoding="utf8")]
undo_from = undo_to = None
for r in rows:
    if r["type"] == "command" and r["cmd"].startswith("//undo"):
        undo_to = r["t"]
for r in rows:
    if r["type"] == "command" and "loft s" in r["cmd"] and undo_to and r["t"] < undo_to:
        undo_from = r["t"]
top = {}
for r in rows:
    if r["type"] != "we_blocks" or (undo_from and undo_from <= r["t"] <= undo_to):
        continue
    for x, y, z, _f, t in r["rows"]:
        if t == "22:0" and 283 <= x <= 376:
            i, k = x - 330 - D10.X0, z - D10.Z0
            top[(i, k)] = max(top.get((i, k), -1), y)
auth = np.full((94, 160), -1)
for (i, k), y in top.items():
    if 0 <= i < 94 and 0 <= k < 160:
        auth[i, k] = y
m = auth >= 0
lab, n = ndi.label(ndi.binary_dilation(m, iterations=1) & m, structure=np.ones((3, 3)))
bd10, *_ = D10.build()
bd9, *_ = D9.build()
h10 = E.tops_mine(bd10.shots[-1][1]).astype(int)
h9 = E.tops_mine(bd9.shots[-1][1]).astype(int)
out = [f"the author's lapis columns: {int(m.sum())} in {n} areas"]
for r in range(1, n + 1):
    a = lab == r
    if a.sum() < 15:
        continue
    ii, kk = np.nonzero(a)
    d9 = np.abs(h9[a] - auth[a]).mean()
    d10 = np.abs(h10[a] - auth[a]).mean()
    out.append(f"  x {ii.min() + D10.X0}..{ii.max() + D10.X0}, z {kk.min()}..{kk.max()} ({int(a.sum())} columns): "
               f"mean difference design 9 {d9:.2f}, design 10 {d10:.2f}")
d9 = np.abs(h9[m] - auth[m]).mean(); d10 = np.abs(h10[m] - auth[m]).mean()
out.append(f"all of them: design 9 {d9:.2f}, design 10 {d10:.2f}; within 1 block: design 9 "
           f"{100 * (np.abs(h9[m] - auth[m]) <= 1).mean():.0f}%, design 10 {100 * (np.abs(h10[m] - auth[m]) <= 1).mean():.0f}%")
print("\n".join(out))
os.makedirs(D10.OUTDIR, exist_ok=True)
open(os.path.join(D10.OUTDIR, "against-author.txt"), "w").write(__doc__ + "\n" + "\n".join(out) + "\n")
