"""Design 7: a new half board made in the author's order, every step kept, for the stepwise review on the build server.

    python design7.py                    # the steps as renders (renders/design7/) and readings (mine, not the author's)
    python design7.py <world-dir>        # and the world: one copy of the board per step, side by side along x

The order (STEPWISE.md), each a step the author walks beside the one before:

 1. the rectangle, Alpine Mining's footprint made even (94 x 160, one team's half; z 0 is the middle, z 159 the back)
 2. the places, marked on the flat: the middle, the monument, the spawn, a village, a lookout
 3. their heights, as marker pillars: the middle low (a trough), the monument a shelf beside the road, the spawn high
    at the back, the village a shelf above the road, the lookout a peak on the east edge
 4. the main road, `//road -d` through knots clicked about every 9 blocks, bending both ways: level by the middle,
    climbing steeply, level past the monument, climbing to the spawn
 5. a side path from the road up to the village, narrower
 6. the plateaus, each a fabric of four frames (2, 3, 3, 2 clicks) at its height, seated by a skirt from its corners
 7. the land, one section of the road at a time, both sides, each section decided first:
      z 0..38, the road level:     east a dropped bay, near flat (along)   west a low hill in the road's bulge (along)
      z 38..84, the road climbing: east a short cliff then a shelf (along) west the village shelf, the land rising
                                                                            to the edge (across, few clicks)
      z 84..102, level, monument:  east a hill rising to the lookout peak, cut off by the edge (along)
                                   west the monument's shelf, a shallow bay round it (along)
      z 102..159, climbing:        east rising to the edge (across)        west a mountain cut off by the edge,
                                                                            the spawn's shelf under it (along)
 8. the markers: the monument raised on a pedestal, the spawn pad

Built with the night study's tools (`pgmvox.ground.arceon`, with the plugin's loft resampling) and its section
machinery (designs 4-6). Placeholders only: stone terrain, a hardened-clay path, obsidian monument, red wool spawn,
gold markers. Every column stands on bedrock at y 0. The numbers it prints are mine; nothing in the world carries one.
"""
from __future__ import annotations

import math
import os
import sys
import tempfile

import numpy as np
from scipy import ndimage as ndi

import night_board as B
import night_board4 as B4
import night_common as C
import night_design4 as D4
import night_design5 as D5
import night_design6 as D6
import night_read as RD

A = C.A
X0, X1, Z0, Z1 = D4.X0, D4.X1, D4.Z0, D4.Z1          # -47..46, 0..159: the same rectangle as the night's designs
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "renders", "design7")
FLOOR = 4

# 2-3. the places and their heights (x, z, y)
PLACES = {
    "middle": (0, 3, 12),
    "monument": (-9, 95, 23),
    "spawn": (-11, 149, 31),
    "village": (-28, 47, 18),
    "lookout": (40, 118, 44),
}

# 4. the main road: from the middle to the monument's shelf, past the spawn to the board's back edge. A knot about every 9 blocks, bending both
# ways: level by the middle (12-14), climbing steeply (14 to 22 over 46), level past the monument, climbing to 31.
ROAD = [(-3, 12, 0), (5, 12, 9), (11, 12, 18), (9, 13, 28), (-1, 14, 36), (-9, 15, 45), (-8, 17, 55), (1, 19, 63),
        (10, 21, 72), (12, 22, 82), (6, 22, 90), (1, 23, 99), (3, 24, 108), (11, 26, 117), (14, 28, 126),
        (9, 30, 135), (1, 31, 142), (-3, 31, 149), (-4, 31, 159)]
ROAD_WIDTH = 4
# 5. the village path, narrower, from the road's west edge up to the village shelf
VILLAGE_PATH = [(-10, 15, 42), (-15, 16, 45), (-20, 17, 44), (-24, 18, 47)]

# 6. the plateaus as fabric: centre, turn (degrees), frames of (u, v, height above the base) clicks
FABRICS = [
    dict(name="monument", cx=-12, cz=95, turn=80, base=23, frames=[      # level with the road, rising 2 to the back
        [(-6, -6, 0), (6, -6.5, 0)],
        [(-9, -2, 0), (0, -1, 0), (9, -2.5, 1)],
        [(-9, 2.5, 1), (-1, 3.5, 1), (8, 2, 1)],
        [(-5, 6.5, 2), (5, 6, 2)]]),
    dict(name="spawn", cx=-14, cz=151, turn=10, base=31, frames=[        # at the road's end, the mountain behind
        [(-6, -5, 0), (6, -5.5, 0)],
        [(-9, -1.5, 0), (1, -1, 0), (8, -2, 0)],
        [(-8, 2.5, 1), (0, 3, 0), (8, 2, 1)],
        [(-5, 6, 1), (5, 5.5, 2)]]),
    dict(name="village", cx=-29, cz=50, turn=-25, base=18, frames=[      # a shelf above the road, a soft bulge
        [(-7, -7, 0), (6, -7.5, 0)],
        [(-10, -2.5, 0), (0, -1.5, 1), (10, -3, 0)],
        [(-10, 2.5, 1), (-1, 3.5, 2), (10, 2, 1)],
        [(-6, 7.5, 2), (6, 7, 2)]]),
]

# 7. the sections, cut where the road's grade changes (by the road's z), each lofted its own way on each side
CUTS = [0, 38, 84, 102, 159]
# Boundary lines at each cut, per side: the first and second clicks out from the road's edge as (blocks out, height
# above the road there), then the board edge's height. The first and last lie on the board's ends.
BOUNDS = {
    "east": [((9, -1), (22, 1), 20), ((3, 4), (12, 6), 30), ((5, 2), (16, 8), 36), ((4, 3), (14, 9), 40),
             ((6, 2), (16, 5), 34)],
    "west": [((6, 1), (18, 3), 22), ((4, 3), (14, 6), 28), ((6, 1), (20, 6), 36), ((5, 0), (16, 5), 40),
             ((3, 1), (14, 9), 46)],
}
# How each section is lofted: "along" with its frames' interior clicks (u along the section, blocks out, height above
# the road) and the board edge's (u, height); or "across" with a few clicks a frame, square to the road then out.
SECTIONS = {
    ("east", 0): ("along", "a dropped bay, near flat",
                  dict(f1=[(0.35, 12, -2), (0.7, 13, -2)], f2=[(0.5, 24, 0)], edge=[(0.4, 22), (0.75, 26)])),
    ("west", 0): ("along", "a low hill in the road's bulge",
                  dict(f1=[(0.4, 7, 3), (0.7, 6, 2)], f2=[(0.5, 17, 7)], edge=[(0.45, 26)])),
    ("east", 1): ("along", "a short cliff off the road, then a shelf",
                  dict(f1=[(0.25, 2, 2), (0.45, 2.5, 5), (0.6, 3, 5), (0.8, 5, 3)],
                       f2=[(0.4, 11, 6), (0.7, 14, 7)], edge=[(0.35, 33), (0.7, 35)])),
    ("west", 1): ("across", "the village shelf, the land rising to the edge", None),
    ("east", 2): ("along", "a hill rising to the lookout, cut off by the edge",
                  dict(f1=[(0.5, 6, 3)], f2=[(0.5, 18, 11)], edge=[(0.5, 44)])),
    ("west", 2): ("along", "a shallow bay round the monument's shelf",
                  dict(f1=[(0.5, 18, 0)], f2=[(0.5, 26, 4)], edge=[(0.5, 38)])),
    ("east", 3): ("across", "rising to the edge", None),
    ("west", 3): ("along", "a mountain cut off by the edge, the spawn's shelf under it",
                  dict(f1=[(0.35, 8, 3), (0.7, 7, 1)], f2=[(0.3, 20, 10), (0.65, 24, 8)],
                       edge=[(0.3, 46), (0.55, 52), (0.85, 40)])),
}

BLOCKS = {A.TERRAIN: (1, 0), A.PATH: (172, 0), A.WATER: (9, 0), A.TREE: (18, 1), A.MONUMENT: (49, 0),
          A.STONE: (1, 5), A.SPAWN: (35, 14), A.MARK: (41, 0)}


class Steps:
    """The board after each step, and the journal's diff for it."""
    def __init__(self, V, J):
        self.V, self.J, self.shots = V, J, []

    def shot(self, name):
        self.shots.append((name, self.V.a.copy()))


def mark_places(V, height=False):
    for name, (x, z, y) in PLACES.items():
        i, k = x - V.x0, z - V.z0
        top = y if height else FLOOR + 1
        mat = {"monument": A.MONUMENT, "spawn": A.SPAWN}.get(name, A.MARK)
        box = V.a[i - 1:i + 2, FLOOR + 1:top + 1, k - 1:k + 2]
        box[box == A.AIR] = mat                                  # a marker never replaces the road or ground


def clear_marks(V):
    V.a[np.isin(V.a, (A.MARK, A.MONUMENT, A.SPAWN))] = A.AIR


def lay_fabric(V, J, F, plan, road_m):
    """design 6's fabric and skirt, at the height decided in step 3 instead of one read off the land."""
    saved = D6.world
    fr = D6.fabric_frames(dict(F, gu=0.0, gv=0.0), F["base"])
    hb = V.top().copy()
    J.step(f"loft the {F['name']} plateau, frames of {'/'.join(str(len(f)) for f in fr)} clicks",
           lambda: A.loft(V, fr, A.TERRAIN, down=True, per_block=4), intent="plateau")
    changed = V.top() != hb
    m = ndi.binary_fill_holes(ndi.binary_closing(changed, iterations=1))

    def gaps():
        h = V.top()
        _d, idx = ndi.distance_transform_edt(~changed, return_indices=True)
        n = 0
        for i, k in zip(*np.nonzero(m & ~changed)):
            y = h[idx[0][i, k], idx[1][i, k]]
            V.a[i, :y + 1, k] = np.where(V.a[i, :y + 1, k] == A.AIR, A.TERRAIN, V.a[i, :y + 1, k])
            n += 1
        return n
    J.step(f"the {F['name']} plateau's missed columns", gaps, intent="plateau")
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
    skirt = [cs, np.array(mid, float), np.array(outer, float)]
    J.step(f"loft the {F['name']} plateau's skirt from its corners",
           lambda: A.loft(V, skirt, A.TERRAIN, down=True, closed=True, skip_cols=road_m | m), intent="plateau")
    sk = (V.top() != hb) & ~m
    D6.world = saved
    return m, sk


def lay_roads(V, J):
    road = dict(knots=np.array(ROAD), width=ROAD_WIDTH, c=B.curve(np.array(ROAD)), name="road")
    B4.lay_road(V, J, "the main road", road)
    return road


def lay_village_path(V, J):
    path = dict(knots=np.array(VILLAGE_PATH), width=3, c=B.curve(np.array(VILLAGE_PATH)), name="village path")
    B4.lay_road(V, J, "the village path", path)


def land(V, J, road, keep_out, rng, shots=None, only=None):
    """Step 7: each section, both sides, lofted as decided; one shot per section."""
    for k in range(len(CUTS) - 1):
        for side in ("east", "west"):
            S = D4.Side(road, side)
            ss = [S.E["s"][0]] + [S.s_at_z(z) for z in CUTS[1:-1]] + [S.E["s"][-1]]
            bl = [D4.boundary(S, s, spec) for s, spec in zip(ss, BOUNDS[side])]
            for p in bl[0][1:]:
                p[2] = Z0
            for p in bl[-1][1:]:
                p[2] = Z1
            how, why, spec = SECTIONS[(side, k)]
            if how == "across":
                fr = D4.across_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], rng)
            else:
                fr = D4.along_section(S, ss[k], ss[k + 1], bl[k], bl[k + 1], spec, rng)
            D5.loft_masked(V, J, f"the {side} side, z {CUTS[k]}..{CUTS[k + 1]}: {why} ({how})", fr, keep_out)
        if shots is not None:
            shots.shot(f"7.{k + 1} land z {CUTS[k]}-{CUTS[k + 1]}")


def build():
    rng = np.random.default_rng(7)
    # the land as it would be without the plateaus: the heights the skirts run out to
    Vp = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=90)
    Jp = A.BlockJournal(Vp)
    Vp.fill_floor(FLOOR, A.TERRAIN)
    rp = lay_roads(Vp, Jp)
    lay_village_path(Vp, Jp)
    land(Vp, Jp, rp, RD.road_cols(Vp), np.random.default_rng(7))
    plan = Vp.top()

    V = A.Volume(x0=X0, z0=Z0, nx=X1 - X0 + 1, nz=Z1 - Z0 + 1, ny=90)
    J = A.BlockJournal(V)
    S = Steps(V, J)
    J.step("the rectangle", lambda: V.fill_floor(FLOOR, A.TERRAIN), intent="base")
    S.shot("1 rectangle")
    mark_places(V)
    S.shot("2 places")
    clear_marks(V); mark_places(V, height=True)
    S.shot("3 heights")
    clear_marks(V)
    road = lay_roads(V, J)
    mark_places(V, height=True)
    S.shot("4 main road")
    clear_marks(V)
    lay_village_path(V, J)
    mark_places(V, height=True)
    S.shot("5 village path")
    clear_marks(V)
    road_m = RD.road_cols(V)
    masks, skirts = {}, np.zeros((V.nx, V.nz), bool)
    for F in FABRICS:
        m, sk = lay_fabric(V, J, F, plan, road_m)
        masks[F["name"]] = m
        skirts |= sk
    S.shot("6 plateaus")
    keep_out = RD.road_cols(V) | skirts
    for m in masks.values():
        keep_out |= m
    land(V, J, road, keep_out, rng, shots=S)
    def unlofted():
        """Columns no loft reached (still at the floor), raised to their lofted neighbours' height."""
        h = V.top()
        low = (h <= FLOOR) & ~RD.road_cols(V)
        _d, idx = ndi.distance_transform_edt(low, return_indices=True)
        for i, k in zip(*np.nonzero(low)):
            V.a[i, :h[idx[0][i, k], idx[1][i, k]] + 1, k] = A.TERRAIN
        return int(low.sum())
    J.step("columns no loft reached, at their neighbours' height", unlofted, intent="terrain")
    h = V.top()
    for name, mat in (("monument", A.MONUMENT), ("spawn", A.SPAWN)):
        x, z, _ = PLACES[name]
        i, k = x - V.x0, z - V.z0
        y = int(h[i, k])
        if name == "monument":                                   # raised on a pedestal, two high
            V.a[i - 1:i + 2, y + 1, k - 1:k + 2] = A.STONE
            V.a[i, y + 2:y + 4, k] = A.MONUMENT
        else:
            V.a[i - 2:i + 3, y, k - 2:k + 3] = A.SPAWN
    S.shot("8 markers")
    return S, road, masks


def readings(S, road, masks):
    V, J = S.V, S.J
    lines = []
    faults = [r for r in J.rows if getattr(r, "faults", None)]
    h = V.top()
    for side in ("east", "west"):
        r = D4.road_side(V, road, side)
        lines.append(f"{side} of the road: wall 4+ within 3 on {r['wall']:.0f}% (longest {r['longest']}), flat "
                     f"{r['flat']:.0f}%, drops {r['drop']:.0f}%")
    for F in FABRICS:
        lines.append(D6.plateau_read(V, dict(F), masks[F["name"]]))
    keep = ~RD.road_cols(V)
    keep[:3, :] = keep[-3:, :] = False; keep[:, :3] = keep[:, -3:] = False
    cr, _ = RD.creases(h, keep)
    lines.append(f"straight creases of 15+: {sum(l[4] for l in cr) / keep.sum() * 1000:.1f} per 1000 columns; "
                 f"flat land {D5.flat_share(h, keep):.0f}%; heights {int(h.min())}..{int(h.max())}")
    hollow = 0
    for i in range(V.nx):
        for k in range(V.nz):
            col = V.a[i, :, k] != A.AIR
            t = h[i, k]
            hollow += int((~col[:t]).sum())
    lines.append(f"air under the surface (overhangs, holes): {hollow} blocks")
    return lines


def renders(S):
    import night_blocks as NB
    os.makedirs(OUTDIR, exist_ok=True)
    for name, a in S.shots:
        NB.studio_iso(a, os.path.join(OUTDIR, f"{name.split()[0]}.png"), x0=X0, z0=Z0, corner="se", scale=3,
                      title=f"design 7, step {name}")


def to_world(S, out):
    """One copy per step, side by side along x, 16 blocks apart; a sign naming each step at its south-west corner."""
    from pgmvox import World
    sys.path.insert(0, HERE)
    from world import write
    nx, ny, nz = S.V.nx, S.V.ny, S.V.nz
    stride = nx + 16
    w = World(X0, Z0 - 2, stride * len(S.shots), nz + 4, sy=ny)
    for j, (name, a) in enumerate(S.shots):
        ids = np.zeros(a.shape, np.uint16)
        dat = np.zeros(a.shape, np.uint8)
        for code, (bid, d) in BLOCKS.items():
            ids[a == code] = bid
            dat[a == code] = d
        ids[:, 0, :] = 7                                       # bedrock at y 0 under every column
        dat[:, 0, :] = 0
        x0 = j * stride
        w.ids[x0:x0 + nx, :, 2:2 + nz] = ids
        w.dat[x0:x0 + nx, :, 2:2 + nz] = dat
        w.sign(X0 + x0 + 2, 1, Z0 - 1, ["design 7", name[:15], "", ""], rot=8)
    tmp = tempfile.mkdtemp(prefix="design7-")
    w.save(tmp, "DTM design 7, stepwise", (X0 + 3, FLOOR + 1, Z0 + 3))     # on the first board
    print(write(tmp, out))


def main():
    S, road, masks = build()
    for line in readings(S, road, masks):
        print(line)
    print("steps:", ", ".join(n for n, _ in S.shots))
    renders(S)
    if len(sys.argv) > 1:
        to_world(S, sys.argv[1])


if __name__ == "__main__":
    main()
