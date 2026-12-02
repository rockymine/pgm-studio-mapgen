"""Alpine Mining II's bare ground as blocks, from the camera of the author's screenshot taken after the loft and
before the river (`night/inputs/amii-after-loft-before-river.png`), so the two can be laid side by side.

    python night_amii_view.py [yaw pitch]     # night/renders/amii-view.png
"""
import os
import sys

import numpy as np

import night_blocks as NB
import night_common as C
import night_mainroad as M

A = C.A


def volume(zlo=-40, zhi=221):
    G, R = C.reference_grid("amii")
    raw, cl, wide, narrow = M.masks(G, R)
    terr = G.g["terr"].astype(int)
    H, W = terr.shape
    i0, i1 = zlo - G.z0, zhi - G.z0
    V = A.Volume(x0=G.x0, z0=zlo, nx=W, nz=i1 - i0 + 1, ny=72)
    for k in range(V.nz):
        for j in range(W):
            t = terr[i0 + k, j]
            if t < 0:
                continue
            V.a[j, :t + 1, k] = A.TERRAIN
            if cl[i0 + k, j]:
                V.a[j, t, k] = A.PATH
            w = G.g["water"][i0 + k, j]
            if G.wet[i0 + k, j] and w > t:
                V.a[j, t + 1:w + 1, k] = A.WATER
    for name, (x, z, y) in R.MAPS["amii"]["monuments"].items():
        if zlo <= z <= zhi:
            i, k = int(np.floor(x)) - V.x0, int(np.floor(z)) - zlo
            V.a[i, y:y + 2, k] = A.MONUMENT
            V.a[i, y:y + 2, k + 1] = A.MONUMENT
    return V


def main():
    yaw = float(sys.argv[1]) if len(sys.argv) > 1 else 135
    pitch = float(sys.argv[2]) if len(sys.argv) > 2 else 28
    V = volume()
    img = NB.render(V.a, os.path.join(C.RENDERS, "amii-view.png"), x0=V.x0, z0=V.z0, yaw=yaw, pitch=pitch,
                    scale=4.5, ylo=0, title="Alpine Mining II finished, bare (trees, plants and houses removed; river and"
                                            " house foundations in it), the green half from the screenshot's side")
    from PIL import Image
    shot = Image.open(os.path.join(C.NIGHT, "inputs", "amii-after-loft-before-river.png"))
    w = 900
    a = shot.resize((w, int(shot.height * w / shot.width)))
    b = img.copy(); b.thumbnail((w, 2000))
    out = Image.new("RGB", (w * 2 + 10, max(a.height, b.height)), (255, 255, 255))
    out.paste(a, (0, 0)); out.paste(b, (w + 10, 0))
    out.thumbnail((1400, 1400))
    out.save(os.path.join(C.RENDERS, "amii-view-beside-screenshot.png"), optimize=True)


if __name__ == "__main__":
    main()
