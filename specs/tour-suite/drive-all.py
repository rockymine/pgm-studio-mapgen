#!/usr/bin/env python3
"""Drives every tour board through the studio named by PGM_STUDIO_API to an exported world, one after another,
and keeps going past a board that fails. Together the seven boards state every feature `features.py` lists, so a
studio run with coverage on executes the build code each feature reaches.

    PGM_STUDIO_API=http://localhost:<port>/api python3 specs/tour-suite/drive-all.py [--out <dir>] [board ...]

Each board is `tools/drive.py specs/<board> "<Name>" --override --out <dir>/<board>`, its log written to
`<dir>/<board>.log`. The worlds go to `out/tour` unless `--out` names somewhere else. The last lines say which
boards exported and how long each took.
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from features import BOARDS  # noqa: E402

NAMES = {board: "Tour " + board.removeprefix("tour-").capitalize() for board in BOARDS}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=os.path.join(ROOT, "out", "tour"))
    parser.add_argument("boards", nargs="*", default=BOARDS)
    args = parser.parse_args()
    if not os.environ.get("PGM_STUDIO_API"):
        raise SystemExit("set PGM_STUDIO_API to the studio being driven, e.g. http://localhost:7894/api")
    os.makedirs(args.out, exist_ok=True)
    results = []
    for board in args.boards:
        log = os.path.join(args.out, f"{board}.log")
        started = time.monotonic()
        with open(log, "w") as handle:
            done = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "drive.py"),
                                   os.path.join("specs", board), NAMES[board], "--override",
                                   "--out", os.path.join(args.out, board)],
                                  cwd=ROOT, stdout=handle, stderr=subprocess.STDOUT)
        took = time.monotonic() - started
        results.append((board, done.returncode, took))
        print(f"  {board:16} {'exported' if done.returncode == 0 else f'FAILED ({done.returncode})':14} "
              f"{took:6.1f} s   {log}", flush=True)
    failed = [board for board, code, _ in results if code != 0]
    print(f"\n{len(results) - len(failed)} of {len(results)} boards exported"
          + (f"; failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
