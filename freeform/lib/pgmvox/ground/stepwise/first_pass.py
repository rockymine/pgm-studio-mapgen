"""Steps 3-4, the first pass: small two-click lofts from the path's edge, bays given right of way, no crossings or
crowding, far clicks moving on along the path; then seated against the flat areas."""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage as ndi

from pgmvox.ground import arceon as A

from .board import STAGE_ID
from .road import at, edge_line, road_cols, stations


def band_at(band, side, z):
    """The band's distance out and height over the path's edge on one side at the path's z, interpolated."""
    st = band[side]
    zs = [p[0] for p in st]
    return float(np.interp(z, zs, [p[1] for p in st])), float(np.interp(z, zs, [p[2] for p in st]))


def crosses(f, g):
    """Whether two frames' lines, seen from above, cross."""
    def o(a, b, c):
        return (b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])
    a, b, c, d = f[0], f[1], g[0], g[1]
    return (o(a, b, c) * o(a, b, d) < 0) and (o(c, d, a) * o(c, d, b) < 0)


def bay_apices(E, d=8.0, least=0.7):
    """Where this side of the path is the inside of a bend: frames d out from its edge draw together there. The
    deepest point of each bay gets a frame."""
    e, n, sv = np.asarray(E["e"], float), np.asarray(E["n"], float), np.asarray(E["s"], float)
    far = e + n * d
    step = max(1, int(round(len(sv) / max(sv[-1] - sv[0], 1) * 2)))
    ratio = np.ones(len(sv))
    for i in range(step, len(sv) - step):
        a = np.linalg.norm(far[i + step] - far[i - step])
        b = np.linalg.norm(e[i + step] - e[i - step]) + 1e-9
        ratio[i] = a / b
    found = []
    lab, k = ndi.label(ratio < least)
    for r in range(1, k + 1):
        idx = np.nonzero(lab == r)[0]
        j = idx[np.argmin(ratio[idx])]
        found.append((float(sv[j]), float(ratio[j])))
    out = []
    for s_, r_ in sorted(found):                             # one bend read as two bays is one bay: the deeper
        if out and s_ - out[-1][0] < 6:
            if r_ < out[-1][1]:
                out[-1] = (s_, r_)
            continue
        out.append((s_, r_))
    return [s_ for s_, _ in out]


def _backward(prev_fr, new_fr):
    """The new frame's far click lands behind the previous one's, seen along the path between them."""
    t = new_fr[0][[0, 2]] - prev_fr[0][[0, 2]]
    t = t / (np.linalg.norm(t) + 1e-9)
    return float((new_fr[1][[0, 2]] - prev_fr[1][[0, 2]]) @ t) < 1.0


def first_pass(V, road, side, flat_m, rng, band, tuning, seam, inside=None, other=None, breaks=None):
    """The frames of the first pass on one side, each with how its far click was chosen: on a flat area's rim, past
    the board's edge, across a flat area to the edge, at the band's distance, or in a bay. `seam`: the board's
    symmetry (`sym.Sym`) or None; a column behind a seam is the rest of the board, not an edge. `inside`: the
    board's land as a mask (an outline, a gap), for a board that is not a rectangle; a column outside it is past the
    edge. `other`: the columns of the board's other roads, which a frame ends on as on a flat area's rim; a frame
    that meets one closer than the shortest frame, or starts within 2 blocks of one, is left out, so a branch never
    lofts across the road it leaves.

    `breaks`, a list, is given the index of every returned frame that follows a junction: frames were left out there
    for another road, so the lofts stop before it and start again after it (`lay_first_pass`), and no loft spans the
    junction from the frames either side."""
    T = tuning

    def off(qi, qk):
        return not (0 <= qi < V.nx and 0 <= qk < V.nz) or (inside is not None and not inside[qi, qk])
    MIN_LEN, SLIVER, SLIVER_FLAT, OVERSHOOT = T["min_len"], T["sliver"], T["sliver_flat"], T["overshoot"]
    AIM_EDGE, FAR_SLOPE, MIN_FAR, MIN_NEAR = T["aim_edge"], T["far_slope"], T["min_far"], T["min_near"]
    X0, Z0 = V.x0, V.z0
    E = edge_line(road, side)
    road_m = road_cols(V)
    by_other = ndi.binary_dilation(other, iterations=2) if other is not None else None
    h = V.top()
    sts = list(stations(E["s"][0], E["s"][-1], rng, step=(3.0, 5.0)))
    bays = bay_apices(E)
    sts = sorted(set(sts) | set(bays))
    frames = []
    junction = False                                         # frames were left out for another road since the last
    for s in sts:
        forced = s in bays
        i = at(E, s)
        e, y, nrm = E["e"][i], E["y"][i], np.asarray(E["n"][i], float)
        if by_other is not None:                             # where two roads join, neither lofts from its edge
            ei, ek = int(round(e[0])) - X0, int(round(e[1])) - Z0
            if 0 <= ei < V.nx and 0 <= ek < V.nz and by_other[ei, ek]:
                junction = True
                continue
        d, rise = band_at(band, side, e[1])
        d += rng.uniform(-1, 1)
        rise = round(rise + rng.uniform(-0.6, 0.6))
        hit, edge_at, behind = None, None, False             # walk out from the edge: what lies within reach
        t = 1.0
        while t <= d + max(SLIVER, SLIVER_FLAT):
            q = e + nrm * t
            qi, qk = int(round(q[0])) - X0, int(round(q[1])) - Z0
            if seam and not seam.drawn(qi + X0, qk + Z0):    # behind the seam is the other half: the middle has it
                behind = True
                break
            if off(qi, qk):
                edge_at = t - 0.5
                break
            if flat_m[qi, qk] or (other is not None and other[qi, qk]):
                hit = (t, qi, qk)
                break
            t += 0.5
        if behind:
            continue
        if hit is not None and other is not None and other[hit[1], hit[2]] and hit[0] < MIN_LEN:
            continue                                         # another road hugs this one: no frame between them
        if hit is not None and hit[0] < MIN_LEN:             # a flat area hugs the path: aim across it to the edge
            t2 = hit[0]
            while True:
                q = e + nrm * t2
                qi, qk = int(round(q[0])) - X0, int(round(q[1])) - Z0
                if off(qi, qk):
                    break
                t2 += 0.5
            if t2 - 0.5 > MIN_LEN and t2 - 0.5 <= AIM_EDGE:
                p = e + nrm * (t2 - 0.5 + OVERSHOOT)
                far, how = (p[0], y + rise, p[1]), "across a flat area to the board's edge"
            else:
                continue
        elif hit is not None and hit[0] <= d + SLIVER_FLAT:
            t, qi, qk = hit
            p = e + nrm * t
            far, how = (p[0], float(h[qi, qk]), p[1]), "on a flat area's rim"
        elif edge_at is not None and edge_at <= d + SLIVER:
            p = e + nrm * max(d, edge_at + OVERSHOOT)            # aim past the edge; the loft is cut at it
            far, how = (p[0], y + rise, p[1]), "past the board's edge"
        else:
            p = e + nrm * d
            far, how = (p[0], y + rise, p[1]), "at the band's distance"
        qi, qk = int(np.clip(round(p[0]) - X0, 0, V.nx - 1)), int(np.clip(round(p[1]) - Z0, 0, V.nz - 1))
        if road_m[qi, qk]:
            continue                                         # the path bends back into the frame: no frame here
        fr = np.array([(e[0], y, e[1]), far], float)
        if np.hypot(fr[1][0] - fr[0][0], fr[1][2] - fr[0][2]) < MIN_LEN:
            continue                                         # no frame shorter than MIN_LEN, whatever it ends on
        if frames:                                           # points never crowd: far clicks 3 apart, path clicks 2.5
            prev = frames[-1][0]
            close = (np.hypot(*(fr[1][[0, 2]] - prev[1][[0, 2]])) < MIN_FAR or
                     np.hypot(*(fr[0][[0, 2]] - prev[0][[0, 2]])) < MIN_NEAR)
            if close and not forced:
                continue
            while close and frames and not frames[-1][2]:    # a bay's frame has the right of way
                junction |= frames.pop()[3]
                if not frames:
                    break
                prev = frames[-1][0]
                close = (np.hypot(*(fr[1][[0, 2]] - prev[1][[0, 2]])) < MIN_FAR or
                         np.hypot(*(fr[0][[0, 2]] - prev[0][[0, 2]])) < MIN_NEAR)
        if frames and _backward(frames[-1][0], fr):          # far clicks move on along the path, as path clicks do
            if not forced:
                continue
            while frames and not frames[-1][2] and _backward(frames[-1][0], fr):
                junction |= frames.pop()[3]
        if frames:                                           # neighbouring far clicks climb at most FAR_SLOPE a block
            prev = frames[-1][0]
            dist = float(np.hypot(*(fr[1][[0, 2]] - prev[1][[0, 2]])))
            lim = FAR_SLOPE * dist
            dy = fr[1][1] - prev[1][1]
            if abs(dy) > lim and how != "on a flat area's rim":
                fr[1][1] = prev[1][1] + math.copysign(math.floor(lim), dy)
        if frames:                                           # inside a bend: never cross the frame before
            prev = frames[-1][0]
            tt = float(np.hypot(fr[1][0] - fr[0][0], fr[1][2] - fr[0][2]))
            while tt > 2 and (crosses(prev, fr) or np.hypot(*(fr[1][[0, 2]] - prev[1][[0, 2]])) < 1.5):
                tt -= 0.5
                u = (fr[1][[0, 2]] - fr[0][[0, 2]]) / (np.linalg.norm(fr[1][[0, 2]] - fr[0][[0, 2]]) + 1e-9)
                fr[1][0], fr[1][2] = fr[0][0] + u[0] * tt, fr[0][2] + u[1] * tt
                how = "at the band's distance" if how == "on a flat area's rim" else how
            if crosses(prev, fr) and not forced:
                continue
        frames.append((fr, how, forced, junction))
        junction = False
    out = [(f, ("in a bay" if forced else how)) for f, how, forced, _j in frames]
    keep, after_junction, carry = [], [], False              # a flat area is joined by a run of frames, or by none
    for j, (f, how) in enumerate(out):
        carry |= frames[j][3]
        if how == "on a flat area's rim":
            before = j > 0 and out[j - 1][1] == how
            after = j + 1 < len(out) and out[j + 1][1] == how
            if not (before or after):
                continue
        if carry and keep:
            after_junction.append(len(keep))
        carry = False
        keep.append((f, how))
    if breaks is not None:
        breaks.extend(after_junction)
    return keep


def small_lofts(cv, frames, name, skip, size=7):
    """Frames laid as small lofts of `size`, each starting on the last frame of the one before."""
    V = cv.V
    k, n = 0, 0
    while k < len(frames) - 1:
        part = frames[k:k + size]
        if len(part) >= 2:
            cv.step(f"{name} {n + 1}", lambda p=part: A.loft(V, p, A.TERRAIN, down=True, skip_cols=skip))
            n += 1
        k += size - 1
    return n


def seat(V, flat_m, floor, reach=3):
    """The first pass's last `reach` blocks before a flat area graded to the rim's height, cut or filled."""
    h = V.top().astype(int)
    road = road_cols(V)
    d, idx = ndi.distance_transform_edt(~flat_m, return_indices=True)
    n = 0
    for i, k in zip(*np.nonzero((d > 0) & (d <= reach) & ~road & ~flat_m & (h > floor))):
        rim = h[idx[0][i, k], idx[1][i, k]]
        w = (d[i, k] - 0.5) / reach
        y = int(round(rim * (1 - w) + h[i, k] * w))
        if y > h[i, k]:
            V.a[i, h[i, k] + 1:y + 1, k] = A.TERRAIN
        elif y < h[i, k]:
            V.a[i, y + 1:, k] = A.AIR
        n += int(y != h[i, k])
    return n


def lay_first_pass(cv, passes, flat_m, floor, breaks=None):
    """Both sides' frames lofted, east then west, never over the path or a flat area; then the pass seated round the
    flat areas (the flat stage's top blocks, not the middle's or a mouth's). `breaks` ({side: [index, ...]}, as
    `first_pass` gives them) splits a side's frames into runs lofted apart, so no loft spans a junction."""
    V = cv.V
    for side, fr in passes.items():
        cuts = [0] + sorted((breaks or {}).get(side, [])) + [len(fr)]
        for n, (a, b) in enumerate(zip(cuts, cuts[1:])):
            name = f"the first pass, {side}" + (f", after junction {n}" if n else "")
            small_lofts(cv, [f for f, _ in fr[a:b]], name, road_cols(V) | flat_m)
    top = V.top()
    st = cv.stage[np.arange(V.nx)[:, None], top, np.arange(V.nz)[None, :]]
    seated = st == STAGE_ID["flat"]
    cv.step("the first pass, seated round the flat areas", lambda: seat(V, seated, floor))
