"""Design 10: the land lofted the author's way, from the road outward, in small lofts of two-click frames.

    python design10.py                 # readings and renders (renders/design10/)
    python design10.py <world-dir>     # and the world: one copy per step, all in one line along x

From the author's lapis lofts on design 9 and the author's account of them (`design8-notes.md`):

1. **Small lofts of two-click frames.** Each frame is one decision about the ground's angle at that place.
2. **The land starts at the road's edge.** On each side, frames every 3 to 5 blocks along the road, each from the road's
   edge to a point a few blocks out whose height sets the ground there: a wall, a slope, flat, a dip. They are laid as
   small lofts of about seven frames, each sharing its last frame with the next, so the stretches meet without a seam.
3. **A flat area is a fabric with a bend in it,** not straight sides, and it joins the land by a ring of two-click frames
   from its rim blocks outward, in order round it, stopping where the road comes in.
4. **The rest of the land is lofted out to the board's edges as before** (the author likes the mountains), but its first
   frame lies on the outer edge of the road's band, the blocks already there, not on the road's edge.
5. **Then the seams the reading finds are fixed in place, one-block holes and bumps cleaned up, and long straight lines
   rounded off** as a hand would.

Kept from design 9: the monument floating 4 over the ground, three high; the village shelf at the path's height (16);
the spawn pad 4 blocks west. The back-east is no longer a rectangle of fabric: the road's band there is a gently tilted
sheet, and the land behind it is lofted to the high ground at the board's far side.
"""
from __future__ import annotations

import math
import os
import sys
import tempfile

import numpy as np
from scipy import ndimage as ndi

import design7 as D7
import design9 as D9
import night_board as B
import night_board4 as B4
import night_board5 as B5
import night_design4 as D4
import night_design6 as D6
import night_read as RD
import seams7 as SM

A = D7.A
X0, X1, Z0, Z1, FLOOR = D7.X0, D7.X1, D7.Z0, D7.Z1, D7.FLOOR
HERE = D7.HERE
OUTDIR = os.path.join(HERE, "..", "renders", "design10")
NY = 64
LAPIS = D9.LAPIS
SEAM_FIXES = False
ROAD = D9.ROAD
PLACES = D9.PLACES
VILLAGE_PATH = D9.VILLAGE_PATH


def bent(frames, bends):
    """A fabric's frames with their ends pulled out or in: bends[(frame, end)] = blocks along the frame (u)."""
    out = []
    for j, fr in enumerate(frames):
        fr = [list(p) for p in fr]
        for end, idx in ((0, 0), (1, -1)):
            if (j, end) in bends:
                fr[idx][0] += bends[(j, end)] * (1 if end == 1 else -1)
        out.append([tuple(p) for p in fr])
    return out


# the flat areas: design 9's, each with a bend so no side runs straight; the back-east is no longer one of them
FLATS = []
for F in D9.FABRICS:
    F = dict(F)
    F["frames"] = bent(F["frames"], {"monument": {(1, 1): 2, (2, 0): -2, (3, 1): 1},
                                     "spawn": {(1, 0): 2, (2, 1): -2, (0, 1): 1},
                                     "village": {(1, 1): -2, (2, 0): 3, (3, 1): 2}}[F["name"]])
    FLATS.append(F)
for F in D9.FLATS:
    if F["name"] == "back-east":
        continue
    F = dict(F)
    F["frames"] = bent(F["frames"], {"east shelf": {(1, 1): -3, (2, 0): 2, (3, 1): 2},
                                     "west terrace": {(1, 0): 2, (2, 1): -2}}[F["name"]])
    FLATS.append(F)

# the road's band, per side, keyed by the road's z: the frame's far click, blocks out and height above the road's edge,
# interpolated between these stops, a block of noise in each. Where the author lofted beside the road on design 9, the
# stops are the author's frames: west on the climb, 4-5 up over 6-10, tapering to 1-2 by the monument; west at the
# back, 5-6 up over 4-5; east at the back, 6-8 up toward the high ground.
BAND = {
    "east": [(0, 8, 0), (25, 9, -1), (38, 6, 1), (48, 3, 3), (62, 3.5, 4), (74, 5, 2), (86, 8, 2), (100, 10, 2),
             (118, 12, 5), (132, 12, 7), (148, 10, 6)],
    "west": [(0, 6, 1), (22, 7, 2), (40, 6, 2), (54, 6, 4), (60, 7, 5), (66, 9, 5), (74, 10, 4), (81, 12, 3),
             (89, 7, 2), (95, 3, 1), (104, 4, 5), (112, 4, 6), (121, 4, 4), (135, 6, 3), (148, 5, 1)],
}


def band_at(side, z):
    st = BAND[side]
    zs = [p[0] for p in st]
    return float(np.interp(z, zs, [p[1] for p in st])), float(np.interp(z, zs, [p[2] for p in st]))


class Board(D9.Board):
    def __init__(self):
        super().__init__()


def lay_flat(bd, F):
    """A flat area's fabric, no skirt: the frames lofted, missed columns set at their neighbours' height."""
    V = bd.V
    fr = D6.fabric_frames(dict(F, gu=0.0, gv=0.0), F["base"])
    hb = V.top().copy()
    bd.step(f"the {F['name']} flat area", lambda: A.loft(V, fr, A.TERRAIN, down=True, per_block=4), intent="plateau")
    changed = V.top() != hb
    m = ndi.binary_fill_holes(ndi.binary_closing(changed, iterations=1))
    h = V.top()
    _d, idx = ndi.distance_transform_edt(~changed, return_indices=True)
    for i, k in zip(*np.nonzero(m & ~changed)):
        y = h[idx[0][i, k], idx[1][i, k]]
        V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
    return m


def small_lofts(bd, frames, name, skip, size=7):
    """Frames laid as small lofts of `size`, each starting on the last frame of the one before."""
    V = bd.V
    k, n = 0, 0
    while k < len(frames) - 1:
        part = frames[k:k + size]
        if len(part) >= 2:
            bd.step(f"{name} {n + 1}", lambda p=part: A.loft(V, p, A.TERRAIN, down=True, skip_cols=skip))
            n += 1
        k += size - 1
    return n


def band(bd, road, side, flat_m, rng):
    """The road's band on one side: two-click frames from the road's edge out, small lofts along it. Returns the far
    clicks along the road's arc, for the land beyond to start from."""
    V = bd.V
    S = D4.Side(road, side)
    E = S.E
    s0, s1 = E["s"][0], E["s"][-1]
    sts = B5.stations(s0, s1, rng, step=(3.0, 5.0))
    frames, outer = [], []
    road_m = RD.road_cols(V)
    for s in sts:
        i = S.i(s)
        e, y, nrm = E["e"][i], E["y"][i], E["n"][i]
        d, rise = band_at(side, e[1])
        d += rng.uniform(-1, 1)
        rise = round(rise + rng.uniform(-0.6, 0.6))
        p = e + nrm * d
        ii, kk = int(round(p[0])) - X0, int(round(p[1])) - Z0
        ii, kk = int(np.clip(ii, 0, V.nx - 1)), int(np.clip(kk, 0, V.nz - 1))
        hy = y + rise
        if flat_m[ii, kk]:                                   # it reaches a flat area: end on the area's own blocks
            hy = int(V.top()[ii, kk])
        frames.append(np.array([(e[0], y, e[1]), (p[0], hy, p[1])], float))
        outer.append((s, p[0], hy, p[1]))
    small_lofts(bd, frames, f"the land along the road, {side}", road_m | flat_m)
    return outer


def ring(bd, F, m, plan, rng, skip):
    """Two-click frames from a flat area's rim outward, in order round it, as small lofts; the ring stops where the
    road is, so it opens there."""
    V = bd.V
    h = V.top()
    road_m = RD.road_cols(V)
    rim = m & ~ndi.binary_erosion(m)
    ii, kk = np.nonzero(rim)
    c = np.array([ii.mean(), kk.mean()])
    ang = np.arctan2(kk - c[1], ii - c[0])
    order = np.argsort(ang)
    pts = np.column_stack([ii[order], kk[order]])
    per = len(pts)
    stepn = max(1, int(round(per / max(per / 4.0, 6))))
    picks = pts[::stepn]
    frames, runs = [], []
    for p in picks:
        if ndi.binary_dilation(road_m, iterations=2)[p[0], p[1]]:
            if frames:
                runs.append(frames); frames = []
            continue
        u = p - c
        u /= np.linalg.norm(u) + 1e-9
        d = rng.uniform(4, 6)
        q = p + u * d
        while d > 1.5:
            qi, qk = int(round(q[0])), int(round(q[1]))
            if 0 <= qi < V.nx and 0 <= qk < V.nz and not road_m[qi, qk] and not m[qi, qk]:
                break
            d -= 0.5
            q = p + u * d
        qi, qk = int(np.clip(round(q[0]), 0, V.nx - 1)), int(np.clip(round(q[1]), 0, V.nz - 1))
        far = int(h[qi, qk]) if h[qi, qk] > FLOOR else int(plan[qi, qk])   # the land there, or as it will be
        rim_y = int(h[p[0], p[1]])
        far = rim_y + int(np.clip(far - rim_y, -1, 3))       # a ring rises gently off its shelf: never a wall
        frames.append(np.array([(p[0] + X0, h[p[0], p[1]], p[1] + Z0), (q[0] + X0, far, q[1] + Z0)], float))
    if frames:
        runs.append(frames)
    if len(runs) > 1 and runs[0] and runs[-1] and not ndi.binary_dilation(road_m, iterations=2)[picks[0][0], picks[0][1]]:
        runs[0] = runs[-1] + runs[0]                          # the ring closes round where the road is not
        runs = runs[:-1]
    n = 0
    for fr in runs:
        if len(fr) >= 2:
            n += small_lofts(bd, fr, f"the ring round the {F['name']}", skip, size=6)
    return n


BOUNDS = D7.BOUNDS                 # the land beyond the village keeps its height: only the pit came down


class BandSide(D4.Side):
    """A side of the road whose 'road' line is the outer edge of the band already laid there."""
    def __init__(self, road, side, outer):
        super().__init__(road, side)
        self.o = np.array(outer)

    def road(self, s):
        j = int(np.argmin(np.abs(self.o[:, 0] - s)))
        return np.array([self.o[j, 1], self.o[j, 2], self.o[j, 3]])


def rest(bd, road, outers, keep_out, rng):
    V = bd.V
    for k in range(len(D7.CUTS) - 1):
        for side in ("east", "west"):
            Sd = BandSide(road, side, outers[side])
            ss = [Sd.E["s"][0]] + [Sd.s_at_z(z) for z in D7.CUTS[1:-1]] + [Sd.E["s"][-1]]
            bl = [D4.boundary(Sd, s, spec) for s, spec in zip(ss, BOUNDS[side])]
            for p in bl[0][1:]:
                p[2] = Z0
            for p in bl[-1][1:]:
                p[2] = Z1
            how, why, spec = D9.SECTIONS[(side, k)]
            fr = (D4.across_section(Sd, ss[k], ss[k + 1], bl[k], bl[k + 1], rng) if how == "across" else
                  D4.along_section(Sd, ss[k], ss[k + 1], bl[k], bl[k + 1], spec, rng))
            bd.step(f"the {side} land beyond the band, z {D7.CUTS[k]}..{D7.CUTS[k + 1]}",
                    lambda fr=fr: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=keep_out))


def loft_set(V, frames, skip):
    """A loft laid over ground already there, its surface set as the new ground: filled up to it, and cut down to it
    where the old ground stood higher, as the author breaks blocks by hand round a loft. Returns columns changed."""
    W = A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny)
    A.loft(W, frames, A.TERRAIN, down=False)
    lofted = (W.a != A.AIR).any(axis=1) & ~skip
    wt = W.top()
    h = V.top()
    n = 0
    for i, k in zip(*np.nonzero(lofted)):
        y = int(wt[i, k])
        if y == h[i, k]:
            continue
        if y > h[i, k]:
            V.a[i, h[i, k] + 1:y + 1, k] = A.TERRAIN
        else:
            V.a[i, y + 1:, k] = A.AIR
        n += 1
    return n


def meet(bd, starts, inner, skip, name, reach=4.0, size=6):
    """Lofts spanning the meeting of a laid shape and the land beyond it: for each start (a point, an outward
    direction), a frame from the shape's outer edge (the last of its own columns) out `reach` to the land, both
    clicks on the blocks as they stand; laid as small lofts that set the ground."""
    V = bd.V
    h = V.top()
    frames = []
    for p, u in starts:
        d = 0.0
        while d < 20:
            q = p + u * d
            i, k = int(round(q[0])), int(round(q[1]))
            if not (0 <= i < V.nx and 0 <= k < V.nz) or not inner[i, k]:
                break
            d += 0.5
        a_ = p + u * max(d - 0.5, 0)
        b_ = a_ + u * reach
        ia, ka = int(np.clip(round(a_[0]), 0, V.nx - 1)), int(np.clip(round(a_[1]), 0, V.nz - 1))
        ib, kb = int(np.clip(round(b_[0]), 0, V.nx - 1)), int(np.clip(round(b_[1]), 0, V.nz - 1))
        if skip[ib, kb]:
            frames.append(None)
            continue
        frames.append(np.array([(a_[0] + X0, h[ia, ka], a_[1] + Z0), (b_[0] + X0, h[ib, kb], b_[1] + Z0)], float))
    runs, cur = [], []
    for f in frames:
        if f is None:
            if cur:
                runs.append(cur); cur = []
        else:
            cur.append(f)
    if cur:
        runs.append(cur)
    n = 0
    for fr in runs:
        k = 0
        while k < len(fr) - 1:
            part = fr[k:k + size]
            if len(part) >= 2:
                bd.step(f"{name} {n + 1}", lambda p_=part: loft_set(V, p_, skip))
                n += 1
            k += size - 1
    return n


def rim_starts(m, step=4.0):
    """Points round a flat area's rim, in order, each with its outward direction."""
    rim = m & ~ndi.binary_erosion(m)
    ii, kk = np.nonzero(rim)
    c = np.array([ii.mean(), kk.mean()])
    order = np.argsort(np.arctan2(kk - c[1], ii - c[0]))
    pts = np.column_stack([ii[order], kk[order]]).astype(float)
    pick = pts[::max(1, int(round(step)))]
    out = []
    for p in pick:
        u = p - c
        out.append((p, u / (np.linalg.norm(u) + 1e-9)))
    return out


def road_starts(road, side, step=4.0):
    E = D4.Side(road, side).E
    out = []
    for s in np.arange(E["s"][0], E["s"][-1], step):
        i = B5.at(E, s)
        e, nrm = E["e"][i], E["n"][i]
        out.append((np.array([e[0] - X0, e[1] - Z0]), np.array(nrm, float)))
    return out


def round_lines(V, keep, least=20):
    """Long straight lines rounded off as a hand would: along every straight crease of `least`+ blocks, the ground
    within 2 of it moved at most a block toward its smoothed height."""
    h = V.top().astype(int)
    road = RD.road_cols(V)
    lines, _ = RD.creases(h, ~road, least=least)
    band_m = np.zeros(h.shape, bool)
    for a, b, c, d, _L in lines:
        n = int(max(abs(c - a), abs(d - b))) + 1
        for t in np.linspace(0, 1, n):
            band_m[int(round(a + (c - a) * t)), int(round(b + (d - b) * t))] = True
    band_m = ndi.binary_dilation(band_m, iterations=2) & ~road & ~keep
    target = np.round(ndi.gaussian_filter(h.astype(float), 1.5)).astype(int)
    moved = 0
    for i, k in zip(*np.nonzero(band_m)):
        dy = int(np.clip(target[i, k] - h[i, k], -1, 1))
        if dy > 0:
            V.a[i, h[i, k] + 1, k] = A.TERRAIN; moved += 1
        elif dy < 0:
            V.a[i, h[i, k], k] = A.AIR; moved += 1
    return moved, len(lines)


def build():
    S7, _r, _m = D7.build()
    plan = S7.V.top()
    bd = Board()
    V = bd.V
    rng = np.random.default_rng(10)
    bd.step("the rectangle", lambda: V.fill_floor(FLOOR, A.TERRAIN), intent="base")
    bd.shot("rectangle")
    _p = D7.PLACES; D7.PLACES = PLACES
    D7.mark_places(V, height=True)
    bd.shot("places at their heights")
    D7.clear_marks(V)
    road = dict(knots=np.array(ROAD), width=D7.ROAD_WIDTH, c=B.curve(np.array(ROAD)), name="road")
    bd.step("the road", lambda: B4.lay_road(V, bd.J, "road", road), intent="road")
    vp = dict(knots=np.array(VILLAGE_PATH), width=3, c=B.curve(np.array(VILLAGE_PATH)), name="village path")
    bd.step("the village path", lambda: B4.lay_road(V, bd.J, "village path", vp), intent="road")
    D7.mark_places(V, height=True)
    bd.shot("road and village path")
    D7.clear_marks(V)
    D7.PLACES = _p
    masks = {}
    flat_m = np.zeros((V.nx, V.nz), bool)
    for F in FLATS:
        if F.get("base") is None:
            D9.flat_frames(F, plan)
        masks[F["name"]] = lay_flat(bd, F)
        flat_m |= masks[F["name"]]
    bd.shot("flat areas, bent")
    outers = {side: band(bd, road, side, flat_m, rng) for side in ("east", "west")}
    band_m = (V.top() > FLOOR) & ~flat_m & ~RD.road_cols(V)
    bd.shot("land along the road")
    for F in FLATS:
        ring(bd, F, masks[F["name"]], plan, rng, RD.road_cols(V) | flat_m)
    bd.shot("rings round the flat areas")
    laid = (V.top() > FLOOR) | RD.road_cols(V)
    rest(bd, road, outers, laid, rng)
    road_m = RD.road_cols(V)
    band_cols = np.zeros((V.nx, V.nz), bool)
    ring_cols = np.zeros((V.nx, V.nz), bool)
    for nm_, own_ in ((None, None),):
        pass
    for i_ in range(V.nx):
        for k_ in range(V.nz):
            o = str(bd.own[i_, k_])
            band_cols[i_, k_] = "along the road" in o
            ring_cols[i_, k_] = "ring round" in o
    for side in ("east", "west"):
        meet(bd, road_starts(road, side), band_cols | road_m, road_m | flat_m | ring_cols,
             f"where the land meets the band, {side}")
    for F in FLATS:
        m = masks[F["name"]]
        meet(bd, rim_starts(m), m | ring_cols, road_m | flat_m | band_cols, f"where the land meets the ring round the {F['name']}")
    bd.shot("the rest of the land, met")
    found = D9.seams(bd)
    bd.shot("seams the reading finds", extra=found)
    gaps = (V.top() <= FLOOR + 1) & ~RD.road_cols(V)
    D9.fix_across(bd, gaps, "a gap", least=1, keep=flat_m)
    still = (V.top() <= FLOOR + 1) & ~RD.road_cols(V)

    def leftover():
        h = V.top()
        _d, idx = ndi.distance_transform_edt(still, return_indices=True)
        for i, k in zip(*np.nonzero(still)):
            V.a[i, :h[idx[0][i, k], idx[1][i, k]] + 1, k] = A.TERRAIN
        return int(still.sum())
    bd.step("gap columns no frame could reach", leftover)
    before = D9.plain(V, flat_m)
    if SEAM_FIXES:                                           # tried: they built the walls round the shelves
        for _ in range(2):
            D9.fix_across(bd, D9.seams(bd), "a seam", reach=5, keep=flat_m)
    bd.step("cleanup: one-block holes and bumps", lambda: D9.cleanup(V))
    rounded = bd.step("long straight lines rounded", lambda: round_lines(V, flat_m))
    bd.step("cleanup again", lambda: D9.cleanup(V))
    after = D9.plain(V, flat_m)
    bd.shot("seams fixed, cleaned, lines rounded")
    h = V.top()
    for name in ("monument", "spawn"):
        x, z, _ = PLACES[name]
        i, k = x - V.x0, z - V.z0
        y = int(h[i, k])
        if name == "monument":
            V.a[i, y + 4:y + 7, k] = A.MONUMENT
        else:
            V.a[i - 2:i + 3, y, k - 2:k + 3] = A.SPAWN
    bd.shot("markers")
    return bd, road, masks, dict(found=int(found.sum()), before=before, after=after, rounded=rounded)


def readings(bd, road, masks, n):
    V = bd.V
    h = V.top()
    out = [f"seam columns the reading found after the land: {n['found']}",
           f"steps of 2+ between neighbours (not road, not flat areas): {n['before'][0]} before the fixes -> "
           f"{n['after'][0]} after; straight crease columns {n['before'][1]} -> {n['after'][1]}",
           f"long straight lines rounded: {n['rounded']}"]
    for side in ("east", "west"):
        r = D4.road_side(V, road, side)
        out.append(f"{side} of the road: wall 4+ within 3 on {r['wall']:.0f}% (longest {r['longest']}), flat "
                   f"{r['flat']:.0f}%")
    for F in FLATS:
        out.append(D6.plateau_read(V, dict(F), masks[F["name"]]))
    keep = ~RD.road_cols(V)
    keep[:3, :] = keep[-3:, :] = False; keep[:, :3] = keep[:, -3:] = False
    import night_design5 as D5
    out.append(f"flat land: {D5.flat_share(h, keep):.0f}%")
    return out


def renders(bd):
    import night_blocks as NB
    os.makedirs(OUTDIR, exist_ok=True)
    for j, (name, a) in enumerate(bd.shots):
        b = a.copy()
        b[b == LAPIS] = A.MARK
        NB.studio_iso(b, os.path.join(OUTDIR, f"{j + 1}.png"), x0=X0, z0=Z0, corner="se", scale=3,
                      title=f"design 10, step {j + 1}: {name}")


def sign(j, name):
    words, lines, cur = name.split(), [f"design 10, step {j + 1}"], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > 15:
            lines.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    return (lines + ["", "", ""])[:4]


def to_world(bd, out):
    from pgmvox import World
    sys.path.insert(0, HERE)
    from world import write
    nx, nz = bd.V.nx, bd.V.nz
    stride = nx + 16
    w = World(X0, Z0 - 2, stride * len(bd.shots), nz + 4, sy=NY)
    for j, (name, a) in enumerate(bd.shots):
        ids = np.zeros(a.shape, np.uint16)
        dat = np.zeros(a.shape, np.uint8)
        for code, (bid, d) in D9.BLOCKS.items():
            sel = a == code
            ids[sel] = bid
            dat[sel] = d
        ids[:, 0, :] = 7
        dat[:, 0, :] = 0
        x0 = j * stride
        w.ids[x0:x0 + nx, :, 2:2 + nz] = ids
        w.dat[x0:x0 + nx, :, 2:2 + nz] = dat
        col = ids[2, :, 0]
        y = int(np.max(np.nonzero(col)[0])) + 1 if col.any() else 1
        w.sign(X0 + x0 + 2, y, Z0, sign(j, name), rot=8)
    tmp = tempfile.mkdtemp(prefix="design10-")
    w.save(tmp, "DTM design 10", (X0 + 4, FLOOR + 1, Z0 + 4))
    print(write(tmp, out))


def main():
    bd, road, masks, n = build()
    for line in readings(bd, road, masks, n):
        print(line)
    print("steps:", " | ".join(nm for nm, _ in bd.shots))
    renders(bd)
    if len(sys.argv) > 1:
        to_world(bd, sys.argv[1])


if __name__ == "__main__":
    main()
