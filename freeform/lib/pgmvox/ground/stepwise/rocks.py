"""Step 7d, the rocks: each laid with the plugin's boulder brush (`arceon.rock`), flat ones angled to the ground
with `-a`, kept apart, off the path, water, painted paths, cave air and the space before each mouth."""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage as ndi

from pgmvox.ground import arceon as A

from .board import STAGE_ID
from .caves import mouth_clear, wall_mouths
from .finish import painted_cols


def lie_on(h, i0, k0, r=5):
    """-a for a rock laid on the ground at grid column (i0, k0): the plane through the ground within r, the player
    looking down it (yaw toward the downhill side) at the slope's angle (pitch). Returns the brush's angle and the
    slope in degrees."""
    I, K = np.meshgrid(np.arange(max(0, i0 - r), min(h.shape[0], i0 + r + 1)),
                       np.arange(max(0, k0 - r), min(h.shape[1], k0 + r + 1)), indexing="ij")
    M = np.column_stack([I.ravel(), K.ravel(), np.ones(I.size)])
    (gx, gz, _c), *_ = np.linalg.lstsq(M, h[I, K].ravel().astype(float), rcond=None)
    g = math.hypot(gx, gz)
    if g < 0.05:
        return dict(angled=True, pitch=0.0, yaw=0.0), 0.0
    dx, dz = -gx / g, -gz / g                                 # downhill
    yaw = math.degrees(math.atan2(-dx, dz))                   # Minecraft: yaw 0 looks +z, 90 looks -x
    return dict(angled=True, pitch=math.degrees(math.atan(g)), yaw=yaw), math.degrees(math.atan(g))


def prune(a, new):
    """A rock's stray blocks: any of its blocks touching fewer than 2 solid blocks face to face, twice over."""
    n = 0
    for _ in range(2):
        solid = (a != A.AIR) & (a != A.WATER)
        cnt = np.zeros(a.shape, np.int8)
        for ax in range(3):
            for d in (1, -1):
                cnt += np.roll(solid, d, axis=ax)
        stray = new & (cnt < 2)
        a[stray] = A.AIR
        new &= ~stray
        n += int(stray.sum())
    return n


def place_rocks(V, st, carved, rocks, caves, painted, seed):
    """Every rock in turn, each from its own seed (`seed` + its index); one landing within `gap` of another is
    undone and stepped away from it, up to 12 tries. Returns the report lines."""
    X0, Z0 = V.x0, V.z0
    a = V.a
    h = V.top()
    gap = rocks["gap"]
    items = rocks["items"]
    banned = (a == A.PATH).any(axis=1) | (a == A.WATER).any(axis=1) | painted_cols(V, painted)
    keep_open = set()
    if caves:
        for _k, m in wall_mouths(caves):
            keep_open |= mouth_clear(m)

    def ok(x, y, z):
        i, k = x - X0, z - Z0
        if not (0 <= i < V.nx and 0 <= k < V.nz) or banned[i, k] or carved[i, y, k] or (x, y, z) in keep_open:
            return False
        return a[i, y, k] == A.AIR
    lines = []
    sid = STAGE_ID["rocks"]
    taken = np.zeros((V.nx, V.nz), bool)                     # columns other rocks stand on
    placed_at = []
    for j, (what, (x, z), kw, why) in enumerate(items):
        x0_, z0_ = x, z
        kept = False
        kw = dict(kw)
        lie = kw.pop("lie", False)
        tilt = 0.0
        for _tries in range(12):
            i, k = x - X0, z - Z0
            top = int(h[i, k])
            if lie:
                ang, tilt = lie_on(h, i, k)
                kw.update(ang)
            before = a.copy()
            n = A.rock(V, (x, top, z), A.STONE, rng=np.random.default_rng(seed + j), mask=ok, **kw)
            new = (a == A.STONE) & (before != A.STONE)
            pruned = prune(a, new)
            n -= pruned
            cols = new.any(axis=1)
            if not taken.any():
                kept = True
                break
            d, idx = ndi.distance_transform_edt(~taken, return_indices=True)
            if d[cols].min() >= gap:
                kept = True
                break
            a[:] = before                                    # too close: undo, step away from the nearest rock
            ci, ck = np.nonzero(cols & (d < gap))
            ni, nk = idx[0][ci[0], ck[0]], idx[1][ci[0], ck[0]]
            vx, vz = i - ni, k - nk
            L = math.hypot(vx, vz) or 1.0
            x, z = int(round(x + vx / L * 1.5)), int(round(z + vz / L * 1.5))
        if not kept:                                         # no place for it apart from the others: left out
            a[:] = before
            lines.append(f"  {what} near ({x0_},{z0_}), {why}: left out, no room apart from its neighbours")
            placed_at.append(None)
            continue
        taken |= new.any(axis=1)
        st[new] = sid
        ci_, ck_ = np.nonzero(new.any(axis=1))
        j_ = int(np.argmin(np.hypot(ci_ + X0 - x, ck_ + Z0 - z))) if len(ci_) else 0
        placed_at.append((int(ci_[j_] + X0), int(ck_[j_] + Z0)) if len(ci_) else (x, z))
        if (x, z) != (x0_, z0_):
            why = f"{why}; moved {math.hypot(x - x0_, z - z0_):.0f} to keep apart"
        if lie:
            why = f"{why}; laid with -a to the ground's {tilt:.0f} degrees"
        if pruned:
            why = f"{why}; {pruned} stray blocks trimmed"
        ys = np.nonzero(new.any(axis=(0, 2)))[0]
        foot = int(new.any(axis=1).sum())
        relief = int(h[max(0, i - 4):i + 5, max(0, k - 4):k + 5].max() - h[max(0, i - 4):i + 5, max(0, k - 4):k + 5].min())
        lines.append(f"  {what} at ({x},{z}), {why}: {n} blocks, {foot} columns, top "
                     f"{int(ys.max()) - top if len(ys) else 0:+d} over the ground, thickest column "
                     f"{int(new.sum(axis=1).max())}, ground relief round it {relief}")
    lab, nlab = ndi.label(taken, structure=np.ones((3, 3)))
    d_all = []
    for j in range(1, nlab + 1):                             # the gap from each rock to its nearest neighbour
        dd = ndi.distance_transform_edt(lab != j)
        others = (lab > 0) & (lab != j)
        if others.any():
            d_all.append(dd[others].min())
    owner = {}
    for (what, (x, z), _kw, _w), c in zip(items, placed_at):
        if c is None:
            continue
        owner.setdefault(int(lab[c[0] - X0, c[1] - Z0]), []).append(f"{what} ({c[0]},{c[1]})")
    for v in owner.values():
        if len(v) > 1:
            lines.append(f"  touching: {', '.join(v)}")
    lines.append(f"  {sum(c is not None for c in placed_at)} rocks stand as {nlab} separate footprints; nearest "
                 f"neighbours {min(d_all):.0f} to {np.median(d_all):.0f} (median) blocks apart")
    return lines
