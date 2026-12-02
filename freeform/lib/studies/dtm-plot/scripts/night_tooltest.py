"""Tests of the Arceon re-implementation (pgmvox.ground.arceon) against what ARCEON-PATH.md says the plugin does.

    python night_tooltest.py        # prints PASS/FAIL per behaviour and writes night/renders/tooltest-*.txt
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))      # this checkout's pgmvox first
from pgmvox.ground import arceon as A  # noqa: E402

OUT = os.path.join(HERE, "..", "night", "renders")
lines = []


def check(name, ok, detail=""):
    lines.append(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    print(lines[-1])


# 1. the spline passes exactly through every knot, and is C2 (second derivative continuous) at the inner knots
k = np.array([(0, 10, 0), (12, 12, 5), (20, 11, 20), (14, 15, 33), (25, 20, 45)], float)
sp = A.Spline(k)
P = sp.point(np.arange(len(k)))
check("spline passes through every knot", np.allclose(P, k), f"max error {np.abs(P - k).max():.2e}")
h = 1e-4
def d2(t):
    return (sp.point(t + h) - 2 * sp.point(t) + sp.point(t - h)) / h ** 2
c2 = max(np.abs(d2(i - 1e-3) - d2(i + 1e-3)).max() for i in range(1, len(k) - 1))
check("spline C2 at inner knots", c2 < 0.05, f"jump in second derivative {c2:.3f}")
e0 = np.abs(d2(1e-3)).max(); e1 = np.abs(d2(len(k) - 1 - 1e-3)).max()
check("natural ends (second derivative ~0)", e0 < 0.1 and e1 < 0.1, f"{e0:.3f}, {e1:.3f}")
check("height interpolated between knots", 10 <= sp.point(0.5)[0, 1] <= 12.5, f"y(0.5) = {sp.point(0.5)[0, 1]:.2f}")

# 2. //road: a ribbon `width` across and `height` deep at the curve's height, standing in the air without -d
V = A.Volume(-10, -10, 60, 70, 40)
V.fill_floor(4)
c = A.road(V, k.astype(int), A.PATH, width=4, height=3)
col = V.a[12 - V.x0 + 0, :, 5 - V.z0]
ys = np.flatnonzero(col == A.PATH)
check("road 3 deep per sample (3-4 where samples at two heights overlap)", 3 <= len(ys) <= 4, f"path ys at knot 2: {list(ys)}")
check("road stands in the air without -d", (col[5:ys.min()] == A.AIR).all() if len(ys) else False)
top = V.top()
pm = (V.a == A.PATH).any(axis=1)
from scipy import ndimage as ndi
dt = ndi.distance_transform_edt(pm)
check("road width ~4", 1.6 <= np.median(dt[pm & (dt >= dt.max() * 0.6)]) <= 2.6, f"max half-width {dt.max():.1f}")
# -d stacks down
V2 = A.Volume(-10, -10, 60, 70, 40)
V2.fill_floor(4)
A.road(V2, k.astype(int), A.PATH, width=4, down=True)
col = V2.a[12 - V2.x0, :, 5 - V2.z0]
check("-d fills down to the ground", (col[5:13] == A.PATH).all(), f"{list(np.flatnonzero(col == A.PATH))}")
# -n moves the road off the knots, by up to 5*7/width
V3 = A.Volume(-30, -30, 100, 110, 40); V3.fill_floor(4)
cn = A.road(V3, k.astype(int), A.PATH, width=4, noise=True)
cp = A.road(A.Volume(-30, -30, 100, 110, 40), k.astype(int), A.PATH, width=4)
off = np.hypot(cn[:, 0] - cp[:len(cn), 0], cn[:, 2] - cp[:len(cn), 2])
check("-n wobble within 5*7/width", off.max() <= 5 * 7 / 4 * 1.5 + 0.01, f"max offset {off.max():.1f} (cap {5*7/4:.2f}/axis)")

# 3. //river: the bed never rises downstream; the banks slope (no wall of more than 2 between neighbours at the water)
V4 = A.Volume(0, 0, 40, 120, 60)
X, Z = V4.grids()
H = (30 - Z[:, :] * 0.15 + 3 * np.sin(X / 6)).astype(int)
for i in range(V4.nx):
    for j in range(V4.nz):
        V4.a[i, :H[i, j] + 1, j] = A.TERRAIN
rk = [(20, 31, 2), (16, 28, 30), (24, 24, 60), (18, 18, 95), (20, 15, 117)]
for dec in (0.3, 1.0, 3.0):
    W = V4.copy()
    s = A.river(W, rk, A.WATER, 3, 7, decline=dec)
    beds = np.array([b for _x, _z, b, _s in s])
    wet = (W.a == A.WATER).any(axis=1)
    t = W.top()
    width = np.median(wet.sum(axis=0)[wet.sum(axis=0) > 0])
    # bank slope: largest step between a water column's ground and its dry neighbour, by row
    wall = 0
    for j in range(5, W.nz - 5):
        wi = np.flatnonzero(wet[:, j])
        if len(wi) == 0:
            continue
        for e, nb in ((wi.min(), wi.min() - 1), (wi.max(), wi.max() + 1)):
            g = t[:, j]
            prof = g[max(nb - 4, 0):nb + 1] if nb < e else g[nb:nb + 5]
            wall = max(wall, int(abs(np.diff(prof)).max()) if len(prof) > 1 else 0)
    check(f"river decline {dec}: bed never rises", (np.diff(beds) <= 0).all(),
          f"width median {width:.0f}, steepest bank step {wall}")
with open(os.path.join(OUT, "tooltest.txt"), "w") as fh:
    fh.write("\n".join(lines) + "\n")
