"""The builder: a board's steps run in order, each copy of the board kept as a shot."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.spatial import Delaunay

from pgmvox.ground import arceon as A
from pgmvox.ground import shaped as SH

from . import boxes as BX
from . import caves as CV
from . import islands as IS
from . import landforms as LFM
from . import spaces as SP
from . import checks as CK
from .board import Canvas, load
from .finish import paint, water
from .first_pass import first_pass, lay_first_pass
from .flats import clear_marks, lay_flat, mark_places, markers, wall_frames
from .mesh import bowl, edge_points, knoll_points, mesh_fill, peaks, tidy, turned, with_basins
from .road import lay_road, lay_road_turned, middle_plan, quarter_frames, road_cols, road_of, snap_to
from .rocks import place_rocks
from .sym import of as symmetry_of

# the steps' names, in order; a shot's name starts with its number
STEPS = ["1 the path and the places at their heights", "2 the flat areas (their clicks in pink)",
         "3 the first pass along the path: its clicks", "4 the first pass lofted", "5 the mountains' crests",
         "6 the mesh: its points and triangles", "7 the land from the mesh", "7a single blocks evened",
         "7b the caves carved", "7d the rocks", "8 water in the lake", "8b paths painted on", "9 markers",
         "7c the boxes opened, their doors cut", "7e the underground spaces carved, their walls and roofs held"]


@dataclass
class Built:
    """What a build leaves: the shots (name, block array, marks, stage array), the extra maps (file stem, title,
    block array, marks), the check lines in the order they were made, the caves' and rocks' report, and the
    numbers the closing checks need."""
    board: dict
    shots: list = field(default_factory=list)
    maps: list = field(default_factory=list)
    lines: list = field(default_factory=list)
    report: list = field(default_factory=list)
    water: int = 0
    road_c: np.ndarray = None
    sym: object = None
    roads: list = field(default_factory=list)
    build_zone: object = None
    designed: np.ndarray = None

    def whole(self, i=-1):
        """Shot i of a symmetric board made whole, in the world's frame: (block array, stage array, x0, z0). A board
        drawn whole is returned as it is."""
        _n, a, _m, st = self.shots[i]
        b = self.board["box"]
        if self.sym is None:
            return a, st, b["x"][0], b["z"][0]
        S = self.sym
        wa, ws = S.whole(a, b["x"][0], b["z"][0]), S.whole(st, b["x"][0], b["z"][0])
        a2, x0, z0 = S.world(wa, S.wx0, S.wz0)
        s2, _x, _z = S.world(ws, S.wx0, S.wz0)
        return a2, s2, x0, z0

    def final(self):
        """The last shot as a volume."""
        _n, a, _m, _st = self.shots[-1]
        b = self.board["box"]
        return A.Volume(x0=b["x"][0], z0=b["z"][0], nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())


def _vol(V, a):
    return A.Volume(x0=V.x0, z0=V.z0, nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())


def flat_list(bd, rng_faces):
    """The flat areas in the order they are laid: the middle, the board's flats, then each wall mouth's face. A flat
    given as a shape (an `outline`, or a `kind`: cliff, rings, wall) becomes the pieces `pgmvox.ground.shaped` lays
    it with, drawn from its own `seed` or from `seeds.shapes` plus its index among the flats; a flat of written
    frames is passed on as it is."""
    out = []
    for j, F in enumerate(bd["flats"]):
        if F.get("kind") or "outline" in F:
            rng = np.random.default_rng(F.get("seed", bd["seeds"]["shapes"] + j))
            out += SH.pieces(F, rng)
        else:
            out.append(dict(F))
    if bd["caves"]:
        out += [dict(name=f"cave mouth {k}", fr=wall_frames(m, rng_faces), designed=True)
                for k, m in CV.wall_mouths(bd["caves"])]
    return out


def build(board, say=print):
    """Run every step of the stepwise lofted method on a board (a file path, or a dict as `load` returns it).
    Lines the steps print as they go (the painted paths) go to `say`. Returns a Built."""
    bd = board if isinstance(board, dict) and "tuning" in board else load(board)
    box, T, seeds = bd["box"], bd["tuning"], bd["seeds"]
    floor = box["floor"]
    out = Built(board=bd)
    shots = out.shots
    cave = bd["caves"]
    flats_ = flat_list(bd, np.random.default_rng(seeds["mouth faces"]) if cave else None)
    seam = symmetry_of(bd)                                   # None, or the board's symmetry (sym.Sym)
    out.sym = seam
    knots = bd["road"]
    if bd["middle"]:
        knots, mfr = middle_plan(bd["road"], bd["middle"], seam)
        mid = [dict(name="middle", fr=mfr)]
        if seam.op == "cw":                                  # a quarter-turn middle: the half-turn one and its quarter
            mid.append(dict(name="middle, a quarter turned", fr=quarter_frames(mfr)))
        flats_ = mid + flats_
    cs = CV.courses(cave, seeds["courses"]) if cave else None

    cv = Canvas(box)
    V = cv.V
    inside = None
    if bd["outline"]:                                        # a board that is not a rectangle
        from pgmvox.geom.shapes import inside as _inside
        I, K = np.meshgrid(np.arange(V.nx) + V.x0 + 0.5, np.arange(V.nz) + V.z0 + 0.5, indexing="ij")
        inside = _inside(I, K, bd["outline"])
    if seam is not None and seam.gap:                        # the land begins `gap` blocks from every seam
        I, K = np.meshgrid(np.arange(V.nx) + V.x0, np.arange(V.nz) + V.z0, indexing="ij")
        land = ~seam.near(I, K, seam.gap)
        inside = land if inside is None else inside & land
    land = np.any([inside] + IS.masks(V, bd), axis=0) if (bd["islands"] and inside is not None) else inside
    rng = np.random.default_rng(seeds["first pass"])
    V.fill_floor(floor, A.TERRAIN)
    cv.mark("the rectangle")
    roads = [road_of(knots, T["road_width"])]               # the main path, then each branch from a road before it
    for R in bd["roads"][1:]:
        roads.append(road_of(snap_to(R["knots"], roads, seam), T["road_width"]))
    for j, r in enumerate(roads):
        r["band"] = bd["roads"][j]["band"] or bd["band"]
        r["name"] = "road" if j == 0 else f"road {j + 1}"
        if seam is not None:
            lay_road_turned(V, r, seam)
        else:
            lay_road(V, r)
    out.roads = roads
    cv.mark("road")
    mark_places(V, bd["places"], floor)
    shots.append((STEPS[0], V.a.copy(), [], cv.stage.copy()))
    clear_marks(V)

    masks, flat_m, fab = {}, np.zeros((V.nx, V.nz), bool), []
    for F in flats_:
        m, fr = lay_flat(cv, F)
        masks[F["name"]] = m
        flat_m |= m
        fab += list(fr)
    if bd["boxes"]:                                          # held boxes, laid with the flat areas (boxes.py)
        fab += BX.lay(cv, bd, flat_m)
        for F in BX.boxes(bd):                               # a box's walls are designed faces
            cv.design([c for face in ("front", "back", "left", "right") for c in F.wall(face)])
    marks2 = [("pink", fab)]
    if bd["spaces"]:                                         # underground spaces' gate aprons (spaces.py)
        marks2.append(("lines", SP.lay(cv, bd, flat_m)))
    out.designed = cv.designed
    shots.append((STEPS[1], V.a.copy(), marks2, cv.stage.copy()))

    passes, breaks = {}, {}
    for j, r in enumerate(roads):                            # each road seen by the first pass on both sides
        other = _other_roads(V, roads, j) if len(roads) > 1 else None
        for side in ("east", "west"):
            key = side if j == 0 else f"{r['name']}, {side}"
            breaks[key] = []
            passes[key] = first_pass(V, r, side, flat_m, rng, r["band"], T, seam, inside, other, breaks[key])
    marks = [("frames", [f for f, _ in fr], [how for _, how in fr]) for fr in passes.values()]
    shots.append((STEPS[2], V.a.copy(), marks, cv.stage.copy()))
    lay_first_pass(cv, passes, flat_m, floor, breaks)
    shots.append((STEPS[3], V.a.copy(), marks, cv.stage.copy()))

    peaks(cv, bd["crests"])
    shots.append((STEPS[4], V.a.copy(), [("crest", bd["crests"])], cv.stage.copy()))

    if bd["boxes"]:                                          # the boxes raised to their roofs (boxes.py)
        BX.rise(cv, bd)
    fresh = SP.rise(cv, bd) if bd["spaces"] else None       # the spaces held solid to their roofs (spaces.py)
    if bd["islands"]:                                        # the islands are the mesh's alone (islands.py)
        IS.clear(cv, bd, floor)
    laid = (V.top() > floor) | road_cols(V)
    if bd["boxes"]:
        laid = BX.unlaid(V, laid, bd)
    if fresh is not None:                                    # a space's columns nothing laid stay the mesh's
        laid &= ~fresh
    P = edge_points(V, laid, bd["crests"], bd["edges"], outline=bd["outline"], seam=seam)
    if bd["boxes"]:
        P = BX.rim(V, P, bd)
    if bd["islands"]:
        P = IS.points(V, P, bd)
    P = with_basins(V, P, bd["basins"])
    if bd["landforms"]:                                      # the studio's landforms as mesh points (landforms.py)
        P, line = LFM.points(V, P, laid, bd, seam, inside)
        out.report.append(line)
    if cave:                                                 # knolls, and rock over the caves' courses
        P = np.vstack([P, knoll_points(V, bd["knolls"])])
        Q, short = CV.cover_points(V, laid, P, cave, cs)
        out.report.append(f"rock over the courses: {len(Q)} mesh points added; under laid ground, short of cover at "
                          f"{len(short)} points {short[:8]}")
        P = np.vstack([P, Q]) if len(Q) else P
    elif bd["knolls"]:
        P = np.vstack([P, knoll_points(V, bd["knolls"])])
    if bd["boxes"]:                                          # rock over the buried roofs, as over the courses
        Q, short = BX.cover(V, laid, P, bd)
        out.report.append(f"cover over the buried roofs: {len(Q)} mesh points added; under laid ground, short of "
                          f"cover at {len(short)} points {short[:8]}")
        P = np.vstack([P, Q]) if len(Q) else P
    if bd["spaces"]:                                         # rock over the spaces' roofs, as over the courses
        Q, short = SP.cover(V, laid, P, bd)
        out.report.append(f"cover over the spaces' roofs: {len(Q)} mesh points added; under laid ground, short of "
                          f"cover at {len(short)} points {short[:8]}")
        P = np.vstack([P, Q]) if len(Q) else P
    if seam is not None:
        P = turned(V, P, seam)
    tri = Delaunay(P[:, :2])
    shots.append((STEPS[5], V.a.copy(), [("mesh", P, tri.simplices)], cv.stage.copy()))
    mesh_fill(cv, P, laid, bd["crests"], T["white"])
    cv.step("the mesh, eased round the basins", lambda: bowl(V, laid, bd["basins"], seam))
    if inside is not None:                                   # the lofts and the mesh are cut at the outline: void past it
        V.a[~land[:, None, :].repeat(V.ny, axis=1)] = A.AIR
        cv.stage[V.a == A.AIR] = 0
        if bd["underside"] or bd["islands"]:
            out.report.append(f"undersides: {IS.undersides(cv, bd, inside, seam)} blocks cut under the land")
    shots.append((STEPS[6], V.a.copy(), [], cv.stage.copy()))

    if cave:
        _caves_and_rocks(bd, out, cs)
    if bd["boxes"]:                                          # the boxes opened after the caves (boxes.py)
        _n, a, _m, st = shots[-1]
        V, st = _vol(V, a), st.copy()
        out.report.append(f"boxes opened: {BX.hollow(V, st, bd)} blocks")
        cut = BX.undersides(V, st, bd)
        if cut is not None:
            out.report.append(f"box undersides: {cut} blocks cut under the boxes with `under`")
        shots.append((STEPS[13], V.a.copy(), [], st))
    if bd["spaces"]:                                         # the spaces carved after the boxes (spaces.py)
        _n, a, _m, st = shots[-1]
        V, st = _vol(V, a), st.copy()
        n, held = SP.carve(V, st, bd)
        out.report.append(f"spaces carved: {n} blocks; {held} blocks of floor, roof, wall and steps held")
        shots.append((STEPS[14], V.a.copy(), [], st))

    _n, a, _m, stage = shots[-1]
    V = _vol(V, a)
    out.water = water(V, bd["basins"], seam)
    shots.append((STEPS[10], V.a.copy(), [], stage.copy()))
    if bd["painted"]:
        stage = stage.copy()
        npaint = 0
        for k in bd["painted"]:
            n, line = paint(V, stage, k)
            npaint += n
            say(line)
            out.lines.append(line)
        shots.append((STEPS[11], V.a.copy(), [], stage.copy()))
        line = f"painted path columns: {npaint}"
        say(line)
        out.lines.append(line)
    markers(V, bd["places"])
    shots.append((STEPS[12], V.a.copy(), [], stage.copy()))
    out.road_c = road_of(bd["road"], T["road_width"])["c"]
    if seam is not None and seam.gap:
        from pgmvox.play.rules import Build
        land = seam.whole(V.top() >= 0, V.x0, V.z0, False)
        out.build_zone = Build(areas=seam.gap_rects(land))
    return out


def _other_roads(V, roads, j):
    """The columns of every road but road j: the path's columns less those within road j's half width of its line."""
    from scipy.spatial import cKDTree
    c = roads[j]["c"]
    I, K = np.meshgrid(np.arange(V.nx) + V.x0 + 0.5, np.arange(V.nz) + V.z0 + 0.5, indexing="ij")
    d, _ = cKDTree(c[:, [0, 2]]).query(np.column_stack([I.ravel(), K.ravel()]))
    own = d.reshape(I.shape) <= roads[j]["width"] / 2 + 1.0
    return road_cols(V) & ~own


def _caves_and_rocks(bd, out, cs):
    """Steps 7a-7d on the land from the mesh: single blocks evened, the caves carved and checked, the rocks laid."""
    cave, box, seeds = bd["caves"], bd["box"], bd["seeds"]
    shots = out.shots
    _n, a, _m, st = shots[-1]
    b = bd["box"]
    V = A.Volume(x0=b["x"][0], z0=b["z"][0], nx=a.shape[0], nz=a.shape[2], ny=a.shape[1], a=a.copy())
    st = st.copy()
    out.report.append(f"single-block spikes and pits evened: {tidy(V, st)}")
    shots.append((STEPS[7], V.a.copy(), [], st.copy()))
    before = V.a.copy()
    n = CV.carve(V, cs, np.random.default_rng(seeds["carving"]))
    st = st.copy()
    st[V.a == A.AIR] = 0
    shots.append((STEPS[8], V.a.copy(), [], st))
    out.report.append(f"carved {n} blocks")
    out.report.extend(CV.check(V, before, cave, cs, bd["places"], box))
    carved = (before != A.AIR) & (V.a == A.AIR)
    st = st.copy()
    out.report.append("before the rocks:")
    out.report.extend(CV.mouth_ways(V, cave))
    if bd["rocks"]:
        out.report.append("rocks:")
        out.report.extend(place_rocks(V, st, carved, bd["rocks"], cave, bd["painted"], seeds["rocks"]))
        out.report.extend(CV.mouth_ways(V, cave))
        if bd["rocks"]["seen_from_road"]:
            out.report.append(CV.mouth_seen(V, cave, bd["rocks"]["seen_from_road"]))
    shots.append((STEPS[9], V.a.copy(), [], st))
    out.report.append(CK.land_line(V))
    lines = [([(x, z) for x, _y, z, *_r in CV.course(cs, nm, 1.0)[0]], (230, 40, 200)) for nm in cs]
    spots = [(m["at"][0], m["at"][1], k, (230, 40, 200) if m["kind"] == "wall" else (255, 200, 0), m.get("face"))
             for k, m in cave["mouths"].items()]
    out.maps.append(("0-cave-plan", "the caves' courses and mouths (yellow: a shaft)", V.a.copy(),
                     [("lines", lines), ("spots", spots)]))


def closing_lines(built):
    """The checks on the finished board: steps and strips, the seam (a board with a middle), and the path's turns."""
    V = built.final()
    stage = built.shots[-1][3]
    lines = [CK.surface_line(V, stage, built.water)]
    bd = built.board
    if bd.get("shaped") or bd.get("relief_given"):           # designed faces apart from stray steps
        bands = [bd["band"]] + [r["band"] for r in bd["roads"] if r["band"]]
        lines.append(CK.apart_line(V, built.designed, bd["relief"], bands))
    if built.sym is not None:
        lines.append(CK.seam_line(V, built.sym))
    if built.build_zone is not None:
        lines.append(f"the build zone over the gap (play.rules.Build areas, x0 z0 x1 z1): {built.build_zone.areas}")
    for r in built.roads[1:]:
        lines.append(CK.road_line(r["c"], built.sym, r["name"]))
    lines.append(CK.road_line(built.road_c, built.sym))
    return lines


def whole(a, stage, sym=None):
    """Both halves of a symmetric board in the board's frame: the drawn part and every image of it (`sym.Sym.whole`;
    left out, the half turn, the half turned 180 degrees placed before it in z)."""
    if sym is None:
        from .sym import Sym
        n = a.shape[0]
        sym = Sym("half", dict(x=[-n // 2, n // 2 - 1], z=[0, a.shape[2] - 1]))
    x0, z0 = sym.box[0], sym.box[2]
    return sym.whole(a, x0, z0), sym.whole(stage, x0, z0)
