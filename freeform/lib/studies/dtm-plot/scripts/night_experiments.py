"""The single-tool experiments on the night board (loft, v2): the river's settings, the boulder-brush small paths,
the cave, and the path networks on the flat before any terrain (as the making-of's #2).

    python night_experiments.py      # night/renders/exp-*.png, exp-readings.txt
"""
from __future__ import annotations

import math
import os
from collections import deque

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import night_board as B
import night_common as C
import night_layout as L
import night_render as Rn

A = C.A
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def lofted(version=3):
    """The loft v3 board up to the lake: roads, sections, gap fill, lake; no river, cave or spray."""
    roads, river, frames = B.design(0, "meander", version)
    V = B.new_volume()
    J = A.BlockJournal(V)
    J.step("base", lambda: V.fill_floor(L.FLOOR, A.TERRAIN), intent="base")
    B.lay_roads(V, J, roads, down=True)
    B.loft_sections(V, J, frames)
    B.gap_fill(V, J)
    B.fill_lake(V, J)
    return dict(V=V, J=J, roads=roads, river=river, frames=frames)


# ---------------------------------------------------------------- the river

def rivers(base):
    say("== The river: //river water <start> <end> <decline>, knots clicked on the bank; Alpine Mining II's river "
        "(amii-measures.txt): width 6 (p10 4, p90 7), depth 4 (3-5), bank above water 1/3/6 out 1/3/3, banks with a "
        "step of 4+ 19%")
    pics = []
    for dec, s, e, noise, bb in ((1.0, 3, 7, False, False), (1.0, 3, 7, False, True), (0.5, 3, 7, False, True),
                                 (2.0, 3, 7, False, True), (1.0, 3, 7, True, True), (1.0, 2, 4, False, True)):
        V = base["V"].copy()
        J = A.BlockJournal(V)
        B.carve_river(V, J, decline=dec, start=s, end=e, noise=noise, banks_before=bb)
        rows, over = B.river_readings(V, base["river"])
        r = J.rows[-1]
        cut_road = r.cleared.get("path", 0)
        tag = f"decline {dec}, {s}->{e}{', -n' if noise else ''}{'' if bb else ', banks read live'}"
        say(f"  {tag:40s}" + B.fmt_river(rows, over).replace("  river:", "") +
            f"; road blocks cut (bridges needed): {cut_road}; new steep columns {r.surface.new_steep}")
        pics.append((tag, V))
    river_sections(pics, os.path.join(C.RENDERS, "exp-river-sections.png"), base["river"])


def river_sections(pics, path, river, at=(60, 96, 124, 160, 196)):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(len(at), len(pics), figsize=(3.2 * len(pics), 1.6 * len(at)), sharey="row")
    for j, (tag, V) in enumerate(pics):
        for i, z in enumerate(at):
            ax = axes[i, j]
            k = z - V.z0
            near = river[np.argmin(np.abs(river[:, 2] - z))]
            x0 = int(near[0]) - 12
            col = V.a[x0 - V.x0:x0 - V.x0 + 25, :, k]
            img = np.ones((V.ny, 25, 3))
            for m, c in ((A.TERRAIN, (0.55, 0.55, 0.5)), (A.PATH, (0.8, 0.3, 0.2)), (A.WATER, (0.2, 0.4, 0.9))):
                img[(col == m).T] = c
            ylo = max(0, int(near[1]) - 12)
            ax.imshow(img[ylo:ylo + 22][::-1], extent=(x0 - 0.5, x0 + 24.5, ylo - 0.5, ylo + 21.5),
                      interpolation="nearest", aspect="equal")
            ax.tick_params(labelsize=6)
            if i == 0:
                ax.set_title(tag, fontsize=8)
            if j == 0:
                ax.set_ylabel(f"z {z}", fontsize=8)
    fig.suptitle("the river across, at five places, per setting (1 block = 1 square; grey terrain, blue water, red road)",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- the sprayed path

def band_width(V, mat=A.MARK):
    """Width of a sprayed band across its own centre line: 2 x distance to its edge - 1, along the skeleton."""
    from skimage.morphology import skeletonize
    m = (V.a == mat).any(axis=1)
    if not m.any():
        return 0.0, 0
    dt = ndi.distance_transform_edt(m)
    sk = skeletonize(m)
    w = 2 * dt[sk] - 1
    return float(np.median(w)), int(m.sum())


def sprays(base):
    say("")
    say("== The small path: /brush boulder <placeholder> <size> 3, masked to terrain and the surface (#below[0][1]), "
        "a click every 2 blocks along a flown curve. Alpine Mining II's narrow paths: width median 1.0 where 2.5 or "
        "less (26% of its path skeleton); the author: size 3 sprays a band about 7 wide in game")
    flat = A.Volume(-20, -20, 40, 80, ny=20)
    flat.fill_floor(5)
    for radius in (1.2, 2.4):
        ws = []
        for size in (1, 2, 3):
            W = flat.copy()
            B.spray_path(W, A.BlockJournal(W), [(0, 0, -10), (0, 0, 10), (3, 0, 30), (0, 0, 50)], size=size,
                         radius=radius)
            ws.append(band_width(W)[0])
        say(f"  on flat ground, {'1.2 x size/2' if radius == 1.2 else '1.2 x size'}: band width at size 1/2/3 = "
            + "/".join(f"{w:.1f}" for w in ws))
    knots = [(-30, 0, 96), (-34, 0, 90), (-38, 0, 84), (-40, 0, 76), (-38, 0, 66), (-32, 0, 58)]
    pics = []
    for radius, label in ((1.2, "as the pseudocode: radius 1.2 x size/2"), (2.4, "radius 1.2 x size")):
        for size in (1, 2, 3):
            V = base["V"].copy()
            J = A.BlockJournal(V)
            B.spray_path(V, J, knots, size=size, radius=radius)
            w, n = band_width(V)
            say(f"  on the knoll's slopes, size {size}, {label:38s}: band width median {w:.1f}, {n} surface columns; buried blocks "
                f"(placed under the surface): {_buried(V)}")
            pics.append((f"size {size}, r {radius}", V))
    spray_pic(pics, os.path.join(C.RENDERS, "exp-spray.png"), knots)


def _buried(V):
    m = V.a == A.MARK
    above = np.zeros_like(m)
    above[:, :-1, :] = V.a[:, 1:, :] != A.AIR
    return int((m & above).sum())


def spray_pic(pics, path, knots, s=6):
    x0, x1, z0, z1 = -47, -24, 52, 102
    tiles = []
    for tag, V in pics:
        img = Rn.colour(V)[x0 - V.x0:x1 - V.x0 + 1, z0 - V.z0:z1 - V.z0 + 1]
        im = Image.fromarray(img[::-1].copy()).resize(((z1 - z0 + 1) * s, (x1 - x0 + 1) * s), Image.NEAREST)
        d = ImageDraw.Draw(im)
        d.text((4, 2), tag, fill=(255, 255, 255))
        sp = A.Spline(np.asarray(knots, float)).sample(30)
        d.line([((z - z0 + 0.5) * s, (x1 - x + 0.5) * s) for x, _y, z in sp], fill=(255, 230, 0), width=1)
        tiles.append(im)
    W, H = tiles[0].size
    out = Image.new("RGB", (W * 3, H * 2), (0, 0, 0))
    for i, t in enumerate(tiles):
        out.paste(t, ((i % 3) * W, (i // 3) * H))
    out.save(path)


# ---------------------------------------------------------------- the cave

def walk_through(V, a, b):
    """Is there a walk inside the volume's air from a to b: standing cells are air with air above and solid
    below; a step is one block across, up 1 or down 3. Returns (reached, path length)."""
    air = V.a == A.AIR
    solid = A.SOLID[V.a]
    stand = np.zeros_like(air)
    stand[:, 1:-1, :] = air[:, 1:-1, :] & air[:, 2:, :] & solid[:, :-2, :]
    def near_stand(p):
        x, y, z = p[0] - V.x0, p[1], p[2] - V.z0
        best = None
        for dy in range(-4, 5):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    q = (x + dx, y + dy, z + dz)
                    if 0 <= q[0] < V.nx and 0 <= q[1] < V.ny and 0 <= q[2] < V.nz and stand[q]:
                        dd = abs(dx) + abs(dy) + abs(dz)
                        if best is None or dd < best[0]:
                            best = (dd, q)
        return best[1] if best else None
    s, t = near_stand(a), near_stand(b)
    if s is None or t is None:
        return False, -1
    seen = {s: 0}
    dq = deque([s])
    while dq:
        p = dq.popleft()
        if p == t:
            return True, seen[p]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1, -2, -3):
                q = (p[0] + dx, p[1] + dy, p[2] + dz)
                if 0 <= q[0] < V.nx and 0 < q[1] < V.ny - 1 and 0 <= q[2] < V.nz and stand[q] and q not in seen:
                    seen[q] = seen[p] + 1
                    dq.append(q)
                    break
    return False, -1


def caves(base):
    say("")
    say("== The cave: air boulders brushed along a 3-D spline from a mouth in the slope by the river monument toward "
        "the spawn. Alpine Mining II's largest cave (amii-measures.txt): passage width median 4.8 (p25 3.0, p75 5.3), "
        "air standing in a column median 6 (p25 4, p75 8)")
    knots = B.CAVE[3]
    for size, height, every, radius, label in (((3, 3), (3, 3), 2.75, 1.2, "/brush boulder 0 3 3 3, a click every 2.75"),
                                               ((3, 4), (3, 4), 2.5, 1.2, "size 3,4 height 3,4, every 2.5"),
                                               ((4, 6), (3, 5), 2.5, 1.2, "size 4,6 height 3,5, every 2.5"),
                                               ((3, 3), (3, 3), 2.75, 2.4, "size 3 at radius 1.2 x size, every 2.75")):
        V = base["V"].copy()
        J = A.BlockJournal(V)
        n = B.brush_cave(V, J, knots, size=size, height=height, every=every, radius=radius)
        carved = J.rows[-1].cleared.get("terrain", 0)
        w, h = cave_shape(V, base["V"])
        ok, steps = walk_through(V, knots[0], knots[-1])
        mouth = J.rows[-1].surface.cut
        say(f"  {label:44s}: {carved} blocks carved; passage width median {w[0]:.1f} (p25 {w[1]:.1f}, p75 {w[2]:.1f}),"
            f" air in a column median {h[0]:.0f} (p25 {h[1]:.0f}, p75 {h[2]:.0f}); surface opened at {mouth} "
            f"columns; walkable mouth to end: {'yes, ' + str(steps) + ' steps' if ok else 'no'}")
        if label.startswith("size 3 at radius"):
            cave_pic(V, base["V"], knots, os.path.join(C.RENDERS, "exp-cave.png"))


def cave_shape(V, before):
    cav = (before.a != A.AIR) & (V.a == A.AIR)
    col = cav.any(axis=1)
    from skimage.morphology import skeletonize
    dt = ndi.distance_transform_edt(col)
    sk = skeletonize(col)
    w = 2 * dt[sk] - 1
    h = cav.sum(axis=1)[col]
    return (np.median(w), np.percentile(w, 25), np.percentile(w, 75)), \
           (np.median(h), np.percentile(h, 25), np.percentile(h, 75))


def cave_pic(V, before, knots, path, s=5):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cav = (before.a != A.AIR) & (V.a == A.AIR)
    sp = A.Spline(np.asarray(knots, float))
    q = sp.sample(60)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6))
    mat, h = V.top_material()
    x0, x1, z0, z1 = -40, 6, 100, 170
    hm = h[x0 - V.x0:x1 - V.x0 + 1, z0 - V.z0:z1 - V.z0 + 1]
    a1.imshow(hm[::-1], extent=(z0 - 0.5, z1 + 0.5, x0 - 0.5, x1 + 0.5), cmap="terrain", vmin=5, vmax=60)
    cc = cav.any(axis=1)[x0 - V.x0:x1 - V.x0 + 1, z0 - V.z0:z1 - V.z0 + 1]
    a1.contour(np.arange(z0, z1 + 1), np.arange(x0, x1 + 1), cc.astype(float), levels=[0.5], colors="k", linewidths=1)
    a1.plot(q[:, 2], q[:, 0], color="orange", lw=1)
    a1.scatter([k[2] for k in knots], [k[0] for k in knots], c="orange", edgecolors="k", zorder=3)
    a1.set_title("from above: height (colour), the cave's footprint (black), its knots and spline (orange)", fontsize=8)
    a1.set_xlabel("z"); a1.set_ylabel("x")
    # unrolled along the spline: for each sample, the column at that (x, z)
    L_ = len(q)
    img = np.ones((V.ny, L_, 3))
    for j, (x, y, z) in enumerate(q):
        i, k = int(math.floor(x)) - V.x0, int(math.floor(z)) - V.z0
        col = V.a[i, :, k]
        img[col == A.TERRAIN, j] = (0.55, 0.55, 0.5)
        img[col == A.PATH, j] = (0.8, 0.3, 0.2)
        img[cav[i, :, k], j] = (1.0, 0.85, 0.5)
    a2.imshow(img[10:50][::-1], extent=(0, L_, 9.5, 49.5), aspect="auto", interpolation="nearest")
    a2.plot(np.arange(L_), q[:, 1], color="orange", lw=1)
    a2.set_title("unrolled along the spline: terrain grey, road red, carved air pale; the spline's height in orange",
                 fontsize=8)
    a2.set_ylabel("y")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- paths on the flat

def flat_paths():
    say("")
    say("== Paths on the flat, before any terrain (the making-of's #2): the knot rule on three seeds, and the "
        "waypoints alone (G's sweep). Measured off the rastered blocks like Alpine Mining II's roads "
        "(roads-numbers.txt: turn per 10 median 26.4, p75 34.1, inflections per 100 4.3, sinuosity 1.3)")
    keys = ["length", "turn10_median", "turn10_p75", "inflections_per100", "straightest_run", "sinuosity",
            "rise40_median"]
    tiles = []
    for tag, seed, rule in (("rule, seed 0", 0, "meander"), ("rule, seed 1", 1, "meander"),
                            ("rule, seed 2", 2, "meander"), ("waypoints only (G's sweep)", 0, "sweep")):
        roads, river, frames = B.design(seed, rule)
        V = B.new_volume()
        J = A.BlockJournal(V)
        J.step("base", lambda: V.fill_floor(L.FLOOR, A.TERRAIN), intent="base")
        B.lay_roads(V, J, roads, down=True)
        m = (V.a == A.PATH).any(axis=1).T
        lines, _ = C.skeleton_roads(m, min_len=25)
        vals = []
        for e in lines:
            ij = C.smooth_chain(e)
            mm = C.measures(np.column_stack([ij[:, 1], ij[:, 0]]))
            if mm["length"] >= 40:
                vals.append(mm)
        med = {k: float(np.median([v[k] for v in vals if k in v])) for k in keys if any(k in v for v in vals)}
        kn = sum(len(r["knots"]) for r in roads.values())
        say(f"  {tag:28s} {len(vals)} lines of 40+: " + C.fmt(med, keys[1:6]) + f"   knots clicked {kn}")
        b = dict(V=V, roads=roads, frames={}, river=river)
        p = os.path.join(C.RENDERS, f"exp-flat-{seed}-{rule}.png")
        Rn.top(b, p, title=f"paths on the flat: {tag}", frames=False)
        tiles.append(p)


def main():
    base = lofted()
    rivers(base)
    sprays(base)
    caves(base)
    flat_paths()
    with open(os.path.join(C.RENDERS, "exp-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
