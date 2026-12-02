"""The loft lab: Alpine Mining II's own terrain beside its main road, lofted again the author's way, so the real
terrain is the answer key for every setting and every deliberate mistake.

    python night_loft_lab.py        # night/renders/lab-*.png, lab-readings.txt, lab.json

The stretch is the main road's north bank, z 60..205 (the road between x 15 and 40). The road is laid with
`//road` through the knots read off the world, at the world's own heights, stacked down to the floor. Every
loft is the author's: frames across the road, each started on the road's edge (left click) and carried out over
the terrain to the board's edge (right clicks), a frame every few blocks along the road; each clicked point takes
the height Alpine Mining II's bare ground has there. The loft then runs along the road through the frames.

Every case is read back the same way: the error against the real ground in the loft's footprint, the artefact
readbacks of `night_read`, and a block render beside the real ground's.
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
from scipy import ndimage as ndi

import night_blocks as NB
import night_common as C
import night_mainroad as M
import night_read as RD

A = C.A
Z0, Z1 = 52, 212                 # the lab volume along z
X0, X1 = -47, 46
STRETCH = (60, 205)              # the road stretch lofted
FLOOR = 4
OUT = []
RESULTS = {}


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


# ---------------------------------------------------------------- the reference

class Ref:
    def __init__(self):
        G, R = C.reference_grid("amii")
        raw, cl, wide, narrow = M.masks(G, R)
        self.G = G
        main = M.anchored(G, wide, narrow, None, -18, 400)[0]
        ij = C.smooth_chain(main, 2.0)
        xz = np.column_stack([ij[:, 1] + G.x0, ij[:, 0] + G.z0])
        h = ndi.median_filter(G.hi[main[:, 0], main[:, 1]].astype(float), 9, mode="nearest")
        chain, _ = C.resample(np.column_stack([xz, h]))
        sel = (chain[:, 1] >= STRETCH[0] - 8) & (chain[:, 1] <= STRETCH[1] + 6)
        self.chain = chain[sel]                       # (x, z, y) every block
        idx = C.fit_knots(self.chain[:, :2], tol=1.0)
        self.knots = np.column_stack([self.chain[idx, 0], np.round(self.chain[idx, 2]), self.chain[idx, 1]])
        terr = G.g["terr"].astype(float)
        land = terr >= 0
        idx2 = ndi.distance_transform_edt(~land, return_distances=False, return_indices=True)
        self.terr = terr[idx2[0], idx2[1]]            # [z, x] bare ground, holes filled from neighbours
        self.wet = G.wet
        self.struct = ndi.binary_dilation(G.struct, iterations=3)

    def ground(self, x, z):
        i = int(np.clip(round(z) - self.G.z0, 0, self.terr.shape[0] - 1))
        j = int(np.clip(round(x) - self.G.x0, 0, self.terr.shape[1] - 1))
        return float(self.terr[i, j])

    def grid(self):
        """The bare ground over the lab volume, [x, z]."""
        i0, j0 = Z0 - self.G.z0, X0 - self.G.x0
        return self.terr[i0:i0 + Z1 - Z0 + 1, j0:j0 + X1 - X0 + 1].T.copy()

    def volume(self):
        V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=80)
        g = self.grid().astype(int)
        for i in range(V.nx):
            for k in range(V.nz):
                V.a[i, :g[i, k] + 1, k] = A.TERRAIN
        return V


# ---------------------------------------------------------------- frames, the author's way

def road_edge_frames(ref, spacing=4.0, jitter=1.0, points=5, place="breaks", direction="edge", offset=0.0,
                     dy=0.0, seed=0, width=5, count_mismatch=False, profile_tol=1.0):
    """Frames across the road's north side, one every `spacing` (+- jitter) blocks along its edge.

    direction: 'edge' carries each frame straight toward the board's east edge (+x), so frames stay apart;
               'normal' carries it square to the road, so on the inside of a bend frames cross (a mistake).
    place:     'breaks' clicks where the real ground's profile breaks (Douglas-Peucker to `profile_tol`), at most
               `points` clicks; 'even' clicks at even distances.
    offset/dy: the first click this far off the road's edge, and this far above the road's top (mistakes).
    count_mismatch: every third frame gets two clicks more (a mistake: the loft resamples every frame to the
               most points, so the clicks slide).
    """
    rng = np.random.default_rng(seed)
    c = ref.chain
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1))])
    t = np.gradient(c[:, :2], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    nrm *= np.where(nrm[:, 0] >= 0, 1, -1)[:, None]          # the north (+x) side
    frames, pos = [], 0.0
    half = width / 2 + 0.5
    j = 0
    while pos < s[-1]:
        i = int(np.searchsorted(s, pos))
        i = min(i, len(c) - 1)
        x, z, y = c[i]
        if STRETCH[0] <= z <= STRETCH[1]:
            n = nrm[i]
            start = np.array([x, z]) + n * (half + offset)
            if direction == "normal":
                d = n
            else:
                d = np.array([1.0, 0.0])
            L = max((X1 - start[0]) / max(d[0], 0.05), 2.0)
            L = min(L, 40.0)
            # the real profile along the frame, every half block
            ds = np.arange(0, L + 1e-6, 0.5)
            prof = np.array([ref.ground(*(start + d * q)) for q in ds])
            prof[0] = math.floor(y) + dy
            k = points + (2 if count_mismatch and j % 3 == 2 else 0)
            if place == "even":
                pick = np.unique(np.round(np.linspace(0, len(ds) - 1, k)).astype(int))
            else:
                pick = _breaks(ds, prof, profile_tol, k)
            fr = [(start[0] + d[0] * ds[q], prof[q], start[1] + d[1] * ds[q]) for q in pick]
            frames.append(np.array(fr))
            j += 1
        pos += spacing + (rng.uniform(-jitter, jitter) if jitter else 0.0)
    return frames


def _breaks(ds, prof, tol, most):
    """Douglas-Peucker on the profile (distance, height): the clicks a person makes where the ground breaks."""
    keep = {0, len(ds) - 1}

    def rec(a, b):
        if b - a < 2:
            return
        x0, y0, x1, y1 = ds[a], prof[a], ds[b], prof[b]
        t = (ds[a + 1:b] - x0) / (x1 - x0 + 1e-9)
        err = np.abs(prof[a + 1:b] - (y0 + t * (y1 - y0)))
        m = int(np.argmax(err))
        if err[m] > tol:
            keep.add(a + 1 + m)
            rec(a, a + 1 + m); rec(a + 1 + m, b)
    rec(0, len(ds) - 1)
    keep = sorted(keep)
    while len(keep) > most:                          # drop the click whose loss costs least
        best = None
        for q in range(1, len(keep) - 1):
            a, m, b = keep[q - 1], keep[q], keep[q + 1]
            t = (ds[m] - ds[a]) / (ds[b] - ds[a] + 1e-9)
            e = abs(prof[m] - (prof[a] + t * (prof[b] - prof[a])))
            if best is None or e < best[0]:
                best = (e, q)
        keep.pop(best[1])
    return keep


def _pad(f, n):
    """A frame with fewer than n clicks, its last click repeated, so every frame has n."""
    f = np.asarray(f, float)
    return np.vstack([f] + [f[-1:]] * (n - len(f))) if len(f) < n else f


# ---------------------------------------------------------------- one case

def base(ref):
    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=80)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(FLOOR, A.TERRAIN), intent="base")
    J.step("road", lambda: A.road(V, ref.knots, A.PATH, width=5, down=True), intent="road")
    return V, J


def footprint(V, frames):
    poly = [f[0] for f in frames] + [f[-1] for f in frames[::-1]]
    return RD.polygon_mask((V.nx, V.nz), np.array(poly)[:, [0, 2]], V.x0, V.z0)


def case(ref, name, why, frames, down=True, low_poly=False, render=True, extra=None, resample=True, view=(200, 50)):
    V, J = base(ref)
    skip = RD.road_cols(V)
    J.step("loft", lambda: A.loft(V, frames, A.TERRAIN, down=down, low_poly=low_poly, skip_cols=skip,
                                  resample=resample),
           intent="terrain")
    if extra:
        extra(V, J)
    fp = footprint(V, frames) & ~skip
    h = V.top()
    truth = ref.grid()
    keep = fp & ~ref.struct[Z0 - ref.G.z0:Z1 - ref.G.z0 + 1, X0 - ref.G.x0:X1 - ref.G.x0 + 1].T \
        & ~ref.wet[Z0 - ref.G.z0:Z1 - ref.G.z0 + 1, X0 - ref.G.x0:X1 - ref.G.x0 + 1].T
    err = (h - truth)[keep]
    sp = RD.spikes(h, mask=fp)
    se = RD.seams(V, skip, beside=ndi.binary_dilation(fp, iterations=1))
    ov = RD.overhangs(V)
    co = RD.coverage(V, fp, FLOOR)
    osh = RD.overshoot(V, frames, fp)
    pr = RD.periodicity(h, ref.chain[:, :2], x0=V.x0, z0=V.z0, side=1)
    wv = RD.waviness(h, fp)
    gr = RD.grooves(h, fp)
    clicks = sum(len(f) for f in frames)
    r = dict(name=name, why=why, frames=len(frames), clicks=clicks, points_max=max(len(f) for f in frames),
             err_mean=float(np.mean(np.abs(err))), err_p90=float(np.percentile(np.abs(err), 90)),
             err_bias=float(np.mean(err)), within1=float(np.mean(np.abs(err) <= 1) * 100),
             spikes=sp["spikes"], pits=sp["pits"], seam_flush=se.get("flush", 0), seam_step1=se.get("step1", 0),
             seam_ditch=se.get("ditch", 0), seam_wall=se.get("wall", 0), overhang_cols=ov["columns"],
             left=co["left"], over_above=osh["above"], over_below=osh["below"], over_worst=osh["worst_above"],
             repeat=pr["peak"], repeat_lag=pr["lag"], lap4=wv["lap4_median"], lap4_p90=wv["lap4_p90"],
             single=wv["single"], level=wv["level"], groove=gr["groove"], placed=J.rows[2].placed.get("terrain", 0))
    RESULTS[name] = r
    say(f"{name:30s} frames {r['frames']:3d} clicks {clicks:4d} | error mean {r['err_mean']:.1f} p90 {r['err_p90']:.0f} "
        f"bias {r['err_bias']:+.1f} within1 {r['within1']:.0f}% | spikes {r['spikes']} pits {r['pits']} | seam flush "
        f"{r['seam_flush']:.0f}% ditch {r['seam_ditch']:.0f}% wall {r['seam_wall']:.0f}% | overhang cols "
        f"{r['overhang_cols']} | left {r['left']} | overshoot {r['over_above']}/{r['over_below']} (worst "
        f"{r['over_worst']:.0f}) | repeat {r['repeat']:.2f}@{r['repeat_lag']} | curvature {r['lap4']:.2f}/"
        f"{r['lap4_p90']:.1f} single {r['single']:.0f}% | grooves {r['groove']:.0f}%")
    if render:
        marks = [dict(kind="line", pts=[(x, y, z) for x, y, z in f], color=(255, 200, 0), width=1, dots=True, r=2)
                 for f in frames]
        NB.render(V.a, os.path.join(C.RENDERS, f"lab-{name}.png"), x0=V.x0, z0=V.z0, box=(0, 46, 58, 206),
                  yaw=view[0], pitch=view[1], scale=5, title=f"{name}: {why}", marks=marks)
        err_pic(V, truth, fp, os.path.join(C.RENDERS, f"lab-{name}-error.png"), name, frames, sp, se)
    return V, r


def err_pic(V, truth, fp, path, name, frames, sp, se, s=4):
    from PIL import Image, ImageDraw
    h = V.top()
    d = (h - truth).astype(float)
    nx, nz = h.shape
    img = np.full((nx, nz, 3), 235.0)
    pos = np.clip(d / 6, 0, 1); neg = np.clip(-d / 6, 0, 1)
    img[..., 0] -= neg * 200; img[..., 1] -= (pos + neg) * 160; img[..., 2] -= pos * 200
    img[~fp] = img[~fp] * 0.5 + 60
    img[RD.road_cols(V)] = [214, 132, 112]
    im = Image.fromarray(np.clip(img[::-1], 0, 255).astype(np.uint8)).resize((nz * s, nx * s), Image.NEAREST)
    out = Image.new("RGB", (nz * s, nx * s + 36), (20, 20, 25))
    out.paste(im, (0, 36))
    dr = ImageDraw.Draw(out)

    def P(x, z):
        return ((z - V.z0 + 0.5) * s, (nx - 1 - (x - V.x0) + 0.5) * s + 36)
    for f in frames:
        dr.line([P(x, z) for x, _y, z in f], fill=(120, 120, 120), width=1)
    for i, k in sp["spike_cells"]:
        X, Y = P(i + V.x0, k + V.z0); dr.ellipse([X - 3, Y - 3, X + 3, Y + 3], outline=(0, 0, 0), width=2)
    for i, k in se.get("ditch_cells", []):
        X, Y = P(i + V.x0, k + V.z0); dr.rectangle([X - 2, Y - 2, X + 2, Y + 2], outline=(255, 140, 0))
    dr.text((6, 4), f"{name}: lofted ground minus Alpine Mining II's (red too low, blue too high, 6 blocks = full); "
                    "grey lines frames, black rings spikes, orange squares road-edge ditches", fill=(255, 255, 255))
    dr.text((6, 19), f"z {V.z0}..{V.z0 + nz - 1} left to right, x {V.x0}..{V.x0 + nx - 1} bottom to top", fill=(200, 200, 200))
    out.save(path)


# ---------------------------------------------------------------- the cases

def main():
    import sys
    ref = Ref()
    if "--cliffs" in sys.argv:
        cliffs(ref)
        with open(os.path.join(C.RENDERS, "lab-cliffs.txt"), "w") as fh:
            fh.write("\n".join(OUT) + "\n")
        return
    say(f"the stretch: the main road from z {STRETCH[0]} to {STRETCH[1]}, {len(ref.knots)} knots read off the world;"
        f" the loft fills its north side to the board's edge")
    T = ref.volume()
    NB.render(T.a, os.path.join(C.RENDERS, "lab-truth.png"), x0=T.x0, z0=T.z0, box=(0, 46, 58, 206), yaw=200,
              pitch=50, scale=5, title="the answer key: Alpine Mining II's bare ground (houses' foundations still in it)")
    road_only, _ = base(ref)
    NB.render(road_only.a, os.path.join(C.RENDERS, "lab-road.png"), x0=road_only.x0, z0=road_only.z0,
              box=(0, 46, 58, 206), yaw=200, pitch=50, scale=5, title="the road alone, //road -d through the knots read off the world")
    say("")
    say("== the author's way, and how many clicks it needs")
    for sp_ in (4,):
        for pts in (2, 3, 5, 8):
            case(ref, f"breaks-{pts}pt-every{sp_}", f"frames every {sp_} (+-1) blocks, up to {pts} clicks where the "
                 "ground breaks", road_edge_frames(ref, spacing=sp_, points=pts))
    say("")
    say("== frame spacing along the road")
    for sp_ in (2, 8, 12):
        case(ref, f"breaks-5pt-every{sp_}", f"frames every {sp_} (+-1) blocks, up to 5 clicks at the breaks",
             road_edge_frames(ref, spacing=sp_, points=5))
    say("")
    say("== deliberate mistakes")
    case(ref, "even-5pt-every4", "a mistake: frames every 4 exactly, 5 clicks at even distances",
         road_edge_frames(ref, spacing=4, jitter=0, points=5, place="even"))
    case(ref, "normal-5pt-every4", "a mistake: frames square to the road, so they cross inside its bends",
         road_edge_frames(ref, spacing=4, points=5, direction="normal"))
    case(ref, "mismatch-5pt-every4", "a mistake: every third frame has two clicks more, so the loft slides clicks",
         road_edge_frames(ref, spacing=4, points=5, count_mismatch=True))
    case(ref, "onedge-5pt-every4", "the first click on the road's outermost block, not one beyond it",
         road_edge_frames(ref, spacing=4, points=5, offset=-1.0))
    case(ref, "keepclicks-5pt-every4", "not the plugin: the clicks at the breaks kept where they are, no resample",
         [_pad(f, 5) for f in road_edge_frames(ref, spacing=4, points=5)], resample=False)
    case(ref, "gap1-5pt-every4", "a mistake: the first click one block off the road's edge",
         road_edge_frames(ref, spacing=4, points=5, offset=1.0))
    case(ref, "low1-5pt-every4", "a mistake: the first click one block below the road's top",
         road_edge_frames(ref, spacing=4, points=5, dy=-1.0))
    case(ref, "nod-5pt-every4", "a mistake: no -d, a surface one block thick",
         road_edge_frames(ref, spacing=4, points=5), down=False)
    case(ref, "lowpoly-5pt-every4", "-p, straight segments in place of splines",
         road_edge_frames(ref, spacing=4, points=5), low_poly=True)
    cliffs(ref)
    with open(os.path.join(C.RENDERS, "lab-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")
    with open(os.path.join(C.RENDERS, "lab.json"), "w") as fh:
        json.dump(RESULTS, fh, indent=1)



# ---------------------------------------------------------------- cliffs: a decided shape, not the answer key

def intent_frames(ref, clicks, spacing=4.0, jitter=1.0, seed=1, where=None, rest=None):
    """Frames across the road's north side carrying a stated profile: clicks = [(distance out, height above the
    road's top)], the last running to the board's edge. `where` (z0, z1) limits the profile to a stretch, and
    `rest` is the profile used elsewhere."""
    rng = np.random.default_rng(seed)
    c = ref.chain
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1))])
    t = np.gradient(c[:, :2], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    nrm *= np.where(nrm[:, 0] >= 0, 1, -1)[:, None]
    frames, pos = [], 0.0
    while pos < s[-1]:
        i = min(int(np.searchsorted(s, pos)), len(c) - 1)
        x, z, y = c[i]
        if STRETCH[0] <= z <= STRETCH[1]:
            start = np.array([x, z]) + nrm[i] * 3.0
            prof = clicks if (where is None or where[0] <= z <= where[1]) else rest
            L = X1 - start[0]
            fr = []
            for q, dh in prof:
                q = L if q is None else min(q, L)
                h = math.floor(y) + dh + (rng.integers(-1, 2) if 0 < q < L and dh > 0 else 0)
                fr.append((start[0] + q, h, start[1]))
            frames.append(np.array(fr, float))
        pos += spacing + rng.uniform(-jitter, jitter)
    return frames


def cliff_read(V, frames, top_rel=5):
    """Across every frame: the steepest face (blocks of rise per block out), the lip (the highest top within 6
    blocks beyond the cliff's top click above that click), and how flat the top is (share of columns 4..10 out
    within one block of the top click)."""
    h = V.top()
    faces, lips, flat = [], [], []
    for f in frames[2:-2]:                         # the stretch's ends meet the road's stacked ends
        z = int(math.floor(f[0][2])) - V.z0
        if not 0 <= z < V.nz:
            continue
        x0 = int(math.floor(f[0][0])) - V.x0
        prof = h[x0:x0 + 16, z].astype(float)
        if len(prof) < 12:
            continue
        faces.append(float(np.max(np.diff(prof[:6]))))
        top = f[1][1] if len(f) > 1 else prof[0] + top_rel
        lips.append(float(prof[2:10].max() - top))
        flat.append(float(np.mean(np.abs(prof[4:10] - top) <= 1)))
    return dict(face=float(np.median(faces)), face_max=float(np.max(faces)), lip=float(np.median(lips)),
                lip_max=float(np.max(lips)), flat=float(np.mean(flat) * 100))


def cliffs(ref):
    say("")
    say("== cliffs: a click 2 out and 5 up from the road's edge, then a top held near +5 (each click +-1)")
    prof = [(0, 0), (2, 5), (6, 5), (10, 6), (None, 7)]
    gentle = [(0, 0), (6, 1), (14, 3), (None, 5)]
    for name, why, frames, lp in (
        ("cliff-one-loft", "the cliff inside one many-click loft along the road", intent_frames(ref, prof), False),
        ("cliff-one-loft-p", "the same loft with -p, straight segments", intent_frames(ref, prof), True),
        ("cliff-on-a-bend", "the cliff only where the road bends (z 120-150), gentle elsewhere",
         intent_frames(ref, prof, where=(120, 150), rest=gentle), False),
    ):
        V, r = case(ref, name, why, frames, low_poly=lp, view=(-25, 55))
        cr = cliff_read(V, frames if name != "cliff-on-a-bend" else [f for f in frames if 120 <= f[0][2] <= 150])
        RESULTS[name].update(cr)
        say(f"   {'':28s} face rise per block median {cr['face']:.0f} (max {cr['face_max']:.0f}); lip above the top "
            f"median {cr['lip']:+.0f} (max {cr['lip_max']:+.0f}); top within 1 of +5: {cr['flat']:.0f}%")
    many = [(0, 0), (2, 5), (6, 5), (10, 6), (14, 6), (18, 6), (22, 7), (26, 7), (30, 7), (None, 7)]
    for name, why, frames, rs in (
        ("cliff-one-loft-many", "one loft, the cliff's clicks followed by clicks every 4 out to the edge",
         intent_frames(ref, many), True),
        ("cliff-one-loft-kept", "not the plugin: the first case with every click kept where it was made",
         [_pad(f, 5) for f in intent_frames(ref, prof)], False),
    ):
        V, r = case(ref, name, why, frames, resample=rs, view=(-25, 55))
        cr = cliff_read(V, frames)
        RESULTS[name].update(cr)
        say(f"   {'':28s} face rise per block median {cr['face']:.0f} (max {cr['face_max']:.0f}); lip above the top "
            f"median {cr['lip']:+.0f} (max {cr['lip_max']:+.0f}); top within 1 of +5: {cr['flat']:.0f}%")
    # layered: a two-click cliff loft, then a loft from its top edge out to the board's edge
    face = [np.array([f[0], f[1]]) for f in intent_frames(ref, [(0, 0), (2, 5)])]
    def on_top(V, J):
        tops = [np.array([f[1], f[1] + np.array([4.0, 0.0, 0.0]), f[1] + np.array([8.0, 1.0, 0.0]),
                          np.array([X1, f[1][1] + 2, f[1][2]])]) for f in face]
        skip = RD.road_cols(V)
        J.step("loft on the cliff's top", lambda: A.loft(V, tops, A.TERRAIN, down=True, skip_cols=skip), intent="terrain")
    V, r = case(ref, "cliff-layered", "two lofts: a two-click face, then a loft from its top edge outward", face,
                extra=on_top, view=(-25, 55))
    cr = cliff_read(V, [np.vstack([f, [[X1, f[1][1] + 2, f[1][2]]]]) for f in face])
    RESULTS["cliff-layered"].update(cr)
    say(f"   {'':28s} face rise per block median {cr['face']:.0f} (max {cr['face_max']:.0f}); lip above the top "
        f"median {cr['lip']:+.0f} (max {cr['lip_max']:+.0f}); top within 1 of +5: {cr['flat']:.0f}%")


if __name__ == "__main__":
    main()
