"""Buildings: a frame at any heading, the studio's roof field, a house, and the parts every board repeated.

    fr = Frame(cx=-20, cz=-6, heading=20)               # a house frame: u along its ridge, v across it
    house(w, House(-20, -6, 20, L=9, W=6, floor=31, storeys=2, style="plaster"))
    f = RoofField("hip", (0, 0, 8, 4), overhang=1, base_y=70)     # the studio's formulas, axis-aligned
    lay_roof(w, f, body=(B.PLANKS, 5), stair=B.DARK_OAK_STAIRS, slab=(B.WOOD_SLAB, 5))

**The roof is the studio's.** `RoofField` is a port of `PgmStudio.Minecraft.Houses.RoofField`: one formula over
how far a cell stands from each wall line, six forms (gable, flat, hip, gambrel, shed, saltbox), whole or half
courses, an overhang that keeps falling to two courses below the wall top. The tests run it against
`data/roofs.json`, which `data/export_roofs.cs` writes from the studio's own class, so the two answer the same
crown, riser, slope and ridge for every cell. `lay_roof` lays it the way the studio's stamper does: stairs
climbing toward the higher neighbour, a slab on a one-wide ridge, the same stair hung upside down under a
column that overhangs.

**What the library adds is a heading.** A `Frame` places a building's own (u, v) on the board at any angle. A
block belongs to a shape when its centre falls inside it, so a 45 degree wall is a staircase one block at a time
and a 12 degree one a straight run with a jog. Walls are taken from eight neighbours, so a diagonal wall is
closed. `RoofField.framed` measures the same wall-line distances in the frame, so a turned roof is the studio's
roof turned, and at a heading of 0 or 90 it is the studio's roof exactly.

Block centres: block x spans x .. x+1 and its centre is x + 0.5. A frame centred on a whole number with an even
length covers exactly that many blocks; an odd length wants a centre on a half.
"""
import math
from dataclasses import dataclass, field as _field, replace

import numpy as np

from pgmvox.core.blocks import B
from pgmvox.core.orient import DIRS, NAMES, door as door_data, ladder as ladder_data, opposite, stair as stair_data, vec
from pgmvox.geom.shapes import boundary

FORMS = ("gable", "flat", "hip", "gambrel", "shed", "saltbox")
MAX_EAVE_DROP = 2                          # the studio's RoofField.MaxEaveDrop
_EAVE_FLOOR = -2 * MAX_EAVE_DROP
_ACROSS_Z_FIRST = ("n", "s", "w", "e")
_ACROSS_X_FIRST = ("w", "e", "n", "s")


# ---- the frame -------------------------------------------------------------------------------------------
class Frame:
    """A building's own axes on the board: u along `heading` (degrees from east, toward south), v across it."""

    def __init__(self, cx, cz, heading=0.0):
        self.cx, self.cz, self.heading = cx, cz, heading
        t = math.radians(heading)
        self.c, self.s = math.cos(t), math.sin(t)
        if abs(self.c) < 1e-12:
            self.c = 0.0
        if abs(self.s) < 1e-12:
            self.s = 0.0

    def local(self, x, z):
        """A world point (continuous) in the frame."""
        dx, dz = x - self.cx, z - self.cz
        return dx * self.c + dz * self.s, -dx * self.s + dz * self.c

    def world(self, u, v):
        return self.cx + u * self.c - v * self.s, self.cz + u * self.s + v * self.c

    def cell(self, u, v):
        """The block whose centre is nearest the frame point (u, v)."""
        x, z = self.world(u, v)
        return int(math.floor(x)), int(math.floor(z))

    def along(self, sign=1):
        """The cardinal nearest the frame's +u (or -u)."""
        return vec((sign * self.c, sign * self.s))

    def across(self, sign=1):
        return vec((-sign * self.s, sign * self.c))

    def box(self, L, W, margin=2):
        """World bounds (x0, z0, x1, z1) holding an L by W rectangle in the frame, with a margin."""
        r = math.hypot(L, W) / 2 + margin
        return (int(math.floor(self.cx - r)), int(math.floor(self.cz - r)),
                int(math.ceil(self.cx + r)), int(math.ceil(self.cz + r)))

    def grid(self, box):
        """World X, Z of the box's blocks and their centres' frame U, V."""
        x0, z0, x1, z1 = box
        X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1), indexing="ij")
        dx, dz = X + 0.5 - self.cx, Z + 0.5 - self.cz
        return X, Z, dx * self.c + dz * self.s, -dx * self.s + dz * self.c

    def mask(self, L, W, box=None):
        """The blocks whose centres fall inside the frame's L by W rectangle: (mask, X, Z, U, V)."""
        box = box or self.box(L, W)
        X, Z, U, V = self.grid(box)
        eps = 1e-9
        return (np.abs(U) < L / 2 - eps) & (np.abs(V) < W / 2 - eps), X, Z, U, V

    def cells(self, L, W):
        m, X, Z, _, _ = self.mask(L, W)
        return {(int(x), int(z)) for x, z in zip(X[m], Z[m])}


def _whole(d):
    """A frame distance from a wall line's block centres, in whole blocks: a block whose centre lies inside the
    line's outer face counts 0 or more, the test `Frame.mask` uses, so a wall and its roof never disagree by
    half a block. Exact on the axis-aligned case, where every distance is whole."""
    return int(math.ceil(d + 0.5 - 1e-9)) - 1


# ---- the roof field --------------------------------------------------------------------------------------
class RoofField:
    """A roof as a height field over its plan, as the studio's RoofField answers it.

    box: the wall line (x0, z0, x1, z1), inclusive blocks. base_y: the course over the wall line, one above the
    wall's last. pitch: rise per block inward, in whole courses, or in half courses with halves=True. front: the
    wall a shed falls to and a saltbox turns its steep side toward ("n", "s", "w", "e"). ridge_along_x: which
    way the ridge runs, or None to take it across the shorter side.
    """

    def __init__(self, form, box, overhang=1, base_y=0, pitch=1, front="s", halves=False, ridge_along_x=None,
                 frame=None):
        if form not in FORMS:
            raise ValueError(f"no roof form {form!r}; one of {FORMS}")
        self.form, self.box = form, box
        self.x0, self.z0, self.x1, self.z1 = box
        self.overhang, self.base_y, self.pitch = max(0, overhang), base_y, max(1, pitch)
        self.front, self.halves, self.frame = front, halves, frame
        span_x, span_z = self.x1 - self.x0, self.z1 - self.z0
        self.across_z = ridge_along_x if ridge_along_x is not None else span_z <= span_x
        self.short_span = max(1, round(min(span_x, span_z)) + 1)
        self._cells = self._cover()
        crowns = [self.crown(x, z) for x, z in self._cells]
        self.peak, self.trough = max(crowns), min(crowns)

    @classmethod
    def framed(cls, form, frame, L, W, overhang=1, base_y=0, pitch=1, front="s", halves=False,
               ridge_along_u=None):
        """The same roof over an L by W rectangle in a frame: u is the field's x, v its z, and front names a
        side in the frame ("s" is +v)."""
        return cls(form, (-L / 2 + 0.5, -W / 2 + 0.5, L / 2 - 0.5, W / 2 - 0.5), overhang, base_y, pitch, front,
                   halves, ridge_along_u, frame)

    @property
    def ridge_along_x(self):
        return self.across_z

    # where a cell stands in the field's own axes
    def _ab(self, x, z):
        if self.frame is None:
            return x, z
        return self.frame.local(x + 0.5, z + 0.5)

    def _dist(self, x, z, smooth=False):
        """Blocks from the west, east, north and south wall lines. In a turned frame these are whole blocks, or
        with smooth (a half-course roof) the true distance, so the slope is measured to the half block."""
        a, b = self._ab(x, z)
        d = (a - self.x0, self.x1 - a, b - self.z0, self.z1 - b)
        if self.frame is None or smooth:
            return d
        return tuple(_whole(v) for v in d)

    def _cover(self):
        if self.frame is None:
            o = self.overhang
            return [(x, z) for x in range(self.x0 - o, self.x1 + o + 1) for z in range(self.z0 - o, self.z1 + o + 1)]
        L, W = self.x1 - self.x0 + 1, self.z1 - self.z0 + 1
        bx = self.frame.box(L + 2 * self.overhang, W + 2 * self.overhang)
        return [(x, z) for x in range(bx[0], bx[2] + 1) for z in range(bx[1], bx[3] + 1) if self.covers(x, z)]

    def cells(self):
        return list(self._cells)

    def covers(self, x, z):
        return min(self._dist(x, z)) >= -self.overhang

    def over_walls(self, x, z):
        """Inside the wall line: what a column hanging outside the building is not."""
        return min(self._dist(x, z)) >= 0

    def _rise(self, x, z):
        west, east, north, south = self._dist(x, z, smooth=self.halves and self.frame is not None)
        lo, hi = (north, south) if self.across_z else (west, east)
        from_front = {"n": north, "s": south, "w": west}.get(self.front, east)
        step = self.pitch if self.halves else 2 * self.pitch
        f = self.form
        if f == "flat":
            r = 0
        elif f == "shed":
            r = min(from_front, self.short_span - 1) * step
        elif f == "hip":
            r = min(west, east, north, south) * step
        elif f == "gambrel":
            span = (self.z1 - self.z0 if self.across_z else self.x1 - self.x0) + 1
            brk = max(1, int(round(span)) // 4)
            inward = min(lo, hi)
            r = inward * (step + 1) if inward <= brk else brk * (step + 1) + (inward - brk) * step
        elif f == "saltbox":
            front_high = self.front == "s" if self.across_z else self.front == "e"
            steep, shallow = (hi, lo) if front_high else (lo, hi)
            r = min(steep * (step + 1), shallow * step)
        else:
            r = min(lo, hi) * step
        return max(_EAVE_FLOOR, int(math.floor(r + 0.5 + 1e-9)))

    def crown(self, x, z):
        """The course the column's topmost block sits at (a slab's own course where half() says so)."""
        return self.base_y + (1 + self._rise(x, z)) // 2

    def half(self, x, z):
        return self.halves and self._rise(x, z) % 2 == 1

    def riser(self, x, z):
        """How many courses the column writes, to close the step down to its lowest covered neighbour."""
        c, drop = self.crown(x, z), 0
        for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if self.covers(x + dx, z + dz):
                below = self.crown(x + dx, z + dz)
                if below < c:
                    drop = max(drop, c - below + (1 if self.half(x + dx, z + dz) else 0))
        return max(1, drop)

    def underside(self, x, z):
        return self.crown(x, z) - self.riser(x, z) + 1

    def _order(self):
        return _ACROSS_Z_FIRST if self.across_z else _ACROSS_X_FIRST

    def upslope(self, x, z):
        """The side the slope climbs toward from this cell, or None on a ridge, a hip line or a lid."""
        toward, highest = None, self._rise(x, z)
        for e in self._order():
            dx, dz = DIRS[e]
            if self.covers(x + dx, z + dz):
                r = self._rise(x + dx, z + dz)
                if r > highest:
                    toward, highest = e, r
        return toward

    def steps_down(self, x, z):
        up = self.upslope(x, z)
        if up is None:
            return False
        dx, dz = DIRS[opposite(up)]
        return self.covers(x + dx, z + dz) and self._rise(x + dx, z + dz) < self._rise(x, z)

    def on_ridge(self, x, z):
        return self.form != "flat" and self.crown(x, z) == self.peak

    def ridge_partner(self, x, z):
        if not self.on_ridge(x, z):
            return None
        for e in self._order()[:2]:
            dx, dz = DIRS[e]
            if self.covers(x + dx, z + dz) and self.crown(x + dx, z + dz) == self.peak:
                return e
        return None

    def along_ridge_outward(self, x, z):
        """The way along the ridge from the roof's middle to the nearer gable end."""
        a, b = self._ab(x, z)
        if self.frame is not None:
            mid_a = mid_b = 0.0
            if self.across_z:
                return self.frame.along(1 if a >= mid_a else -1)
            return self.frame.across(1 if b >= mid_b else -1)
        o = self.overhang
        if self.across_z:
            return "w" if 2 * x < (self.x0 - o) + (self.x1 + o) else "e"
        return "n" if 2 * z < (self.z0 - o) + (self.z1 + o) else "s"

    def past_verge(self, x, z):
        """Past a wall line the ridge runs out to: the raked end, whose overhang stays open beneath."""
        if self.form in ("flat", "hip"):
            return False
        west, east, north, south = self._dist(x, z)
        return min(west, east) < 0 if self.across_z else min(north, south) < 0


def lay_roof(w, field, body, stair=None, slab=None, verge=None, ridge_cap=False, inside=None, lowest=None,
             ridge_slab=False):
    """Lay a roof field into the world as the studio's stamper does.

    body: the roof's (id, data). stair: the stair id its slope steps in, or None for a roof of cubes. slab: the
    (id, data) a half course and a one-wide ridge take. verge: the (id, data) of the roof's outer ring and,
    with ridge_cap, its ridge. inside(x, z): the building's own footprint, where nothing is hung under a
    column; by default the field's wall line. lowest: no roof block below this course. ridge_slab: a ridge one
    block wide is laid in slabs, and one two wide in stairs rising to each other, never turned along it."""
    verge = verge or body
    inside = inside or field.over_walls
    rim = {c for c in field.cells() if any(not field.covers(c[0] + dx, c[1] + dz)
                                           for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    laid = []
    for x, z in field.cells():
        crown = field.crown(x, z)
        mat = verge if (x, z) in rim or (ridge_cap and field.on_ridge(x, z)) else body
        half = field.half(x, z)
        top = _stair_top(field, stair, slab, x, z, ridge_slab) if stair is not None and not half else None
        lo = max(field.underside(x, z), lowest if lowest is not None else -1)
        for y in range(lo, (crown - 1 if half or top else crown) + 1):
            w.set(x, y, z, *mat)
        if top and crown >= lo:
            w.set(x, crown, z, top[0], top[1])
        if half and crown >= lo:
            s = slab or mat
            w.set(x, crown, z, s[0], s[1] & 7)
        if (not inside(x, z) and field.riser(x, z) == 1 and crown - 1 >= lo
                and w.id(x, crown - 1, z) == B.AIR):
            if top and top[3] is not None and (not top[2] or field.steps_down(x, z)):
                w.set(x, crown - 1, z, *top[3])
            elif half and field.steps_down(x, z):
                s = slab or mat
                w.set(x, crown - 1, z, s[0], (s[1] & 7) | 8)
        laid.append((x, z, lo, crown))
    return laid


def _stair_top(field, stair, slab, x, z, ridge_slab=False):
    """(id, data, on the slope, (id, data) hung under it), or None for a cube."""
    up = field.upslope(x, z)
    if up is not None:
        return stair, stair_data(up), True, (stair, stair_data(opposite(up), True))
    if not field.on_ridge(x, z):
        return None
    partner = field.ridge_partner(x, z)
    if ridge_slab and slab is not None:
        ax, az = vec(field.along_ridge_outward(x, z))
        beside = [(sx, sz) for sx, sz in ((-az, ax), (az, -ax))
                  if field.covers(x + sx, z + sz) and field.crown(x + sx, z + sz) == field.peak]
        if not beside:                                                      # one wide: a row of slabs
            return slab[0], slab[1] & 7, False, None
        up = beside[0]                                                      # two wide: each rises to the other
        return stair, stair_data(up), False, (stair, stair_data(opposite(up), True))
    if partner is not None:
        return stair, stair_data(partner), False, (stair, stair_data(opposite(partner), True))
    if slab is None:
        return None
    return slab[0], slab[1] & 7, False, (stair, stair_data(opposite(field.along_ridge_outward(x, z)), True))


# ---- the house -------------------------------------------------------------------------------------------
STYLES = {
    # walls of the ground storey and the upper ones (a mix), the frame's log wood (None: no timber frame),
    # gable, floor, roof body, its stair and slab, door, window; a style may name its chimney (cobble if not)
    "town": dict(ground=[(B.COBBLE, 0), (B.STONE, 5), (B.STONE, 0)], upper=[(B.PLANKS, 1)], post=0,
                 gable=(B.PLANKS, 1), floor=(B.PLANKS, 0), roof=(B.PLANKS, 5), stair=B.DARK_OAK_STAIRS,
                 slab=(B.WOOD_SLAB, 5), door=B.SPRUCE_DOOR, window=(B.PANE, 0), chimney=(B.BRICK, 0)),
    "plaster": dict(ground=[(B.STONE, 0), (B.STONE, 5)], upper=[(B.STAINED_CLAY, 0)], post=1,
                    gable=(B.PLANKS, 1), floor=(B.PLANKS, 1), roof=(B.PLANKS, 1), stair=B.SPRUCE_STAIRS,
                    slab=(B.WOOD_SLAB, 1), door=B.SPRUCE_DOOR, window=(B.PANE, 0)),
    "brick": dict(ground=[(B.BRICK, 0)], upper=[(B.PLANKS, 2)], post=0, gable=(B.PLANKS, 1),
                  floor=(B.PLANKS, 0), roof=(B.PLANKS, 5), stair=B.DARK_OAK_STAIRS, slab=(B.WOOD_SLAB, 5),
                  door=B.OAK_DOOR, window=(B.PANE, 0), chimney=(B.BRICK, 0)),
    "stone": dict(ground=[(B.STONEBRICK, 0), (B.STONEBRICK, 0), (B.STONEBRICK, 2)], upper=[(B.STONEBRICK, 0)],
                  post=None, gable=(B.COBBLE, 0), floor=(B.PLANKS, 1), roof=(B.COBBLE, 0),
                  stair=B.COBBLE_STAIRS, slab=(B.SLAB, 3), door=B.DARK_OAK_DOOR, window=(B.IRON_BARS, 0)),
}


def window_rhythm(period=3, rows=((2,), (2, 3)), margin=1.5, phase=None):
    """The window rhythm every board used: one in every `period` blocks along a wall, clear of its ends, on the
    given courses of the ground storey and of the upper ones. With `phase`, one block wide exactly where a run's
    remainder by the period is the phase, so a window can be centred in a timber frame's bay. A function (run,
    span, t, storey) -> bool."""
    def f(run, span, t, storey):
        on_row = t in (rows[0] if storey == 0 else rows[-1])
        at = abs((run % period) - period / 2) < 0.6 if phase is None else abs((run % period) - phase) < 0.4
        return on_row and margin < run < span - margin and at
    return f


@dataclass
class House:
    """A house at any heading. L along the ridge, W across; floor is the y of the plate; door is the long side
    the door is on (+1 the frame's +v, -1 its -v). Square to the board, the centre is snapped so an odd side
    stands on a half block and an even one on a whole."""
    cx: float
    cz: float
    heading: float = 0.0
    L: int = 9
    W: int = 6
    floor: int = 64
    storeys: int = 2
    storey: int = 4                       # three courses of wall and the laid course at its head
    style: object = "town"
    jetty: bool = False
    door: int = 1
    chimney: bool = True
    roof: str = "gable"
    pitch: int = 1
    overhang: int = 1
    windows: object = _field(default_factory=window_rhythm)


def house(w, h, ground_at=None, rng=None):
    """Build one house. ground_at(x, z) gives the ground's height, so the plate is filled down to it. Returns
    the door (x, z, the letter it faces), the footprint cells, the eave course and the roof field."""
    st = STYLES[h.style] if isinstance(h.style, str) else h.style
    plain = st.get("plain_turned") and h.heading % 90 != 0
    if plain:                                            # turned, a face only holds whole blocks: no windows
        h = replace(h, windows=lambda run, span, t, storey: False)
    elif "windows" in st:                # a style's own rhythm: (period, ground rows, upper rows, margin[, phase])
        period, ground_rows, upper_rows, margin, *phase = st["windows"]
        h = replace(h, windows=window_rhythm(period, (tuple(ground_rows), tuple(upper_rows)), margin, *phase))
    rng = rng or np.random.default_rng(int(abs(h.cx * 31 + h.cz * 17 + h.heading)))
    square = h.heading % 90 == 0
    cx, cz = h.cx, h.cz
    if square:                                   # an odd side wants its centre on a half block, an even one whole
        along_x = h.heading % 180 == 0
        lx, lz = (h.L, h.W) if along_x else (h.W, h.L)
        cx = math.floor(cx) + (0.5 if lx % 2 else 0)
        cz = math.floor(cz) + (0.5 if lz % 2 else 0)
    fr = Frame(cx, cz, h.heading)
    n, sh, f = h.storeys, h.storey, h.floor
    jetty = h.jetty and n >= 2
    dims = [(h.L, h.W + (2 if jetty and s > 0 else 0)) for s in range(n)]
    box = fr.box(h.L + 2 * h.overhang + 2, h.W + 2 * h.overhang + 4)

    def pick(mats):
        return mats[int(rng.integers(len(mats)))]

    storeys, windows, corners = [], [], []
    for Ls, Ws in dims:
        m, X, Z, U, V = fr.mask(Ls, Ws, box)
        storeys.append((m, boundary(m, diagonal=True), Ls, Ws))
    base, base_wall = storeys[0][0], storeys[0][1]
    eave = f + n * sh
    # the plate, what is under it, and the inside cleared
    for i, k in zip(*np.nonzero(base)):
        x, z = int(X[i, k]), int(Z[i, k])
        g = ground_at(x, z) if ground_at else f
        for y in range(min(g, f), f):
            w.set(x, y, z, *((B.STONE, 0) if rng.random() < 0.7 else (B.COBBLE, 0)))
        w.set(x, f, z, *(st["ground"][0] if base_wall[i, k] else st["floor"]))
        for y in range(f + 1, eave + 1):
            w.set(x, y, z, B.AIR)
    # the storeys
    for s, (m, wall, Ls, Ws) in enumerate(storeys):
        y0 = f + s * sh
        mats = st["ground"] if s == 0 else st["upper"]
        single = None
        if plain:                                        # turned, each corner one post: the wall cell nearest it
            cells = [(int(X[i, k]), int(Z[i, k]), U[i, k], V[i, k]) for i, k in zip(*np.nonzero(wall))]
            single = {min(cells, key=lambda c: math.hypot(c[2] - a * Ls / 2, c[3] - b * Ws / 2))[:2]
                      for a in (-1, 1) for b in (-1, 1)}
        for i, k in zip(*np.nonzero(m)):
            x, z, u, v = int(X[i, k]), int(Z[i, k]), U[i, k], V[i, k]
            if not wall[i, k]:
                if s > 0:
                    w.set(x, y0, z, *st["floor"])
                continue
            corner = abs(u) > Ls / 2 - 1 and abs(v) > Ws / 2 - 1
            if single is not None:
                corner = (x, z) in single
            long_wall = abs(v) > Ws / 2 - 1
            run, span = (u + Ls / 2, Ls) if long_wall else (v + Ws / 2, Ws)
            frame_line = long_wall and abs(((run + 1.5) % 4) - 2) < 0.5 and not corner
            post = st["post"] is not None and (corner or (frame_line and s > 0 and not plain))
            dx, dz = (fr.c, fr.s) if long_wall else (-fr.s, fr.c)
            out = fr.across(1 if v > 0 else -1) if long_wall else fr.along(1 if u > 0 else -1)
            if corner:
                corners.append((x, z, u, v, s))
            for y in range(y0 + 1, y0 + sh + 1):
                if post:
                    blk = (st.get("log", B.LOG), st["post"])
                elif y == y0 + sh and st["post"] is not None:              # turned and plain, upright: no cut ends
                    blk = (st.get("log", B.LOG), st["post"] | (0 if plain else 4 if abs(dx) >= abs(dz) else 8))
                elif corner and "quoins" in st:
                    blk = st["quoins"][(y - f - 1) % len(st["quoins"])]
                elif "string" in st and y == y0 + sh and s < n - 1:
                    blk = st["string"]
                elif h.windows(run, span, y - y0, s):
                    blk = st["window"]
                    windows.append((x, y, z, out, s))
                elif "plinth" in st and s == 0 and y == y0 + 1:
                    blk = st["plinth"]
                else:
                    blk = pick(mats)
                w.set(x, y, z, *blk)
        if jetty and s == 1:                                     # the joists showing under a jettied storey
            for i, k in zip(*np.nonzero(m & ~base)):
                w.set(int(X[i, k]), y0, int(Z[i, k]), st.get("log", B.LOG), (st["post"] or 0) | ((4 if abs(fr.c) >= abs(fr.s) else 8) if st.get("joists_along")
                                                    else (4 if abs(fr.s) >= abs(fr.c) else 8)))
    # the door, in the middle of its long wall
    cands = [(abs(U[i, k]), int(X[i, k]), int(Z[i, k])) for i, k in zip(*np.nonzero(base_wall))
             if h.door * V[i, k] > h.W / 2 - 1 and abs(U[i, k]) < h.L / 2 - 1.5]
    if plain:                                            # turned, a door only in three wall blocks in one line
        line = {(int(X[i, k]), int(Z[i, k])) for i, k in zip(*np.nonzero(base_wall))}
        ax, az = fr.along(1)
        cands = [c for c in cands if (c[1] - ax, c[2] - az) in line and (c[1] + ax, c[2] + az) in line]
    door_at = None
    if cands:
        _, x, z = min(cands)
        facing = fr.across(h.door)
        w.set(x, f + 1, z, st["door"], door_data(facing))
        w.set(x, f + 2, z, st["door"], door_data(facing, upper=True))
        door_at = (x, z, NAMES[facing])                          # the way it faces, as a letter
        wall_cells = {(int(X[i, k]), int(Z[i, k])) for i, k in zip(*np.nonzero(base_wall))}
        for nx in (x - 1, x, x + 1):                             # a block of wall either side of the door, never a
            for nz in (z - 1, z, z + 1):                         # window against its frame
                if (nx, nz) != (x, z) and (nx, nz) in wall_cells:
                    for y in range(f + 1, f + sh):
                        if w.get(nx, y, nz) == tuple(st["window"]):
                            w.set(nx, y, nz, *pick(st["ground"]))
    # the roof
    mt, wt, Lt, Wt = storeys[-1]
    top_cells = {(int(X[i, k]), int(Z[i, k])) for i, k in zip(*np.nonzero(mt))}
    # square to the board the roof is the studio's, in stairs; turned, stairs can only face the four ways and
    # the slope reads ragged, so it is laid in cubes and slabs measured to the half block
    slabs = st.get("slab_roof", False)                   # a low roof in cubes and slabs, half a block a block
    field = RoofField.framed(h.roof, fr, Lt, Wt, h.overhang, eave + 1, h.pitch if square else 2 * h.pitch,
                             "s" if h.door > 0 else "n", halves=not square or slabs)
    for x, z in field.cells():                                   # the attic cleared before the roof is laid
        for y in range(eave + 1, field.crown(x, z) + 1):
            if (x, z) in top_cells:
                w.set(x, y, z, B.AIR)
    lay_roof(w, field, st["roof"], st["stair"] if square and not slabs else None, st["slab"],
             inside=lambda x, z: (x, z) in top_cells, ridge_slab=st.get("ridge_slab", False))
    if "verge" in st:
        _verge(w, st, fr, field, Lt, h.overhang)
    for i, k in zip(*np.nonzero(wt)):                            # gable walls up to the roof's underside
        x, z = int(X[i, k]), int(Z[i, k])
        for y in range(eave + 1, field.underside(x, z)):
            w.set(x, y, z, *st["gable"])
    _details(w, h, st, fr, windows, corners, field.crown, Lt, ground_at, square)
    if h.chimney and h.roof != "flat" and ("stack" not in st or not square):
        x, z = fr.cell(Lt / 4, Wt / 4)
        top = field.crown(x, z) + 2
        for y in range(f + 1, top + 1):
            cap = st.get("chimney_cap", st["chimney"] if "chimney" in st else (B.COBBLE_WALL, 0))
            w.set(x, y, z, *(st.get("chimney", (B.COBBLE, 0)) if y < top or "chimney_top" in st else cap))
        for j, blk in enumerate(st.get("chimney_top", ())):
            w.set(x, top + 1 + j, z, *blk)
    return dict(door=door_at, footprint=fr.cells(h.L, h.W + (2 if jetty else 0)), eave=eave, roof=field)


def _verge(w, st, fr, field, Lt, overhang):
    """A style's `verge`: the roof's outer ring, and with `roof_bands` that many bands across it from eave to eave,
    laid in the verge's own blocks ({"roof", "slab", "stair"}), so a long roof reads in sections. A block of the
    roof's body becomes the verge's, keeping its slab half or its stair's facing."""
    vg, n = st["verge"], st.get("roof_bands", 0)
    span = Lt + 2 * overhang
    bands = {round(-span / 2 + 0.5 + span * k / (n + 1) - 0.5) for k in range(1, n + 1)}
    cells = set(field.cells())
    rim = {c for c in cells if any((c[0] + dx, c[1] + dz) not in cells for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, z in cells:
        u, _ = fr.local(x + 0.5, z + 0.5)
        if (x, z) not in rim and math.floor(u) not in bands:
            continue
        for y in range(field.underside(x, z) - 1, field.crown(x, z) + 1):
            b, d = w.get(x, y, z)
            if (b, d) == tuple(st["roof"]):
                w.set(x, y, z, *vg["roof"])
            elif b == st["slab"][0] and d & 7 == st["slab"][1] & 7:
                w.set(x, y, z, vg["slab"][0], (vg["slab"][1] & 7) | (d & 8))
            elif b == st["stair"] and "stair" in vg:
                w.set(x, y, z, vg["stair"], d)


def _details(w, h, st, fr, windows, corners, crown_at, Lt, ground_at, square=True):
    """What a style may add to a house's faces, each only where it names it: `sill_in`, the wall block under each
    window made a stair rising into the house (one stair kind for the ground storey, one for the upper), so the
    window sits in a recess of the facade's own block; `sill` and `hood`, stairs under and over every window
    outside the wall (upside down under, rising to the wall over); `beam_ends`, the laid log
    course run one block out past each corner where two storeys meet; `stack`, a chimney standing outside the
    gable at the frame's +u end ({"block", "cap", "base"}: three wide up the ground storey, weathered back to
    one with stairs of `base`'s kind, capped two over the ridge; a turned house keeps its chimney in the roof).
    `chimney_top` is the blocks stacked over either chimney, bottom first. `plain_turned` on the style gives a turned house no windows and its door only where three wall blocks
    stand in one line, posts only at its corners, one each, and its laid course upright. Laid with the walls: `quoins`, the blocks a
    corner cycles through course by course where a style has no posts; `string`, a course at every storey seam;
    `joists_along`, a jetty's joists laid along the face, bark out; `slab_roof`, a low roof of cubes and slabs."""
    win = tuple(st["window"])
    for x, y, z, (nx, nz), s in windows:
        if w.get(x, y, z) != win:
            continue
        sill_in = st.get("sill_in")
        if sill_in and w.get(x, y - 1, z) != win and w.id(x, y - 1, z) in {b for b, _ in st["ground" if s == 0 else
                                                                                         "upper"]}:
            w.set(x, y - 1, z, sill_in[0 if s == 0 else 1], stair_data((-nx, -nz)))
        if "sill" in st and w.get(x, y - 1, z) != win and w.id(x + nx, y - 1, z + nz) == B.AIR:
            w.set(x + nx, y - 1, z + nz, st["sill"], stair_data((-nx, -nz), True))
        if "hood" in st and w.get(x, y + 1, z) != win and w.id(x + nx, y + 1, z + nz) == B.AIR:
            w.set(x + nx, y + 1, z + nz, st["hood"], stair_data((-nx, -nz)))
    if st.get("beam_ends") and st["post"] is not None:
        for x, z, u, v, s in corners:
            if s >= h.storeys - 1:
                continue
            y = h.floor + (s + 1) * h.storey
            for (ex, ez) in (fr.along(1 if u > 0 else -1), fr.across(1 if v > 0 else -1)):
                if w.id(x + ex, y, z + ez) == B.AIR:
                    w.set(x + ex, y, z + ez, st.get("log", B.LOG), st["post"] | (4 if ex else 8))
    if "stack" in st and h.chimney and h.roof != "flat" and square:
        sk = st["stack"]
        ux = Lt / 2 + 0.5
        top = crown_at(*fr.cell(Lt / 2 - 0.5, 0)) + 2
        shoulder = h.floor + h.storey
        (ox, oz), (ax, az) = fr.along(1), fr.across(1)
        for dv in (-1, 0, 1):
            x, z = fr.cell(ux, dv)
            g = ground_at(x, z) if ground_at else h.floor
            for y in range(min(g, h.floor) + 1, (top if dv == 0 else shoulder) + 1):
                w.set(x, y, z, *sk["block"])
            if dv:
                w.set(x, shoulder + 1, z, sk.get("base", B.COBBLE_STAIRS), stair_data((-dv * ax, -dv * az)))
        x, z = fr.cell(ux, 0)
        for j, blk in enumerate(st.get("chimney_top", [sk.get("cap", (B.COBBLE_WALL, 0))])):
            w.set(x, top + 1 + j, z, *blk)


def round_tower(w, cx, cz, r, y0, height, wall=(B.STONEBRICK, 0), quoins=None, floor=(B.PLANKS, 1),
                crenel=(B.STONEBRICK, 0), every=5, door_side="s", door=B.SPRUCE_DOOR, openings=(), ground_at=None,
                slit=(B.AIR, 0), half=None, crenel_stair=None, string=None, plinth=None, cut=True):
    """A round tower on the floor at y0: a ring of walls two thick, r blocks to its outer face, from the ground under
    it to y0 + height; a floor every `every` courses and on its top, a ladder up the inside of the side away from
    its door through a hatch in each, crenels round the top's outer ring; a door at its foot on `door_side`;
    `openings` [(angle in degrees from east toward south, y), ...] cut two high through the ring, where a wall-walk
    meets it; `slit` one block in each quarter of every storey. `quoins`, blocks cycled course by course on the
    ring's four compass cells. With `half` the tower is a square `2 half + 1` across with its corners cut, a ring one
    thick: straight faces of `2 half - 1` and an open corner between each, which reads round and takes detail.
    `crenel_stair` lays the crenels as stairs rising outward. On a cut square the `quoins` stand at each cut corner
    (its diagonal and the two face ends beside it); `string` rings every floor and the top on the outer face, and
    `plinth` is its foot course. `cut` False keeps the square's corners: a plain square tower, its quoins at the
    four corners. Returns the cells it stands on."""
    from pgmvox.core.orient import door as door_data, ladder as ladder_data
    cells, ring, outer = [], set(), set()
    R = int(math.ceil(r)) if half is None else half
    for dx in range(-R, R + 1):
        for dz in range(-R, R + 1):
            if half is not None:
                if cut and abs(dx) == half and abs(dz) == half:
                    continue
                cells.append((cx + dx, cz + dz))
                if abs(dx) == half or abs(dz) == half or (cut and abs(dx) == half - 1 and abs(dz) == half - 1):
                    ring.add((cx + dx, cz + dz))
                    outer.add((cx + dx, cz + dz))
                continue
            d = math.hypot(dx, dz)
            if d <= r:
                cells.append((cx + dx, cz + dz))
                if d > r - 2:
                    ring.add((cx + dx, cz + dz))
                if d > r - 1:
                    outer.add((cx + dx, cz + dz))
    top = y0 + height
    for x, z in cells:
        g = ground_at(x, z) if ground_at else y0
        for y in range(min(g, y0 - 1) + 1, top + 1):
            if (x, z) in ring:
                ax, az = abs(x - cx), abs(z - cz)
                if half is not None:
                    q = quoins and (ax >= half - 1 and az >= half - 1 if cut else ax == half and az == half)
                else:
                    q = quoins and (ax == 0 or az == 0) and (x, z) in outer
                if plinth is not None and y <= y0 + 1:
                    blk = plinth
                elif q:
                    blk = quoins[(y - y0) % len(quoins)]
                elif string is not None and (y == top or (y > y0 and (y - y0) % every == 0)):
                    blk = string
                else:
                    blk = wall
                w.set(x, y, z, *blk)
            elif y <= y0 or y == top or (y - y0) % every == 0:
                w.set(x, y, z, *floor)
            else:
                w.set(x, y, z, B.AIR)
    for x, z in outer:
        if (x + z) % 2 == 0:
            if crenel_stair is not None:
                ox, oz = x - cx, z - cz
                w.set(x, top + 1, z, crenel_stair, stair_data(vec((ox, oz) if abs(ox) != abs(oz) else (ox, 0))))
            else:
                w.set(x, top + 1, z, *crenel)
    dxd, dzd = vec(door_side)
    rr = int(r) if half is None else half + 1
    lx, lz = cx - dxd * (rr - 2), cz - dzd * (rr - 2)                  # the ladder, on the wall away from the door
    for y in range(y0 + 1, top + 1):
        w.set(lx, y, lz, B.LADDER, ladder_data((-dxd, -dzd)))
    for k in range(1, rr):
        x, z = cx + dxd * k, cz + dzd * k
        if (x, z) in ring:
            w.set(x, y0 + 1, z, B.AIR)
            w.set(x, y0 + 2, z, B.AIR)
    x, z = cx + dxd * (rr - 1), cz + dzd * (rr - 1)
    w.set(x, y0 + 1, z, door, door_data((dxd, dzd)))
    w.set(x, y0 + 2, z, door, door_data((dxd, dzd), upper=True))
    for a, y in openings:
        ux, uz = math.cos(math.radians(a)), math.sin(math.radians(a))
        for k in range(0, R + 1):
            for side in (-0.5, 0.5):
                x, z = int(math.floor(cx + 0.5 + ux * k - uz * side)), int(math.floor(cz + 0.5 + uz * k + ux * side))
                if (x, z) in ring:
                    w.set(x, y + 1, z, B.AIR)
                    w.set(x, y + 2, z, B.AIR)
    if slit != (B.AIR, 0):
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (sx, sz) == (dxd, dzd):
                continue
            k = max(k for k in range(R + 1) if (cx + sx * k, cz + sz * k) in outer)
            for y in range(y0 + 3, top - 1, every):
                w.set(cx + sx * k, y, cz + sz * k, *slit)
    return cells


# ---- the parts every board repeated ----------------------------------------------------------------------
def edge_cells(cells):
    """The cells of a set with a four-neighbour outside it."""
    cells = set(cells)
    return {(x, z) for x, z in cells if any((x + dx, z + dz) not in cells for dx, dz in DIRS.values())}


def parapet(w, cells, y, block, crenel=None, rhythm=None):
    """A parapet round the edge of a set of cells at course y, and a crenel on top where rhythm(x, z) says so
    (default every other block)."""
    rhythm = rhythm or (lambda x, z: (x + z) % 2 == 0)
    for x, z in edge_cells(cells):
        w.set(x, y, z, *block)
        if crenel is not None and rhythm(x, z):
            w.set(x, y + 1, z, *crenel)


def site(w, cells, floor_y, ground_at, margin=2, fill=(B.STONE, 0), top=(B.GRASS, 0), under=(B.DIRT, 0),
         clear=12):
    """Level the ground under a footprint to floor_y and ease the ground round it back over `margin` blocks:
    fill below, air above, the eased ring topped like ground."""
    cells = set(cells)
    for x, z in cells:
        g = ground_at(x, z)
        for y in range(min(g, floor_y) - 1, floor_y + 1):
            w.set(x, y, z, *fill)
        for y in range(floor_y + 1, floor_y + clear):
            w.set(x, y, z, B.AIR)
    ring, frontier = {}, set(cells)
    for d in range(1, margin + 1):
        nxt = {(x + dx, z + dz) for x, z in frontier for dx, dz in DIRS.values()} - cells - set(ring)
        for c in nxt:
            ring[c] = d
        frontier = nxt
    for (x, z), d in ring.items():
        g = ground_at(x, z)
        y = int(round(floor_y + (g - floor_y) * d / (margin + 1)))
        for yy in range(min(g, y) - 1, y):
            w.set(x, yy, z, *under)
        w.set(x, y, z, *top)
        for yy in range(y + 1, max(g, y) + clear):
            w.set(x, yy, z, B.AIR)


def stairs(w, x, z, rises, y0, n, block, width=1, under=None):
    """A straight flight of n stairs climbing toward `rises` from (x, y0, z), `width` wide to the right of the
    climb, with `under` (id, data) filled beneath each step if given."""
    dx, dz = vec(rises)
    rx, rz = -dz, dx
    for k in range(n):
        for j in range(width):
            X, Z, Y = x + k * dx + j * rx, z + k * dz + j * rz, y0 + k
            w.set(X, Y, Z, block, stair_data(rises))
            if under:
                for yy in range(y0, Y):
                    w.set(X, yy, Z, *under)


class Claims:
    """What stands where, by layer, so overlaps are listed rather than overwritten unseen."""

    def __init__(self):
        self.by_layer = {}

    def claim(self, name, cells, layer="ground"):
        self.by_layer.setdefault(layer, []).append((name, set(cells)))

    def overlaps(self):
        out = []
        for layer, items in self.by_layer.items():
            for i, (a, ca) in enumerate(items):
                for b, cb in items[i + 1:]:
                    both = ca & cb
                    if both:
                        out.append((layer, a, b, len(both)))
        return out


CROWNS = ("follow", "level", "grade")


def line_wall(w, H, X, Z, pts, height=2, width=1, crown="follow", run=6, max_grade=1.0, blocks=((B.COBBLE, 0),),
              weights=None, cap=None, crenel=None, gap=None, closed=False, sink=0, keep=None, rng=None, courses=None,
              crenel_stair=None, step_stair=None, step_slab=None, ruin=None):
    """A wall, a hedge or a fence along a line over the ground: one generic build, the materials are the board's.

    Every cell of the line (four-connected at width 1, the band within width / 2 of it wider) is filled from the
    ground up to the crown with `blocks` (drawn by `weights` with `rng`, the first block without one), `sink`
    blocks of it set into the ground under it. `crown` says how the top runs: `follow` holds it `height` over the
    ground at every cell, so it climbs the hillside; `level` holds it flat over runs of `run` blocks at `height`
    over the highest ground of the run, a stepped crown; `grade` holds it `height` over the ground smoothed to
    `max_grade` blocks a block. `cap` is the top course's block, `crenel` one more block on every other cell of
    the crown, and `gap` (every, length) leaves `length` blocks open every `every` blocks along it for a gate or a
    break in a hedge. Cells in `keep` are left alone. `courses` lays the wall in courses from its foot up instead,
    one entry a course and the last repeated, each a block or a pair laid in a checker, so a wall can run from
    cobble through andesite into brick. `crenel_stair` (a stair id) makes each crenel a stair rising to the line's
    left; `step_stair` sets a stair on a cell whose neighbour along the wall stands one higher, rising to it, so a
    crown that follows the ground steps up rather than jumps; `step_slab` (a block) a half step there instead.
    `ruin` (from, to, seed) breaks the wall down between those distances along it: its height falls to nothing
    toward `to`, notched a block or two at random, and nothing stands on its broken top. Returns the cells laid, each (x, z, ground, top)."""
    from pgmvox.geom.shapes import polyline, walk_cells
    assert crown in CROWNS, crown
    pts = [tuple(p) for p in pts] + ([tuple(pts[0])] if closed else [])
    x0, z0 = int(X[0, 0]), int(Z[0, 0])
    if width <= 1:
        cells = walk_cells([(int(round(x)), int(round(z))) for x, z in pts])
        along, s = [], 0.0
        for j, c in enumerate(cells):
            s += 0 if j == 0 else math.hypot(c[0] - cells[j - 1][0], c[1] - cells[j - 1][1])
            along.append(s)
    else:
        d, sa = polyline(X.astype(float), Z.astype(float), pts)        # a point names its cell, as at width 1
        idx = np.argwhere(d <= width / 2)
        order = np.argsort(sa[tuple(idx.T)], kind="stable")
        cells = [(int(X[tuple(idx[o])]), int(Z[tuple(idx[o])])) for o in order]
        along = [float(sa[tuple(idx[o])]) for o in order]
    inside = [(x, z) for x, z in cells if 0 <= x - x0 < H.shape[0] and 0 <= z - z0 < H.shape[1]
              and (keep is None or not keep[x - x0, z - z0])]
    s_of = dict(zip(cells, along))
    ground = np.array([int(H[x - x0, z - z0]) for x, z in inside], float)
    s = np.array([s_of[c] for c in inside])
    if crown == "follow":
        top = ground + height
    elif crown == "level":
        seg = np.floor(s / max(run, 1)).astype(int)
        top = np.array([ground[seg == g].max() for g in seg]) + height
    else:
        order = np.argsort(s, kind="stable")
        prof = ground[order].copy()
        for _ in range(2):
            for j in range(1, len(prof)):
                prof[j] = max(prof[j], prof[j - 1] - max_grade * (s[order][j] - s[order][j - 1]))
            for j in range(len(prof) - 2, -1, -1):
                prof[j] = max(prof[j], prof[j + 1] - max_grade * (s[order][j + 1] - s[order][j]))
        top = np.empty_like(prof)
        top[order] = np.ceil(prof)
        top = top + height
    p = None if weights is None else np.array(weights, float) / sum(weights)
    laid = []
    if ruin is not None:
        r0, r1 = ruin[0], ruin[1]
        notch = np.random.default_rng(ruin[2] if len(ruin) > 2 else 0)
        keep_h = np.clip((r1 - s) / max(r1 - r0, 1), 0, 1)
        broke = (s > r0)
        cut = np.where(broke, np.round(height * (1 - keep_h)) + notch.integers(0, 3, len(s)), 0)
        top = np.where(broke, np.minimum(top, np.maximum(ground, top - cut)), top)
    for (x, z), g, t, sv in zip(inside, ground.astype(int), top.astype(int), s):
        if gap is not None and sv > gap[1] and (sv % gap[0]) < gap[1]:
            continue
        if ruin is not None and sv > ruin[0] and t <= g:
            continue
        for y in range(g + 1 - sink, t + 1):
            if courses is not None:
                c = courses[min(max(y - g - 1, 0), len(courses) - 1)]
                b = c[(x + y + z) % 2] if isinstance(c, list) else c
            else:
                b = blocks[0] if p is None or rng is None else blocks[int(rng.choice(len(blocks), p=p))]
            w.set(x, y, z, *(cap if (cap is not None and y == t) else b))
        if crenel is not None and int(round(sv)) % 2 == 0 and not (ruin is not None and sv > ruin[0]):
            if crenel_stair is not None:
                tx, tz = _tangent(pts, x + 0.5, z + 0.5)
                w.set(x, t + 1, z, crenel_stair, stair_data(vec((-tz, tx))))
            else:
                w.set(x, t + 1, z, *crenel)
        laid.append((x, z, int(g), int(t)))
    if step_stair is not None or step_slab is not None:
        tops = {(x, z): t for x, z, _, t in laid if not (ruin is not None and s_of[(x, z)] > ruin[0])}
        for (x, z), t in tops.items():
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if tops.get((x + dx, z + dz)) == t + 1 and w.id(x, t + 1, z) == B.AIR:
                    if step_slab is not None:
                        w.set(x, t + 1, z, *step_slab)
                    else:
                        w.set(x, t + 1, z, step_stair, stair_data((dx, dz)))
                    break
    return laid


def _tangent(pts, x, z):
    """The unit direction of the segment of a polyline nearest (x, z)."""
    best = None
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        vx, vz = bx - ax, bz - az
        n = vx * vx + vz * vz or 1.0
        t = min(1.0, max(0.0, ((x - ax) * vx + (z - az) * vz) / n))
        d = math.hypot(ax + t * vx - x, az + t * vz - z)
        if best is None or d < best[0]:
            best = (d, vx / math.sqrt(n), vz / math.sqrt(n))
    return best[1], best[2]


# ---- a hamlet: houses of one style, sited level, joined by paths --------------------------------------------
def hamlet(w, houses, style, start, avoid=None, path=((B.STONE, 1),), path_weights=(1,), width=3, seed=41,
           site_top=(B.GRASS, 0), site_under=(B.DIRT, 0), site_fill=(B.STONE, 0), measure=None):
    """Houses of one `style`, each sited level on its footprint, joined to `start` (x, z) by a network of paths.

    `houses` is [(name, centre x, z, heading, L, W, storeys, door side, why), ...]. Each floor is the median of
    the ground under its footprint, read before any house was sited, and `site` levels the footprint two wider
    and eases the ground round it over two blocks, topped with `site_top` over `site_under`. The paths run from
    `start` to a block two in front of every door (`routes.network`, `width` wide, a node a block, round `avoid`
    and the houses) and are paved with `path` by `path_weights`, two blocks of air over them, on the sited ground.

    A house wins over its path: no column its stamp holds (its walls and the roof over them) is paved, but for the
    two rows under the eave before its door, so a path ends at the wall and never lies on an eave. Each house's
    dict carries its `claim`, the footprint it claims as a structure in the board's provenance
    (`core.provenance`), and `roof`, the columns its eaves overhang.

    `measure` {name: mask} adds each house's least distance to that mask as `to_<name>`. Returns (the houses as
    dicts, the network's branches {name: cells}, the footprints' mask, the paved mask)."""
    from scipy import ndimage
    from pgmvox.routes import route as RT
    hm0 = w.heightmap()
    ground = lambda x, z: int(hm0[x - w.x0, z - w.z0])                                     # noqa: E731
    out, foot = [], np.zeros((w.sx, w.sz), bool)
    held = np.zeros_like(foot)                       # every column a house's stamp holds: walls and roof over them
    under = hm0.copy()                               # the ground, sited, under every roof: what a path is laid on
    for name, cx, cz, hd, L, W, n, door, why in houses:
        fr = Frame(cx, cz, hd)
        gs = [ground(x, z) for x, z in fr.cells(L, W)]
        floor = int(round(np.median(gs)))
        before = w.heightmap()
        site(w, fr.cells(L + 2, W + 2), floor, ground, margin=2, fill=site_fill, top=site_top, under=site_under)
        hm = w.heightmap()
        under = np.where(hm != before, hm, under)
        r = house(w, House(cx, cz, hd, L=L, W=W, floor=floor, storeys=n, style=style, door=door),
                  ground_at=lambda x, z, hm=hm: int(hm[x - w.x0, z - w.z0]))
        fm = np.zeros((w.sx, w.sz), bool)
        for x, z in r["footprint"]:
            fm[x - w.x0, z - w.z0] = True
        foot |= fm
        hold = fm.copy()
        for x, z in r["roof"].cells():
            if 0 <= x - w.x0 < w.sx and 0 <= z - w.z0 < w.sz:
                hold[x - w.x0, z - w.z0] = True
        held |= hold
        h = dict(name=name, at=(cx, cz), heading=hd, size=(L, W), storeys=n, floor=floor, door=r["door"], why=why,
                 rise=max(gs) - min(gs), claim=fm, roof=hold & ~fm)
        for k, mask in (measure or {}).items():
            h["to_" + k] = int(ndimage.distance_transform_edt(~mask)[fm].min()) if mask.any() else 99
        out.append(h)
    hm = w.heightmap()
    X, Z = w.grid()
    places = {"start": tuple(start)}
    for h in out:
        x, z, face = h["door"]
        dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[face]
        places[h["name"]] = (x + 2 * dx, z + 2 * dz)
    keep_off = ndimage.binary_dilation(foot, iterations=1)
    if avoid is not None:
        keep_off |= avoid
    branches, _roads = RT.network(hm.astype(float), X, Z, places, width=width, max_grade=0.2, avoid=keep_off,
                                  water=None, cell=1, reach=3)          # short paths: a node a block
    paved = np.zeros_like(foot)
    approach = np.zeros_like(foot)                   # under the eave before each door: the path reaches the door
    for h in out:
        if h["door"]:
            x, z, face = h["door"]
            dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[face]
            for j in (-1, 0, 1):
                for s in (1, 2):
                    i, k = x + s * dx + j * abs(dz) - w.x0, z + s * dz + j * abs(dx) - w.z0
                    if 0 <= i < w.sx and 0 <= k < w.sz and not foot[i, k]:
                        approach[i, k] = True
    keep = (held & ~approach) | foot                 # a house wins over its path: the path ends at its wall
    for name, cells in branches.items():
        if not cells:
            continue
        x, z, _face = next(h["door"] for h in out if h["name"] == name)
        pts = RT.smooth(RT.simplify(cells)) + [(x, z)]
        RT.pave(w, under, X, Z, pts, width=width, surface=path, weights=path_weights, keep=keep, seed=seed, clear=2)
        paved |= RT.footprint(X, Z, pts, width) & ~keep
    return out, branches, foot, paved
