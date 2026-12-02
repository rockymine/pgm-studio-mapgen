"""Board 5: the same two paths as board 4, lofted area by area as the author's screenshots show it
(`night/inputs/loft-fire-*.png`): each loft fills one area behind or along a road, its frames running across the
area from the edge of one path to the other boundary, a few loose clicks each.

    python night_board5.py          # night/renders/b5-*.png, b5-readings.txt

Areas:
    between   the band between the two roads, cut into stretches of 40-60 blocks; each frame runs from the main
              road's edge across to the second road's edge, matched by how far along each stretch it is, so frames
              never cross; between the shoulders one or two loose clicks sag toward the valley's floor
    outer     a road's outer side to the board's edge, in stretches; the frames run square across to the edge
    fan       the back mountain: a handful of frames from the second road's edge fanning up to the peak, clicked
              steeply, with the curve
    cliffs    as board 4: a two-click face, the outer loft starting on its top
The river, the lake and the readings are board 4's.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import night_blocks as NB
import night_board4 as B4
import night_common as C
import night_layout as L
import night_read as RD

A = C.A
OUT = []
PEAK = (-30, 63, 236)


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s); print(s, flush=True)


def edge_line(road, side, shoulder=1.5):
    """The road's edge on one side, every half block: (x, y, z) at the road's height, its normal, and the shoulder."""
    c = road["c"]
    t = np.gradient(c[:, [0, 2]], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    want = 1 if side == "east" else -1
    nrm *= np.where(nrm[:, 0] * want >= 0, 1, -1)[:, None]
    half = road["width"] / 2 + 0.5
    e = c[:, [0, 2]] + nrm * half
    sh = e + nrm * shoulder
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))])
    y = np.floor(c[:, 1])
    return dict(e=e, sh=sh, y=y, s=s, n=nrm)


def stations(s0, s1, rng, step=(3.0, 6.0)):
    out, p = [s0], s0
    while True:
        p += rng.uniform(*step)
        if p >= s1 - 1.5:
            break
        out.append(p)
    out.append(s1)
    return out


def at(line, s):
    i = int(np.clip(np.searchsorted(line["s"], s), 0, len(line["s"]) - 1))
    return i


def stretches(line, zcuts):
    """Arc positions along a road's edge where it crosses each z cut (the stretch boundaries)."""
    z = line["e"][:, 1]
    out = []
    for zc in zcuts:
        i = int(np.argmin(np.abs(z - zc)))
        out.append(line["s"][i])
    return sorted(out)


def between_frames(main, second, zcuts, rng, sag_clicks=(1, 2)):
    """Frames across the band between the two roads, one loft per stretch."""
    A_ = edge_line(main, "west")
    B_ = edge_line(second, "east")
    sa, sb = stretches(A_, zcuts), stretches(B_, zcuts)
    lofts = []
    shared = None                                     # the boundary frame two neighbouring stretches share
    vy = B4.valley_curve()
    for k in range(len(zcuts) - 1):
        a0, a1, b0, b1 = sa[k], sa[k + 1], sb[k], sb[k + 1]
        if a1 - a0 < 6 or b1 - b0 < 6:
            shared = None
            continue
        frames = []
        for m, st in enumerate(stations(a0, a1, rng)):
            if m == 0 and shared is not None:
                frames.append(shared)
                continue
            f = (st - a0) / (a1 - a0)
            i, j = at(A_, st), at(B_, b0 + f * (b1 - b0))
            pa, pb = A_["e"][i], B_["e"][j]
            ya, yb = A_["y"][i], B_["y"][j]
            sha, shb = A_["sh"][i], B_["sh"][j]
            mid = (pa + pb) / 2
            d = np.hypot(vy[:, 0] - mid[0], vy[:, 2] - mid[1])
            floor_y = math.floor(vy[int(np.argmin(d)), 1]) + 1
            pts = [(pa[0], ya, pa[1]), (sha[0], ya, sha[1])]
            n = int(rng.integers(sag_clicks[0], sag_clicks[1] + 1))
            for q in np.sort(rng.uniform(0.3, 0.7, n)):
                p = sha + (shb - sha) * q + rng.uniform(-0.5, 0.5, 2)
                pts.append((p[0], floor_y + rng.integers(0, 2), p[1]))
            pts += [(shb[0], yb, shb[1]), (pb[0], yb, pb[1])]
            frames.append(np.array(pts, float))
        shared = frames[-1]
        lofts.append((f"between z {zcuts[k]}-{zcuts[k + 1]}", frames))
    return lofts


def outer_frames(road, side, zcuts, rng, cliff=None, fan_from=None):
    """Frames from a road's outer edge square across to the board's edge, one loft per stretch."""
    E = edge_line(road, side)
    sv = stretches(E, zcuts)
    xe = L.X1 if side == "east" else L.X0
    lofts, faces = [], []
    shared = None
    for k in range(len(zcuts) - 1):
        s0, s1 = sv[k], sv[k + 1]
        if s1 - s0 < 6:
            shared = None
            continue
        frames = []
        for m, st in enumerate(stations(s0, s1, rng)):
            if m == 0 and shared is not None:
                frames.append(shared)
                continue
            i = at(E, st)
            p, y, sh, n = E["e"][i], E["y"][i], E["sh"][i], E["n"][i]
            z = p[1]
            far_y = B4.edge_profile(z, side)
            rise = cliff(z) if cliff else 0
            if rise:
                top = p + n * 2.0
                faces.append(np.array([(p[0], y, p[1]), (top[0], y + rise, top[1])]))
                pts = [(top[0], y + rise, top[1])]
                base, h0 = top, y + rise
            else:
                pts = [(p[0], y, p[1]), (sh[0], y, sh[1])]
                base, h0 = sh, y
            far = np.array([xe, z])
            if abs(far[0] - base[0]) < 3:
                continue
            for q in np.sort(rng.uniform(0.15, 0.85, int(rng.integers(1, 4)))):
                pp = base + (far - base) * q + np.array([0.0, rng.uniform(-2, 2)])
                h = h0 + (far_y - h0) * (q ** 0.8) + rng.integers(-1, 2)
                pts.append((pp[0], max(h, h0), pp[1]))
            pts.append((far[0], far_y, far[1]))
            frames.append(np.array(pts, float))
        shared = frames[-1] if frames else None
        lofts.append((f"{side} of {road['name']} z {zcuts[k]}-{zcuts[k + 1]}", frames))
    return lofts, faces


def fan_frames(road, side, z0, z1, peak, rng, count=6):
    """The back mountain: a few frames from the road's edge fanning up to the peak and on to the board's edge,
    clicked steeply, a flat of three clicks at the top where a tree can stand."""
    E = edge_line(road, side)
    sv = stretches(E, [z0, z1])
    frames = []
    for st in np.linspace(sv[0], sv[1], count):
        i = at(E, st)
        p, y = E["e"][i], E["y"][i]
        pk = np.array([peak[0], peak[2]]) + rng.uniform(-6, 6, 2)
        d = pk - p
        pts = [(p[0], y, p[1])]
        for q, dh in ((0.25, 0.35), (0.55, 0.8)):
            pp = p + d * q + rng.uniform(-2, 2, 2)
            pts.append((pp[0], y + (peak[1] - y) * dh + rng.integers(-1, 2), pp[1]))
        for off in (0.0, 3.0):                                  # the flat top
            pp = pk + d / (np.linalg.norm(d) + 1e-9) * off
            pts.append((pp[0], peak[1] - rng.integers(0, 2), pp[1]))
        edge = np.array([L.X0, pk[1] + d[1] * 0.3])
        pts.append((edge[0], peak[1] - 6, edge[1]))
        frames.append(np.array(pts, float))
    return frames


def build(variant="areas", seed=3):
    rng = np.random.default_rng(11)
    roads = B4.paths(seed)
    for n, r in roads.items():
        r["name"] = n
    V = A.Volume(x0=L.X0, z0=0, nx=L.X1 - L.X0 + 1, nz=256, ny=B4.NY)
    J = A.BlockJournal(V)
    J.step("floor", lambda: V.fill_floor(4, A.TERRAIN), intent="base")
    for n, r in roads.items():
        J.step(f"road {n}", lambda r=r: A.road(V, r["knots"], A.PATH, width=r["width"], down=True), intent="road")
    skip = RD.road_cols(V)
    cuts = [26, 70, 120, 165, 210, 250] if variant != "one-band" else [26, 250]
    plan = []
    plan += between_frames(roads["main"], roads["second"], cuts, rng)
    lo, faces_e = outer_frames(roads["main"], "east", [4, 50, 100, 150, 200, 252], rng,
                               cliff=B4.cliff_fn("main", "east"))
    plan += lo
    lo, faces_w = outer_frames(roads["second"], "west", [26, 70, 118, 172, 205], rng,
                               cliff=B4.cliff_fn("second", "west"))
    plan += lo
    plan.append(("the back mountain (a fan)", fan_frames(roads["second"], "west", 205, 250, PEAK, rng)))
    faces = faces_e + faces_w
    for g, run in enumerate(B4.runs(faces)):            # each cliff its own loft: one loft over two areas bridges them
        J.step(f"loft cliff {g + 1}", lambda fr=run: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=skip),
               intent="cliff")
    for name, frames in plan:
        if len(frames) >= 2:
            J.step(f"loft {name}", lambda fr=frames: A.loft(V, fr, A.TERRAIN, down=True, skip_cols=skip),
                   intent="terrain")
    mid = [np.array([(L.X0, 12, z), (-30, 10, z), (-12, 7, z), (0, 5, z), (12, 7, z), (30, 10, z), (L.X1, 13, z)],
                    float) for z in (0, 4, 8, 12, 16)]
    J.step("loft the middle", lambda: A.loft(V, mid, A.TERRAIN, down=True, skip_cols=skip), intent="terrain")
    back = [np.array([(L.X0, B4.edge_profile(z, "west"), z), (-30, B4.edge_profile(z, "west") - 6, z),
                      (-6, 44, z), (4, 43, z), (20, 47, z), (L.X1, B4.edge_profile(z, "east"), z)], float)
            for z in (246, 250, 255)]
    J.step("loft the back", lambda: A.loft(V, back, A.TERRAIN, down=True, skip_cols=skip), intent="terrain")
    J.step("gap fill", lambda: B4._gaps(V), intent="terrain")
    lift = {"lift0": 0, "lift4": 4}.get(variant, 2)
    river = B4.river_knots(V, falling=variant == "falling-clicks", lift=lift)
    J.step("river", lambda: A.river(V, river, A.WATER, start=2, end=4, decline=1.0, banks_before=True, lowest=1),
           intent="river")
    J.step("level the river", lambda: B4._level(V), intent="water")
    J.step("lake", lambda: B4._lake(V), intent="water")
    J.step("markers", lambda: B4._markers(V), intent="marker")
    named = {n: f for n, f in plan}
    if faces:
        named["cliffs"] = faces
    return dict(V=V, J=J, roads=roads, plan=named, variant=variant)


def fire(frames, step=0.6):
    """The loft's frames as the plugin's fire particles show them: a dot every `step` blocks along each frame's
    spline (the cross-curve through its clicks)."""
    pts = []
    for f in frames:
        if len(f) < 2:
            continue
        sp = A.Spline(np.asarray(f, float))
        q = sp.sample(60)
        seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        for s in np.arange(0, seg[-1], step):
            j = int(np.searchsorted(seg, s))
            pts.append(tuple(q[min(j, len(q) - 1)]))
    return pts


def renders(b, tag):
    V = b["V"]
    marks = []
    for name, frames in b["plan"].items():
        col = (255, 160, 20) if name != "cliffs" else (255, 40, 40)
        marks.append(dict(kind="points", pts=fire(frames, 1.2), color=col, r=1))
    for r in b["roads"].values():
        marks.append(dict(kind="points", pts=[(x, y, z) for x, y, z in r["knots"]], color=(0, 220, 255), r=3))
    NB.render(V.a, os.path.join(C.RENDERS, f"b5-{tag}-view.png"), x0=V.x0, z0=V.z0, yaw=135, pitch=28, scale=4.5,
              ylo=0, title=f"board 5, {tag}: the built half from the author's screenshot's side")
    NB.render(V.a, os.path.join(C.RENDERS, f"b5-{tag}-frames.png"), x0=V.x0, z0=V.z0, yaw=180.01, pitch=70,
              scale=4, ylo=0, marks=marks, title=f"board 5, {tag}: from above, every loft frame drawn as the plugin's "
                                                f"fire particles (orange), cliffs' faces red, road knots cyan")
    # the bare slab with the roads as ribbons in the air and the frames only, as in the author's first fire screenshot
    R = A.Volume(x0=V.x0, z0=V.z0, nx=V.nx, nz=V.nz, ny=V.ny)
    R.fill_floor(4, A.TERRAIN)
    for r in b["roads"].values():
        A.road(R, r["knots"], A.PATH, width=r["width"], down=False)
    fm = [dict(kind="points", pts=fire(fr, 0.8), color=(255, 170, 30) if n != "cliffs" else (255, 60, 60), r=1,
               outline=None) for n, fr in b["plan"].items()]
    NB.render(R.a, os.path.join(C.RENDERS, f"b5-{tag}-fire.png"), x0=V.x0, z0=V.z0, box=(L.X0, L.X1, 60, 200),
              yaw=180.01, pitch=30, scale=6, ylo=0, marks=fm,
              title=f"board 5, {tag}: the roads before the loft, its frames as fire, looking west as the author's "
                    "first screenshot does")
    for nm, box, yaw, pitch in (("between", (-35, 35, 90, 150), 135, 40), ("mountain", (-47, 0, 190, 255), 200, 35)):
        NB.render(V.a, os.path.join(C.RENDERS, f"b5-{tag}-{nm}.png"), x0=V.x0, z0=V.z0, box=box, yaw=yaw,
                  pitch=pitch, scale=7, title=f"board 5, {tag}: {nm}, close")


def main():
    variants = sys.argv[1:] or ["areas", "one-band", "falling-clicks", "lift0", "lift4"]
    for v in variants:
        b = build(v)
        R = B4.readings(b)
        txt = B4.fmt(v, R, b["J"])
        say(txt)
        renders(b, v)
        np.savez_compressed(os.path.join(os.environ.get("REF_SCRATCH", "/tmp"), f"b5-{v}.npz"), a=b["V"].a)
    with open(os.path.join(C.RENDERS, "b5-readings.txt"), "w") as fh:
        fh.write("\n\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
