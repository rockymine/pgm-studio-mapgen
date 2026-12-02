"""How the author clicked Alpine Mining II's roads: centre lines off the world, the fewest knots that reproduce each
through Arceon's spline, and the brief's measures, against Alpine Mining's gravel path and G's roads.

    python night_roads.py      # night/renders/roads-numbers.txt, amii-knots.png, roads.json
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import night_common as C

TOLS = (1.0, 1.5)
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s)


def roads_of(name, zcut):
    G, R = C.reference_grid(name)
    half = np.zeros_like(G.path)
    H, W = G.path.shape
    zz = np.arange(H)[:, None] + G.z0
    half[:] = zz > zcut
    mask = G.path & half
    lines, sk = C.skeleton_roads(mask)
    dt = ndi.distance_transform_edt(ndi.binary_closing(G.path, np.ones((3, 3))))
    roads = []
    for e in lines:
        ij = C.smooth_chain(e)
        xz = np.column_stack([ij[:, 1] + G.x0, ij[:, 0] + G.z0])
        ii, jj = e[:, 0].astype(int), e[:, 1].astype(int)
        h = G.hi[ii, jj].astype(float)
        h = ndi.median_filter(h, 5, mode="nearest")
        roads.append(dict(xz=xz, h=h, width=2 * dt[ii, jj] - 1))
    return G, R, roads


def knot_study(xz, h):
    chain, _ = C.resample(np.column_stack([xz, h]))
    res = {}
    for tol in TOLS:
        idx = C.fit_knots(chain[:, :2], tol=tol)
        sp, at_bend = C.knot_positions(chain[:, :2], idx)
        dmax, dmean = C.deviation(chain[:, :2], idx)
        # the height through the same knots, against the road's own heights
        k3 = chain[idx]
        spl = C.A.Spline(np.column_stack([k3[:, 0], k3[:, 2], k3[:, 1]]))
        q = spl.sample(60)
        from scipy.spatial import cKDTree
        _, near = cKDTree(q[:, [0, 2]]).query(chain[:, :2])
        herr = np.abs(q[near, 1] - chain[:, 2])
        res[tol] = dict(idx=idx, n=len(idx), spacing=sp, at_bend=at_bend, dmax=dmax, dmean=dmean,
                        herr_median=float(np.median(herr)), herr_p90=float(np.percentile(herr, 90)))
    return chain, res


def g_roads():
    """G's roads as its generator drew them: the knots Chaikin-smoothed twice, at the graded heights."""
    import importlib
    import landscape as Lg
    H, river, surface, roads, laid = Lg.ground()
    out = []
    for name, p, width, (s, level) in roads:
        pts = np.asarray(p, float)
        knots = {"main": Lg.MAIN, "shoulder": Lg.SHOULDER, "shelf": Lg.SHELF, "descent": Lg.DESCENT}[name]
        out.append(dict(name=name, xz=pts, knots=np.asarray(knots, float), width=width,
                        h=np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(level)), level)))
    return out


def draw(G, R, studied, path):
    s = 3
    H, W = G.hi.shape
    img = R.base_image(G)
    img[G.path] = img[G.path] * 0.4 + np.array([230, 80, 60]) * 0.6
    img = np.clip(img, 0, 255).astype(np.uint8)
    pad = 36
    im0 = Image.fromarray(np.transpose(img, (1, 0, 2))[::-1].copy()).resize((H * s, W * s), Image.NEAREST)
    im = Image.new("RGB", (H * s, W * s + pad), (20, 20, 25))
    im.paste(im0, (0, pad))
    d = ImageDraw.Draw(im)

    def P(x, z):
        return ((z - G.z0) * s + s / 2, (W - 1 - (x - G.x0)) * s + s / 2 + pad)
    for n, (chain, res) in enumerate(studied):
        r = res[1.0]
        q = C.spline_xz(chain[r["idx"], :2])
        d.line([P(x, z) for x, z in chain[:, :2]], fill=(255, 255, 255), width=1)
        d.line([P(x, z) for x, z in q], fill=(0, 220, 255), width=2)
        for k, (x, z) in enumerate(chain[r["idx"], :2]):
            X, Y = P(x, z)
            d.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill=(255, 230, 0), outline=(0, 0, 0))
        X, Y = P(*chain[len(chain) // 2, :2])
        d.text((X + 6, Y - 14), f"R{n + 1}", fill=(255, 255, 255))
    d.text((6, 4), "Alpine Mining II, green half: road centre lines (white), the fewest knots (yellow) whose Arceon spline "
                   "(cyan) stays within 1 block of each.", fill=(255, 255, 255))
    d.text((6, 18), f"z left to right ({G.z0}..{G.z0 + H - 1}), x bottom to top. Red tint = road blocks.",
           fill=(255, 255, 255))
    im.save(path)


def main():
    zcut = -18
    G, R, roads = roads_of("amii", zcut)
    say(f"Alpine Mining II, the green half (z > {zcut}): {len(roads)} road centre lines of 25 blocks or more")
    studied = []
    rows = []
    for n, r in enumerate(roads):
        m = C.measures(r["xz"], r["h"], r["width"])
        chain, res = knot_study(r["xz"], r["h"])
        studied.append((chain, res))
        a, b = res[1.0], res[1.5]
        sp = a["spacing"]
        say(f"R{n + 1}: " + C.fmt(m, ["length", "width_median", "turn10_median", "turn10_p75", "inflections_per100",
                                       "straightest_run", "sinuosity", "rise40_median", "rise40_max"]))
        say(f"     knots within 1.0: {a['n']} (spacing median {np.median(sp):.0f}, min {sp.min():.0f}, max {sp.max():.0f};"
            f" {sum(a['at_bend'])}/{len(a['at_bend'])} inner knots at a bend; mean error {a['dmean']:.2f};"
            f" height through the same knots off by median {a['herr_median']:.1f}, p90 {a['herr_p90']:.1f})"
            f"   within 1.5: {b['n']}")
        rows.append(dict(name=f"R{n + 1}", **m, knots10=a["n"], knots15=b["n"],
                         spacing=[float(v) for v in sp], at_bend=a["at_bend"],
                         knots=[[float(v) for v in chain[i]] for i in a["idx"]],
                         line=[[round(float(v), 2) for v in p] for p in chain[::2]]))
    big = [r for r in rows if r["length"] >= 40]
    allsp = np.concatenate([r["spacing"] for r in big])
    say("")
    say(f"All {len(big)} roads of 40+ blocks: total {sum(r['length'] for r in big):.0f} blocks, "
        f"{sum(r['knots10'] for r in big)} knots within 1.0 ({sum(r['knots15'] for r in big)} within 1.5)")
    say(f"  knot spacing: median {np.median(allsp):.0f}, p25 {np.percentile(allsp, 25):.0f}, p75 {np.percentile(allsp, 75):.0f},"
        f" knots per 100 blocks {100 * sum(r['knots10'] for r in big) / sum(r['length'] for r in big):.1f}")
    ab = [v for r in big for v in r["at_bend"]]
    say(f"  inner knots at a bend: {sum(ab)} of {len(ab)}")
    for key in ("turn10_median", "turn10_p75", "inflections_per100", "straightest_run", "sinuosity", "rise40_median",
                "width_median"):
        v = [r[key] for r in big if key in r]
        say(f"  {key}: median over roads {np.median(v):.1f} (range {min(v):.1f}-{max(v):.1f})")

    # Alpine Mining's gravel line, the counter-example
    say("")
    Ga, Ra, aroads = roads_of("am", 72)
    say(f"Alpine Mining, the blue half: {len(aroads)} gravel centre lines of 25+")
    am = []
    for n, r in enumerate(aroads):
        m = C.measures(r["xz"], r["h"], r["width"])
        if m["length"] < 40:
            continue
        chain, res = knot_study(r["xz"], r["h"])
        am.append(dict(**m, knots10=res[1.0]["n"]))
        say(f"A{n + 1}: " + C.fmt(m, ["length", "width_median", "turn10_median", "inflections_per100",
                                       "straightest_run", "rise40_median"]) + f"  knots within 1.0: {res[1.0]['n']}")

    # G
    say("")
    say("G (the failed layout), its four roads as generated:")
    gr = []
    for r in g_roads():
        m = C.measures(r["xz"], r["h"])
        chain, res = knot_study(r["xz"], r["h"])
        gr.append(dict(name=r["name"], **m, knots_given=len(r["knots"]), knots10=res[1.0]["n"]))
        say(f"G {r['name']}: " + C.fmt(m, ["length", "turn10_median", "turn10_p75", "inflections_per100",
                                           "straightest_run", "sinuosity", "rise40_median"])
            + f"  knots given {len(r['knots'])}, needed within 1.0: {res[1.0]['n']}")
    draw(G, R, studied, os.path.join(C.RENDERS, "amii-knots.png"))
    with open(os.path.join(C.RENDERS, "roads.json"), "w") as fh:
        json.dump(dict(amii=rows, am=am, g=gr), fh, indent=1)
    with open(os.path.join(C.RENDERS, "roads-numbers.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
