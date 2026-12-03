"""The studio's layout rules on objectives, read on a built world: GO1-GO4 for monuments (DTM) and WL7, WL13 and
WL19 for wools (CTW), each a walking distance taken with `read.walk.walk` from the objectives `play.objectives`
holds. Any board that ends in a pgmvox World with its `Objectives` stamped can be read this way.

    r = Reader(w, O, crossing=[(x, y, z), ...])   # the walk from every spawn and objective, once
    r.dtm()  r.ctw()                           # one line a rule: the distances, the band, whether it holds
    r.to(o, (x, y, z))                         # moves from an objective to a place: a hall's floor, a stair's top
    monument_room(w, d)                        # a monument's float and what stands within 4 of it

**The bands are the studio's, cited, not tuned here.** They are the summaries of the rules in pgm-studio
`src/PgmStudio.Domain/LayoutRules.cs` (line of each constant in `RULES`). The studio measures on its plan's walk
graph; this reads moves on blocks (`walk`: a step a move, a jump as many moves as blocks it crosses), so a number
near a band's end is near it, not across it.
"""
from __future__ import annotations

import numpy as np

from pgmvox.core.blocks import B
from pgmvox.play.objectives import Destroyable, Spawn, Wool, float_problems
from pgmvox.read.walk import MoveRules, nearest, standing, walk

# rule: (what, low, high, LayoutRules.cs line of its constant)
RULES = {
    "GO1": ("monument to the nearest enemy spawn over to its own nearest spawn", 3.0, 4.0, 325),
    "GO2": ("between two monuments of one team", 35, 65, 332),
    "GO3": ("monument to an enemy monument", 85, 150, 339),
    "GO4": ("monument to its team's nearest spawn", 40, 90, 347),
    "WL7": ("between a team's two nearest wools", 50, 227, 155),
    "WL13": ("spawn to its team's nearest wool", 29, 176, 202),
    "WL19": ("a wool to the crossing", 59, None, 242),
}


def _band(rule, v):
    what, lo, hi, line = RULES[rule]
    if v is None:
        return f"{rule} {what}: unreached (LayoutRules.cs:{line})"
    ok = (lo is None or v >= lo) and (hi is None or v <= hi)
    band = f"{lo}-{hi}" if hi is not None else f"at least {lo}"
    val = f"{v:.2f}" if isinstance(v, float) else str(v)
    return f"{rule} {what}: {val}, band {band}, {'holds' if ok else 'FAILS'} (LayoutRules.cs:{line})"


def stand_near(st, x0, z0, p, r=3):
    """The standing places nearest a point (feet at it, or under it, within r across), all of them where several
    are as near: a walk's start for an objective that is not itself stood on (a floating monument, a wool on a
    room's floor). Taking every tie keeps the reading the same on a board and its turned copy."""
    x, y, z = p
    found = []
    for dy in range(0, -12, -1):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                i, yy, k = x + dx - x0, y + dy, z + dz - z0
                if 0 <= i < st.shape[0] and 0 <= k < st.shape[2] and 0 < yy < st.shape[1] and st[i, yy, k]:
                    found.append((abs(dx) + abs(dz) + abs(dy), (x + dx, yy, z + dz)))
        if found:
            least = min(d for d, _ in found)
            return [c for d, c in found if d == least]
    return None


class Reader:
    """Walks from every spawn, monument and wool of a world's objectives, kept so each rule reads them."""

    def __init__(self, w, O, crossing=None, rules=None):
        self.w, self.O = w, O
        self.rules = rules or MoveRules()
        self.st, _ = standing(w.ids)
        self.dist = {}
        self.at = {}
        for o in O.items:
            p = self._where(o)
            if p is not None:
                self.at[id(o)] = p
        if crossing is not None:                         # a point, or several (a point and its images)
            pts = [crossing] if isinstance(crossing[0], (int, np.integer)) else crossing
            self.at["crossing"] = [c for p in pts for c in (stand_near(self.st, w.x0, w.z0, p) or [])]

    def _where(self, o):
        if isinstance(o, Spawn):
            return [o.at]
        if isinstance(o, Destroyable):
            b = o.box
            return stand_near(self.st, self.w.x0, self.w.z0, ((b.x0 + b.x1) // 2, b.y0 - 1, (b.z0 + b.z1) // 2))
        if isinstance(o, Wool) and o.found:
            return stand_near(self.st, self.w.x0, self.w.z0, (o.found[0], o.found[1] + 1, o.found[2]))
        return None

    def d(self, a, b):
        """Moves from objective a to objective b (or "crossing"), None where unreached."""
        ka = a if a == "crossing" else id(a)
        kb = b if b == "crossing" else id(b)
        if not self.at.get(ka) or not self.at.get(kb):
            return None
        if ka not in self.dist:
            self.dist[ka] = walk(self.w.ids, self.at[ka], self.w.x0, self.w.z0, self.rules)
        got = [v for v in (nearest(self.dist[ka], self.w.x0, self.w.z0, *c, r=1) for c in self.at[kb]) if v is not None]
        return min(got) if got else None

    def to(self, a, p, r=3):
        """Moves from objective a (or "crossing") to the standing places nearest the point p (x, y, z), None where
        unreached: how a route through a hall or up a stair is read."""
        ka = a if a == "crossing" else id(a)
        ends = stand_near(self.st, self.w.x0, self.w.z0, p, r)
        if not self.at.get(ka) or not ends:
            return None
        if ka not in self.dist:
            self.dist[ka] = walk(self.w.ids, self.at[ka], self.w.x0, self.w.z0, self.rules)
        got = [v for v in (nearest(self.dist[ka], self.w.x0, self.w.z0, *c, r=1) for c in ends) if v is not None]
        return min(got) if got else None

    def _near(self, a, others):
        ds = [v for v in (self.d(a, o) for o in others) if v is not None]
        return min(ds) if ds else None

    def dtm(self):
        """GO1-GO4 for every monument."""
        out = []
        spawns, mons = self.O.of(Spawn), self.O.of(Destroyable)
        for m in mons:
            own = self._near(m, [s for s in spawns if s.team == m.team])
            enemy = self._near(m, [s for s in spawns if s.team != m.team])
            out.append(f"monument {m.id} ({m.team}):")
            out.append("  " + _band("GO4", own))
            out.append("  " + _band("GO1", enemy / own if own and enemy is not None else None)
                       + f" [{enemy} over {own}]")
            mates = [o for o in mons if o.team == m.team and o is not m]
            out.append("  " + (_band("GO2", self._near(m, mates)) if mates else
                               f"GO2 {RULES['GO2'][0]}: one monument a team, not measured"))
            out.append("  " + _band("GO3", self._near(m, [o for o in mons if o.team != m.team])))
        return out

    def ctw(self):
        """WL13, WL7 and WL19 for every wool, by the team keeping it (its room's side)."""
        out = []
        spawns, wools = self.O.of(Spawn), self.O.of(Wool)
        teams = self.O.teams
        for wl in wools:
            keeper = wl.keeper_of(teams)
            out.append(f"wool {wl.color} (kept by {keeper}, captured by {wl.team}):")
            out.append("  " + _band("WL13", self._near(wl, [s for s in spawns if s.team == keeper])))
            mates = [o for o in wools if o.keeper_of(teams) == keeper and o is not wl]
            out.append("  " + (_band("WL7", self._near(wl, mates)) if mates else
                               f"WL7 {RULES['WL7'][0]}: one wool a team, not measured"))
            if "crossing" in self.at:
                out.append("  " + _band("WL19", self.d(wl, "crossing")))
        return out


def monument_room(w, m, reach=4):
    """A monument's float (`float_problems`, at least 3 of air under it) and the blocks within `reach` across of
    it, from 3 under its bottom to `reach` over its top, that are not the monument: approaches.md's "nothing
    within 4 blocks"."""
    b = m.box
    fl = float_problems("destroyable", m.id, b, w)
    under = 0
    y = b.y0 - 1
    while y > 0 and w.id((b.x0 + b.x1) // 2, y, (b.z0 + b.z1) // 2) == B.AIR:
        under += 1
        y -= 1
    near = []
    for x in range(b.x0 - reach, b.x1 + reach + 1):
        for z in range(b.z0 - reach, b.z1 + reach + 1):
            if np.hypot(max(b.x0 - x, 0, x - b.x1), max(b.z0 - z, 0, z - b.z1)) > reach:
                continue
            for yy in range(b.y0 - 3, b.y1 + reach + 1):
                if (b.x0 <= x <= b.x1 and b.z0 <= z <= b.z1 and b.y0 <= yy <= b.y1) or w.id(x, yy, z) == B.AIR:
                    continue
                near.append((x, yy, z))
    return (f"monument {m.id}: {under} of air under it ({'floats' if not fl else fl[0]}); "
            f"{len(near)} blocks within {reach} of it from 3 under its bottom up"
            + (f", e.g. {near[:4]}" if near else ""))
