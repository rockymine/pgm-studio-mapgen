"""Alpine Mining II's bare ground read by the night's readbacks (`night_read`), as the reference for the lofts:
waviness, single steps, spikes, and how the ground beside the main road repeats along it.

    python night_amii_texture.py     # night/renders/amii-texture.txt
"""
import os

import numpy as np
from scipy import ndimage as ndi

import night_common as C
import night_mainroad as M
import night_read as RD


def main():
    G, R = C.reference_grid("amii")
    raw, cl, wide, narrow = M.masks(G, R)
    terr = G.g["terr"].astype(int)
    land = (terr >= 0) & ~G.wet & ~G.bridge
    house = ndi.binary_dilation(G.struct, iterations=4)
    road = ndi.binary_dilation(cl, iterations=1)
    m = land & ~house & ~road
    h = np.where(land, terr, 0).T                     # [x, z]
    mask = m.T
    out = ["Alpine Mining II's bare ground (top natural block; water, roads and 4 around buildings left out)"]
    w = RD.waviness(h, mask)
    out.append("  " + RD.fmt("waviness", w, ["lap1_median", "lap1_p90", "lap4_median", "lap4_p90", "level", "single"]))
    gr = RD.grooves(h, mask)
    out.append(f"  grooves: of {gr['steps']} one-block steps on sloping ground, {gr['groove']:.0f}% run down the slope")
    sp = RD.spikes(h, mask=mask)
    out.append(f"  spikes (2+ above all four neighbours): {sp['spikes']} of {int(mask.sum())} columns "
               f"({sp['spikes'] / mask.sum() * 1000:.1f} per 1000); pits {sp['pits']}")
    roads = M.anchored(G, wide, narrow, None, -18, 400)
    main = roads[0]
    ij = C.smooth_chain(main, 2.0)
    xz = np.column_stack([ij[:, 1] + G.x0, ij[:, 0] + G.z0])
    for side in (1, -1):
        pr = RD.periodicity(h, xz, x0=G.x0, z0=G.z0, side=side)
        out.append(f"  beside the main road (side {side:+d}, 4/7/10 out): strongest repeat {pr['peak']:.2f} at "
                   f"{pr['lag']} blocks")
    txt = "\n".join(out)
    print(txt)
    with open(os.path.join(C.RENDERS, "amii-texture.txt"), "w") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()
