"""Design 11, up to the first pass along the path only, for the author to judge from pictures.

    python design11.py      # renders/design11/1-4: top-down maps with height lines, and an oblique of each

1. The path and the places at their heights (the village at 16, the path's height where it reaches it).
2. The flat areas. The village shelf rises the way the road beside it climbs, so its height lines run like the road's;
   the others as in design 10, each with a bend.
3. The first pass's clicks, before any loft: on each side of the road, a frame every 3-5 blocks, its first click on the
   road's edge, its far click taking what is already there:
     - where a flat area lies within reach, the far click is on that area's own rim block, at its height
     - where only a sliver would be left between the frame's end and a flat area (under 8 blocks), the frame runs on to
       its rim; where the board's edge is within reach, the frame aims 4 past it and the loft is cut at the edge
     - a flat area is joined by a run of frames or by none: a lone frame reaching a rim is dropped
     - otherwise it lands at the band's distance and height for that stretch (the author's frames, design 10)
4. The first pass lofted, in small lofts of about seven frames, never over the road or a flat area.
"""
from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import design10 as D10
import design7 as D7
import design9 as D9
import night_board as B
import night_board4 as B4
import night_board5 as B5
import night_design4 as D4
import night_design6 as D6
import night_read as RD

A = D7.A
X0, X1, Z0, Z1, FLOOR = D7.X0, D7.X1, D7.Z0, D7.Z1, D7.FLOOR
OUTDIR = os.path.join(D7.HERE, "..", "renders", "design11")
PLACES = dict(D9.PLACES, village=(-28, 47, 16))
ROAD = D10.ROAD + [(-9, 31, 150), (-15, 31, 150)]     # on onto the spawn shelf: the spawn sits on the path
SLIVER = 4.0                  # a gap to the board's edge under this is not left
MIN_LEN = 3.0                 # no frame shorter than this
OVERSHOOT = 4.0               # a frame aimed at the board's edge runs this far past it
AIM_EDGE = 30.0               # how far a frame may aim across a flat area to the board's edge
MIN_FAR, MIN_NEAR = 3.0, 2.5   # no two far clicks closer than this, no two road clicks
SLIVER_FLAT = 8.0             # nor one to a flat area under this: the frame runs on to its rim


# shapes with no straight sides: turned off the board's axes, frames of uneven length and offset
SHAPES = {
    "east shelf": dict(turn=35, frames=[
        [(-7, -10, 0), (9, -11, 0)],
        [(-12, -4, 0), (1, -3.5, 0), (10, -5, 1)],
        [(-10, 3, 0), (-1, 4, 1), (12, 2, 1)],
        [(-5, 9, 1), (7, 10, 1)]]),
    "west terrace": dict(turn=62, frames=[
        [(-5, -5, 0), (7, -6, 0)],
        [(-9, -2, 0), (0, -1, 0), (8, -2.5, 1)],
        [(-8, 2, 1), (1, 2.5, 1), (10, 1.5, 1)],
        [(-4, 5.5, 1), (5, 4.5, 2)]]),
}
BACK_EAST = dict(name="back-east", cx=33, cz=133, turn=68, base=None, frames=[   # straight ahead of the spawn
    [(-11, -7, 0), (9, -8.5, 0)],
    [(-17, -3, 0), (-2, -2, 1), (14, -4, 1)],
    [(-15, 2, 1), (1, 3.5, 1), (18, 1, 2)],
    [(-9, 6.5, 1), (11, 5.5, 2)]])


# each stage's blocks in their own colour, in the world and the pictures: (id, data)
STAGES = {"floor": (35, 8), "path": (172, 0), "flat": (35, 3), "first pass": (35, 5), "peaks": (35, 0),
          "mesh": (35, 1)}
STAGE_ID = {name: i + 1 for i, name in enumerate(STAGES)}


def stage_of(step_name):
    n = step_name.lower()
    if "road" in n or "path" in n and "first pass" not in n:
        return "path"
    if "flat area" in n:
        return "flat"
    if "first pass" in n:
        return "first pass"
    if "peak" in n:
        return "peaks"
    if "mesh" in n:
        return "mesh"
    return "floor"


class Board11(D10.Board):
    """design 10's board, keeping for every block the stage that placed it."""
    def __init__(self):
        super().__init__()
        self.stage = np.zeros(self.V.a.shape, np.uint8)

    def mark(self, name):
        new = (self.V.a != 0) & (self.stage == 0)
        self.stage[new] = STAGE_ID[stage_of(name)]
        self.stage[self.V.a == 0] = 0

    def step(self, name, fn, intent="terrain"):
        r = super().step(name, fn, intent)
        self.mark(name)
        return r


def blocks_of(a, stage):
    """World blocks for a copy: each block in its stage's colour; markers as they are."""
    ids = np.zeros(a.shape, np.uint16)
    dat = np.zeros(a.shape, np.uint8)
    for name, (bid, d) in STAGES.items():
        sel = stage == STAGE_ID[name]
        ids[sel] = bid
        dat[sel] = d
    for code, (bid, d) in ((A.MARK, (41, 0)), (A.MONUMENT, (49, 0)), (A.SPAWN, (159, 14))):
        sel = a == code
        ids[sel] = bid
        dat[sel] = d
    ids[:, 0, :] = 7
    return ids, dat


def flats():
    out = []
    plan = None
    for F in D10.FLATS:
        F = dict(F)
        if F["name"] in SHAPES:                              # the new shape first, so its height is read off it
            F.update(SHAPES[F["name"]])
            F["base"] = None
        if F.get("base") is None:                            # read off the earlier land, as designs 8-10 do
            if plan is None:
                S7, _r, _m = D7.build()
                plan = S7.V.top()
            D9.flat_frames(F, plan)
        if F["name"] == "village":
            F["along_z"] = 1.5 / 14                          # rises 1.5 over its 14 blocks of z, as the road there
            F["frames"] = [[(u, v, 0) for u, v, _dh in fr] for fr in F["frames"]]
        out.append(F)
    F = dict(BACK_EAST)
    if plan is None:
        S7, _r, _m = D7.build()
        plan = S7.V.top()
    D9.flat_frames(F, plan)
    out.append(F)
    return out


def flat_frames(F):
    fr = D6.fabric_frames(dict(F, gu=0.0, gv=0.0), F["base"])
    g = F.get("along_z", 0.0)
    if g:
        fr = [np.column_stack([f[:, 0], np.round(f[:, 1] + g * (f[:, 2] - F["cz"])), f[:, 2]]) for f in fr]
    return fr


def lay_flat(bd, F):
    V = bd.V
    fr = flat_frames(F)
    hb = V.top().copy()
    road_m = RD.road_cols(V)
    bd.step(f"the {F['name']} flat area", lambda: A.loft(V, fr, A.TERRAIN, down=True, per_block=4, skip_cols=road_m),
            intent="plateau")
    changed = V.top() != hb
    m = ndi.binary_fill_holes(ndi.binary_closing(changed | (road_m & ndi.binary_dilation(changed, iterations=3)), iterations=1)) & ~road_m
    h = V.top()
    _d, idx = ndi.distance_transform_edt(~changed, return_indices=True)
    for i, k in zip(*np.nonzero(m & ~changed)):
        y = h[idx[0][i, k], idx[1][i, k]]
        V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
    return m, fr


def first_pass(V, road, side, flat_m, rng):
    """The frames of the first pass on one side, each with how its far click was chosen."""
    S = D4.Side(road, side)
    E = S.E
    road_m = RD.road_cols(V)
    h = V.top()
    sts = list(B5.stations(E["s"][0], E["s"][-1], rng, step=(3.0, 5.0)))
    bays = bay_apices(E)
    sts = sorted(set(sts) | set(bays))
    frames = []
    for s in sts:
        forced = s in bays
        i = S.i(s)
        e, y, nrm = E["e"][i], E["y"][i], np.asarray(E["n"][i], float)
        d, rise = D10.band_at(side, e[1])
        d += rng.uniform(-1, 1)
        rise = round(rise + rng.uniform(-0.6, 0.6))
        # walk out from the road's edge: what lies within reach, and how far is the board's edge
        hit, edge_at = None, None
        t = 1.0
        while t <= d + max(SLIVER, SLIVER_FLAT):
            q = e + nrm * t
            qi, qk = int(round(q[0])) - X0, int(round(q[1])) - Z0
            if not (0 <= qi < V.nx and 0 <= qk < V.nz):
                edge_at = t - 0.5
                break
            if flat_m[qi, qk]:
                hit = (t, qi, qk)
                break
            t += 0.5
        if hit is not None and hit[0] < MIN_LEN:             # a flat area hugs the road: aim across it to the edge
            t2 = hit[0]
            while True:
                q = e + nrm * t2
                qi, qk = int(round(q[0])) - X0, int(round(q[1])) - Z0
                if not (0 <= qi < V.nx and 0 <= qk < V.nz):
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
            continue                                         # the road bends back into the frame: no frame here
        fr = np.array([(e[0], y, e[1]), far], float)
        if np.hypot(fr[1][0] - fr[0][0], fr[1][2] - fr[0][2]) < MIN_LEN:
            continue                                         # no frame shorter than MIN_LEN, whatever it ends on
        if frames:                                           # points never crowd: far clicks 3 apart, road clicks 2.5
            prev = frames[-1][0]
            close = (np.hypot(*(fr[1][[0, 2]] - prev[1][[0, 2]])) < MIN_FAR or
                     np.hypot(*(fr[0][[0, 2]] - prev[0][[0, 2]])) < MIN_NEAR)
            if close and not forced:
                continue
            while close and frames and not frames[-1][2]:    # a bay's frame has the right of way
                frames.pop()
                if not frames:
                    break
                prev = frames[-1][0]
                close = (np.hypot(*(fr[1][[0, 2]] - prev[1][[0, 2]])) < MIN_FAR or
                         np.hypot(*(fr[0][[0, 2]] - prev[0][[0, 2]])) < MIN_NEAR)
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
        frames.append((fr, how, forced))
    out = [(f, ("in a bay" if forced else how)) for f, how, forced in frames]
    keep = []                                                # a flat area is joined by a run of frames, or by none
    for j, (f, how) in enumerate(out):
        if how == "on a flat area's rim":
            before = j > 0 and out[j - 1][1] == how
            after = j + 1 < len(out) and out[j + 1][1] == how
            if not (before or after):
                continue
        keep.append((f, how))
    return keep


def bay_apices(E, d=8.0, least=0.7):
    """Where this side of the road is the inside of a bend: frames d out from its edge draw together there. The
    deepest point of each bay (the frames' ends closest together for the road they span) gets a frame."""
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


def crosses(f, g):
    """Whether two frames' lines, seen from above, cross."""
    def o(a, b, c):
        return (b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])
    a, b, c, d = f[0], f[1], g[0], g[1]
    return (o(a, b, c) * o(a, b, d) < 0) and (o(c, d, a) * o(c, d, b) < 0)


# the peaks, as ridges along the board's edges: (x, z, rise over the land beside it, half-width across the edge, half-
# length along it, turn). Each stands at or past the edge and is cut there.
PEAKS = [(52, 26, 14, 12, 22, 0), (50, 96, 17, 11, 26, 0), (42, 164, 18, 14, 24, 60),
         (-53, 68, 15, 11, 24, 0), (-52, 116, 17, 12, 22, 0), (-38, 164, 18, 14, 22, -60)]
CLEAR = 6.0                     # a ridge keeps this far from anything already laid


def peaks(bd, rng):
    """Each a ridge along the board's edge, rising a stated height over the land laid beside it, its flanks concave so
    they run out gently, its upper part in terraces of 3-4 blocks so its cliffs step. It stops CLEAR blocks short of
    anything laid already."""
    V = bd.V
    laid = (V.top() > FLOOR) | RD.road_cols(V)
    near = ndi.distance_transform_edt(~laid) <= CLEAR
    h0 = V.top()
    X, Z = np.meshgrid(np.arange(V.nx) + X0, np.arange(V.nz) + Z0, indexing="ij")
    from pgmvox.geom import noise
    wob = noise.fbm(X.shape, 9, 3, seed=31)

    def lay():
        n = 0
        h = V.top()
        for px, pz, rise, ra, rb, turn in PEAKS:
            a = math.radians(turn)
            dx, dz = X - px, Z - pz
            u = (dx * math.cos(a) + dz * math.sin(a)) / ra   # across the edge
            v = (-dx * math.sin(a) + dz * math.cos(a)) / rb  # along it
            r = np.sqrt(u * u + v * v) * (1 + 0.15 * wob)
            ring = (r < 1.6) & laid
            ground = float(np.median(h0[ring])) if ring.any() else FLOOR + 14
            H = ground + rise
            hh = ground - 4 + (H - ground + 4) * np.clip(1 - r, 0, 1) ** 1.6   # concave flanks
            top = hh > H - 9
            hh = np.where(top, (H - 9) + np.floor((hh - (H - 9)) / 3.0) * 3.0 + 1, hh)
            m = (r < 1) & ~near & (hh > h)
            for i, k in zip(*np.nonzero(m)):
                y = int(round(hh[i, k]))
                if y > h[i, k]:
                    V.a[i, h[i, k] + 1:y + 1, k] = A.TERRAIN
                    n += 1
        return n
    bd.step("the peaks", lay)


def mesh_points(V, laid, step=3):
    """Points every `step` blocks along the edge of everything laid, at its actual height; and along the board's
    edges where nothing is laid, at the height the nearest laid edge points give."""
    h = V.top()
    edge = laid & ndi.binary_dilation(~laid)
    ii, kk = np.nonzero(edge)
    pts = {}
    for i, k in zip(ii, kk):
        key = (i // step, k // step)
        if key not in pts:
            pts[key] = (i, k, int(h[i, k]))
    P = np.array(list(pts.values()), float)
    border = []
    for i in range(0, V.nx, 6):
        border += [(i, 0), (i, V.nz - 1)]
    for k in range(0, V.nz, 6):
        border += [(0, k), (V.nx - 1, k)]
    extra = []
    for i, k in border:
        if laid[i, k]:
            continue
        d = np.hypot(P[:, 0] - i, P[:, 1] - k)
        w = 1 / (d ** 2 + 1e-6)
        extra.append((i, k, float((P[:, 2] * w).sum() / w.sum())))
    return np.vstack([P, np.array(extra, float)]) if extra else P


def mesh_fill(bd, P, laid):
    """The land where nothing is laid yet, from the triangles of the mesh points; eased toward a smoothed surface away
    from what is laid (none of it against it), so the triangles' edges do not show and no slim strip is cut."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    V = bd.V
    tri_f = LinearNDInterpolator(P[:, :2], P[:, 2])
    near_f = NearestNDInterpolator(P[:, :2], P[:, 2])
    I, K = np.meshgrid(np.arange(V.nx), np.arange(V.nz), indexing="ij")
    f = tri_f(I, K)
    f = np.where(np.isnan(f), near_f(I, K), f)
    h = V.top()
    f = np.where(laid, h, f)
    smooth = ndi.gaussian_filter(f, 2.0)
    dist = ndi.distance_transform_edt(~laid)
    w = np.clip((dist - 1) / 4, 0, 1)                         # 0 against laid ground, 1 from 5 blocks out
    target = np.round(f * (1 - w) + smooth * w).astype(int)

    def lay():
        n = 0
        for i, k in zip(*np.nonzero(~laid)):
            y = int(target[i, k])
            if y > h[i, k]:
                V.a[i, h[i, k] + 1:y + 1, k] = A.TERRAIN
                n += 1
        return n
    bd.step("the land from the mesh", lay)


def slivers(V, stage, least=5):
    """Strips 1-2 blocks wide of one stage's top blocks between others: the noodles."""
    h = V.top()
    top_stage = stage[np.arange(V.nx)[:, None], h, np.arange(V.nz)[None, :]]
    n = 0
    for sid in np.unique(top_stage):
        if sid == 0:
            continue
        m = top_stage == sid
        thin = m & ~ndi.binary_opening(m, iterations=1)
        lab, k = ndi.label(thin)
        n += sum(1 for r in range(1, k + 1) if (lab == r).sum() >= least)
    return n


def cliffs(V, road):
    """Single steps of 4+ between neighbouring columns."""
    h = V.top().astype(int)
    return sum(int((np.abs(a - b) >= 4).sum()) for a, b in ((h[1:], h[:-1]), (h[:, 1:], h[:, :-1])))


def build():
    bd = Board11()
    V = bd.V
    rng = np.random.default_rng(11)
    shots = []
    V.fill_floor(FLOOR, A.TERRAIN)
    bd.mark("the rectangle")
    road = dict(knots=np.array(ROAD), width=D7.ROAD_WIDTH, c=B.curve(np.array(ROAD)), name="road")
    B4.lay_road(V, bd.J, "road", road)
    bd.mark("road")
    vp = dict(knots=np.array(D10.VILLAGE_PATH), width=3, c=B.curve(np.array(D10.VILLAGE_PATH)), name="village path")
    B4.lay_road(V, bd.J, "village path", vp)
    bd.mark("village path")
    _p = D7.PLACES; D7.PLACES = PLACES
    D7.mark_places(V, height=True)
    shots.append(("1 the path and the places at their heights", V.a.copy(), [], bd.stage.copy()))
    D7.clear_marks(V)
    D7.PLACES = _p
    masks, flat_m, fab = {}, np.zeros((V.nx, V.nz), bool), []
    for F in flats():
        m, fr = lay_flat(bd, F)
        masks[F["name"]] = m
        flat_m |= m
        fab += [f for f in fr]
    shots.append(("2 the flat areas (their clicks in pink)", V.a.copy(), [("pink", fab)], bd.stage.copy()))
    passes = {side: first_pass(V, road, side, flat_m, rng) for side in ("east", "west")}
    marks = []
    for side, fr in passes.items():
        marks.append(("frames", [f for f, _ in fr], [how for _, how in fr]))
    shots.append(("3 the first pass along the path: its clicks", V.a.copy(), marks, bd.stage.copy()))
    for side, fr in passes.items():
        D10.small_lofts(bd, [f for f, _ in fr], f"the first pass, {side}", RD.road_cols(V) | flat_m)
    shots.append(("4 the first pass lofted", V.a.copy(), marks, bd.stage.copy()))
    peaks(bd, rng)
    shots.append(("5 the peaks", V.a.copy(), [], bd.stage.copy()))
    laid = (V.top() > FLOOR) | RD.road_cols(V)
    P = mesh_points(V, laid)
    from scipy.spatial import Delaunay
    tri = Delaunay(P[:, :2])
    shots.append(("6 the mesh: its points and triangles", V.a.copy(), [("mesh", P, tri.simplices)], bd.stage.copy()))
    mesh_fill(bd, P, laid)
    shots.append(("7 the land from the mesh", V.a.copy(), [], bd.stage.copy()))
    return shots, passes, masks


COL = {"on a flat area's rim": (255, 80, 200), "past the board's edge": (60, 200, 255), "at the band's distance": (255, 220, 0),
       "in a bay": (120, 255, 120), "across a flat area to the board's edge": (170, 120, 255)}


def top_map(a, path, title, marks, s=6):
    solid = a != 0
    road = (a == A.PATH).any(axis=1)
    mk = np.isin(a, (A.MARK, A.MONUMENT, A.SPAWN)).any(axis=1)
    g = solid & ~np.isin(a, (A.MARK, A.MONUMENT, A.SPAWN))
    h = np.where(g.any(axis=1), a.shape[1] - 1 - np.argmax(g[:, ::-1, :], axis=1), 0)
    nx, nz = h.shape
    img = np.zeros((nx, nz, 3))
    gx, gz = np.gradient(h.astype(float))
    sh = np.clip(0.8 + 0.1 * (gx - gz), 0.5, 1.15)
    for i in range(nx):
        for k in range(nz):
            base = np.array((180, 105, 70)) if road[i, k] else np.array((150, 150, 150))
            img[i, k] = base * (0.5 + 0.5 * min(1, max(0, (h[i, k] - 4) / 40))) * sh[i, k]
            if mk[i, k]:
                img[i, k] = (240, 200, 40)
    im = Image.fromarray(np.clip(img[::-1], 0, 255).astype(np.uint8)).resize((nz * s, nx * s), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for i in range(nx):                                      # height lines every 2 blocks
        for k in range(nz - 1):
            if h[i, k] > FLOOR and h[i, k + 1] > FLOOR and h[i, k] // 2 != h[i, k + 1] // 2:
                X, Y = (k + 1) * s, (nx - 1 - i) * s
                d.line([X, Y, X, Y + s], fill=(40, 40, 40))
    for i in range(nx - 1):
        for k in range(nz):
            if h[i, k] > FLOOR and h[i + 1, k] > FLOOR and h[i, k] // 2 != h[i + 1, k] // 2:
                X, Y = k * s, (nx - 1 - i) * s
                d.line([X, Y, X + s, Y], fill=(40, 40, 40))

    def P(x, z):
        return ((z - Z0 + 0.5) * s, (nx - 1 - (x - X0) + 0.5) * s)
    for kind, *rest in marks:
        if kind == "mesh":
            Pm, simp = rest
            for t in simp:
                q = [P(Pm[j][0] + X0, Pm[j][1] + Z0) for j in t]
                d.line(q + [q[0]], fill=(255, 150, 60), width=1)
            for x, z, _y in Pm:
                X_, Y_ = P(x + X0, z + Z0)
                d.ellipse([X_ - 2, Y_ - 2, X_ + 2, Y_ + 2], fill=(255, 255, 255))
            continue
        if kind == "pink":
            for f in rest[0]:
                pts = [P(p[0], p[2]) for p in f]
                d.line(pts, fill=(255, 120, 200), width=1)
                for X, Y in pts:
                    d.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill=(255, 120, 200), outline=(0, 0, 0))
        else:
            frames, hows = rest
            for f, how in zip(frames, hows):
                a_, b_ = P(f[0][0], f[0][2]), P(f[1][0], f[1][2])
                d.line([a_, b_], fill=COL[how], width=1)
                d.ellipse([a_[0] - 2, a_[1] - 2, a_[0] + 2, a_[1] + 2], fill=(255, 255, 255), outline=(0, 0, 0))
                d.ellipse([b_[0] - 3, b_[1] - 3, b_[0] + 3, b_[1] + 3], fill=COL[how], outline=(0, 0, 0))
    out = Image.new("RGB", (nz * s, nx * s + 58), (24, 24, 30))
    out.paste(im, (0, 58))
    dr = ImageDraw.Draw(out)
    dr.text((8, 6), f"design 11, {title}. Left z 0 (the middle), right z 159 (the back); top east. Height lines every 2.",
            fill=(255, 255, 255))
    x = 8
    for how, c in COL.items():
        dr.ellipse([x, 30, x + 10, 40], fill=c); dr.text((x + 16, 29), f"far click {how}", fill=(220, 220, 220))
        x += 190
    dr.text((x, 29), "white: the click on the road's edge; gold: the places", fill=(220, 220, 220))
    out.save(path)


def to_world(shots, out):
    """One copy per step, all in one line along x, each block in its stage's colour, a sign naming the step."""
    import sys
    import tempfile
    from pgmvox import World
    sys.path.insert(0, D7.HERE)
    from world import write
    nx, ny, nz = shots[0][1].shape
    stride = nx + 16
    w = World(X0, Z0 - 2, stride * len(shots), nz + 4, sy=ny)
    for j, (name, a, _marks, stage) in enumerate(shots):
        ids, dat = blocks_of(a, stage)
        x0 = j * stride
        w.ids[x0:x0 + nx, :, 2:2 + nz] = ids
        w.dat[x0:x0 + nx, :, 2:2 + nz] = dat
        col = ids[2, :, 0]
        y = int(np.max(np.nonzero(col)[0])) + 1 if col.any() else 1
        w.sign(X0 + x0 + 2, y, Z0, D10.sign(j, name.split(" ", 1)[1]).copy(), rot=8)
    tmp = tempfile.mkdtemp(prefix="design11-")
    w.save(tmp, "DTM design 11", (X0 + 4, FLOOR + 1, Z0 + 4))
    print(write(tmp, out))


def main():
    import night_blocks as NB
    shots, passes, masks = build()
    os.makedirs(OUTDIR, exist_ok=True)
    for name, a, marks, _stage in shots:
        n = name.split()[0]
        top_map(a, os.path.join(OUTDIR, f"{n}-map.png"), name, marks)
        NB.studio_iso(a, os.path.join(OUTDIR, f"{n}-view.png"), x0=X0, z0=Z0, corner="se", scale=3,
                      title=f"design 11, {name}")
    import textured as TX
    for name, a, marks, stage in shots:
        ids, dat = blocks_of(a, stage)
        TX.shoot_blocks(ids, dat, X0, Z0, os.path.join(OUTDIR, "textured"), name.split()[0])
    from collections import Counter
    name, a, _m, stage = shots[-1]
    Vt = A.Volume(x0=X0, z0=Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
    hh = Vt.top().astype(int)
    road = (a == A.PATH).any(axis=1)
    st2 = sum(int(((np.abs(p - q) >= 2) & ~rp & ~rq).sum()) for p, q, rp, rq in
              ((hh[1:], hh[:-1], road[1:], road[:-1]), (hh[:, 1:], hh[:, :-1], road[:, 1:], road[:, :-1])))
    print(f"after the mesh: steps of 2+ {st2}, steps of 4+ {cliffs(Vt, road)}, slim strips {slivers(Vt, stage)}")
    for side, fr in passes.items():
        print(side, len(fr), "frames:", dict(Counter(how for _, how in fr)))
    V_h = shots[-1][1]
    print("written to", OUTDIR)
    import sys
    if len(sys.argv) > 1:
        to_world(shots, sys.argv[1])


if __name__ == "__main__":
    main()
