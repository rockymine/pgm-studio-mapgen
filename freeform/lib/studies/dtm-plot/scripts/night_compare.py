"""Alpine Mining II read by the night board's own measures (`night_terrain`), so a board and the reference are
compared by one code path.

    python night_compare.py       # night/renders/amii-terrain.txt
"""
import os

import numpy as np
from scipy import ndimage as ndi

import night_common as C
import night_terrain as T


def road_fit_grid(G, S):
    """The ground 2-4 off Alpine Mining II's road columns, against the nearest road column."""
    return T.path_fit(S)


def main():
    G, R = C.reference_grid("amii")
    S = T.Surface.of_grid(G)
    spec = R.MAPS["amii"]
    out = ["Alpine Mining II, by the night board's measures (whole map; the middle is z -18)"]
    zones = {"whole land": S.land & ~S.wet, "middle |z+18|<=40": S.zband(-58, 22), "path columns": S.path}
    for m, (x, z, y) in spec["monuments"].items():
        zones[f"within 12 of {m}"] = S.disk(x, z, 12)
    for t, (x, z) in spec["spawns"].items():
        zones[f"within 20 of the {t} spawn"] = S.disk(x, z, 20)
    out.append("  fightable shares, % of dry land: flat<=1/8 | gentle | hillside | cliff>1   (n)")
    for k, m in zones.items():
        n, sh = T.shares(S, m)
        out.append(f"    {k:34s} " + " ".join(f"{v:5.1f}" for v in sh) + f"   ({n})   fightable {sh[0] + sh[1]:.0f}%")
    fp = T.fight_patches(S)
    out.append(f"  fight patches (>=64 columns, slope<=1/4): {fp['share']:.0f}% of land in {fp['count']}, largest {fp['largest']}")
    out.append("  median height across the map, edge to edge: " + " -> ".join(f"{v:.0f}" for v in T.trough(S)))
    c, _ = T.cliffs(S)
    out.append(f"  cliff groups (step>=4, >=6 columns): {c['count']}, drop median {c['drop_median']:.0f}, largest "
               f"{c['drop_max']}, length median {c['length_median']:.0f}")
    half = S.zband(-18, 400) & S.land & ~S.wet
    pk = T.peaks(S, half)[:6]
    out.append("  peaks on the green half (prominence >= 5): " + "; ".join(
        f"({p['x']},{p['z']}) y {p['y']:.0f} prom {p['prominence']:.0f} upper half {p['upper']} flat top {p['flat_top']}"
        for p in pk))
    pf = T.path_fit(S)
    out.append(f"  ground 2-4 off a road against the road: median {pf['median']:+.0f} (p10 {pf['p10']:+.0f}, p90 "
               f"{pf['p90']:+.0f}); 3+ below (embankment) {pf['below3']:.0f}%, 3+ above (cut) {pf['above3']:.0f}%")
    txt = "\n".join(out)
    print(txt)
    with open(os.path.join(C.RENDERS, "amii-terrain.txt"), "w") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()
