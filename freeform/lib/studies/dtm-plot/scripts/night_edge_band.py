"""The second crease the author sees: the mountain's flank running straight along the board's edge. Read as the band
within 20 blocks of an edge, row by row across it.

    python night_edge_band.py      # night/renders/edge-band-readings.txt

For every row across the band (a line square to the edge), the steepest place on it, after a 1-block blur. Where the
steepest place stays within a block of where it was on the row before, row after row, the flank's break runs parallel
to the edge: a straight segment along it. The reading is the longest such run, the share of rows in runs of 12 or more,
and how far the break wanders over the whole edge (its spread, the 10th to the 90th percentile of its distance from the
edge). Beside it, how alike the rows' profiles are: the median correlation between each row's profile and the one 8
rows on, both less their straight-line rise, which is near 1 where the band is the same shape repeated and lower
where it changes as it goes.
"""
from __future__ import annotations

import os

import numpy as np
from scipy import ndimage as ndi

import night_common as C

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def band_rows(h, side, band=20):
    """The band's rows, each ordered from inside out to the edge; side 'x0', 'x1' (first axis) or 'z0', 'z1'."""
    a = h if side[0] == "x" else h.T
    a = a if side[1] == "1" else a[::-1]
    return a[-band:, :].T          # [row, distance in -> edge]


def detrend(p):
    """A row's profile less its straight-line fit: what is left is its shape, not its overall rise."""
    t = np.arange(len(p))
    return p - np.polyval(np.polyfit(t, p, 1), t)


def edge_band(h, side, band=20, least=12, skip=None):
    """The straightness of the slope along one edge of h [x, z]: the steepest place on each row across the band."""
    hs = ndi.gaussian_filter(h.astype(float), 1.0)
    rows = band_rows(hs, side, band)
    ok = np.ones(len(rows), bool) if skip is None else ~band_rows(skip, side, band).any(axis=1)
    d = np.abs(np.diff(rows, axis=1))
    pos = np.argmax(d, axis=1).astype(float)
    steep = d.max(axis=1)
    live = ok & (steep >= 0.35)                  # rows with a slope worth calling a flank
    runs, cur = [], 0
    for k in range(len(rows)):
        if live[k] and k and live[k - 1] and abs(pos[k] - pos[k - 1]) <= 1:
            cur += 1
        else:
            if cur:
                runs.append(cur + 1)
            cur = 0
    if cur:
        runs.append(cur + 1)
    long_rows = sum(r for r in runs if r >= least)
    cors = []
    for k in range(len(rows) - 8):
        if ok[k] and ok[k + 8]:
            p, q = detrend(rows[k]), detrend(rows[k + 8])
            if p.std() > 0.3 and q.std() > 0.3:
                cors.append(float(np.corrcoef(p, q)[0, 1]))
    dist = band - 1 - pos[live]
    return dict(longest=max(runs) if runs else 0, straight=100.0 * long_rows / max(live.sum(), 1),
                spread=float(np.percentile(dist, 90) - np.percentile(dist, 10)) if live.any() else 0.0,
                alike=float(np.median(cors)) if cors else float("nan"), flank=100.0 * live.mean(), pos=pos, live=live)


def fmt(r):
    return (f"flank on {r['flank']:3.0f}% of rows; longest straight run {r['longest']:3d} rows, {r['straight']:3.0f}% of "
            f"the flank in runs of 12+; the break wanders {r['spread']:4.1f} blocks; rows alike {r['alike']:.2f}")


def main():
    import night_am_tin as AT
    import night_loft_design as D
    import night_read as RD
    say("== the band within 20 of an edge, row by row: is the slope's break straight along the edge?")
    for name, label, sides in (("amii", "Alpine Mining II", ("x0", "x1")), ("am", "Alpine Mining", ("x0", "x1"))):
        G, t, s, l = AT.bare(name)
        lo = -10 if name == "amii" else 80
        h = t[lo - G.z0:, :].T
        if name == "amii":
            h = h[1:-1]                          # the grid's outer columns are past the land
        else:
            h = h[:-3]
        for sd in sides:
            say(f"   {label:18s} edge {sd}: " + fmt(edge_band(h, sd)))
    for tag, apron, hills in (("ridge-alone", False, False), ("ridge-apron", True, False),
                              ("ridge-integrated", True, True)):
        rng = np.random.default_rng(11)
        V, J, road = D.setup()
        fb = D.base_frames(road, np.random.default_rng(1))
        B0 = V.copy(); J0 = C.A.BlockJournal(B0); D.loft(B0, J0, "base", fb); base_h = B0.top()
        D.ridge_with_gullies(V, J, fb)
        if apron:
            D.loft(V, J, "apron", D.apron_frames(V, base_h, rng, inset=4), ring=True)
        if hills:
            for (hx, hz, hr, ax, az) in ((-6, 36, 9, 11, 13), (38, 126, 8, 9, 11), (-8, 124, 7, 10, 10)):
                D.loft(V, J, "hill", D.hill_frames(hx, hz, hr, ax, az, base_h, V, rng))
        h = V.top()
        r = edge_band(h, "x1")
        say(f"   design {tag:18s} edge x1 (east, the mountain's side): " + fmt(r))
        rb = edge_band(base_h, "x1")
        if tag == "ridge-alone":
            say(f"   design {'base alone':18s} edge x1: " + fmt(rb))
        # where the straight runs are, for the picture
        pos, live = r["pos"], r["live"]
        k0 = None
        segs = []
        for k in range(1, len(pos)):
            st = live[k] and live[k - 1] and abs(pos[k] - pos[k - 1]) <= 1
            if st and k0 is None:
                k0 = k - 1
            if (not st or k == len(pos) - 1) and k0 is not None:
                if k - k0 >= 12:
                    segs.append((k0, k, float(np.median(pos[k0:k]))))
                k0 = None
        say("      straight runs of 12+ (z from..to, blocks in from the edge): " +
            ", ".join(f"z {a + V.z0}..{b + V.z0} at {19 - p:.0f}" for a, b, p in segs))
    with open(os.path.join(C.RENDERS, "edge-band-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
