"""Design 7, shown click by click: every road, path and loft first as the points clicked for it, in its own colour of
wool, and only then solved.

    python design7_steps.py                 # renders of a few steps, to check (renders/design7-steps/)
    python design7_steps.py <world-dir>     # the world: one copy of the board per step, in three rows

The same board as `design7.py`, built in the same order with the same clicks; only the steps are finer. Rows, each
read west to east:

    row 1  the rectangle, the places, their heights, the road's points, the road, the village path's points, the path
    row 2  for each plateau: its clicks, the plateau, its skirt's points, the skirt
    row 3  for each section of the road, each side: the loft's clicks, the loft; then the markers

A loft's clicks stay in the copy where it is solved, set into its surface, so it shows where they landed.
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

A = D7.A
X0, X1, Z0, Z1, FLOOR = D7.X0, D7.X1, D7.Z0, D7.Z1, D7.FLOOR
OUTDIR = os.path.join(D7.HERE, "..", "renders", "design7-steps")
WOOL = 100                                   # material codes 100..115: wool of that colour
NY = 64

COLOUR = {"road": 4, "village path": 1,                                   # yellow, orange
          "monument": 2, "spawn": 6, "village": 10,                       # magenta, pink, purple
          "monument skirt": 3, "spawn skirt": 9, "village skirt": 11,     # light blue, cyan, blue
          ("east", 0): 5, ("east", 1): 13, ("east", 2): 12, ("east", 3): 14,   # lime, green, brown, red
          ("west", 0): 0, ("west", 1): 8, ("west", 2): 7, ("west", 3): 15}     # white, light grey, grey, black
NAMES = ["white", "orange", "magenta", "light blue", "yellow", "lime", "pink", "grey", "light grey", "cyan",
         "purple", "blue", "brown", "green", "red", "black"]
BLOCKS = dict(D7.BLOCKS)
BLOCKS[A.SPAWN] = (159, 14)                  # the spawn pad in red clay, so no wool colour means two things
BLOCKS.update({WOOL + c: (35, c) for c in range(16)})


class Steps:
    def __init__(self, V):
        self.V, self.rows = V, [[], [], []]

    def shot(self, row, name, extra=None):
        a = self.V.a.copy()
        if extra is not None:
            pts, code = extra
            for x, y, z in pts:
                i, yy, k = int(math.floor(x)) - X0, int(round(y)), int(math.floor(z)) - Z0
                if 0 <= i < a.shape[0] and 0 < yy < a.shape[1] and 0 <= k < a.shape[2]:
                    a[i, yy, k] = code
        self.rows[row].append((name, a))


def clicks(frames):
    return [tuple(p) for f in frames for p in np.asarray(f, float)]


def on_surface(V, pts):
    """A solved loft's clicks set into the surface it made: the top block of each click's column."""
    h = V.top()
    out = []
    for x, _y, z in pts:
        i, k = int(math.floor(x)) - X0, int(math.floor(z)) - Z0
        if 0 <= i < V.nx and 0 <= k < V.nz:
            out.append((x, h[i, k], z))
    return out


def road_step(S, J, row, name, knots, width):
    code = WOOL + COLOUR[name]
    pts = [(x + 0.5, y + 1, z + 0.5) for x, y, z in knots]           # a knot is the block clicked, on the ribbon
    S.shot(row, f"{name}: points", (pts, code))
    r = dict(knots=np.array(knots), width=width, c=B.curve(np.array(knots)), name=name)
    D7.clear_marks(S.V)                       # the markers step aside while a road is laid, and come back after
    B4.lay_road(S.V, J, name, r)
    D7.mark_places(S.V, height=True)
    S.shot(row, f"{name}: laid", (pts, code))
    return r


def fabric_steps(S, J, F, plan, road_m):
    V = S.V
    name = F["name"]
    fr = D6.fabric_frames(dict(F, gu=0.0, gv=0.0), F["base"])
    S.shot(1, f"{name} plateau: clicks", (clicks(fr), WOOL + COLOUR[name]))
    hb = V.top().copy()
    J.step(f"loft the {name} plateau", lambda: A.loft(V, fr, A.TERRAIN, down=True, per_block=4), intent="plateau")
    changed = V.top() != hb
    m = ndi.binary_fill_holes(ndi.binary_closing(changed, iterations=1))
    h = V.top()
    _d, idx = ndi.distance_transform_edt(~changed, return_indices=True)
    for i, k in zip(*np.nonzero(m & ~changed)):
        y = h[idx[0][i, k], idx[1][i, k]]
        V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
    S.shot(1, f"{name} plateau: lofted", (on_surface(V, clicks(fr)), WOOL + COLOUR[name]))
    skirt = skirt_frames(V, F, fr, plan, road_m)
    code = WOOL + COLOUR[f"{name} skirt"]
    S.shot(1, f"{name} skirt: points", (clicks(skirt), code))
    J.step(f"loft the {name} plateau's skirt",
           lambda: A.loft(V, skirt, A.TERRAIN, down=True, closed=True, skip_cols=road_m | m), intent="plateau")
    sk = (V.top() != hb) & ~m
    S.shot(1, f"{name} skirt: lofted", (on_surface(V, clicks(skirt)), code))
    return m, sk


def skirt_frames(V, F, fr, plan, road_m):
    """design7.lay_fabric's skirt, the same loops from the same seed: the outline through the corners, a loop a share
    of the way out a little above the rim, a loop on the land as it would be lofted without the plateau."""
    cs = D6.corners(fr)
    cen = cs[:, [0, 2]].mean(axis=0)
    rng = np.random.default_rng(len(F["name"]) + 7)
    mid, outer = [], []
    for p in cs:
        u = p[[0, 2]] - cen
        u /= np.linalg.norm(u) + 1e-9
        d = rng.uniform(6, 10)
        r = 1.0
        while r < d:
            x, z = p[0] + u[0] * r, p[2] + u[1] * r
            i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
            if not (1 <= i < V.nx - 1 and 1 <= k < V.nz - 1) or road_m[i, k]:
                break
            r += 0.5
        d = max(r - 1.0, 2.0)
        xo, zo = p[0] + u[0] * d, p[2] + u[1] * d
        io = int(np.clip(math.floor(xo) - V.x0, 0, V.nx - 1)); ko = int(np.clip(math.floor(zo) - V.z0, 0, V.nz - 1))
        ho = plan[io, ko]
        q = rng.uniform(0.3, 0.45)
        mid.append((p[0] + u[0] * d * q, round(p[1] + (ho - p[1]) * rng.uniform(0.15, 0.3)), p[2] + u[1] * d * q))
        outer.append((xo, ho, zo))
    return [cs, np.array(mid, float), np.array(outer, float)]


def land_steps(S, J, road, keep_out, rng):
    V = S.V
    for k in range(len(D7.CUTS) - 1):
        for side in ("east", "west"):
            Sd = D4.Side(road, side)
            ss = [Sd.E["s"][0]] + [Sd.s_at_z(z) for z in D7.CUTS[1:-1]] + [Sd.E["s"][-1]]
            bl = [D4.boundary(Sd, s, spec) for s, spec in zip(ss, D7.BOUNDS[side])]
            for p in bl[0][1:]:
                p[2] = Z0
            for p in bl[-1][1:]:
                p[2] = Z1
            how, why, spec = D7.SECTIONS[(side, k)]
            if how == "across":
                fr = D4.across_section(Sd, ss[k], ss[k + 1], bl[k], bl[k + 1], rng)
            else:
                fr = D4.along_section(Sd, ss[k], ss[k + 1], bl[k], bl[k + 1], spec, rng)
            code = WOOL + COLOUR[(side, k)]
            label = f"z {D7.CUTS[k]}-{D7.CUTS[k + 1]} {side}"
            S.shot(2, f"{label}: clicks", (clicks(fr), code))
            J.step(f"the {side} side, z {D7.CUTS[k]}..{D7.CUTS[k + 1]}: {why} ({how})",
                   lambda: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=keep_out), intent="terrain")
            S.shot(2, f"{label}: lofted", (on_surface(V, clicks(fr)), code))


def build():
    # the land without the plateaus, for the heights the skirts run out to: as design7 does
    Vp = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=NY)
    Jp = A.BlockJournal(Vp)
    Vp.fill_floor(FLOOR, A.TERRAIN)
    rp = D7.lay_roads(Vp, Jp)
    D7.lay_village_path(Vp, Jp)
    D7.land(Vp, Jp, rp, RD.road_cols(Vp), np.random.default_rng(7))
    plan = Vp.top()

    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=NY)
    J = A.BlockJournal(V)
    S = Steps(V)
    rng = np.random.default_rng(7)
    V.fill_floor(FLOOR, A.TERRAIN)
    S.shot(0, "rectangle")
    D7.mark_places(V)
    S.shot(0, "places")
    D7.clear_marks(V); D7.mark_places(V, height=True)
    S.shot(0, "heights")
    road = road_step(S, J, 0, "road", D7.ROAD, D7.ROAD_WIDTH)
    road_step(S, J, 0, "village path", D7.VILLAGE_PATH, 3)
    D7.clear_marks(V)
    road_m = RD.road_cols(V)
    masks, skirts = {}, np.zeros((V.nx, V.nz), bool)
    for F in D7.FABRICS:
        m, sk = fabric_steps(S, J, F, plan, road_m)
        masks[F["name"]] = m
        skirts |= sk
    keep_out = RD.road_cols(V) | skirts
    for m in masks.values():
        keep_out |= m
    land_steps(S, J, road, keep_out, rng)
    h = V.top()
    low = (h <= FLOOR) & ~RD.road_cols(V)
    _d, idx = ndi.distance_transform_edt(low, return_indices=True)
    for i, k in zip(*np.nonzero(low)):
        V.a[i, :h[idx[0][i, k], idx[1][i, k]] + 1, k] = A.TERRAIN
    h = V.top()
    for name in ("monument", "spawn"):
        x, z, _ = D7.PLACES[name]
        i, k = x - V.x0, z - V.z0
        y = int(h[i, k])
        if name == "monument":
            V.a[i - 1:i + 2, y + 1, k - 1:k + 2] = A.STONE
            V.a[i, y + 2:y + 4, k] = A.MONUMENT
        else:
            V.a[i - 2:i + 3, y, k - 2:k + 3] = A.SPAWN
    S.shot(2, "markers")
    return S, int(low.sum())


def check(S, final):
    """The last copy must be design7.py's board, block for block."""
    S7, _road, _masks = D7.build()
    a7 = S7.shots[-1][1][:, :NY, :]
    same = int((a7 == final).sum())
    return same, final.size


def renders(S):
    import night_blocks as NB
    os.makedirs(OUTDIR, exist_ok=True)
    for r, row in enumerate(S.rows):
        for j, (name, a) in enumerate(row):
            if name.endswith(("points", "clicks")) and j < 4 or name in ("markers",) or "z 38-84 east" in name:
                b = a.copy()
                b[b >= WOOL] = A.MARK
                NB.studio_iso(b, os.path.join(OUTDIR, f"r{r + 1}-{j + 1:02d}.png"), x0=X0, z0=Z0, corner="se",
                              scale=3, title=f"design 7, row {r + 1}, step {j + 1}: {name}")


def sign_lines(row, j, name):
    words, lines = name.split(), [f"row {row + 1} step {j + 1}"]
    cur = ""
    for w in words:
        if len(cur) + len(w) + 1 > 15:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return (lines + ["", "", ""])[:4]


def to_world(S, out):
    from pgmvox import World
    sys.path.insert(0, D7.HERE)
    from world import write
    nx, nz = S.V.nx, S.V.nz
    stride, rowz = nx + 16, nz + 30
    cols = max(len(r) for r in S.rows)
    w = World(X0, Z0 - 2, stride * cols, rowz * len(S.rows), sy=NY)
    for r, row in enumerate(S.rows):
        for j, (name, a) in enumerate(row):
            ids = np.zeros(a.shape, np.uint16)
            dat = np.zeros(a.shape, np.uint8)
            for code, (bid, d) in BLOCKS.items():
                sel = a == code
                ids[sel] = bid
                dat[sel] = d
            ids[:, 0, :] = 7
            dat[:, 0, :] = 0
            x0, z0 = j * stride, r * rowz + 2
            w.ids[x0:x0 + nx, :, z0:z0 + nz] = ids
            w.dat[x0:x0 + nx, :, z0:z0 + nz] = dat
            # the sign stands on the board's first row of ground, facing the copy before it in the row
            w.sign(X0 + x0 + 2, FLOOR + 1 if r == 0 and j == 0 else int(np.argmax((ids[2, :, 2] == 0) & (np.arange(NY) > 0))),
                   Z0 + z0 + 2 - 2, sign_lines(r, j, name), rot=8)
    tmp = tempfile.mkdtemp(prefix="design7-steps-")
    w.save(tmp, "DTM design 7, click by click", (X0 + 4, FLOOR + 1, Z0 + 4))
    print(write(tmp, out))


def main():
    S, filled = build()
    total = sum(len(r) for r in S.rows)
    for r, row in enumerate(S.rows):
        print(f"row {r + 1}: " + " | ".join(n for n, _ in row))
    print(f"{total} copies; {filled} columns no loft reached, raised to their neighbours")
    same, size = check(S, S.rows[2][-1][1])
    print(f"the last copy against design7.py's board: {same} of {size} blocks the same")
    renders(S)
    if len(sys.argv) > 1:
        to_world(S, sys.argv[1])


if __name__ == "__main__":
    main()
