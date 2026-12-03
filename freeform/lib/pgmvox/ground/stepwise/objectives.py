"""After step 9: the finished half as a pgmvox World of both halves, its boxes detailed by pgmvox's builders, and
the objectives its places stand for, as `play.objectives` objects, read by `read.layout`. This module only
orchestrates.

    w = world(built)                     # both halves, blocks in their stage colours, the boxes detailed
    O = emit(built.board, w)             # spawn, monument, wools: this half's team red, the turned half blue
    O.stamp(w); readings(built, w, O)    # GO1-GO4, WL7, WL13, WL19, the monument's room

A board names its objectives in `places` (`monument`, `spawn`, and `wool slot`: where this half's team places the
wool it captures) and a box with `"wool": {"color": "lime", "image": "magenta"}` keeps the wool on its floor. A
wool's `slot` names the place it is captured at (`"wool slot 2"`, or `[x, z]`), `wool slot` when left out, so two
wools get two slots; its `at` ([x, z]) puts it somewhere on the floor other than the middle. A space
(`volume.held.HeldSpace`) may keep a wool the same way. The crossing the WL rules measure to is the `middle` place.
"""
from __future__ import annotations

import numpy as np

from pgmvox.core.blocks import B
from pgmvox.core.world import World
from pgmvox.ground import arceon as A
from pgmvox.play.objectives import Box, Destroyable, Objectives, Spawn, Teams, Wool
from pgmvox.plan.raster import Symmetry
from pgmvox.volume.held import HeldBox, HeldSpace, detail, open_in

from .board import blocks_of

TEAMS = (("red-team", "Red", "red"), ("blue-team", "Blue", "blue"))


def half_world(built):
    """The finished half as a World in its stage colours, water as water, no bedrock under the void, the boxes
    detailed (`volume.held.detail`)."""
    bd = built.board
    _n, a, _m, stage = built.shots[-1]
    ids, dat = blocks_of(a, stage, water=True)
    ids[:, 0, :][a[:, 0, :] == A.AIR] = 0
    w = World(bd["box"]["x"][0], bd["box"]["z"][0], a.shape[0], a.shape[2], sy=a.shape[1])
    w.ids[:], w.dat[:] = ids, dat
    for b in bd["boxes"]:
        detail(w, HeldBox(b))
    for s in bd.get("spaces", []):                           # a box detailed over a stair's top is opened again
        open_in(w, HeldSpace(s))
    return w


def world(built):
    """Both halves: this one, and its image under the half turn (`core.orient.turn_world`), data turned with it.
    A board without a middle is its half alone."""
    h = half_world(built)
    if not built.board["middle"]:
        return h
    from pgmvox.core.orient import turn_world
    w = World(h.x0, h.z0 - h.sz, h.sx, 2 * h.sz, sy=h.sy)
    w.ids[:, :, h.sz:], w.dat[:, :, h.sz:] = h.ids, h.dat
    turn_world(w, "half", lambda x, z: z >= h.z0)
    return w


def _ground(w, x, z, below=None):
    col = w.ids[x - w.x0, :below, z - w.z0]
    solid = np.nonzero((col != B.AIR) & (col != B.WATER) & (col != B.OBSIDIAN))[0]
    return int(solid.max()) if len(solid) else 0


def emit(bd, w):
    """The objectives of this half's places for team red, each with its image for blue."""
    O = Objectives(Teams(*TEAMS), Symmetry("half") if bd["middle"] else None)
    pl = bd["places"]
    if "spawn" in pl:
        x, z, _y = pl["spawn"]
        y = _ground(w, x, z) + 1
        O.add(Spawn("red-team", (x, y, z), yaw=180, area=Box(x - 2, y, z - 2, x + 2, y + 3, z + 2)))
    if "monument" in pl:
        x, z, _y = pl["monument"]
        ys = np.nonzero(w.ids[x - w.x0, :, z - w.z0] == B.OBSIDIAN)[0]
        if len(ys):
            O.add(Destroyable("red-monument", "Red Monument", "red-team", Box(x, int(ys.min()), z, x, int(ys.max()), z)))
    for spec, (x0, x1, z0, z1, fl, roof), roof_at in _wool_rooms(bd):
        wl = spec["wool"]
        fx, fz = wl.get("at", ((x0 + x1) // 2, (z0 + z1) // 2))
        found = (fx, _ground(w, fx, fz, roof_at(fx, fz)) + 1, fz)
        room = Box(x0 + 1, fl + 1, z0 + 1, x1 - 1, roof - 1, z1 - 1)
        slot = wl.get("slot", "wool slot")
        if isinstance(slot, str):
            if slot not in pl:
                raise ValueError(f"wool {wl['color']}: no place {slot!r}, where this half's team places the wool it "
                                 f"takes")
            slot = pl[slot]
        sx, sz = slot[0], slot[1]
        red_slot = (sx, _ground(w, sx, sz) + 1, sz)
        blue_slot = (-1 - sx, red_slot[1], -1 - sz)
        O.add(Wool("blue-team", wl["color"], blue_slot, found, room), color=wl.get("image", "magenta"))
    return O


def _wool_rooms(bd):
    """Every box and space that keeps a wool, as (its plan, (x0, x1, z0, z1, floor, roof), roof_at): its walls'
    extent, its lowest floor block and its highest roof block, and the roof block over a column."""
    out = []
    for b in bd["boxes"]:
        if "wool" in b:
            F = HeldBox(b)
            out.append((b, (F.x0, F.x1, F.z0, F.z1, F.floor, F.roof), lambda x, z, F=F: F.roof))
    for s in bd.get("spaces", []):
        if "wool" in s:
            S = HeldSpace(s)
            xs, zs = [c[0] for c in S.cols()], [c[1] for c in S.cols()]
            fl = min(S.floor_at(*c) for c in S.cols())
            out.append((s, (min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1, fl,
                            max(S.roof_at(*c) or S.top for c in S.cols())),
                        lambda x, z, S=S: S.roof_at(*S.nearest(x, z)) or S.top + 1))
    return out


def readings(built, w, O):
    """The objectives' readings on the finished world: their own checks (`Objectives.check`), the monument's float
    and room, and the layout rules GO1-GO4 or WL7, WL13, WL19 by walking."""
    from pgmvox.read.layout import Reader, monument_room
    lines = [f"objectives: {', '.join(type(o).__name__ + ' ' + str(getattr(o, 'team', '')) for o in O.items)}"]
    probs = O.check(w)
    lines.append("objectives' own checks: " + ("none wrong" if not probs else "; ".join(probs)))
    for m in O.of(Destroyable):
        lines.append(monument_room(w, m))
    mid = built.board["places"].get("middle")
    crossing = None
    if mid:                                                  # the middle place and its turned copy
        crossing = [(x, _ground(w, x, z) + 1, z) for x, z in ((mid[0], mid[1]), (-1 - mid[0], -1 - mid[1]))
                    if w.inside(x, 1, z)]
    r = Reader(w, O, crossing)
    if O.of(Destroyable):
        lines += r.dtm()
    if O.of(Wool):
        lines += r.ctw()
    if built.board.get("spaces"):
        lines += space_readings(built, w, O, r, crossing)
    return lines


def space_readings(built, w, O, r, crossing):
    """The walk through the spaces: moves to each space's floor (a stair's top and foot) from this half's spawn,
    the crossing and the wool this half keeps; then the CTW readings again with every space shut, so a route the
    underground gives shows as the moves it saves."""
    from pgmvox.read.layout import Reader
    SS = [HeldSpace(s) for s in built.board["spaces"]]
    red = [o for o in O.items if getattr(o, "team", None) == "red-team" and isinstance(o, Spawn)]
    kept = [o for o in O.of(Wool) if o.keeper_of(O.teams) == "red-team"]
    starts = [("this half's spawn", red[0])] if red else []
    starts += [("the crossing", "crossing")] if crossing else []
    starts += [(f"the {o.color} wool", o) for o in kept]
    lines = ["the walk through the spaces (moves; this half's spaces):"]
    for S in SS:
        if S.kind == "stair":
            (fx, fz), (tx, tz) = _landing(S, S.bottom, 0), _landing(S, S.top, -1)
            ends = [("foot", (fx, S.bottom + 1, fz)), ("top", (tx, S.top + 1, tz))]
        else:
            c = S.nearest(*S._c)
            ends = [("floor", (c[0], S.floor_at(*c) + 1, c[1]))]
        for nm, p in ends:
            got = [f"from {what} {r.to(o, p)}" for what, o in starts]
            lines.append(f"  {S.name} {nm} at {p}: " + ", ".join(got))
    shut = World(w.x0, w.z0, w.sx, w.sz, sy=w.sy)
    shut.ids[:], shut.dat[:] = w.ids, w.dat
    for S in SS:
        for x, y, z in S.cells():
            for cx, cz in ((x, z), (-1 - x, -1 - z)) if built.board["middle"] else ((x, z),):
                if shut.inside(cx, y, cz):
                    shut.set(cx, y, cz, B.STONE)
    lines.append("with every space shut:")
    lines += ["  " + ln for ln in Reader(shut, O, crossing).ctw()]
    return lines


def _landing(S, y, j):
    """A stair's column whose first (j 0) or last (j -1) step is at y, nearest the well's middle: its foot or its
    top landing."""
    cs = [c for c, ys in S._steps.items() if ys[j] == y]
    return min(cs, key=lambda c: (c[0] + 0.5 - S._c[0]) ** 2 + (c[1] + 0.5 - S._c[1]) ** 2)
