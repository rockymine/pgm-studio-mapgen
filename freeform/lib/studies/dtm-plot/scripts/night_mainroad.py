"""Alpine Mining II's main roads as continuous curves, as the author laid them with //road, read off the world.

    python night_mainroad.py      # night/renders/amii-mainroads.png, amii-mainroads.txt

The road blocks (granite, polished granite, brick) are split by width: the //road ribbon is 3 or more wide, the
small paths the author sprayed with the overlay brush at radius 1 are about 2. The wide part is closed across the
short gaps a bridge deck or a house leaves, skeletonised, and each half's main road is the longest walk through
that skeleton (its diameter). The second road is the longest walk through what is left. Each is fitted to the
fewest knots whose spline stays within a block, and measured as the night notes measure a road.
"""
import os
from collections import deque

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.morphology import skeletonize, disk

import night_common as C

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s)


def masks(G, R):
    top, topd = G.g["top"], G.g["topd"]
    raw = np.zeros(top.shape, bool)
    for i, d in R.PATH_IDS["amii"]:
        raw |= (top == i) & (topd == d)
    cl = ndi.binary_closing(raw, np.ones((3, 3)))
    wide = ndi.binary_dilation(ndi.distance_transform_edt(cl) >= 2, iterations=2) & cl
    return raw, cl, wide, cl & ~wide


NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def bfs(sk, start):
    dist = {start: 0.0}
    prev = {start: None}
    q = deque([start])
    while q:
        p = q.popleft()
        for di, dj in NB:
            n = (p[0] + di, p[1] + dj)
            if 0 <= n[0] < sk.shape[0] and 0 <= n[1] < sk.shape[1] and sk[n] and n not in dist:
                dist[n] = dist[p] + 1
                prev[n] = p
                q.append(n)
    far = max(dist, key=dist.get)
    return far, dist, prev


def diameter(sk):
    pts = list(zip(*np.nonzero(sk)))
    if not pts:
        return None
    a, _, _ = bfs(sk, pts[0])
    b, dist, prev = bfs(sk, a)
    path = []
    p = b
    while p is not None:
        path.append(p); p = prev[p]
    return np.array(path[::-1])


def main_roads(G, wide, zlo, zhi, gap=4):
    H, W = wide.shape
    zz = np.arange(H)[:, None] + G.z0
    half = wide & (zz >= zlo) & (zz <= zhi)
    bridged = ndi.binary_closing(half, disk(gap)) | half
    lab, n = ndi.label(bridged, np.ones((3, 3)))
    sizes = ndi.sum(bridged, lab, range(1, n + 1))
    comp = lab == 1 + int(np.argmax(sizes))
    sk = skeletonize(comp)
    roads = []
    left = sk.copy()
    for _ in range(2):
        path = diameter(left)
        if path is None or len(path) < 40:
            break
        roads.append(path)
        cut = np.zeros_like(left)
        cut[path[:, 0], path[:, 1]] = True
        left &= ~ndi.binary_dilation(cut, iterations=4)
        lab2, n2 = ndi.label(left, np.ones((3, 3)))
        if n2 == 0:
            break
        s2 = ndi.sum(left, lab2, range(1, n2 + 1))
        left = lab2 == 1 + int(np.argmax(s2))
    return roads, comp


def cheapest(cost, start, targets):
    """Dijkstra over an 8-connected cost grid from start to the first of targets reached; the cells walked."""
    import heapq
    H, W = cost.shape
    tset = set(map(tuple, targets))
    dist = np.full(cost.shape, np.inf)
    prev = {}
    dist[start] = 0
    pq = [(0.0, start)]
    while pq:
        d, p = heapq.heappop(pq)
        if d > dist[p]:
            continue
        if p in tset:
            path = [p]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return np.array(path[::-1])
        for di, dj in NB:
            n = (p[0] + di, p[1] + dj)
            if 0 <= n[0] < H and 0 <= n[1] < W:
                nd = d + cost[n] * (1.4142 if di and dj else 1.0)
                if nd < dist[n]:
                    dist[n] = nd
                    prev[n] = p
                    heapq.heappush(pq, (nd, n))
    return None


def anchored(G, wide, narrow, start_xz, zlo, zhi):  # start_xz is unused: the main road is anchored at the middle
    """The main road: the cheapest walk from the spawn's nearest road block to the road block nearest the middle,
    on a grid where the wide road costs 1, a brushed path 4, other land 30 and water 60 (a bridge's gap is crossed,
    a field is not). The second road: from the far end of the wide road on the other side of the river to the main
    road or the middle, the same way."""
    H, W = wide.shape
    zz = np.arange(H)[:, None] + G.z0 + np.zeros((1, W))
    side = (zz >= zlo) & (zz <= zhi)
    core = ndi.distance_transform_edt(wide)
    cost = np.where(G.land & ~G.wet, 30.0, 60.0)
    cost[narrow] = 4.0
    cost[wide] = 1.0
    cost[core >= 2] = 0.8                           # keep to the ribbon's middle
    cost[~side] = 1e6
    road = np.argwhere(wide & side)
    mid = -18
    dz = np.abs(road[:, 0] + G.z0 - mid)
    near_mid = road[dz <= dz.min() + 2]
    # the main road: of every end of the road skeleton, the one whose cheapest walk to the middle runs longest on
    # road blocks; a road from the back of the map to the middle, whatever joins it on the way
    sk = skeletonize(wide & side)
    k = np.ones((3, 3)); k[1, 1] = 0
    ends = np.argwhere(sk & (ndi.convolve(sk.astype(int), k, mode="constant") == 1))
    ends = ends[np.abs(ends[:, 0] + G.z0 - mid) > 60]
    best, main = -1, None
    for e in ends:
        r = cheapest(cost, tuple(e), near_mid)
        if r is None:
            continue
        on = int(wide[r[:, 0], r[:, 1]].sum())
        if on > best:
            best, main = on, r
    # the other roads: the largest wide component left away from the roads found, from its end farthest from the
    # middle to the roads found or the middle, the same way
    found = [main]
    for _ in range(3):
        m = np.zeros(wide.shape, bool)
        for r in found:
            m[r[:, 0], r[:, 1]] = True
        far = ndi.distance_transform_edt(~m)
        rest = wide & side & (far > 6)
        lab, n = ndi.label(rest, np.ones((3, 3)))
        if not n:
            break
        sizes = ndi.sum(rest, lab, range(1, n + 1))
        if sizes.max() < 60:
            break
        comp = np.argwhere(lab == 1 + int(np.argmax(sizes)))
        e = comp[np.argmax(np.abs(comp[:, 0] + G.z0 - mid))]
        tgt = np.vstack(found + [near_mid])
        r = cheapest(cost, tuple(e), tgt)
        if r is None:
            break
        found.append(r)
    return found


def study(G, path, wide):
    ij = C.smooth_chain(path, 2.0)
    xz = np.column_stack([ij[:, 1] + G.x0, ij[:, 0] + G.z0])
    h = G.hi[path[:, 0], path[:, 1]].astype(float)
    h = ndi.median_filter(h, 7, mode="nearest")
    dt = ndi.distance_transform_edt(wide)
    w = 2 * dt[path[:, 0], path[:, 1]] - 1
    m = C.measures(xz, h, w)
    chain, _ = C.resample(np.column_stack([xz, h]))
    idx = C.fit_knots(chain[:, :2], tol=1.0)
    sp, at_bend = C.knot_positions(chain[:, :2], idx)
    return xz, h, m, chain, idx, sp, at_bend


def draw(G, R, raw, wide, narrow, studied, path, s=3):
    H, W = G.hi.shape
    terr = G.g["terr"].astype(float)
    terr = np.where(terr < 0, 8, terr)
    hs = R.hillshade(ndi.gaussian_filter(terr, 0.6))
    img = np.stack([hs * 190 + 35] * 3, -1)
    img[G.wet] = [70, 110, 205]
    img[narrow] = [70, 190, 70]
    img[wide] = [215, 90, 70]
    pad = 40
    im0 = Image.fromarray(np.clip(np.transpose(img, (1, 0, 2))[::-1], 0, 255).astype(np.uint8)).resize((H * s, W * s), Image.NEAREST)
    im = Image.new("RGB", (H * s, W * s + pad), (20, 20, 25))
    im.paste(im0, (0, pad))
    d = ImageDraw.Draw(im)

    def P(x, z):
        return ((z - G.z0) * s + s / 2, (W - 1 - (x - G.x0)) * s + s / 2 + pad)
    cols = [(255, 255, 255), (0, 230, 255), (255, 120, 255), (255, 170, 60)]
    for name, chain, idx in studied:
        k = 0 if name.endswith("main") else int(name[-1]) - 1
        d.line([P(x, z) for x, z in chain[:, :2]], fill=cols[k % 4], width=2)
        for x, z in chain[idx, :2]:
            X, Y = P(x, z)
            d.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill=(255, 230, 0), outline=(0, 0, 0))
        X, Y = P(*chain[len(chain) // 3, :2])
        d.text((X + 6, Y - 14), name, fill=cols[k % 4])
    d.text((6, 4), "Alpine Mining II, bare ground (trees, plants and buildings removed; square bumps are house foundations). "
                   "Red: road 3+ wide (//road); green: brushed small paths (about 2).", fill=(255, 255, 255))
    d.text((6, 20), "White: each half's main road from its spawn to the middle as one curve; cyan, magenta: the other roads; yellow: the fewest knots within "
                    "1 block. z left to right, x bottom to top.", fill=(255, 255, 255))
    im.save(path)


def main():
    G, R = C.reference_grid("amii")
    raw, cl, wide, narrow = masks(G, R)
    dtn = ndi.distance_transform_edt(narrow | wide)
    say("Alpine Mining II's road blocks split by width")
    say(f"  road columns (granite, polished granite, brick, gaps of one closed): {int(cl.sum())}; 3+ wide: "
        f"{int(wide.sum())}; narrower (brushed small paths): {int(narrow.sum())}")
    studied = []
    for half, zlo, zhi in (("green", -18, 400), ("orange", -400, -19)):
        spawn = R.MAPS["amii"]["spawns"][half]
        roads = [r for r in anchored(G, wide, narrow, spawn, zlo, zhi) if r is not None]
        for k, path in enumerate(roads):
            name = f"{half} {'main' if k == 0 else 'road ' + str(k + 1)}"
            xz, h, m, chain, idx, sp, at_bend = study(G, path, wide)
            studied.append((name, chain, idx))
            ends = [(int(round(chain[0, 0])), int(round(chain[0, 1]))), (int(round(chain[-1, 0])), int(round(chain[-1, 1])))]
            onroad = float(np.mean(wide[path[:, 0], path[:, 1]]) * 100)
            say(f"  {name}: from {ends[0]} to {ends[1]}, {onroad:.0f}% of it on 3+ wide road blocks; " + C.fmt(m, ["length", "width_median", "turn10_median",
                "turn10_p75", "inflections_per100", "straightest_run", "sinuosity", "rise40_median", "rise40_max"]))
            say(f"      knots within 1 block: {len(idx)} (one per {m['length'] / max(len(idx) - 1, 1):.1f} blocks; spacing "
                f"median {np.median(sp):.0f}, p25 {np.percentile(sp, 25):.0f}, p75 {np.percentile(sp, 75):.0f}; "
                f"{sum(at_bend)}/{len(at_bend)} inner knots at a bend)")
    draw(G, R, raw, wide, narrow, studied, os.path.join(C.RENDERS, "amii-mainroads.png"))
    with open(os.path.join(C.RENDERS, "amii-mainroads.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
