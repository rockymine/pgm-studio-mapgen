"""A board as data: loading its file, the defaults it leaves out, the canvas the steps draw on, and the stages.

A board file is JSON; `boards/README.md` in the DTM study describes it. `load` returns a plain dict with every
section present, so a step reads `bd["tuning"]["min_len"]` and never a module attribute.
"""
from __future__ import annotations

import copy
import json
import math
import os

import numpy as np

from pgmvox.ground import arceon as A

# the first pass and the mesh: how the method was tuned on the large board; a board file overrides any of them
TUNING = dict(
    road_width=4,          # the main path's width (`//road <mat> <width> 2`)
    min_len=3.0,           # no first-pass frame shorter than this
    sliver=4.0,            # a gap to the board's edge under this is not left
    overshoot=4.0,         # a frame aimed at the board's edge runs this far past it
    aim_edge=30.0,         # how far a frame may aim across a flat area to the board's edge
    far_slope=0.8,         # neighbouring far clicks differ in height by at most this a block apart
    min_far=3.0,           # no two far clicks closer than this
    min_near=2.5,          # no two road clicks closer than this
    sliver_flat=8.0,       # nor a far click to a flat area under this: the frame runs on to its rim
    white=7.0,             # land within this of a crest is the mountains' stage
)
SEEDS = {"first pass": 11, "mouth faces": 16, "courses": 1616, "carving": 161, "rocks": 1000, "landforms": 40,
         "shapes": 70}
# how much height a board means to have: the thresholds the first pass and the checks read. "relaxed" is the method
# as it was tuned and changes nothing; "dramatic" is for boards with designed walls of about 20 blocks
RELIEF = {
    "relaxed": dict(far_slope=0.8,     # neighbouring far clicks of the first pass climb at most this a block
                    band_rise=8,       # a band's rise over the path's edge above this is reported
                    fault=4),          # a stray step (off every designed face) of this or more is a fault
    "dramatic": dict(far_slope=1.6, band_rise=20, fault=6),
}
CAVES = dict(headroom=3, cover=3, zone={"wall": 5.0, "shaft": 14.0},
             wind=dict(amp=3.5, waves=[13.0, 21.0, 34.0], vamp=0.8), narrow=[3.6, 4.2], max_slope=0.45,
             mouths={}, passages={}, rooms={}, loops={})
ROCKS = dict(gap=2, items=[], seen_from_road=None)

# each stage's blocks in their own colour, in the world and the pictures: (id, data)
STAGES = {"floor": (35, 8), "path": (172, 0), "flat": (35, 3), "first pass": (35, 5), "peaks": (35, 0),
          "mesh": (35, 1), "painted path": (35, 4), "middle": (35, 10),
          "cave": (35, 6), "rocks": (1, 0), "box": (35, 7), "space": (35, 2), "stair": (35, 9)}
STAGE_ID = {name: i + 1 for i, name in enumerate(STAGES)}


def stage_of(step_name):
    """The stage a step's blocks belong to, read off the step's name."""
    n = step_name.lower()
    if n.startswith("box "):                                 # a held box (held.py), laid with the flat areas
        return "box"
    if n.startswith("space "):                               # a held space (held.py): its gates' aprons
        return "space"
    if "painted" in n:
        return "painted path"
    if "road" in n or "path" in n and "first pass" not in n:
        return "path"
    if "cave" in n:
        return "cave"
    if "middle" in n:
        return "middle"
    if "flat area" in n:
        return "flat"
    if "first pass" in n:
        return "first pass"
    if "peak" in n:
        return "peaks"
    if "mesh" in n:
        return "mesh"
    return "floor"


class Canvas:
    """The block volume, for every block the stage that placed it, and the board's designed faces.

    `designed` is an (nx, nz) bool mask over the volume's columns: True where a face the board means to be steep
    stands (a cliff's or a ring's riser, a wall's face, a box's walls, a cave mouth's face). A step between two
    neighbouring columns counts as designed when either is in it, and the checks count those apart from stray
    steps. Anything that lays such a face marks it with `design`, a mask or (x, z) world columns, padded a block."""

    def __init__(self, box):
        x0, x1 = box["x"]
        z0, z1 = box["z"]
        self.V = A.Volume(x0=x0, z0=z0, nx=x1 - x0 + 1, nz=z1 - z0 + 1, ny=box["height"])
        self.stage = np.zeros(self.V.a.shape, np.uint8)
        self.designed = np.zeros((self.V.nx, self.V.nz), bool)

    def design(self, cols, pad=1):
        """Mark a designed face: `cols` an (nx, nz) mask or (x, z) world columns; `pad` blocks round it too."""
        from scipy import ndimage as ndi
        if isinstance(cols, np.ndarray) and cols.shape == self.designed.shape and cols.dtype == bool:
            m = cols.copy()
        else:
            m = np.zeros_like(self.designed)
            for x, z in cols:
                i, k = int(x) - self.V.x0, int(z) - self.V.z0
                if 0 <= i < self.V.nx and 0 <= k < self.V.nz:
                    m[i, k] = True
        if pad and m.any():
            m = ndi.binary_dilation(m, iterations=pad)
        self.designed |= m
        return int(m.sum())

    def mark(self, name):
        new = (self.V.a != 0) & (self.stage == 0)
        self.stage[new] = STAGE_ID[stage_of(name)]
        self.stage[self.V.a == 0] = 0

    def step(self, name, fn):
        r = fn()
        self.mark(name)
        return r


def blocks_of(a, stage, water=True):
    """World blocks (ids, data) for a copy: each block in its stage's colour, markers as they are, bedrock at y 0,
    and water as water unless `water` is False."""
    ids = np.zeros(a.shape, np.uint16)
    dat = np.zeros(a.shape, np.uint8)
    for name, (bid, d) in STAGES.items():
        sel = stage == STAGE_ID[name]
        ids[sel] = bid
        dat[sel] = d
    for code, (bid, d) in ((A.MARK, (41, 0)), (A.MONUMENT, (49, 0)), (A.SPAWN, (159, 14))):
        sel = a == code
        ids[sel] = bid
        dat[sel] = d
    ids[:, 0, :] = 7
    if water:
        ids[a == A.WATER] = 9
    return ids, dat


def _strip_notes(x):
    if isinstance(x, dict):
        return {k: _strip_notes(v) for k, v in x.items() if k != "notes"}
    if isinstance(x, list):
        return [_strip_notes(v) for v in x]
    return x


def _knots(p):
    """A painted path or crest given as a list of points or as {"knots"/"points": [...], "notes": ...}."""
    if isinstance(p, dict):
        return p.get("knots", p.get("points"))
    return p


def load(path_or_dict):
    """A board file (or an already parsed dict) made whole: defaults filled in, notes dropped, basins and rocks in
    the forms the steps read."""
    if isinstance(path_or_dict, (str, os.PathLike)):
        with open(path_or_dict, encoding="utf8") as f:
            raw = json.load(f)
        name = raw.get("name") or os.path.splitext(os.path.basename(path_or_dict))[0]
    else:
        raw = copy.deepcopy(path_or_dict)
        name = raw.get("name", "board")
    raw = dict(raw)
    painted = [_knots(p) for p in raw.get("painted", [])]
    crests = [_knots(c) for c in raw.get("crests", [])]
    raw = _strip_notes(raw)
    bd = dict(name=name)
    box = dict(raw["box"])
    box.setdefault("floor", 4)
    box.setdefault("height", 64)
    bd["box"] = box
    roads = raw.get("roads") or [raw["road"]]
    bd["roads"] = [dict(knots=[tuple(k) for k in _knots(r)], band=r.get("band") if isinstance(r, dict) else None)
                   for r in roads]
    bd["road"] = bd["roads"][0]["knots"]
    bd["places"] = {k: tuple(v) for k, v in raw["places"].items()}
    bd["middle"] = raw.get("middle")
    bd["symmetry"] = raw.get("symmetry", "half" if bd["middle"] else None)
    bd["gap"] = int(raw.get("gap", 0))
    assert not (bd["gap"] and bd["middle"]), "a board with a gap has void in the middle, not a middle section"
    bd["flats"] = raw.get("flats", [])
    bd["shaped"] = any(F.get("kind") or "outline" in F for F in bd["flats"])   # flats of pgmvox.ground.shaped
    bd["band"] = raw["band"]
    bd["crests"] = [[tuple(p) for p in c] for c in crests]
    bd["edges"] = raw["edges"]
    bd["outline"] = [tuple(p) for p in raw["outline"]] if raw.get("outline") else None
    bd["basins"] = [(b["at"][0], b["at"][1], b["bed"], b["radius"], b.get("water")) for b in raw.get("basins", [])]
    bd["knolls"] = [tuple(k) for k in raw.get("knolls", [])]
    bd["painted"] = [[tuple(k) for k in p] for p in painted]
    rel = raw.get("relief", "relaxed")                       # a profile's name, or {"of": name, key: value, ...}
    if isinstance(rel, dict):
        r = dict(rel)
        nm = r.pop("of", "relaxed")
        bd["relief"] = dict(RELIEF[nm], **r, name=nm + " (changed)" if r else nm)
    else:
        bd["relief"] = dict(RELIEF[rel], name=rel)
    bd["relief_given"] = "relief" in raw
    bd["tuning"] = dict(dict(TUNING, far_slope=bd["relief"]["far_slope"]), **raw.get("tuning", {}))
    bd["seeds"] = dict(SEEDS, **raw.get("seeds", {}))
    caves = raw.get("caves")
    if caves:
        c = copy.deepcopy(CAVES)
        c.update(caves)
        for m in c["mouths"].values():
            m["at"] = tuple(m["at"])
            if "face" in m:
                m["face"] = tuple(m["face"])
        bd["caves"] = c
    else:
        bd["caves"] = None
    bd["boxes"] = raw.get("boxes", [])
    bd["spaces"] = raw.get("spaces", [])
    bd["islands"] = raw.get("islands", [])
    bd["underside"] = raw.get("underside")
    from .landforms import load as _landforms
    bd["landforms"] = _landforms(raw.get("landforms"))
    rocks = raw.get("rocks")
    if rocks:
        r = dict(ROCKS, **rocks)
        r["items"] = expand_rocks(r["items"])
        bd["rocks"] = r
    else:
        bd["rocks"] = None
    return bd


def _ring(cx, cz, r, angles):
    return [(round(cx + r * math.cos(math.radians(a))), round(cz + r * math.sin(math.radians(a)))) for a in angles]


def expand_rocks(items):
    """The rocks as (what, (x, z), brush, why), a ring entry giving one rock per angle round its centre."""
    out = []
    for it in items:
        if "ring" in it:
            rg = it["ring"]
            for p in _ring(rg["centre"][0], rg["centre"][1], rg["radius"], rg["angles"]):
                out.append((it["what"], p, dict(it["brush"]), it.get("why", "")))
        else:
            out.append((it["what"], tuple(it["at"]), dict(it["brush"]), it.get("why", "")))
    return out
