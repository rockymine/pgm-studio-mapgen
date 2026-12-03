"""After step 9: the finished half as a pgmvox World of both halves, its boxes detailed by pgmvox's builders, and
the objectives its places stand for, as `play.objectives` objects, read by `read.layout`. This module only
orchestrates.

    w = world(built)                     # both halves, blocks in their stage colours, the boxes detailed
    O = emit(built.board, w)             # spawn, monument, wools: this half's team red, the turned half blue
    O.stamp(w); readings(built, w, O)    # GO1-GO4, WL7, WL13, WL19, the monument's room

A board names its objectives in `places` (`monument`, `spawn`, and `wool slot`: where this half's team places the
wool it captures) and a box with `"wool": {"color": "lime", "image": "magenta"}` keeps the wool on its floor. The
crossing the WL rules measure to is the `middle` place.
"""
from __future__ import annotations

import numpy as np

from pgmvox.core.blocks import B
from pgmvox.core.world import World
from pgmvox.ground import arceon as A
from pgmvox.play.objectives import Box, Destroyable, Objectives, Spawn, Teams, Wool
from pgmvox.plan.raster import Symmetry
from pgmvox.volume.held import HeldBox, detail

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
    slot = pl.get("wool slot")
    for b in bd["boxes"]:
        if "wool" not in b:
            continue
        F = HeldBox(b)
        fx, fz = (F.x0 + F.x1) // 2, (F.z0 + F.z1) // 2
        found = (fx, F.floor + 1, fz)
        room = Box(F.x0 + 1, F.floor + 1, F.z0 + 1, F.x1 - 1, F.roof - 1, F.z1 - 1)
        if slot is None:
            raise ValueError("a wool room needs a `wool slot` place: where this half's team places the wool it takes")
        sx, sz = slot[0], slot[1]
        red_slot = (sx, _ground(w, sx, sz) + 1, sz)
        blue_slot = (-1 - sx, red_slot[1], -1 - sz)
        O.add(Wool("blue-team", b["wool"]["color"], blue_slot, found, room), color=b["wool"].get("image", "magenta"))
    return O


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
    return lines
