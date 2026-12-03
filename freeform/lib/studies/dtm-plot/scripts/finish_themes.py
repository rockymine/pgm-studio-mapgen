"""One stepwise board finished in each of pgmvox's themes: the same placement plan, three looks. No world is written.

    python finish_themes.py                          # feat-lake in temperate, snowy and dry
    python finish_themes.py explore-height snowy     # another board, or some of the themes

The board is built by `pgmvox.ground.stepwise` and taken at step 8b, the paths painted on and before the markers;
`boards/finish/<board>.json` says where its hamlet, forest, copses and clouds stand, and `pgmvox/data/themes/` what
each theme paints and plants. Writes `renders/themes/<board>-<theme>/`: the whole board from the south-east and
the south-west with the biome tint, the cover and the clouds, the south-east view bare, the forest and the hamlet
close, the biome field as a plan, and `paint.txt`.
"""
from __future__ import annotations

import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")   # the corpus's trees load offline

from pgmvox.ground import stepwise as S  # noqa: E402
from pgmvox.scenery import finish as F  # noqa: E402
from pgmvox.surface import theme as TH  # noqa: E402

BOARDS = os.path.join(HERE, "..", "boards")
OUT = os.path.join(HERE, "..", "renders", "themes")
SY = 96                             # a 64-high board raised so a pine on its highest ground and the clouds fit


def main():
    board = sys.argv[1] if len(sys.argv) > 1 else "feat-lake"
    themes = sys.argv[2:] or ["temperate", "snowy", "dry"]
    with contextlib.redirect_stdout(io.StringIO()):
        built = S.build(os.path.join(BOARDS, board + ".json"), say=lambda *a: None)
    _n, a, _m, st = next(s for s in built.shots if s[0].startswith("8b"))
    box = built.board["box"]
    places = {k: tuple(v) for k, v in built.board["places"].items()}
    plan = F.load_plan(os.path.join(BOARDS, "finish", board + ".json"))
    names = {v: k for k, v in S.STAGE_ID.items()}
    for name in themes:
        out = os.path.join(OUT, f"{board}-{name}")
        os.makedirs(out, exist_ok=True)
        cols = F.columns(a, st, S.STAGE_ID)
        lines, _w, _m, _d = F.finish(cols, TH.load(name), plan, places, box["x"][0], box["z"][0], SY,
                                     f"{board} finished in the {name} theme", names, out=out)
        lines += ["the board's own checks:"] + S.closing_lines(built)
        with open(os.path.join(out, "paint.txt"), "w", encoding="utf8") as f:
            f.write("\n".join(lines) + "\n")
        print("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
