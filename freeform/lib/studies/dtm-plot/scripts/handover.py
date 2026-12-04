"""A stored board built by the stepwise steps and handed to the studio's build (`stepwise.handover`).

    python handover.py <board.json> <out dir> [--mode dtm+ctw] [--version <line>]

Writes ground.json, one step file per shot plus the bare ground the build stands on, places.json and
objectives.json, then reads the directory back and prints its shape, palette and step list.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))

import numpy as np  # noqa: E402

from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import handover as HO  # noqa: E402


def check(out_dir):
    """The hand-over read back: every step's shape and block counts, and the last ground step's blocks."""
    g, arrs = HO.read(out_dir)
    print(f"{g['name']}: symmetry {g['symmetry']} about {g['centre']}, origin {g['origin']}, size {g['size']}, "
          f"palette of {len(g['palette'])}")
    for s in g["steps"]:
        ids, _d = arrs[s["file"]]
        print(f"  {s['file']} {s['kind']:6s} {s['name']}: {ids.shape}, {int((ids != 0).sum())} blocks")
    last = [s for s in g["steps"] if s["kind"] == "ground"][-1]
    ids, _d = arrs[last["file"]]
    u, c = np.unique(ids, return_counts=True)
    print(f"  the last ground step ({last['file']}) holds block ids {dict(zip(u.tolist(), c.tolist()))}")
    return g, arrs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "dtm+ctw"
    version = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else None
    board, out_dir = args[0], args[1]
    built = SW.build(board, say=lambda s: None)
    steps = HO.steps_of(built) + [HO.bare_step(built)]
    HO.write(out_dir, built, steps, HO.places_of(built.board), HO.objectives_of(built.board, mode=mode),
             version=version)
    check(out_dir)


if __name__ == "__main__":
    main()
