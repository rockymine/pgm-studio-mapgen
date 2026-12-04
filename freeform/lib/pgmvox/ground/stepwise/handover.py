"""A built board handed to the studio's build: the whole board after every step, its places and its objectives, in
the hand-over format the studio reads.

    from pgmvox.ground.stepwise import handover as HO
    steps = HO.steps_of(built) + [HO.bare_step(built)]
    HO.write(out_dir, built, steps, HO.places_of(built.board), HO.objectives_of(built.board))
    HO.read(out_dir)                         # (ground.json as a dict, {file: (nx, ny, nz) uint16 ids, data})

A hand-over is one directory: `ground.json` (name, symmetry, centre, origin, size, palette, steps), one gzip file
per step of `nx * nz * ny` palette indices laid out `(x * nz + z) * ny + y`, `places.json` (the studio's places
document) and `objectives.json`. Every step file is the whole board as it stood after that step, both halves, in
the world's frame. A step's `kind` is `ground` when it lays or cuts ground and `marks` when its ground is the step
before's; the studio stands its pieces on the last `ground` step, which `bare_step` makes of real blocks alone.
"""
from __future__ import annotations

import gzip
import json
import os
import re

import numpy as np

from pgmvox.ground import arceon as A

from .board import blocks_of

SYMMETRY = {"half": "rot_180", "mirror_z": "mirror_z", "mirror_x": "mirror_x", "cw": "rot_90", None: "none"}
MARKERS = (A.MARK, A.MONUMENT, A.SPAWN)
BEDROCK, STONE, WATER, UNBREAKABLE = (7, 0), (1, 0), (9, 0), (36, 0)


def _whole(built, a):
    """A drawn-frame array of the board made whole in the world's frame: (array, x0, z0)."""
    b = built.board["box"]
    S = built.sym
    if S is None:
        return a, b["x"][0], b["z"][0]
    w = S.whole(a, b["x"][0], b["z"][0])
    return S.world(w, S.wx0, S.wz0)


def step(name, ids, dat, kind):
    """One step as `write` takes it: name, (x, y, z) block ids and data over the whole board, kind."""
    return dict(name=name, ids=ids.astype(np.uint16), dat=dat.astype(np.uint8), kind=kind)


def _ground_of(a):
    return np.isin(a, [A.TERRAIN, A.PATH, A.STONE, A.WATER, *MARKERS])


def steps_of(built, upto=None):
    """Every shot of a build as a step, each block in its stage's colour (the colours the per-step renders use),
    markers as the build lays them, bedrock at y 0 only under ground. A shot whose ground is the shot before's is
    `marks`. `upto` keeps the shots before the first whose name starts with it."""
    out, prev = [], None
    for name, a, _m, st in built.shots:
        if upto and name.startswith(upto):
            break
        wa, x0, z0 = _whole(built, a)
        ws, _x, _z = _whole(built, st)
        ids, dat = blocks_of(wa, ws, water=True)
        open_floor = wa[:, 0, :] == A.AIR
        ids[:, 0, :][open_floor] = 0
        g = _ground_of(wa)
        kind = "marks" if prev is not None and np.array_equal(g, prev) else "ground"
        prev = g
        out.append(step(name, ids, dat, kind))
    return out


def bare(a):
    """A drawn- or whole-frame placeholder array as real blocks: ground stone, water water, markers and the rest
    air, bedrock at y 0 under ground and never under void. Returns (ids, dat)."""
    ids = np.zeros(a.shape, np.uint16)
    dat = np.zeros(a.shape, np.uint8)
    ids[np.isin(a, [A.TERRAIN, A.PATH, A.STONE])] = STONE[0]
    ids[a == A.WATER] = WATER[0]
    ids[:, 0, :][ids[:, 0, :] != 0] = BEDROCK[0]
    return ids, dat


def bare_step(built, name="the bare ground the build stands on", shot=None):
    """The last ground step: the last shot before the markers (or shot `shot`) as stone, water and bedrock."""
    if shot is None:
        names = [s[0] for s in built.shots]
        shot = max(i for i, n in enumerate(names) if not n.startswith("9 "))
    wa, _x, _z = _whole(built, built.shots[shot][1])
    ids, dat = bare(wa)
    return step(name, ids, dat, "ground")


def origin_of(built):
    b = built.board["box"]
    S = built.sym
    if S is None:
        return b["x"][0], b["z"][0]
    a = np.zeros((b["x"][1] - b["x"][0] + 1, 1, b["z"][1] - b["z"][0] + 1), np.uint8)
    _a, x0, z0 = S.world(S.whole(a, b["x"][0], b["z"][0]), S.wx0, S.wz0)
    return x0, z0


def write(out_dir, built, steps, places, objectives, name=None, centre=None, version=None):
    """The hand-over directory: ground.json, step-NN.bin.gz, places.json, objectives.json. Returns ground.json's
    dict."""
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if re.fullmatch(r"step-\d+\.bin\.gz", f):
            os.remove(os.path.join(out_dir, f))
    pairs = {(0, 0): 0}
    for s in steps:
        key = s["ids"].astype(np.uint32) * 16 + s["dat"]
        for k in np.unique(key):
            pairs.setdefault((int(k) // 16, int(k) % 16), len(pairs))
    assert len(pairs) <= 256, f"{len(pairs)} distinct blocks: more than a byte holds"
    lut = {bid * 16 + d: i for (bid, d), i in pairs.items()}
    x0, z0 = origin_of(built)
    shape = steps[0]["ids"].shape
    entries = []
    for j, s in enumerate(steps, 1):
        assert s["ids"].shape == shape
        key = s["ids"].astype(np.uint32) * 16 + s["dat"]
        idx = np.zeros(key.shape, np.uint8)
        for k in np.unique(key):
            idx[key == k] = lut[int(k)]
        fn = f"step-{j:02d}.bin.gz"
        with gzip.open(os.path.join(out_dir, fn), "wb", compresslevel=6) as f:
            f.write(np.ascontiguousarray(idx.transpose(0, 2, 1)).tobytes())
        entries.append(dict(name=s["name"], file=fn, kind=s["kind"]))
    if centre is None:
        centre = [-0.5, -0.5] if built.sym is not None else [x0 + shape[0] / 2, z0 + shape[2] / 2]
    g = dict(name=name or built.board["name"], symmetry=SYMMETRY[built.board.get("symmetry")],
             centre=[float(c) for c in centre], origin=[int(x0), 0, int(z0)],
             size=[int(shape[0]), int(shape[1]), int(shape[2])],
             palette=[list(p) for p, _i in sorted(pairs.items(), key=lambda t: t[1])], steps=entries)
    if version:
        g["version"] = version
    for fn, doc in (("ground.json", g), ("places.json", places), ("objectives.json", objectives)):
        with open(os.path.join(out_dir, fn), "w", encoding="utf8") as f:
            json.dump(doc, f, indent=1)
    return g


def read(out_dir):
    """A hand-over read back: (ground.json, {file: (ids, data)}) with arrays shaped (nx, ny, nz)."""
    with open(os.path.join(out_dir, "ground.json"), encoding="utf8") as f:
        g = json.load(f)
    nx, ny, nz = g["size"]
    pal = np.array(g["palette"], np.uint16)
    out = {}
    for s in g["steps"]:
        with gzip.open(os.path.join(out_dir, s["file"]), "rb") as f:
            idx = np.frombuffer(f.read(), np.uint8).reshape(nx, nz, ny).transpose(0, 2, 1)
        out[s["file"]] = (pal[idx, 0], pal[idx, 1])
    return g, out


# ---- places and objectives ----------------------------------------------------------------------------------
def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _ring(outline):
    return [[int(round(x)), int(round(z))] for x, z in outline]


def _frames_ring(F):
    """A flat written as frames round a centre, as the hull of its frame points turned by its `turn`."""
    from scipy.spatial import ConvexHull
    t = np.radians(F.get("turn", 0))
    c, s_ = np.cos(t), np.sin(t)
    pts = np.array([(F["cx"] + u * c - v * s_, F["cz"] + u * s_ + v * c) for fr in F["frames"] for u, v, *_d in fr])
    hull = pts[ConvexHull(pts).vertices]
    return [[int(round(x)), int(round(z))] for x, z in hull]


def box_corners(b):
    """A held box's footprint as its two corners [[x0, z0], [x1, z1]], inclusive."""
    from pgmvox.volume.held import HeldBox
    cols = np.array(sorted(HeldBox(b).cols()))
    return [[int(cols[:, 0].min()), int(cols[:, 1].min())], [int(cols[:, 0].max()), int(cols[:, 1].max())]]


def places_of(bd, extra=()):
    """The studio's places document for a board: its roads, crests and painted paths as lines, its flats as rings
    (a designed face, given as a line, as a line with no kind), its boxes as rooms, its spaces as halls, lanes and
    stairs, its named points as points, and `extra` places as they are given. One half: the drawn one."""
    out, seen = [], set()

    def put(p):
        base, k = p["id"], 2
        while p["id"] in seen:
            p["id"] = f"{base}-{k}"
            k += 1
        seen.add(p["id"])
        out.append(p)

    for j, r in enumerate(bd["roads"] if "roads" in bd else [bd["road"]]):
        knots = r["knots"] if isinstance(r, dict) else r
        nm = "the road" if j == 0 else f"road {j + 1}"
        put(dict(id=slug(nm), name=nm, shape="line", kind="road",
                 points=[[float(x), float(z), float(y)] for x, y, z in knots]))
    for j, c in enumerate(bd.get("crests", [])):
        pts = c["points"] if isinstance(c, dict) else c
        nm = (c.get("name") if isinstance(c, dict) else None) or f"crest {j + 1}"
        put(dict(id=slug(nm), name=nm, shape="line", kind="crest",
                 points=[[float(x), float(z), float(y)] for x, z, y in pts]))
    for j, p in enumerate(bd.get("painted", [])):
        pts = p["knots"] if isinstance(p, dict) else p
        nm = (p.get("name") if isinstance(p, dict) else None) or f"path {j + 1}"
        put(dict(id=slug(nm), name=nm, shape="line", kind="path",
                 points=[[float(q[0]), float(q[2]), float(q[1])] for q in pts]))
    for F in bd.get("flats", []):
        nm = F.get("name", "flat")
        if "outline" in F and not F.get("kind"):
            put(dict(id=slug(nm), name=nm, shape="ring", kind="flat", floor=int(F["base"]),
                     points=_ring(F["outline"])))
        elif "line" in F:
            put(dict(id=slug(nm), name=nm, shape="line", points=_ring(F["line"])))
        elif "frames" in F and "cx" in F:
            put(dict(id=slug(nm) + "-flat", name=f"the {nm}'s flat", shape="ring", kind="flat", floor=int(F["base"]),
                     points=_frames_ring(F)))
    for b in bd.get("boxes", []):
        put(dict(id=slug(b["name"]), name=b["name"], shape="box", kind="room", floor=int(b["floor"]),
                 points=box_corners(b)))
    for s in bd.get("spaces", []):
        fl = s.get("floor", s.get("from"))
        if isinstance(fl, dict):
            fl = min(p[2] for p in fl["along"])
        put(dict(id=slug(s["name"]), name=s["name"], shape="ring", kind=s.get("kind", "hall"), floor=int(fl),
                 points=_ring(s["outline"])))
    for nm, p in bd.get("places", {}).items():
        put(dict(id=slug(nm), name=nm, shape="point", points=[[float(p[0]), float(p[1]), float(p[2])]]))
    for p in extra:
        put(dict(p))
    half = SYMMETRY[bd.get("symmetry")]
    return {"places": out, "verdict": "proposed",
            "drawn": f"one team's half (team red); the other's places follow by {half} about (-0.5, -0.5)"}


def _door(b, d):
    """A held box's door as objectives.json states it: its middle block on the floor, outward face, size."""
    from pgmvox.volume.held import HeldBox
    H = HeldBox(b)
    cols = H.door_cols(d)
    x, z = cols[len(cols) // 2]
    return dict(at=[int(x), H.floor, int(z)], faces=list(H.out(d["face"])), width=int(d.get("width", 2)),
                height=int(d.get("height", 3)))


def objectives_of(bd, mode="dtm+ctw", extra=None):
    """objectives.json from a board's places and boxes, team red's (the drawn half)."""
    P = bd.get("places", {})
    o = dict(mode=mode, teams=2 if bd.get("symmetry") else 1)
    mid = P.get("middle", [0, 0, 0])
    if "spawn" in P:
        x, z, y = P["spawn"]
        o["spawn"] = dict(at=[x, y, z], faces=[mid[0], mid[1]], flat=None)
    o["monuments"] = [dict(at=[p[0], p[2], p[1]], flat=None) for k, p in P.items() if k.startswith("monument")]
    wools = []
    for b in bd.get("boxes", []):
        if not b.get("wool"):
            continue
        (x0, z0), (x1, z1) = box_corners(b)
        at = b["wool"].get("at", b["at"])
        wools.append(dict(at=[int(np.floor(at[0])), int(b["floor"]) + 1, int(np.floor(at[1]))], room=slug(b["name"]),
                          room_box=[[x0, int(b["floor"]), z0], [x1, int(b["floor"]) + b["size"][2] - 1, z1]],
                          doors=[_door(b, d) for d in b.get("doors", [])]))
    o["wools"] = wools
    o["wool_monuments"] = [dict(at=[p[0], p[2], p[1]], near="spawn") for k, p in P.items()
                           if k.startswith("wool slot")]
    g = bd.get("gap", 0)
    if g:
        x0, x1 = bd["box"]["x"]
        o["void"] = [dict(box=[[x0, -g], [x1, g - 1]], why="the gap between the teams")]
        o["build_zones"] = [dict(box=[[x0, -g], [x1, g - 1]], over="void")]
    if extra:
        o.update(extra)
    return o
