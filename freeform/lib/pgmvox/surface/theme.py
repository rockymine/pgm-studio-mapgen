"""Themes as data: what a finished board is painted and dressed with, read from `pgmvox/data/themes/<name>.json`.

    th = load("snowy")                       # or a path to a theme file of a board's own
    th["sets"]["road"]                       # {"cell": 4, "blocks": [((1, 1), 35), ...], "soil": ((3, 0), 2)}
    th["house"]                              # a style dict `built.build.house` takes
    colours(th)                              # {biome id: 0xRRGGBB}: the grass colour of each biome it uses

**A theme says what; a board's finish file says where.** A theme holds the biomes, the slope cuts, the block
sets of each part of the ground, the tree pair, the cover mix, the flowers, the snow and the house style. Where
the forest stands, the houses, the copses and the clouds belong to one board and live in its finish file
(`scenery.finish`). A theme names no board and no coordinate.

**A block is written `"NAME:data"` or `"NAME"`, NAME one of `core.blocks.B`'s.** `"STONE:1"` is granite; a
number stands for itself. In a house style a bare `"NAME"` is the block id alone (a stair or a door, whose data
the builder sets), and a list of ids becomes a tuple, as `built.build.STYLES` writes them.

**The ground's parts are named for the temperate theme**: `grass` is the flat band, `dirt` the middle band,
`steep` the band past the last cut, `bed` the lake's floor, `road` the main path, `small path` every painted
path and the hamlet's, `rock` the boulders. A dry theme's `grass` is its sand.
"""
from __future__ import annotations

import json
import os

from pgmvox.core.blocks import B

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
THEMES = os.path.join(DATA, "themes")


def block(v, bare_id=False):
    """(id, data) from "NAME:data", "NAME" or a number; with `bare_id`, a bare "NAME" or number is the id alone."""
    if isinstance(v, int):
        return v if bare_id else (v, 0)
    if isinstance(v, (list, tuple)):
        return (int(v[0]), int(v[1]))
    name, _, d = v.partition(":")
    bid = int(name) if name.isdigit() else getattr(B, name)
    if bare_id and not d:
        return bid
    return (bid, int(d or 0))


def _style(v):
    """A house style's value: blocks resolved, a list of bare ids made a tuple, numbers and flags as they are."""
    if isinstance(v, bool) or v is None or isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        return block(v, bare_id=True)
    out = [_style(x) for x in v]
    return tuple(out) if all(isinstance(x, int) for x in out) else out


def _set(s):
    out = dict(s)
    out["blocks"] = [(block(b), share) for b, share in s["blocks"]]
    if s.get("soil"):
        out["soil"] = (block(s["soil"][0]), int(s["soil"][1]))
    if s.get("inset"):
        out["inset"] = _set(s["inset"])
    return out


def names():
    """The themes pgmvox carries."""
    return sorted(f[:-5] for f in os.listdir(THEMES) if f.endswith(".json"))


def load(name_or_path):
    """A theme, its blocks resolved: by name from pgmvox's themes, or from a path."""
    path = name_or_path if os.path.sep in name_or_path or name_or_path.endswith(".json") \
        else os.path.join(THEMES, name_or_path + ".json")
    with open(path) as f:
        th = json.load(f)
    th["sets"] = {k: _set(v) for k, v in th["sets"].items()}
    th["fill"] = block(th.get("fill", "STONE"))
    if th.get("strata"):
        th["strata"] = [(block(b), w, n) for b, w, n in th["strata"]]
    th["house_says"] = th["house"].pop("says", "")
    th["house"] = {k: _style(v) for k, v in th["house"].items()}
    th["props"] = {k: block(v) for k, v in th.get("props", {"log": "LOG2:0"}).items()}
    th["flowers"] = [tuple(block(b) for b in pair) for pair in th.get("flowers", [])]
    cv = th["cover"]
    cv["on"] = tuple(block(b)[0] for b in cv.get("on", ["GRASS"]))
    if th.get("snow"):
        th["snow"]["on"] = tuple(block(b)[0] for b in th["snow"].get("on", ["GRASS"]))
    th["clouds"]["block"] = block(th["clouds"].get("block", "WOOL"))
    return th


def biomes():
    """{id: {name, grass, foliage, water}} from the studio's biome table, colours as 0xRRGGBB."""
    with open(os.path.join(DATA, "biomes.json")) as f:
        doc = json.load(f)["biomes"]
    return {int(k): dict(v, **{c: int(v[c][1:], 16) for c in ("grass", "foliage", "water")}) for k, v in doc.items()}


def colours(th):
    """{biome id: grass colour} for the biomes a theme's roles name, in the order of its roles."""
    table = biomes()
    return {b: table[b]["grass"] for b in dict.fromkeys(th["biomes"].values())}
