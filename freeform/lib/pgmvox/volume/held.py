"""Held volumes: space the land is built round rather than through, for any board that plans its ground.

    box = HeldBox(spec)                                   # a box from its plan (below)
    box.cols(), box.inner(), box.door_cols(d), box.apron(d)   # its footprint, inside, doors and door aprons
    box.rim()                                             # (x, z, y) where the ground meets each face, a block out
    box.roof_needs()                                      # (x, z, need, short) the cover over a buried roof asks
    add, short = cover_over(top, laid, height_at, needs, x0, z0)   # where the planned ground is short of a need
    door_shut(solid, x0, z0, box, door)                   # what shuts a door, `reach` deep in front of it
    detail(w, box)                                        # the box built by pgmvox's builders in a World

    sp = HeldSpace(spec)                                  # a hall, a lane or a stair under the ground (below)
    sp.cells(), sp.held()                                 # every cell it carves, every cell it holds solid
    sp.aprons(), sp.footprint(), sp.roof_needs()          # its gates' flat ground, its columns, its cover
    closure(solid, x0, z0, spaces)                        # where the sky reaches the underground: named, or LEAK

**A held volume is a footprint no modifier may touch, with the ground round it planned to meet it.** It is the
studio sketch's `relief_scope: hold` with what a hold needs to be built against: the floor it stands on, the
height the ground meets each face at, the doors that stay open (the sketch's room `doors`), and, where it sits in
a hill, a cover depth over its roof. A cave's course is the other held volume: the ground over it is held at the
same cover depth, so both ask `cover_over` the same question.

**A box's plan is plain data:**

    {"name": "hall", "at": [x, z], "size": [w, d, h], "turn": 90, "floor": y, "kind": "room",
     "faces": {"front": "open", "back": "buried", "left": "half", "right": "half"},
     "doors": [{"face": "front", "at": 0, "width": 2, "height": 3}],
     "bury": {"roof": true, "cover": 3}}

`size` is the width along the box's own u, its depth along v and its height from the floor block to the roof block,
both counted. `turn` is in quarter turns only: u runs east and v south at 0, and the front faces +v. A face is
`open` (the ground meets its foot at the floor), `buried` (the ground meets it at the roof and the cover), `half`
(the ground runs along it from one neighbour's height to the other's), or `void` (nothing meets it). A door on an
open face has a flat apron three deep in front of it; a door with `"to": "cave"` is reached by a passage instead.

**How a board uses it.** A stepwise board lays the footprint solid with its flat areas, keeps it out of the lofts
and the mesh, gives the mesh `rim()` as edge points and `cover_over(...roof_needs())` as cover points, and opens
the inside after the caves (`ground/stepwise/boxes.py`). A layer-document board would put `cols()` into its `made`
mask (held through the ground), raise the ground field toward `rim()` with an easing like a skirt, hold it at
`roof_needs()` over a buried roof, and call `detail` after `lay`. Nothing here reads a stepwise canvas.

**A space is the held volume under the ground, as a box is the one on it.** Its outline is any polygon, its floor
level or climbing, its openings say what meets it (a gate, a door, a side on the void, a hole through the floor),
and a stair is a well with a spiral flight round a core. It registers every cell it carves and every cell it holds,
so a board can fill the ground round it and read the closure back, as Fire and Ice's composition does.
"""
from __future__ import annotations

import math

import numpy as np

FACES = ("front", "back", "left", "right")
_NEIGHBOURS = {"front": ("left", "right"), "back": ("left", "right"), "left": ("front", "back"),
               "right": ("front", "back")}


# ---- the held volume with cover: a cave's course or a box's roof ----------------------------------------------
def cover_over(top, laid, height_at, needs, x0, z0):
    """Where the planned ground leaves less than something buried needs over it. `top` is the ground as built so
    far, `laid` the columns already final, `height_at(i, k)` the height the plan would give an open column (grid
    coordinates), and `needs` (x, z, need, short) in world coordinates: a laid column under its need is reported as
    `short(h)` (None: not reported); an open column the plan leaves under it gets a point at that height. Returns
    the points to add to the plan, (i, k, need) in grid coordinates, and the short reports."""
    nx, nz = top.shape
    add, short = [], []
    for x, z, need, short_of in needs:
        i, k = x - x0, z - z0
        ii, kk = int(round(i)), int(round(k))
        if not (0 <= ii < nx and 0 <= kk < nz):
            continue
        if laid[ii, kk]:
            if short_of is not None and top[ii, kk] < need:
                short.append(short_of(top[ii, kk]))
            continue
        if height_at(i, k) < need:
            add.append((i, k, need))
    return np.array(add, float).reshape(-1, 3), short


def mesh_height(P):
    """`height_at` for a plan given as mesh points (i, k, y): linear over their triangles, the nearest point
    outside them."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    tri, near = LinearNDInterpolator(P[:, :2], P[:, 2]), NearestNDInterpolator(P[:, :2], P[:, 2])

    def at(i, k):
        f = tri(i, k)
        return near(i, k) if np.isnan(f) else f
    return at


# ---- a box --------------------------------------------------------------------------------------------------
class HeldBox:
    """A box's footprint, faces, doors and the heights the ground meets it at, in world blocks."""

    def __init__(self, b):
        self.b = b
        self.name = b["name"]
        w, d, h = b["size"]
        t = int(b.get("turn", 0)) % 360
        if t % 90:
            raise ValueError(f"box {self.name}: turn {t} is not a quarter turn")
        self.turn = t
        a = math.radians(t)
        self.c, self.s = round(math.cos(a)), round(math.sin(a))
        sx, sz = (w, d) if t in (0, 180) else (d, w)
        cx, cz = b["at"]
        self.x0, self.z0 = int(math.floor(cx - sx / 2 + 0.5)), int(math.floor(cz - sz / 2 + 0.5))
        self.x1, self.z1 = self.x0 + sx - 1, self.z0 + sz - 1
        self.floor = int(b["floor"])
        self.roof = self.floor + h - 1
        self.faces = {f: b.get("faces", {}).get(f, "open") for f in FACES}
        bury = b.get("bury") or {}
        self.cover = int(bury.get("cover", 3))
        self.roof_buried = bool(bury.get("roof", False))
        self.kind = b.get("kind", "room")
        self.doors = list(b.get("doors", []))

    def out(self, face):
        """The face's outward direction in world (dx, dz)."""
        c, s = self.c, self.s
        return {"front": (-s, c), "back": (s, -c), "right": (c, s), "left": (-c, -s)}[face]

    def wall(self, face):
        """The face's wall columns in order along it, corners included."""
        dx, dz = self.out(face)
        if dx:
            x = self.x1 if dx > 0 else self.x0
            return [(x, z) for z in range(self.z0, self.z1 + 1)]
        z = self.z1 if dz > 0 else self.z0
        return [(x, z) for x in range(self.x0, self.x1 + 1)]

    def cols(self):
        return [(x, z) for x in range(self.x0, self.x1 + 1) for z in range(self.z0, self.z1 + 1)]

    def inner(self):
        return [(x, z) for x in range(self.x0 + 1, self.x1) for z in range(self.z0 + 1, self.z1)]

    def door_cols(self, door):
        """A door's columns in its wall: its width centred on the face's middle plus `at`, never in a corner."""
        cells = self.wall(door["face"])
        n, width = len(cells), int(door.get("width", 2))
        first = int(round((n - width) / 2 + door.get("at", 0)))
        first = max(1, min(n - 1 - width, first))
        return cells[first:first + width]

    def door_top(self, door):
        return self.floor + int(door.get("height", 3))

    def apron(self, door, depth=3):
        """The columns in front of a door, `depth` deep and a block wider each side: the door's flat ground."""
        dx, dz = self.out(door["face"])
        wall = self.wall(door["face"])
        cols = self.door_cols(door)
        j0, j1 = wall.index(cols[0]), wall.index(cols[-1])
        cols = wall[max(j0 - 1, 0):j1 + 2]
        return sorted({(x + dx * t, z + dz * t) for x, z in cols for t in range(1, depth + 1)})

    def aprons(self):
        """Every open door's apron; a door to a cave, or on a face that is not open, has none."""
        return [c for d in self.doors if d.get("to") != "cave" and self.faces[d["face"]] == "open"
                for c in self.apron(d)]

    def top(self):
        """The height a buried face or roof holds the ground at: the roof, its cover and one for easing."""
        return self.roof + (self.cover + 1 if self.roof_buried else 0)

    def rim(self, every=2):
        """(x, z, y) a block outside each face, every `every` blocks along it and at its ends, at the height the
        ground meets the face: open, the floor; buried, `top()`; half, running from one end's neighbour to the
        other's; void, none."""
        end = {"open": self.floor, "buried": self.top(), "half": None, "void": None}
        out = []
        for face in FACES:
            mode = self.faces[face]
            if mode == "void":
                continue
            dx, dz = self.out(face)
            cols = self.wall(face)
            n = len(cols)
            if mode == "half":
                hs = []
                for c in (cols[0], cols[-1]):
                    other = next(o for o in _NEIGHBOURS[face] if c in self.wall(o))
                    hs.append(end[self.faces[other]] if end[self.faces[other]] is not None else self.floor)
                y0, y1 = hs
            else:
                y0 = y1 = end[mode]
            for j in sorted(set(range(0, n, every)) | {n - 1}):
                x, z = cols[j]
                out.append((x + dx, z + dz, y0 + (y1 - y0) * j / max(n - 1, 1)))
        return out

    def roof_needs(self, every=2):
        """The cover a buried roof asks for, as `cover_over` needs: every `every` blocks over the footprint, the
        roof and `cover` blocks over it and one for easing; reported short as (box, x, z, ground over the roof)."""
        if not self.roof_buried:
            return []
        xs = sorted(set(range(self.x0, self.x1 + 1, every)) | {self.x1})
        zs = sorted(set(range(self.z0, self.z1 + 1, every)) | {self.z1})
        return [(x, z, self.top(), lambda h, x=x, z=z: (self.name, x, z, int(h - self.roof))) for x in xs for z in zs]


# ---- readings ------------------------------------------------------------------------------------------------
def door_shut(solid, x0, z0, box, door, reach=3):
    """Fire and Ice's `door_blocks` on any volume: the solid cells (`solid[i, y, k]`) in a doorway and within
    `reach` blocks in front of it, from the floor up two blocks; and how far the ground in front lies off the
    floor. Returns (shut cells, offsets of the ground in front)."""
    dx, dz = box.out(door["face"])
    nx, _ny, nz = solid.shape
    shut, ground = [], []
    for x, z in box.door_cols(door):
        for t in range(0, reach + 1):
            cx, cz = x + dx * t, z + dz * t
            i, k = cx - x0, cz - z0
            if not (0 <= i < nx and 0 <= k < nz):
                shut.append((cx, None, cz))
                continue
            for y in range(box.floor + 1, min(box.door_top(door), box.floor + 2) + 1):
                if solid[i, y, k]:
                    shut.append((cx, y, cz))
            if t:
                col = solid[i, :box.floor + 2, k]
                ground.append((int(np.max(np.nonzero(col)[0])) if col.any() else -1) - box.floor)
    return shut, ground


def filled_inside(solid, x0, z0, box):
    """Solid cells inside the walls, from over the floor to under the roof: the land let into the held volume."""
    return sum(int(solid[x - x0, box.floor + 1:box.roof, z - z0].sum()) for x, z in box.inner())


def roof_cover(top, x0, z0, box):
    """The ground over the roof block in every column inside the walls."""
    return [int(top[x - x0, z - z0]) - box.roof for x, z in box.inner()]


# ---- the box detailed --------------------------------------------------------------------------------------
def detail(w, box, rng=None):
    """The box built in a pgmvox World by pgmvox's builders, the held volume giving its footprint, floor and doors:

    room   `scenery.forms.placed_box`: the box laid block by block from its own frame, the paint choosing floor,
           walls, corner posts and roof by where a block sits in it, the inside air. Its roof is flat and can carry
           cover and any face can be buried, so it is the box in a hill.
    house  `built.build.house`: the studio's house at the box's heading, its plate filled to the floor. Its roof is
           pitched and nothing covers it, so it is the box that stands free.

    A spec's `blocks` ({"floor"|"wall"|"post"|"roof": [id, data]}) recolours a room. The doors are cut afterwards,
    since neither builder knows them. Returns the blocks it changed."""
    from pgmvox.core.blocks import B
    w_, d_, h_ = box.b["size"]
    before = (w.ids.copy(), w.dat.copy())
    if box.kind == "house":
        from pgmvox.built.build import House, house
        hs = House(cx=(box.x0 + box.x1 + 1) / 2, cz=(box.z0 + box.z1 + 1) / 2, heading=box.turn, L=w_, W=d_,
                   floor=box.floor, storeys=1, style=box.b.get("style", "town"))
        house(w, hs, ground_at=lambda x, z: box.floor, rng=rng)
    else:
        from pgmvox.scenery.forms import placed_box
        mats = {"floor": (B.STONEBRICK, 0), "wall": (B.STONEBRICK, 0), "post": (B.STONEBRICK, 3),
                "roof": (B.STONEBRICK, 0), **{k: tuple(v) for k, v in box.b.get("blocks", {}).items()}}

        def paint(u, ly, lz, size):
            W, H, D = size
            edge_u, edge_z = abs(u) > W / 2 - 1, abs(lz) > D / 2 - 1
            if ly < -H / 2 + 1:
                return mats["floor"]
            if ly > H / 2 - 1:
                return mats["roof"]
            if edge_u and edge_z:
                return mats["post"]
            return mats["wall"] if edge_u or edge_z else (B.AIR, 0)
        # placed_box centres the box on (x + 0.5, z + 0.5) and takes every block whose centre lies inside it: a
        # size a hair under whole keeps an even side to its own blocks
        placed_box(w, (box.x0 + box.x1 + 1) / 2 - 0.5, (box.z0 + box.z1 + 1) / 2 - 0.5,
                       (w_ - 0.01, h_ - 0.01, d_ - 0.01), None, yaw=box.turn, sink=0, on=box.floor - 1,
                       paint=paint, over=(B.AIR, B.WOOL))
    for door in box.doors:
        for x, z in box.door_cols(door):
            for y in range(box.floor + 1, box.door_top(door) + 1):
                w.set(x, y, z, B.AIR)
    return int(((w.ids != before[0]) | (w.dat != before[1])).sum())


# ---- a space: a hall, a lane or a stair held under the ground ------------------------------------------------
WALKABLE = ("gate", "door", "into")                  # openings a player walks through
VOIDS = ("void", "hole")                             # openings onto the void: a defined edge, not a way


def cols_of(poly):
    """The columns whose block centre lies inside a polygon of block-corner points."""
    from pgmvox.geom.shapes import inside
    xs, zs = [p[0] for p in poly], [p[1] for p in poly]
    X, Z = np.meshgrid(np.arange(math.floor(min(xs)) - 1, math.ceil(max(xs)) + 1),
                       np.arange(math.floor(min(zs)) - 1, math.ceil(max(zs)) + 1), indexing="ij")
    m = inside(X + 0.5, Z + 0.5, poly)
    return sorted(zip(X[m].tolist(), Z[m].tolist()))


def _ring(cols, wall):
    """The columns within `wall` blocks (square distance) outside a set of columns."""
    cs = set(cols)
    return {(x + dx, z + dz) for x, z in cs for dx in range(-wall, wall + 1) for dz in range(-wall, wall + 1)} - cs


class HeldSpace:
    """A large space under the ground, as a box is a structure on it: an outline of any shape, a floor (level, or
    climbing along a line), a clear height, a wall `wall` blocks thick round it, a roof block over it, cover over
    the roof, and openings. Its plan is plain data:

        {"name": "lane", "kind": "lane", "outline": [[x, z], ...], "floor": y | {"along": [[x, z, y], ...]},
         "height": 13, "cover": 3, "wall": 1,
         "openings": [{"kind": "gate", "side": 0, "at": 0, "width": 12, "height": 9, "depth": 3},
                      {"kind": "door", "side": 1, "width": 6, "height": 8, "to": "hall"},
                      {"kind": "void", "side": 5},
                      {"kind": "hole", "outline": [[x, z], ...]}]}

    `side` i is the outline's edge from corner i to corner i + 1; an opening on it spans `width` blocks centred on
    the edge's middle plus `at`, the whole edge when no width is given. A `gate` cuts the wall onto open ground and
    asks for a flat apron `depth` deep in front at the floor; a `door` cuts the wall into another space or a box
    (`to`); a `void` side has no wall and must lie on the land's edge; a `hole` is a pit through the floor to the
    bottom of the world.

    **A stair is a space of kind `stair`:** a rectangular well (`outline`) climbing from the floor `from` to the
    floor `to`, a flight `width` wide (2) round a solid core, rising a block a row and level on each corner's
    landing, so every turn climbs the core's perimeter and keeps that much headroom over every step. Its first
    side, the one facing `entry` (an outward [dx, dz]), is level at `from`, where a door from below comes in;
    `turn` is "left" or "right". `into` names a box standing on `to`: the well opens through that box's floor and
    the last landing is its floor. Without one the well has a roof `height` over its top landing."""

    def __init__(self, s):
        self.s = s
        self.name = s["name"]
        self.kind = s.get("kind", "hall")
        self.poly = [tuple(p) for p in s["outline"]]
        self._cols = cols_of(self.poly)
        self.colset = set(self._cols)
        self.cover = int(s.get("cover", 3))
        self.wall = int(s.get("wall", 1))
        self.openings = [dict(o) for o in s.get("openings", [])]
        self._near = None
        self._c = (float(np.mean([c[0] + 0.5 for c in self._cols])), float(np.mean([c[1] + 0.5 for c in self._cols])))
        if self.kind == "stair":
            self.bottom, self.top = int(s["from"]), int(s["to"])
            self.height = int(s.get("height", 4))
            self.into = s.get("into")
            self.width = int(s.get("width", 2))
            self._steps, self._core = self._spiral()
            return
        self.height = int(s["height"])
        self.into = None
        fl = s["floor"]
        self._floor = int(fl) if not isinstance(fl, dict) else None
        if self._floor is None:
            k = fl["along"]
            self._plan = [(p[0], p[1]) for p in k]
            self._arc = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1])
                                                         for a, b in zip(k, k[1:])])])
            self._ys = [p[2] for p in k]

    # -- its geometry -----------------------------------------------------------------------------------------
    def cols(self):
        return list(self._cols)

    def floor_at(self, x, z):
        """The floor block under column (x, z): level, or read off the line it climbs along (its nearest point)."""
        if self.kind == "stair":
            return self.bottom
        if self._floor is not None:
            return self._floor
        from pgmvox.geom.shapes import nearest_on
        return int(round(float(np.interp(nearest_on(self._plan, x + 0.5, z + 0.5)[1], self._arc, self._ys))))

    def roof_at(self, x, z):
        """The roof block over column (x, z); None for a stair that opens into a box."""
        if self.kind == "stair":
            return None if self.into else self.top + self.height + 1
        return self.floor_at(x, z) + self.height + 1

    def nearest(self, x, z):
        """The space's column nearest a column outside it: a wall or an apron takes that column's floor."""
        if self._near is None:
            from scipy.spatial import cKDTree
            self._near = cKDTree(np.array(self._cols, float))
        _d, j = self._near.query((x, z))
        return self._cols[int(j)]

    def side(self, i, cells, lo, hi, op=None):
        """The cells whose centre lies lo < d <= hi from edge i (d outward from the space), beside the edge and not
        past its ends, within an opening's span: `width` rows centred on the edge's middle plus `at`."""
        (ax, az), (bx, bz) = self.poly[i], self.poly[(i + 1) % len(self.poly)]
        L = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / L, (bz - az) / L
        nx_, nz_ = uz, -ux                                   # a normal; turned outward below
        if (self._c[0] - ax) * nx_ + (self._c[1] - az) * nz_ > 0:
            nx_, nz_ = -nx_, -nz_
        found = {}
        for x, z in cells:
            px, pz = x + 0.5 - ax, z + 0.5 - az
            s, d = px * ux + pz * uz, px * nx_ + pz * nz_
            if 0 < s < L and lo < d <= hi:
                found[(x, z)] = round(s, 3)
        if op is None or op.get("width") is None:
            return set(found)
        mid = L / 2 + op.get("at", 0)
        rows = sorted(set(found.values()), key=lambda s: (abs(s - mid), s))[:int(op["width"])]
        return {c for c, s in found.items() if s in rows}

    def opening_cols(self, op):
        """The columns an opening takes: a gate's or a door's wall columns (a door `depth` deep, the wall's
        thickness by default), a void side's edge columns inside the space, a hole's columns."""
        k = op["kind"]
        if k == "hole":
            return set(cols_of(op["outline"])) & self.colset
        if k == "void":
            return self.side(op["side"], self._cols, -1.0, 0.0, op)
        depth = op.get("depth", self.wall) if k == "door" else self.wall
        return self.side(op["side"], _ring(self._cols, depth + 1), 0.0, depth, op)

    def apron(self, op):
        """A gate's flat ground: `depth` (3) deep in front of its wall, a block wider each side."""
        depth = op.get("depth", 3)
        wide = dict(op, width=op["width"] + 2) if op.get("width") is not None else op
        return self.side(op["side"], _ring(self._cols, self.wall + depth + 1), self.wall, self.wall + depth, wide)

    def aprons(self):
        """Every gate's apron as ((x, z), floor)."""
        return [(c, self.floor_at(*self.nearest(*c))) for op in self.openings if op["kind"] == "gate"
                for c in self.apron(op)]

    def shell_cols(self):
        """The wall columns that stand: the ring round the outline less the columns outward of a void side."""
        ring = _ring(self._cols, self.wall)
        for op in self.openings:
            if op["kind"] == "void":
                ring -= self.side(op["side"], ring, 0.0, self.wall, op)
        return ring

    def footprint(self):
        """The columns the space holds through the ground: its own and its standing wall's."""
        return set(self._cols) | self.shell_cols()

    # -- the cells: air (registered) and held solid --------------------------------------------------------------
    def cells(self):
        """Every cell the space carves, as {cell: part}: its inside ("inside"), each opening's ("<kind> <i>"). Every
        one of them is air when the space is built; a stair's steps and core are not among them."""
        out = {}
        if self.kind == "stair":
            top = self.top if self.into else self.top + self.height
            for (x, z), ys in self._steps.items():
                for y in range(min(ys) + 1, top + 1):
                    if y not in ys:
                        out[(x, y, z)] = "inside"
        else:
            for x, z in self._cols:
                f = self.floor_at(x, z)
                for y in range(f + 1, f + self.height + 1):
                    out[(x, y, z)] = "inside"
        for j, op in enumerate(self.openings):
            tag = f"{op['kind']} {j}"
            if op["kind"] == "hole":
                for x, z in self.opening_cols(op):
                    for y in range(int(op.get("bottom", 0)), self.floor_at(x, z) + 1):
                        out[(x, y, z)] = tag
            elif op["kind"] in ("gate", "door"):
                for x, z in self.opening_cols(op):
                    f = self._door_floor(op, x, z)
                    for y in range(f + 1, f + int(op.get("height", self.height)) + 1):
                        out.setdefault((x, y, z), tag)
        return out

    def _door_floor(self, op, x, z):
        if self.kind == "stair":
            return self.top if op.get("level") == "top" else self.bottom
        return self.floor_at(*self.nearest(x, z))

    def held(self):
        """Every cell held solid, as {cell: part}: the floor under the inside, the roof over it, the standing wall
        from the floor to the roof, a stair's steps (solid down to its bottom under the first flight) and core. None
        of them is among `cells()`."""
        out = {}
        if self.kind == "stair":
            first = {}
            for (x, z), ys in self._steps.items():
                for y in range(self.bottom, ys[0] + 1):
                    out[(x, y, z)] = "step"
                for y in ys:
                    out[(x, y, z)] = "step"
                first[(x, z)] = ys[0]
            top = self.top if self.into else self.top + self.height + 1
            for x, z in self._core:
                for y in range(self.bottom, top + 1):
                    out[(x, y, z)] = "core"
            if not self.into:
                for x, z in self._cols:
                    out[(x, top, z)] = "roof"
        else:
            for x, z in self._cols:
                f = self.floor_at(x, z)
                out[(x, f, z)] = "floor"
                out[(x, f + self.height + 1, z)] = "roof"
        for x, z in self.shell_cols():
            c = self.nearest(x, z)
            r = self.roof_at(*c)
            for y in range(self.floor_at(*c), (self.top if r is None else r) + 1):
                out[(x, y, z)] = "wall"
        air = self.cells()
        return {c: p for c, p in out.items() if c not in air}

    def _spiral(self):
        """A stair's steps, {(x, z): [step heights]}, and its core's columns. The well's four sides in turn from the
        entry side, each a flight `width` deep, each corner a landing; the entry side and its two corners level at
        the bottom, every row after it one higher, up to the top."""
        xs, zs = [c[0] for c in self._cols], [c[1] for c in self._cols]
        x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        w = self.width
        if min(x1 - x0, z1 - z0) + 1 < 2 * w + 1:
            raise ValueError(f"stair {self.name}: a well {x1 - x0 + 1} x {z1 - z0 + 1} is too small for a flight "
                             f"{w} wide")
        core = [(x, z) for x, z in self._cols if x0 + w <= x <= x1 - w and z0 + w <= z <= z1 - w]
        turn = -1 if self.s.get("turn", "left") == "right" else 1
        dirs = [tuple(self.s.get("entry", (0, -1)))]
        for _ in range(3):
            dx, dz = dirs[-1]
            dirs.append((-dz * turn, dx * turn))

        def band(c, d):                                      # is column c in the outer band facing d
            x, z = c
            return {(1, 0): x > x1 - w, (-1, 0): x < x0 + w, (0, 1): z > z1 - w, (0, -1): z < z0 + w}[d]

        def strip(j):                                        # side j's rows in walking order, toward side j + 1
            d, ahead, back = dirs[j % 4], dirs[(j + 1) % 4], dirs[(j - 1) % 4]
            rows = {}
            for c in self._cols:
                if band(c, d) and not band(c, ahead) and not band(c, back):
                    rows.setdefault(c[0] * ahead[0] + c[1] * ahead[1], []).append(c)
            return [rows[k] for k in sorted(rows)]

        def corner(j):                                       # the landing between side j and side j + 1
            return [c for c in self._cols if band(c, dirs[j % 4]) and band(c, dirs[(j + 1) % 4])]
        steps = {}

        def put(cs, y):
            for c in cs:
                steps.setdefault(c, set()).add(y)
        y = self.bottom
        put(corner(3), y)
        for row in strip(0):
            put(row, y)
        put(corner(0), y)
        j = 1
        while y < self.top:
            for row in strip(j):
                y += 1
                put(row, y)
                if y >= self.top:
                    break
            put(corner(j), y)
            j += 1
        return {c: sorted(v) for c, v in steps.items()}, core

    def roof_needs(self, every=2):
        """The cover the roof asks for, as `cover_over` needs: every `every` blocks over the space, the roof,
        `cover` blocks over it and one for easing; reported short as (space, x, z, ground over the roof). A stair
        opening into a box asks none."""
        out = []
        for x, z in self._cols:
            r = self.roof_at(x, z)
            if r is None or (x % every and z % every):
                continue
            out.append((x, z, r + self.cover + 1, lambda h, x=x, z=z, r=r: (self.name, x, z, int(h - r))))
        return out

    def named(self):
        """Each opening as (name, kind, the cells the closure reading matches it by, what it leads to): a gate's or
        a door's cut, a void side's edge, a hole, a stair's way up into its box."""
        out = []
        cells = self.cells()
        for j, op in enumerate(self.openings):
            tag = f"{op['kind']} {j}"
            if op["kind"] == "void":
                edge = self.opening_cols(op)
                cs = {c for c in cells if (c[0], c[2]) in edge}
            else:
                cs = {c for c, p in cells.items() if p == tag}
            what = op.get("why") or {"gate": "the gate onto open ground", "door": f"the door to {op.get('to')}",
                                     "void": "the side open to the void",
                                     "hole": "the hole through the floor to the void"}[op["kind"]]
            out.append((f"{self.name}, {what}", op["kind"], cs, op.get("to")))
        if self.into:
            out.append((f"{self.name}, up through the floor of {self.into}", "into",
                        {c for c in cells if c[1] == self.top}, self.into))
        return out


# ---- readings on spaces --------------------------------------------------------------------------------------
def closure(solid, x0, z0, spaces, seam_z0=False):
    """Fire and Ice's closure reading on any volume: the sky's air (from the top, the bottom of the world and every
    side but a seam) flooded inward, and every place it meets a space's registered cells grouped and matched to the
    spaces' named openings, or reported as a LEAK. `solid[i, y, k]`; `spaces` HeldSpaces. A place where two spaces
    meet through a door is inside the underground, not an opening. Returns (lines, leaks)."""
    from scipy import ndimage as ndi
    nx, ny, nz = solid.shape
    lab, _n = ndi.label(~solid)
    faces = [lab[:, -1, :], lab[:, 0, :], lab[0], lab[-1], lab[:, :, -1]] + ([] if seam_z0 else [lab[:, :, 0]])
    seeds = set(np.unique(np.concatenate([f.ravel() for f in faces]))) - {0}
    sky = np.isin(lab, sorted(seeds))
    reg = np.zeros_like(solid)
    for sp in spaces:
        for x, y, z in sp.cells():
            i, k = x - x0, z - z0
            if 0 <= i < nx and 0 <= y < ny and 0 <= k < nz:
                reg[i, y, k] = True
    outside = sky & ~reg
    edge = np.zeros_like(solid)
    for ax in range(3):
        for sh in (1, -1):
            nb = np.roll(outside, sh, axis=ax)
            sl = [slice(None)] * 3
            sl[ax] = 0 if sh == 1 else -1
            nb[tuple(sl)] = not (ax == 2 and sh == 1 and seam_z0)   # past the volume is the sky, past a seam is not
            edge |= nb
    groups, ng = ndi.label(reg & sky & edge, structure=np.ones((3, 3, 3), bool))
    names = [n for sp in spaces for n in sp.named()]
    inner = {n for n, k, _c, to in names if k == "door" and to in {sp.name for sp in spaces}}
    lines, leaks, met = [], 0, set()
    for g in range(1, ng + 1):
        ii, yy, kk = np.nonzero(groups == g)
        cs = set(zip((ii + x0).tolist(), yy.tolist(), (kk + z0).tolist()))
        grown = {(x + a, y + b, z + c) for x, y, z in cs for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)}
        hit = [(n, k) for n, k, ncs, _to in names if grown & ncs]
        bb = f"x {ii.min() + x0}..{ii.max() + x0}, y {yy.min()}..{yy.max()}, z {kk.min() + z0}..{kk.max() + z0}"
        if hit:
            met |= {n for n, _k in hit}
            lines.append(f"  {'walkable' if hit[0][1] in WALKABLE else 'void    '} {len(cs):5d} cells, {bb}: "
                         + "; ".join(n for n, _k in hit))
        else:
            leaks += 1
            lines.append(f"  LEAK     {len(cs):5d} cells, {bb}")
    missing = [n for n, _k, _c, _to in names if n not in met and n not in inner]
    head = (f"closure: the sky reaches the spaces at {ng} places, {leaks} of them not a named opening (LEAK)"
            + (f"; named openings it never reaches: {missing}" if missing else "")
            + (f"; inside the underground (a door between two spaces): {sorted(inner)}" if inner else ""))
    return [head] + lines, leaks


def space_fill(solid, x0, z0, sp, carved=()):
    """A space's registered cells left solid, and its held cells left open (but those `carved` by another space:
    a door through a wall two spaces share)."""
    nx, ny, nz = solid.shape

    def at(c):
        i, k = c[0] - x0, c[2] - z0
        return bool(solid[i, c[1], k]) if 0 <= i < nx and 0 <= c[1] < ny and 0 <= k < nz else None
    return [c for c in sp.cells() if at(c)], [c for c in sp.held() if c not in carved and at(c) is False]


def space_cover(top, x0, z0, sp):
    """The ground over the roof block in every column of a space that has a roof, as ((x, z), blocks)."""
    out = []
    for x, z in sp.cols():
        r = sp.roof_at(x, z)
        if r is not None:
            out.append(((x, z), int(top[x - x0, z - z0]) - r))
    return out


def gate_ground(solid, x0, z0, sp, op):
    """A gate read as a door is: the solid cells in its cut a player's height over the floor, and how far the
    ground on its apron lies off the floor."""
    nx, ny, nz = solid.shape
    shut, off = [], []
    for x, z in sp.opening_cols(op):
        f = sp.floor_at(*sp.nearest(x, z))
        shut += [(x, y, z) for y in (f + 1, f + 2) if solid[x - x0, y, z - z0]]
    for x, z in sp.apron(op):
        f = sp.floor_at(*sp.nearest(x, z))
        i, k = x - x0, z - z0
        if 0 <= i < nx and 0 <= k < nz:
            col = solid[i, :f + 4, k]
            off.append((int(np.max(np.nonzero(col)[0])) if col.any() else -1) - f)
    return shut, off


def open_in(w, sp):
    """A space's cells made air again in a World (after a box is detailed over a stair's top). Returns how many."""
    from pgmvox.core.blocks import B
    n = 0
    for x, y, z in sp.cells():
        if w.inside(x, y, z) and w.id(x, y, z) != B.AIR:
            w.set(x, y, z, B.AIR)
            n += 1
    return n
