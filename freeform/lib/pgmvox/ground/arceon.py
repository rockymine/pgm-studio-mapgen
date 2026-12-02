"""Arceon 0.3.1's terrain tools, re-done in Python over a block volume: the spline, `//road`, `//river`, the loft
and the boulder brush, each as the plugin does it (read from its decompiled code; see the DTM study's
`ARCEON-PATH.md` and `NIGHT-BRIEF.md`).

    from pgmvox.ground import arceon as A
    V = A.Volume(x0=-47, z0=-240, nx=93, nz=478, ny=96)
    V.fill_floor(4, A.TERRAIN)
    J = A.BlockJournal(V)
    J.step("main road", lambda: A.road(V, knots, A.PATH, width=4, down=True), intent="road")
    print(J.report()); print(J.faults())

A `Volume` is a dense uint8 array of placeholder materials, indexed [x, y, z] from its origin. Every operation
writes into it in place; `BlockJournal.step` runs one, and keeps its diff: blocks set and cleared per material,
the box, and the change in the top surface run through `journal.Journal`, so a road or a river that leaves new
steep ground is a fault and a cliff that was decided is not.

What is not the plugin's: the noise is a seeded gradient noise of the same wavelength and amplitude, not
OpenSimplex with the plugin's seed; slab roads are left out (placeholders are full blocks); the river's default
`decline` is not known and is a parameter here.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from pgmvox.ground.journal import Journal

AIR, TERRAIN, PATH, WATER, TREE, MONUMENT, STONE, SPAWN, MARK = range(9)
NAMES = {AIR: "air", TERRAIN: "terrain", PATH: "path", WATER: "water", TREE: "tree", MONUMENT: "monument",
         STONE: "stone", SPAWN: "spawn", MARK: "mark"}
SOLID = np.zeros(256, bool)
SOLID[[TERRAIN, PATH, MONUMENT, STONE, SPAWN, MARK]] = True
WALKED = SOLID.copy()
WALKED[WATER] = True          # the surface a player walks or swims on: a river's banks are judged above its water


# ---------------------------------------------------------------- the spline

def _first_controls(k):
    """First control points of a natural cubic Bezier spline through knots k (n+1, d): the tridiagonal solve."""
    n = len(k) - 1
    if n == 1:
        return np.array([(2 * k[0] + k[1]) / 3])
    rhs = np.empty((n, k.shape[1]))
    rhs[0] = k[0] + 2 * k[1]
    rhs[1:n - 1] = 4 * k[1:n - 1] + 2 * k[2:n]
    rhs[n - 1] = (8 * k[n - 1] + k[n]) / 2
    a = np.ones(n); b = np.full(n, 4.0); c = np.ones(n)
    b[0] = 2; b[n - 1] = 3.5
    # Thomas algorithm
    cp = np.empty(n); dp = np.empty_like(rhs)
    cp[0] = c[0] / b[0]; dp[0] = rhs[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / m
        dp[i] = (rhs[i] - a[i] * dp[i - 1]) / m
    x = np.empty_like(rhs)
    x[n - 1] = dp[n - 1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


class Spline:
    """A natural cubic Bezier spline through knots (x, y, z) in click order; t runs 0..len(knots)-1, one unit per
    segment whatever the segment's length, as in the plugin."""

    def __init__(self, knots):
        k = np.asarray(knots, float)
        if k.ndim != 2 or len(k) < 2:
            raise ValueError("a spline needs two knots or more")
        self.k = k
        n = len(k) - 1
        p1 = _first_controls(k)
        p2 = np.empty_like(p1)
        p2[:n - 1] = 2 * k[1:n] - p1[1:n]
        p2[n - 1] = (k[n] + p1[n - 1]) / 2
        self.p1, self.p2, self.n = p1, p2, n
        self._len = None

    def point(self, t):
        t = np.atleast_1d(np.asarray(t, float))
        i = np.clip(np.floor(t).astype(int), 0, self.n - 1)
        u = (t - i)[:, None]
        a, b, c, d = self.k[i], self.p1[i], self.p2[i], self.k[i + 1]
        return (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u ** 2 * c + u ** 3 * d

    def sample(self, per_segment=200):
        t = np.linspace(0, self.n, self.n * per_segment + 1)
        return self.point(t)

    @property
    def length(self):
        if self._len is None:
            p = self.sample()
            self._len = float(np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)))
        return self._len


def polyline_spline(knots):
    """The low-poly stand-in (`-p`): straight segments with the same t parameterisation."""
    class _P:
        def __init__(self, k):
            self.k = np.asarray(k, float); self.n = len(self.k) - 1

        def point(self, t):
            t = np.atleast_1d(np.asarray(t, float))
            i = np.clip(np.floor(t).astype(int), 0, self.n - 1)
            u = (t - i)[:, None]
            return (1 - u) * self.k[i] + u * self.k[i + 1]

        def sample(self, per_segment=200):
            return self.point(np.linspace(0, self.n, self.n * per_segment + 1))

        @property
        def length(self):
            return float(np.sum(np.linalg.norm(np.diff(self.k, axis=0), axis=1)))
    return _P(knots)


# ---------------------------------------------------------------- noise (a stand-in for OpenSimplex)

class Noise2:
    """Smooth 2-D gradient noise in about [-1, 1]; two of these push a road's samples in x and z."""

    def __init__(self, seed=0):
        r = np.random.default_rng(seed)
        self.perm = r.permutation(256)
        ang = r.uniform(0, 2 * np.pi, 256)
        self.g = np.stack([np.cos(ang), np.sin(ang)], 1)

    def __call__(self, x, z):
        xi, zi = math.floor(x), math.floor(z)
        fx, fz = x - xi, z - zi
        def grad(i, j, dx, dz):
            h = self.perm[(self.perm[i & 255] + j) & 255]
            return self.g[h, 0] * dx + self.g[h, 1] * dz
        u = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
        v = fz * fz * fz * (fz * (fz * 6 - 15) + 10)
        n00 = grad(xi, zi, fx, fz); n10 = grad(xi + 1, zi, fx - 1, fz)
        n01 = grad(xi, zi + 1, fx, fz - 1); n11 = grad(xi + 1, zi + 1, fx - 1, fz - 1)
        return 1.4 * ((n00 * (1 - u) + n10 * u) * (1 - v) + (n01 * (1 - u) + n11 * u) * v)


# ---------------------------------------------------------------- the volume

@dataclass
class Volume:
    x0: int
    z0: int
    nx: int
    nz: int
    ny: int = 96
    a: np.ndarray = field(default=None, repr=False)

    def __post_init__(self):
        if self.a is None:
            self.a = np.zeros((self.nx, self.ny, self.nz), np.uint8)

    def copy(self):
        return Volume(self.x0, self.z0, self.nx, self.nz, self.ny, self.a.copy())

    def fill_floor(self, top, mat=TERRAIN):
        self.a[:, :top + 1, :] = mat

    def inside(self, x, y, z):
        return 0 <= x - self.x0 < self.nx and 0 <= y < self.ny and 0 <= z - self.z0 < self.nz

    def set(self, x, y, z, mat):
        i, k = x - self.x0, z - self.z0
        if 0 <= i < self.nx and 0 <= y < self.ny and 0 <= k < self.nz:
            self.a[i, y, k] = mat

    def get(self, x, y, z):
        i, k = x - self.x0, z - self.z0
        if 0 <= i < self.nx and 0 <= y < self.ny and 0 <= k < self.nz:
            return int(self.a[i, y, k])
        return AIR

    def ground_below(self, x, y, z, solid=SOLID):
        """The highest solid block at or below y in column (x, z), or -1."""
        i, k = x - self.x0, z - self.z0
        if not (0 <= i < self.nx and 0 <= k < self.nz):
            return -1
        col = solid[self.a[i, :min(max(y, -1) + 1, self.ny), k]]
        nz_ = np.flatnonzero(col)
        return int(nz_[-1]) if len(nz_) else -1

    def top(self, solid=SOLID):
        """Every column's highest solid block, (nx, nz); -1 for an empty column."""
        s = solid[self.a]
        any_ = s.any(axis=1)
        h = self.ny - 1 - np.argmax(s[:, ::-1, :], axis=1)
        return np.where(any_, h, -1)

    def top_material(self):
        h = self.top(solid=self._not_air())
        i, k = np.indices(h.shape)
        return np.where(h >= 0, self.a[i, np.maximum(h, 0), k], AIR), h

    @staticmethod
    def _not_air():
        s = np.ones(256, bool); s[AIR] = False
        return s

    def grids(self):
        X, Z = np.meshgrid(np.arange(self.x0, self.x0 + self.nx), np.arange(self.z0, self.z0 + self.nz),
                           indexing="ij")
        return X, Z


# ---------------------------------------------------------------- the block journal

@dataclass
class BlockDiff:
    name: str
    intent: str
    placed: dict           # material -> blocks set to it
    cleared: dict          # material -> blocks of it overwritten
    box: tuple | None
    surface: object        # the journal.Diff of the top surface
    loose: int             # blocks of path or terrain the step left with air under them (a ribbon in the air)


class BlockJournal:
    """Every block step returns a diff, as `journal.Journal` does for heightfields: what was placed and cleared,
    where, and what the top surface did."""

    def __init__(self, vol: Volume, steep=55):
        self.v = vol
        X, Z = vol.grids()
        self.surface = Journal(X, Z, steep=steep)
        self.rows: list[BlockDiff] = []

    def step(self, name, op, intent="shape"):
        before = self.v.a.copy()
        h0 = self.v.top(solid=WALKED)
        out = op()
        after = self.v.a
        ch = before != after
        placed, cleared = {}, {}
        if ch.any():
            b, a = before[ch], after[ch]
            for m in np.unique(a):
                placed[NAMES.get(int(m), str(m))] = int((a == m).sum())
            for m in np.unique(b):
                cleared[NAMES.get(int(m), str(m))] = int((b == m).sum())
            ix, iy, iz = np.nonzero(ch)
            box = (int(ix.min() + self.v.x0), int(iy.min()), int(iz.min() + self.v.z0),
                   int(ix.max() + self.v.x0), int(iy.max()), int(iz.max() + self.v.z0))
            # loose: newly set solid blocks with air directly below
            s = SOLID[after]
            below_air = np.zeros_like(s)
            below_air[:, 1:, :] = after[:, :-1, :] == AIR
            loose = int((ch & s & below_air).sum())
        else:
            box, loose = None, 0
        h1 = self.v.top(solid=WALKED)
        sd = self.surface.step(name, np.maximum(h0, 0), np.maximum(h1, 0), intent=intent)
        sdiff = self.surface.rows[-1]
        self.rows.append(BlockDiff(name, intent, placed, cleared, box, sdiff, loose))
        return out

    def report(self):
        lines = [f"{'step':<28}{'intent':<9}{'placed':>8}{'cleared':>8}{'raised':>7}{'cut':>6}{'max+':>5}"
                 f"{'max-':>5}{'steep+':>7}{'loose':>6}  materials"]
        for r in self.rows:
            p = sum(r.placed.values()); c = sum(r.cleared.values())
            mats = " ".join(f"+{k}:{v}" for k, v in r.placed.items())
            s = r.surface
            lines.append(f"{r.name[:27]:<28}{r.intent:<9}{p:>8}{c:>8}{s.raised:>7}{s.cut:>6}{s.up:>5.0f}{s.down:>5.0f}"
                         f"{s.new_steep:>7}{r.loose:>6}  {mats}")
        return "\n".join(lines)

    def faults(self, allowed=("cliff", "peak", "boulder", "rock")):
        out = []
        for r in self.rows:
            if r.surface.new_steep and r.intent not in allowed:
                out.append((r.name, "new steep", r.surface.new_steep, r.surface.steep_box))
            if r.loose and r.intent in ("terrain", "plateau", "slope", "hill"):
                out.append((r.name, "loose", r.loose, r.box))
        return out


# ---------------------------------------------------------------- //road

def _across(cx, cz, dx, dz, width):
    """Blocks on the horizontal line `width` long through (cx, cz), square to direction (dx, dz)."""
    px, pz = -dz, dx
    half = width / 2
    n = max(2, int(math.ceil(width * 3)))
    cells = set()
    for s in np.linspace(-half, half, n):
        cells.add((math.floor(cx + px * s), math.floor(cz + pz * s)))
    return cells


def road(vol: Volume, knots, mat=PATH, width=4, height=3, noise=False, down=False, seed=0, spline=None):
    """`//road <mat> <width> [height]` with `-n` (noise) and `-d` (stack down to the ground). knots are clicked
    blocks (x, y, z); each is taken at its block's centre. Returns the samples' centre points."""
    k = np.asarray(knots, float) + np.array([0.5, 0.0, 0.5])
    sp = spline or Spline(k)
    L = sp.length
    if L <= 5:
        raise ValueError("road shorter than 5 blocks")
    N = int(5 * L)
    nx_, nz_ = Noise2(seed), Noise2(seed + 1)
    amp = 5 * (7 / width)
    centres = []
    tmax = len(k) - 1
    for i in range(N):
        v = sp.point(i / N * tmax)[0]
        v2 = sp.point((i + 1e-4) / N * tmax)[0]
        if noise:
            ox, oz = nx_(v[0] / 20, v[2] / 20) * amp, nz_(v[0] / 20, v[2] / 20) * amp
            ox2, oz2 = nx_(v2[0] / 20, v2[2] / 20) * amp, nz_(v2[0] / 20, v2[2] / 20) * amp
            v = v + np.array([ox, 0, oz]); v2 = v2 + np.array([ox2, 0, oz2])
        d = np.array([v[0] - v2[0], v[2] - v2[2]])
        n = np.hypot(*d) or 1e-9
        d /= n
        y = math.floor(v[1])
        centres.append((v[0], v[1], v[2]))
        for (bx, bz) in _across(v[0], v[2], d[0], d[1], width):
            if down:
                g = vol.ground_below(bx, y - 1, bz)
                for yy in range(g + 1, y + 1):
                    vol.set(bx, yy, bz, mat)
            else:
                for yy in range(y - height + 1, y + 1):
                    vol.set(bx, yy, bz, mat)
    return np.array(centres)


# ---------------------------------------------------------------- //river

def river(vol: Volume, knots, mat=WATER, start=3, end=7, decline=1.0, noise=False, seed=0, smooth_top=False,
          banks_before=False, lowest=None):
    """`//river <mat> <start> <end> [decline]` with `-n`. knots are clicked blocks; each is taken at its centre
    (+0.5 in all three). The bed is cut `start` below the ground at the first knot, `end` at the last, never rising
    downstream; the channel widens with height above the bed, which is what slopes its banks. banks_before reads
    the bank test (solid one block out, one up) off the world as it was before the river; off, off the world as the
    earlier samples left it. Returns [(x, z, bed, surface)] per sample."""
    k = np.asarray(knots, float) + 0.5
    sp = Spline(k)
    L = sp.length
    N = int(20 * L)
    before = vol.copy() if banks_before else vol
    nx_, nz_ = Noise2(seed + 7), Noise2(seed + 8)
    last = math.inf
    tmax = len(k) - 1
    out = []
    samples = []
    for i in range(N - 1):
        v = sp.point(i / N * tmax)[0]
        v2 = sp.point((i + 1e-4) / N * tmax)[0]
        if noise:
            v = v + np.array([nx_(v[0] / 20, v[2] / 20) * 5, 0, nz_(v[0] / 20, v[2] / 20) * 5])
            v2 = v2 + np.array([nx_(v2[0] / 20, v2[2] / 20) * 5, 0, nz_(v2[0] / 20, v2[2] / 20) * 5])
        # the ground is read before anything is cut (assumed): read after, each sample would dig under the last
        samples.append((v, v2, vol.ground_below(math.floor(v[0]), vol.ny - 1, math.floor(v[2]))))
    for i, (v, v2, g) in enumerate(samples):
        d = np.array([v[0] - v2[0], v[2] - v2[2]])
        d /= (np.hypot(*d) or 1e-9)
        bed = int(math.floor(g - (start + (end - start) * i / N)))
        bed = min(bed, last)
        last = bed
        if lowest is not None:                         # not the plugin: a bed never cut below the world's floor
            bed = max(bed, lowest)
        water_ok = True
        surface = bed
        for y in range(bed, int(math.floor(v[1])) + 1):
            dy = y - bed
            w = math.ceil(math.sqrt(5 / decline * dy) + 0.25 * dy / decline)
            w = max(1, w)
            cells = _across(v[0], v[2], d[0], d[1], w)
            # banks one block further out on each side, one up
            px, pz = -d[1], d[0]
            ob = [(math.floor(v[0] + px * (w / 2 + 1)), math.floor(v[2] + pz * (w / 2 + 1))),
                  (math.floor(v[0] - px * (w / 2 + 1)), math.floor(v[2] - pz * (w / 2 + 1)))]
            banks = all(SOLID[before.get(bx, y + 1, bz)] for bx, bz in ob)
            if water_ok and (dy <= 1 or banks):
                for bx, bz in cells:
                    vol.set(bx, y, bz, mat)
                surface = y
            else:
                water_ok = False
                for bx, bz in cells:
                    if vol.get(bx, y, bz) != mat or y > surface:
                        vol.set(bx, y, bz, AIR)
        out.append((v[0], v[2], bed, surface))
    return out


# ---------------------------------------------------------------- the loft

def _resample_arceon(poly, m, smooth=True):
    """Arceon's `Math3D.calcPoints(points, m, smooth)`, read from its code: a frame that already has m points is
    returned as clicked; any other is sampled at m even steps of its spline's parameter (one unit per pair of
    clicks), so every click is kept wherever a sample lands on it and each gap between clicks gets the same share of
    samples, however long it is. `-p` (smooth False) does the same along straight segments."""
    p = np.asarray(poly, float)
    if len(p) == m:
        return p
    if len(p) == 1:
        return np.repeat(p, m, axis=0)
    curve = Spline(p) if smooth else polyline_spline(p)
    return curve.point(np.linspace(0, len(p) - 1, m))


def _resample(poly, m):
    """Not the plugin: m points spaced evenly by length along straight segments between the clicks. The night
    study's first loft used this; kept so its readings can be reproduced (`loft(..., resample="even")`)."""
    p = np.asarray(poly, float)
    if len(p) == 1:
        return np.repeat(p, m, axis=0)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], m)
    return np.stack([np.interp(t, s, p[:, j]) for j in range(p.shape[1])], 1)


def loft(vol: Volume, frames, mat=TERRAIN, count=None, low_poly=False, outline=False, closed=False, down=False,
         per_block=3, skip_cols=None, resample=True, ring=False):
    """`//loft set <mat> [count]` with `-p -o -c -d`. frames: polylines of clicked points (x, y, z), each a frame;
    the surface is lofted from the first frame to the last. skip_cols, an (nx, nz) bool array, is a mask the loft
    may not write into (a laid road, as a `//gmask` would keep it). resample=True is the plugin
    (`_resample_arceon`: the frame with the most clicks kept as clicked, the others sampled at even steps of their
    spline's parameter, so their clicks are kept too). resample="even" is the night study's first reading, points
    spaced evenly by length along straight segments, which moved clicks the plugin keeps; kept to reproduce it.
    resample=False keeps every click where it was made (the frames must then have equal counts). ring=True takes the frames as a loop going round (the last joining the
    first) and closes the rails smoothly, so the loop has no seam where it began: `-c` as read for a loft round a
    mountain (assumed). Returns the number of blocks placed."""
    fr = [np.asarray(f, float) + np.array([0.5, 0.5, 0.5]) for f in frames]
    if closed:
        fr = [np.vstack([f, f[:1]]) for f in fr]
    M = max(2, max(len(f) for f in fr))
    if resample == "even":
        fr = [_resample(f, M) for f in fr]
    elif resample:
        fr = [_resample_arceon(f, M, smooth=not low_poly) for f in fr]
    elif any(len(f) != M for f in fr):
        raise ValueError("resample=False needs frames of equal counts")
    mk = polyline_spline if low_poly else Spline
    if len(fr) == 1:
        fr = fr * 2
    pad = 0
    if ring:                                       # three frames from the other end on each side; draw the middle
        pad = 3
        core = fr[:-1] if np.allclose(fr[0], fr[-1]) else fr
        fr = core[-pad:] + core + [core[0]] + core[1:pad + 1]
    rails = [mk(np.stack([f[j] for f in fr])) for j in range(M)]
    longest = max(r.length for r in rails)
    count = count or int(5 * longest)
    nfr = len(fr) - 1
    placed = 0
    cols = {}
    for s in range(count + 1):
        if outline and 0 < s < count:
            continue
        t = s / count * nfr
        if ring and not (pad <= t <= nfr - pad):
            continue
        pts = np.array([r.point(t)[0] for r in rails])
        cross = mk(pts) if len(pts) >= 2 else None
        if cross is None:
            continue
        idx = [0, M - 1] if outline and 0 < s < count else None
        n = max(2, int(cross.length * per_block))
        P = cross.point(np.linspace(0, M - 1, n))
        if outline and 0 < s < count:
            P = P[[0, -1]]
        for x, y, z in P:
            bx, by, bz = math.floor(x), math.floor(y), math.floor(z)
            if skip_cols is not None:
                i, k = bx - vol.x0, bz - vol.z0
                if not (0 <= i < vol.nx and 0 <= k < vol.nz) or skip_cols[i, k]:
                    continue
            key = (bx, bz)
            cols[key] = max(cols.get(key, -1), by)
            if down:                                   # each sample stacks down at once, as the plugin does
                g = vol.ground_below(bx, by - 1, bz)
                for yy in range(g + 1, by):
                    vol.set(bx, yy, bz, mat)
            vol.set(bx, by, bz, mat)
            placed += 1
    if outline:
        for j in (0, M - 1):
            P = rails[j].point(np.linspace(0, nfr, int(rails[j].length * per_block) + 2))
            for x, y, z in P:
                vol.set(math.floor(x), math.floor(y), math.floor(z), mat)
    return placed


# ---------------------------------------------------------------- the boulder brush

def icosphere(subdiv):
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    v = [np.array(p, float) / np.linalg.norm(p) for p in v]
    for _ in range(subdiv):
        cache, nf = {}, []
        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                m = v[a] + v[b]
                v.append(m / np.linalg.norm(m))
                cache[key] = len(v) - 1
            return cache[key]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    return np.array(v), np.array(f)


def surface_mask(vol: Volume, materials=(TERRAIN,)):
    """`//gmask <materials>` and Arceon's `#below[0][1]` together: a block of one of `materials` with air directly
    above it, which is the top surface layer. Returns a function (x, y, z) -> bool over block coordinates."""
    mats = np.zeros(256, bool); mats[list(materials)] = True
    def test(x, y, z):
        return mats[vol.get(x, y, z)] and vol.get(x, y + 1, z) == AIR
    return test


def boulder(vol: Volume, p, mat=STONE, size=8, smoothness=3, height=None, width=None, yaw=0.0, pitch=0.0,
            hollow=False, falling=False, rng=None, radius=1.2, mask=None):
    """One click of `/brush boulder <mat> [size] [smoothness] [height] [width]` (`-h -f -a`) at block p. size,
    height and width may be (min, max) pairs, drawn at random. mat AIR carves. mask, a function (x, y, z) -> bool
    read before the click places anything, limits the blocks set (a `//gmask`). Returns the blocks set."""
    rng = rng or np.random.default_rng(0)
    def draw(r):
        if r is None:
            return None
        if isinstance(r, (tuple, list)):
            return float(rng.uniform(r[0], r[1]))
        return float(r)
    s = draw(size)
    h = draw(height) or s
    w = draw(width) or s
    verts, faces = icosphere(int(smoothness))
    verts = verts * radius * np.array([s / 2, h / 2, s / 2 * (w / s)])
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    Ry = np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
    cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    Rx = np.array([[1, 0, 0], [0, cp, -sp_], [0, sp_, cp]])
    verts = verts @ (Ry @ Rx).T
    c = np.array(p, float) + 0.5
    # the body is convex (every vertex on an ellipsoid), so a block is inside when it is inside every face plane
    a, b, cc = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    nrm = np.cross(b - a, cc - a)
    off = np.einsum("ij,ij->i", nrm, a)
    sign = np.sign(off); nrm *= sign[:, None]; off *= sign
    R = int(math.ceil(np.abs(verts).max())) + 1
    gx, gy, gz = np.meshgrid(np.arange(-R, R + 1), np.arange(-R, R + 1), np.arange(-R, R + 1), indexing="ij")
    base = np.floor(c).astype(int)
    q = np.stack([gx + base[0] + 0.5 - c[0], gy + base[1] + 0.5 - c[1], gz + base[2] + 0.5 - c[2]], -1).reshape(-1, 3)
    dist = q @ nrm.T - off[None, :]
    inside = (dist <= 0).all(axis=1)
    if hollow:
        inner = (dist <= -np.linalg.norm(nrm, axis=1)[None, :] * 1.0).all(axis=1)
        inside &= ~inner
    cells = (q[inside] + c - 0.5).round().astype(int)
    n = 0
    if falling and mat != AIR:
        from collections import Counter
        cnt = Counter((int(x), int(z)) for x, _y, z in cells)
        for (x, z), k in cnt.items():
            g = vol.ground_below(x, vol.ny - 1, z)
            for yy in range(g + 1, g + 1 + k):
                vol.set(x, yy, z, mat); n += 1
    else:
        if mask is not None:
            cells = [c for c in cells if mask(int(c[0]), int(c[1]), int(c[2]))]
        for x, y, z in cells:
            vol.set(int(x), int(y), int(z), mat); n += 1
    return n


# ---------------------------------------------------------------- the boulder brush, as the plugin builds it

_ICO_FACES = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
              (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11),
              (6, 2, 10), (8, 6, 7), (9, 8, 1)]


def icosphere_arceon(iterations, rng):
    """Arceon 0.3.1's `IcoSphere(iterations, 1.2, true)`, read from its bytecode.

    The twelve points of an icosahedron with sides (1/phi, 1), each non-zero coordinate scaled by its own random factor
    in 0.75..1.25, the whole turned by one random angle about the vertical; then every triangle split in four
    `iterations` times. Each new midpoint is set at its two ends' mean distance from the centre, and then each of its
    coordinates pushed out by a factor in 1 .. 1 + 1/(2 + iterations^2) (the plugin's integer division makes the
    lower bound 1). So smoothness 0 is a lumpy 20-faced body, and each further split rounds it while keeping some lumps.
    """
    a, b = 2.0 / (1 + 5 ** 0.5), 1.0
    r = lambda: 0.75 + rng.random() / 2                       # noqa: E731
    base = [(-a, b, 0), (a, b, 0), (-a, -b, 0), (a, -b, 0), (0, -a, b), (0, a, b), (0, -a, -b), (0, a, -b),
            (b, 0, -a), (b, 0, a), (-b, 0, -a), (-b, 0, a)]
    th = rng.random() * 2 * math.pi
    pts = []
    for x, y, z in base:
        x, y, z = (c * r() if c else 0.0 for c in (x, y, z))
        pts.append([x * math.cos(th) - z * math.sin(th), y, z * math.cos(th) + x * math.sin(th)])
    faces = list(_ICO_FACES)
    k = 2 + iterations * iterations
    for _ in range(iterations):
        cache, new = {}, []

        def mid(i, j):
            key = (min(i, j), max(i, j))
            if key in cache:
                return cache[key]
            p, q = np.array(pts[i]), np.array(pts[j])
            m = (p + q) / 2
            s = (np.linalg.norm(p) + np.linalg.norm(q)) / 2 / (np.linalg.norm(m) + 1e-12)
            m = m * s * (1 + rng.random(3) / k)
            pts.append(list(m))
            cache[key] = len(pts) - 1
            return cache[key]
        for i, j, l in faces:
            ij, jl, li = mid(i, j), mid(j, l), mid(l, i)
            new += [(i, ij, li), (j, jl, ij), (l, li, jl), (ij, jl, li)]
        faces = new
    return np.array(pts, float), np.array(faces, int)


def _line_pts(p, q, per=5.0):
    """Math3D.line: points from p to q, `per` a block."""
    n = max(1, int(np.linalg.norm(q - p) * per))
    t = np.arange(n + 1)[:, None] / n
    return p + (q - p) * t


def rock(vol: Volume, p, mat=STONE, size=8, smoothness=3, height=None, width=None, yaw=90.0, pitch=0.0,
         angled=False, hollow=False, falling=False, rng=None, mask=None):
    """One click of `/brush boulder <mat> [size] [smoothness] [height] [width]` with `-a -h -f`, as Arceon 0.3.1's
    `RockBrush` does it (read from its bytecode), at block p.

    size, height and width are whole numbers, each drawn from its (min, max) pair; height and width default to the
    size. The sphere's points are scaled by (size/2, height/2, width/2). With -a (angled) the body is first tilted by
    the player's pitch in the x-y plane; then, always, it is turned by (yaw - 90) degrees about the vertical. Each
    triangle is swept from one edge toward its third corner at two steps a block, five points a block along each
    sweep; every point is set (-h) or joined to the click by a line of five points a block whose blocks are all set
    (solid). Positions are rounded, as WorldEdit does. With -f (falling) each column's count of blocks is stacked on
    the ground under it instead. Returns the blocks set."""
    rng = rng or np.random.default_rng()

    def draw(v, default):
        if v is None:
            return default
        if isinstance(v, (tuple, list)):
            return float(rng.integers(int(v[0]), int(v[1]) + 1))
        return float(v)
    s = draw(size, 8.0)
    h = draw(height, s)
    w = draw(width, s)
    P, F = icosphere_arceon(int(smoothness), rng)
    V = P * np.array([s / 2, h / 2, w / 2])
    if angled:
        cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        V = np.column_stack([V[:, 0] * cp - V[:, 1] * sp_, V[:, 1] * cp + V[:, 0] * sp_, V[:, 2]])
    Y = math.radians((yaw - 90.0) % 360.0)
    cy, sy = math.cos(Y), math.sin(Y)
    V = np.column_stack([V[:, 0] * cy - V[:, 2] * sy, V[:, 1], V[:, 2] * cy + V[:, 0] * sy])
    c = np.array(p, float)
    V = V + c
    surf = []
    for i, j, l in F:
        A_, B_, C_ = V[i], V[j], V[l]
        n = int(np.linalg.norm(B_ - A_) * 2) + 1
        for t in range(n):
            q = B_ + (A_ - B_) * (t / n)
            surf.append(_line_pts(q, C_))
    S = np.vstack(surf)
    if hollow:
        pts = S
    else:
        d = np.linalg.norm(S - c, axis=1)
        m = np.maximum(1, (d * 5).astype(int))
        reps = m + 1
        idx = np.repeat(np.arange(len(S)), reps)
        t = np.concatenate([np.arange(k + 1) / k for k in m])
        pts = S[idx] + (c - S[idx]) * t[:, None]
    cells = np.unique(np.floor(pts + 0.5).astype(int), axis=0)
    n = 0
    if falling:
        from collections import Counter
        cnt = Counter((int(x), int(z)) for x, _y, z in cells)
        top = int(c[1] + s * 1.5)
        for (x, z), k in cnt.items():
            g = vol.ground_below(x, top, z)
            for yy in range(g + 1, g + 1 + k):
                if mask is None or mask(x, yy, z):
                    vol.set(x, yy, z, mat); n += 1
        return n
    for x, y, z in cells:
        if mask is None or mask(int(x), int(y), int(z)):
            vol.set(int(x), int(y), int(z), mat); n += 1
    return n
