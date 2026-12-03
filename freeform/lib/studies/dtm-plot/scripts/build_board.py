"""Build a board from its file with the stepwise lofted method (`pgmvox.ground.stepwise`) and print its checks.

    python build_board.py ../boards/design16.json                # the checks only
    python build_board.py ../boards/design16.json --out DIR      # and every step's height-line map in DIR
    python build_board.py ../boards/design16.json --fingerprint  # and a hash of every step's blocks (prove_boards.py)

It never writes a world and never calls the textured renderer. The checks come in the order design13.py and
design16.py print them; with --fingerprint the hash lines come where fingerprint.py put them, so the output can be
diffed against a recording of the old scripts.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)                     # this checkout's pgmvox before any installed copy

from pgmvox.ground import stepwise as S  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402


def _sha(*arrays):
    return hashlib.sha1(b"".join(x.tobytes() for x in arrays)).hexdigest()[:16]


def run(path, out=None, fingerprint=False, say=print):
    """Build the board at `path`; print its checks (and hashes); write its maps to `out` when given."""
    bd = S.load(path)
    x0, z0, floor = bd["box"]["x"][0], bd["box"]["z"][0], bd["box"]["floor"]
    head = f"{bd['name']}, "
    if out:
        os.makedirs(out, exist_ok=True)

    def draw(stem, title, a, marks):
        if fingerprint:
            say(f"SHOT {stem}.png {title!r} {_sha(a)} {a.shape}")
        if out:
            top_map(a, os.path.join(out, f"{stem}.png"), title, marks, x0, z0, floor, head=head)

    built = S.build(bd, say=lambda line: None)
    for stem, title, a, marks in built.maps:                # made during the build, before the painted paths
        draw(stem, title, a, marks)
    for line in built.lines:
        say(line)
    for name, a, marks, stage in built.shots:
        draw(f"{name.split()[0]}-map", name, a, marks)
        if fingerprint:
            ids, dat = S.blocks_of(a, stage, water=False)
            say(f"  BLOCKS {_sha(ids, dat)}")
    closing = S.closing_lines(built)
    for line in closing[:-1]:
        say(line)
    if fingerprint and bd["middle"]:
        ids, dat = S.blocks_of(*S.whole(built.shots[-1][1], built.shots[-1][3]), water=False)
        say(f"  BLOCKS {_sha(ids, dat)}")
    say(closing[-1])
    for line in built.report:
        say(line)
    if out and built.report:
        with open(os.path.join(out, "caves.txt"), "w", encoding="utf8") as f:
            f.write("\n".join(built.report) + "\n")
    return built


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("board", help="a board file (JSON)")
    ap.add_argument("--out", help="write each step's height-line map here, e.g. ../renders/<board>")
    ap.add_argument("--fingerprint", action="store_true", help="print a hash of every step's blocks")
    a = ap.parse_args()
    run(a.board, a.out, a.fingerprint)


if __name__ == "__main__":
    main()
