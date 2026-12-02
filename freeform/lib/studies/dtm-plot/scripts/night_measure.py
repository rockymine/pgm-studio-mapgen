"""Alpine Mining II measured for the night's three carvings: the river's cross-sections, the small paths' width and
the cave's passages; and Alpine Mining's footprint, which is the night's rectangle.

    python night_measure.py      # night/renders/amii-measures.txt, amii-measures.json, amii-river.png
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import night_common as C

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s)


def pct(a, q):
    a = np.asarray(a, float)
    return float(np.percentile(a, q)) if len(a) else float("nan")


def footprint():
    G, _ = C.reference_grid("am")
    ii, jj = np.nonzero(G.land)
    box = (int(jj.min() + G.x0), int(jj.max() + G.x0), int(ii.min() + G.z0), int(ii.max() + G.z0))
    w, l = box[1] - box[0] + 1, box[3] - box[2] + 1
    say(f"Alpine Mining's land: x {box[0]}..{box[1]}, z {box[2]}..{box[3]}: {w} x {l}, every row {int(np.median(G.land.sum(1)))} wide")
    return dict(box=box, width=w, length=l)


def river_sections():
    """The green half's river: water outside the middle lake, its centre line, and a cross-section every 4 blocks."""
    G, R = C.reference_grid("amii")
    terr = G.g["terr"].astype(float)
    water = G.g["water"].astype(float)
    wet = G.wet
    H, W = wet.shape
    zz = np.arange(H)[:, None] + G.z0
    xx = np.arange(W)[None, :] + G.x0
    lake = (zz >= -67) & (zz <= 30) & (np.abs(xx) <= 39)
    riv = (wet | G.bridge) & ~lake & (zz > 30)
    riv = ndi.binary_closing(riv, np.ones((3, 3))) & G.land
    lab, n = ndi.label(riv, np.ones((3, 3)))
    sizes = ndi.sum(riv, lab, range(1, n + 1))
    riv = lab == (int(np.argmax(sizes)) + 1)
    lines, _ = C.skeleton_roads(riv, prune=6, min_len=40)
    line = max(lines, key=C._plen)
    ij = C.smooth_chain(line, 2.0)
    p, ss = C.resample(ij)
    hd = np.radians(C.headings(p, half=4))
    secs = []
    for a in range(3, len(p) - 3, 4):
        ci, cj = p[a]
        # across: perpendicular in (i, j)
        ui, uj = -np.sin(hd[a]), np.cos(hd[a])     # heading measured as atan2(dj, di)
        offs = np.arange(-14, 15)
        ii = np.clip(np.round(ci + ui * offs).astype(int), 0, H - 1)
        jj = np.clip(np.round(cj + uj * offs).astype(int), 0, W - 1)
        w_ = riv[ii, jj] & wet[ii, jj]
        if not w_[14]:
            continue
        lo = 14
        while lo > 0 and w_[lo - 1]:
            lo -= 1
        hi = 14
        while hi < 28 and w_[hi + 1]:
            hi += 1
        if lo == 0 or hi == 28:
            continue
        surf = float(np.median(water[ii[lo:hi + 1], jj[lo:hi + 1]]))
        depth = float(np.max(surf - terr[ii[lo:hi + 1], jj[lo:hi + 1]]))
        # each bank: the ground 1..6 blocks beyond the water's edge, above the water surface
        banks = []
        for side, edge in ((-1, lo), (1, hi)):
            prof = [terr[ii[edge + side * k], jj[edge + side * k]] - surf for k in range(1, 7)
                    if 0 <= edge + side * k <= 28]
            if len(prof) < 6:
                continue
            steps = np.abs(np.diff([0.0] + prof))
            banks.append(dict(rise1=prof[0], rise3=prof[2], rise6=prof[5], step_max=float(steps.max())))
        secs.append(dict(i=int(ci), j=int(cj), x=int(round(cj + G.x0)), z=int(round(ci + G.z0)),
                         width=int(hi - lo + 1), depth=depth, surface=surf, banks=banks))
    widths = [s["width"] for s in secs]
    depths = [s["depth"] for s in secs]
    b = [bk for s in secs for bk in s["banks"]]
    r1 = [bk["rise1"] for bk in b]; r3 = [bk["rise3"] for bk in b]; r6 = [bk["rise6"] for bk in b]
    st = [bk["step_max"] for bk in b]
    say(f"Alpine Mining II's river, green half: centre line {ss[-1]:.0f} blocks, {len(secs)} cross-sections every 4")
    say(f"  width: median {pct(widths, 50):.0f} (p10 {pct(widths, 10):.0f}, p90 {pct(widths, 90):.0f})")
    say(f"  depth below its surface: median {pct(depths, 50):.0f} (p10 {pct(depths, 10):.0f}, p90 {pct(depths, 90):.0f})")
    say(f"  bank above the water 1 / 3 / 6 blocks out: median {pct(r1, 50):.0f} / {pct(r3, 50):.0f} / {pct(r6, 50):.0f};"
        f" p90 {pct(r1, 90):.0f} / {pct(r3, 90):.0f} / {pct(r6, 90):.0f}")
    say(f"  steepest single step on a bank within 6: median {pct(st, 50):.0f}, p90 {pct(st, 90):.0f},"
        f" banks with a step of 4+: {np.mean(np.array(st) >= 4) * 100:.0f}%, of 3+: {np.mean(np.array(st) >= 3) * 100:.0f}%")
    surf = [s["surface"] for s in secs]
    drops = np.diff(surf)
    say(f"  surface from y {surf[0]:.0f} to y {surf[-1]:.0f}; level reaches: {np.mean(np.abs(drops) < 0.5) * 100:.0f}% of 4-block steps unchanged")
    return G, R, riv, secs, dict(length=float(ss[-1]), width_median=pct(widths, 50), width_p90=pct(widths, 90),
                                 depth_median=pct(depths, 50), depth_p90=pct(depths, 90),
                                 bank_rise1=pct(r1, 50), bank_rise3=pct(r3, 50), bank_rise6=pct(r6, 50),
                                 bank_step_median=pct(st, 50), bank_step_p90=pct(st, 90),
                                 bank_step4_share=float(np.mean(np.array(st) >= 4)))


def small_paths():
    """Path blocks in components or stretches under 3 wide: the sprayed small paths, against the 3-5 wide roads."""
    G, R = C.reference_grid("amii")
    pm = G.path
    dt = ndi.distance_transform_edt(pm)
    from skimage.morphology import skeletonize
    sk = skeletonize(pm)
    w = 2 * dt[sk] - 1
    narrow = w <= 2.5
    say(f"Alpine Mining II's path skeleton: {int(sk.sum())} blocks; width along it (2 x distance to edge - 1):"
        f" median {pct(w, 50):.1f}, p25 {pct(w, 25):.1f}, p75 {pct(w, 75):.1f}")
    say(f"  stretches 2.5 wide or less: {narrow.mean() * 100:.0f}% of the skeleton, their width median {pct(w[narrow], 50):.1f};"
        f" the rest median {pct(w[~narrow], 50):.1f}")
    # the narrow skeleton as runs: how long a small path is
    nm = np.zeros_like(sk); nm[sk] = narrow
    lab, n = ndi.label(nm, np.ones((3, 3)))
    sizes = ndi.sum(nm, lab, range(1, n + 1)) if n else []
    long_ = [int(s) for s in sizes if s >= 10]
    say(f"  narrow runs of 10+: {len(long_)}, length median {pct(long_, 50):.0f}, longest {max(long_) if long_ else 0}")
    return dict(width_median=pct(w, 50), narrow_share=float(narrow.mean()), narrow_width=pct(w[narrow], 50),
                wide_width=pct(w[~narrow], 50), narrow_runs=len(long_), narrow_run_median=pct(long_, 50))


def caves():
    """The cave footprint's passages: width across (2 x distance to its edge) and the air standing in them."""
    G, R = C.reference_grid("amii")
    cave = (G.g["cave"] >= 0) & (G.g["caveair"] >= 2) & G.land
    cave &= ~G.struct
    lab, n = ndi.label(cave, np.ones((3, 3)))
    sizes = ndi.sum(cave, lab, range(1, n + 1))
    big = lab == (int(np.argmax(sizes)) + 1)
    from skimage.morphology import skeletonize
    sk = skeletonize(big)
    dt = ndi.distance_transform_edt(big)
    w = 2 * dt[sk] - 1
    air = G.g["caveair"][sk]
    depth = (G.g["terr"] - G.g["cave"])[sk]
    say(f"Alpine Mining II's largest cave: {int(big.sum())} columns; passage width along its skeleton median {pct(w, 50):.1f}"
        f" (p25 {pct(w, 25):.1f}, p75 {pct(w, 75):.1f}); air standing in a column median {pct(air, 50):.0f}"
        f" (p25 {pct(air, 25):.0f}, p75 {pct(air, 75):.0f}); floor below the terrain median {pct(depth, 50):.0f}")
    return dict(columns=int(big.sum()), width_median=pct(w, 50), width_p25=pct(w, 25), width_p75=pct(w, 75),
                air_median=pct(air, 50), air_p25=pct(air, 25), air_p75=pct(air, 75), floor_depth=pct(depth, 50))


def draw_river(G, R, riv, secs, path):
    s = 3
    arr = R.base_image(G)
    arr[riv & ~G.wet] = [120, 160, 230]
    H, W = G.hi.shape
    img = Image.fromarray(np.clip(np.transpose(arr, (1, 0, 2))[::-1], 0, 255).astype(np.uint8).copy())
    big = img.resize((H * s, W * s), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for sc in secs:
        P = lambda i, j: (i * s + s // 2, (W - 1 - j) * s + s // 2)
        x, y = P(sc["i"], sc["j"])
        col = (255, 60, 60) if any(b["step_max"] >= 4 for b in sc["banks"]) else (255, 255, 0)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=col)
    big = big.crop((int((30 - G.z0) * s), 0, big.size[0], big.size[1]))
    d = ImageDraw.Draw(big)
    d.text((6, 4), "Alpine Mining II's river, green half: a dot every 4 blocks of its centre line; red where a bank has a"
           " step of 4 or more within 6 blocks of the water", fill=(255, 255, 255))
    big.save(path)


def main():
    res = {}
    res["footprint"] = footprint()
    G, R, riv, secs, res["river"] = river_sections()
    res["small_paths"] = small_paths()
    res["cave"] = caves()
    try:
        draw_river(G, R, riv, secs, os.path.join(C.RENDERS, "amii-river.png"))
    except Exception as e:      # the picture is a convenience; the numbers are the result
        say("(river picture failed:", e, ")")
    res["river_sections"] = secs
    with open(os.path.join(C.RENDERS, "amii-measures.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    with open(os.path.join(C.RENDERS, "amii-measures.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
