"""A hybrid board on the section system, from a spec module: the plan sketched and checked before anything is
built, then the stepwise build with the section laid as steps 10a to 10g after the package's 8b, the marks step,
the bare step, the hand-over in the version-10 step list, the rule table read off the bare ground, and the pictures.

    import hybrid_board as HB
    HB.main(spec)            # spec: a module with NAME, PLAN, RAMP, FLATS, CRESTS, ROAD, PAINTED, SPAWN, MONUMENT,
                             # WOOL, ENTRIES, FLIGHTS, LANE_LINE, ... (map_hybrid_r6.py and map_hybrid_r7.py)

The spec states red's half. `--plan` stops after the sketch and its table; `--handover <dir>` writes the hand-over
there as well; `--version <line>` names it.
"""
from __future__ import annotations

import copy
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)
sys.path.insert(0, HERE)
BOARDS = os.path.join(HERE, "..", "boards")
HANDOVER = os.path.join(HERE, "..", "handover")
SPECS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "specs"))

from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as SW  # noqa: E402
from pgmvox.ground.stepwise import handover as HO  # noqa: E402
from pgmvox.ground.stepwise.maps import top_map  # noqa: E402
from pgmvox.ground.stepwise.section import Section  # noqa: E402
from pgmvox.read import render as RR  # noqa: E402
from pgmvox.read.walk import MoveRules, walk  # noqa: E402

import map_hybrid as MH  # noqa: E402
from map_hybrid_r5 import R, _images, annotate, bare, clicks, coloured, iso_  # noqa: E402,F401

BOX = dict(x0=-37, z0=0, nx=74, nz=98)                       # red's half of every hybrid board


def poly(r):
    (x0, x1), (z0, z1) = r["x"], r["z"]
    return [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]


def flat(name, r, base, notes):
    return dict(name=name, outline=poly(r), base=base, notes=notes, rect=r)


# ---- the board ------------------------------------------------------------------------------------------------------
def board(S):
    b = MH.board(4)
    b["name"] = S.NAME
    b["notes"] = S.NOTES
    b.pop("caves")
    b["boxes"] = []
    b["spaces"] = []
    b["outline"] = copy.deepcopy(S.OUTLINE)
    for key in ("edges", "band", "basins"):
        if hasattr(S, key.upper()):
            b[key] = copy.deepcopy(getattr(S, key.upper()))
    b["painted"] = copy.deepcopy(S.PAINTED)
    main = copy.deepcopy(b["roads"][0])
    main["notes"] = S.ROAD_NOTES
    main["knots"] = copy.deepcopy(S.ROAD)
    b["roads"] = [main]
    sx, sz, sy = S.SPAWN[0], S.SPAWN[1], S.SPAWN[2]
    b["places"] = {"spawn": [sx, sz, sy], "monument": list(S.MONUMENT), "wool slot": [sx - 5, sz + 1, sy]}
    b["flats"] = [MH.disc("spawn", sx, sz, sy, 6, turn=10, rim=1),
                  MH.disc("monument", S.MONUMENT[0], S.MONUMENT[1], S.MONUMENT[2], 7, turn=-20)] + \
        [{k: v for k, v in F.items() if k != "rect"} for F in S.FLATS]
    b["crests"] = copy.deepcopy(S.CRESTS)
    return b


def section(S):
    return Section(S.PLAN, BOX["x0"], BOX["z0"], BOX["nx"], BOX["nz"])


def ramp_section(S):
    return Section(dict(S.PLAN, floor=[dict(S.RAMP, kind="flight")]), BOX["x0"], BOX["z0"], BOX["nx"], BOX["nz"])


def spawn_claim(S):
    return R(S.SPAWN[0] - 3, S.SPAWN[0] + 5, S.SPAWN[1] - 3, S.SPAWN[1] + 5)


# ---- the plan sketch ------------------------------------------------------------------------------------------------
SKETCH = {"floor": (120, 200, 60), "flight": (235, 140, 40), "void": (140, 190, 235), "fill": (140, 100, 60),
          "bed": (25, 25, 25), "room": (240, 220, 60), "door": (200, 180, 40), "plateau": (240, 150, 200),
          "cheek": (200, 40, 40), "ramp": (250, 190, 120), "land": (70, 70, 78), "lip": (210, 60, 210)}


def compass(d, cx, cy, north, east, r=30):
    """A compass at (cx, cy): `north` and `east` the picture's directions of -z and +x, as unit-ish vectors."""
    for (vx, vy), t, c in ((north, "N", (255, 90, 90)), (east, "E", (255, 255, 255)),
                           ((-north[0], -north[1]), "S", (255, 255, 255)), ((-east[0], -east[1]), "W", (255, 255, 255))):
        n = max(1e-6, (vx * vx + vy * vy) ** 0.5)
        ex, ey = cx + vx / n * r, cy + vy / n * r
        d.line([cx, cy, ex, ey], fill=c, width=3 if t == "N" else 1)
        d.text((ex + vx / n * 10 - 4, ey + vy / n * 10 - 6), t, fill=c)


def sketch(S, sec, path):
    """Top down, z across (north left), x up (east up): the floor lime, the flights orange, the void light blue, fill
    brown, bedrock black, the room yellow, the lips magenta, the plateaus pink, the cheek walls red, the ramp light
    orange; the roof's outline a white line and the structural outline a grey one; spawn, monument and wool dots, the
    main road's knots joined in white, the openings and the build gap named."""
    from PIL import Image, ImageDraw
    s, padl, padt = 8, 52, 40
    nx, nz = sec.nx, sec.nz
    W, H = nz * s + padl + 220, nx * s + padt + 120
    im = Image.new("RGB", (W, H), (24, 24, 30))
    d = ImageDraw.Draw(im)

    def cell(x, z):
        i, k = x - sec.x0, z - sec.z0
        return padl + k * s, padt + (nx - 1 - i) * s

    def fill_mask(m, c):
        for x, z in sec.xz(m):
            X, Y = cell(x, z)
            d.rectangle([X, Y, X + s - 1, Y + s - 1], fill=c)
    I, K = np.meshgrid(np.arange(nx) + sec.x0 + 0.5, np.arange(nz) + sec.z0 + 0.5, indexing="ij")
    land = np.zeros((nx, nz), bool)
    ring = S.OUTLINE + [S.OUTLINE[0]]
    for (ax, az), (bx, bz) in zip(ring, ring[1:]):           # the outline's inside, by crossings
        if az == bz:
            continue
        hit = ((az <= K) != (bz <= K)) & (I < ax + (K - az) * (bx - ax) / (bz - az))
        land ^= hit
    fill_mask(land, SKETCH["land"])
    for F in S.FLATS:
        if F["name"] != "ramp":
            fill_mask(sec.M(F["rect"]), SKETCH["plateau"])
    rh = ramp_section(S)
    fill_mask(rh.floor, SKETCH["ramp"])
    fill_mask(sec.fill | sec.end_fill, SKETCH["fill"])
    fill_mask(sec.bed | sec.end_bed | sec.room_bed, SKETCH["bed"])
    fill_mask(sec.void, SKETCH["void"])
    fill_mask(sec.floor & ~sec.flight, SKETCH["floor"])
    fill_mask(sec.flight, SKETCH["flight"])
    fill_mask(sec.room, SKETCH["room"])
    fill_mask(sec.door, SKETCH["door"])
    fill_mask(sec.cheeks(), SKETCH["cheek"])
    for lip in sec.lips:
        for x, z in sec.xz(lip):
            X, Y = cell(x, z)
            d.line([X, Y + s // 2, X + s - 1, Y + s // 2], fill=SKETCH["lip"], width=2)
    for m, c in ((sec.outline, (150, 150, 150)), (sec.roofed, (255, 255, 255))):
        for x, z in sec.xz(m):
            i, k = x - sec.x0, z - sec.z0
            X, Y = cell(x, z)
            if i + 1 >= nx or not m[i + 1, k]:
                d.line([X, Y, X + s, Y], fill=c)
            if i - 1 < 0 or not m[i - 1, k]:
                d.line([X, Y + s, X + s, Y + s], fill=c)
            if k - 1 < 0 or not m[i, k - 1]:
                d.line([X, Y, X, Y + s], fill=c)
            if k + 1 >= nz or not m[i, k + 1]:
                d.line([X + s, Y, X + s, Y + s], fill=c)
    pts = [cell(int(np.floor(x)), int(np.floor(z))) for x, _y, z in S.ROAD]
    d.line([(X + s / 2, Y + s / 2) for X, Y in pts], fill=(255, 255, 255), width=2)
    for P in S.PAINTED:
        q = [cell(int(np.floor(x)), int(np.floor(z))) for x, _y, z in P["knots"]]
        d.line([(X + s / 2, Y + s / 2) for X, Y in q], fill=(200, 200, 120), width=1)
    for (x, z), c, t in (((S.SPAWN[0], S.SPAWN[1]), (80, 160, 255), "spawn"),
                         ((S.MONUMENT[0], S.MONUMENT[1]), (255, 60, 60), "monument"),
                         ((S.WOOL[0], S.WOOL[2]), (255, 255, 255), "wool")):
        X, Y = cell(x, z)
        d.ellipse([X - 5, Y - 5, X + s + 5, Y + s + 5], outline=c, width=3)
        d.text((X + s + 6, Y - 4), f"{t} ({x}, {z})", fill=c)
    for o in S.PLAN.get("openings", []) + ([S.GAP] if getattr(S, "GAP", None) else []):
        X, Y = cell(o["x"][1], o["z"][0])
        d.text((X, Y - 12), o.get("why", "the build gap")[:34], fill=(170, 220, 255))
    for z in range(0, sec.z0 + nz, 10):
        X, _ = cell(sec.x0, z)
        d.line([X + s / 2, padt + nx * s, X + s / 2, padt + nx * s + 6], fill=(255, 255, 255))
        d.text((X - 6, padt + nx * s + 8), f"z {z}", fill=(255, 255, 255))
    for x in range(-30, sec.x0 + nx, 10):
        _, Y = cell(x, sec.z0)
        d.line([padl - 6, Y + s / 2, padl, Y + s / 2], fill=(255, 255, 255))
        d.text((4, Y), f"x {x}", fill=(255, 255, 255))
    compass(d, padl + nz * s + 110, padt + 60, (-1, 0), (0, -1))
    d.text((padl, 10), f"{S.NAME}: the plan, red's half, top down (z across, north left; x up, east up)",
           fill=(255, 255, 255))
    y = padt + nx * s + 30
    xx = padl
    for key, c in SKETCH.items():
        d.rectangle([xx, y, xx + 10, y + 10], fill=c)
        d.text((xx + 14, y), key, fill=(220, 220, 220))
        xx += 90
    d.text((padl, y + 22), "white line: the roof's outline; grey line: the structural outline; white path: the main "
                           "road's knots; yellow: painted paths", fill=(220, 220, 220))
    im.save(path)


# ---- the rule table -------------------------------------------------------------------------------------------------
def _line(r, along):
    """A rectangle's centre line along an axis, as (x, z) cells, low to high."""
    (x0, x1), (z0, z1) = r["x"], r["z"]
    if along == "z":
        x = (x0 + x1) // 2
        return [(x, z) for z in range(z0, z1 + 1)], (0, 1)
    z = (z0 + z1) // 2
    return [(x, z) for x in range(x0, x1 + 1)], (1, 0)


def _runs(hs):
    out, cur, n = [], hs[0], 0
    for h in hs:
        if h == cur:
            n += 1
        else:
            out.append((cur, n))
            cur, n = h, 1
    out.append((cur, n))
    return out


def rules(S, sec, hfun, ids=None, built=None):
    """The system's rules as (rule, reading, holds) rows. `hfun(x, z)` is a column's floor height (the plan's, or
    the first air from the bottom less one, off the blocks); with `ids` (the bare step, world ids) the rows that
    only blocks can answer are read too."""
    rows = []
    P = S.PLAN
    roof = sec.roof_y
    rh = ramp_section(S)
    run_m = sec.kind.get("run", np.zeros_like(sec.floor)) | sec.kind.get("landing", np.zeros_like(sec.floor))

    def spans(m):
        out = np.zeros(m.shape, int)
        for i in range(m.shape[0]):
            j = 0
            while j < m.shape[1]:
                if m[i, j]:
                    e = j
                    while e < m.shape[1] and m[i, e]:
                        e += 1
                    out[i, j:e] = e - j
                    j = e
                else:
                    j += 1
        return out
    lane_w = int(np.median(np.minimum(spans(run_m), spans(run_m.T).T)[run_m]))   # the run's width, across it
    gap = sec.M(S.GAP) if getattr(S, "GAP", None) else np.zeros_like(sec.floor)
    if ids is not None:
        x0w, z0w = HO.origin_of(built)

        def col(x, z):
            return ids[x - x0w, :, z - z0w]

        def surface(x, z, below=None):
            c = col(x, z)[:below]
            s = np.nonzero(c)[0]
            return int(s.max()) if len(s) else -1
    # the entries' widths
    for E in S.ENTRIES:
        r = E["wall"]
        across = E["across"]
        depth = range(r["z"][0], r["z"][1] + 1) if across == "x" else range(r["x"][0], r["x"][1] + 1)
        widths = []
        for t in depth:
            cells = [(x, t) for x in range(r["x"][0] - 20, r["x"][1] + 21)] if across == "x" else \
                [(t, z) for z in range(r["z"][0] - 20, r["z"][1] + 21)]
            n = 0
            for x, z in cells:
                i, k = x - sec.x0, z - sec.z0
                if not (0 <= i < sec.nx and 0 <= k < sec.nz) or not sec.floor[i, k]:
                    continue
                if ids is not None:
                    h = hfun(x, z)
                    c = col(x, z)
                    if not (h >= 0 and c[h + 1] == 0 and c[h + 2] == 0):
                        continue
                n += 1
            widths.append(n)
        voids = int((sec.void & sec.M(r)).sum())
        want = 13 if E["role"] == "attackers" else lane_w
        rows.append((f"{E['name']}: width at the wall line (lane {lane_w}" + (", about 14)" if E["role"] == "attackers"
                                                                               else " or more)"),
                     f"{min(widths)}..{max(widths)} wide, {voids} void columns across it",
                     min(widths) >= want and voids == 0))
    # the flights
    dirs = {}
    for F in S.FLIGHTS:
        cells, (dx, dz) = _line(F["r"], F["along"])
        ends = [(cells[0][0] - dx, cells[0][1] - dz)] + cells + [(cells[-1][0] + dx, cells[-1][1] + dz)]
        hs = [hfun(x, z) for x, z in ends]
        inner = [hfun(x, z) for x, z in cells]
        rn = _runs(inner)
        rises = sorted({abs(a[0] - b[0]) for a, b in zip(rn, rn[1:])})
        depths = [n for _h, n in rn[1:-1]] if len(rn) > 2 else []
        bridge = max(hs) - min(hs)
        sign = 1 if inner[0] > inner[-1] else -1                # it falls toward +axis when the low end is the high one
        dirs[F["role"]] = (dx * sign, dz * sign)
        ok = bridge <= 7 and rises == [1] and set(depths) <= {2} and all(n <= 2 for _h, n in rn)
        rows.append((f"{F['name']}: bridges 7 or less, rises of 1, steps 2 deep",
                     f"{max(inner)} to {min(inner)} along {F['along']} {cells[0]}..{cells[-1]}, bridges {bridge} "
                     f"(ends {hs[0]} and {hs[-1]}), rises {rises}, step depths {[n for _h, n in rn]}", ok))
    a, b = S.NEAR_PAIR
    rows.append((f"the two near flights ({a}, {b}) do not run the same way",
                 f"falling toward {dirs[a]} and {dirs[b]}", dirs[a] != dirs[b]))
    # the defenders' entry lands in front of the room
    cross = sec.kind.get("cross", np.zeros_like(sec.floor))
    run = sec.kind.get("run", np.zeros_like(sec.floor))
    land_on = run & Section.grow(cross, 1) & ~cross
    from scipy import ndimage as ndi
    dd = ndi.distance_transform_cdt(~sec.door, metric="chessboard")
    into = int((land_on & (sec.room | sec.door)).sum())
    near = int(dd[land_on].min()) if land_on.any() else -1
    rows.append(("the defenders' entry lands on the run in front of the room, never into it",
                 f"{int(land_on.sum())} run columns met by the crossing, {into} in the room or its door; the nearest "
                 f"{near} from the door", land_on.any() and into == 0 and near >= 1))
    # the lane
    lane_cells = sec.xz(run)
    lh = [hfun(x, z) for x, z in lane_cells]
    rows.append(("the lane's surface 6 to 12 over the bedrock floor at y 0, 12 wide at most",
                 f"{min(lh)}..{max(lh)} over y 0, {lane_w} wide", 6 <= min(lh) and max(lh) <= 12 and lane_w <= 12))
    prof = [hfun(x, z) for x, z in S.LANE_LINE]
    prof = [h for (x, z), h in zip(S.LANE_LINE, prof) if not gap[x - sec.x0, z - sec.z0]]
    segs, last = [], None                                    # a change: rises no more than 3 rows apart
    for j in range(len(prof) - 1):
        if prof[j + 1] != prof[j]:
            if last is not None and j - last <= 3:
                segs[-1][1] = prof[j + 1]
            else:
                segs.append([prof[j], prof[j + 1]])
            last = j
    segs = [tuple(g) for g in segs]
    rows.append(("one height change of about 3 along the lane", f"changes {segs} along its centre line",
                 len(segs) == 1 and 2 <= abs(segs[0][1] - segs[0][0]) <= 4))
    clear = roof - 1 - int(np.nanmax(np.where(run, sec.H, np.nan)))
    rows.append(("one flat roof height; 13 or more clear over the run's highest point",
                 f"roof underside y {roof} over {int(sec.roofed.sum())} columns, {clear} clear over the run's highest "
                 f"floor", clear >= 13))
    # the lips
    n = P.get("lip", 3)
    for j, lip in enumerate(sec.lips):
        xs = sorted({x for x, _z in sec.xz(lip)})
        zs = sorted({z for _x, z in sec.xz(lip)})
        long = "z" if len(zs) > len(xs) else "x"
        lo, hi = (zs[0], zs[-1]) if long == "z" else (xs[0], xs[-1])
        if ids is None:
            mid = xs[len(xs) // 2] if long == "z" else zs[len(zs) // 2]
            line = [(mid, t) if long == "z" else (t, mid) for t in range(lo - 1, hi + 2)]
            opn = [(x, z) for x, z in line if sec.floor[x - sec.x0, z - sec.z0] or sec.void[x - sec.x0, z - sec.z0]]
            spans = not opn or (min(z if long == "z" else x for x, z in opn) >= lo
                                and max(z if long == "z" else x for x, z in opn) <= hi)
            reading = f"x {xs[0]}..{xs[-1]}, z {zs[0]}..{zs[-1]}, {n} deep; the opening under it {len(opn)} columns"
        else:
            under = roof - n - 1
            mid = xs[len(xs) // 2] if long == "z" else zs[len(zs) // 2]
            cells = [(mid, t) if long == "z" else (t, mid) for t in range(lo, hi + 1)]
            solid = all(all(col(x, z)[y] != 0 for y in range(roof - n, roof)) for x, z in cells)
            ends = [(mid, lo - 1), (mid, hi + 1)] if long == "z" else [(lo - 1, mid), (hi + 1, mid)]
            walls = all(all(col(x, z)[y] != 0 for y in range(roof - n, roof)) for x, z in ends)
            beyond = [col(x, z)[under] != 0 for x, z in ends]
            spans = solid and walls and all(beyond)
            reading = (f"x {xs[0]}..{xs[-1]}, z {zs[0]}..{zs[-1]}, solid y {roof - n}..{roof - 1}: {solid}; solid "
                       f"wall at both ends, at its height {walls} and under it {all(beyond)}")
        rows.append((f"lip {j + 1}, {P['lips'][j]['why']}: 2 to 3 down, spanning the opening wall to wall", reading,
                     n in (2, 3) and spans))
    # the bands
    rows.append(("fill 2 at most, bedrock 1", f"plan fill {P['fill']}, bed {P['bed']}, void {P['void']}",
                 P["fill"] <= 2 and P["bed"] == 1))
    # the openings
    for o in P.get("openings", []):
        why = []
        for E, F in zip(S.ENTRIES, [f for f in S.FLIGHTS if f["role"] in ("attackers", "defenders")]):
            fr = F["r"]
            if F["along"] == "x":
                ov = min(fr["z"][1], o["z"][1]) - max(fr["z"][0], o["z"][0]) + 1
                if ov >= (o["z"][1] - o["z"][0] + 1) / 2:
                    why.append(f"in line with {E['name']} (z {fr['z'][0]}..{fr['z'][1]})")
        fl = sec.floor & ~sec.flight

        def sig(z):
            return tuple(np.nonzero(fl[:, z - sec.z0])[0].tolist())
        for z, t in ((o["z"][0], o["z"][0] - 1), (o["z"][1], o["z"][1] + 1)):
            if sig(z) != sig(t):
                why.append(f"on the floor's corner between z {min(z, t)} and {max(z, t)}")
        rows.append((f"opening x {o['x'][0]}..{o['x'][1]}, z {o['z'][0]}..{o['z'][1]}: starts on a wall corner or in "
                     "line with an entry", "; ".join(why) or "neither", bool(why)))
    # the plateaus
    for E in S.ENTRIES:
        F = next(f for f in S.FLATS if f["name"] == E["plateau"])
        r = F["rect"]
        if ids is None:
            hs = {F["base"]}
        else:
            hs = {surface(x, z) for x in range(r["x"][0], r["x"][1] + 1) for z in range(r["z"][0], r["z"][1] + 1)}
        fr = next(f for f in S.FLIGHTS if f["role"] == E["role"])["r"]
        touch = bool((Section.grow(sec.M(r), 1) & sec.M(fr)).any())
        rows.append((f"a flat plateau at {E['name']}'s outer end", f"{F['name']} x {r['x'][0]}..{r['x'][1]}, z "
                     f"{r['z'][0]}..{r['z'][1]} at {sorted(hs)}; meets the flight's head: {touch}",
                     len(hs) == 1 and touch))
    # the cheek walls and the wall beside the spawn's stair
    for c in P.get("cheeks", []):
        if c.get("role") == "stair":
            top = c["face_y"]
            ramp_top = int(np.nanmax(rh.H))
            reading = f"x {c['x'][0]}..{c['x'][1]}, z {c['z'][0]}..{c['z'][1]}, top {top}; the ramp's top {ramp_top}"
            ok = top == ramp_top + 1 and c["face_y"] == c["head_y"]
            if ids is not None:
                tops = {surface(x, z) for x, z in sec.xz(sec.M(c))}
                reading += f"; laid tops {sorted(tops)}"
                ok = ok and tops == {top}
            rows.append(("the wall beside the spawn's stair, a block over its top", reading, ok))
            continue
        reading = (f"{c.get('why', '')}: x {c['x'][0]}..{c['x'][1]}, z {c['z'][0]}..{c['z'][1]}, cut from "
                   f"{c['face_y']} to {c['head_y']}")
        ok = True
        if ids is not None:
            along = c["along"]
            cells = sec.xz(sec.M(c))
            laid = all(surface(x, z) == sec.cheek_top(c, x, z) for x, z in cells)
            across = "x" if along == "z" else "z"
            lo, hi = c[across]
            sides = []
            for t, edge in ((lo - 1, lo), (hi + 1, hi)):
                line = [((t, u), (edge, u)) if across == "x" else ((u, t), (u, edge))
                        for u in range(c[along][0], c[along][1] + 1)]
                inner = sum(1 for (x, z), _e in line
                            if sec.floor[x - sec.x0, z - sec.z0] or sec.void[x - sec.x0, z - sec.z0])
                sides.append((inner, t, line))
            line = min(sides)[2]
            risen = [surface(x, z) >= sec.cheek_top(c, ex, ez) - 3 for (x, z), (ex, ez) in line]
            share = sum(risen) / len(risen)
            reading += f"; laid to its line: {laid}; outer ground within 3 of its top along {share:.0%} of it"
            ok = laid and share >= 0.5
        rows.append(("a cheek wall beside a flight, cut into risen ground", reading, ok))
    # the roads and the order
    flats_m = np.zeros_like(sec.floor)
    for F in S.FLATS:
        if F["name"] in [E["plateau"] for E in S.ENTRIES]:
            flats_m |= sec.M(F["rect"])
    if ids is not None:
        a_ = built.shots[-1][1]
        road = (a_ == A.PATH).any(axis=1)
        on_out = int((road & sec.outline).sum())
        on_flat = int((road & flats_m).sum())
        c = built.roads[0]["c"]
        bx, bz = int(np.floor(c[-1][0])), int(np.floor(c[-1][2]))
        cl = spawn_claim(S)
        on_claim = cl["x"][0] <= bx <= cl["x"][1] and cl["z"][0] <= bz <= cl["z"][1]
        rows.append(("one main road by the path method, the other paths painted; spawn and road placed after the "
                     "section, off it", f"{len(built.board['roads'])} road, {len(built.board['painted'])} painted; "
                     f"road columns on the outline {on_out}, on the entries' plateaus {on_flat}; it ends at "
                     f"({bx}, {bz}), on the spawn's claim: {on_claim}",
                     len(built.board["roads"]) == 1 and on_out == 0 and on_flat == 0 and on_claim))
        h = np.full((sec.nx, sec.nz), -1)
        for x, z in sec.xz(sec.roofed):
            h[x - sec.x0, z - sec.z0] = surface(x, z)
        hr = h[sec.roofed]
        k = np.argmin(np.where(sec.roofed, h, 999))
        i_, k_ = np.unravel_index(k, h.shape)
        rows.append(("real terrain over the roof", f"ground {int(hr.min())} (at ({i_ + sec.x0}, {k_ + sec.z0})) to "
                     f"{int(hr.max())}, median {int(np.median(hr))}, {len(set(hr.tolist()))} heights; roof's cover "
                     f"top {roof + sec.cover}", hr.min() >= roof + sec.cover and len(set(hr.tolist())) >= 5))
        # solid to bedrock, the gap open to the bottom
        floor_cells = sec.xz(sec.floor)
        air_under = sum(int((col(x, z)[:hfun(x, z) + 1] == 0).sum()) for x, z in floor_cells)
        rows.append(("the lane solid to bedrock" + (" (bar the build gap)" if gap.any() else ""),
                     f"{air_under} air blocks under the surface of {len(floor_cells)} floor columns", air_under == 0))
        if gap.any():
            open_ = [(x, z) for x, z in sec.xz(gap) if (col(x, z)[:roof] == 0).all()]
            rows.append(("the build gap open void down through the floor, no bedrock under it",
                         f"{len(open_)} of {int(gap.sum())} gap columns air from y 0 to the roof", len(open_) == gap.sum()))
        b0 = int(((ids[:, 0, :] == 7) & (ids[:, 1, :] == 0)).sum())
        rows.append(("no bedrock under void", f"{b0} bedrock blocks at y 0 with air over them", b0 == 0))
        # the fill, read off the blocks
        worst = fill_reach(S, built, ids, sec)
        rows.append(("fill 2 at most from the hall, read off the blocks", f"farthest {worst[0]} at {worst[1]}",
                     worst[0] <= 2))
        nb = [(x, z) for x, z in sec.xz(sec.bed) if not (col(x, z)[1:roof] == 7).all()]
        rows.append(("bedrock 1 round the fill, read off the blocks", f"{int(sec.bed.sum())} bedrock band columns, "
                     f"{len(nb)} not bedrock to the roof", not nb))
        for line in walks(S, built, ids, sec):
            rows.append(line)
    return rows


def fill_reach(S, built, ids, sec):
    """The farthest stone block under the roof (neither floor, nor a lip, nor bedrock) from the hall's air or floor,
    by square distance along its own layer."""
    from scipy import ndimage as ndi
    x0, z0 = HO.origin_of(built)
    rf = np.zeros((ids.shape[0], ids.shape[2]), bool)
    fl = np.zeros_like(rf)
    lp = np.zeros_like(rf)
    for m, out in ((sec.roofed, rf), (sec.floor | sec.room | sec.door, fl)):
        for x, z in sec.xz(m):
            for px, pz in _images(built, x, z):
                out[px - x0, pz - z0] = True
    for lip in sec.lips:
        for x, z in sec.xz(lip):
            for px, pz in _images(built, x, z):
                lp[px - x0, pz - z0] = True
    worst = (0, None)
    roof = sec.roof_y
    for y in range(1, roof):
        lay = ids[:, y, :]
        fl_ = fl | lp if y >= roof - S.PLAN["lip"] else fl
        hall = rf & ((lay == 0) | fl_)
        stone = rf & ~fl_ & (lay != 0) & (lay != 7)
        if not stone.any():
            continue
        d = ndi.distance_transform_cdt(~hall, metric="chessboard")
        dm = np.where(stone, d, 0)
        if dm.max() > worst[0]:
            i, k = np.unravel_index(np.argmax(dm), dm.shape)
            worst = (int(dm.max()), (int(i) + x0, y, int(k) + z0))
    return worst


def walks(S, built, ids, sec):
    """From the spawn to the wool by each entry alone (the other shut), on foot, dropping at most 3, the middle third
    of the teams' gap and the build gap bridged."""
    bd = built.board
    x0, z0 = HO.origin_of(built)
    sx, sy, sz = ids.shape
    m = np.zeros((sx, sz), bool)
    g = bd["gap"]
    m[S.MID_BUILD[0] - x0:S.MID_BUILD[1] - x0 + 1, -g - z0:g - z0] = True
    if getattr(S, "GAP", None):
        for x, z in sec.xz(sec.M(S.GAP)):
            for px, pz in _images(built, x, z):
                m[px - x0, pz - z0] = True
    rules_ = MoveRules(build=(m, (11, 14)), max_drop=3)
    top = lambda x, z: int(np.nonzero(ids[x - x0, :, z - z0])[0].max()) + 1  # noqa: E731

    def near(d, x, z, y, r=1):
        best = None
        for xx in range(x - r, x + r + 1):
            for zz in range(z - r, z + r + 1):
                for yy in range(y - 1, y + 2):
                    v = d[xx - x0, yy, zz - z0]
                    if v >= 0 and (best is None or v < best):
                        best = v
        return best

    def shut(E):
        out = ids.copy()
        r = E["wall"]
        for x in range(r["x"][0], r["x"][1] + 1):
            for z in range(r["z"][0], r["z"][1] + 1):
                for px, pz in _images(built, x, z):
                    out[px - x0, :sec.roof_y, pz - z0] = 1
        return out
    s = (S.SPAWN[0], top(S.SPAWN[0], S.SPAWN[1]), S.SPAWN[1])
    wx, wy, wz = S.WOOL
    out = []
    E0, E1 = S.ENTRIES
    for E, other in ((E0, E1), (E1, E0)):
        d = walk(shut(other), [s], x0, z0, rules_)
        v = near(d, wx, wz, wy)
        out.append((f"a walk from the spawn {s} to the wool by {E['name']} alone (drop 3 at most, the build zones "
                    "bridged)", f"{v} moves", v is not None))
    d = walk(ids, [s], x0, z0, rules_)
    v = near(d, S.MONUMENT[0], S.MONUMENT[1], top(S.MONUMENT[0], S.MONUMENT[1]), r=3)
    out.append(("a walk from the spawn to the monument's flat", f"{v} moves", v is not None))
    return out


def table(rows, title):
    w = max(len(r[0]) for r in rows)
    out = [title, f"{'rule'.ljust(w)} | holds | reading", f"{'-' * w}-+-------+--------"]
    for rule, reading, ok in rows:
        out.append(f"{rule.ljust(w)} | {'yes' if ok else 'NO ':5} | {reading}")
    bad = [r for r in rows if not r[2]]
    out.append(f"{len(rows) - len(bad)} of {len(rows)} rows hold" + (f"; not: {[r[0] for r in bad]}" if bad else ""))
    return out


def plan_hfun(S, sec):
    rh = ramp_section(S)

    def h(x, z):
        i, k = x - sec.x0, z - sec.z0
        if not (0 <= i < sec.nx and 0 <= k < sec.nz):
            return -1
        if not np.isnan(sec.H[i, k]):
            return int(sec.H[i, k])
        if not np.isnan(rh.H[i, k]):
            return int(rh.H[i, k])
        for F in S.FLATS:
            r = F["rect"]
            if r["x"][0] <= x <= r["x"][1] and r["z"][0] <= z <= r["z"][1]:
                return F["base"]
        return -1
    return h


# ---- the marks ------------------------------------------------------------------------------------------------------
def place_marks(built, ids, dat, sec):
    """1b: the section's plan in wool, both halves: floor lime at its height, flights orange, void light blue, fill
    brown and bedrock black at the floor's height, the room yellow, the lips magenta and the roof's outline white."""
    out_i, out_d = ids.copy(), dat.copy()
    x0, z0 = HO.origin_of(built)
    roof = sec.roof_y
    marks = []
    for (x, z) in sec.xz(sec.floor):
        marks.append((x, int(sec.H[x - sec.x0, z - sec.z0]), z, 1 if sec.flight[x - sec.x0, z - sec.z0] else 5))
    for m, c, y in ((sec.void, 3, 7), (sec.fill, 12, 7), (sec.bed, 15, 7), (sec.end_fill, 12, 10),
                    (sec.end_bed, 15, 10), (sec.room_bed, 15, 10), (sec.room, 4, 10), (sec.door, 4, 10)):
        marks += [(x, y, z, c) for x, z in sec.xz(m)]
    for lip in sec.lips:
        marks += [(x, roof - 1, z, 2) for x, z in sec.xz(lip)]
    r = sec.roofed
    edge = r & ~np.pad(r, 1)[2:, 1:-1] | r & ~np.pad(r, 1)[:-2, 1:-1] | r & ~np.pad(r, 1)[1:-1, 2:] | \
        r & ~np.pad(r, 1)[1:-1, :-2]
    marks += [(x, roof, z, 0) for x, z in sec.xz(edge)]
    for x, y, z, c in marks:
        for px, pz in _images(built, x, z):
            i, k = px - x0, pz - z0
            if 0 <= i < ids.shape[0] and 0 <= k < ids.shape[2]:
                out_i[i, y, k], out_d[i, y, k] = 35, c
    return out_i, out_d


def head_marks(S, built, ids, dat, sec):
    """11: gold across each flight's head on the ground beyond it, the wool's place a red wool on a gold block, and the
    build gap's rim in orange wool a block over the lane's floor, both halves."""
    out_i, out_d = ids.copy(), dat.copy()
    x0, z0 = HO.origin_of(built)
    for x, z in S.HEADS:
        for px, pz in _images(built, x, z):
            i, k = px - x0, pz - z0
            g = np.nonzero(ids[i, :, k])[0]
            if len(g):
                out_i[i, g.max() + 1, k], out_d[i, g.max() + 1, k] = 41, 0
    wx, wy, wz = S.WOOL
    for px, pz in _images(built, wx, wz):
        out_i[px - x0, wy, pz - z0], out_d[px - x0, wy, pz - z0] = 35, 14
        out_i[px - x0, wy - 1, pz - z0], out_d[px - x0, wy - 1, pz - z0] = 41, 0
    if getattr(S, "GAP", None):
        G = S.GAP
        y = G["floor"] + 1
        for x in range(G["x"][0], G["x"][1] + 1):
            for z in range(G["z"][0], G["z"][1] + 1):
                if x in G["x"] or z in G["z"]:
                    for px, pz in _images(built, x, z):
                        out_i[px - x0, y, pz - z0], out_d[px - x0, y, pz - z0] = 35, 1
    return out_i, out_d


# ---- the hand-over --------------------------------------------------------------------------------------------------
def roof_ring(sec):
    ring = []
    xs = [(k + sec.z0, int(np.nonzero(sec.roofed[:, k])[0].min()) + sec.x0,
           int(np.nonzero(sec.roofed[:, k])[0].max()) + sec.x0) for k in range(sec.nz) if sec.roofed[:, k].any()]
    for z, lo, hi in xs:
        ring += [[hi + 1, z], [hi + 1, z + 1]]
    for z, lo, hi in reversed(xs):
        ring += [[lo, z + 1], [lo, z]]
    return [p for j, p in enumerate(ring) if not (0 < j < len(ring) - 1 and (ring[j - 1][0] == p[0] == ring[j + 1][0]
                                                                             or ring[j - 1][1] == p[1] == ring[j + 1][1]))]


def handover_docs(S, built, sec):
    bd = built.board
    P = S.PLAN
    ROOM = P["room"]

    def box(r, **kw):
        return dict(shape="box", points=[[r["x"][0], r["z"][0]], [r["x"][1], r["z"][1]]], **kw)
    pts = roof_ring(sec)
    extra = [dict(id="wool-section", name="the wool section under its flat roof", shape="ring", kind="hall",
                  floor=ROOM["floor"], points=pts)]
    for piece in P["floor"]:
        kind = {"landing": "lane", "run": "lane", "cross": "lane", "flight": "stair"}[piece["kind"]]
        y = piece["y"]
        lo = y if isinstance(y, int) else min(y["y"], y["y"] + y["step"] * 6)
        extra.append(box(piece, id=HO.slug(piece["name"]), name=piece["name"], kind=kind, floor=int(lo)))
    extra += [box(S.RAMP, id="ramp", name=S.RAMP["name"], kind="stair", floor=int(np.nanmin(ramp_section(S).H))),
              box(ROOM, id="wool-room", name="wool room", kind="room", floor=ROOM["floor"]),
              box(ROOM["door"], id="wool-door", name="the wool room's door through the end wall")]
    extra += [box(v, id=HO.slug(v["why"]), name=v["why"]) for v in P.get("void_add", []) + P["openings"]]
    G = getattr(S, "GAP", None)
    if G:
        extra.append(box(G, id="build-gap", name=G["why"], kind="build", floor=G["floor"]))
    Pd = HO.places_of(copy.deepcopy(bd), extra)
    for p in Pd["places"]:
        if p["id"] == "road":
            p["name"] = "the main road"
        if p["shape"] == "point" and p["id"] in ("spawn", "monument", "wool-slot"):
            p["name"] = {"spawn": "the spawn", "monument": "the monument", "wool-slot": "the wool's monument"}[p["id"]]
    g = bd["gap"]
    x0, x1 = bd["box"]["x"]
    O = HO.objectives_of(bd, mode="dtm+ctw")
    O["spawn"]["flat"] = "spawn-flat"
    for m in O["monuments"]:
        m["flat"] = "monument-flat"
    D = ROOM["door"]
    along = "z" if tuple(D["x"]) == tuple(ROOM["x"]) else "x"
    if along == "z":
        at, faces, width = [(D["x"][0] + D["x"][1]) // 2, ROOM["floor"], D["z"][0]], [0, -1], D["x"][1] - D["x"][0] + 1
    else:
        at, faces, width = [D["x"][0], ROOM["floor"], (D["z"][0] + D["z"][1]) // 2], [-1, 0], D["z"][1] - D["z"][0] + 1
    O["wools"] = [dict(at=list(S.WOOL), room="wool-room",
                       room_box=[[ROOM["x"][0], ROOM["floor"], ROOM["z"][0]],
                                 [ROOM["x"][1], ROOM["floor"] + ROOM["clear"] + 1, ROOM["z"][1]]],
                       doors=[dict(at=at, faces=faces, width=width, height=ROOM["clear"],
                                   why="the door through the end wall, where the run arrives")])]
    O["entrances"] = copy.deepcopy(S.ENTRANCES)
    O["build_zones"] = [dict(box=[[S.MID_BUILD[0], -g], [S.MID_BUILD[1], g - 1]], over="void",
                             why="the middle third of the gap between the teams")]
    if G:
        O["build_zones"].append(dict(id="build-gap", box=[[G["x"][0], G["z"][0]], [G["x"][1], G["z"][1]]], over="void",
                                     floor_either_side=[G["floor"], G["floor"]], place="build-gap",
                                     why=G["why"] + "; open void down through the floor, no bedrock under it"))
    O["void"] = [dict(box=[[x0, -g], [x1, g - 1]], why="the gap between the teams")] + [
        dict(box=[[v["x"][0], v["z"][0]], [v["x"][1], v["z"][1]]], why=v["why"])
        for v in P.get("void_add", []) + P["openings"] + ([G] if G else [])]
    O["bedrock_box"] = dict(outline=pts, roof=P["roof"], cover=P["cover"],
                            bands=dict(void=P["void"], fill=P["fill"], bed=P["bed"]),
                            room=dict(box=[[ROOM["x"][0], ROOM["z"][0]], [ROOM["x"][1], ROOM["z"][1]]],
                                      roof=ROOM["floor"] + ROOM["clear"] + 1),
                            openings=["attackers-flight", "defenders-flight", "wool-door"])
    O["drawn"] = "team red's half; team blue's follows by rot_180 about (-0.5, -0.5)"
    return Pd, O


# ---- the build ------------------------------------------------------------------------------------------------------
STEP_NAMES = {
    "a": "10a the section's floor: the run, the landing and the crossing cut into the block the outline stands for, "
         "the land over it kept",
    "b": "10b the void: 3 round the inside floor, the wide gap beside the attackers' flight, the openings",
    "c": "10c the bands: 2 of fill round floor and void, 1 of bedrock round the fill, ending 3 past each entry's face",
    "d": "10d the flat roof with 2 of cover, and a lip 3 deep over each entry",
    "e": "10e the wool room in the end wall: its own bedrock box, its door the run's width",
    "f": "10f the flights: the attackers' from their plateau, the defenders' from their flat place, the ramp from the "
         "spawn's level",
    "g": "10g the cheek walls beside the flights, and the land met against the hidden faces as a steep cut"}


def build(S, handover_dirs=(), version=None):
    out = os.path.join(SPECS, S.NAME, "renders")
    os.makedirs(out, exist_ok=True)
    b = board(S)
    path = os.path.join(BOARDS, f"{S.NAME}.json")
    with open(path, "w", encoding="utf8") as f:
        json.dump(b, f, indent=1)
    lines = []
    built = SW.build(path, say=lines.append)
    lines += built.report + SW.closing_lines(built)
    names = [s[0] for s in built.shots]
    base = names.index(SW.STEPS[11])
    _n, a, _m, st = built.shots[base]
    a, st = a.copy(), st.copy()
    extra = np.zeros(a.shape, np.uint8)
    V = A.Volume(x0=built.board["box"]["x"][0], z0=0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a)
    sec = Section(S.PLAN, V.x0, V.z0, V.nx, V.nz)
    mine = []

    def shot(key, line):
        lines.append(f"{STEP_NAMES[key].split(':')[0]}: {line}")
        mine.append((STEP_NAMES[key], V.a.copy(), st.copy(), extra.copy()))
    nfl, glo, ghi = sec.lay_floor(V, st, extra)
    shot("a", f"{nfl} floor columns under the roof; the outline {int(sec.outline.sum())} columns, its ground {glo}..{ghi}")
    shot("b", f"{sec.lay_void(V, st, extra)} void columns")
    nf, nb = sec.lay_bands(V, st, extra)
    shot("c", f"{nf} fill columns, {nb} bedrock columns")
    shot("d", f"{sec.lay_roof(V, st, extra)} roofed columns")
    nroom = sec.lay_room(V, st, extra)
    rt = S.PLAN["room"]["floor"] + S.PLAN["room"]["clear"] + 1 + sec.cover   # the land over the room's box is land
    from pgmvox.ground.stepwise.board import STAGE_ID
    for i, k in np.argwhere(sec.room | sec.room_bed | sec.door):
        st[i, rt + 1:, k] = np.where(V.a[i, rt + 1:, k] != A.AIR, STAGE_ID["mesh"], 0)
    shot("e", f"{nroom} room columns, {int(sec.room_bed.sum())} of its bedrock ring")
    ramp_h = Section(dict(S.PLAN, floor=[dict(S.RAMP, kind="flight")]), V.x0, V.z0, V.nx, V.nz)
    shot("f", f"{sec.lay_flights(V, st, extra, more=[(ramp_h.floor, ramp_h.H)])} flight columns")
    road = (V.a == A.PATH).any(axis=1)
    from pgmvox.ground.stepwise.finish import painted_cols
    flats_m = np.zeros((V.nx, V.nz), bool)
    for F in S.FLATS:
        flats_m |= sec.M(F["rect"])
    protect = (road | painted_cols(V, built.board["painted"]) | sec.floor | ramp_h.floor | sec.void | flats_m
               | sec.room | sec.room_bed | sec.door)
    for F in built.board["flats"]:
        if "cx" in F:
            I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
            protect |= (I + 0.5 - F["cx"]) ** 2 + (K + 0.5 - F["cz"]) ** 2 <= 7 ** 2
    laid, nc = sec.lay_outside(V, st, extra, ~sec.M(S.FRONT), protect)
    out_ = ((sec.flight | sec.void) & ~sec.roofed) | sec.M(S.RAMP) | sec.cheeks()
    nb_, left = sec.break_runs(V, st, (protect & ~sec.roofed) | out_, leave_out=out_)
    shot("g", f"{laid} blocks laid against the faces, {nc} cheek wall columns, {nb_} columns evened out of a run of "
              f"one-block steps (the longest left {left})")
    st[V.a == A.AIR] = 0
    a_m = built.shots[names.index(SW.STEPS[12])][1]
    fin = V.a.copy()
    with_marks = fin.copy()
    mk = np.isin(a_m, (A.MONUMENT, A.SPAWN))
    with_marks[mk] = a_m[mk]

    steps = []
    for j, (nm, a_, mk_, st_) in enumerate(built.shots[:base + 1]):
        ids, dat = coloured(built, a_, st_, np.zeros(a_.shape, np.uint8))
        ids, dat = clicks(built, ids, dat, mk_)
        steps.append(HO.step(nm, ids, dat, "ground"))
        if j == 0:
            mi, md = place_marks(built, ids, dat, sec)
            steps.append(HO.step("1b the wool section's plan marked: floor, flights, void, fill, bedrock, room, lips, "
                                 "the roof's outline", mi, md, "marks"))
    steps[3]["kind"] = "marks"
    for j in range(4, len(steps)):
        if steps[j]["kind"] == "ground" and np.array_equal(steps[j]["ids"] != 0, steps[j - 1]["ids"] != 0):
            steps[j]["kind"] = "marks"
    parts = sec.parts(V.ny)
    for nm, a_, st_, ex_ in mine:
        ids, dat = coloured(built, a_, st_, ex_, parts)
        steps.append(HO.step(nm, ids, dat, "ground"))
    ids, dat = coloured(built, with_marks, st, extra, parts)
    ids, dat = head_marks(S, built, ids, dat, sec)
    G = getattr(S, "GAP", None)
    gap_name = (f"; the build gap x {G['x'][0]}..{G['x'][1]}, z {G['z'][0]}..{G['z'][1]} ringed in orange at "
                f"y {G['floor'] + 1}") if G else ""
    steps.append(HO.step("11 the spawn, the monument, each flight's head and the wool's place marked" + gap_name,
                         ids, dat, "marks"))
    bids, bdat = bare(built, fin, extra)
    steps.append(HO.step("12 the bare ground the build stands on", bids, bdat, "ground"))
    ox, oz = HO.origin_of(built)

    def hfun(x, z):
        c = bids[x - ox, :, z - oz]
        air = np.nonzero(c == 0)[0]
        return int(air[0]) - 1 if len(air) else -1
    rows = rules(S, sec, hfun, bids, built)
    lines += table(rows, f"{S.NAME}: the system's rules, read off the bare ground")

    places, objectives = handover_docs(S, built, sec)
    targets = [os.path.join(HANDOVER, S.NAME)] + list(handover_dirs)
    for t in targets:
        os.makedirs(t, exist_ok=True)
        for fn in os.listdir(t):
            if fn.startswith("step-"):
                os.remove(os.path.join(t, fn))
        g = HO.write(t, built, steps, places, objectives, name=S.NAME, version=version)
        with open(os.path.join(t, "READY"), "w", encoding="utf8") as f:
            f.write("\n".join([t, f"board {S.NAME}" + (f", version {version}" if version else "")
                               + " (a hybrid on the section system, the version-10 step list)",
                               "the studio stands on the last ground step; places.json and objectives.json are team "
                               "red's half (z >= 0), team blue's follows by rot_180",
                               *([f"build gap: objectives.json build_zones id build-gap, x {G['x'][0]}..{G['x'][1]}, "
                                  f"z {G['z'][0]}..{G['z'][1]}, lane floor {G['floor']} either side; void through the "
                                  "floor, no bedrock under it"] if G else []),
                               f"size {g['size']} origin {g['origin']} symmetry {g['symmetry']} centre {g['centre']}",
                               *[f"{s['file']} {s['kind']} {s['name']}" for s in g["steps"]]]) + "\n")
    renders(S, built, steps, out, sec, fin)
    with open(os.path.join(out, "checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return built, steps


# ---- the pictures ---------------------------------------------------------------------------------------------------
ISO_DIRS = {"se": ((1, -0.5), (1, 0.5)), "sw": ((-1, -0.5), (1, -0.5)), "nw": ((-1, 0.5), (-1, -0.5)),
            "ne": ((1, 0.5), (-1, 0.5))}                     # the picture's directions of north and east, per corner


def iso_c(ids, dat, x0, z0, path, corner, **kw):
    from PIL import Image, ImageDraw
    iso_(ids, dat, x0, z0, path, corner=corner, **kw)
    im = Image.open(path).convert("RGB")
    out = Image.new("RGB", (im.width + 120, max(im.height, 120)), (205, 220, 235))
    out.paste(im, (120, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([4, 4, 116, 116], fill=(24, 24, 30))
    n, e = ISO_DIRS[corner]
    compass(d, 60, 60, n, e, r=34)
    out.save(path)


def cut_c(w, path, pts, title, **kw):
    from PIL import Image, ImageDraw
    RR.cutaway(w, path, pts, title=title, **kw)
    im = Image.open(path).convert("RGB")
    out = Image.new("RGB", (im.width, im.height + 36), (24, 24, 30))
    out.paste(im, (0, 36))
    d = ImageDraw.Draw(out)
    (ax, az), (bx, bz) = pts[0], pts[-1]
    d.text((6, 4), f"left end ({ax}, {az}) -> right end ({bx}, {bz}); north is -z, east +x", fill=(255, 255, 255))
    dz, dx = bz - az, bx - ax
    word = "south" if abs(dz) >= abs(dx) and dz > 0 else "north" if abs(dz) >= abs(dx) else "east" if dx > 0 else "west"
    d.text((6, 18), f"the line runs {word} at its start; arrows: <- {dict(south='N', north='S', east='W', west='E')[word]}"
                    f"   {dict(south='S', north='N', east='E', west='W')[word]} ->", fill=(255, 140, 140))
    out.save(path)


def renders(S, built, steps, out, sec, fin):
    bd = built.board
    X0, Z0 = bd["box"]["x"][0], bd["box"]["z"][0]
    nx, nz = fin.shape[0], fin.shape[2]
    for fn in os.listdir(out):
        if fn.endswith(".png") and fn != "plan-sketch.png":
            os.remove(os.path.join(out, fn))
    cap = f"north is -z (left, toward the middle), south +z (right, the back), east +x (up), west -x (down); {S.EDGE_WORD}"

    def tmap(a, stem, title):
        p = os.path.join(out, f"{stem}.png")
        top_map(a, p, f"{bd['name']}, {title}", [], X0, Z0, bd["box"]["floor"])
        annotate(p, X0, Z0, nx, nz, caption=cap)
    tmap(fin, "top-whole", "the whole board from above, red's half")
    cut = fin.copy()
    cut[:, sec.roof_y:, :] = A.AIR
    tmap(cut, "top-roof-cut", f"the board cut at y {sec.roof_y - 1}, the roof taken away, seen from above")
    cut = fin.copy()
    cut[:, 14:, :] = A.AIR
    tmap(cut, "top-cut-y13", "the board cut at y 13: the floor, the void, the bands")
    x0, z0 = HO.origin_of(built)
    last = steps[-3]
    ids8 = np.minimum(last["ids"], 255).astype(np.uint8)
    sb = S.SECBOX
    iso_c(ids8, last["dat"], x0, z0, os.path.join(out, "iso-section.png"), S.ISO_CORNER, scale=6, box=sb, ymin=0)
    iso_c(ids8, last["dat"], x0, z0, os.path.join(out, "iso-section-open.png"), S.ISO_CORNER, scale=6, box=sb, ymin=0,
          ymax=sec.roof_y - 1)
    iso_c(ids8, last["dat"], x0, z0, os.path.join(out, "iso-half.png"), S.ISO_CORNER, scale=4, box=(x0, 0, x0 + 73, 97))
    marked = steps[-2]
    iso_c(np.minimum(marked["ids"], 255).astype(np.uint8), marked["dat"], x0, z0,
          os.path.join(out, "iso-wool-room-open.png"), S.ROOM_CORNER, scale=8, box=S.ROOMBOX, ymin=0, ymax=12)
    from pgmvox.core.world import World
    w = World(x0, z0, last["ids"].shape[0], last["ids"].shape[2], sy=last["ids"].shape[1])
    w.ids[:], w.dat[:] = last["ids"], last["dat"]
    cut_c(w, os.path.join(out, "section-lane.png"), S.CUT_LANE, S.CUT_LANE_TITLE, ymin=0, ymax=40, scale=6)
    for stem, pts, title in getattr(S, "CUTS", []):
        cut_c(w, os.path.join(out, f"{stem}.png"), pts, title, ymin=0, ymax=40, scale=6)


def main(S):
    sec = section(S)
    out = os.path.join(SPECS, S.NAME, "renders")
    os.makedirs(out, exist_ok=True)
    sketch(S, sec, os.path.join(out, "plan-sketch.png"))
    pl = table(rules(S, sec, plan_hfun(S, sec)), f"{S.NAME}: the system's rules, read off the plan")
    print("\n".join(pl))
    with open(os.path.join(out, "plan-checks.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(pl) + "\n")
    if "--plan" in sys.argv:
        return
    dirs = [sys.argv[sys.argv.index("--handover") + 1]] if "--handover" in sys.argv else []
    version = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else None
    build(S, dirs, version)
