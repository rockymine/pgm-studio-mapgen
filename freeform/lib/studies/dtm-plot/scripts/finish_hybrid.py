"""The hybrid map finished: `boards/map-hybrid.json` as `map_hybrid.py` leaves it, painted and dressed by
`pgmvox.scenery.finish` in one of pgmvox's themes, with the dressing `maps/HYBRID.md` asks for. No world is written.

    python finish_hybrid.py                 # the temperate theme; `python finish_hybrid.py snowy` for another

The board is built by `pgmvox.ground.stepwise` and taken at step 8b (the paths painted on, before the markers), as
`finish_themes.py` takes it. `boards/finish/map-hybrid.json` says where things stand; three of its keys are this
script's, because `scenery.finish.dress` does not take them:

    hamlets   several hamlets, each `scenery.finish`'s `hamlet` ({start, houses, says}); `dress` sites one
    rocks     the board file's `rocks` section (`{gap, items}`), laid with stepwise's `place_rocks` on a copy of
              the 8b shot, so the board and its checks are untouched and the rocks reach the paint as rock
    boxes     true: the board's held boxes detailed (`volume.held.detail`) and the wool laid in its room
    buildings {box name: style}: those boxes built by `volume.dress.building` in that style from
              `pgmvox/data/interiors.json` instead of `held.detail`; a wool room's glass takes its wool's dye
    interiors {space name: style}, or one style for every space: each held space opened again
              (`held.open_in`, since a box's floor closes a stair's head) and dressed by `volume.dress.space`

Every box and every dressed space claims its columns in the board's one provenance (`m["prov"]`,
`core.provenance.Provenance`) before the paths are found and the paint is laid (`claim_held`), so the paint resolves
its targets with the buildings already standing; the hamlets' houses claim theirs as they are sited. The route
record (`m["routes"]`) takes the underground's routes beside the painted paths (`record_underground`).

Writes `renders/maps/hybrid-finished/`: the whole board from the south-east and the south-west with the biome
tint, the cover and the clouds, the south-east view bare, close views, the biome field, and `finish.txt` with the
board's own checks appended, which must read as `renders/maps/hybrid/checks.txt` does.
"""
from __future__ import annotations

import contextlib
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, LIB)
os.environ.setdefault("PGM_STUDIO_ROOT", "/home/user/rockymine/pgm-studio")   # the corpus's trees load offline

from pgmvox.built import build as BB  # noqa: E402
from pgmvox.core.blocks import B  # noqa: E402
from pgmvox.ground import arceon as A  # noqa: E402
from pgmvox.ground import stepwise as S  # noqa: E402
from pgmvox.ground.stepwise import boxes as BX  # noqa: E402
from pgmvox.ground.stepwise.board import expand_rocks  # noqa: E402
from pgmvox.ground.stepwise.rocks import place_rocks  # noqa: E402
from pgmvox.scenery import finish as F  # noqa: E402
from pgmvox.surface import theme as TH  # noqa: E402
from pgmvox.volume.held import HeldBox, detail  # noqa: E402

BOARDS = os.path.join(HERE, "..", "boards")
RENDERS = os.path.join(HERE, "..", "renders", "maps")
WOOL_DYE = {"lime": 5, "magenta": 2, "orange": 1, "yellow": 4, "light blue": 3, "cyan": 9, "pink": 6, "purple": 10,
            "red": 14, "blue": 11, "green": 13, "white": 0}


def shot_8b(built):
    """The last shot before the markers (8b, or 8 on a board with no painted paths) as a fresh (block array, stage
    array) pair, and the blocks the caves carved (step 7a to 7b)."""
    _n, a, _m, st = [s for s in built.shots if not s[0].startswith("9")][-1]
    a7a = next(s for s in built.shots if s[0].startswith("7a"))[1] if built.board["caves"] else a
    a7b = next(s for s in built.shots if s[0].startswith("7b"))[1] if built.board["caves"] else a
    carved = (a7a != A.AIR) & (a7b == A.AIR)
    return a.copy(), st.copy(), carved


def rocks(built, a, st, carved, spec, seed):
    """The plan's rocks laid on a copy of the shot by stepwise's own step 7d. Returns the report lines."""
    b = built.board["box"]
    V = A.Volume(x0=b["x"][0], z0=b["z"][0], nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a)
    r = dict(gap=spec.get("gap", 2), items=expand_rocks(spec["items"]))
    return place_rocks(V, st, carved, r, built.board["caves"], built.board["painted"], seed)


def level_past_edges(c):
    """The columns with every void column given its nearest land's top, so the slope at a cut edge is read level
    with the land, as the studio's `slope_deg(mask=)` reads a neighbour off the land. `terrain.slope_bands` reads the
    slope without the mask, so every column on an edge over the void reads 80-89 degrees and paints as the steep
    band, and the two columns in from it mostly as well."""
    from scipy import ndimage as ndi
    if c["has"].all():
        return c
    _d, (ii, kk) = ndi.distance_transform_edt(~c["has"], return_indices=True)
    return dict(c, top=np.where(c["has"], c["top"], c["top"][ii, kk]))


def held_mask(bd, shape, x0, z0):
    """The columns the board's held boxes stand on, one block round: what a path is routed round."""
    m = np.zeros(shape, bool)
    for b in bd["boxes"]:
        for x, z in HeldBox(b).cols():
            i, k = x - x0, z - z0
            if 0 <= i < shape[0] and 0 <= k < shape[1]:
                m[i, k] = True
    return m


def record_underground(routes, bd):
    """The board's carved routes in the route record beside the surface paths, as `ground.stepwise.spaces.
    underground_routes` reads them off the board: each cave passage's course, each hall's and lane's walk line
    (gates, middle or the line its floor climbs, doors) and each stair's foot and head, with the routes each links
    to. One record a route: a cave is `cave <name>`, a space `space <name>`. Returns how many were added."""
    from pgmvox.ground.stepwise.spaces import underground_routes
    spaces = {s_["name"] for s_ in bd.get("spaces", [])}
    n = 0
    for r in underground_routes(bd, step=1.0):
        name = f"{'cave' if r['kind'] == 'cave' else 'space'} {r['name']}"
        cells = []
        for p, q in zip(r["line"], r["line"][1:] or r["line"]):    # the line a block a point
            k = max(int(np.ceil(max(abs(q[0] - p[0]), abs(q[2] - p[2])))), 1)
            for t in np.linspace(0, 1, k, endpoint=False):
                c = tuple(int(np.floor(p[j] + t * (q[j] - p[j]))) for j in range(3))
                if not cells or cells[-1] != c:
                    cells.append(c)
        last = tuple(int(np.floor(v)) for v in r["line"][-1])
        if not cells or cells[-1] != last:
            cells.append(last)
        L = r.get("length") or float(sum(np.hypot(q[0] - p[0], q[2] - p[2]) for p, q in zip(r["line"], r["line"][1:])))
        routes.add(name, cells, kind="underground", claims_ground=False, line=r["line"], form=r["kind"],
                   links=[f"space {x}" if x in spaces else f"box {x}" for x in r["links"]], length=L,
                   ends=r.get("mouths"))
        n += 1
    return n


def claim_held(prov, bd, plan):
    """The board's held volumes claimed in the provenance before any path or paint resolves its targets: every
    box's footprint as Structure from its floor (`volume.dress.claim_building`), and every space the plan's
    `interiors` dresses, its gates' and doors' columns and its stage-claimed apron (`volume.dress.claim_space`).
    Returns the columns claimed."""
    from pgmvox.volume import dress as DR
    from pgmvox.volume.held import HeldSpace
    n = sum(DR.claim_building(prov, HeldBox(b)) for b in bd["boxes"])
    want = plan.get("interiors")
    for s_ in bd.get("spaces", []):
        if want if isinstance(want, str) else (want or {}).get(s_["name"]):
            n += DR.claim_space(prov, HeldSpace(s_))
    return n


def boxes(w, bd, plan=None, prov=None):
    """Every held box built by pgmvox's builders (`volume.held.detail`), or by `volume.dress.building` in the
    style the plan's `buildings` names for it; the wool on a wool room's floor."""
    from pgmvox.volume import dress as DR
    from pgmvox.volume.held import HeldSpace
    out = []
    styles = (plan or {}).get("buildings") or {}
    for b in bd["boxes"]:
        F_ = HeldBox(b)
        for x, z in F_.cols():                               # the painted ground in its walls, cleared for the builder
            w.ids[x - w.x0, F_.floor:F_.roof + 1, z - w.z0] = B.AIR
            w.dat[x - w.x0, F_.floor:F_.roof + 1, z - w.z0] = 0
        if F_.name in styles:
            dye = WOOL_DYE.get(b["wool"]["color"]) if "wool" in b else None
            well = {c for s_ in bd.get("spaces", []) if s_.get("into") == F_.name
                    for c in HeldSpace(s_).cells() if c[1] >= F_.floor}
            done = DR.building(w, F_, DR.building_style(styles[F_.name]), prov=prov, dye=dye, keep_open=well)
            line = (f"box {F_.name}: built by volume.dress.building as a {styles[F_.name]}: "
                    + ", ".join(f"{k} {v}" for k, v in done.items()))
        else:
            n = detail(w, F_)
            line = f"box {F_.name}: detailed by volume.held.detail ({F_.kind}), {n} blocks changed"
            if prov is not None:
                DR.claim_building(prov, F_)
        if "wool" in b:
            fx, fz = (F_.x0 + F_.x1) // 2, (F_.z0 + F_.z1) // 2
            w.set(fx, F_.floor + 1, fz, B.WOOL, WOOL_DYE.get(b["wool"]["color"], 0))
            line += f"; the {b['wool']['color']} wool at ({fx}, {F_.floor + 1}, {fz})"
        out.append(line)
    return out


def interiors(w, bd, plan, prov=None):
    """Every held space opened again and dressed by `volume.dress.space` in the style the plan's `interiors`
    names for it (one name: every space), in the board's order: a space writes its own blocks in the columns of the
    spaces dressed after it, as if they had not claimed yet. Returns the report lines."""
    from pgmvox.volume import dress as DR
    from pgmvox.volume.held import HeldSpace, open_in
    want = plan.get("interiors")
    out = []
    names = [s_["name"] for s_ in bd.get("spaces", [])]
    for j, s_ in enumerate(bd.get("spaces", [])):
        sp = HeldSpace(s_)
        n_open = open_in(w, sp)
        name = want if isinstance(want, str) else (want or {}).get(sp.name)
        if not name:
            continue
        later = tuple(("space", n) for n in names[j + 1:])    # claimed before the paint, dressed after this one
        done = DR.space(w, sp, DR.space_style(name), prov=prov, share=later)
        out.append(f"space {sp.name}: dressed in the {name} style ({n_open} cells opened again): "
                   + ", ".join(f"{k} {v}" for k, v in done.items()))
    return out


def dress(w, m, th, plan, places, rng):
    """`scenery.finish.dress` with several hamlets: the marker, each hamlet sited in turn, then where trunks and
    cover may stand from every footprint and path, the trees, the cover, the biome field and the snow."""
    if plan.get("marker"):
        mx, mz, hgt, blk = plan["marker"]
        y = int(m["top"][mx - w.x0, mz - w.z0])
        w.ids[mx - w.x0, y + 4:y + 4 + hgt, mz - w.z0] = TH.block(blk)[0]
    foot = np.zeros((w.sx, w.sz), bool)
    paved = np.zeros_like(foot)
    houses, branches = [], {}
    ps, gs = th["sets"]["small path"], th["sets"]["grass"]
    for hp in plan.get("hamlets", []):
        hs, br, ft, pv = BB.hamlet(
            w, [tuple(h) for h in hp["houses"]], th["house"], tuple(hp["start"]),
            avoid=m["cave_face"] | m["wet"] | foot, path=tuple(b for b, _s in ps["blocks"]),
            path_weights=tuple(s for _b, s in ps["blocks"]), site_top=gs["blocks"][0][0],
            site_under=gs["soil"][0] if gs.get("soil") else th["fill"], site_fill=th["fill"],
            measure={"road": m["road"], "face": m["cave_face"], "water": m["wet"]})
        houses += hs
        branches.update(br)
        foot |= ft
        paved |= pv
    F.claim_houses(m, w, houses)
    F.record_hamlet(m, w, branches, paved)
    F.keep_off(m, w, foot, paved, places, plan.get("keep"))
    if plan.get("no_trees"):                                 # boxes the plan keeps every trunk off
        for x0, z0, x1, z1 in plan["no_trees"]:
            m["tree_ok"][max(x0 - w.x0, 0):x1 - w.x0 + 1, max(z0 - w.z0, 0):z1 - w.z0 + 1] = False
    wd = F.woods(w, m, rng, th, plan)
    F.claim_trees(m, w, wd["placed"])
    X, Z = w.grid()
    copse_mask = np.zeros(foot.shape, bool)
    for px, pz, crown, _name in wd["placed"]:
        if not wd["forest"][px - w.x0, pz - w.z0]:
            copse_mask |= np.hypot(X - px, Z - pz) <= crown
    cv = F.cover(w, m, rng, th, wd["forest"])
    bp = plan.get("biomes", {})
    high = bp.get("high_above")
    if high is None:
        high = float(np.quantile(m["top"][m["has"]], bp.get("high_share", 0.7)))
    bio = F.biome_field(w, m, wd["forest"], copse_mask, th["biomes"], high)
    sn = F.snow(w, m, th, rng, wd["placed"], m["road"] | m["small"] | paved) if th.get("snow") else None
    return dict(houses=houses, branches=branches, foot=foot, paved=paved, woods=wd, cover=cv, biomes=bio, snow=sn,
                high_above=high)


def finish(built, th, plan, out, sy=96, title=None, before_dress=None):
    """The board's drawn half finished: rocks, paint, the boxes detailed (and `before_dress(w, m)`, a board's own
    detail), the dressing, the whole board under the sky, the report and the pictures. Returns (lines, half world,
    maps, what was dressed)."""
    bd = built.board
    box = bd["box"]
    a, st, carved = shot_8b(built)
    lines = []
    if plan.get("rocks"):
        lines.append("rocks laid on the finish's copy of step 8b (stepwise's place_rocks, the board untouched):")
        lines += rocks(built, a, st, carved, plan["rocks"], plan["rocks"].get("seed", 1000))
    places = {k: tuple(v) for k, v in bd["places"].items()}
    names = {v: k for k, v in S.STAGE_ID.items()}
    cols = F.columns(a, st, S.STAGE_ID, origin=(box["x"][0], box["z"][0]))
    if plan.get("boxes") or plan.get("interiors"):           # the held volumes' claims come before any paint
        claim_held(cols["prov"], bd, plan)
    held = held_mask(bd, cols["has"].shape, box["x"][0], box["z"][0])
    cols, paths = F.lay_paths(cols, plan, places, box["x"][0], box["z"][0], keep=held)
    if paths:
        record_underground(cols["routes"], bd)
    ids, dat, m = F.paint(level_past_edges(cols), th)
    m["top"] = cols["top"]
    w = F.world(ids, dat, box["x"][0], box["z"][0], sy)
    F.ends_at_stamps(m)                                      # a held volume's column is its own, not the paint's
    if plan.get("boxes"):
        lines += boxes(w, bd, plan, m["prov"])
    if plan.get("interiors"):
        lines += interiors(w, bd, plan, m["prov"])
    if before_dress:
        lines += before_dress(w, m) or []
    rng = np.random.default_rng(plan.get("seed", 1616))
    done = dress(w, m, th, plan, places, rng)
    wi, wdt, wb = F.half_turn(w)
    sky_w, pad, cl = F.sky(w, wi, wdt, plan, th, m)
    hs = plan.get("hamlets", [])
    plan_r = dict(plan, hamlet=dict(says="; ".join(h["says"] for h in hs))) if hs else plan
    lines = F.report(m, th, plan_r, done, cl, names, title or plan.get("title", bd["name"])) + lines
    if paths:                                                # a plan with a path network reports the three records
        roofs = np.zeros(m["has"].shape, bool)
        for h in done["houses"]:
            roofs |= h.get("roof", roofs)
        planned = cols["small"] | cols["worn"] | done["paved"]
        lines += paths["lines"] + F.paint_lines(w, m, th, planned, roofs) + m["routes"].lines(m["prov"]) \
            + m["paint"].lines()
    done["paths"] = paths
    if out:
        os.makedirs(out, exist_ok=True)
        F.pictures(out, w, sky_w, pad, wi, wdt, wb, th, plan, done["woods"]["forest"])
    return lines, w, m, done


def main():
    theme = sys.argv[1] if len(sys.argv) > 1 else "temperate"
    with contextlib.redirect_stdout(io.StringIO()):
        built = S.build(os.path.join(BOARDS, "map-hybrid.json"), say=lambda *a: None)
    plan = F.load_plan(os.path.join(BOARDS, "finish", "map-hybrid.json"))
    out = os.path.join(RENDERS, "hybrid-finished" if theme == "temperate" else f"hybrid-finished-{theme}")
    lines, _w, _m, _d = finish(built, TH.load(theme), plan, out, title=f"map-hybrid finished in the {theme} theme")
    import map_hybrid as MH                                  # its own readings, without writing its files
    from pgmvox.ground.stepwise import objectives as OB
    own = built.report + S.closing_lines(built) + [MH.steps4(built)] + BX.check(built)
    w = MH.whole_world(built)
    O = OB.emit(dict(built.board, middle=True), w)
    O.stamp(w)
    k = built.board["road"][0]
    cx, cz = int(round(k[0] + 0.5)), int(k[2]) + 1
    own += MH.readings(built, w, O, [(x, OB._ground(w, x, z) + 1, z) for x, z in ((cx, cz), (-1 - cx, -1 - cz))])
    lines += ["the board's own checks (built afresh, unchanged by the finish):"] + own
    with open(os.path.join(out, "finish.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
