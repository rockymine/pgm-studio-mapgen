"""Design 9: design 8 after the author's walk of it and hand edits (`design8-notes.md`).

The changes, each read off the author's edits in the saved world (`edits8.py`):

- **The monument floats:** three obsidian high, its bottom 4 above the ground under it, air between (the studio's
  float of 4, DT3). No pedestal.
- **The village shelf lies at the path's height where the path reaches it** (16), and the path runs level onto it.
- **The spawn pad sits 4 blocks further west,** away from the corner; its shelf stays where it was.
- **After the fixes, a cleanup pass:** a one-block hole (1+ below three of its four neighbours) is filled to its
  neighbours' height, a single block standing 1+ above three of them is taken down.

Design 8's own text follows.

Design 8: design 7 rebuilt after the author's two walks (`design7-feedback.md`).

    python design9.py                  # readings and renders (renders/design9/)
    python design9.py <world-dir>      # and the world: one copy per step, all in one line along x

What changed from design 7:

- **The flat areas are planned before the land.** Besides the monument, spawn and village shelves, the three areas the
  author ringed in lime: a shelf east of the road on the climb, a terrace west of the road below the spawn, and the
  back-east. Each is a fabric of 2/3/3/2 clicks at a height read off design 7's land there, rising at most 2.
- **The road ends at the spawn,** not in the void past it.
- **The short cliff by the road tapers at both ends** instead of stopping square.
- **After the land, gaps and seams are fixed in place, the author's way:** short frames of two clicks laid across each
  seam, every click on the blocks that are there, spaced along it, every frame clicked in the same direction.
- **The seam reading follows the author's verdicts:** a step of 2+, a ditch, a straight crease or an edge row counts; a
  slope change at a join on its own does not.

Steps, one copy each, west to east: the rectangle; the places at their heights; the road and the village path; the
flat areas and their skirts; the land; the seams the reading finds, shown in lapis; the gaps and seams fixed; the
markers.
"""
from __future__ import annotations

import math
import os
import sys
import tempfile

import numpy as np
from scipy import ndimage as ndi

import design7 as D7
import night_board as B
import night_board4 as B4
import night_design4 as D4
import night_design6 as D6
import night_read as RD
import seams7 as SM

A = D7.A
X0, X1, Z0, Z1, FLOOR = D7.X0, D7.X1, D7.Z0, D7.Z1, D7.FLOOR
HERE = D7.HERE
OUTDIR = os.path.join(HERE, "..", "renders", "design9")
NY = 64
LAPIS = 120
LONG_RAMPS = False        # longer fix frames for steps of 3+: tried, fewer steps but more creases

ROAD = D7.ROAD[:-2] + [(-3, 31, 148)]            # ends on the spawn's shelf
PLACES = dict(D7.PLACES, spawn=(-15, 149, 31))    # 4 blocks west of design 8's, away from the corner
VILLAGE_PATH = [(-10, 15, 42), (-15, 16, 45), (-20, 16, 44), (-24, 16, 47)]   # level onto the shelf at 16
FABRICS = []
for _F in D7.FABRICS:
    _F = dict(_F)
    if _F["name"] == "village":
        _F["base"] = 16
        _F["frames"] = [[(u, v, min(dh, 1)) for u, v, dh in fr] for fr in _F["frames"]]
    FABRICS.append(_F)
SECTIONS = dict(D7.SECTIONS)
SECTIONS[("east", 1)] = ("along", "a short cliff off the road, tapering at both ends, then the shelf",
                         dict(f1=[(0.2, 2, 1), (0.38, 2.5, 3), (0.5, 3, 4), (0.62, 3.5, 3), (0.8, 5, 1)],
                              f2=[(0.4, 11, 5), (0.7, 14, 6)], edge=[(0.35, 33), (0.7, 35)]))

# the flat areas the author ringed, as fabric; base None is read off design 7's land inside the ring
FLATS = [
    dict(name="east shelf", cx=32, cz=60, turn=0, base=None, frames=[
        [(-8, -10, 0), (8, -10.5, 0)],
        [(-11, -4, 0), (0, -3, 0), (11, -4.5, 1)],
        [(-11, 3, 0), (-1, 4, 1), (11, 3, 1)],
        [(-7, 10, 1), (7, 9.5, 1)]]),
    dict(name="west terrace", cx=-5, cz=126, turn=90, base=None, frames=[
        [(-6, -5, 0), (6, -5.5, 0)],
        [(-9, -2, 0), (0, -1, 0), (9, -2, 1)],
        [(-9, 2, 1), (0, 2.5, 1), (9, 2, 1)],
        [(-6, 5, 1), (6, 4.5, 2)]]),
    dict(name="back-east", cx=37, cz=130, turn=90, base=None, frames=[
        [(-16, -6, 0), (16, -6.5, 0)],
        [(-20, -2.5, 0), (0, -1.5, 1), (20, -3, 1)],
        [(-20, 2.5, 1), (0, 3.5, 1), (20, 2, 2)],
        [(-15, 6.5, 1), (15, 6, 2)]]),
]

BLOCKS = dict(D7.BLOCKS)
BLOCKS[A.SPAWN] = (159, 14)
BLOCKS[LAPIS] = (22, 0)


class Board:
    """The volume, its journal, the owner of every column (the last step that changed its top) and the copies."""
    def __init__(self):
        self.V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=NY)
        self.J = A.BlockJournal(self.V)
        self.own = np.full((self.V.nx, self.V.nz), "the rectangle", dtype=object)
        self.shots = []

    def step(self, name, fn, intent="terrain"):
        before = self.V.top().copy()
        r = self.J.step(name, fn, intent=intent)
        self.own[self.V.top() != before] = name
        return r

    def shot(self, name, extra=None):
        a = self.V.a.copy()
        if extra is not None:
            h = self.V.top()
            for i, k in zip(*np.nonzero(extra)):
                a[i, h[i, k], k] = LAPIS
        self.shots.append((name, a))


def seams(bd):
    """The reading, after the author's verdicts: a boundary between two lofts counts where it steps 2+ or holds a
    ditch; a straight crease inside a loft counts; an edge row standing off the row inside it counts. A slope change
    at a join on its own does not."""
    V = bd.V
    h = V.top()
    road = RD.road_cols(V)
    m = np.zeros(h.shape, bool)
    for i, k, j, l, pair, step, _kink, ditch in SM.seam_edges(h, bd.own):
        if any(w in p for p in pair for w in ("road", "path")):
            continue
        if step or ditch:
            m[i, k] = m[j, l] = True
    m |= SM.crease_cells(h, road)
    m |= SM.edge_rows(h, road)
    return m & ~road


def fix_across(bd, region, name, reach=None, spacing=7.0, least=5, keep=None):
    """The author's in-place fix: for each run of seam (or gap) columns, frames of two clicks laid square across its
    long axis, spaced along it, every click on the surface as it stands, every frame clicked from the same side.
    reach None: as far as the run is wide, plus 4. Returns the frames laid."""
    V = bd.V
    road = RD.road_cols(V)
    skip = road if keep is None else road | keep           # the plateaus stay as laid
    lab, n = ndi.label(region & ~skip, structure=np.ones((3, 3)))
    laid = []
    for r in range(1, n + 1):
        ii, kk = np.nonzero(lab == r)
        if len(ii) < least:
            continue
        P = np.column_stack([ii, kk]).astype(float)
        c = P.mean(axis=0)
        if len(P) > 1:
            _u, _s, vt = np.linalg.svd(P - c, full_matrices=False)
            ax = vt[0]
        else:
            ax = np.array([1.0, 0.0])
        nr = np.array([-ax[1], ax[0]])
        t = (P - c) @ ax
        w = np.abs((P - c) @ nr).max()
        rch = reach if reach is not None else w + 4
        hh = V.top().astype(int)
        drop = 0                                             # the step the run carries: neighbour to neighbour
        for i, k in zip(ii, kk):
            for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= i + di < V.nx and 0 <= k + dk < V.nz:
                    drop = max(drop, abs(int(hh[i, k]) - int(hh[i + di, k + dk])))
        at_flat = any("flat area" in str(bd.own[i, k]) for i, k in zip(ii, kk))
        if drop >= 3 and (LONG_RAMPS or at_flat):          # a flat area's edge needs a ramp as long as its step
            rch = max(rch, 2 * drop + 2)                     # a ramp of about 1 in 2 or gentler
        n_st = max(2, int(math.ceil((t.max() - t.min() + 4) / spacing)) + 1)
        h = V.top()
        frames = []
        for s in np.linspace(t.min() - 2, t.max() + 2, n_st):
            cen = c + ax * s
            ends = []
            for sg in (-1, 1):
                d = rch
                while d > 1.5:
                    q = cen + sg * nr * d
                    i, k = int(round(q[0])), int(round(q[1]))
                    if not (0 <= i < V.nx and 0 <= k < V.nz):
                        qc = np.clip(q, [0, 0], [V.nx - 1, V.nz - 1])      # off the board: end on its edge row
                        ic, kc = int(round(qc[0])), int(round(qc[1]))
                        if not skip[ic, kc]:
                            ends.append((qc[0] + X0, float(h[ic, kc]), qc[1] + Z0))
                            break
                    elif not skip[i, k] and not region[i, k]:
                        ends.append((q[0] + X0, float(h[i, k]), q[1] + Z0))
                        break
                    d -= 0.5
            if len(ends) == 2:
                frames.append(np.array(ends, float))
        if len(frames) >= 2:
            bd.step(f"{name} {r}: {len(frames)} frames of two clicks across",
                    lambda fr=frames: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=skip), intent="terrain")
            laid.append(frames)
    return laid


def plain(V, flat_m):
    """Owner-free measures: steps of 2+ between neighbouring columns, and straight crease columns."""
    h = V.top().astype(int)
    ok = ~RD.road_cols(V) & ~flat_m
    st = 0
    for a, b, oa, ob in ((h[1:], h[:-1], ok[1:], ok[:-1]), (h[:, 1:], h[:, :-1], ok[:, 1:], ok[:, :-1])):
        st += int(((np.abs(a - b) >= 2) & oa & ob).sum())
    cr = int((SM.crease_cells(h, RD.road_cols(V)) & ok).sum())
    return st, cr


def cleanup(V):
    """The author's touch-up, as a rule: a column 1+ below at least three of its four neighbours is raised to the
    lowest of those three; a column 1+ above at least three is lowered to the highest of them. Road columns stay."""
    road = RD.road_cols(V)
    n = 0
    for _ in range(2):
        h = V.top().astype(int)
        hp = np.pad(h, 1, mode="edge")
        nb = np.stack([hp[:-2, 1:-1], hp[2:, 1:-1], hp[1:-1, :-2], hp[1:-1, 2:]])
        above = np.sort(nb, axis=0)
        pit = ((nb >= h + 1).sum(axis=0) >= 3) & ~road
        bump = ((nb <= h - 1).sum(axis=0) >= 3) & ~road
        for i, k in zip(*np.nonzero(pit)):
            y = int(above[1, i, k])                           # the lowest of the three higher neighbours
            V.a[i, h[i, k] + 1:y + 1, k] = A.TERRAIN
            n += 1
        for i, k in zip(*np.nonzero(bump)):
            y = int(above[2, i, k])                           # the highest of the three lower neighbours
            V.a[i, y + 1:h[i, k] + 1, k] = A.AIR
            n += 1
    return n


def flat_frames(F, plan):
    """A flat area's frames at a base read off the land plan: the median of the land inside its outline."""
    if F.get("base") is None:
        W = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=NY)
        A.loft(W, D6.fabric_frames(dict(F, gu=0.0, gv=0.0), 0), A.TERRAIN, per_block=4)
        foot = ndi.binary_fill_holes((W.a != A.AIR).any(axis=1))
        F["base"] = int(round(np.median(plan[foot] - W.top()[foot])))
    return D6.fabric_frames(dict(F, gu=0.0, gv=0.0), F["base"])


def build():
    # design 7's land, for the heights the flat areas and skirts are read off
    S7, _r, _m = D7.build()
    plan = S7.V.top()[:, :]
    bd = Board()
    V = bd.V
    rng = np.random.default_rng(7)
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
    road_m = RD.road_cols(V)
    masks, skirts = {}, np.zeros((V.nx, V.nz), bool)
    for F in FABRICS + FLATS:
        if F in FLATS:
            fr = flat_frames(F, plan)
            F = dict(F)
        hb = V.top().copy()
        m, sk = None, None

        def lay(F=F):
            nonlocal m, sk
            m, sk = D7.lay_fabric(V, bd.J, F, plan, road_m)
        bd.step(f"the {F['name']} flat area and its skirt", lay, intent="plateau")
        masks[F["name"]] = m
        skirts |= sk
    bd.shot("flat areas and skirts")
    keep_out = RD.road_cols(V) | skirts
    for m in masks.values():
        keep_out |= m
    for k in range(len(D7.CUTS) - 1):
        for side in ("east", "west"):
            Sd = D4.Side(road, side)
            ss = [Sd.E["s"][0]] + [Sd.s_at_z(z) for z in D7.CUTS[1:-1]] + [Sd.E["s"][-1]]
            bl = [D4.boundary(Sd, s, spec) for s, spec in zip(ss, D7.BOUNDS[side])]
            for p in bl[0][1:]:
                p[2] = Z0
            for p in bl[-1][1:]:
                p[2] = Z1
            how, why, spec = SECTIONS[(side, k)]
            fr = (D4.across_section(Sd, ss[k], ss[k + 1], bl[k], bl[k + 1], rng) if how == "across" else
                  D4.along_section(Sd, ss[k], ss[k + 1], bl[k], bl[k + 1], spec, rng))
            bd.step(f"the {side} land, z {D7.CUTS[k]}..{D7.CUTS[k + 1]}",
                    lambda fr=fr: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=keep_out), intent="terrain")
    bd.shot("land")
    found = seams(bd)
    bd.shot("seams the reading finds", extra=found)
    gaps = (V.top() <= FLOOR + 1) & ~RD.road_cols(V)
    gap_cols = int(gaps.sum())
    flat_m = np.zeros((V.nx, V.nz), bool)
    for m in masks.values():
        flat_m |= m
    before_m = plain(V, flat_m)
    fix_across(bd, gaps, "a gap", least=1, keep=flat_m)
    still = (V.top() <= FLOOR + 1) & ~RD.road_cols(V)

    def leftover():
        h = V.top()
        _d, idx = ndi.distance_transform_edt(still, return_indices=True)
        for i, k in zip(*np.nonzero(still)):
            V.a[i, :h[idx[0][i, k], idx[1][i, k]] + 1, k] = A.TERRAIN
        return int(still.sum())
    bd.step("gap columns no frame could reach, at their neighbours' height", leftover)
    for _ in range(2):                                        # a seam fixed can leave a smaller one beside it
        fix_across(bd, seams(bd), "a seam", reach=5, keep=flat_m)
    bd.step("cleanup: one-block holes filled, single blocks taken down", lambda: cleanup(V), intent="terrain")
    after = seams(bd)
    after_m = plain(V, flat_m)
    bd.shot("gaps and seams fixed, cleaned up")
    h = V.top()
    for name in ("monument", "spawn"):
        x, z, _ = PLACES[name]
        i, k = x - V.x0, z - V.z0
        y = int(h[i, k])
        if name == "monument":                                # three high, floating 4 over the ground, air beneath
            V.a[i, y + 4:y + 7, k] = A.MONUMENT
        else:
            V.a[i - 2:i + 3, y, k - 2:k + 3] = A.SPAWN
    bd.shot("markers")
    return bd, road, masks, dict(found=int(found.sum()), after=int(after.sum()), gaps=gap_cols,
                                 gaps_left=int(still.sum()), before_m=before_m, after_m=after_m)


def readings(bd, road, masks, n):
    V = bd.V
    h = V.top()
    out = [f"seam columns the reading finds after the land: {n['found']}; after the fixes: {n['after']} (fix lofts are owners "
           f"too, so their edges count)",
           f"steps of 2+ between neighbouring columns (not road, not flat areas): {n['before_m'][0]} -> {n['after_m'][0]}; "
           f"straight crease columns: {n['before_m'][1]} -> {n['after_m'][1]}",
           f"gap columns no loft reached: {n['gaps']}; after the gap lofts: {n['gaps_left']}"]
    for side in ("east", "west"):
        r = D4.road_side(V, road, side)
        out.append(f"{side} of the road: wall 4+ within 3 on {r['wall']:.0f}% (longest {r['longest']}), flat "
                   f"{r['flat']:.0f}%")
    for F in FABRICS + FLATS:
        out.append(D6.plateau_read(V, dict(F, base=F.get("base")), masks[F["name"]]))
    keep = ~RD.road_cols(V)
    keep[:3, :] = keep[-3:, :] = False; keep[:, :3] = keep[:, -3:] = False
    import night_design5 as D5
    out.append(f"flat land (slope 1 in 7 or less): {D5.flat_share(h, keep):.0f}% (design 7: 9%, Alpine Mining II: 15%)")
    holes = sum(int((V.a[i, :h[i, k], k] == A.AIR).sum()) for i in range(V.nx) for k in range(V.nz))
    out.append(f"air under the surface: {holes} blocks")
    return out


def renders(bd):
    import night_blocks as NB
    os.makedirs(OUTDIR, exist_ok=True)
    for j, (name, a) in enumerate(bd.shots):
        b = a.copy()
        b[b == LAPIS] = A.MARK
        NB.studio_iso(b, os.path.join(OUTDIR, f"{j + 1}.png"), x0=X0, z0=Z0, corner="se", scale=3,
                      title=f"design 9, step {j + 1}: {name}")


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
        for code, (bid, d) in BLOCKS.items():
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
        w.sign(X0 + x0 + 2, y, Z0, D7_sign(j, name), rot=8)
    tmp = tempfile.mkdtemp(prefix="design9-")
    w.save(tmp, "DTM design 9", (X0 + 4, FLOOR + 1, Z0 + 4))
    print(write(tmp, out))


def D7_sign(j, name):
    words, lines, cur = name.split(), [f"design 9, step {j + 1}"], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > 15:
            lines.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    return (lines + ["", "", ""])[:4]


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
