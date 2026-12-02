"""How close design 9 comes to the author's hand-edited design 8, against design 8 itself.

    python closeness9.py     # renders/design9/closeness.txt

Read over every column of the board, ground only (markers left out): the share of columns at exactly the author's
height, the mean difference, and the same over the columns the author changed by hand. Where the author fixed a seam,
the fix survives when design 9 lands at the author's height there.
"""
import os
import numpy as np
import design9 as D9
import edits8 as E

P = E.P
h_author = E.tops_world(P["ids"], P["dat"]).astype(int)
h8 = E.tops_mine(P["mine"]).astype(int)
bd, road, masks, n = D9.build()
h9 = E.tops_mine(bd.shots[-1][1]).astype(int)
edited = h_author != h8
out = []
for name, h in (("design 8", h8), ("design 9", h9)):
    d = np.abs(h - h_author)
    out.append(f"{name}: at the author's height on {100 * (d == 0).mean():.0f}% of columns, mean difference "
               f"{d.mean():.2f}; on the {int(edited.sum())} columns the author edited: {100 * (d[edited] == 0).mean():.0f}% "
               f"exact, {100 * (d[edited] <= 1).mean():.0f}% within 1, mean {d[edited].mean():.2f}; elsewhere "
               f"{100 * (d[~edited] == 0).mean():.0f}% exact")
for name, m in masks.items():
    d9 = np.abs(h9 - h_author)[m]; d8 = np.abs(h8 - h_author)[m]
    out.append(f"  {name:13s} mean difference design 8 {d8.mean():.2f} -> design 9 {d9.mean():.2f}")
print("\n".join(out))
open(os.path.join(D9.OUTDIR, "closeness.txt"), "w").write("\n".join(out) + "\n")
