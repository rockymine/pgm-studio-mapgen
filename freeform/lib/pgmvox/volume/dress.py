"""Held volumes dressed: a space's inside lined as a built place, a box built as a small building, and every block
either lays claimed by its owner so a later step leaves it alone.

    prov = ColumnClaims(w)                                # who holds each column, by pass and owner (below)
    style = space_style("hall")                           # a style from pgmvox/data/interiors.json
    n = space(w, sp, style, prov=prov)                    # a HeldSpace's walls, floor, ceiling, light and openings
    n = building(w, box, building_style("keep"), prov=prov, dye=5)   # a HeldBox as a keep or a gatehouse

**A space is dressed on the blocks it registered and nowhere else.** `HeldSpace.cells()` is its air and `held()`
its floor, roof, wall, steps and core; the dressing writes only into those, so it cannot spill onto the ground
round a gate or the land over the roof. What it lays, from the style's keys:

    bands     the wall faces in courses: each `{"t", "block"}` a course `t` up from the floor (negative: down from
              the ceiling), the rest of the face `wall`; a plinth is `t` 0, a cornice `t` -1
    ceiling   the roof's underside; `lights` set into it every `every` blocks, a block in from the wall
    floor     a field over the floor: `plates` (lines every `every` round fills) or `tiles` (a checker), a
              `border` along the walls; the floor beside a hole and the edge on a void side are `kerb`, flush
    pillars   a pilaster a block proud of the wall every `every` blocks along a straight run, kept 2 off every
              opening and every corner, a `base` and `cap`, a `lamp` set into it at course `t`
    frame     every gate and door: its jambs (the wall beside the cut) and its lintel (the course over it)
    rail      a block on the kerb along a void side; null by default, since a rail changes how the edge plays
    stair     a stair tower: the well's faces banded every `band_every` blocks up, the core in `core` with a
              `lamp` every `lamp_every` blocks up on each of its faces

The gate, the doors, the void side and the hole stay open: nothing is laid in an opening's cut, a pillar keeps 2
off it, and the kerb is flush with the floor.

**A box is built inside its own footprint, from its floor to a few blocks over its roof.** `building` lays the
floor, the walls in courses (a plinth, quoins at the corners, pilasters, a string course, windows), the roof
(`parapet`: a parapet with merlons and corner turrets; `stepped`: a stone roof stepping in a block a course), a
framed door and a light. Nothing it lays leaves the footprint, so a plinth or a parapet never lands on a path or
the ground beside it. The doors are cut last, as `held.detail` cuts them.

**Claims are per column, a pass and an owner, after the studio's `WorldProvenance`.** The passes are its
`ProvenancePass` (Ground, Structure, Made, Prop); each claim is composited in placement order and the last one
wins. A building claims its footprint as Structure under its own name from its floor up; a space claims as
Structure the columns its gates and doors cut, and writes the rest of its volume underground without a column
claim, since the ground over a hall's roof is open ground a path may cross. Every write here first asks
`prov.free(x, y, z, owner)`: a column another owner holds, at or over that owner's base height, is left alone.
`ColumnClaims.mask(STRUCTURE)` is the hook a path or paint step reads to keep off buildings.
"""
from __future__ import annotations

import json
import os

import numpy as np

from pgmvox.core.blocks import B

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "interiors.json")

GROUND, STRUCTURE, MADE, PROP = 0, 1, 2, 3          # the studio's ProvenancePass, in its order
PASSES = ("Ground", "Structure", "Made", "Prop")
H4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---- claims --------------------------------------------------------------------------------------------------
class ColumnClaims:
    """Who holds each column of a World: a pass, an owner and the base height the claim holds from. Unclaimed
    columns hold pass -1 and owner None. The shape is the studio's `WorldProvenance` (a per-column claim, the last
    claim wins); a shared pgmvox provenance with the same three fields replaces this class without a change to
    the callers."""

    def __init__(self, w):
        self.x0, self.z0, self.sx, self.sz = w.x0, w.z0, w.sx, w.sz
        self.pass_ = np.full((w.sx, w.sz), -1, np.int8)
        self.owner = np.zeros((w.sx, w.sz), np.int32)    # an index into owners; 0 is nobody
        self.base = np.zeros((w.sx, w.sz), np.int32)
        self.owners = [None]

    def _id(self, owner):
        if owner not in self.owners:
            self.owners.append(owner)
        return self.owners.index(owner)

    def claim(self, cols, pass_, owner, base=0):
        """Columns claimed for `owner` in `pass_` from height `base` up; later claims win. Returns how many."""
        o, n = self._id(owner), 0
        for x, z in cols:
            i, k = x - self.x0, z - self.z0
            if 0 <= i < self.sx and 0 <= k < self.sz:
                self.pass_[i, k], self.owner[i, k], self.base[i, k] = pass_, o, base
                n += 1
        return n

    def holder(self, x, z):
        """(pass, owner, base) of a column, or None unclaimed."""
        i, k = x - self.x0, z - self.z0
        if not (0 <= i < self.sx and 0 <= k < self.sz) or self.pass_[i, k] < 0:
            return None
        return int(self.pass_[i, k]), self.owners[self.owner[i, k]], int(self.base[i, k])

    def free(self, x, y, z, owner):
        """May `owner` write cell (x, y, z): the column is unclaimed, its own, ground, or claimed only above y."""
        h = self.holder(x, z)
        return h is None or h[0] == GROUND or h[1] == owner or y < h[2]

    def mask(self, pass_=STRUCTURE, owner=None):
        """The columns held in a pass (by one owner, if given), as a (sx, sz) bool array in World order."""
        m = self.pass_ == pass_
        return m & (self.owner == self.owners.index(owner)) if owner is not None else m

    def lines(self):
        """Each owner's columns by pass, for a report."""
        out = []
        for j, o in enumerate(self.owners[1:], 1):
            m = self.owner == j
            if m.any():
                ps = sorted({PASSES[p] for p in np.unique(self.pass_[m])})
                out.append(f"  {o}: {int(m.sum())} columns ({', '.join(ps)})")
        return out


class _Pen:
    """A writer that lays only where it may: inside `allowed` (a cell test) and on columns `prov` leaves free."""

    def __init__(self, w, allowed, prov=None, owner=None):
        self.w, self.allowed, self.prov, self.owner = w, allowed, prov, owner
        self.n = self.refused = 0

    def set(self, x, y, z, block):
        if not self.w.inside(x, y, z) or not self.allowed(x, y, z):
            self.refused += 1
            return False
        if self.prov is not None and not self.prov.free(x, y, z, self.owner):
            self.refused += 1
            return False
        if self.w.get(x, y, z) != tuple(block):
            self.w.set(x, y, z, *block)
            self.n += 1
        return True


# ---- styles --------------------------------------------------------------------------------------------------
def _load():
    with open(DATA, encoding="utf8") as f:
        return json.load(f)


def _resolve(v):
    from pgmvox.surface.theme import block
    if isinstance(v, str) or (isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(a, int) for a in v)):
        return block(v)
    if isinstance(v, dict):
        return {k: (_resolve(x) if k not in ("says", "field", "kind", "t", "every", "size", "width", "turrets",
                                              "band_every", "lamp_every") else x) for k, x in v.items()}
    if isinstance(v, list):
        return [_resolve(x) for x in v]
    return v


def space_style(name="sober", over=None):
    """A space style by name, its keys over `sober`'s, blocks resolved; `over` (a dict) overrides keys again."""
    d = _load()["spaces"]
    s = dict(d["sober"], **d.get(name, {}), **(over or {}))
    return dict(_resolve(s), name=name)


def building_style(name="keep", over=None):
    d = _load()["buildings"]
    s = dict(d[name], **(over or {}))
    return dict(_resolve(s), name=name)


def _field(spec, x, z, edge):
    """A floor block from a floor spec at column (x, z), `edge` blocks from the wall (0 beside it)."""
    if edge == 0 and spec.get("border"):
        return spec["border"]
    if spec.get("field") == "tiles":
        s = int(spec.get("size", 2))
        return spec["a"] if ((x // s) + (z // s)) % 2 == 0 else spec["b"]
    e = int(spec.get("every", 5))
    return spec["line"] if x % e == 0 or z % e == 0 else spec["fill"]


# ---- a space -------------------------------------------------------------------------------------------------
def space(w, sp, style=None, prov=None, owner=None):
    """A HeldSpace's inside dressed in a World by `style` (`space_style`). Returns {what: blocks laid}."""
    style = style or space_style()
    owner = owner or sp.name
    cells = sp.cells()
    held = sp.held()
    mine = set(cells) | set(held)
    pen = _Pen(w, lambda x, y, z: (x, y, z) in mine, prov, owner)
    done = {}

    def count(k, n0):
        done[k] = done.get(k, 0) + pen.n - n0

    cuts = {c for c, p in cells.items() if p.split()[0] in ("gate", "door")}
    cut_cols = {(c[0], c[2]) for c in cuts}
    opening = set(cut_cols)
    for op in sp.openings:
        if op["kind"] in ("void", "hole"):
            opening |= sp.opening_cols(op)
    if prov is not None and cut_cols:
        prov.claim(sorted(cut_cols | _jambs(sp, cut_cols)), STRUCTURE, owner, base=min(c[1] for c in cuts))
    if sp.kind == "stair":
        _stair(sp, style, cells, held, pen, count)
    else:
        _walls(sp, style, cells, held, pen, count, opening)
        _floor(sp, style, pen, count)
    _frames(sp, style, cells, held, pen, count)
    if prov is not None:
        done["refused"] = pen.refused
    return done


def _faces(sp, cells, held):
    """The wall cells lining the space's air: ((x, y, z), (dx, dz) into the space, t over the floor, part)."""
    out = []
    for (x, y, z), part in cells.items():
        if part != "inside":
            continue
        f = sp.floor_at(x, z)
        for dx, dz in H4:
            c = (x + dx, y, z + dz)
            if held.get(c) in ("wall", "core"):
                out.append((c, (-dx, -dz), y - f - 1, held[c]))
    return out


def _walls(sp, style, cells, held, pen, count, opening):
    n0 = pen.n
    bands = {}
    for b in style.get("bands", []):
        t = b["t"] if b["t"] >= 0 else sp.height + b["t"]
        bands[t] = b["block"]
    for c, _n, t, _part in _faces(sp, cells, held):
        pen.set(*c, bands.get(t, style["wall"]))
    count("wall courses", n0)
    n0 = pen.n
    if style.get("ceiling"):
        for x, z in sp.cols():
            pen.set(x, sp.roof_at(x, z), z, style["ceiling"])
    lt = style.get("lights")
    if lt:
        e = int(lt["every"])
        inner = {c for c in sp.cols() if all((c[0] + a, c[1] + b) in sp.colset for a in (-1, 0, 1) for b in (-1, 0, 1))}
        for x, z in inner:
            if x % e == e // 2 and z % e == e // 2:
                pen.set(x, sp.roof_at(x, z), z, lt["block"])
    count("ceiling and lights", n0)
    pl = style.get("pillars")
    if pl:
        n0 = pen.n
        _pillars(sp, pl, cells, held, pen, opening)
        count("pillars", n0)


def _pillars(sp, pl, cells, held, pen, opening):
    """A pilaster a block proud of the wall at every `every` blocks along each straight run of the wall."""
    e = int(pl["every"])
    cols = sp.colset
    near = {(x + a, z + b) for x, z in opening for a in range(-2, 3) for b in range(-2, 3)}
    shell = {(c[0], c[2]) for c, p in held.items() if p == "wall"}
    for x, z in sorted(cols):
        for dx, dz in H4:
            if (x + dx, z + dz) not in shell or (x, z) in near:
                continue
            ax, az = dz, dx                                  # along the wall
            # a straight run: two blocks either way along the wall stay wall, the space in front of them
            if not all((x + ax * s + dx, z + az * s + dz) in shell and (x + ax * s, z + az * s) in cols
                       for s in (-2, -1, 1, 2)):
                continue
            if (x * ax + z * az) % e:
                continue
            if (x - dx, z - dz) not in cols:                 # a space only a block or two deep here
                continue
            f = sp.floor_at(x, z)
            r = sp.roof_at(x, z)
            lamp = pl.get("lamp")
            for y in range(f + 1, r):
                t = y - f - 1
                blk = pl["base"] if t == 0 else pl["cap"] if y == r - 1 else pl["block"]
                if lamp and t == int(lamp["t"]):
                    blk = lamp["block"]
                pen.set(x, y, z, blk)


def _floor(sp, style, pen, count):
    n0 = pen.n
    spec = style.get("floor")
    holes = set()
    voids = set()
    for op in sp.openings:
        if op["kind"] == "hole":
            holes |= sp.opening_cols(op)
        elif op["kind"] == "void":
            voids |= sp.opening_cols(op)
    cols = sp.colset
    for x, z in sp.cols():
        if (x, z) in holes:
            continue
        f = sp.floor_at(x, z)
        by_hole = any((x + a, z + b) in holes for a, b in H4)
        if (by_hole or (x, z) in voids) and style.get("kerb"):
            pen.set(x, f, z, style["kerb"])
            if (x, z) in voids and style.get("rail"):
                pen.set(x, f + 1, z, style["rail"])
            continue
        if spec:
            edge = 0 if any((x + a, z + b) not in cols for a, b in H4) else 1
            pen.set(x, f, z, _field(spec, x, z, edge))
    count("floor", n0)


def _jambs(sp, cut_cols):
    """The wall columns beside an opening's cut, along the wall."""
    shell = sp.shell_cols()
    return {(x + a, z + b) for x, z in cut_cols for a, b in H4 if (x + a, z + b) in shell} - cut_cols


def _frames(sp, style, cells, held, pen, count):
    """Every gate and door framed: the wall beside the cut from the floor to over its top, and the course over
    the cut."""
    if not style.get("frame"):
        return
    n0 = pen.n
    by = {}
    for c, p in cells.items():
        if p.split()[0] in ("gate", "door"):
            by.setdefault(p, set()).add(c)
    for _tag, cs in by.items():
        top = {}
        for x, y, z in cs:
            top[(x, z)] = max(top.get((x, z), y), y)
        bottom = min(c[1] for c in cs)
        for (x, z), y in top.items():
            pen.set(x, y + 1, z, style["frame"])
        for x, z in _jambs(sp, set(top)):
            hi = max(top.values()) + 1
            for y in range(bottom, hi + 1):
                if (x, y, z) in held:
                    pen.set(x, y, z, style["frame"])
    count("gate and door frames", n0)


def _stair(sp, style, cells, held, pen, count):
    st = style.get("stair") or {}
    n0 = pen.n
    every = int(st.get("band_every", 6))
    w = pen.w
    for (x, y, z), part in held.items():
        if part != "wall":
            continue
        inner = any((x + a, y, z + b) in cells for a, b in H4)
        # the tower's outside where it stands in the air (over a void, under a wool room): built, not rock
        outer = any(w.inside(x + a, y, z + b) and w.id(x + a, y, z + b) == B.AIR and (x + a, y, z + b) not in cells
                    for a, b in H4)
        if not (inner or outer):
            continue
        k = y - sp.bottom
        pen.set(x, y, z, st.get("band", style["wall"]) if k % every == 0 else style["wall"])
    count("stair well courses", n0)
    n0 = pen.n
    le = int(st.get("lamp_every", 5))
    for (x, y, z), part in held.items():
        if part != "core":
            continue
        lit = (y - sp.bottom) % le == 2 and any((x + a, y, z + b) in cells for a, b in H4)
        pen.set(x, y, z, st["lamp"] if lit and st.get("lamp") else st.get("core", style["wall"]))
    count("stair core and lamps", n0)


# ---- a box built ---------------------------------------------------------------------------------------------
def building(w, box, style=None, prov=None, owner=None, dye=None, keep_open=()):
    """A HeldBox built as a small building inside its footprint (`building_style`): floor, walls in courses, roof,
    framed doors and a light. `dye` colours stained glass; `keep_open` lists cells left as they are (a stair's
    well opening through the floor). Claims the footprint as Structure from the floor up. Returns {what: blocks}."""
    style = style or building_style()
    owner = owner or box.name
    foot = set(box.cols())
    keep_open = set(keep_open)
    top_y = box.roof + 4
    if prov is not None:
        prov.claim(sorted(foot), STRUCTURE, owner, base=box.floor)
    pen = _Pen(w, lambda x, y, z: (x, z) in foot and box.floor <= y <= top_y and (x, y, z) not in keep_open,
               prov, owner)
    done = {}

    def count(k, n0):
        done[k] = done.get(k, 0) + pen.n - n0
    blk = lambda v: (v[0], dye) if dye is not None and v[0] in (B.STAINED_PANE, B.STAINED_GLASS) else v  # noqa: E731
    ring = {c for f in ("front", "back", "left", "right") for c in box.wall(f)}
    corners = {(box.x0, box.z0), (box.x0, box.z1), (box.x1, box.z0), (box.x1, box.z1)}
    doors = {c for d in box.doors for c in box.door_cols(d)}
    near_door = {(x + a, z + b) for x, z in doors for a in (-1, 0, 1) for b in (-1, 0, 1)}
    H = box.roof - box.floor - 1                              # courses between the floor and the roof

    n0 = pen.n
    for x, z in foot:                                         # the shell cleared, then the floor
        for y in range(box.floor, top_y + 1):
            pen.set(x, y, z, (B.AIR, 0))
    fl = style.get("floor")
    for x, z in foot:
        edge = 0 if (x, z) in ring or any((x + a, z + b) in ring for a, b in H4) else 1
        pen.set(x, box.floor, z, style.get("plinth", style["wall"]) if (x, z) in ring else
                _field(fl, x, z, edge) if fl else style["wall"])
    count("floor", n0)

    n0 = pen.n
    pil = style.get("pilasters") or {}
    win = style.get("windows") or {}
    band = style.get("band") or {}
    for face in ("front", "back", "left", "right"):
        run = box.wall(face)
        L = len(run)
        for s, (x, z) in enumerate(run):
            for t in range(H):
                y = box.floor + 1 + t
                if (x, z) in corners:
                    q = style.get("quoins") or [style["wall"]]
                    b = q[t % len(q)]
                elif t == 0 and style.get("plinth"):
                    b = style["plinth"]
                elif pil and s % int(pil["every"]) == 0:
                    b = pil["block"]
                elif band and t == int(band["t"]):
                    b = band["block"]
                elif (win and t in win["t"] and (x, z) not in near_door and 1 < s < L - 2
                      and abs(s % int(win["every"]) - int(win["every"]) / 2) < int(win.get("width", 1)) / 2 + 0.01):
                    b = blk(win["block"])
                else:
                    b = style["wall"]
                pen.set(x, y, z, b)
    count("walls", n0)

    n0 = pen.n
    rf = style.get("roof") or {"kind": "flat", "block": style["wall"]}
    for x, z in foot:
        pen.set(x, box.roof, z, rf["block"] if (x, z) in ring else rf.get("eave", rf["block"]) if
                rf["kind"] == "stepped" else rf["block"])
    if style.get("light"):
        cx, cz = (box.x0 + box.x1) // 2, (box.z0 + box.z1) // 2
        pen.set(cx, box.roof, cz, style["light"])
    if rf["kind"] == "parapet":
        for x, z in ring:
            pen.set(x, box.roof + 1, z, rf["block"])
            if (x + z) % 2 == 0 or (x, z) in corners:
                pen.set(x, box.roof + 2, z, rf.get("merlons", rf["block"]))
        tr = int(rf.get("turrets", 0))
        if tr:
            for cx_, cz_ in corners:
                sx_ = 1 if cx_ == box.x0 else -1
                sz_ = 1 if cz_ == box.z0 else -1
                for a in range(tr):
                    for b in range(tr):
                        x, z = cx_ + sx_ * a, cz_ + sz_ * b
                        for y in range(box.roof + 1, box.roof + 4):
                            pen.set(x, y, z, rf["block"])
                        if rf.get("cap"):
                            pen.set(x, box.roof + 4, z, rf["cap"])
    elif rf["kind"] == "stepped":
        k = 1
        while True:
            cells = [(x, z) for x, z in foot if min(x - box.x0, box.x1 - x, z - box.z0, box.z1 - z) >= k - 1]
            if not cells or box.roof + k > top_y:
                break
            inner = [(x, z) for x, z in cells if min(x - box.x0, box.x1 - x, z - box.z0, box.z1 - z) >= k]
            for x, z in cells:
                last = not inner or box.roof + k + 1 > top_y
                pen.set(x, box.roof + k, z, rf.get("cap", rf["block"]) if last else rf["block"])
            if not inner:
                break
            k += 1
    count("roof", n0)

    n0 = pen.n
    for d in box.doors:                                       # the door framed, then cut
        cols = box.door_cols(d)
        wall = box.wall(d["face"])
        j0, j1 = wall.index(cols[0]), wall.index(cols[-1])
        top = box.door_top(d)
        for j in (j0 - 1, j1 + 1):
            if 0 <= j < len(wall):
                x, z = wall[j]
                for y in range(box.floor + 1, min(top + 1, box.roof - 1) + 1):
                    pen.set(x, y, z, style.get("frame", style["wall"]))
        for x, z in cols:
            if top + 1 < box.roof:
                pen.set(x, top + 1, z, style.get("frame", style["wall"]))
            for y in range(box.floor + 1, top + 1):
                pen.set(x, y, z, (B.AIR, 0))
    count("doors", n0)
    if prov is not None:
        done["refused"] = pen.refused
    return done
