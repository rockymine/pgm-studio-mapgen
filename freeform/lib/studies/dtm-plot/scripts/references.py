"""Measure reference 1.8 maps (Alpine Mining II, Alpine Mining, Fire and Ice) for REFERENCES.md.

    python references.py extract <name>     # world -> grids npz in the scratch dir (one world at a time)
    python references.py analyse <name>     # grids -> numbers (printed) + renders

The grids are per column (x, z) over the world's box: ground y (top solid block that is not tree, plant,
water), the top block there, water surface, the highest walkable cave floor below ground, cave air volume,
and the count of ores/precious blocks below ground. Everything after extraction reads only those grids.
"""
from __future__ import annotations

import heapq
import json
import math
import os
import sys
from collections import Counter, deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))

import tempfile
SCRATCH = os.environ.get("REF_SCRATCH", os.path.join(tempfile.gettempdir(), "dtm-references-grids"))   # never the repo
RENDERS = os.path.abspath(os.path.join(HERE, "..", "renders", "references"))
REPOS = os.path.abspath(os.path.join(REPO, ".."))

MAPS = {
    "amii": dict(title="Alpine Mining II", region=os.path.join(REPOS, "CommunityMaps", "dtcm", "alpine_mining_ii", "region"),
                 spawns={"green": (-41, 128), "orange": (42, -164)},
                 monuments={"green Hill": (21.5, 147.5, 43), "green River": (-12.5, 104.5, 24),
                            "orange Hill": (-20.5, -184.5, 43), "orange River": (13.5, -140.5, 24)},
                 team_of={"green": ["green Hill", "green River"], "orange": ["orange Hill", "orange River"]},
                 clip=(-50, 50, -262, 225)),
    "am": dict(title="Alpine Mining", region=os.path.join(REPOS, "PublicMaps", "dtcm", "alpine_mining", "region"),
               spawns={"blue": (41.5, 320.5), "red": (-40.5, -175.5)},
               monuments={"blue A": (20.5, 239.5, 32), "blue B": (-21.5, 214.5, 34),
                          "red A": (-19.5, -94.5, 32), "red B": (22.5, -69.5, 34)},
               team_of={"blue": ["blue A", "blue B"], "red": ["red A", "red B"]},
               clip=(-50, 50, -190, 330)),
    "fni": dict(title="Fire and Ice (author's half + turned copy)",
                blocks=os.path.join(REPO, "film", "history", "renders", "hand-built", "blocks-full.json"),
                spawns={}, monuments={"core A": (29, 27.5, 47), "core B": (90, 145.5, 47)},
                team_of={}, clip=None),
    "sandreach": dict(title="Sandreach", region=os.path.join(REPO, "maps", "mixed", "sandreach", "region"),
                      spawns={}, monuments={}, team_of={}, clip=None),
}

LEAF = {18, 161}
WOOD = {17, 162}
PASSABLE = {0, 6, 8, 9, 10, 11, 27, 28, 30, 31, 32, 37, 38, 39, 40, 50, 51, 55, 59, 63, 64, 65, 66, 68, 69, 70, 71,
            72, 75, 76, 77, 78, 83, 90, 93, 94, 96, 104, 105, 106, 111, 115, 127, 131, 132, 140, 141, 142, 143,
            144, 147, 148, 149, 150, 157, 167, 171, 175, 193, 194, 195, 196, 197}
NOT_GROUND = PASSABLE | LEAF | WOOD | {85, 113, 188, 189, 190, 191, 192, 101, 102, 160, 107, 183, 184, 185, 186, 187}
ORE = {14, 15, 16, 21, 56, 73, 74, 129, 41, 42, 57, 133, 152}
STRUCTURE = {5, 20, 35, 43, 44, 45, 47, 53, 54, 58, 61, 62, 67, 85, 89, 95, 98, 108, 109, 112, 114, 125, 126, 128,
             134, 135, 136, 139, 155, 156, 158, 163, 164, 168, 169, 171, 179, 180, 181, 182}


def grid_path(name):
    return os.path.join(SCRATCH, f"{name}.npz")


# ---------------------------------------------------------------- extraction

NATURAL = {1, 2, 3, 4, 7, 12, 13, 24, 45, 48, 79, 80, 82, 110, 159, 172, 174, 14, 15, 16, 21, 56, 73, 129}


def column_record(col):
    """col: sorted [(y, id, data)] non-air. -> ground y, top id, top data, water y, cave floor y, cave air, ores."""
    solid = [(y, i, d) for (y, i, d) in col if i not in NOT_GROUND]
    water = max((y for (y, i, d) in col if i in (8, 9)), default=-1)
    canopy = max((y for (y, i, d) in col if i in LEAF or i in WOOD), default=-1)
    nat = [(y, i) for (y, i, d) in col if i in NATURAL]
    terr, terrtop = nat[-1] if nat else (-1, 0)
    if not solid:
        return (-1, 0, 0, water, -1, 0, 0, canopy, terr, terrtop)
    gy, gi, gd = solid[-1]
    ys = sorted(y for (y, _i, _d) in solid)
    cave_floor, cave_air = -1, 0
    for a, b in zip(ys, ys[1:]):
        gap = b - a - 1
        if gap >= 2 and b <= gy:
            cave_air += gap
            cave_floor = a                  # highest walkable gap floor below ground wins (last in order)
    ores = sum(1 for (y, i, d) in col if i in ORE and y < gy - 1)
    return (gy, gi, gd, water, cave_floor, cave_air, ores, canopy, terr, terrtop)


def extract(name):
    spec = MAPS[name]
    if "blocks" in spec:
        with open(spec["blocks"]) as fh:
            raw = json.load(fh)
        cols = {}
        for x, y, z, i, d in raw:
            cols.setdefault((x, z), []).append((y, i, d))
        del raw
        for c in cols.values():
            c.sort()
        extra = {}
    else:
        from anvil import World
        world = World(spec["region"])
        cols = world.columns()
        extra = {"_world": world}
    xs = [k[0] for k in cols]
    zs = [k[1] for k in cols]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    W, H = x1 - x0 + 1, z1 - z0 + 1
    fields = ["ground", "top", "topd", "water", "cave", "caveair", "ores", "canopy", "terr", "terrtop"]
    arr = {f: np.full((H, W), -1 if f in ("ground", "water", "cave", "canopy", "terr") else 0, dtype=np.int16) for f in fields}
    # block census of tops, rails etc. under ground
    special = Counter()
    for (x, z), col in cols.items():
        rec = column_record(col)
        for f, v in zip(fields, rec):
            arr[f][z - z0, x - x0] = v
        for (y, i, d) in col:
            if i in (66, 27, 28, 54, 41, 42, 57, 56, 15, 14, 16, 21, 129, 46, 30):
                special[(i, d if i not in (66, 54, 27, 28) else 0)] += 1
    os.makedirs(SCRATCH, exist_ok=True)
    np.savez_compressed(grid_path(name), x0=x0, z0=z0, **arr)
    print(f"{name}: box x {x0}..{x1}, z {z0}..{z1} ({W}x{H}); special blocks:",
          ", ".join(f"{k[0]}:{k[1]}={v}" for k, v in special.most_common()))
    t = Counter(zip(arr["top"].ravel().tolist(), arr["topd"].ravel().tolist()))
    print("top-surface census:", ", ".join(f"{i}:{d}={n}" for (i, d), n in t.most_common(30)))


def load(name):
    g = np.load(grid_path(name))
    return {k: g[k] for k in g.files}


# ---------------------------------------------------------------- analysis (landscape maps)

from scipy import ndimage as ndi

PATH_IDS = {"amii": {(1, 1), (1, 2), (45, 0)}, "am": {(13, 0)}}
SPAWN_RECTS = {"amii": {"green": (-46, -31, 121, 154), "orange": (32, 47, -190, -157)},
               "am": {"blue": (33, 47, 310, 329), "red": (-46, -32, -184, -165)}}
CLASSES = [("flat <=1/8", 0.0, 0.125), ("gentle 1/8-1/4", 0.125, 0.25), ("hillside 1/4-1", 0.25, 1.0),
           ("cliff >1", 1.0, 99.0)]
OUT = []


def say(*a):
    line = " ".join(str(x) for x in a)
    OUT.append(line)
    print(line)


class Grid:
    def __init__(self, name):
        g = load(name)
        self.name = name
        x0, z0 = int(g["x0"]), int(g["z0"])
        H, W = g["ground"].shape
        clip = MAPS[name]["clip"] or (x0, x0 + W - 1, z0, z0 + H - 1)
        cx0, cx1, cz0, cz1 = clip
        sx0, sx1 = max(cx0 - x0, 0), min(cx1 - x0 + 1, W)
        sz0, sz1 = max(cz0 - z0, 0), min(cz1 - z0 + 1, H)
        sl = (slice(sz0, sz1), slice(sx0, sx1))
        self.g = {k: v[sl] for k, v in g.items() if k not in ("x0", "z0")}
        self.x0, self.z0 = x0 + sx0, z0 + sz0
        terr = self.g["terr"].astype(float) if MAPS[name].get("region") else self.g["ground"].astype(float)
        water = self.g["water"].astype(float)
        ground = self.g["ground"].astype(float)
        self.wet = (water >= terr) & (water >= 0)
        self.bridge = self.wet & (ground > water) & (ground - water <= 4)   # a deck over water is walked, not swum
        self.wet &= ~self.bridge
        self.land = (terr >= 0) | self.wet | self.bridge
        h = np.where(self.wet, water, np.where(self.bridge, ground, terr))
        self.hi = np.where(self.land, h, -1).astype(int)       # walk height, integer
        idx = ndi.distance_transform_edt(~self.land, return_distances=False, return_indices=True)
        hf = h[idx[0], idx[1]]
        self.hs = ndi.gaussian_filter(hf, 1.0)
        p = np.pad(self.hs, 4, mode="edge")
        self.gx = (p[4:-4, 8:] - p[4:-4, :-8]) / 8.0
        self.gz = (p[8:, 4:-4] - p[:-8, 4:-4]) / 8.0
        self.slope = np.hypot(self.gx, self.gz)
        top, topd = self.g["top"], self.g["topd"]
        pm = np.zeros(top.shape, bool)
        for i, d in PATH_IDS.get(name, ()):
            pm |= (top == i) & (topd == d)
        pm = ndi.binary_closing(pm, structure=np.ones((3, 3)))
        lab, n = ndi.label(pm, structure=np.ones((3, 3)))
        sizes = ndi.sum(pm, lab, range(1, n + 1)) if n else []
        keep = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz >= 15])
        self.path = keep & self.land
        self.struct = np.isin(top, list(STRUCTURE)) & (self.g["ground"] > self.g["terr"])
        self.reach = np.zeros(self.hi.shape, bool)

    def ij(self, x, z):
        return int(round(z)) - self.z0, int(round(x)) - self.x0

    def xz(self, i, j):
        return j + self.x0, i + self.z0

    def disk(self, x, z, r):
        H, W = self.hi.shape
        zz, xx = np.mgrid[0:H, 0:W]
        return (xx + self.x0 - x) ** 2 + (zz + self.z0 - z) ** 2 <= r * r


def classify(slope, mask):
    n = int(mask.sum())
    out = []
    for label, lo, hi in CLASSES:
        sel = (slope <= hi) & mask if lo == 0 else (slope > lo) & (slope <= hi) & mask
        out.append(int(sel.sum()) / n * 100 if n else 0)
    return n, out


def dijkstra(G, starts, path_factor=None, up=1, down=4):
    H, W = G.hi.shape
    dist = np.full((H, W), np.inf)
    prev = np.full((H, W), -1, dtype=np.int64)
    heap = []
    for (i, j, c) in starts:
        if G.land[i, j] and c < dist[i, j]:
            dist[i, j] = c
            heapq.heappush(heap, (c, i, j))
    hi, land, wet, path = G.hi, G.land, G.wet, G.path
    nbrs = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
    while heap:
        c, i, j = heapq.heappop(heap)
        if c > dist[i, j]:
            continue
        h0 = hi[i, j]
        for di, dj, w in nbrs:
            a, b = i + di, j + dj
            if a < 0 or b < 0 or a >= H or b >= W or not land[a, b]:
                continue
            dh = hi[a, b] - h0
            if dh > up or dh < -down:
                continue
            if di and dj and (not land[i, b] or not land[a, j]):
                continue
            cost = w * (2.0 if wet[a, b] else 1.0)
            if path_factor and not path[a, b]:
                cost *= path_factor
            nc = c + cost
            if nc < dist[a, b]:
                dist[a, b] = nc
                prev[a, b] = i * W + j
                heapq.heappush(heap, (nc, a, b))
    return dist, prev


def trace(prev, i, j, W):
    out = [(i, j)]
    while prev[i, j] >= 0:
        i, j = divmod(int(prev[i, j]), W)
        out.append((i, j))
    return out[::-1]


def spawn_starts(G, team):
    x0r, x1r, z0r, z1r = SPAWN_RECTS[G.name][team]
    sx, sz = MAPS[G.name]["spawns"][team]
    starts = []
    for x in range(min(x0r, x1r), max(x0r, x1r) + 1):
        for z in range(min(z0r, z1r), max(z0r, z1r) + 1):
            i, j = G.ij(x, z)
            if 0 <= i < G.hi.shape[0] and 0 <= j < G.hi.shape[1]:
                starts.append((i, j, math.hypot(x - sx, z - sz)))
    return starts


def target_cost(G, dist, x, z, r=3):
    d = np.where(G.disk(x, z, r), dist, np.inf)
    k = np.unravel_index(np.argmin(d), d.shape)
    return float(d[k]), k


def route_metrics(G, route):
    """route: list of (i, j) -> resampled 1-block points, heights, heading change per 10, rise per 40."""
    pts = np.array([G.xz(i, j) for i, j in route], float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    ss = np.arange(0, L, 1.0)
    px, pz = np.interp(ss, s, pts[:, 0]), np.interp(ss, s, pts[:, 1])
    hh = np.interp(ss, s, np.array([G.hi[i, j] for i, j in route], float))
    onpath = np.interp(ss, s, np.array([G.path[i, j] for i, j in route], float)) > 0.5
    wet = np.interp(ss, s, np.array([G.wet[i, j] for i, j in route], float)) > 0.5
    k = 7
    sx = np.convolve(px, np.ones(k) / k, mode="same")
    sz = np.convolve(pz, np.ones(k) / k, mode="same")
    head = np.degrees(np.arctan2(np.gradient(sz), np.gradient(sx)))
    turns = [abs((head[a + 10] - head[a] + 180) % 360 - 180) for a in range(5, len(ss) - 15, 5)]
    rises = [abs(hh[a + 40] - hh[a]) for a in range(0, max(len(ss) - 40, 0), 5)]
    hsm = np.convolve(hh, np.ones(5) / 5, mode="same")
    grade8 = np.array([abs(hsm[a + 8] - hsm[a]) / 8 for a in range(2, max(len(ss) - 10, 2))])
    return dict(L=L, ss=ss, px=px, pz=pz, hh=hh, onpath=onpath, wet=wet, turns=np.array(turns), grade8=grade8,
                rises=np.array(rises), climb=float(np.sum(np.abs(np.diff(hh)))))


def prominence(mask, hs):
    H, W = hs.shape
    order = np.argsort(-hs, axis=None)
    parent = -np.ones(H * W, dtype=np.int64)
    peak_of = {}
    res = []

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    flat, mflat = hs.ravel(), mask.ravel()
    for k in order:
        if not mflat[k]:
            continue
        parent[k] = k
        i, j = divmod(int(k), W)
        roots = set()
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if (di or dj) and 0 <= a < H and 0 <= b < W and parent[a * W + b] >= 0:
                    roots.add(find(a * W + b))
        if not roots:
            peak_of[k] = k
            continue
        roots = sorted(roots, key=lambda r: -flat[peak_of[r]])
        top = roots[0]
        for r in roots[1:]:
            pk = peak_of[r]
            res.append((pk, flat[pk] - flat[k], flat[pk]))
            parent[r] = top
        parent[k] = top
    lowest = flat[mflat].min()
    for r in {find(k) for k in np.nonzero(parent >= 0)[0]}:
        pk = peak_of[r]
        res.append((pk, flat[pk] - lowest, flat[pk]))
    return res


def elongation(mask, hs, pk, level):
    H, W = hs.shape
    i, j = divmod(int(pk), W)
    lab, _ = ndi.label(mask & (hs >= level))
    m = lab == lab[i, j]
    zz, xx = np.nonzero(m)
    if len(xx) < 3:
        return 1.0, len(xx), 0, 0
    ev = np.sort(np.linalg.eigvalsh(np.cov(np.vstack([xx, zz]))))
    return float(math.sqrt(ev[1] / max(ev[0], 1e-6))), int(m.sum()), int(np.ptp(xx) + 1), int(np.ptp(zz) + 1)


def pct(a, q):
    return float(np.percentile(a, q)) if len(a) else float("nan")


def neighbour_drop(G):
    """Per column: the largest height step down to a 4-neighbour (land only)."""
    hi, land = G.hi.astype(int), G.land
    H, W = hi.shape
    best = np.zeros_like(hi)
    p = np.pad(np.where(land, hi, 10 ** 4), 1, constant_values=10 ** 4)
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nb = p[1 + di:1 + di + H, 1 + dj:1 + dj + W]
        best = np.maximum(best, np.where(nb < 10 ** 4, hi - nb, 0))
    return best


def surface_stats(G, spec, land, zmid, H, W):
    mons, sp = spec["monuments"], spec["spawns"]
    say("fightable-ground shares (land only, % of columns: flat<=1/8 | gentle 1/8-1/4 | hillside 1/4-1 | cliff>1):")
    zones = {"whole land": land,
             "middle |z-mid|<=40": land & (np.abs(np.arange(H)[:, None] + G.z0 - zmid) <= 40)}
    if G.path.any():
        zones["path cells"] = G.path & land
        zones["path band (path +-2)"] = ndi.binary_dilation(G.path, iterations=2) & land
        zones["off path >8 from path"] = land & ~ndi.binary_dilation(G.path, iterations=8)
    for m, (mx, mz, my) in mons.items():
        zones[f"{m} r<=12"] = land & G.disk(mx, mz, 12)
        zones[f"{m} r<=24"] = land & G.disk(mx, mz, 24)
    for t, (sx, sz) in sp.items():
        zones[f"{t} spawn r<=20"] = land & G.disk(sx, sz, 20)
    rows = {}
    for zn, zm in zones.items():
        n, sh = classify(G.slope, zm)
        rows[zn] = (n, sh)
        say(f"  {zn:28s} n={n:6d}  " + "  ".join(f"{v:5.1f}" for v in sh))
    return rows


def analyse(name):
    spec = MAPS[name]
    G = Grid(name)
    H, W = G.hi.shape
    say(f"=== {spec['title']} ===")
    land = G.land & ~G.wet
    zs = np.nonzero(G.land.any(axis=1))[0]
    xs = np.nonzero(G.land.any(axis=0))[0]
    xa, xb = G.xz(0, xs[0])[0], G.xz(0, xs[-1])[0]
    za, zb = G.xz(zs[0], 0)[1], G.xz(zs[-1], 0)[1]
    say(f"playable box x {xa}..{xb} ({xb-xa+1}) z {za}..{zb} ({zb-za+1}); aspect {(zb-za+1)/(xb-xa+1):.2f}")
    say(f"columns: land {int(land.sum())}, water surface {int(G.wet.sum())} ({G.wet.sum()/G.land.sum()*100:.1f}% of playable), void in box {int((~G.land).sum())}")
    say(f"terrain height (land): min {G.hi[land].min()}, p10 {pct(G.hi[land],10):.0f}, median {np.median(G.hi[land]):.0f}, p90 {pct(G.hi[land],90):.0f}, max {G.hi[land].max()}")
    mons, sp = spec["monuments"], spec["spawns"]
    zmid = np.mean([z for (x, z) in sp.values()]) if sp else (za + zb) / 2
    say(f"middle z = {zmid:.1f}")
    for t, (sx, sz) in sp.items():
        own = spec["team_of"][t]
        for m, (mx, mz, my) in mons.items():
            say(f"  straight {t} spawn -> {m} ({'own' if m in own else 'enemy'}): {math.hypot(mx-sx, mz-sz):.0f}")
    G.zones = surface_stats(G, spec, land, zmid, H, W)
    for lim, lab_ in ((0.125, "flat <=1/8"), (0.25, "<=1/4")):
        lab, n = ndi.label(land & (G.slope <= lim))
        sizes = np.sort(ndi.sum(np.ones_like(lab), lab, range(1, n + 1)))[::-1] if n else np.array([])
        big = sizes[sizes >= 64]
        say(f"connected {lab_} patches of >= 64 cols (an 8x8 fight): {len(big)}, covering {big.sum()/land.sum()*100:.1f}% of land; largest five {', '.join(str(int(v)) for v in sizes[:5])}")
    # cross-map fall: does hillside fall toward the map's sides?
    xc = (xa + xb) / 2
    hill = land & (G.slope > 0.25)
    toward = ((G.gx * (np.arange(W)[None, :] + G.x0 - xc)) < 0) & (np.abs(G.gx) > np.abs(G.gz))
    say(f"hillside cells (slope>1/4): {int(hill.sum())} = {hill.sum()/land.sum()*100:.0f}% of land; falling across the map toward its nearer side: "
        f"{(toward & hill).sum()/max(hill.sum(),1)*100:.0f}%; falling along the map (|gz|>|gx|): {((np.abs(G.gz) > np.abs(G.gx)) & hill).sum()/max(hill.sum(),1)*100:.0f}%")
    prof = [(G.x0 + j, float(np.median(G.hi[land[:, j], j]))) for j in range(W) if land[:, j].sum() > 50]
    say("transverse median-height profile (x:h) " + " ".join(f"{x}:{h:.0f}" for x, h in prof[::6]))
    # walked distances
    routes = {}
    for t, (sx, sz) in sp.items():
        st = spawn_starts(G, t)
        dist, prev = dijkstra(G, st)
        distp, prevp = dijkstra(G, st, path_factor=2.0)
        for m, (mx, mz, my) in mons.items():
            c, k = target_cost(G, dist, mx, mz)
            cp, kp = target_cost(G, distp, mx, mz)
            if not np.isfinite(c):
                say(f"  walked {t} -> {m}: not reachable on foot")
                continue
            mt = route_metrics(G, trace(prev, k[0], k[1], W))
            mp = route_metrics(G, trace(prevp, kp[0], kp[1], W))
            routes[(t, m)] = (mt, mp)
            say(f"  walked {t} -> {m}: shortest {mt['L']:.0f} (on path {mt['onpath'].mean()*100:.0f}%, swim {int(mt['wet'].sum())}); "
                f"along paths {mp['L']:.0f} (on path {mp['onpath'].mean()*100:.0f}%, swim {int(mp['wet'].sum())}), climb total {mp['climb']:.0f}")
        reach = np.isfinite(dist)
        say(f"  {t}: land reachable on foot from spawn (up 1, down 4, swimming allowed): {(reach & land).sum()/land.sum()*100:.0f}%")
        G.reach |= reach
    G.routes = routes
    # paths
    if G.path.any():
        from skimage.morphology import skeletonize
        say("paths:")
        sk = skeletonize(G.path)
        edt = ndi.distance_transform_edt(G.path)
        wid = 2 * edt[sk] - 1
        say(f"  path area {int(G.path.sum())} columns ({G.path.sum()/land.sum()*100:.1f}% of land), centre-line length ~{int(sk.sum())}; width median {np.median(wid):.1f}, p25 {pct(wid,25):.1f}, p75 {pct(wid,75):.1f}, p90 {pct(wid,90):.1f}")
        n_sk = ndi.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1
        junc, ends = sk & (n_sk >= 3), sk & (n_sk == 1)
        jl, nj = ndi.label(ndi.binary_dilation(junc, iterations=2))
        say(f"  centre-line junction clusters {nj}, end points {int(ends.sum())}")
        G.ends = [G.xz(int(a), int(b)) for a, b in zip(*np.nonzero(ends))]
        G.junctions = [G.xz(int(a), int(b)) for a, b in ndi.center_of_mass(junc, jl, range(1, nj + 1))] if nj else []
        pr = sk.copy()
        for _ in range(6):                                   # prune spurs shorter than 6
            nn = ndi.convolve(pr.astype(int), np.ones((3, 3), int), mode="constant") - 1
            pr &= ~(nn <= 1)
        nn = ndi.convolve(pr.astype(int), np.ones((3, 3), int), mode="constant") - 1
        pends = [G.xz(int(a), int(b)) for a, b in zip(*np.nonzero(pr & (nn == 1)))]
        G.path_ends = pends
        G._pends_pending = True
        say(f"  slope on path cells: median {np.median(G.slope[G.path]):.3f}, p90 {pct(G.slope[G.path],90):.3f}; share <=1/8: {(G.slope[G.path]<=0.125).mean()*100:.0f}%, <=1/4: {(G.slope[G.path]<=0.25).mean()*100:.0f}%")
    for (t, m), (mt, mp) in routes.items():
        if m not in spec["team_of"][t]:
            for lab_, r in (("along paths", mp), ("shortest", mt)):
                tv = r["turns"]
                say(f"  route {t}->{m} {lab_}: {r['L']:.0f} long; heading change per 10 blocks median {np.median(tv):.0f} deg, p75 {pct(tv,75):.0f}, p90 {pct(tv,90):.0f}; "
                    f"rise per 40 median {np.median(r['rises']):.1f}, p75 {pct(r['rises'],75):.1f}, max {r['rises'].max():.0f}; height {r['hh'].min():.0f}..{r['hh'].max():.0f}; "
                    f"grade along the route over 8 blocks <=1/8 on {(r['grade8']<=0.125).mean()*100:.0f}% of its length, <=1/4 on {(r['grade8']<=0.25).mean()*100:.0f}%, >1/2 on {(r['grade8']>0.5).mean()*100:.0f}%")
    # peaks
    say("peaks (prominence on the 1-sigma smoothed terrain, land only):")
    pk = sorted([p for p in prominence(land, G.hs) if p[1] >= 3], key=lambda p: -p[1])
    say("  counts by prominence: " + ", ".join(f">={th}: {sum(1 for p in pk if p[1] >= th)}" for th in (3, 5, 10, 20)))
    G.peaks = []
    real = []
    for k, prom, hgt in pk:
        el, area, dx, dz = elongation(land, G.hs, k, hgt - max(prom / 2, 2))
        if area >= 9:                        # a one-column spike (a pillar, a post) is not a peak
            real.append((k, prom, hgt, el, area, dx, dz))
    say("  without spikes (upper half >= 9 cols): " + ", ".join(f">={th}: {sum(1 for p in real if p[1] >= th)}" for th in (3, 5, 10, 20)))
    for k, prom, hgt, el, area, dx, dz in real[:12]:
        i, j = divmod(int(k), W)
        x, z = G.xz(i, j)
        G.peaks.append((x, z, hgt, prom, el, dx, dz))
        say(f"  peak ({x},{z}) h {hgt:.0f} prom {prom:.0f}; upper half {area} cols, {dx} x {dz} (x by z), elongation {el:.1f}")
    # cliffs
    step = neighbour_drop(G)
    drop = G.hi - ndi.minimum_filter(np.where(G.land, G.hi, 999), size=5)
    ctop = land & (step >= 4)
    cl, nc = ndi.label(ctop, structure=np.ones((3, 3)))
    cliffs, keep = [], []
    for c in range(1, nc + 1):
        m = cl == c
        if m.sum() < 6:
            continue
        keep.append(c)
        zz, xx = np.nonzero(m)
        ht = drop[m]
        behind = ndi.binary_dilation(m, iterations=3) & land & ~m & (G.hi >= np.median(G.hi[m]) - 1)
        flat_behind = (G.slope[behind] <= 0.25).mean() if behind.any() else 0
        cliffs.append((int(m.sum()), float(np.median(ht)), int(ht.max()), int(xx.mean() + G.x0), int(zz.mean() + G.z0), G.reach[m].mean(), flat_behind))
    cliffs.sort(key=lambda c: -c[0])
    say(f"cliffs (a step >= 4 between neighbours, groups of >= 6 top cells): {len(cliffs)} groups, {sum(c[0] for c in cliffs)} top cells")
    if cliffs:
        say(f"  drop within 2 blocks: median over groups {np.median([c[1] for c in cliffs]):.0f}, max {max(c[2] for c in cliffs)}; group length median {np.median([c[0] for c in cliffs]):.0f}")
    for c in cliffs[:10]:
        say(f"  cliff at ({c[3]},{c[4]}): {c[0]} top cells, drop median {c[1]:.0f} max {c[2]}, top reachable on foot {c[5]*100:.0f}%, ground on top walkable (<=1/4) {c[6]*100:.0f}%")
    G.cliffmask = np.isin(cl, keep)
    # monuments
    say("monument surroundings:")
    for m, (mx, mz, my) in mons.items():
        ring = G.disk(mx, mz, 6) & ~G.disk(mx, mz, 3) & land
        h0 = np.median(G.hi[ring])
        ok = land & (np.abs(G.hi - h0) <= 2) & (G.slope <= 0.25)
        seed = G.disk(mx, mz, 6) & ok
        lab, _ = ndi.label(ok & G.disk(mx, mz, 40))
        plat = np.isin(lab, list(set(np.unique(lab[seed])) - {0}))
        r16 = G.disk(mx, mz, 16) & land
        dz_ = G.hi[r16] - h0
        say(f"  {m}: monument y {my}, ground ring y {h0:.0f}; level walkable area joined to it (+-2, slope<=1/4, within 40) {int(plat.sum())} cols; "
            f"within r16 higher by >=4: {(dz_>=4).mean()*100:.0f}%, lower by >=4: {(dz_<=-4).mean()*100:.0f}%, range {dz_.min():.0f}..{dz_.max():.0f}; "
            f"path within 10: {'yes' if (G.path & G.disk(mx, mz, 10)).any() else 'no'}")
    # water
    say("water:")
    wl, nw = ndi.label(G.wet)
    from skimage.morphology import skeletonize
    for c in sorted(range(1, nw + 1), key=lambda c: -(wl == c).sum())[:4]:
        m = wl == c
        zz, xx = np.nonzero(m)
        edt = ndi.distance_transform_edt(m)
        wd = 2 * edt[skeletonize(m)] - 1
        say(f"  water body {int(m.sum())} cols, x {xx.min()+G.x0}..{xx.max()+G.x0}, z {zz.min()+G.z0}..{zz.max()+G.z0}; width median {np.median(wd):.0f}, p90 {pct(wd,90):.0f}; surface y {np.median(G.hi[m]):.0f}")
    bridged = (G.g["water"] >= 0) & (G.g["water"] < G.g["ground"]) & ~G.wet
    say(f"  bridged/covered water columns {int(bridged.sum())}; of them path {int((bridged & G.path).sum())}")
    bl_, nbr = ndi.label(G.bridge, structure=np.ones((3, 3)))
    brs = []
    for c in range(1, nbr + 1):
        m = bl_ == c
        if m.sum() >= 4:
            zz, xx = np.nonzero(m)
            brs.append(f"({int(xx.mean())+G.x0},{int(zz.mean())+G.z0}) {int(m.sum())} cols {np.ptp(xx)+1}x{np.ptp(zz)+1}")
    say(f"  decks walked over water (bridges, >= 4 cols): {len(brs)}: " + "; ".join(brs[:14]))
    for (t, m), (mt, mp) in routes.items():
        if m not in spec["team_of"][t]:
            w = mp["wet"].astype(int)
            say(f"  route {t}->{m} along paths enters water {int((np.diff(w) == 1).sum())} times, swims {int(w.sum())} blocks in all")
    # caves
    say("caves (walkable air >= 2 high at least 3 below terrain, not under a building):")
    cave = (G.g["cave"] >= 0) & (G.g["cave"] <= G.g["terr"] - 3) & ~G.struct & (G.g["caveair"] >= 2) & land
    cl, ncv = ndi.label(cave, structure=np.ones((3, 3)))
    G.cave = np.zeros_like(cave)
    G.entr = []
    tot = 0
    cf = G.g["cave"]
    for c in sorted(range(1, ncv + 1), key=lambda c: -(cl == c).sum()):
        m = cl == c
        if m.sum() < 25:
            continue
        G.cave |= m
        tot += int(m.sum())
        zz, xx = np.nonzero(m)
        ring = ndi.binary_dilation(m, structure=np.ones((3, 3))) & ~cave & G.land
        el = np.zeros_like(m)
        for i, j in zip(*np.nonzero(ring)):
            a0, a1, b0, b1 = max(i - 1, 0), min(i + 2, H), max(j - 1, 0), min(j + 2, W)
            sub = m[a0:a1, b0:b1]
            if sub.any() and (np.abs(cf[a0:a1, b0:b1][sub] - G.hi[i, j]) <= 2).any():
                el[i, j] = True
        lab2, ne = ndi.label(el, structure=np.ones((3, 3)))
        cents = [G.xz(int(a), int(b)) for a, b in ndi.center_of_mass(el, lab2, range(1, ne + 1))] if ne else []
        G.entr += cents
        desc = []
        for (ex, ez) in cents:
            dm = min((math.hypot(ex - mx, ez - mz), mn) for mn, (mx, mz, my) in mons.items()) if mons else (0, "-")
            ds = min((math.hypot(ex - sx, ez - sz) for (sx, sz) in sp.values()), default=0)
            desc.append(f"({ex},{ez}) {dm[0]:.0f} from {dm[1]}, {ds:.0f} from a spawn")
        say(f"  cave {int(m.sum())} cols, x {xx.min()+G.x0}..{xx.max()+G.x0}, z {zz.min()+G.z0}..{zz.max()+G.z0}, floor y median {int(np.median(cf[m]))} (terrain {int(np.median(G.hi[m]))}), "
            f"air volume {int(G.g['caveair'][m].sum())}, ores/precious in those columns {int(G.g['ores'][m].sum())}; entrances {ne}: " + "; ".join(desc[:8]))
    say(f"  cave footprint total {tot} cols ({tot/land.sum()*100:.1f}% of land)")
    # structures
    say("structures meeting terrain (built footprint >= 12 cols):")
    sl, ns = ndi.label(G.struct, structure=np.ones((3, 3)))
    rows = []
    for c in range(1, ns + 1):
        m = sl == c
        if m.sum() < 12:
            continue
        ring = ndi.binary_dilation(m, iterations=4) & ~m & land & ~G.struct
        foot = G.g["terr"][m]
        foot = foot[foot >= 0]
        if ring.sum() < 5 or not len(foot):
            continue
        rh = G.hi[ring]
        base = np.median(foot)
        zz, xx = np.nonzero(m)
        rows.append((int(m.sum()), int(xx.mean() + G.x0), int(zz.mean() + G.z0), float(np.ptp(foot)),
                     float(rh.max() - rh.min()), float(rh.max() - base), float(base - rh.min()), (G.slope[ring] > 0.25).mean()))
    rows.sort(key=lambda r: -r[0])
    if rows:
        say(f"  {len(rows)} buildings; terrain range under footprint median {np.median([r[3] for r in rows]):.0f}; ring (1-4 out) range median {np.median([r[4] for r in rows]):.0f}, "
            f"ring rises above footprint median {np.median([r[5] for r in rows]):.0f}, falls below {np.median([r[6] for r in rows]):.0f}; ring hillside share median {np.median([r[7] for r in rows])*100:.0f}%")
        say(f"  buildings with terrain >= 3 above the footprint on some side: {np.mean([r[5]>=3 for r in rows])*100:.0f}%; on a level footprint (range <= 1): {np.mean([r[3]<=1 for r in rows])*100:.0f}%")
        for r in rows[:12]:
            say(f"   building {r[0]} cols at ({r[1]},{r[2]}): footprint terrain range {r[3]:.0f}, ring range {r[4]:.0f} (+{r[5]:.0f}/-{r[6]:.0f}), ring hillside {r[7]*100:.0f}%")
    if getattr(G, "path_ends", None):
        say("path ends (centre line, spurs < 6 pruned) and what lies within reach of each:")
        bl = G.struct
        kinds = Counter()
        for (x, z) in G.path_ends:
            near = []
            if any(math.hypot(x - mx, z - mz) <= 16 for (mx, mz, my) in mons.values()):
                near.append("monument")
            if any(math.hypot(x - sx, z - sz) <= 24 for (sx, sz) in sp.values()):
                near.append("spawn")
            i, j = G.ij(x, z)
            if bl[max(i - 9, 0):i + 10, max(j - 9, 0):j + 10].any():
                near.append("building")
            if any(math.hypot(x - ex, z - ez) <= 12 for (ex, ez) in G.entr):
                near.append("cave entrance")
            if G.wet[max(i - 7, 0):i + 8, max(j - 7, 0):j + 8].any():
                near.append("water")
            if x - G.x0 <= 8 or G.x0 + W - 1 - x <= 8 or not G.land[max(i - 8, 0):i + 9, max(j - 8, 0):j + 9].all():
                near.append("map edge")
            kinds[near[0] if near else "nothing"] += 1
        say("  " + ", ".join(f"{k}: {v}" for k, v in kinds.most_common()) + f" (of {len(G.path_ends)}; first match in the order monument, spawn, building, cave entrance, water, edge)")
    render(G)
    with open(os.path.join(RENDERS, f"{name}-numbers.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")
    return G


# ---------------------------------------------------------------- Fire and Ice (block list, colour-coded wool)

FNI_HALF = (-15, 104, -56, 101)
FNI_COLOURS = {"mountain (light blue)": [(35, 3)], "flatter (yellow)": [(35, 4)], "floor (light grey, below y 40)": [(35, 8)],
               "retaining wall (lime/green)": [(35, 5), (35, 13)], "pit ramp (purple)": [(35, 10)], "opening (magenta)": [(35, 2)]}
FNI_RGB = {(35, 3): (120, 170, 230), (35, 4): (230, 210, 90), (35, 8): (170, 170, 170), (35, 5): (120, 200, 60),
           (35, 13): (60, 120, 40), (35, 10): (140, 60, 190), (35, 2): (220, 80, 200), (35, 0): (245, 245, 245),
           (35, 14): (200, 50, 50), (35, 1): (240, 140, 40), (35, 15): (30, 30, 30), (49, 0): (40, 0, 60)}


def fni_layers():
    """Per-column top y of chosen colours inside the author's half: white lane floor, purple pit, building."""
    with open(MAPS["fni"]["blocks"]) as fh:
        raw = json.load(fh)
    x0, x1, z0, z1 = FNI_HALF
    H, W = z1 - z0 + 1, x1 - x0 + 1
    lanef = np.full((H, W), -1)
    for x, y, z, i, d in raw:
        if x0 <= x <= x1 and z0 <= z <= z1 and i == 35 and d == 0:
            lanef[z - z0, x - x0] = max(lanef[z - z0, x - x0], y)
    return lanef


def analyse_fni():
    G = Grid("fni")
    H, W = G.hi.shape
    x0, x1, z0, z1 = FNI_HALF
    half = np.zeros_like(G.land)
    half[z0 - G.z0:z1 - G.z0 + 1, x0 - G.x0:x1 - G.x0 + 1] = True
    land = G.land & half
    top, topd, gh = G.g["top"], G.g["topd"], G.hi
    say(f"=== {MAPS['fni']['title']} ===")
    zs, xs = np.nonzero(G.land)
    say(f"whole (half + turned copy): x {xs.min()+G.x0}..{xs.max()+G.x0} ({np.ptp(xs)+1}), z {zs.min()+G.z0}..{zs.max()+G.z0} ({np.ptp(zs)+1}); aspect {(np.ptp(zs)+1)/(np.ptp(xs)+1):.2f}; "
        f"columns with blocks {int(G.land.sum())}, empty in box {int((~G.land).sum())}")
    say(f"author's half x {x0}..{x1}, z {z0}..{z1}: columns with blocks {int(land.sum())}")
    cmask = {}
    for lab_, ids in FNI_COLOURS.items():
        m = np.zeros_like(land)
        for i, d in ids:
            m |= (top == i) & (topd == d)
        if "floor" in lab_:
            m &= gh < 40
        cmask[lab_] = m & land
    terrain = np.zeros_like(land)
    for m in cmask.values():
        terrain |= m
    terrain |= ((top == 35) & (topd == 14) & (gh < 30)) | (top == 7)
    building = land & ~terrain
    cmask["building (stone family, roofs)"] = building
    say("slope classes by the top colour (% of that colour's columns: flat<=1/8 | gentle | hillside | >1), median slope, height range:")
    for lab_, m in cmask.items():
        n, sh = classify(G.slope, m)
        if n:
            say(f"  {lab_:34s} n={n:5d}  " + "  ".join(f"{v:5.1f}" for v in sh) + f"   median {np.median(G.slope[m]):.2f}, y {gh[m].min()}..{gh[m].max()} (median {np.median(gh[m]):.0f})")
    n, sh = classify(G.slope, terrain & land)
    say(f"  {'all terrain colours':34s} n={n:5d}  " + "  ".join(f"{v:5.1f}" for v in sh))
    for lim, lab_ in ((0.125, "flat <=1/8"), (0.25, "<=1/4")):
        lab, nn = ndi.label(terrain & land & (G.slope <= lim))
        sizes = np.sort(ndi.sum(np.ones_like(lab), lab, range(1, nn + 1)))[::-1] if nn else np.array([])
        big = sizes[sizes >= 64]
        say(f"connected {lab_} terrain patches >= 64 cols: {len(big)}, covering {big.sum()/max((terrain & land).sum(),1)*100:.1f}% of terrain; largest five {', '.join(str(int(v)) for v in sizes[:5])}")
    # peaks on terrain only
    hs_t = G.hs
    pk = sorted([p for p in prominence(terrain & land, hs_t) if p[1] >= 3], key=lambda p: -p[1])
    real = []
    for k, prom, hgt in pk:
        el, area, dx, dz = elongation(terrain & land, hs_t, k, hgt - max(prom / 2, 2))
        if area >= 9:
            real.append((k, prom, hgt, el, area, dx, dz))
    say("terrain peaks (no spikes): " + ", ".join(f">={th}: {sum(1 for p in real if p[1] >= th)}" for th in (3, 5, 10, 20)))
    G.peaks = []
    for k, prom, hgt, el, area, dx, dz in real[:8]:
        i, j = divmod(int(k), W)
        x, z = G.xz(i, j)
        G.peaks.append((x, z, hgt, prom, el, dx, dz))
        say(f"  peak ({x},{z}) h {hgt:.0f} prom {prom:.0f}; upper half {area} cols, {dx} x {dz}, elongation {el:.1f}")
    # bunker: the largest building component, terrain against its outline by side
    lab, nb = ndi.label(building, structure=np.ones((3, 3)))
    sizes = ndi.sum(building, lab, range(1, nb + 1))
    bk = lab == (int(np.argmax(sizes)) + 1)
    zz, xx = np.nonzero(bk)
    say(f"bunker (largest built footprint): {int(bk.sum())} cols, x {xx.min()+G.x0}..{xx.max()+G.x0}, z {zz.min()+G.z0}..{zz.max()+G.z0}; roof/top y median {np.median(gh[bk]):.0f}")
    ring1 = ndi.binary_dilation(bk, iterations=1) & ~bk & land
    ring6 = ndi.binary_dilation(bk, iterations=6) & ~bk & land & terrain
    rh = gh[ring1]
    say(f"  terrain/ground touching the bunker outline (1 out): {int(ring1.sum())} cols; height y p10 {pct(rh,10):.0f}, median {np.median(rh):.0f}, p90 {pct(rh,90):.0f}; "
        f"share at or above y 40 (bunker buried to mid-height or more): {(rh>=40).mean()*100:.0f}%, at y 20-26 (open at the ground floor y 23): {((rh>=20)&(rh<=26)).mean()*100:.0f}%")
    cz, cx = zz.mean(), xx.mean()
    for side, sel in (("west (-x)", lambda i, j: j < cx and abs(j - cx) > abs(i - cz)), ("east (+x, valley)", lambda i, j: j > cx and abs(j - cx) > abs(i - cz)),
                      ("north (-z)", lambda i, j: i < cz and abs(i - cz) >= abs(j - cx)), ("south (+z)", lambda i, j: i > cz and abs(i - cz) >= abs(j - cx))):
        pts = [(i, j) for i, j in zip(*np.nonzero(ring1)) if sel(i, j)]
        if pts:
            v = np.array([gh[i, j] for i, j in pts])
            say(f"  side {side:18s}: {len(v)} cols, touching ground y median {np.median(v):.0f}, range {v.min()}..{v.max()}")
    say(f"  terrain within 6 of the bunker: slope classes " + "  ".join(f"{v:.0f}%" for v in classify(G.slope, ring6)[1]) + f"; height range {gh[ring6].min()}..{gh[ring6].max()}")
    # pit
    pit = cmask["pit ramp (purple)"]
    zz, xx = np.nonzero(pit)
    lanef = fni_layers()
    say(f"purple pit ahead of the core: {int(pit.sum())} cols visible from above, x {xx.min()+G.x0}..{xx.max()+G.x0}, z {zz.min()+G.z0}..{zz.max()+G.z0}; floor y {gh[pit].min()}, top of ramp y {gh[pit].max()}")
    around = ndi.binary_dilation(pit, iterations=4) & ~pit & land & terrain
    say(f"  ground within 4 of the pit: y median {np.median(gh[around]):.0f}, p10 {pct(gh[around],10):.0f}, p90 {pct(gh[around],90):.0f}  -> pit depth below its rim ~{np.median(gh[around]) - gh[pit].min():.0f}")
    # ramp profile along x on the pit's middle row
    row = int(np.median(zz))
    ramp = [(j + G.x0, gh[row, j]) for j in range(W) if pit[row, j]]
    say("  pit floor along x at z=%d: " % (row + G.z0) + " ".join(f"{x}:{y}" for x, y in ramp[::2]))
    # lane
    lz, lx = np.nonzero(lanef >= 0)
    say(f"wool lane floor (white, under cover): {len(lz)} cols, x {lx.min()+x0}..{lx.max()+x0}, z {lz.min()+z0}..{lz.max()+z0}, y {lanef[lanef>=0].min()}..{lanef[lanef>=0].max()}")
    for x in (94, 98):
        prof = [(z, lanef[z - z0, x - x0]) for z in range(-20, 54, 4) if lanef[z - z0, x - x0] >= 0]
        say(f"  lane floor along z at x={x}: " + " ".join(f"{z}:{y}" for z, y in prof))
    prof = [(x, lanef[-16 - z0, x - x0]) for x in range(58, 104, 4) if lanef[-16 - z0, x - x0] >= 0]
    say("  lane floor along x at z=-16: " + " ".join(f"{x}:{y}" for x, y in prof))
    i, j = 53 - G.z0, 97 - G.x0
    win = land[i - 6:i + 7, j - 6:j + 7] & terrain[i - 6:i + 7, j - 6:j + 7]
    say(f"  ground around the lane corner (97,53) where the lane surfaces: y median {np.median(gh[i-6:i+7, j-6:j+7][win]):.0f}, range {gh[i-6:i+7, j-6:j+7][win].min()}..{gh[i-6:i+7, j-6:j+7][win].max()}")
    # cliffs = retaining walls and mountain faces
    step = neighbour_drop(G)
    for lab_ in ("retaining wall (lime/green)", "mountain (light blue)", "flatter (yellow)"):
        m = cmask[lab_] & (step >= 4)
        say(f"  {lab_}: columns with a step >= 4 to a neighbour {int(m.sum())}, step median {np.median(step[m]) if m.any() else 0:.0f}, max {step[m].max() if m.any() else 0}")
    G.fni = dict(cmask=cmask, building=building, terrain=terrain, lanef=lanef, bunker=bk)
    render_fni(G)
    with open(os.path.join(RENDERS, "fni-numbers.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


def render_fni(G, scale=3):
    from PIL import Image, ImageDraw
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    H, W = G.hi.shape
    top, topd, gh = G.g["top"], G.g["topd"], G.hi
    img = np.zeros((H, W, 3))
    img[:] = (150, 140, 130)
    for k, c in FNI_RGB.items():
        img[(top == k[0]) & (topd == k[1])] = c
    lo, hi_ = np.percentile(gh[G.land], [1, 99])
    t = np.clip((G.hs - lo) / (hi_ - lo), 0, 1)[..., None]
    img = img * (0.45 + 0.55 * t) * (0.6 + 0.5 * hillshade(G.hs * 1.5)[..., None])
    img[~G.land] = (20, 20, 25)
    img = np.clip(img, 0, 255).astype(np.uint8)
    pad = 40
    im0 = Image.fromarray(np.transpose(img, (1, 0, 2))[::-1].copy()).resize((H * scale, W * scale), Image.NEAREST)
    im = Image.new("RGB", (H * scale, W * scale + pad), (20, 20, 25))
    im.paste(im0, (0, pad))
    d = ImageDraw.Draw(im)

    def P(x, z):
        return ((z - G.z0) * scale + scale / 2, (W - 1 - (x - G.x0)) * scale + scale / 2 + pad)
    for m, (x, z, y) in MAPS["fni"]["monuments"].items():
        X, Y = P(x, z)
        d.ellipse([X - 7, Y - 7, X + 7, Y + 7], outline=(255, 255, 255), width=2)
        d.text((X + 9, Y - 4), m, fill=(255, 255, 255))
    for x, z, h, prom, el, dx, dz in G.peaks[:6]:
        X, Y = P(x, z)
        d.polygon([(X, Y - 7), (X - 6, Y + 5), (X + 6, Y + 5)], outline=(0, 0, 0), fill=(255, 255, 255))
    for lab_, zz_ in (("section A", 27), ("section B", -16)):
        a, b = P(G.x0, zz_), P(G.x0 + W - 1, zz_)
        d.line([a, b], fill=(255, 255, 0), width=1)
        d.text((a[0] + 3, b[1] + 2), lab_, fill=(255, 255, 0))
    a, b = P(96, -20), P(96, 60)
    d.line([a, b], fill=(0, 255, 255), width=1)
    d.text((b[0] + 3, b[1] - 12), "section C (x=96)", fill=(0, 255, 255))
    d.text((6, 4), "Fire and Ice: the author's half (z -56..101) and the copy turned 180 degrees. z left to right, x bottom to top. Top block colour = the author's drawing code, "
                   "shaded by height.", fill=(255, 255, 255))
    d.text((6, 20), "Light blue mountain, yellow flatter ground, grey floor/roof, green retaining wall, purple pit, magenta opening, red/orange/white lane, black roof. "
                    "Ring = core. Triangle = terrain peak.", fill=(255, 255, 255))
    im.save(os.path.join(RENDERS, "fni-top.png"))
    # sections, from the full block list: highest block, plus lane floor and pit
    lanef = G.fni["lanef"]
    x0h, x1h, z0h, z1h = FNI_HALF
    fig, axes = plt.subplots(3, 1, figsize=(9, 13), gridspec_kw={"height_ratios": [1, 1, 0.8]})
    for ax, (lab_, z) in zip(axes[:2], (("A: across the half at z=27, through core, pit, ramp, valley, lane", 27),
                                         ("B: across the half at z=-16, behind the bunker, over the lane's west arm", -16))):
        i = z - G.z0
        xs = np.arange(W) + G.x0
        sel = (xs >= x0h) & (xs <= x1h)
        hrow = np.where(G.land[i], gh[i], np.nan)
        ax.fill_between(xs[sel], 0, hrow[sel], color="#bbb", step="mid", label="highest block")
        bk = G.fni["building"][i] & sel
        ax.plot(xs[bk], hrow[bk], "s", ms=2, color="#555", label="building top")
        tv = G.fni["cmask"]["mountain (light blue)"][i] | G.fni["cmask"]["flatter (yellow)"][i]
        ax.plot(xs[tv & sel], hrow[tv & sel], ".", ms=4, color="#3a7", label="mountain/flatter terrain top")
        pr = G.fni["cmask"]["pit ramp (purple)"][i]
        ax.plot(xs[pr], hrow[pr], ".", ms=5, color="#82c", label="purple pit/ramp")
        lrow = np.full(W, np.nan)
        if z0h <= z <= z1h:
            for j in range(W):
                x = j + G.x0
                if x0h <= x <= x1h and lanef[z - z0h, x - x0h] >= 0:
                    lrow[j] = lanef[z - z0h, x - x0h]
        ax.plot(xs, lrow, color="#e33", lw=2, label="lane floor (under cover)")
        ax.set_xlim(x0h, x1h)
        ax.set_ylim(0, 95)
        ax.set_aspect("equal")
        ax.set_title(lab_ + " (x on the axis, true scale)", fontsize=9)
        ax.legend(fontsize=6, loc="upper right")
    ax = axes[2]
    j = 96 - G.x0
    zs_ = np.arange(z0h, 60)
    ax.fill_between(zs_, 0, [gh[z - G.z0, j] if G.land[z - G.z0, j] else np.nan for z in zs_], color="#bbb", step="mid", label="highest block")
    ax.plot(zs_, [lanef[z - z0h, 96 - x0h] if lanef[z - z0h, 96 - x0h] >= 0 else np.nan for z in zs_], color="#e33", lw=2, label="lane floor")
    ax.set_aspect("equal")
    ax.set_ylim(0, 70)
    ax.set_title("C: along z at x=96, the lane rising out of the underground to its corner at z 53 (z on the axis, true scale)", fontsize=9)
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(RENDERS, "fni-sections.png"), dpi=90)
    plt.close(fig)


# ---------------------------------------------------------------- renders

def hillshade(hs, az=315, alt=45):
    gz, gx = np.gradient(hs)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gz))
    aspect = np.arctan2(-gx, gz)
    a, al = np.radians(az), np.radians(alt)
    return np.clip(np.sin(al) * np.sin(slope) + np.cos(al) * np.cos(slope) * np.cos(a - aspect), 0, 1)


def base_image(G):
    land = G.land & ~G.wet
    hv = G.hi[land]
    lo, hi_ = np.percentile(hv, 1), np.percentile(hv, 99)
    t = np.clip((G.hs - lo) / max(hi_ - lo, 1), 0, 1)
    stops = np.array([[70, 120, 60], [140, 160, 80], [180, 150, 100], [150, 140, 130], [235, 235, 235]], float)
    pos = t * (len(stops) - 1)
    k = np.clip(pos.astype(int), 0, len(stops) - 2)
    f = (pos - k)[..., None]
    col = stops[k] * (1 - f) + stops[k + 1] * f
    img = col * (0.45 + 0.75 * hillshade(G.hs * 1.5)[..., None])
    img[(G.slope <= 0.125) & land] = img[(G.slope <= 0.125) & land] * 0.6 + np.array([255, 255, 160]) * 0.4
    img[G.wet] = [60, 110, 200]
    img[~G.land] = [20, 20, 25]
    return img


def render(G, scale=3):
    from PIL import Image, ImageDraw
    os.makedirs(RENDERS, exist_ok=True)
    H, W = G.hi.shape
    land = G.land & ~G.wet
    img = base_image(G)
    img[G.struct & land] = [120, 90, 70]
    img[G.path] = [215, 60, 50]
    cav = G.cave & ~G.path
    img[cav] = img[cav] * 0.5 + np.array([200, 120, 255]) * 0.5
    img[G.cliffmask] = [0, 0, 0]
    img = np.clip(img, 0, 255).astype(np.uint8)
    pad = 40
    im0 = Image.fromarray(np.transpose(img, (1, 0, 2))[::-1].copy()).resize((H * scale, W * scale), Image.NEAREST)
    im = Image.new("RGB", (H * scale, W * scale + pad), (20, 20, 25))
    im.paste(im0, (0, pad))
    d = ImageDraw.Draw(im)

    def P(x, z):  # world -> image: z to the right, x upward
        return ((z - G.z0) * scale + scale / 2, (W - 1 - (x - G.x0)) * scale + scale / 2 + pad)
    for (t_, m), (mt, mp) in G.routes.items():
        if m not in MAPS[G.name]["team_of"][t_]:
            d.line([P(x, z) for x, z in zip(mp["px"], mp["pz"])], fill=(255, 255, 255), width=2)
    for (x, z) in G.entr:
        X, Y = P(x, z)
        d.ellipse([X - 5, Y - 5, X + 5, Y + 5], outline=(255, 0, 255), width=2)
    for x, z, h, prom, el, dx, dz in G.peaks[:8]:
        X, Y = P(x, z)
        d.polygon([(X, Y - 7), (X - 6, Y + 5), (X + 6, Y + 5)], outline=(0, 0, 0), fill=(255, 255, 255))
    for t_, (x, z) in MAPS[G.name]["spawns"].items():
        X, Y = P(x, z)
        d.rectangle([X - 7, Y - 7, X + 7, Y + 7], fill=(255, 220, 0), outline=(0, 0, 0))
        d.text((X + 10, Y - 6), f"{t_} spawn", fill=(255, 255, 255))
    for m, (x, z, y) in MAPS[G.name]["monuments"].items():
        X, Y = P(x, z)
        d.ellipse([X - 7, Y - 7, X + 7, Y + 7], fill=(20, 20, 20), outline=(255, 255, 255), width=2)
        d.text((X + 10, Y + 2), m, fill=(255, 255, 255))
    d.text((6, 4), f"{MAPS[G.name]['title']} - z left to right ({G.z0}..{G.z0+H-1}), x bottom to top ({G.x0}..{G.x0+W-1}). "
                   "Pale yellow tint = flat (slope <= 1/8). Red = path blocks. White = route along paths, spawn to enemy monuments.", fill=(255, 255, 255))
    d.text((6, 20), "Black = cliff top (step >= 4). Violet = cave footprint, magenta ring = cave entrance. Brown = building. "
                    "Triangle = peak (top 8 by prominence). Yellow square = spawn, black disc = monument.", fill=(255, 255, 255))
    for z in range((G.z0 // 50 + 1) * 50, G.z0 + H, 50):
        X, _ = P(G.x0, z)
        d.line([(X, im.size[1] - 6), (X, im.size[1])], fill=(255, 255, 255))
        d.text((X + 2, im.size[1] - 16), f"z{z}", fill=(255, 255, 255))
    im.save(os.path.join(RENDERS, f"{G.name}-top.png"))
    sections(G)


def sections(G):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rs = [(k, v) for k, v in G.routes.items() if k[1] not in MAPS[G.name]["team_of"][k[0]]][:3]
    fig, axes = plt.subplots(len(rs) + 1, 1, figsize=(15, 2.4 * (len(rs) + 1)))
    for ax, ((t, m), (mt, mp)) in zip(axes, rs):
        r = mp
        ax.fill_between(r["ss"], 0, r["hh"], color="#c8b48a")
        ax.plot(r["ss"], np.where(r["onpath"], r["hh"], np.nan), color="#d33", lw=2, label="on path")
        ax.plot(r["ss"], np.where(r["wet"], r["hh"], np.nan), color="#36c", lw=3, label="swimming")
        ax.set_ylim(max(r["hh"].min() - 8, 0), r["hh"].max() + 6)
        ax.set_xlim(0, r["L"])
        ax.set_title(f"{t} spawn -> {m}: the route along paths, {r['L']:.0f} blocks walked; height y against distance, true scale", fontsize=9)
        ax.set_aspect("equal")
        ax.legend(fontsize=7, loc="upper right")
    ax = axes[-1]
    xs = np.arange(G.hi.shape[1]) + G.x0
    for m, (mx, mz, my) in list(MAPS[G.name]["monuments"].items())[:2]:
        i = int(round(mz)) - G.z0
        ax.plot(xs, np.where(G.land[i], G.hi[i], np.nan), label=f"across at z={mz:.0f} ({m})")
    zm = np.mean([z for x, z in MAPS[G.name]["spawns"].values()])
    i = int(round(zm)) - G.z0
    ax.plot(xs, np.where(G.land[i], G.hi[i], np.nan), label=f"across the middle, z={zm:.0f}", color="k")
    ax.set_aspect(2)
    ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1))
    ax.set_title("cross-sections: x across the map, height exaggerated x2", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(RENDERS, f"{G.name}-sections.png"), dpi=90)
    plt.close(fig)


if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "extract":
        extract(name)
    elif cmd == "analyse":
        analyse_fni() if name == "fni" else analyse(name)
