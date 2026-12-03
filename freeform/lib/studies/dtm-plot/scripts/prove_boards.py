"""The proof that the boards as data build what the design scripts build: both run, their output diffed line by line.

    python prove_boards.py                    # design 14 and 16: the old script against build_board.py
    python prove_boards.py --against DIR      # the new builder against recordings DIR/fp14.txt, DIR/fp16.txt
    python prove_boards.py --old design16.py  # one old script's fingerprint, as the comparison reads it
    python prove_boards.py --old combine16.py mesh   # combine16's `mesh` variant, against design16-mesh.json

The fingerprint is every printed check line, a sha1 of every step's block array (SHOT lines, one per height-line
map) and of its blocks in their stage colours (BLOCKS lines). The old scripts run with the textured renderer stubbed
out and their maps not drawn. Each run is its own process, since the old scripts rebind each other's attributes.
Exits 1 on any difference.

**combine16.py's `mesh` variant is the proof of a board's `landforms`.** Its noise hook is installed as combine16
installs it, and its report line goes into design 16's report where the board's own line comes, its words
`noise (mesh):` read as `landforms fed to the mesh:`. A recording that is not in `--against`'s directory is run live.
"""
from __future__ import annotations

import difflib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.join(HERE, "..", "boards")
PAIRS = [("design14.py", "design14.json", "fp14.txt"), ("design16.py", "design16.json", "fp16.txt"),
         ("combine16.py mesh", "design16-mesh.json", "fp16-mesh.txt")]


class _IntoDesign16(list):
    """combine16's report: each line goes into design 16's own report, found on the stack, in the board's words."""

    def append(self, line):
        f = sys._getframe(1)
        while f is not None and not (f.f_code.co_name == "main" and f.f_code.co_filename.endswith("design16.py")):
            f = f.f_back
        f.f_locals["report"].append(line.replace("noise (mesh):", "landforms fed to the mesh:"))


def old_fingerprint(script, variant=None):
    """Run an old design script in this process with its renders stubbed, printing its fingerprint. With a
    `variant` the script is combine16.py: its hook for that variant is installed and design 16 run."""
    import hashlib
    import runpy
    import types
    here = os.path.abspath(script)
    sys.path.insert(0, os.path.dirname(here))
    tx = types.ModuleType("textured")
    tx.shoot_blocks = lambda *a, **k: None
    tx.shoot = lambda *a, **k: None
    sys.modules["textured"] = tx
    import design11 as D11

    def top_map(a, path, title, marks, s=6):
        print(f"SHOT {os.path.basename(path)} {title!r} {hashlib.sha1(a.tobytes()).hexdigest()[:16]} {a.shape}")
    D11.top_map = top_map
    _bo = D11.blocks_of

    def blocks_of(a, stage):
        ids, dat = _bo(a, stage)
        print(f"  BLOCKS {hashlib.sha1(ids.tobytes() + dat.tobytes()).hexdigest()[:16]}")
        return ids, dat
    D11.blocks_of = blocks_of
    sys.argv = [here]
    if variant is not None:
        assert variant == "mesh", "only combine16's mesh variant is a board"
        import combine16 as C16
        import tempfile
        C16.mesh_hook(_IntoDesign16())
        C16.D16.OUTDIR = tempfile.mkdtemp()             # its caves.txt is not design 16's
        C16.D16.main()
        return
    runpy.run_path(here, run_name="__main__")


def _run(args):
    r = subprocess.run([sys.executable] + args, cwd=HERE, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr)
        raise SystemExit(f"failed: {' '.join(args)}")
    return r.stdout.splitlines()


def main():
    if len(sys.argv) in (3, 4) and sys.argv[1] == "--old":
        old_fingerprint(*sys.argv[2:])
        return
    against = sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--against" else None
    same = True
    for script, board, rec in PAIRS:
        if against and os.path.exists(os.path.join(against, rec)):
            with open(os.path.join(against, rec), encoding="utf8") as f:
                old = [ln for ln in f.read().splitlines()]
        else:
            old = _run([os.path.abspath(__file__), "--old"] + script.split())
        new = _run(["build_board.py", os.path.join(BOARDS, board), "--fingerprint"])
        diff = list(difflib.unified_diff(old, new, f"{script}", f"build_board.py {board}", lineterm=""))
        shots = sum(ln.startswith("SHOT") for ln in new)
        blocks = sum(ln.lstrip().startswith("BLOCKS") for ln in new)
        if diff:
            same = False
            print(f"{board}: DIFFERS")
            print("\n".join(diff))
        else:
            print(f"{board}: identical, {len(new)} lines ({shots} block hashes, {blocks} stage-colour hashes, "
                  f"{len(new) - shots - blocks} check lines)")
    sys.exit(0 if same else 1)


if __name__ == "__main__":
    main()
