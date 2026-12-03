"""The space step: large underground spaces (`pgmvox.volume.held.HeldSpace`) held through the terrain as the boxes
are, carved after everything else, and read back. The space, its cells, its openings and its readings are pgmvox's;
this module only puts them into the steps.

    2   each gate's apron laid at the space's floor; it joins the flat areas' mask, so a frame aimed at it ends there
    5b  after the passes, each space's footprint (inside and standing wall) filled solid up to its roof; the columns
        nothing had laid stay open to the mesh
    6   the cover over every roof held by mesh points (`cover_over`), as a cave's course and a buried box's roof are
    7e  after the boxes are opened, every registered cell carved (`volume.under.carve`), and the floor, the roof, the
        wall, a stair's steps and core held solid

`spaces` is a list of plans as `HeldSpace` reads them. Why a key of its own and not more kinds of box: a box is a
rectangle in quarter turns that stands on the ground and is detailed by a builder, and its faces say how the ground
meets it. A space is any outline under the ground, its floor may climb, and what meets it is said by its openings,
so none of a box's rules (the footprint laid in step 2, the rim, the hollowing) is the one it needs.
"""
from __future__ import annotations

import numpy as np

from pgmvox.core.blocks import B
from pgmvox.ground import arceon as A
from pgmvox.volume import under
from pgmvox.volume.held import (HeldSpace, closure, cover_over, gate_ground, mesh_height, space_cover,
                                space_fill)

from .board import STAGE_ID
from .road import road_cols


def spaces(bd):
    return [HeldSpace(s) for s in bd["spaces"]]


def _mask(V, cols):
    m = np.zeros((V.nx, V.nz), bool)
    for x, z in cols:
        i, k = x - V.x0, z - V.z0
        if 0 <= i < V.nx and 0 <= k < V.nz:
            m[i, k] = True
    return m


def designed(cv, m):
    """Mark columns as designed faces on a canvas that keeps such a mask (`Canvas.designed`), so the checks count
    their steps apart; a canvas without one is left as it is."""
    if getattr(cv, "designed", None) is not None:
        cv.designed |= m


def lay(cv, bd, flat_m):
    """Step 2: every gate's apron laid at its floor and added to `flat_m`. Returns the spaces' outlines for the
    step's map, as its `lines` mark takes them."""
    V = cv.V
    road = road_cols(V)
    marks = []
    for S in spaces(bd):
        for (x, z), f in S.aprons():
            i, k = x - V.x0, z - V.z0
            if 0 <= i < V.nx and 0 <= k < V.nz and not road[i, k]:
                V.a[i, :f + 1, k] = np.where(V.a[i, :f + 1, k] == A.AIR, A.TERRAIN, V.a[i, :f + 1, k])
                V.a[i, f + 1:, k] = A.AIR
                flat_m[i, k] = True
        cv.mark(f"space {S.name}, its gates' aprons")
        marks.append((S.poly + [S.poly[0]], (230, 40, 200)))
        designed(cv, _mask(V, S.shell_cols()))
    return marks


def rise(cv, bd):
    """Step 5b: every footprint filled solid up to its roof, under the floor in the floor's stage and over it in
    the space's. Returns the columns that were open before (nothing laid on them), for the mesh to build over."""
    V = cv.V
    floor = bd["box"]["floor"]
    fresh = np.zeros((V.nx, V.nz), bool)
    top0 = V.top()
    for S in spaces(bd):
        for x, z in sorted(S.footprint()):
            i, k = x - V.x0, z - V.z0
            if not (0 <= i < V.nx and 0 <= k < V.nz):
                continue
            c = S.nearest(x, z) if (x, z) not in S.colset else (x, z)
            f, r = S.floor_at(*c), S.roof_at(*c)
            r = S.top if r is None else r
            col, st = V.a[i, :, k], cv.stage[i, :, k]
            if top0[i, k] <= floor:
                fresh[i, k] = True
            new = col[:r + 1] == A.AIR
            col[:r + 1][new] = A.TERRAIN
            st[:r + 1][new & (np.arange(r + 1) < f)] = STAGE_ID["floor"]
            st[:r + 1][new & (np.arange(r + 1) >= f)] = STAGE_ID["space"]
    return fresh


def cover(V, laid, P, bd):
    """Step 6: mesh points holding the cover over every roof, and the laid columns short of it."""
    needs = [n for S in spaces(bd) for n in S.roof_needs()]
    return cover_over(V.top(), laid, mesh_height(P), needs, V.x0, V.z0)


class _Blocks:
    """A stepwise volume seen as the World `volume.under` carves: air is air, water is water, all else solid."""

    def __init__(self, V):
        self.V = V

    def inside(self, x, y, z):
        return self.V.inside(x, y, z)

    def id(self, x, y, z):
        a = self.V.get(x, y, z)
        return B.AIR if a == A.AIR else B.WATER if a == A.WATER else B.STONE

    def set(self, x, y, z, bid, d=0):
        self.V.set(x, y, z, A.AIR if bid == B.AIR else A.TERRAIN)


def carve(V, stage, bd):
    """Step 7e: every space's registered cells carved by `volume.under.carve` (no ground guard: the space says
    where it is), then its held cells made solid in the space's stage, a stair's steps in the stair's. A cell one
    space holds and another carves (a door through a shared wall) stays carved. Returns (blocks carved, blocks
    held)."""
    SS = spaces(bd)
    air = set()
    for S in SS:
        air |= set(S.cells())
    n = under.carve(_Blocks(V), sorted(air), cover=0)
    for x, y, z in air:
        if V.inside(x, y, z):
            stage[x - V.x0, y, z - V.z0] = 0
    held = 0
    for S in SS:
        for (x, y, z), part in S.held().items():
            if (x, y, z) in air or not V.inside(x, y, z):
                continue
            i, k = x - V.x0, z - V.z0
            if V.a[i, y, k] == A.AIR:
                V.a[i, y, k] = A.TERRAIN
                held += 1
            stage[i, y, k] = STAGE_ID["stair" if part in ("step", "core") else "space"]
    return n, held


# ---- the readings ----------------------------------------------------------------------------------------------
def check(built):
    """The spaces read back on the finished half, as Fire and Ice's build reads its own: each space's size and
    whether its cells came out air and its held cells solid; the cover over every roof column; each gate's cut and
    apron; and the closure reading, every place the sky reaches the underground named or a LEAK."""
    bd = built.board
    V = built.final()
    solid = (V.a != A.AIR) & (V.a != A.WATER)
    top = V.top()
    lines = []
    SS = spaces(bd)
    carved = set().union(*[set(S.cells()) for S in SS])
    for S in SS:
        cols = S.cols()
        xs, zs = [c[0] for c in cols], [c[1] for c in cols]
        fl = sorted({S.floor_at(*c) for c in cols})
        shut, open_ = space_fill(solid, V.x0, V.z0, S, carved)
        if S.kind == "stair":
            size = (f"stair {S.width} wide round a core of {len(S._core)} columns, well x {min(xs)}..{max(xs)}, "
                    f"z {min(zs)}..{max(zs)}, floor {S.bottom} to {S.top} ({S.top - S.bottom} up)"
                    + (f", opening into {S.into}" if S.into else ""))
        else:
            size = (f"{S.kind}, {len(cols)} columns in x {min(xs)}..{max(xs)} ({max(xs) - min(xs) + 1}), "
                    f"z {min(zs)}..{max(zs)} ({max(zs) - min(zs) + 1}), floor "
                    + (f"{fl[0]}" if len(fl) == 1 else f"{fl[0]}..{fl[-1]}") + f", clear height {S.height}")
        lines.append(f"space {S.name}: {size}; {len(S.cells())} cells registered, {len(shut)} of them solid at the "
                     f"end; {len(S.held())} held solid, {len(open_)} of them open at the end")
        cov = space_cover(top, V.x0, V.z0, S)
        if cov:
            c = [v for _c, v in cov]
            low = [(p, v) for p, v in cov if v < S.cover]
            lines.append(f"  cover over the roof: least {min(c)}, median {int(np.median(c))}, wanted {S.cover}; short at "
                         f"{len(low)} of {len(c)} columns" + (f", e.g. {low[:4]}" if low else ""))
        for op in S.openings:
            if op["kind"] == "gate":
                shut_g, off = gate_ground(solid, V.x0, V.z0, S, op)
                bad = sorted({o for o in off if o})
                lines.append(f"  gate on side {op['side']}, {len(S.opening_cols(op))} wide, "
                             f"{op.get('height', S.height)} high: "
                             + ("open" if not shut_g else f"{len(shut_g)} blocks shut it, e.g. {shut_g[:4]}") + "; "
                             + ("apron at the floor" if not bad else f"apron off the floor by {bad} at "
                                f"{sum(1 for o in off if o)} of {len(off)} columns"))
    cl, _leaks = closure(solid, V.x0, V.z0, SS, seam_z0=bool(bd["middle"]))
    lines += cl
    return lines


# ---- the underground as routes ---------------------------------------------------------------------------------
def underground_routes(bd, step=2.0):
    """The board's underground routes as plain records, for a route graph to take in beside the surface paths:
    [{"name", "kind" (hall | lane | stair | cave), "line": [(x, y, z), ...] at a player's feet, "links": [names]}],
    a cave's also with its `mouths` and its `length`.

    A space's walk line runs from its gates through its middle (a lane: along the line its floor climbs by) to its
    doors, each at the floor over the column it crosses; a stair's from its entry at the foot to its head, linked to
    the box it opens into; a cave passage's is its winding course (`caves.course`, the same seeded course the carve
    cut). Only reads the board; nothing is built."""
    out = []
    for S in spaces(bd):
        def at(x, z, S=S):
            c = S.nearest(int(round(x - 0.5)), int(round(z - 0.5)))
            return (round(float(x), 1), S.floor_at(*c) + 1, round(float(z), 1))
        links = [op["to"] for op in S.openings if op.get("to")] + ([S.into] if S.into else [])
        if S.kind == "stair":
            xs, zs = [c[0] for c in S.cols()], [c[1] for c in S.cols()]
            ex, ez = S.s.get("entry", (0, -1))
            cx, cz = (min(xs) + max(xs) + 1) / 2, (min(zs) + max(zs) + 1) / 2
            foot = (cx + ex * (max(xs) - min(xs) + 1) / 2, S.bottom + 1, cz + ez * (max(zs) - min(zs) + 1) / 2)
            out.append(dict(name=S.name, kind="stair", line=[foot, (cx, S.top + 1, cz)], links=links))
            continue
        ends = {}
        for op in S.openings:
            if op["kind"] in ("gate", "door"):
                cs = S.opening_cols(op)
                if cs:
                    ends.setdefault(op["kind"], []).append((float(np.mean([c[0] + 0.5 for c in cs])),
                                                           float(np.mean([c[1] + 0.5 for c in cs]))))
        fl = S.s["floor"]
        middle = [(p[0], p[1]) for p in fl["along"]] if isinstance(fl, dict) else [S._c]
        pts = list(ends.get("gate", [])) + middle
        def d(a, b):
            return float(np.hypot(a[0] - b[0], a[1] - b[1]))

        def detour(j, door):                                 # what putting the door before point j adds to the line
            if j == len(pts):
                return d(pts[-1], door)
            return d(pts[j - 1], door) + d(door, pts[j]) - d(pts[j - 1], pts[j])
        for door in ends.get("door", []):                    # each door where it lengthens the line least
            pts.insert(min(range(1, len(pts) + 1), key=lambda j: detour(j, door)), door)
        out.append(dict(name=S.name, kind=S.kind if S.kind in ("hall", "lane") else "hall",
                        line=[at(x, z) for x, z in pts], links=links))
    for r in out:                                            # a door is a link both ways
        r["links"] += [o["name"] for o in out if r["name"] in o["links"] and o["name"] not in r["links"]]
    if bd.get("caves") and bd["caves"].get("passages"):
        from .board import SEEDS
        from .caves import course, courses
        cs = courses(bd["caves"], (bd.get("seeds") or {}).get("courses", SEEDS["courses"]))
        for name in cs:
            C, total = course(cs, name, step)
            out.append(dict(name=name, kind="cave", line=[(round(float(r[0]), 1), round(float(r[1]) + 1, 1),
                                                          round(float(r[2]), 1)) for r in C], links=[],
                            mouths=tuple(cs[name].get("mouths", ())), length=float(total)))
    return out
