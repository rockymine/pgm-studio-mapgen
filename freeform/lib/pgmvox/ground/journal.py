"""Every operation on a heightfield returns a diff, the way the build server's recorder logs every edit.

    from pgmvox.ground.journal import Journal
    J = Journal(X, Z)
    H = J.step("back peak", H, L.spire(H, X, Z, ...))
    H = J.step("main road", H, L.grade(H, X, Z, ...)[0], intent="road")
    print(J.report())            # one row per operation
    J.faults(allowed=("cliff", "peak"))   # steep ground made by an operation whose intent is not steepness

A map is a sequence of commands, and each command is judged on what it changed, not only on the board at the
end. A row says how many columns the step raised and cut, by how much at most, where (its box), and how many
columns it turned steep that were not steep before. Each step states an `intent`: a step meant to make steep
ground (a cliff, a peak, a boulder) may; a step that is not (a road, a river, a level) and still leaves new
steep ground has cut a face nobody asked for, and `faults` lists it with where.
"""
from dataclasses import dataclass, field

import numpy as np

from pgmvox.surface.terrain import slope_deg

STEEP = 55          # degrees: past this a column is a face, as `lay` paints it rock


@dataclass
class Diff:
    name: str
    intent: str
    raised: int                 # columns lifted
    cut: int                    # columns lowered
    up: float                   # the most any column rose
    down: float                 # the most any column fell
    volume_up: float
    volume_down: float
    box: tuple | None           # (x0, z0, x1, z1) of the changed columns, world
    new_steep: int              # columns past STEEP after the step that were not before
    steep_box: tuple | None
    steep_cells: np.ndarray = field(repr=False, default=None)


class Journal:
    def __init__(self, X, Z, mask=None, steep=STEEP):
        self.X, self.Z, self.mask, self.steep = X, Z, mask, steep
        self.rows = []

    def _box(self, m):
        if not m.any():
            return None
        return (int(self.X[m].min()), int(self.Z[m].min()), int(self.X[m].max()), int(self.Z[m].max()))

    def step(self, name, before, after, intent="shape"):
        """Record one operation and return its result, so it wraps a call in place."""
        b, a = np.round(np.asarray(before, float)), np.round(np.asarray(after, float))
        d = a - b
        if self.mask is not None:
            d = np.where(self.mask, d, 0)
        up, dn = d > 0, d < 0
        sb, sa = slope_deg(b), slope_deg(a)
        new = (sa > self.steep) & (sb <= self.steep)
        if self.mask is not None:
            new &= self.mask
        self.rows.append(Diff(name, intent, int(up.sum()), int(dn.sum()), float(d.max(initial=0)),
                              float(-d.min(initial=0)), float(d[up].sum()), float(-d[dn].sum()),
                              self._box(up | dn), int(new.sum()), self._box(new), new))
        return after

    def report(self):
        head = f"{'step':<22}{'intent':<9}{'raised':>7}{'cut':>6}{'max+':>6}{'max-':>6}{'new steep':>10}  box"
        lines = [head]
        for r in self.rows:
            lines.append(f"{r.name:<22}{r.intent:<9}{r.raised:>7}{r.cut:>6}{r.up:>6.0f}{r.down:>6.0f}"
                         f"{r.new_steep:>10}  {r.box}")
        return "\n".join(lines)

    def faults(self, allowed=("cliff", "peak", "boulder")):
        """The steps that made steep ground without meaning to: [(name, count, box)]."""
        return [(r.name, r.new_steep, r.steep_box) for r in self.rows
                if r.new_steep and r.intent not in allowed]
