"""The box step: held boxes (`pgmvox.volume.held.HeldBox`) laid with the flat areas, built round by the first pass
and the mesh, opened after the caves, and checked. The box itself, its rim, its cover and its detail are pgmvox's;
this module only puts them into the steps.

    2   each footprint and each open door's apron laid at the box's floor in the box's stage; both join the flat
        areas' mask, so no first-pass loft crosses them, and a frame aimed at the box ends at its floor
    5b  after the passes, the footprint raised solid to the roof
    6   a buried roof comes off the laid ground; edge points on a footprint give way to the box's rim; the cover
        over a buried roof is held by mesh points (`cover_over`), as a cave's course is
    7c  after the caves, the inside and the doors opened; a box with `under` given rock under it shaped like an
        island's underside instead of a column in its stage down to the floor (`undersides`)

**`under` is opt-in, one key on a box:** `"under": {"taper": [4, 0.9], "reach": 6}`. Under the box's floor the rock
ends where `surface.terrain.island_bottom` puts it, `taper` blocks at the void plus that much a block in; the land
within `reach` blocks of the footprint is cut the same way, eased to nothing at `reach`, so the box and the ground
it stands on taper together and meet the board's sheer edge further off. A held space's footprint keeps its rock
down from its lowest held block, so a stair tower or a lane under the box is never opened. What stays under the
floor is given the floor's stage, not the box's. A box without the key is built as before.
"""
from __future__ import annotations

import math

import numpy as np

from pgmvox.ground import arceon as A
from pgmvox.volume.held import HeldBox, cover_over, door_shut, filled_inside, mesh_height, roof_cover

from .board import STAGE_ID
from .road import road_cols


def boxes(bd):
    return [HeldBox(b) for b in bd["boxes"]]


def _mask(V, cols):
    m = np.zeros((V.nx, V.nz), bool)
    for x, z in cols:
        i, k = x - V.x0, z - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz:
            m[i, k] = True
    return m


def _stand(V, m, y):
    """The columns of a mask made exactly `y` high: filled up to it, cut down to it."""
    for i, k in zip(*np.nonzero(m)):
        V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
        V.a[i, y + 1:, k] = A.AIR
    return int(m.sum())


def lay(cv, bd, flat_m):
    """Step 2: every box and its doors' aprons laid and added to `flat_m`. Returns the outlines for the step's map."""
    V = cv.V
    road = road_cols(V)
    marks = []
    for F in boxes(bd):
        foot = _mask(V, F.cols())
        if (foot & road).any():
            raise ValueError(f"box {F.name}: its footprint lies on the main path")
        cv.step(f"box {F.name}", lambda foot=foot, y=F.floor: _stand(V, foot, y))
        _own(cv, foot, bd["box"]["floor"], F.floor)
        ap = _mask(V, F.aprons()) & ~road & ~foot
        if ap.any():
            # in the box's stage, not the flat areas': the first pass's seat grades toward a flat area's rim, and
            # would grade the footprint beside the apron down with it
            cv.step(f"box {F.name}, its doors' aprons", lambda ap=ap, y=F.floor: _stand(V, ap, y))
        flat_m |= foot | ap
        x0, x1, z0, z1, y = F.x0 - 0.5, F.x1 + 0.5, F.z0 - 0.5, F.z1 + 0.5, F.roof
        marks.append(np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), (x0, y, z0)], float))
    return marks


def _own(cv, foot, lo, hi):
    ys = np.arange(cv.V.ny)[None, :, None]
    cv.stage[foot[:, None, :] & (ys > lo) & (ys <= hi)] = STAGE_ID["box"]


def rise(cv, bd):
    """Step 5b: every footprint raised solid to its roof. Laid at the floor until now, a first-pass frame that met
    the box met it at the height its open faces meet the ground."""
    for F in boxes(bd):
        foot = _mask(cv.V, F.cols())
        cv.step(f"box {F.name} raised", lambda foot=foot, y=F.roof: _stand(cv.V, foot, y))
        _own(cv, foot, bd["box"]["floor"], F.roof)


def unlaid(V, laid, bd):
    """Step 6: the laid ground with every buried roof taken off, so the mesh builds over it."""
    laid = laid.copy()
    for F in boxes(bd):
        if F.roof_buried:
            laid &= ~_mask(V, F.cols())
    return laid


def rim(V, P, bd):
    """Step 6: edge points on a footprint dropped, and each box's rim added (grid coordinates)."""
    keep = np.ones(len(P), bool)
    add = []
    for F in boxes(bd):
        foot = _mask(V, F.cols())
        for j, (x, z, _y) in enumerate(P):
            i, k = int(round(x)), int(round(z))
            if 0 <= i < V.nx and 0 <= k < V.nz and foot[i, k]:
                keep[j] = False
        add += [(x - V.x0, z - V.z0, y) for x, z, y in F.rim()]
    return np.vstack([P[keep], np.array(add, float).reshape(-1, 3)])


def cover(V, laid, P, bd):
    """Step 6: mesh points holding the cover over every buried roof, and the laid columns short of it."""
    needs = [n for F in boxes(bd) for n in F.roof_needs()]
    return cover_over(V.top(), laid, mesh_height(P), needs, V.x0, V.z0)


def hollow(V, stage, bd):
    """Step 7c: each box's inside opened from over the floor to under the roof, and its doors cut through the
    wall up their height. Returns the blocks opened."""
    n = 0
    for F in boxes(bd):
        cuts = [(c, F.roof - 1) for c in F.inner()] + [(c, F.door_top(d)) for d in F.doors for c in F.door_cols(d)]
        for (x, z), y1 in cuts:
            i, k = x - V.x0, z - V.z0
            n += int((V.a[i, F.floor + 1:y1 + 1, k] != A.AIR).sum())
            V.a[i, F.floor + 1:y1 + 1, k] = A.AIR
            stage[i, F.floor + 1:y1 + 1, k] = 0
    return n


def undersides(V, stage, bd):
    """Step 7c: under every box with `under`, the rock cut to an island's underside (module notes). Returns the
    blocks cut, or None when no box asks for it."""
    from scipy import ndimage as ndi
    from pgmvox.surface.terrain import island_bottom
    from pgmvox.volume.held import HeldSpace
    asked = [F for F in boxes(bd) if F.b.get("under")]
    if not asked:
        return None
    floor = bd["box"]["floor"]
    top = V.top().astype(int)
    land = top > floor
    hold = np.full(top.shape, 10 ** 6, int)                 # the lowest held block of a space in each column
    for s in bd.get("spaces", []):
        S = HeldSpace(s)
        for (x, y, z) in S.held():
            i, k = x - V.x0, z - V.z0
            if 0 <= i < V.nx and 0 <= k < V.nz:
                hold[i, k] = min(hold[i, k], y)
    n = 0
    for F in asked:
        u = F.b["under"]
        taper, reach = tuple(u.get("taper", (4, 0.9))), float(u.get("reach", 6))
        foot = _mask(V, F.cols())
        eff = np.where(foot, F.floor, top)
        eff = np.minimum(eff, hold)
        bottom = island_bottom(eff, land, np.zeros(land.shape, bool), taper=taper, floor=floor)
        d = ndi.distance_transform_edt(~foot)
        wgt = np.clip(1.0 - d / max(reach, 1e-6), 0.0, 1.0)
        cut = np.floor(floor + wgt * (bottom - floor)).astype(int)
        for i, k in np.argwhere(land & (wgt > 0)):
            b = int(cut[i, k])
            if b > floor + 1:                                # the board's floor goes too: no plate left in the air
                n += int((V.a[i, :b, k] != A.AIR).sum())
                V.a[i, :b, k] = A.AIR
                stage[i, :b, k] = 0
        under_floor = foot[:, None, :] & (np.arange(V.ny)[None, :, None] < F.floor) & (V.a != A.AIR)
        stage[under_floor & (stage == STAGE_ID["box"])] = STAGE_ID["floor"]
    return n


# ---- the gate --------------------------------------------------------------------------------------------------
def check(built, reach=3, tolerance=2.0):
    """The box's gate, after Fire and Ice's kit: the land never let into the box (its blocks before the hollowing,
    and inside the walls at the end); the cover over a buried roof; each door open `reach` deep with ground at its
    floor in front (`door_blocks`); and no loft click far outside its span (`mesh_outside`)."""
    bd = built.board
    V = built.final()
    st7 = next(s for s in built.shots if s[0].startswith("7 "))[3]
    solid = V.a != A.AIR
    h = V.top()
    lines = []
    for F in boxes(bd):
        taken = sum(int((st7[x - V.x0, bd["box"]["floor"] + 1:F.roof + 1, z - V.z0] != STAGE_ID["box"]).sum())
                    for x, z in F.cols())
        inner = len(F.inner()) * (F.roof - F.floor - 1)
        lines.append(f"box {F.name} ({F.kind}): {F.x1 - F.x0 + 1} x {F.z1 - F.z0 + 1} x {F.roof - F.floor + 1} at x "
                     f"{F.x0}..{F.x1}, z {F.z0}..{F.z1}, floor {F.floor}, roof {F.roof}; held: {taken} of its blocks "
                     f"taken by the land before the hollowing, {filled_inside(solid, V.x0, V.z0, F)} of {inner} inside "
                     f"the walls solid at the end")
        cov = roof_cover(h, V.x0, V.z0, F)
        if F.roof_buried:
            low = [(x, z, c) for (x, z), c in zip(F.inner(), cov) if c < F.cover]
            lines.append(f"  cover over the buried roof: least {min(cov)}, median {int(np.median(cov))}, wanted "
                         f"{F.cover}; short at {len(low)} of {len(cov)} columns" + (f", e.g. {low[:4]}" if low else ""))
        else:
            lines.append(f"  roof open: ground over the roof at {sum(c > 0 for c in cov)} columns inside the walls")
        for d in F.doors:
            shut, ground = door_shut(solid & (V.a != A.WATER), V.x0, V.z0, F, d, reach)
            off = sorted({g for g in ground if abs(g) > 1})
            lines.append(f"  door {d['face']}{' to the cave' if d.get('to') == 'cave' else ''}: "
                         + ("open" if not shut else f"{len(shut)} blocks shut it, e.g. {shut[:4]}") + f" {reach} deep; "
                         + ("ground in front at the floor" if not off else
                            f"ground in front off the floor by {off} at {sum(abs(g) > 1 for g in ground)} columns"))
    lines.append(loft_line(built, tolerance))
    return lines


def loft_line(built, tolerance=2.0):
    """Loft clicks (the flat areas' and the first pass's) inside a box, or more than `tolerance` outside the
    board's land; a first-pass click aimed past the edge is aimed there on purpose and cut at the edge."""
    from pgmvox.geom.shapes import inside as _inside
    bd = built.board
    pts = set()
    for _name, _a, marks, _st in built.shots[1:4]:
        for m in marks:
            if m[0] == "pink":
                pts |= {(round(p[0], 2), round(p[2], 2), "flat") for fr in m[1] for p in fr}
            elif m[0] == "frames":
                for fr, how in zip(m[1], m[2]):
                    pts.add((round(fr[0][0], 2), round(fr[0][2], 2), "path"))
                    pts.add((round(fr[1][0], 2), round(fr[1][2], 2), "edge" if "edge" in how else "far"))
    in_box = [(x, z) for F in boxes(bd) for x, z, w in pts
              if w != "edge" and F.x0 + 0.5 <= x <= F.x1 - 0.5 and F.z0 + 0.5 <= z <= F.z1 - 0.5]
    b = bd["box"]
    rect = [(b["x"][0] - 0.5, b["z"][0] - 0.5), (b["x"][1] + 0.5, b["z"][0] - 0.5), (b["x"][1] + 0.5, b["z"][1] + 0.5),
            (b["x"][0] - 0.5, b["z"][1] + 0.5)]
    polys = [bd["outline"] or rect] + [isl["outline"] for isl in bd["islands"]]
    far = []
    for x, z, w in sorted(pts):
        if w == "edge" or (bd["middle"] and z < 0):
            continue
        if any(_inside(np.array([x]), np.array([z]), p)[0] for p in polys):
            continue
        if min(_seg_dist(x, z, p) for p in polys) > tolerance:
            far.append((x, z))
    return (f"loft clicks: {len(pts)}; inside a box {len(in_box)}; more than {tolerance:g} outside the land "
            f"{len(far)}" + (f", e.g. {far[:4]}" if far else ""))


def _seg_dist(x, z, poly):
    best = 1e9
    for (ax, az), (bx, bz) in zip(poly, list(poly[1:]) + [poly[0]]):
        dx, dz = bx - ax, bz - az
        t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / ((dx * dx + dz * dz) or 1)))
        best = min(best, math.hypot(x - ax - t * dx, z - az - t * dz))
    return best
