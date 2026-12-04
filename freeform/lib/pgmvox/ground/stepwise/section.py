"""An underground section as a system: only the floor is drawn, and the void, the fill, the bedrock, the roof, the
lips and the structural outline are derived from it, outward.

    sec = Section(plan, x0, z0, nx, nz)       # the masks, in a drawn half's columns
    sec.lay_floor(V, st, extra)               # then lay_void, lay_bands, lay_roof, lay_room, lay_flights, lay_outside

**The plan states the floor and the few decisions the floor cannot.** Every floor piece is a rectangle with its
surface height, flat or stepped along one axis (`{"along": "z", "from": 20, "y": 14, "step": -1, "deep": 2}` falls
a block every two rows from row 20), and a kind: `run` and `landing` are the floor the void follows, `cross` is floor
laid over the void, `flight` is an entry's stair. Beside them the plan names the void that is added (the wide gap
beside the attackers' flight), the void that is held back (none across an entry, none on the edge side of the
attackers' flight), the openings in the edge-side wall, the band's extent along each entry (`keep`), the bedrock
cores of the pillars between openings, the room at the run's end and its door, and the lips.

**The bands are grown, not placed.** Void `void` blocks round the inside floor (square distance), fill `fill`
round floor and void, bedrock `bed` round the fill, each cut to `keep`, so a band turns once where the floor turns
once. The end wall across the run's end is the same two bands, lining then bedrock, across the band's span.

**The roof spans the band across the run's axis in every row, so it leaves no bay.** The structural outline is that
roof with its notches on the edge side pushed out to the edge: a few straight faces the ground is shaped against.

**The ground over the roof is the land's own.** The outline stands solid up to the land the build laid over it,
never under the roof's cover, and a block or two proud over the north face's edge; where the land beside a hidden
face comes to it lower, it meets the face as a steep, irregular cut.

**A column of the section is one of five things, and its blocks follow from which.** Floor stands solid from the
bottom to its surface with the hall's air over it to the roof's underside; void is air from the bottom to the
roof's underside; fill is stone and bedrock is bedrock from the bottom to the roof; the roof is bedrock one block
thick with `cover` blocks of ground over it. Outside the roof a flight is cut open to the sky.
"""
from __future__ import annotations

import numpy as np

from pgmvox.ground import arceon as A

from .board import STAGE_ID

BEDROCK = 1                                  # the extra layer's code for a bedrock block


class Section:
    def __init__(self, plan, x0, z0, nx, nz):
        self.p = plan
        self.x0, self.z0, self.nx, self.nz = x0, z0, nx, nz
        self.roof_y = int(plan["roof"])
        self.cover = int(plan.get("cover", 2))
        self._derive()

    # ---- the masks ---------------------------------------------------------------------------------------------
    def M(self, r):
        """A rectangle {x: (x0, x1), z: (z0, z1)} (inclusive, clipped) as a column mask."""
        m = np.zeros((self.nx, self.nz), bool)
        (a, b), (c, d) = r["x"], r["z"]
        a, b = max(a, self.x0) - self.x0, min(b, self.x0 + self.nx - 1) - self.x0
        c, d = max(c, self.z0) - self.z0, min(d, self.z0 + self.nz - 1) - self.z0
        if a <= b and c <= d:
            m[a:b + 1, c:d + 1] = True
        return m

    def _any(self, rects):
        m = np.zeros((self.nx, self.nz), bool)
        for r in rects:
            m |= self.M(r)
        return m

    @staticmethod
    def grow(m, n):
        """The columns within square distance n of a mask."""
        from scipy import ndimage as ndi
        return ndi.binary_dilation(m, structure=np.ones((3, 3), bool), iterations=n) if n else m.copy()

    def _height(self, piece):
        """A floor piece's surface height over its columns (NaN elsewhere)."""
        h = np.full((self.nx, self.nz), np.nan)
        m = self.M(piece)
        y = piece["y"]
        if isinstance(y, dict):
            I, K = np.meshgrid(np.arange(self.nx) + self.x0, np.arange(self.nz) + self.z0, indexing="ij")
            u = (I if y["along"] == "x" else K) - y["from"]
            if y.get("sign", 1) < 0:
                u = -u
            v = y["y"] + y["step"] * np.maximum(u, 0) // y.get("deep", 1)
            if "until" in y:
                v = np.where(u > y["until"], y["y"] + y["step"] * (y["until"] // y.get("deep", 1)), v)
            if "lo" in y:
                v = np.maximum(v, y["lo"])
            if "hi" in y:
                v = np.minimum(v, y["hi"])
            h[m] = v[m]
        else:
            h[m] = y
        return h

    def _derive(self):
        p = self.p
        self.H = np.full((self.nx, self.nz), np.nan)
        self.kind = {}
        for piece in p["floor"]:
            h = self._height(piece)
            ok = ~np.isnan(h)
            self.H[ok] = h[ok]
            self.kind.setdefault(piece["kind"], np.zeros((self.nx, self.nz), bool))
            self.kind[piece["kind"]] |= ok
        nothing = np.zeros((self.nx, self.nz), bool)
        self.floor = ~np.isnan(self.H)
        self.flight = self.kind.get("flight", nothing)
        inside = self.kind.get("run", nothing) | self.kind.get("landing", nothing)
        void = self.grow(inside, p["void"]) & ~self.floor & ~self._any(p.get("no_void", []))
        void |= self._any(p.get("void_add", []))
        self.openings = self._any(p.get("openings", []))
        void = (void | self.openings) & ~self.floor
        self.void = void
        shape = self.floor | void
        keep = self._any(p["keep"]) & ~self._any(p.get("keep_not", []))
        nf, nb = p["fill"], p["bed"]
        self.fill = self.grow(shape, nf) & ~shape & keep
        self.bed = self.grow(shape, nf + nb) & ~self.grow(shape, nf) & ~shape & keep
        self.bed |= self._any(p.get("cores", []))
        self.fill &= ~self.bed
        # the end wall across the run's end: lining, then bedrock, over the band's span at the run's last row or
        # column; the door runs along z when it is as wide as the room in x, along x otherwise
        R = p["room"]
        self.room = self.M(R)
        self.door = self.M(R["door"])
        along = "z" if tuple(R["door"]["x"]) == tuple(R["x"]) else "x"
        across = "x" if along == "z" else "z"
        e0, e1 = R["door"][along]
        after = R[along][0] > e1                             # the room lies past the door's far side
        outer, inner = (e0 - 1, e1) if after else (e1 + 1, e0)
        o0 = self.x0 if along == "x" else self.z0
        a0 = self.z0 if along == "x" else self.x0
        rim = (shape | self.fill | self.bed) & self.grow(inside | (void & ~self.openings), nf + nb)  # the run's own band
        last = rim[outer - o0, :] if along == "x" else rim[:, outer - o0]
        lo = hi = (R["door"][across][0] + R["door"][across][1]) // 2 - a0   # the band's stretch through the door
        while lo > 0 and last[lo - 1]:
            lo -= 1
        while hi < len(last) - 1 and last[hi + 1]:
            hi += 1
        span = {across: (lo + a0, hi + a0), along: (e0, e1)}
        self.end_bed = (self.M(dict(span, **{along: (inner, inner)})) | self.M(dict(span, **{across: (span[across][0],) * 2}))
                        | self.M(dict(span, **{across: (span[across][1],) * 2}))) & ~self.door
        self.end_fill = self.M(span) & ~self.end_bed & ~self.door
        self.room_bed = self.grow(self.room, 1) & ~self.room & ~self.door & ~self.M(span)
        # the roof: the band's span across the run's axis in every row, and the outline with its notches pushed out
        band = (shape | self.fill | self.bed | self.end_bed | self.end_fill | self.door) & (keep | self.M(span))
        self.band = band
        self.roofed = np.zeros_like(band)
        rows = [k for k in range(self.nz) if band[:, k].any()]
        lo = {k: int(np.nonzero(band[:, k])[0].min()) for k in rows}
        hi = {k: int(np.nonzero(band[:, k])[0].max()) for k in rows}
        for k in rows:
            self.roofed[lo[k]:hi[k] + 1, k] = True
        notch = nf + nb + 1                                  # a notch no deeper than the wall is pushed out, again
        a, b = dict(lo), dict(hi)                            # and again until no face moves
        while True:
            a2 = {k: min(v for v in a.values() if v <= a[k] and a[k] - v <= notch) for k in rows}
            b2 = {k: max(v for v in b.values() if v >= b[k] and v - b[k] <= notch) for k in rows}
            if a2 == a and b2 == b:
                break
            a, b = a2, b2
        self.outline = np.zeros_like(band)
        for k in rows:
            self.outline[a[k]:b[k] + 1, k] = True
        self.lips = [self.M(r) for r in p.get("lips", [])]

    def xz(self, m):
        """A mask's columns as (x, z)."""
        return [(int(i) + self.x0, int(k) + self.z0) for i, k in np.argwhere(m)]

    def parts(self, ny):
        """Each block of the section by what it is, for the pictures: 1 floor, 2 fill, 3 the roof's cover, 4 a lip,
        5 the room's floor, 6 a cheek wall; 0 elsewhere. An (nx, ny, nz) array over the drawn half."""
        out = np.zeros((self.nx, ny, self.nz), np.uint8)
        for i, k in np.argwhere(self.floor & ~self.flight):
            out[i, :int(self.H[i, k]) + 1, k] = 1
        for m in (self.fill, self.end_fill):
            out[:, :self.roof_y, :][np.broadcast_to(m[:, None, :], (self.nx, self.roof_y, self.nz))] = 2
        out[:, self.roof_y + 1:self.roof_y + self.cover + 1, :][np.broadcast_to(
            self.roofed[:, None, :], (self.nx, self.cover, self.nz))] = 3
        for c in self.p.get("cheeks", []):
            for i, k in np.argwhere(self.M(c)):
                out[i, :self.cheek_top(c, i + self.x0, k + self.z0) + 1, k] = 6
        n = self.p.get("lip", 3)
        for lip in self.lips:
            out[:, self.roof_y - n:self.roof_y, :][np.broadcast_to(lip[:, None, :], (self.nx, n, self.nz))] = 4
        f = self.p["room"]["floor"]
        out[:, :f + 1, :][np.broadcast_to((self.room | self.door)[:, None, :], (self.nx, f + 1, self.nz))] = 5
        return out

    # ---- the blocks ----------------------------------------------------------------------------------------------
    def _set(self, V, st, i, k, lo, hi, solid, stage="space"):
        if hi < lo:
            return
        V.a[i, lo:hi + 1, k] = A.TERRAIN if solid else A.AIR
        st[i, lo:hi + 1, k] = STAGE_ID[stage] if solid else 0

    def lay_floor(self, V, st, extra):
        """The block the outline stands for, solid from the bottom up to the land the build laid over it and never
        under the roof's cover (`ground`, the least height of the ground over the roof); along the north face (the
        rows the plan names `proud`) its `over` blocks more (1 unless stated) and at random one beyond, so the ground
        stands proud over the face's edge. Then the
        floor of the run, the landing and the crossing with the hall's air over it to the roof's underside. Returns
        (floor columns, least and most ground height over the outline)."""
        least = int(self.p.get("ground", self.roof_y + self.cover))
        top = V.top()
        over = np.zeros((self.nx, self.nz), int)
        for r in self.p.get("proud", []):
            over[self.M(r)] = np.maximum(over[self.M(r)], int(r.get("over", 1)))
        rng = np.random.default_rng(self.p.get("seed", 9))
        for i, k in np.argwhere(self.outline):
            y = max(int(top[i, k]), least)
            if over[i, k]:
                y = max(y, least + int(over[i, k]) + int(rng.integers(0, 2)))
            self._set(V, st, i, k, 0, y, True, "mesh")
            self._set(V, st, i, k, y + 1, V.ny - 1, False)
        m = self.floor & ~self.flight & self.roofed
        for i, k in np.argwhere(m):
            self._set(V, st, i, k, int(self.H[i, k]) + 1, self.roof_y - 1, False)
        g = V.top()[self.outline]
        return int(m.sum()), int(g.min()), int(g.max())

    def lay_void(self, V, st, extra):
        """The void: air from the bottom to the roof's underside under the roof, and to the sky outside it."""
        for i, k in np.argwhere(self.void):
            hi = self.roof_y - 1 if self.roofed[i, k] else V.ny - 1
            self._set(V, st, i, k, 0, hi, False)
        return int(self.void.sum())

    def lay_bands(self, V, st, extra):
        """The fill stone and the bedrock band from the bottom to the roof's underside."""
        for i, k in np.argwhere(self.fill | self.bed):
            self._set(V, st, i, k, 0, self.roof_y - 1, True)
        for i, k in np.argwhere(self.bed):
            extra[i, 1:self.roof_y, k] = BEDROCK
        return int(self.fill.sum()), int(self.bed.sum())

    def lay_roof(self, V, st, extra):
        """The roof bedrock over every roofed column, its cover, and the lip over each entry hung from it."""
        for i, k in np.argwhere(self.roofed):
            self._set(V, st, i, k, self.roof_y, self.roof_y + self.cover, True)
            extra[i, self.roof_y, k] = BEDROCK
        n = self.p.get("lip", 3)
        for lip in self.lips:
            for i, k in np.argwhere(lip):
                self._set(V, st, i, k, self.roof_y - n, self.roof_y - 1, True)
        return int(self.roofed.sum())

    def lay_room(self, V, st, extra):
        """The room at the run's end: its floor, its air, its own bedrock box and roof, the end wall's lining and
        bedrock, the door cut through it."""
        R = self.p["room"]
        f, clear = R["floor"], R["clear"]
        roof = f + clear + 1
        for i, k in np.argwhere(self.end_fill | self.end_bed):
            self._set(V, st, i, k, 0, self.roof_y - 1, True)
        for i, k in np.argwhere(self.end_bed):
            extra[i, 1:self.roof_y, k] = BEDROCK
        for i, k in np.argwhere(self.room | self.room_bed | self.door):
            col = V.a[i, :, k]
            want = max(roof + self.cover, int(np.nonzero(col != A.AIR)[0].max()) if (col != A.AIR).any() else 0)
            self._set(V, st, i, k, 0, want, True)
        for i, k in np.argwhere(self.room_bed):
            extra[i, 1:roof + 1, k] = BEDROCK
        for i, k in np.argwhere(self.room):
            self._set(V, st, i, k, f + 1, roof - 1, False)
            extra[i, roof, k] = BEDROCK
        for i, k in np.argwhere(self.door):
            self._set(V, st, i, k, f + 1, f + clear, False)
        return int(self.room.sum())

    def lay_flights(self, V, st, extra, more=()):
        """Each flight solid from the bottom to its step, air over it: to the roof's underside under the roof, to
        the sky outside it. `more` are flights outside the section (a ramp between two outside levels) as
        (mask, heights). Returns the flight columns."""
        n = 0
        for m, H in [(self.flight, self.H)] + list(more):
            for i, k in np.argwhere(m):
                y = int(H[i, k])
                self._set(V, st, i, k, 0, y, True, "stair")
                hi = self.roof_y - 1 if self.roofed[i, k] else V.ny - 1
                self._set(V, st, i, k, y + 1, hi, False)
                n += 1
        for lip in self.lips:                                # a lip hangs over the flight it closes
            for i, k in np.argwhere(lip):
                self._set(V, st, i, k, self.roof_y - self.p.get("lip", 3), self.roof_y - 1, True)
        return n

    def cheek_top(self, c, x, z):
        """A cheek wall's top over column (x, z): a line from the face's height at the face to the head's."""
        u = x if c["along"] == "x" else z
        t = (u - c["face"]) / (c["head"] - c["face"])
        return int(round(c["face_y"] + t * (c["head_y"] - c["face_y"])))

    def cheeks(self):
        m = np.zeros((self.nx, self.nz), bool)
        for c in self.p.get("cheeks", []):
            m |= self.M(c)
        return m

    def lay_outside(self, V, st, extra, zone, protect):
        """The cheek walls, and the ground outside the outline where it meets a hidden face. A cheek wall (a
        rectangle beside a flight outside the building, its axis, the face's and the head's coordinate and height)
        stands solid up to a line cut from the face's height to the head's. Where the land in `zone` comes to the
        face lower than the face's top, the column against the face is raised to it and the next to a few blocks
        under it, irregularly, so the land meets the face as a steep cut and not a slope. Protected columns (a flat,
        a road, a path, a flight, a void) are left as they are. Returns (blocks laid, cheek columns)."""
        from scipy import ndimage as ndi
        nc = 0
        for c in self.p.get("cheeks", []):
            for i, k in np.argwhere(self.M(c)):
                y = self.cheek_top(c, i + self.x0, k + self.z0)
                self._set(V, st, i, k, 0, y, True, "box")
                self._set(V, st, i, k, y + 1, V.ny - 1, False)
                nc += 1
        protect = protect | self.cheeks()
        face = int(self.p.get("ground", self.roof_y + self.cover)) + 1
        rng = np.random.default_rng(self.p.get("seed", 9) + 1)
        top = V.top()
        d = ndi.distance_transform_cdt(~self.outline, metric="chessboard")
        laid = 0
        for i, k in np.argwhere(zone & ~self.outline & ~protect & (top >= 1) & (d <= 2)):
            want = face - int(rng.integers(0, 2)) if d[i, k] == 1 else face - 3 - int(rng.integers(0, 3))
            if want > top[i, k]:
                self._set(V, st, i, k, int(top[i, k]), want, True, "mesh")
                laid += int(want - top[i, k])
        return laid, nc

    def break_runs(self, V, st, protect, leave_out=None, reach=12, longest=3, passes=8):
        """The land within `reach` of the outline left with no run of more than `longest` one-block steps in a row
        along x or z: in such a run every third column takes the next one's height, so an even slope becomes an
        uneven one with the same fall (the nearest column of the run that may change, when that one may not).
        Protected columns are left as they are but counted in a run; `leave_out` columns (flights, a ramp, cheek
        walls) are neither; the ground over the roof never goes under its cover. Returns (columns changed, the
        longest run left)."""
        from scipy import ndimage as ndi
        least = int(self.p.get("ground", self.roof_y + self.cover))
        near = ndi.distance_transform_cdt(~self.outline, metric="chessboard") <= reach
        if leave_out is None:
            leave_out = np.zeros_like(near)
        changed = 0

        def runs(h, ok):
            out = []
            for axis in (0, 1):
                H, N = (h, ok) if axis == 0 else (h.T, ok.T)
                for j in range(H.shape[1]):
                    i = 1
                    while i < H.shape[0]:
                        d = int(H[i, j] - H[i - 1, j])
                        if N[i, j] and N[i - 1, j] and abs(d) == 1:
                            s0 = i - 1
                            while i < H.shape[0] and N[i, j] and N[i - 1, j] and H[i, j] - H[i - 1, j] == d:
                                i += 1
                            out.append((i - 1 - s0, axis, j, s0))
                        else:
                            i += 1
            return out
        for _ in range(passes):
            h = V.top()
            ok = near & ~leave_out & (h >= 1)
            long = [r for r in runs(h, ok) if r[0] > longest]
            if not long:
                break
            for n, axis, j, s0 in long:
                for t0 in range(s0 + 2, s0 + n, 3):
                    free = [t for t in (t0, t0 - 1, t0 + 1) if s0 < t < s0 + n
                            and not (protect[t, j] if axis == 0 else protect[j, t])]
                    if not free:
                        continue
                    t = free[0]
                    i, k = (t, j) if axis == 0 else (j, t)
                    i2, k2 = (t + 1, j) if axis == 0 else (j, t + 1)
                    y, y2 = int(V.top()[i, k]), int(V.top()[i2, k2])
                    if self.outline[i, k] and y2 < least:
                        continue
                    if y2 > y:
                        self._set(V, st, i, k, y + 1, y2, True, "mesh")
                    elif y2 < y:
                        self._set(V, st, i, k, y2 + 1, y, False)
                    changed += 1
        h = V.top()
        ok = near & ~leave_out & (h >= 1)
        return changed, max([r[0] for r in runs(h, ok)], default=0)
