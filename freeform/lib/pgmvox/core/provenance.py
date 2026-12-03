"""Three records a finished board keeps: who owns a column (`Provenance`, the studio's `WorldProvenance`,
`Anvil/WorldProvenance.cs`), how its top is textured (`PaintRecord`) and where players are meant to go
(`RouteRecord`). A later step changes only the blocks it owns.

    prov = Provenance.of_stages(cols, STAGE_ID, x0, z0)    # the stepwise stages: ground, a box or a space, a rock
    prov.claim(house_cells, STRUCTURE, "house", "smithy")    # a house claims its footprint and its roof over it
    paintable = prov.ground()                                # a path or a plaza paints only these columns
    prov.lines(painted=m["small"])                           # the check: painted columns under anything, must be 0
    prov.free(x, y, z, ("box", "keep"))                      # may that owner write this block (`volume.dress` asks)

**Composited in placement order.** The terrain claims every column it lays as `GROUND` first; every stamp that
follows claims its own columns over it, and a later claim always overwrites an earlier one. A box, a space's apron,
the monument and a dressing-placed house claim `STRUCTURE`, with an owner; a tree and a boulder claim `PROP`. The
final answer at a column is whichever pass claimed it last, as the studio reads it.

**A painted stroke claims nothing: it is a finish laid over ground.** So a path or a plaza is painted only where
the last claim is `GROUND`. A house wins over a path: a house sited across a painted column takes the column, and
the path ends at its wall (`docs/world-export/decoration.md`, strokes). What a route's claim holds against is the
props above it, which keep the standoffs `STANDOFF` names (`DR-ROAD`, `PlacedProp.RouteStandoff`).

**A claim holds a column from its base height up.** The studio's record is per column; the base is what lets a
building over a stair and the stair under it share a column. A box claims from its floor, a space's gate from the
gate's foot, a rock from the block over the ground it rests on. `free(x, y, z, owner)` is the one question a writer
asks before it lays a block: the column is unclaimed, the terrain's, the writer's own, or claimed only above `y`.
"""
from __future__ import annotations

import numpy as np

GROUND, STRUCTURE, MADE, PROP = 0, 1, 2, 3
NONE = 255
PASS_NAMES = {GROUND: "Ground", STRUCTURE: "Structure", MADE: "Made", PROP: "Prop", NONE: "unclaimed"}
STANDOFF = {"tree": 3, "boulder": 2}             # blocks of clear ground a prop keeps from a claiming route (DR-ROAD)
VOLUME = ("tree", "boulder")                     # props that stand as a volume of their own (PropVolumeAt)


class Provenance:
    """A pass and an owner a column, (sx, sz), for the world whose corner is (x0, z0). An owner is (kind, name),
    numbered in the order first claimed; -1 is no owner (the terrain, or a claim that identified nothing)."""

    def __init__(self, sx, sz, x0=0, z0=0):
        self.x0, self.z0 = x0, z0
        self.passes = np.full((sx, sz), NONE, np.uint8)
        self.owner = np.full((sx, sz), -1, np.int32)
        self.base = np.zeros((sx, sz), np.int32)
        self.owners = []

    @classmethod
    def of_world(cls, w):
        """An empty record the size of a World, its corner at the world's."""
        return cls(w.sx, w.sz, x0=w.x0, z0=w.z0)

    def _id(self, kind, name):
        if kind is None:
            return -1
        key = (kind, name)
        if key not in self.owners:
            self.owners.append(key)
        return self.owners.index(key)

    def claim(self, mask, pass_, kind=None, name=None, base=0):
        """Claim every column of a mask (sx, sz) for a pass, owned by (kind, name), from height `base` up (a number
        or an (sx, sz) array). Returns the columns claimed."""
        mask = np.asarray(mask, bool)
        self.passes[mask] = pass_
        self.owner[mask] = self._id(kind, name)
        self.base[mask] = base[mask] if isinstance(base, np.ndarray) else base
        return int(mask.sum())

    def claim_cells(self, cells, pass_, kind=None, name=None, base=0):
        """Claim world columns [(x, z), ...]; those outside the record are skipped."""
        m = np.zeros(self.passes.shape, bool)
        for x, z in cells:
            i, k = int(x) - self.x0, int(z) - self.z0
            if 0 <= i < m.shape[0] and 0 <= k < m.shape[1]:
                m[i, k] = True
        return self.claim(m, pass_, kind, name, base)

    def claim_rect(self, x0, z0, x1, z1, pass_, kind=None, name=None, base=0):
        """Claim an inclusive rectangle of world columns, the shape almost every stamp's footprint is."""
        m = np.zeros(self.passes.shape, bool)
        m[max(x0 - self.x0, 0):max(x1 - self.x0 + 1, 0), max(z0 - self.z0, 0):max(z1 - self.z0 + 1, 0)] = True
        return self.claim(m, pass_, kind, name, base)

    def pass_at(self, x, z):
        return int(self.passes[x - self.x0, z - self.z0])

    def owner_at(self, x, z):
        j = int(self.owner[x - self.x0, z - self.z0])
        return self.owners[j] if j >= 0 else None

    def holder(self, x, z):
        """(pass, owner, base) of a world column, or None when it is unclaimed or outside the record."""
        i, k = x - self.x0, z - self.z0
        if not (0 <= i < self.passes.shape[0] and 0 <= k < self.passes.shape[1]) or self.passes[i, k] == NONE:
            return None
        j = int(self.owner[i, k])
        return int(self.passes[i, k]), (self.owners[j] if j >= 0 else None), int(self.base[i, k])

    def free(self, x, y, z, owner, share=()):
        """May `owner` ((kind, name)) write block (x, y, z): its column is unclaimed, the terrain's, the owner's
        own, held by an owner in `share` (an owner (kind, name), or a kind for every owner of it), or claimed only
        from above y. Every write `volume.dress` makes asks this first."""
        h = self.holder(x, z)
        return h is None or h[0] == GROUND or h[1] == owner or y < h[2] or \
            (h[1] is not None and (h[1] in share or h[1][0] in share))

    def mask(self, pass_=STRUCTURE, owner=None):
        """The columns whose last claim is in a pass (by one owner, (kind, name), if given), in World order."""
        m = self.passes == pass_
        if owner is None:
            return m
        return m & (self.owner == self.owners.index(owner)) if owner in self.owners else np.zeros_like(m)

    def ground(self):
        """The columns whose last claim is the terrain's: the only ones a path, a plaza or a paint may finish."""
        return self.passes == GROUND

    def of_kind(self, *kinds):
        ids = [j for j, (k, _n) in enumerate(self.owners) if k in kinds]
        return np.isin(self.owner, ids) if ids else np.zeros(self.passes.shape, bool)

    def prop_volume(self):
        """Columns a tree or a boulder claimed last: what stands over the ground there is the prop's."""
        return (self.passes == PROP) & self.of_kind(*VOLUME)

    def taken(self):
        """Columns some stamp holds: a structure, a made thing or a prop that stands as a volume."""
        return np.isin(self.passes, (STRUCTURE, MADE)) | self.prop_volume()

    @classmethod
    def of_stages(cls, c, stage_id, x0=0, z0=0, structure=("box", "space", "stair")):
        """The record a stepwise board's stages already hold: every column with ground claimed `GROUND`, a column
        whose top a box, a space (a gate's apron) or a stair placed claimed `STRUCTURE` by that stage from its top,
        and a column with a rock over its ground claimed `PROP` by a boulder from the block over the ground.
        `c` is `scenery.finish.columns`' dict."""
        p = cls(*c["has"].shape, x0=x0, z0=z0)
        p.claim(c["has"], GROUND)
        top = np.asarray(c["top"], np.int32)
        for s in structure:
            if s in stage_id:
                p.claim(c["has"] & (c["top_stage"] == stage_id[s]), STRUCTURE, s, s, base=top)
        p.claim(c["rocky"], PROP, "boulder", "rocks", base=top + 1)
        return p

    def counts(self):
        return {PASS_NAMES[v]: int((self.passes == v).sum()) for v in np.unique(self.passes)}

    def lines(self, painted=None, label="painted or paved columns"):
        """The record's report and its check: each pass's columns, and how many `painted` columns (a mask) lie
        under or inside a structure, a made thing, a tree or a boulder. That count is 0 on a board finished in
        order."""
        out = ["provenance (last claim a column): " + ", ".join(f"{k} {v}" for k, v in self.counts().items())]
        by = {}
        for j, (k, _n) in enumerate(self.owners):
            by[k] = by.get(k, 0) + int((self.owner == j).sum())
        if by:
            out.append("  claimed by kind: " + ", ".join(f"{k} {v}" for k, v in by.items()))
        if painted is not None:
            bad = np.asarray(painted, bool) & self.taken()
            where = [(int(i) + self.x0, int(k) + self.z0) for i, k in np.argwhere(bad)[:6]]
            out.append(f"  {label} under or inside a building, a box, a rock or a tree: {int(bad.sum())}"
                       + (f" {where}" if where else ""))
        return out


PAINT_KINDS = ("finish", "noise", "brush", "path")


class PaintRecord:
    """How each column's top was textured, last: a kind and a name a column. Painting claims nothing (a stroke's
    `claimsGround` is off by default); this record only says what the texture is. The kinds are the studio's four
    ways of painting a surface: `finish`, the overall finish by slope angle (the name is the band); `noise`, a mask
    over the whole surface; `brush`, a shape that marks a section (a worn patch, a plaza, a splotch: "a splotch is
    a shape"); `path`, painted like a brush and marked as a path, its name the route's."""

    def __init__(self, sx, sz, x0=0, z0=0):
        self.x0, self.z0 = x0, z0
        self.kind = np.full((sx, sz), -1, np.int8)
        self.name = np.full((sx, sz), -1, np.int32)
        self.names = []

    def paint(self, mask, kind, name):
        mask = np.asarray(mask, bool)
        if name not in self.names:
            self.names.append(name)
        self.kind[mask] = PAINT_KINDS.index(kind)
        self.name[mask] = self.names.index(name)
        return int(mask.sum())

    def of(self, kind, name=None):
        m = self.kind == PAINT_KINDS.index(kind)
        if name is not None:
            m &= self.name == (self.names.index(name) if name in self.names else -2)
        return m

    def lines(self):
        out = []
        for j, kd in enumerate(PAINT_KINDS):
            sel = self.kind == j
            if sel.any():
                by = {self.names[n]: int((sel & (self.name == n)).sum()) for n in np.unique(self.name[sel])}
                out.append(f"  {kd}: " + ", ".join(f"{k} {v}" for k, v in by.items()))
        return ["paint record (how each column's top is textured):"] + out


class RouteRecord:
    """Where players are meant to go: every route by name, as found or planned, with its cells. Not a claim and
    not a texture. A surface route is a path the network found or the board's road; an underground one is a cave
    passage's course or a space's walk line, carved rather than painted, so one route graph holds both. A route
    whose `claims_ground` is set (a road, the network's paths) holds the props off it by their standoffs
    (`DR-ROAD`: a trunk 3, a boulder 2); readings, standoffs and later passes consult this record."""

    def __init__(self, sx, sz, x0=0, z0=0):
        self.x0, self.z0, self.shape = x0, z0, (sx, sz)
        self.routes = {}

    def add(self, name, cells, kind="surface", width=1, claims_ground=True, line=None, ends=None, **info):
        """A route: its columns (x, z) or blocks (x, y, z), its kind ("surface" or "underground"), and what is
        known of it (its found line, the places it joins; an underground route's `form`, hall, lane, stair or cave,
        and the routes it `links` to)."""
        self.routes[name] = dict(cells=[tuple(int(v) for v in c) for c in cells], kind=kind, width=width,
                                 claims_ground=claims_ground, line=line, ends=ends, **info)
        return self.routes[name]

    def add_mask(self, name, mask, **kw):
        ii, kk = np.nonzero(mask)
        return self.add(name, list(zip((ii + self.x0).tolist(), (kk + self.z0).tolist())), **kw)

    def mask(self, kind=None, claims_ground=None):
        m = np.zeros(self.shape, bool)
        for r in self.routes.values():
            if (kind is None or r["kind"] == kind) and (claims_ground is None or r["claims_ground"] == claims_ground):
                for c in r["cells"]:
                    x, z = c[0], c[-1]
                    i, k = x - self.x0, z - self.z0
                    if 0 <= i < m.shape[0] and 0 <= k < m.shape[1]:
                        m[i, k] = True
        return m

    def standoff(self, kind):
        """Where a prop of `kind` may not rest: nearer a claiming surface route than its standoff."""
        return route_standoff(self.mask("surface", True), kind)

    def lines(self, prov=None):
        out = [f"route record: {len(self.routes)} routes, " + ", ".join(
            f"{k} {sum(1 for r in self.routes.values() if r['kind'] == k)}" for k in ("surface", "underground"))]
        for nm, r in self.routes.items():
            form = f" {r['form']}" if r.get("form") else ""
            out.append(f"  {nm} ({r['kind']}{form}{', claims ground' if r['claims_ground'] else ''}): "
                       f"{len(r['cells'])} cells" + (f", {r['length']:.0f} blocks" if r.get("length") else "")
                       + (f", steepest step {r['steepest']}" if r.get("steepest") is not None else "")
                       + (f", links {', '.join(r['links'])}" if r.get("links") else ""))
        if prov is not None:
            for kd in STANDOFF:
                props = (prov.passes == PROP) & prov.of_kind(kd)
                near = self.standoff(kd) & props
                by = []
                for nm, r in self.routes.items():
                    if r["kind"] == "surface" and r["claims_ground"]:
                        one = RouteRecord(*self.shape, x0=self.x0, z0=self.z0)
                        one.routes[nm] = r
                        n = int((one.standoff(kd) & props).sum())
                        if n:
                            by.append(f"{nm} {n}")
                out.append(f"  {kd} columns nearer a claiming route than {STANDOFF[kd]} (DR-ROAD): {int(near.sum())}"
                           + (f" (by {', '.join(by)})" if by else ""))
        return out


def route_standoff(route, kind):
    """The columns a prop of `kind` may not rest on near a claiming route (a mask): nearer than its standoff in
    Chebyshev distance, as `GroundClaims.NearerThan` measures it."""
    from scipy import ndimage as ndi
    n = STANDOFF.get(kind, 0)
    route = np.asarray(route, bool)
    if not n or not route.any():
        return route.copy()
    return ndi.binary_dilation(route, structure=np.ones((3, 3), bool), iterations=n - 1) | route \
        if n > 1 else route.copy()


__all__ = ["GROUND", "STRUCTURE", "MADE", "PROP", "NONE", "PASS_NAMES", "STANDOFF", "Provenance", "PaintRecord", "RouteRecord",
           "route_standoff"]
