"""Design 16 finished: painted by angle, then a hamlet on paths, a forest of the corpus's spruces, pines, ground
cover, a biome field and clouds, all from pgmvox; no world is written.

    python finish16.py              # design 16 as it stands
    python finish16.py mesh         # design 16 with the studio's landforms fed to its mesh (combine16.py)

Writes `renders/design16-finished/<variant>/`: isometric views of the whole board (both halves) with the biome
tint, the ground cover and the clouds from the south-east and the south-west (`iso-se.png`, `iso-sw.png`; the
north-west view of a board turned about its middle is the south-east view block for block), the south-east one
again without cover or clouds (`iso-se-bare.png`), close views of the forest and the hamlet (`forest.png`,
`hamlet.png`, `hamlet-sw.png`), the biome field as a plan (`biomes.png`), and `paint.txt` with every count. The
pictures are pgmvox's flat colours, not the game's textures; `read.render.biome_tint` says what its tint approximates.

**The paint follows the angle, not the stage, and the angle is smoothed before it is cut.** A column's slope is read
as the studio reads it (Horn's gradient over a window of 2, `pgmvox.surface.terrain.slope_deg`), then blurred with
a gaussian of sigma 1, so a terrace whose risers read 31° and treads 29° by turns no longer paints stripes. Dirt
under 12 columns is opened away and given back to grass. Under a grass or dirt top lie `SOIL` blocks of dirt, then
stone; the steep band is stone to the top. The stage only decides what is not ground: the road, the painted paths,
the rocks, the lake's bed and the markers.

**The blocks are Alpine Mining II's where the author's own recipes are known** (`AMII-MAKING-OF.md`): the road in
granite, polished granite and hardened clay in cells of 4 (#24); the small paths, and the hamlet's, in mushroom cap,
granite and hardened clay (#41); the riverbed in gravel, cobblestone, andesite, dirt and coarse dirt in cells of 3.

**What is dressed on, and with what**: six houses of one style by `built.build.hamlet` (`site`, `house`,
`routes.network` and `pave`); spruces and pines from the corpus by `scenery.trees.forest`, `copses`, `shore` and
`knoll` at the studio's DR-CLAIM distance; `scenery.green.ground_cover` under an fbm field and `flower_fields`; a
biome byte a column; cumulus from `tools/sculpt/models.py` by `surface.terrain.cumulus`. The volume is raised from
64 to 112 so the tall spruces and the clouds fit.

**This file is a thin caller.** The finish is `pgmvox.scenery.finish` with the theme `temperate`
(`pgmvox/data/themes/temperate.json`: the cuts, the block sets, the tree pair, the cover, the house style) and
design 16's placement plan (`../boards/finish/design16.json`: the hamlet's houses, the forest's box, the copses,
the clouds). What is left here is design 16's own: running its script and keeping its checks.
"""
from __future__ import annotations

import contextlib
import io
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if "textured" not in sys.modules:                   # the textured renderer is on the author's machine only
    _tx = types.ModuleType("textured")
    _tx.shoot_blocks = _tx.shoot = lambda *a, **k: None
    sys.modules["textured"] = _tx
os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")   # the corpus's trees load offline

import design11 as D11  # noqa: E402
import design16 as D16  # noqa: E402
from pgmvox.scenery import finish as F  # noqa: E402
from pgmvox.surface import theme as TH  # noqa: E402

OUT = os.path.join(HERE, "..", "renders", "design16-finished")
PLAN = os.path.join(HERE, "..", "boards", "finish", "design16.json")
SY = 112                            # the volume's height once dressed: tall spruces stand 27, clouds sit at 90-105


def capture(variant):
    """Run design 16 (with the landforms fed to its mesh when asked) and keep its finished arrays and its checks."""
    seen = []
    D11.top_map = lambda *a, **k: None
    _bo = D11.blocks_of

    def blocks_of(a, stage):
        seen.append((a, stage))
        return _bo(a, stage)
    D11.blocks_of = blocks_of
    report = []
    if variant == "mesh":
        import combine16 as CB
        CB.mesh_hook(report)
    sys.argv = sys.argv[:1]
    D16.OUTDIR = os.path.join(OUT, variant)                       # design 16's own files land beside the finish
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        D16.main()
    D11.blocks_of = _bo
    halves = [s for s in seen if s[0].shape[2] == seen[0][0].shape[2]]
    return halves[-2], report + buf.getvalue().splitlines()        # 8b, the paths painted on, before the markers


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "none"
    out = os.path.join(OUT, variant)
    os.makedirs(out, exist_ok=True)
    (a, st), checks = capture(variant)
    cols = F.columns(a, st, D11.STAGE_ID, D11.A)
    names = {v: k for k, v in D11.STAGE_ID.items()}
    lines, _w, _m, _done = F.finish(cols, TH.load("temperate"), F.load_plan(PLAN), D16.PLACES, D11.X0, D11.Z0, SY,
                                    f"design 16 finished ({variant})", names, out=out)
    lines.append("design 16's own checks, unchanged by the finish:")
    lines += [ln for ln in checks if ln.startswith(("steps of", "the seam", "noise"))]
    open(os.path.join(out, "paint.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
