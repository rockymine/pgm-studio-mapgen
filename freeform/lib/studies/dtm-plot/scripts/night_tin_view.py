"""Alpine Mining II as the triangles the fourth pass saw it as: the TIN drawn over the bare ground from above, one
stretch's frames with the clicks where they cross the triangles' edges, and the TIN itself as a flat-shaded low-poly
surface.

    python night_tin_view.py      # night/renders/tin-plan-*.png, tin-poly-*.png
"""
from __future__ import annotations

import os

import numpy as np

import night_amii_sections as SEC
import night_amii_tin as TN
import night_common as C
import night_loft_lab as LAB


def plan(tin, truth, chain, frames, path, title, s=6):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LightSource
    nx, nz = truth.shape
    fig, ax = plt.subplots(figsize=(nz * s / 100 + 0.4, nx * s / 100 + 0.8), dpi=100)
    ls = LightSource(azdeg=315, altdeg=45)
    shade = ls.hillshade(truth.astype(float), vert_exag=1.0)
    ax.imshow(shade, cmap="gray", origin="lower", extent=(SEC.Z0 - 0.5, SEC.Z0 + nz - 0.5, SEC.X0 - 0.5,
                                                          SEC.X0 + nx - 0.5), alpha=0.9)
    P = tin.P + [SEC.X0, SEC.Z0]
    ax.triplot(P[:, 1], P[:, 0], tin.tri.simplices, color=(0.1, 0.55, 0.85), lw=0.6)
    ax.plot(P[:, 1], P[:, 0], ".", color=(0.05, 0.3, 0.6), ms=2)
    ax.plot(chain[:, 1], chain[:, 0], color=(0.85, 0.35, 0.25), lw=2.5)
    for f in frames:
        ax.plot(f[:, 2], f[:, 0], color=(1.0, 0.65, 0.1), lw=0.8)
        ax.plot(f[:, 2], f[:, 0], "o", color=(1.0, 0.55, 0.0), ms=2.5, mec="k", mew=0.3)
    ax.set_xlim(SEC.Z0, SEC.Z0 + nz - 1); ax.set_ylim(SEC.X0, SEC.X0 + nx - 1)
    ax.set_xlabel("z"); ax.set_ylabel("x")
    ax.set_title(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def poly(tin, path, title, yaw=135, pitch=30, width=1200):
    """The TIN flat-shaded under the block renders' orthographic camera, triangles painted far to near."""
    from PIL import Image, ImageDraw
    import night_blocks as NB
    right, up, d = NB.camera(yaw, pitch)
    P = tin.P + [SEC.X0, SEC.Z0]
    V3 = np.column_stack([P[:, 0], tin.H, P[:, 1]])           # (x, y, z) as the volumes are
    sx, sy = V3 @ right, V3 @ up
    sc = (width - 40) / (sx.max() - sx.min())
    W = width
    Hh = int((sy.max() - sy.min()) * sc) + 70
    img = Image.new("RGB", (W, Hh), (236, 238, 242))
    dr = ImageDraw.Draw(img)
    light = np.array([-0.45, 0.8, -0.4]); light /= np.linalg.norm(light)
    order = np.argsort(-(V3[tin.tri.simplices].mean(axis=1) @ d))
    for t in tin.tri.simplices[order]:
        a, b, c = V3[t]
        n = np.cross(b - a, c - a)
        n /= np.linalg.norm(n) + 1e-9
        if n[1] < 0:
            n = -n
        v = 0.38 + 0.62 * max(0.0, float(n @ light))
        h = float(V3[t, 1].mean())
        tint = 0.85 + 0.25 * min(h / 64.0, 1.0)
        col = tuple(int(min(255, k * v * tint)) for k in (165, 165, 158))
        pts = [((p @ right - sx.min()) * sc + 20, (sy.max() - p @ up) * sc + 50) for p in (a, b, c)]
        dr.polygon(pts, fill=col, outline=(70, 80, 95))
    dr.rectangle([0, 0, W, 36], fill=(20, 20, 25))
    dr.text((8, 12), title, fill=(255, 255, 255))
    img.save(path)


def main():
    import sys
    sys.path.insert(0, os.path.join(C.LIB))
    ref = LAB.Ref()
    chain, knots = SEC.road_of(ref)
    truth = SEC.truth_grid(ref)
    struct = ref.struct[SEC.Z0 - ref.G.z0:SEC.Z1 - ref.G.z0 + 1, SEC.X0 - ref.G.x0:SEC.X1 - ref.G.x0 + 1].T
    rng = np.random.default_rng(0)
    for budget in (150, 300):
        tin = TN.TIN(truth, SEC.X0, SEC.Z0, budget, struct)
        fr = TN.frames_tin(tin, chain, "east", 100, 160, 4, rng) + TN.frames_tin(tin, chain, "west", 100, 160, 4, rng)
        plan(tin, truth, chain, fr, os.path.join(C.RENDERS, f"tin-plan-{budget}.png"),
             f"Alpine Mining II as {budget} triangle vertices over its bare ground (blue), the main road (red);\n"
             f"between z 100 and 160, the loft's frames (orange) with their clicks where they cross the triangles' edges")
        poly(tin, os.path.join(C.RENDERS, f"tin-poly-{budget}.png"),
             f"Alpine Mining II's green half as {budget} triangle vertices, flat-shaded, seen from the south-east (the back mountain upper left, the lake end lower right)")
        print(budget, len(tin.tri.simplices), "triangles")


if __name__ == "__main__":
    main()
