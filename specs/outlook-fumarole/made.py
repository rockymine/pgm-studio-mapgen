"""What Fumarole builds block by block: the platform in the crater, a bore rig, the plant that lives off the steam, and what the ash has left.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a
paint rule of the spec."""
import math

WHITE, STEEL, GREY, ORANGE, DARK, BLACK = (155, 0), (43, 8), (43, 0), (159, 1), (159, 15), (173, 0)
RED, YELLOW, COPPER, OBSIDIAN, GLASS, STEAM = (159, 14), (159, 4), (172, 0), (49, 0), (160, 9), (95, 0)
BARS, HOPPER, CLOTH, TORCH, LADDER, FENCE, IRON = (101, 0), (118, 0), (35, 0), 50, 65, (191, 0), (42, 0)
BARK, PLANK, SLAB, SMOOTH = (162, 13), (5, 5), (44, 0), (43, 8)
ORANGE_ROOF, QUARTZ_STAIR = 108, 156
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3


class Recipe(dict):
    """A recipe of blocks, and the kind of the piece built from it."""

    def __init__(self, piece, parts):
        super().__init__(kind="blocks", parts=parts)
        self.piece = piece

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"    # the heads of the authors


def with_heads(built, turn, *spots):
    """A recipe with the studio's head at each spot, over the block that carries the map's name."""
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in spots], "contents": [{"at": list(at), "head": STUDIO, "turn": turn} for at in spots]})
    return built


def kinds(pieces, recipes):
    """Each piece built of blocks, given the kind of its recipe; a copied tree is a tree."""
    for piece in pieces:
        if piece["kind"] is None:
            piece["kind"] = getattr(recipes[piece["recipe"]], "piece", "tree")
    return pieces


def recipe(label, **parts):
    """A recipe whose later parts win a place an earlier one also states."""
    seen, rows = set(), []
    for name, blocks in reversed(list(parts.items())):
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items())]})
    return Recipe(label, [part for part in reversed(rows) if part["blocks"]])


def ring(into, x, y, z, r, block, thick=1.0):
    """One course of a round shell."""
    for dx in range(-math.ceil(r) - 1, math.ceil(r) + 2):
        for dz in range(-math.ceil(r) - 1, math.ceil(r) + 2):
            if r - thick < math.hypot(dx, dz) <= r + .3:
                into[x + dx, y, z + dz] = block


def pipe(into, *points, block=COPPER, wide=1):
    """A pipe through points that differ along one axis at a time."""
    for (ax, ay, az), (bx, by, bz) in zip(points, points[1:]):
        steps = max(abs(bx - ax), abs(by - ay), abs(bz - az))
        for n in range(steps + 1):
            x, y, z = (a + (b - a) * n // max(1, steps) for a, b in ((ax, bx), (ay, by), (az, bz)))
            for i in range(wide):
                for j in range(wide):
                    into[x + (i if az != bz or ay != by else 0), y + (j if ay == by else 0), z + (j if ay != by else i if ax != bx else 0)] = block


def platform():
    """The platform in the crater: y 0 is its deck, eight legs stand in the lava 17 below. A bridge leads south to the crater's ledge, a broken one
    north, and a gangway eleven below runs west from the foot of a ladder."""
    legs, brace, deck, rail, mast, walk = {}, {}, {}, {}, {}, {}
    for x in (-4, 4):
        for z in (-4, 4):
            legs |= {(x, y, z): ORANGE if y % 6 == 0 else STEEL for y in range(-17, 0)}
            mast |= {(x, y, z): WHITE if y % 4 > 1 else ORANGE for y in range(1, 8)} | {(x, 8, z): (152, 0)}
    legs |= {(-5, y, 0): GREY for y in range(-17, 0)}
    for y in (-13, -7, -2):
        for n in range(-3, 4):
            for side in (-4, 4):
                brace[n, y, side] = brace[side, y, n] = STEEL
    for x in range(-6, 7):
        for z in range(-6, 7):
            far = math.hypot(x, z)
            if far <= 6.6:
                deck[x, 0, z] = ORANGE if far > 5.6 else GREY if far > 3 else SMOOTH
                if far > 5.6 and abs(x) > 1:
                    rail[x, 1, z] = BARS
    for y in range(-10, 1):
        walk[-6, y, 0] = (LADDER, 4)
    for spot in ((-6, 1, 0),):
        rail.pop(spot, None)
    for z in range(5, 18):                                                                  # the whole bridge, five wide between its rails
        for x in range(-2, 3):
            if (x, 0, z) not in deck:
                walk[x, 0, z] = GREY if x else ORANGE if z % 3 == 0 else SMOOTH
        for x in (-3, 3):
            if z > 5:
                walk[x, 0, z] = STEEL
                if z < 15:
                    walk[x, 1, z] = BARS if z % 4 else STEEL
    for x in range(-2, 3):
        for z in range(4, 7):
            rail.pop((x, 1, z), None)
    for z in range(-17, -11):                                                               # what is left of the other
        for x in (-1, 0, 1):
            if (x, z) not in ((1, -12), (-1, -12), (1, -13)):
                walk[x, 0, z] = GREY if x else ORANGE if z % 3 == 0 else SMOOTH
        if z < -13:
            walk[-2, 0, z] = walk[2, 0, z] = STEEL
            walk[-2, 1, z] = walk[2, 1, z] = BARS if z % 4 else STEEL
    for x in range(-11, -5):                                                                # over the lava to the ladder
        for z in (-1, 0, 1):
            walk[x, -11, z] = GREY if z else SMOOTH
    for x in (-9,):
        for z in (-1, 1):
            legs |= {(x, y, z): STEEL for y in range(-17, -11)}
    pipe(brace, (5, -14, 2), (5, -1, 2), block=COPPER, wide=1)
    return recipe("bridge", legs=legs, brace=brace, deck=deck, rail=rail, walk=walk, mast=mast)


def rig():
    """A bore rig astride a vent: four raking legs, a deck in the middle of it and a crown with a wheel. y 0 is the deck."""
    legs, lattice, deck, rail, crown, walk = {}, {}, {}, {}, {}, {}
    for y in range(-12, 19):
        r = 5 if y < 1 else 5 - y * 3 // 18
        for x in (-r, r):
            for z in (-r, r):
                legs[x, y, z] = ORANGE if y % 6 < 2 else STEEL
                if y > 0 and r != 5 - (y - 1) * 3 // 18:
                    out, away = (1 if x > 0 else -1), (1 if z > 0 else -1)
                    legs[x + out, y, z] = legs[x + out, y, z + away] = STEEL
        if y in (6, 12, 18):
            for n in range(-r + 1, r):
                for side in (-r, r):
                    lattice[n, y, side] = lattice[side, y, n] = STEEL
    for x in range(-5, 6):
        for z in range(-5, 6):
            if max(abs(x), abs(z)) > 2:                                                     # the well stays open in the middle
                deck[x, 0, z] = ORANGE if max(abs(x), abs(z)) in (3, 5) else GREY
    for n in range(-4, 5):
        for side in (-5, 5):
            if abs(n) > 2:
                rail[side, 1, n] = BARS
            rail[n, 1, side] = BARS
    for x in range(-12, 13):                                                                # a beam each way to the rim, and the walk on it
        if 5 < abs(x) < 9:
            for z in (-2, -1, 0, 1, 2):
                walk[x, 0, z] = GREY if z else SMOOTH
    for x in range(-2, 3):
        for z in range(-2, 3):
            crown[x, 18, z] = ORANGE if max(abs(x), abs(z)) == 2 else GREY
    crown |= {(0, 19, z): STEEL for z in (-1, 0, 1)} | {(0, 20, 0): (152, 0)}
    return recipe("bridge", legs=legs, lattice=lattice, deck=deck, walk=walk, rail=rail, crown=crown)


def barrel(into, w, d, base, block, rib):
    """A round roof along z over a width of 2w + 1."""
    for x in range(-w, w + 1):
        h = base + round(w * .8 * math.sqrt(max(0, 1 - (x / (w + .5)) ** 2)))
        low = base + round(w * .8 * math.sqrt(max(0, 1 - ((abs(x) + 1) / (w + .5)) ** 2))) if abs(x) < w else base
        for z in range(-d, d + 1):
            for y in range(min(low + 1, h), h + 1):
                into[x, y, z] = rib if z % 4 == 0 else block
    return {(x, y): True for x in range(-w, w + 1) for y in range(base, base + round(w * .8 * math.sqrt(max(0, 1 - (x / (w + .5)) ** 2))))}


def flagged(built, places, side):
    """A recipe with a banner at each place, hung against the wall behind it: the team's colour, a white cone and a plume over it."""
    built["parts"].append({"name": "flag", "blocks": [[*at, 177, side] for at in places],
                           "contents": [{"at": list(at), "color": "team", "patterns": [{"pattern": "bt", "color": "white"}, {"pattern": "mc", "color": "white"}, {"pattern": "bs", "color": "black"}]} for at in places]})
    return built


def vault(roof, rib, a, b, middle, r, eaves, ribs):
    """A round roof along z, half stairs, half slabs, with ribs of another stone. Answers whether a point lies under it."""
    under = lambda x, y, r=r: y < eaves or math.hypot((x - middle) / r, (y - eaves) / (r * .72)) <= 1
    for z in range(a, b + 1):
        smooth(rib if z in ribs else roof, lambda x, y, _: y >= eaves and under(x, y, r + .6) and not under(x, y, r - .6),
               (math.floor(middle - r) - 2, eaves, z), (math.ceil(middle + r) + 2, eaves + math.ceil(r), z), QUARTZ if z in ribs else ACACIA)
    return under


def control_hall():
    """The hall a team spawns in, 13 by 13 and of the turbine hall's kind: brick foot, white panels, a round roof with ribs. Desks look out over the
    plant, bunks and lockers stand at the back."""
    w, eaves, wall, post, glass, roof, rib, inside, floor = 6, 6, {}, {}, {}, {}, {}, {}, {}
    under = vault(roof, rib, -w, w, .5, 7, eaves, (-6, -2, 2, 6))
    for x in range(-w, w + 1):
        for z in range(-w, w + 1):
            if abs(x) == w or abs(z) == w:
                wall |= {(x, y, z): (98, 0) if y == 0 else WHITE for y in range(eaves)}
                if abs(z) == w:
                    wall |= {(x, y, z): WHITE for y in range(eaves, 12) if under(x + .5, y + .5, 6.2)}
    for side in (-w, w):
        out = side + (1 if side > 0 else -1)
        for z in (-6, -2, 2, 6):
            post |= {(out, y, z): STEEL for y in range(5)} | {(out, 5, z): (109, 5 if side > 0 else 4)}
        for z in (-5, -4, -3, -1, 0, 1, 3, 4, 5):
            glass |= {(side, y, z): (95, 9) for y in (2, 3)}
            post[out, 1, z] = (44, 15)
    for z in (-w, w):
        glass |= {(x, y, z): (95, 9) for y in (7, 8) for x in (-2, -1, 0, 1, 2)}
    for x in (-1, 0, 1):
        for y in range(3):
            wall.pop((x, y, -w))
        post[x, 3, -w] = STEEL
        post[x, 4, -w - 1] = (109, 6)
    post |= {(x, y, -w): STEEL for x in (-2, 2) for y in range(4)}
    for side in (-1, 1):                                                                    # desks under the windows to the plant, a chair at each
        for z in (-4, -3, 3, 4):
            inside[side * 5, 0, z] = (156, 5 if side < 0 else 4)
        inside[side * 5, 1, -4] = (151, 0)
        inside[side * 4, 0, 3] = (163, 1 if side > 0 else 0)
    for x in (-4, -3, 3, 4):                                                                # lockers at the back wall
        inside |= {(x, y, 5): STEEL if y < 2 else (44, 0) for y in range(3)}
    inside |= {(x, 2, -5): (TORCH, 3) for x in (-3, 3)} | {(x, 2, 5): (TORCH, 4) for x in (-1, 1)}
    return flagged(recipe("house", floor=floor, wall=wall, roof=roof, rib=rib, post=post, glass=glass, inside=inside), [(x, 3, -w - 1) for x in (-4, 4)], 2)


def spawn_pad():
    """Three by three in the floor: a beacon to wake on, and wool in the team's colour round it."""
    return recipe("object", beacon={(0, 0, 0): (138, 0)}, wool={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z})


def wellhead():
    """The monument: a cube of emerald, three each way without its eight corners, on a foot of brick under a cap the main leaves from."""
    sides = ((1, 0, 0), (-1, 0, 1), (0, 1, 2), (0, -1, 3))
    foot = {(0, 0, 0): (98, 0)} | {(x, 0, z): (109, turn) for x, z, turn in ((1, 0, 1), (-1, 0, 0), (0, 1, 3), (0, -1, 2))}
    body = {(x, y, z): (133, 0) for x in (-1, 0, 1) for y in (1, 2, 3) for z in (-1, 0, 1) if abs(x) + abs(y - 2) + abs(z) < 3}
    cap = {(0, 4, 0): (155, 0)} | {(x, 4, z): (44, 7) for x, z, _ in sides}
    return recipe("object", foot=foot, body=body, cap=cap)


def valve():
    """What hangs over a monument: a great hand wheel in the team's colour."""
    rim, spoke = {}, {}
    for x in range(-4, 5):
        for y in range(-4, 5):
            far = math.hypot(x, y)
            if 3 <= far <= 4.3:
                rim[x, y, 0] = CLOTH
            elif far < 3 and (x == 0 or y == 0):
                spoke[x, y, 0] = (155, 0)
    rim[0, 0, 0] = CLOTH
    return recipe("object", spoke=spoke, rim=rim)


def turbine_house():
    """The turbine house, 11 by 15: a low white hall, two copper turbines on a line inside, a gate at each end."""
    w, d, wall, post, glass, roof, inside = 5, 7, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(4):
                    wall[x, y, z] = ORANGE if y == 0 else WHITE
    for x, y in barrel(roof, w, d, 4, ORANGE, STEEL):
        for z in (-d, d):
            wall[x, y, z] = WHITE if y < 6 else GLASS
    for x in (-w, w):
        for z in (-7, -3, 1, 4, 7):
            post |= {(x, y, z): STEEL for y in range(5)}
        glass |= {(x, y, z): GLASS for y in (1, 2) for z in (-5, -1, 6)}
    for z in (-d, d):
        for x in range(-1, 2):
            for y in range(3):
                wall.pop((x, y, z))
        post |= {(x, y, z): STEEL for x in (-2, 2) for y in range(4)} | {(x, 3, z): STEEL for x in (-1, 0, 1)}
    for side in (-1, 1):
        for z in range(-3, 4):
            inside |= {(side * 3, y, z): COPPER if abs(z) < 2 else GREY for y in (0, 1)}
        inside[side * 3, 2, 0] = HOPPER
        inside[side * 3, 2, 2] = inside[side * 3, 2, -2] = (TORCH, 5)
    return recipe("object", wall=wall, roof=roof, post=post, glass=glass, inside=inside)


def dome():
    """A round lookout with a slit for its glass eye."""
    shell, eye, inside = {}, {}, {}
    for y in range(8):
        r = 4 if y < 4 else [3.8, 3.2, 2.2, 1][y - 4]
        ring(shell, 0, y, 0, r, ORANGE if y in (0, 3) else WHITE, 1.1 if y < 5 else 1.5)
    for y in range(4, 8):
        for z in range(-5, 1):
            if (0, y, z) in shell:
                eye[0, y, z] = GLASS
    for y in range(2):
        for z in (3, 4, 5):
            shell.pop((0, y, z), None)
    inside |= {(0, 0, 0): STEEL, (0, 1, 0): STEEL, (0, 2, 0): HOPPER, (0, 2, -1): (155, 2), (2, 0, 1): (47, 0), (-2, 0, 1): (47, 0), (2, 1, 1): (TORCH, 5)}
    return recipe("object", shell=shell, eye=eye, inside=inside)


def cooling():
    """A cooling tower, waisted, with steam standing in its mouth."""
    shell, steam = {}, {}
    for y in range(16):
        r = 5.2 - 1.9 * math.sin(math.pi * min(y, 13) / 17)
        ring(shell, 0, y, 0, r, ORANGE if y in (12, 13) else WHITE if y > 1 else STEEL, 1.35)
    for y, r in ((15, 2.6), (16, 2.8), (17, 2.3), (18, 1.4)):
        ring(steam, 0, y, 0, r, STEAM, 9)
    return recipe("object", shell=shell, steam=steam)



# ---------------------------------------------------------------- round things out of stairs and slabs

QUARTZ, ACACIA, BRICKS, ROCK = ((155, 0), 156, (44, 7)), ((5, 4), 163, (126, 4)), ((98, 0), 109, (44, 5)), ((4, 0), 67, (44, 3))   # full block, stairs, slab
OCTANTS = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]


def fits(family):
    """Every form a family of blocks has, with the eighths of the cell it fills."""
    full, stair, (slab, data) = family
    up = {0: lambda a, c: a, 1: lambda a, c: not a, 2: lambda a, c: c, 3: lambda a, c: not c}
    forms = [(frozenset(OCTANTS), full), (frozenset(o for o in OCTANTS if not o[1]), (slab, data)), (frozenset(o for o in OCTANTS if o[1]), (slab, data + 8))]
    for turn, high in up.items():
        forms += [(frozenset(o for o in OCTANTS if not o[1] or high(o[0], o[2])), (stair, turn)), (frozenset(o for o in OCTANTS if o[1] or high(o[0], o[2])), (stair, turn + 4))]
    return forms


def smooth(into, solid, low, high, family):
    """A solid as the nearest full blocks, stairs and slabs. `solid` answers for a point; block 0 runs from 0 to 1."""
    forms = fits(family)
    for x in range(low[0], high[0] + 1):
        for y in range(low[1], high[1] + 1):
            for z in range(low[2], high[2] + 1):
                held = frozenset(o for o in OCTANTS if solid(x + .25 + o[0] / 2, y + .25 + o[1] / 2, z + .25 + o[2] / 2))
                if len(held) > 2:
                    into[x, y, z] = min(forms, key=lambda form: (len(form[0] ^ held), -len(form[0])))[1]


def tube(into, points, family=QUARTZ, r=1.0, flange=None, every=6):
    """A round pipe two blocks thick along corners given at block edges; a flange is a square collar at even steps."""
    def solid(x, y, z):
        for (ax, ay, az), (bx, by, bz) in zip(points, points[1:]):
            if min(ax, bx) - r <= x <= max(ax, bx) + r and min(ay, by) - r <= y <= max(ay, by) + r and min(az, bz) - r <= z <= max(az, bz) + r:
                off = [abs(v - c) for v, c, along in ((x, ax, ax != bx), (y, ay, ay != by), (z, az, az != bz)) if not along]
                past = max([0.] + [max(min(a, b) - v, v - max(a, b)) for v, a, b in ((x, ax, bx), (y, ay, by), (z, az, bz)) if a != b])
                if math.hypot(*off) <= r + .02 and (past <= 0 or math.hypot(past, *off) <= r + .02 or past <= r * .5):
                    return True
        return False
    low = [math.floor(min(p[i] for p in points) - r) for i in range(3)]
    high = [math.ceil(max(p[i] for p in points) + r) for i in range(3)]
    smooth(into, solid, low, high, family)
    if flange:
        for (ax, ay, az), (bx, by, bz) in zip(points, points[1:]):
            axis = 0 if ax != bx else 1 if ay != by else 2
            a, b = sorted(((ax, ay, az)[axis], (bx, by, bz)[axis]))
            for at in range(int(a) + 2, int(b) - 2, every):
                for i in (-1, 0):
                    for j in (-1, 0):
                        spot = [ax + i, ay + i, az + i]
                        spot = [int(ax) + i, int(ay) + j, at] if axis == 2 else [at, int(ay) + i, int(az) + j] if axis == 0 else [int(ax) + i, at, int(az) + j]
                        into[tuple(spot)] = flange


def trestle(into, x, z, foot, top, along):
    """Two posts and a beam under a pipe that runs along x or z; `top` is the course under the pipe."""
    for side in (-2, 1):
        a, b = (x, z + side) if along == "x" else (x + side, z)
        for y in range(foot, top):
            into[a, y, b] = (139, 0)
    for n in range(-2, 2):
        into[(x, top, z + n) if along == "x" else (x + n, top, z)] = STEEL


def sunk(blocks):
    """Blocks told by their course in the map, for a piece that stands at course 1."""
    return {(x, y - 1, z): block for (x, y, z), block in blocks.items()}


def main_west(foot):
    """The steam main from the lake: up beside the platform, over the ledge, out through the gap and along the plant to the first drum. Its places
    are those of the map; `foot` gives the course a post stands on."""
    pipe_, bent = {}, {}
    tube(pipe_, [(-9, 8, 64), (-9, 32, 64), (-9, 32, 95), (25, 32, 95)], QUARTZ, flange=ORANGE, every=8)
    for z in (76, 85):
        trestle(bent, -9, z, foot(-9, z) + 1, 30, "z")
    for x in (-5, 11):
        trestle(bent, x, 95, foot(x, 95) + 1, 30, "x")
    trestle(bent, 20, 95, 26, 30, "x")
    return recipe("bridge", bent=sunk(bent), pipe=sunk(pipe_))


def main_east(foot):
    """The steam main from the bore: down the middle of the rig, south at the height of its first frame and over to the second drum."""
    pipe_, bent = {}, {}
    tube(pipe_, [(32, 38, 67), (32, 32, 67), (32, 32, 82), (36, 32, 82), (36, 32, 92)], QUARTZ, flange=ORANGE, every=8)
    trestle(bent, 32, 78, foot(32, 78) + 1, 30, "z")
    trestle(bent, 36, 87, foot(36, 87) + 1, 30, "z")
    return recipe("bridge", bent=sunk(bent), pipe=sunk(pipe_))


def links():
    """The pipes of the plate itself: from each drum into the hall, and from the hall to each cooling tower. y 0 is the plate's air."""
    pipe_ = {}
    for x in (28, 36):
        tube(pipe_, [(x, 6, 91.5), (x, 6, 92.5)], QUARTZ)
    for z in (98, 109):
        tube(pipe_, [(40.5, 5, z), (42.5, 5, z)], QUARTZ)
    return recipe("bridge", pipe=pipe_)


def flight(first, last, edge, low, high):
    """A stair of brick down from a terrace's edge toward -z: steps between two cheeks, a landing half way, a lamp at either foot."""
    step, body, cheek, light = {}, {}, {}, {}
    course, z = high, edge - 1
    rows = []
    while course > low:
        rows.append((z, course, True))
        if high - course == 1:
            rows += [(z - n, course - 1, False) for n in (1, 2, 3)]
            z -= 3
        course, z = course - 1, z - 1
    for z, course, climbs in rows:
        for x in range(first - 1, last + 2):
            side = x in (first - 1, last + 1)
            body |= {(x, y, z): (98, 0) for y in range(low + 1, course + (1 if side or not climbs else 0))}
            if side:
                cheek[x, course + 1, z] = (109, 2) if climbs else (44, 5)
            elif climbs:
                step[x, course, z] = (109, 2)
    end = rows[-1][0] - 1
    for x in (first - 1, last + 1):
        body |= {(x, y, end): (98, 0) for y in (low + 1, low + 2)}
        light |= {(x, low + 3, end): (139, 0), (x, low + 4, end): (TORCH, 5)}
    return recipe("bridge", body=sunk(body), step=sunk(step), cheek=sunk(cheek), light=sunk(light))


def bastion(cells, flights, high, foot):
    """What gives a terrace its face: a coping that stands out, buttresses under it, and a rail of bars between posts along the edge."""
    coping, prop, rail = {}, {}, {}
    open_ = {(x, edge) for first, last, edge in flights for x in range(first - 1, last + 2)}
    for x, z in cells:
        for dx, dz, turn in ((1, 0, 1), (-1, 0, 0), (0, 1, 3), (0, -1, 2)):
            at = (x + dx, z + dz)
            if at in cells or dz == -1 and (x, z) in open_:
                continue
            along = x if dz else z
            coping[at[0], high, at[1]] = (44, 13)
            rail[x, high + 1, z] = (139, 0) if along % 7 == 0 else BARS
            if along % 7 in (0, 1):
                low = foot(*at)
                prop |= {(at[0], y, at[1]): (98, 0) for y in range(low, high - 1)}
                prop[at[0], high - 1, at[1]] = (109, turn)
    for x, z in open_:
        rail.pop((x, high + 1, z), None)
    return recipe("bridge", prop=sunk(prop), coping=sunk(coping), rail=sunk(rail))


def separator():
    """A drum that parts steam from water: 4 wide, 8 high on a skirt, a round head, a ladder. Its middle is the edge of block 0."""
    drum, skirt, fit = {}, {}, {}
    def body(x, y, z):
        flat = math.hypot(x, z)
        return flat <= 2.05 and y <= 7 or math.hypot(flat, (y - 7) * 1.1) <= 2.05 and y >= 7
    smooth(drum, body, (-3, 1, -3), (2, 9, 2), QUARTZ)
    for x in range(-2, 2):
        for z in range(-2, 2):
            skirt[x, 0, z] = (98, 0)
            if (x, 6, z) in drum and (x, 2, z) in drum:
                drum[x, 2, z] = drum[x, 6, z] = ORANGE
    return recipe("object", drum=drum, skirt=skirt, fit=fit)


def turbine_hall():
    """The turbine hall, 16 by 18 with its middle on an edge: brick foot, white panels between posts that stand proud, a round roof with ribs, a gate
    to the south and a door to the west. Two mains enter the north gable at x -4 and 4 and drop into a turbine each."""
    wall, post, glass, roof, rib, inside, machine = {}, {}, {}, {}, {}, {}, {}
    low, high, a, b, eaves = -8, 7, -9, 8, 7
    under = vault(roof, rib, a, b, 0, 8, eaves, (-9, -4, -3, 2, 3, 8))
    for z in range(a, b + 1):
        for x in range(low, high + 1):
            if x in (low, high) or z in (a, b):
                wall |= {(x, y, z): (98, 0) if y == 0 else WHITE for y in range(eaves)}
                if z in (a, b):
                    wall |= {(x, y, z): WHITE for y in range(eaves, 14) if under(x + .5, y + .5, 7.4)}
    for side, out, turn in ((low, low - 1, 4), (high, high + 1, 5)):
        for z in (-9, -4, -3, 2, 3, 8):
            post |= {(out, y, z): STEEL for y in range(eaves - 1)} | {(out, eaves - 1, z): (109, turn)}
        for z in (-8, -7, -6, -5, -2, -1, 0, 1, 4, 5, 6, 7):
            glass |= {(side, y, z): (95, 9) for y in (3, 4, 5)}
            post[out, 2, z] = (44, 15)
    for z, out in ((a, a - 1), (b, b + 1)):
        glass |= {(x, y, z): (95, 9) for y in (9, 10) for x in range(-3, 3)}
        post |= {(x, y, z): STEEL for x in (low, high) for y in range(eaves)}
    for x in range(-2, 2):                                                                  # the gate, wide enough for a carrier's load
        for y in range(4):
            wall.pop((x, y, b))
        post[x, 4, b], post[x, 5, b + 1] = STEEL, (109, 7)
    post |= {(x, y, b): ORANGE for x in (-3, 2) for y in range(5)}
    for z in (-1, 0):                                                                       # the door toward the transformers
        for y in range(3):
            wall.pop((low, y, z))
            glass.pop((low, y, z), None)
        glass.pop((low, 3, z), None)
        post.pop((low - 1, 2, z), None)
        wall[low, 3, z] = STEEL
    for middle in (-4, 4):
        tube(machine, [(middle, 6, -9), (middle, 6, -6), (middle, 3, -6)], QUARTZ)
        for z in (z for z in range(-7, 6) if z):                                            # a casing on a plinth, rounded at its shoulders
            machine |= {(x, 0, z): (98, 0) for x in range(middle - 2, middle + 2)} | {(x, 1, z): WHITE for x in range(middle - 2, middle + 2)}
            machine |= {(middle - 2, 2, z): (156, 0), (middle + 1, 2, z): (156, 1), (middle - 1, 2, z): WHITE, (middle, 2, z): WHITE}
            if z < 0:
                machine |= {(middle - 1, 3, z): (156, 0), (middle, 3, z): (156, 1)}
        machine |= {(x, y, 0): COPPER for x in (middle - 1, middle) for y in (1, 2)}
        machine |= {(x, 1, z): ORANGE for x in range(middle - 2, middle + 2) for z in (-6, -2, 4)} | {(x, 2, 4): ORANGE for x in (middle - 1, middle)}
    inside |= {(x, y, -8): (43, 0) if y == 0 else (156, 2) for x in (-1, 0) for y in (0, 1)}   # a desk of dials between them
    inside |= {(x, 3, z): (TORCH, 1 if x < 0 else 2) for x in (low + 1, high - 1) for z in ()} | {(x, 2, -8): (TORCH, 3) for x in (-2, 1)} | {(x, 2, b - 1): (TORCH, 4) for x in (-4, 3)}
    return recipe("object", wall=wall, roof=roof, rib=rib, post=post, glass=glass, machine=machine, inside=inside)


def tower():
    """A cooling tower with its middle on an edge: waisted, on open legs, steam drifting out of its mouth."""
    shell, legs, steam = {}, {}, {}
    def layer(y, r, thick, into, block, dx=0):
        for x in range(-8, 8):
            for z in range(-8, 8):
                if r - thick < math.hypot(x + .5 - dx, z + .5) <= r:
                    into[x, y, z] = block
    reach = lambda y: 3.9 + 1.5 * ((y - 11) / 11) ** 2
    for y in range(17):
        layer(y, reach(y), 1.3, shell if y > 2 else legs, ORANGE if y in (13, 14) else STEEL if y < 4 else WHITE)
    legs = {at: block for at, block in legs.items() if at[1] == 0 or (at[0] + at[2]) % 3 == 0}
    for y, r, dx in ((14, 2.7, 0), (15, 2.7, 0), (16, 2.7, 0), (17, 3.2, 0), (18, 3.6, 1), (19, 3, 1), (20, 2.2, 2)):
        layer(y, r, 9, steam, STEAM, dx)
    return recipe("object", shell=shell, legs=legs, steam=steam)


def transformer():
    """A transformer, 4 by 3: a tank with cooling fins, three insulators and a conservator."""
    tank = {(x, y, z): (43, 0) for x in range(4) for y in (1, 2) for z in (0, 1, 2)} | {(x, 0, z): (98, 0) for x in range(4) for z in (0, 1, 2)}
    fins = {(x, y, z): BARS for x in range(4) for y in (1, 2) for z in (-1, 3)} | {(x, 0, z): (44, 0) for x in range(4) for z in (-1, 3)}
    top = {(x, 3, 1): (139, 0) for x in (0, 1, 2)} | {(x, 4, 1): (155, 2) for x in (0, 1, 2)} | {(3, 3, z): ORANGE for z in (0, 1, 2)}
    return recipe("object", tank=tank, fins=fins, top=top)


def gantry():
    """The bar over the transformers, 13 long along z, and the lines from the turbine hall to it, the south one on to the control hall."""
    post, line = {}, {}
    for z in (-6, 0, 6):
        post |= {(0, y, z): STEEL if y else (98, 0) for y in range(7)}
    post |= {(0, 7, z): ORANGE if z in (-6, 0, 6) else (43, 0) for z in range(-6, 7)}
    for z, far in ((-4, 0), (3, -3)):
        line |= {(x, 5, z): BARS for x in range(far, 8)} | {(0, y, z): (155, 2) for y in (5, 6)}
    return recipe("object", post=post, line=line)


def crane():
    """A yard crane over what is stored: two legs on each side, a beam with a trolley and its hook."""
    leg, beam, hook = {}, {}, {}
    for x in (-4, 4):
        for z in (-1, 1):
            leg |= {(x, y, z): ORANGE if y % 3 else STEEL for y in range(7)}
        leg |= {(x, y, 0): STEEL for y in (3, 6)}
        leg |= {(x, 0, z): (44, 0) for z in (-2, 2)}
    beam |= {(x, 7, z): ORANGE if x % 3 else STEEL for x in range(-5, 6) for z in (-1, 1)} | {(x, 7, 0): STEEL for x in (-5, -4, 4, 5)}
    hook |= {(x, 8, z): (43, 0) for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(0, 7, 0): (43, 0), (0, 6, 0): FENCE, (0, 5, 0): FENCE, (0, 4, 0): (145, 0)}
    return recipe("object", leg=leg, beam=beam, hook=hook)


def dish():
    """A great bowl that listens to the sky, 11 across, on a drum with a cabin door; a tripod holds its horn."""
    bowl, foot, horn = {}, {}, {}
    def shell(x, y, z):
        far = math.hypot(x - .5, z - .5)
        rise = 5 + far * far / 9.5
        return far <= 5.6 and rise <= y <= rise + 1.05
    smooth(bowl, shell, (-6, 4, -6), (6, 9, 6), QUARTZ)
    ring(foot, 0, 0, 0, 2.3, (98, 0), 9)
    for y in (1, 2, 3):
        ring(foot, 0, y, 0, 2.1, WHITE if y != 2 else ORANGE, 9)
    foot |= {(0, 4, 0): STEEL} | {(x, 4, z): (109, side) for x, z, side in ((-1, 0, 4), (1, 0, 5), (0, -1, 6), (0, 1, 7))}
    horn |= {(0, y, 0): (139, 0) for y in (6, 7, 8)} | {(0, 9, 0): ORANGE, (0, 10, 0): FENCE}
    return recipe("object", bowl=bowl, foot=foot, horn=horn)


def observatory():
    """A round house of white panels under a dome of 9 with an open slit, a telescope in it, the door to the south-east side."""
    shell, eye, inside = {}, {}, {}
    for y in range(4):
        ring(shell, 0, y, 0, 4.2, (98, 0) if y == 0 else ORANGE if y == 3 else WHITE, 1.1)
    smooth(shell, lambda x, y, z: y >= 4 and 3.6 < math.dist((x, y, z), (.5, 4, .5)) <= 4.75, (-5, 4, -5), (5, 9, 5), QUARTZ)
    for at in [at for at in shell if at[0] == 0 and at[1] > 4 and at[2] < 1]:
        shell.pop(at)
        eye[at] = GLASS
    for y in range(3):
        for z in (-1, 0, 1):
            shell.pop((4, y, z), None)
    inside |= {(0, 0, 0): STEEL, (0, 1, 0): STEEL, (0, 2, 0): (43, 0), (0, 3, -1): (43, 0), (0, 4, -2): (155, 0)}
    return recipe("object", shell=shell, eye=eye, inside=inside)


def pipeline(long=9, turn=False):
    """A steam main on saddles, with a valve in the middle; one kind drops to the ground at its end."""
    main, foot = {}, {}
    for x in range(long):
        for y in (2, 3):
            for z in (0, 1):
                main[x, y, z] = STEEL if x % 5 == 2 else COPPER
    for x in range(2, long, 5):
        foot |= {(x, y, z): GREY for y in (0, 1) for z in (0, 1)}
    if turn:
        main |= {(long - 1, y, z): COPPER for y in range(4) for z in (0, 1)}
    foot |= {(long // 2, 4, 0): FENCE, (long // 2, 5, 0): RED}
    return recipe("object", main=main, foot=foot)


def vent(tall=4, wide=2.6):
    """A steam vent: a small cone crusted yellow, a white plume over it."""
    cone, plume = {}, {}
    for y in range(tall):
        ring(cone, 0, y, 0, wide * (1 - y / (tall + 1.6)), YELLOW if y > tall - 3 else DARK if y % 2 else (159, 9), 1.4 if y else 9)
    for n in range(tall - 1, tall + 7):
        x, z = round(1.1 * math.sin(n * .55)), round(.9 * math.sin(n * .4))
        for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1))[:1 if n < tall + 1 else 5]:
            plume[x + a, n, z + b] = STEAM
    return recipe("object", cone=cone, plume=plume)


def columns(seed=0, size=5):
    """Columns of basalt, two blocks thick, tall in the middle and broken at the edge."""
    dark, tops = {}, {}
    for a in range(-size // 2, size // 2 + 1):
        for b in range(-size // 2, size // 2 + 1):
            far = math.hypot(a, b) / (size / 2 + .3)
            if far > 1:
                continue
            tall = max(1, round((size * 1.9) * (1 - far * .75) + ((a * 5 + b * 3 + seed) % 4) - 1))
            for x in (2 * a, 2 * a + 1):
                for z in (2 * b + a % 2, 2 * b + 1 + a % 2):
                    for y in range(tall):
                        dark[x, y, z] = OBSIDIAN if (a + b * 2 + seed) % 5 == 0 else BLACK if (a + b) % 2 else DARK
                    tops[x, tall - 1, z] = (159, 9) if (a + b) % 3 else (1, 5)
    return recipe("object", dark=dark, tops=tops)


def snag(tall=7, seed=0):
    """A tree the ash has killed: a bare black trunk, two or three broken boughs."""
    wood = {(0, y, 0): BARK for y in range(tall)}
    for n, (dx, dz) in enumerate(((1, 0), (0, -1), (-1, 0), (0, 1))[seed % 2:seed % 2 + 3]):
        y = tall - 2 - n
        for step in range(1, 3 + (n + seed) % 2):
            wood[dx * step, y, dz * step] = BARK
        wood[dx * step, y + 1, dz * step] = BARK
    for dx, dz in ((1, 0), (0, 1), (-1, 0)):
        wood[dx, 0, dz] = BARK
    return recipe("object", wood=wood)


def burnt(tall, seed=0):
    """A tree the fire has left standing: a charred trunk that thins to a pole, and thin boughs of fence that climb as they go out and fork."""
    wood, twig = {}, {}
    sides = ((1, 0), (0, 1), (-1, 0), (0, -1))
    thick = tall * 3 // 5
    for y in range(tall):
        (wood if y < thick else twig)[0, y, 0] = BARK if y < thick else FENCE
    for n, (dx, dz) in enumerate(sides):
        if (n + seed) % 4 != 3:
            wood[dx, 0, dz] = BARK
    if tall > 9:
        wood |= {(sides[seed % 4][0], y, sides[seed % 4][1]): BARK for y in range(tall // 4)}
    for n in range(5 if tall > 9 else 4 if tall > 7 else 3):
        dx, dz = sides[(n * 3 + seed) % 4]
        x, z, y, long = 0, 0, tall * 2 // 5 + n * max(1, tall // 8), max(2, 2 + (tall > 7) + (n + seed) % 2 - n // 3)
        for step in range(long):
            x, z = x + dx, z + dz
            (wood if step == 0 and y < thick else twig)[x, y, z] = BARK if step == 0 and y < thick else FENCE
            if step == long // 2:
                turn = 1 if (n + seed) % 2 else -1
                twig |= {(x + dz * turn, y, z + dx * turn): FENCE, (x + dz * turn, y + 1, z + dx * turn): FENCE}
            if step:
                y += 1
                twig[x, y, z] = FENCE
    return recipe("tree", wood=wood, twig={at: block for at, block in twig.items() if at not in wood})


def fallen(long=7):
    """A black trunk on the ground, its root plate up."""
    wood = {(x, 0, 0): BARK for x in range(long)} | {(long - 3, 0, 1): BARK, (long - 3, 0, 2): BARK, (long - 3, 1, 2): BARK}
    wood |= {(0, y, z): BARK for y, z in ((1, 0), (2, 0), (0, 1), (0, -1), (1, 1), (1, -1))}
    return recipe("object", wood=wood)


def crawler():
    """A carrier on tracks, five wide and eight long, with a cabin and a drum of cable."""
    track, body, glass, load = {}, {}, {}, {}
    for side in (-2, 2):
        for z in range(-4, 5):
            track |= {(side, 0, z): DARK} | ({(side, 1, z): DARK} if abs(z) < 4 else {})
        track[side, 0, -2] = track[side, 0, 2] = track[side, 0, 0] = STEEL
    for x in (-1, 0, 1):
        for z in range(-3, 4):
            body[x, 1, z] = GREY
    for x in range(-2, 3):
        for z in range(-3, 4):
            body[x, 2, z] = ORANGE
    for x in range(-2, 3):
        for z in (-3, -2, -1):
            if abs(x) == 2 or z != -2:
                (glass if z == -3 or z == -2 else body)[x, 3, z] = GLASS if z != -1 else ORANGE
            body[x, 4, z] = WHITE
    for x in (-2, 2):
        body[x, 3, -3] = body[x, 3, -1] = ORANGE
    for x in (-1, 0, 1):
        load |= {(x, y, z): COPPER for y in (3, 4) for z in (1, 2)}
    load |= {(x, y, z): STEEL for x in (-2, 2) for y in (3,) for z in (1, 2)}
    body[1, 5, -2] = (152, 0)
    return recipe("object", track=track, body=body, glass=glass, load=load)


def crates(kind=0):
    """Crates and drums, stacked low."""
    box = {(0, 0, 0): PLANK, (1, 0, 0): PLANK, (0, 0, 1): PLANK, (1, 0, 1): PLANK, (0, 1, 0): PLANK}
    drum = {(3, 0, 0): ORANGE, (3, 1, 0): ORANGE, (2, 0, 1): RED, (3, 0, 1): RED, (2, 0, 0): PLANK} if not kind else {(2, 0, 0): ORANGE, (2, 0, 1): ORANGE, (2, 1, 1): ORANGE}
    return recipe("object", box=box, drum=drum)


def cores():
    """A rack of drill cores under a sheet roof: rods of rock in every colour of the mountain."""
    rack, rods = {}, {}
    for x in (0, 6):
        for z in (0, 2):
            rack |= {(x, y, z): STEEL for y in range(4)}
    rack |= {(x, 4, z): ORANGE for x in range(-1, 8) for z in range(-1, 4)}
    for y, row in enumerate(((RED, DARK), (COPPER, YELLOW), ((159, 12), RED))):
        for x in range(1, 6):
            rods[x, y, 2], rods[x, y, 1] = row[0], row[1] if y < 2 else row[0]
    rods = {at: block for at, block in rods.items() if not (at[1] == 2 and at[2] == 1)}
    return recipe("object", rack=rack, rods=rods)


def mast():
    """A mast that listens to the mountain: a lattice of three, a dish, a cabinet at its foot."""
    pole = {(0, y, 0): WHITE if y % 4 > 1 else ORANGE for y in range(11)} | {(0, 11, 0): FENCE, (0, 12, 0): FENCE}
    for x, z in ((1, 0), (-1, 0), (0, 1)):
        pole |= {(x, y, z): STEEL for y in range(2)}
    dish = {(x, y, -1): WHITE for x in (-1, 0, 1) for y in (7, 8, 9)} | {(x, y, -2): WHITE for x, y in ((-2, 8), (2, 8), (0, 10), (0, 6))}
    dish |= {(-2, 8, -1): WHITE, (2, 8, -1): WHITE, (0, 10, -1): WHITE, (0, 6, -1): WHITE}
    return recipe("object", pole=pole, dish=dish, box={(2, 0, 0): GREY, (2, 1, 0): (151, 0)})


def lamp():
    """A post with a head of orange plank and a torch on each of its four sides."""
    return recipe("object", post={(0, 0, 0): (98, 0), (0, 1, 0): (139, 0), (0, 2, 0): FENCE, (0, 3, 0): (5, 4), (0, 4, 0): (44, 7)},
                  light={(1, 3, 0): (TORCH, 1), (-1, 3, 0): (TORCH, 2), (0, 3, 1): (TORCH, 3), (0, 3, -1): (TORCH, 4)})


def hot_heart(r=2.5):
    """A clot of lava that has cooled outside: black crust, red cracks."""
    lump = {}
    for x in range(-3, 4):
        for z in range(-3, 4):
            for y in range(4):
                far = math.hypot(x, y * 1.2, z) + .35 * math.sin(x * 2 + z * 3 + y)
                if far <= r:
                    lump[x, y, z] = RED if (x * 2 + z + y * 3) % 7 == 0 else ORANGE if (x + z * 3 + y) % 11 == 0 else BLACK if (x + y + z) % 3 else DARK
    keep = {at for at in lump}
    return recipe("object", lump={at: block for at, block in lump.items() if any((at[0] + a, at[1] + b, at[2] + c) in keep for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)))})


def lookout():
    """The needle of basalt those who watch stand on, with a hut of instruments. y 0 is its floor."""
    rock, top, hut = {}, {}, {}
    for x in range(-9, 10):
        for z in range(-8, 9):
            far = math.hypot(x / 8.6, z / 7.6) + .07 * math.sin(4 * math.atan2(z, x))
            if far <= 1:
                top[x, 0, z] = (159, 9) if (x // 2 + z // 2) % 3 else DARK
                deep = round(22 * (1 - far) ** 1.1) + 1 + ((x // 2 * 3 + z // 2 * 5) % 4)
                for y in range(1, deep + 1):
                    rock[x, -y, z] = RED if y > deep - 2 else BLACK if (x // 2 + z // 2) % 2 else DARK
    for part in mast()["parts"]:
        for x, y, z, *block in part["blocks"]:
            hut[x + 5, y + 1, z + 3] = tuple(block)
    for part in cores()["parts"]:
        for x, y, z, *block in part["blocks"]:
            hut[z + 4, y + 1, x - 5] = tuple(block)
    return with_heads(recipe("object", rock=rock, top=top, hut=hut), 90, (-5, 2, -2), (-5, 2, 3))


def ember():
    """A clot on a cave's floor with a torch on it."""
    return recipe("object", rock={(0, 0, 0): DARK, (1, 0, 0): BLACK, (0, 0, 1): RED}, light={(0, 1, 0): (76, 5)})


ALL = {"separator": separator(), "turbine-hall": turbine_hall(), "tower": tower(), "transformer": transformer(), "gantry": gantry(), "crane": crane(), "dish": dish(), "spawn-pad": spawn_pad(), "wellhead": wellhead(), "valve": valve(), "observatory": observatory(), "ember": ember(), "vent-stub": vent(3, 1.6), "platform": platform(), "rig": rig(), "control-hall": control_hall(), "turbine-house": turbine_house(), "dome": dome(), "cooling": cooling(), "pipeline": pipeline(), "pipeline-end": pipeline(9, True),
       "vent": vent(), "vent-small": vent(3, 2), "columns": columns(), "columns-low": columns(2, 3), "columns-high": columns(1, 6), "snag": snag(), "snag-tall": snag(9, 1), "snag-low": snag(5, 2), "fallen": fallen(),
       "crawler": crawler(), "crates": crates(), "crates-b": crates(1), "cores": cores(), "mast": mast(), "lamp": lamp(), "clot": hot_heart(), "clot-small": hot_heart(1.8), "lookout": lookout()}
