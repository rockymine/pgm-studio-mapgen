"""Design 15: caves, on design 13's board. Step 1: where a cave can begin.

    python design15.py                  # renders/design15/

A cave's mouth is the foot of a wall: walkable ground in front of it, the land rising at least WALL blocks within
two blocks behind it, and enough rock further in for a passage 3 high with COVER blocks over it (Alpine Mining II's
caves lie at least 3 under the land, REFERENCES.md). Of those, the ones worth having are near a place a player has
a reason to come from or go to: a monument's entrance 14-17 blocks off (Alpine Mining II's), the spawn, the village,
the middle. Nothing is carved yet: this step only shows the candidates, so the author can choose.
"""
from __future__ import annotations

import contextlib
import io
import math
import os
import sys

import numpy as np

import design11 as D11
import design13 as D13
import textured as TX

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "renders", "design15")
A = D11.A

WALL = 3            # the land rises at least this within two blocks behind the mouth
HEADROOM = 3        # the passage's height
COVER = 3           # rock over the passage's roof, from 4 blocks in
SPACING = 10        # candidates closer than this are one
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def board():
    """Design 13's board, finished (water and all), without its renders."""
    cap = {}
    keep = D11.top_map, TX.shoot_blocks, D11.to_world, sys.argv
    D11.top_map = lambda *a, **k: None
    TX.shoot_blocks = lambda *a, **k: []
    D11.to_world = lambda shots, out: cap.setdefault("shots", shots)
    sys.argv = ["design13", "-"]
    with contextlib.redirect_stdout(io.StringIO()):
        D13.main()
    D11.top_map, TX.shoot_blocks, D11.to_world, sys.argv = keep
    nm, a, _m, st = cap["shots"][-2]                         # "8 water in the lake" (before the marker blocks)
    return a, st


def candidates(a, st):
    V = A.Volume(x0=D11.X0, z0=D11.Z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
    h = V.top().astype(int)
    wet = (a == A.WATER).any(axis=1)
    road = (a == A.PATH).any(axis=1)
    ts = st[np.arange(V.nx)[:, None], h, np.arange(V.nz)[None, :]]
    names = {v: k for k, v in D11.STAGE_ID.items()}
    places = {k: (v[0], v[1]) for k, v in D13.PLACES.items() if k != "lookout"}
    out = []
    for i in range(2, V.nx - 2):
        for k in range(2, V.nz - 2):
            if wet[i, k] or h[i, k] <= D11.FLOOR:
                continue
            for dx, dz in DIRS:
                L = math.hypot(dx, dz)

                def at(t):
                    ii, kk = int(round(i + dx * t / L)), int(round(k + dz * t / L))
                    if not (0 <= ii < V.nx and 0 <= kk < V.nz):
                        return None
                    return ii, kk
                behind = [at(-1), at(-2)]                    # the foot: level ground in front of the mouth
                if None in behind or any(abs(h[q] - h[i, k]) > 1 or wet[q] for q in behind):
                    continue
                q2 = at(2)
                if q2 is None or h[q2] - h[i, k] < WALL:
                    continue
                inner = [at(t) for t in range(4, 9)]
                if None in inner:
                    continue
                need = h[i, k] + HEADROOM + COVER
                cover = min(h[q] for q in inner) - need
                if cover < 0:
                    continue
                x, z = i + D11.X0, k + D11.Z0
                near = {p: math.hypot(x - px, z - pz) for p, (px, pz) in places.items()}
                why, score = [], (h[q2] - h[i, k]) + 0.5 * cover
                dm = near.get("monument", 99)
                if 10 <= dm <= 20:
                    why.append(f"{dm:.0f} from the monument"); score += 6
                for p in ("spawn", "village", "middle"):
                    if near.get(p, 99) <= 22:
                        why.append(f"{near[p]:.0f} from the {p}"); score += 4
                if road[i, k] or any(road[q] for q in behind):
                    why.append("on the road"); score += 2
                out.append(dict(x=x, z=z, y=int(h[i, k]) + 1, dir=(dx / L, dz / L), wall=int(h[q2] - h[i, k]),
                                cover=int(cover), stage=names.get(int(ts[q2]), "?"), why=why, score=score))
    out.sort(key=lambda c: -c["score"])
    kept = []
    for c in out:                                            # the best of each neighbourhood
        if all(math.hypot(c["x"] - o["x"], c["z"] - o["z"]) >= SPACING for o in kept):
            kept.append(c)
    return kept, len(out)


def main():
    a, st = board()
    kept, n = candidates(a, st)
    os.makedirs(OUTDIR, exist_ok=True)
    good = [c for c in kept if c["why"]]
    rest = [c for c in kept if not c["why"]]
    spots = [(c["x"], c["z"], j + 1, (230, 40, 200), c["dir"]) for j, c in enumerate(good)]
    spots += [(c["x"], c["z"], "", (120, 120, 255), c["dir"]) for c in rest]
    D11.top_map(a, os.path.join(OUTDIR, "1-entrances.png"), "1 where a cave can begin (pink: near a place)",
                [("spots", spots)])
    lines = [f"{n} mouths found (foot level for 2 blocks, the land {WALL}+ up within 2, a passage {HEADROOM} high "
             f"with {COVER}+ of rock over it from 4 in); {len(kept)} after keeping the best of each {SPACING} blocks"]
    for j, c in enumerate(good):
        lines.append(f"{j + 1:2d}. ({c['x']},{c['z']}) floor y {c['y']}, into the {c['stage']} wall {c['wall']} high, "
                     f"{c['cover']} spare cover: {', '.join(c['why'])}")
    lines.append(f"and {len(rest)} more mouths with no place near them (blue)")
    open(os.path.join(OUTDIR, "1-entrances.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
