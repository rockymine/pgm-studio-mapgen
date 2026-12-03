"""Held volumes: space the land is built round rather than through, for any board that plans its ground.

    box = HeldBox(spec)                                   # a box from its plan (below)
    box.cols(), box.inner(), box.door_cols(d), box.apron(d)   # its footprint, inside, doors and door aprons
    box.rim()                                             # (x, z, y) where the ground meets each face, a block out
    box.roof_needs()                                      # (x, z, need, short) the cover over a buried roof asks
    add, short = cover_over(top, laid, height_at, needs, x0, z0)   # where the planned ground is short of a need
    door_shut(solid, x0, z0, box, door)                   # what shuts a door, `reach` deep in front of it
    detail(w, box)                                        # the box built by pgmvox's builders in a World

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
