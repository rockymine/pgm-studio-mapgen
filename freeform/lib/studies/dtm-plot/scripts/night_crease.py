"""The straight crease the author sees beside the stacked mountain, found in the numbers: `night_read.creases` over
the gullied ridge on its own, with its apron (the gapped and the closed one), and Alpine Mining II's own ground as
the reference.

    python night_crease.py        # night/renders/crease-*.png, crease-readings.txt
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageDraw

import night_amii_sections as SEC
import night_common as C
import night_loft_lab as LAB
import night_read as RD

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def summary(name, h, mask, x0, z0, area):
    lines, brk = RD.creases(h, mask)
    tot = sum(l[4] for l in lines)
    per = tot / max(area, 1) * 1000
    longest = sorted(lines, key=lambda l: -l[4])[:3]
    say(f"{name:46s} straight creases of 15+: {len(lines):3d}, {tot:5.0f} blocks of them ({per:.1f} per 1000 columns); "
        f"longest: " + ", ".join(f"({a + x0},{b + z0})->({c + x0},{d + z0}) {L:.0f}" for a, b, c, d, L in longest))
    return lines, brk


def picture(h, brk, lines, path, title, s=4, x0=0, z0=0):
    from matplotlib.colors import LightSource
    ls = LightSource(azdeg=315, altdeg=45)
    shade = ls.hillshade(h.astype(float), vert_exag=1.0)
    img = np.stack([shade * 200 + 40] * 3, -1)
    img[brk] = img[brk] * 0.6 + np.array([60, 120, 200]) * 0.4
    nx, nz = h.shape
    im = Image.fromarray(np.clip(img[::-1], 0, 255).astype(np.uint8)).resize((nz * s, nx * s), Image.NEAREST)
    out = Image.new("RGB", (nz * s, nx * s + 36), (20, 20, 25))
    out.paste(im, (0, 36))
    d = ImageDraw.Draw(out)
    for a, b, c, dd, L in lines:
        d.line([((b + 0.5) * s, (nx - 1 - a + 0.5) * s + 36), ((dd + 0.5) * s, (nx - 1 - c + 0.5) * s + 36)],
               fill=(255, 60, 40), width=3)
    d.text((6, 4), title, fill=(255, 255, 255))
    d.text((6, 19), f"blue: where the ground's slope breaks; red: the straight runs of 15 blocks or more. z {z0}.."
                    f"{z0 + nz - 1} left to right, x {x0}..{x0 + nx - 1} bottom to top", fill=(200, 200, 200))
    out.save(path)


def main():
    import night_loft_design as D
    import numpy as np
    ref = LAB.Ref()
    truth = SEC.truth_grid(ref)
    struct = ref.struct[SEC.Z0 - ref.G.z0:SEC.Z1 - ref.G.z0 + 1, SEC.X0 - ref.G.x0:SEC.X1 - ref.G.x0 + 1].T
    lines, brk = summary("Alpine Mining II's bare ground (green half)", truth, ~struct, SEC.X0, SEC.Z0, (~struct).sum())
    picture(truth, brk, lines, os.path.join(C.RENDERS, "crease-amii.png"), "Alpine Mining II's bare ground: its breaks")
    for tag, gappy, ring, inset in (("ridge-alone", None, False, None), ("ridge-apron-gapped", True, False, None),
                                    ("ridge-apron-two-rules", False, True, None), ("ridge-apron", False, True, 4)):
        V, J, road = D.setup()
        fb = D.base_frames(road, np.random.default_rng(1))
        B0 = V.copy(); J0 = C.A.BlockJournal(B0); D.loft(B0, J0, "base", fb); base_h = B0.top()
        D.ridge_with_gullies(V, J, fb)
        if gappy is not None:
            fa = D.apron_frames(V, base_h, np.random.default_rng(11), keep_inside=not gappy, inset=inset)
            D.loft(V, J, "apron", fa, ring=ring)
        h = V.top()
        road_m = RD.road_cols(V)
        area = ~road_m
        area[:, :] &= True
        sub = (slice(-24 - V.x0, None), slice(24, 141))                 # the mountain's quarter, east of x -24
        lines, brk = summary(f"design: {tag}", h[sub], ~road_m[sub], -24, 24, (~road_m[sub]).sum())
        picture(h[sub], brk, lines, os.path.join(C.RENDERS, f"crease-{tag}.png"), f"design, {tag}: its breaks",
                x0=-24, z0=24)
    with open(os.path.join(C.RENDERS, "crease-readings.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
