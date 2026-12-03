"""The finished maps as worlds to walk on the build server.

    python to_worlds.py <world-root> [map ...]      # maps: ctw dry hybrid isles ridge snow design16-finished (default all)

Every finished map ends in `pgmvox.scenery.finish.pictures`, which is handed the whole board with its clouds and
biomes. This wraps that one function: the board it is handed is saved and written as `<world-root>/dtm-<map>`
through pgmvox's own writer, and the pictures are skipped (they are committed already). Each map runs in its own
process, since the map scripts keep module state. The spawn is on the ground at the board's middle, under the clouds.
"""
import os
import runpy
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MAPS = {  # name: (script, argv after the script)
    "ctw": ("map_ctw.py", []),
    "dry": ("map_dry.py", []),
    "hybrid": ("finish_hybrid.py", ["temperate"]),
    "isles": ("map_isles.py", []),
    "ridge": ("map_ridge.py", []),
    "snow": ("map_snow.py", []),
    "design16-finished": ("finish16.py", ["mesh"]),
}


def one(name, root):
    dest = os.path.join(root, f"dtm-{name}")
    if os.path.exists(dest) and not os.environ.get("TO_WORLDS_REPLACE"):
        # the writer deletes every region file first: an existing world may hold the author's own edits
        raise SystemExit(f"{dest} exists; refusing to overwrite it (set TO_WORLDS_REPLACE=1 for a world of ours)")
    import numpy as np
    from pgmvox.scenery import finish as F
    from world import write

    script, argv = MAPS[name]
    got = {}

    def pictures(out, w, sky_w, pad, wi, wdt, wb, *a, **k):
        sky_w.biome[pad:pad + w.sx] = wb
        got["w"], got["ground"] = sky_w, (pad, wi)

    F.pictures = pictures
    sys.argv = [script] + argv
    runpy.run_path(os.path.join(HERE, script), run_name="__main__")
    s = got["w"]
    from pgmvox.core.world import _highest
    from pgmvox.core.blocks import NOT_GROUND
    pad, wi = got["ground"]
    top = np.full((s.sx, s.sz), -1)
    top[pad:pad + wi.shape[0]] = _highest(wi, NOT_GROUND)
    cx, cz = s.sx // 2, s.sz // 2
    if top[cx, cz] < 3:                                   # a gap or the floor in the middle: the nearest ground
        X, Z = np.nonzero(top >= 3)
        j = int(np.argmin((X - cx) ** 2 + (Z - cz) ** 2))
        cx, cz = int(X[j]), int(Z[j])
    spawn = (cx + s.x0, int(top[cx, cz]) + 2, cz + s.z0)
    build = tempfile.mkdtemp(prefix=f"dtm-{name}-")
    s.save(build, f"DTM {name}", spawn)
    print(f"== {name}: {s.sx} x {s.sy} x {s.sz} from ({s.x0}, {s.z0}), spawn {spawn} -> {dest}", file=sys.stderr)
    print(write(build, dest), file=sys.stderr)


def main():
    root = sys.argv[1]
    names = sys.argv[2:] or list(MAPS)
    if len(names) == 1 and os.environ.get("TO_WORLDS_CHILD"):
        one(names[0], root)
        return
    for nm in names:
        r = subprocess.run([sys.executable, __file__, root, nm], cwd=HERE, env=dict(os.environ, TO_WORLDS_CHILD="1"),
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        tail = [ln for ln in r.stderr.splitlines() if ln.strip()][-4:]
        print(f"{nm}: {'ok' if r.returncode == 0 else 'FAILED'}\n  " + "\n  ".join(tail), flush=True)


if __name__ == "__main__":
    main()
