"""The author's work-in-progress screenshot of Alpine Mining II's two main paths on the flat slab
(`night/inputs/amii-wip-main-paths.png`, facing east from (-179, 125, 233)), read into world coordinates.

    python night_wip.py      # night/renders/wip-*.png, wip-paths.json, wip-numbers.txt

1. The slab's four corners in the picture give a homography to the slab's plane: u along it (screen left to right,
   which is +z when facing east), v across (screen top to bottom, which is -x).
2. The pink road pixels are taken by colour, mapped through it, and the slab is placed on the final world by the
   length and z offset that make them overlap the final world's 3+ wide road blocks most (x is the slab's 93 blocks,
   -46..46). The road is raised a block or two above the slab, which the plane ignores.
3. Each of the two paths is skeletonised into one curve, fitted to the fewest knots within a block, and measured.
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

import night_common as C
import night_mainroad as M

SOURCES = {
    # the angled view of both main paths, facing east from (-179, 125, 233)
    "angled": dict(src="amii-wip-main-paths.png", corners={"tl": (156, 340), "tr": (1404, 297), "br": (1507, 765),
                                                         "bl": (39, 826)}, mask_x=1530, paths=2),
    # the main path nearly straight down, from (-159, 143, 182)
    "topdown": dict(src="amii-wip-main-path-topdown.png", corners={"tl": (428, 295), "tr": (1640, 245),
                                                                 "br": (1658, 683), "bl": (445, 731)}, mask_x=1660, paths=1),
}
SRC = CORNERS = None
LIMIT = 25           # pixels a corner may move from where it was read: more fits the raised road, not the slab
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s)


def homography(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    _, _, Vt = np.linalg.svd(np.array(A, float))
    return Vt[-1].reshape(3, 3) / Vt[-1, -1]


def apply(Hm, pts):
    p = np.column_stack([pts, np.ones(len(pts))]) @ Hm.T
    return p[:, :2] / p[:, 2:3]


def pink_xy():
    a = np.asarray(Image.open(SRC).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pink = (r > g + 18) & (g > b + 3) & (r > 100) & (r < 235)
    pink[:, MASK_X:] = False                       # the held item, and the road climbing off the slab
    ys, xs = np.nonzero(pink)
    return np.column_stack([xs, ys]).astype(float), a


def to_uv(corners, xy):
    Hm = homography([corners[k] for k in ("tl", "tr", "br", "bl")], [(0, 0), (1, 0), (1, 1), (0, 1)])
    uv = apply(Hm, xy)
    keep = (uv[:, 0] > -0.03) & (uv[:, 0] < 1.03) & (uv[:, 1] > -0.03) & (uv[:, 1] < 1.03)
    return uv[keep], Hm


def score_of(uv, L, z0, G, target):
    H, W = target.shape
    x = np.round(46 - uv[:, 1] * 92).astype(int)
    z = np.round(z0 + uv[:, 0] * L).astype(int)
    i, j = z - G.z0, x - G.x0
    ok = (i >= 0) & (i < H) & (j >= 0) & (j < W)
    return float(target[i[ok], j[ok]].sum() / len(uv))


def refine(xy, G, wide, L, z0, rounds=6):
    """Coordinate descent over the four corner pixels and the slab's length and offset, scoring the share of road
    pixels on a final road block (dilated by 1)."""
    target = ndi.binary_dilation(wide, iterations=1)
    corners = {k: list(v) for k, v in CORNERS.items()}
    uv, _ = to_uv(corners, xy)
    best = score_of(uv, L, z0, G, target)
    for r in range(rounds):
        step = max(1, 8 >> r)
        for k in corners:
            for axis in (0, 1):
                for dlt in (-step, step):
                    while True:
                        trial = {q: list(v) for q, v in corners.items()}
                        trial[k][axis] += dlt
                        if abs(trial[k][axis] - CORNERS[k][axis]) > LIMIT:
                            break
                        uv, _ = to_uv(trial, xy)
                        sc = score_of(uv, L, z0, G, target)
                        if sc > best + 1e-5:
                            best, corners = sc, trial
                        else:
                            break
        for dL in (-2, -1, 1, 2):
            for dz in (-2, -1, 0, 1, 2):
                uv, _ = to_uv(corners, xy)
                sc = score_of(uv, L + dL, z0 + dz, G, target)
                if sc > best + 1e-5:
                    best, L, z0 = sc, L + dL, z0 + dz
    return corners, L, z0, best


def fit(uv, G, wide):
    """The slab's length L and z0 that put the most road pixels on the final road (dilated by 2)."""
    target = ndi.binary_dilation(wide, iterations=2)
    H, W = target.shape
    best = None
    x = np.round(46 - uv[:, 1] * 92).astype(int)
    for L in range(150, 330, 2):
        for z0 in range(-40, 120, 1):
            z = np.round(z0 + uv[:, 0] * L).astype(int)
            i, j = z - G.z0, x - G.x0
            ok = (i >= 0) & (i < H) & (j >= 0) & (j < W)
            score = target[i[ok], j[ok]].mean() if ok.any() else 0
            if best is None or score > best[0]:
                best = (score, L, z0)
    return best


def paths_of(uv, L, z0, G):
    """The pink pixels in world (x, z), rasterised to columns, split into the two paths."""
    x = 46 - uv[:, 1] * 92
    z = z0 + uv[:, 0] * L
    H, W = G.hi.shape
    m = np.zeros((H, W), bool)
    i, j = np.round(z).astype(int) - G.z0, np.round(x).astype(int) - G.x0
    ok = (i >= 0) & (i < H) & (j >= 0) & (j < W)
    m[i[ok], j[ok]] = True
    m = ndi.binary_closing(m, np.ones((3, 3)))
    m = ndi.binary_opening(m, np.ones((2, 2)))
    lab, n = ndi.label(m, np.ones((3, 3)))
    sizes = ndi.sum(m, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1][:NPATHS]
    out = []
    for k in order:
        comp = lab == k + 1
        sk = skeletonize(comp)
        path = M.diameter(sk)
        out.append((comp, path))
    return m, out


def main():
    global SRC, CORNERS, MASK_X, NPATHS
    allrows = {}
    for tag, spec in SOURCES.items():
        SRC = os.path.join(C.NIGHT, "inputs", spec["src"])
        CORNERS, MASK_X, NPATHS = spec["corners"], spec["mask_x"], spec["paths"]
        say(f"== {tag}: {spec['src']}")
        allrows[tag] = one(tag)
    with open(os.path.join(C.RENDERS, "wip-paths.json"), "w") as fh:
        json.dump(allrows, fh, indent=1)
    with open(os.path.join(C.RENDERS, "wip-numbers.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


def one(tag):
    G, R = C.reference_grid("amii")
    raw, cl, wide, narrow = M.masks(G, R)
    xy, img = pink_xy()
    uv, Hm = to_uv(CORNERS, xy)
    say(f"the screenshot: {len(uv)} road pixels on the slab")
    score, L, z0 = fit(uv, G, wide)
    say(f"by the corners as read off the picture: the slab at x 46..-46, z {z0}..{z0 + L} ({L} long); "
        f"{score * 100:.0f}% of the road pixels within 2 of a final 3+ wide road block")
    corners, L, z0, sc = refine(xy, G, wide, L, z0)
    uv, Hm = to_uv(corners, xy)
    moved = {k: (corners[k][0] - CORNERS[k][0], corners[k][1] - CORNERS[k][1]) for k in corners}
    sc2 = score_of(uv, L, z0, G, ndi.binary_dilation(wide, iterations=2))
    say(f"refined (corners moved by {moved} pixels): z {z0}..{z0 + L} ({L} long); {sc * 100:.0f}% of the road pixels "
        f"within 1 of a final road block, {sc2 * 100:.0f}% within 2")
    m, paths = paths_of(uv, L, z0, G)
    rows = []
    studied = []
    final_near = ndi.distance_transform_edt(~wide)
    for k, (comp, path) in enumerate(paths):
        name = ["upper (east, x+)", "lower (west, x-)"][0 if path[:, 1].mean() + G.x0 > 0 else 1]
        xz, h, mm, chain, idx, sp, at_bend = M.study(G, path, comp)
        d = final_near[path[:, 0], path[:, 1]]
        rows.append(dict(name=name, knots=[[float(a), float(b)] for a, b in chain[idx, :2]],
                         line=[[round(float(a), 1), round(float(b), 1)] for a, b in chain[::2, :2]], **mm))
        studied.append((name, chain, idx))
        say(f"  {name}: " + C.fmt(mm, ["length", "width_median", "turn10_median", "turn10_p75", "inflections_per100",
                                        "straightest_run", "sinuosity"]))
        say(f"      knots within 1 block: {len(idx)} (one per {mm['length'] / max(len(idx) - 1, 1):.1f}; spacing median "
            f"{np.median(sp):.0f}, p25 {np.percentile(sp, 25):.0f}, p75 {np.percentile(sp, 75):.0f})")
        say(f"      against the final world: the WIP centre line lies within 2 of a final 3+ wide road block for "
            f"{np.mean(d <= 2) * 100:.0f}% of its length, median distance {np.median(d):.1f}, p90 {np.percentile(d, 90):.1f}")
    draw(G, R, wide, narrow, m, studied, img, Hm, os.path.join(C.RENDERS, f"wip-{tag}-on-final.png"))
    return dict(L=L, z0=z0, corners=corners, paths=rows)


def draw(G, R, wide, narrow, m, studied, img, Hm, path, s=3):
    H, W = G.hi.shape
    terr = np.where(G.g["terr"] < 0, 8, G.g["terr"]).astype(float)
    hs = R.hillshade(ndi.gaussian_filter(terr, 0.6))
    base = np.stack([hs * 150 + 60] * 3, -1)
    base[G.wet] = [80, 110, 190]
    base[wide] = [150, 150, 150] * 0 + [230, 160, 150]
    base[m] = [200, 50, 40]
    base[m & wide] = [120, 20, 20]
    pad = 40
    im0 = Image.fromarray(np.clip(np.transpose(base, (1, 0, 2))[::-1], 0, 255).astype(np.uint8)).resize((H * s, W * s), Image.NEAREST)
    im = Image.new("RGB", (H * s, W * s + pad), (20, 20, 25))
    im.paste(im0, (0, pad))
    d = ImageDraw.Draw(im)

    def P(x, z):
        return ((z - G.z0) * s + s / 2, (W - 1 - (x - G.x0)) * s + s / 2 + pad)
    for name, chain, idx in studied:
        d.line([P(x, z) for x, z in chain[:, :2]], fill=(255, 255, 255), width=1)
        for x, z in chain[idx, :2]:
            X, Y = P(x, z)
            d.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill=(255, 230, 0), outline=(0, 0, 0))
    d.text((6, 4), "The WIP screenshot's two main paths, rectified onto the final world: dark red where the WIP path lies on a "
                   "final road block, bright red where it does not; pale pink, final road the WIP lacks.", fill=(255, 255, 255))
    d.text((6, 20), "White: each WIP path as one curve; yellow: its fewest knots within a block. z left to right, x bottom to top.",
           fill=(255, 255, 255))
    im.save(path)


if __name__ == "__main__":
    main()
