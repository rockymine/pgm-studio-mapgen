"""What stands on the courts of Fifteen Stones, each a recipe of blocks: three buildings, a pavilion, stones, pines and the garden's small parts.

Every building is of dark posts, white panels and thin dark roofs. The frame of a recipe faces north, and block 0, 0, 0 is its low corner unless its
function says otherwise."""
import math

from spec_helpers import fill, recipe

CLAUDE = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec"
STUDIO = "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
POST, DARK, SPRUCE, WHITE = (162, 1), (5, 5), (5, 1), (155, 0)
BEAM_X, BEAM_Z = (162, 5), (162, 9)
PAPER, FENCE = (160, 0), (191, 0)                                          # white stained panes, dark oak fence
SLATE, GREY, STONE = (159, 9), (1, 6), (98, 0)
TILE, TILE_LOW, TILE_HIGH = (112, 0), (44, 6), (44, 14)                    # nether brick, whole and in slabs
WOOD_LOW, WOOD_HIGH = (126, 5), (126, 13)
LAMP, CLOTH = (89, 0), (35, 0)
BARK, NEEDLES = (17, 13), (18, 5)


def stair(block, back, over=False):
    """A stair whose tall side is toward `back`, upside down where `over`."""
    return (block, {"e": 0, "w": 1, "s": 2, "n": 3}[back] + (4 if over else 0))


def ringed(x0, z0, x1, z1):
    """The blocks of an outline with the side each lies on."""
    for x in range(x0, x1 + 1):
        yield (x, z0), "n"
        yield (x, z1), "s"
    for z in range(z0 + 1, z1):
        yield (x0, z), "w"
        yield (x1, z), "e"


BACK = {"n": "s", "s": "n", "w": "e", "e": "w"}


def hip(x0, z0, x1, z1, y, steep=False, most=99):
    """A tiled hip roof over the outline: one course to two blocks, or one to one where `steep`; a wooden eave below its first course."""
    out, k = {}, 0
    for (x, z), side in ringed(x0, z0, x1, z1):
        out[x, y - 1, z] = stair(164, BACK[side], over=True)
    while x0 <= x1 and z0 <= z1 and k < most:
        for (x, z), side in ringed(x0, z0, x1, z1):
            out[x, y + k, z] = stair(114, BACK[side]) if x1 - x0 > 1 and z1 - z0 > 1 else TILE_LOW
        x0, z0, x1, z1 = x0 + 1, z0 + 1, x1 - 1, z1 - 1
        if not steep and x0 <= x1 and z0 <= z1:
            for (x, z), side in ringed(x0, z0, x1, z1):
                out[x, y + k, z] = TILE
            x0, z0, x1, z1 = x0 + 1, z0 + 1, x1 - 1, z1 - 1
        k += 1
    return out


def screens(x0, z0, x1, z1, y, high, posts, doors=(), foot=DARK, band=None):
    """Walls of posts and paper: a foot, panes and a beam. `posts` holds the offsets of the posts along x and along z, `doors` the open columns."""
    out = {}
    for (x, z), side in ringed(x0, z0, x1, z1):
        along = x - x0 if side in "ns" else z - z0
        corner = x in (x0, x1) and z in (z0, z1)
        for d in range(high):
            if corner or along in posts[0 if side in "ns" else 1]:
                block = POST
            elif d == high - 1:
                block = band or DARK
            elif (x, z) in doors:
                continue
            else:
                block = foot if d == 0 else PAPER
            out[x, y + d, z] = block
    return out


# ── buildings ─────────────────────────────────────────────────────────────────────────────────────────────

def hall():
    """The house of the spawn, 16 by 10: a hall under two low roofs, with a band of paper between them."""
    doors = {(x, 0) for x in range(6, 10)}
    walls = screens(0, 0, 15, 9, 0, 5, ((0, 5, 10, 15), (0, 3, 6, 9)), doors)
    lower = {at: b for at, b in hip(-2, -2, 17, 11, 5, most=2).items()}
    upper = screens(2, 2, 13, 7, 7, 2, ((0, 4, 7, 11), (0, 5)), foot=PAPER)
    roof = hip(1, 1, 14, 8, 9)
    ridge = {(x, 11, z): TILE for x in range(5, 11) for z in (4, 5)} | {(x, 12, z): stair(114, "s" if z == 4 else "n") for x in range(4, 12) for z in (4, 5)}
    ceiling = {(x, 6, z): DARK for x in range(2, 14) for z in range(2, 8)}
    ceiling |= {(x, 6, z): LAMP for x in (4, 11) for z in (4, 5)}
    cloth = {(x, 3, -1): CLOTH for x in range(6, 10)}                      # a short curtain in the team's colour over the door
    inside = {}
    for x in (1, 14):                                                      # low tables with a cushion on each side
        inside |= {(x, 0, z): WOOD_HIGH for z in (4, 5)}
    inside |= {(x, 0, 8): stair(164, "s", over=True) for x in (3, 4, 11, 12)}
    alcove = {(x, y, 8): b for x in (7, 8) for y, b in ((0, DARK), (1, WHITE), (2, WHITE), (3, WHITE))}
    return recipe("house", wall=walls | upper, ceiling=ceiling, roof=lower | roof | ridge, inside=inside | alcove, cloth=cloth)


def pagoda(clay):
    """The house of the west wool, 10 by 10: three storeys, each smaller, under three roofs, and a mast. `clay` is the colour under the eaves."""
    band = (159, clay)
    doors = {(x, 0) for x in range(3, 7)}
    walls = screens(0, 0, 9, 9, 0, 5, ((0, 2, 7, 9), (0, 3, 6, 9)), doors, band=band)
    walls |= screens(2, 2, 7, 7, 7, 3, ((0, 5), (0, 5)), foot=PAPER, band=band)
    walls |= screens(3, 3, 6, 6, 12, 3, ((0, 3), (0, 3)), foot=PAPER, band=band)
    roof = hip(-1, -1, 10, 10, 5, steep=True, most=3) | hip(1, 1, 8, 8, 10, steep=True, most=2) | hip(2, 2, 7, 7, 15, steep=True)
    floors = fill(1, 8, 6, 6, 1, 8, DARK) | fill(3, 6, 11, 11, 3, 6, DARK) | {(x, 6, z): LAMP for x in (3, 6) for z in (3, 6)}
    mast = {(x, 17, z): TILE for x in (4, 5) for z in (4, 5)} | {(x, y, z): FENCE for x in (4, 5) for z in (4, 5) for y in (18, 19, 21, 22)}
    mast |= {(x, 20, z): WOOD_LOW for x in range(3, 7) for z in range(3, 7)} | {(x, 23, z): WOOD_LOW for x in (4, 5) for z in (4, 5)}
    return recipe("house", wall=walls, ceiling=floors, roof=roof, mast=mast)


def store(clay):
    """The house of the east wool, 10 by 10, its door to the west: thick white walls over a grid of slate panels, and a plain gable."""
    out, trim = {}, {}
    for (x, z), side in ringed(0, 0, 9, 9):
        u = x if side in "ns" else z
        for y in range(8):
            if side == "w" and 3 <= z <= 6 and y < 3:
                continue
            if y < 4:
                block = WHITE if u % 3 == 0 or y == 3 else SLATE
            elif y == 7:
                block = (159, clay)
            else:
                block = WHITE
            out[x, y, z] = block
    for z in range(3, 7):
        out[0, 3, z] = DARK
    for (x, z), side in ringed(0, 0, 9, 9):                                # one window of two by two to a side, set back
        u = x if side in "ns" else z
        if u in (4, 5):
            out[x, 6, z], out[x, 5, z] = stair(164, BACK[side], over=True), stair(164, BACK[side])
    roof = {}
    for k in range(6):                                                     # half a course to a block: a low half, then an upper half over a whole one
        y, low = 8 + k // 2, k % 2 == 0
        for x in range(-1, 11):
            for z in (-1 + k, 10 - k):
                roof[x, y, z] = TILE_LOW if low else TILE
        for x in (0, 9):
            for z in range(k, 10 - k):
                out[x, y, z] = WHITE
    for x in range(-1, 11):
        roof[x, 11, 4] = roof[x, 11, 5] = TILE_LOW
    for z in range(0, 10):
        trim[-1, 7, z] = trim[10, 7, z] = WOOD_HIGH
    inside = fill(1, 8, 7, 7, 1, 8, DARK) | {(x, 7, z): LAMP for x in (3, 6) for z in (3, 6)}
    return recipe("house", wall=out, trim=trim, ceiling=inside, roof=roof)


def pavilion():
    """An open hall of 16 by 16 on posts, its thin roof open over the middle. Block 0, 0, 0 is its low corner."""
    posts, roof = {}, {}
    for x in (1, 5, 10, 14):
        for z in (1, 5, 10, 14):
            if (x in (5, 10)) == (z in (5, 10)) and x in (5, 10):
                continue
            posts |= {(x, y, z): POST if y < 5 else DARK for y in range(6)}
            posts[x, 0, z] = GREY
    for x in range(16):
        for z in range(16):
            ring = min(x, 15 - x, z, 15 - z)
            if ring < 5:
                side = "w" if x == ring else "e" if 15 - x == ring else "n" if z == ring else "s"
                roof[x, 6, z] = stair(114, BACK[side]) if ring == 0 else stair(114, side) if ring == 4 else TILE
                if ring in (1, 4) or ((x if side in "ns" else z) % 3 == 0 and ring in (2, 3)):
                    roof[x, 5, z] = DARK if ring in (1, 4) else WOOD_HIGH
    lamps = {(x, 4, z): FENCE for x in (4, 11) for z in (4, 11)} | {(x, 3, z): LAMP for x in (4, 11) for z in (4, 11)}
    return recipe("object", post=posts, roof=roof, lamp=lamps)


def stilts(wide, deep, high):
    """The frame below the stage: posts in bays of six with beams between them at two heights."""
    out = {}
    lines_x = [x for n in range(wide // 6) for x in (6 * n, 6 * n + 5)]
    lines_z = [z for n in range(deep // 6) for z in (6 * n, 6 * n + 5)]
    for x in lines_x:
        for z in lines_z:
            if x in (0, wide - 1) or z in (0, deep - 1):
                out |= {(x, y, z): POST for y in range(high)}
    for z in (0, deep - 1):
        for x in range(wide):
            out.setdefault((x, high - 1, z), stair(164, "s" if z == 0 else "n", over=True))
    rungs = {(x, y, z): (65, data) for x, data in ((0, 5), (wide - 1, 4)) for z in (9, 10) for y in range(high + 3)}
    return recipe("object", post=out, rung=rungs)


# ── the garden ────────────────────────────────────────────────────────────────────────────────────────────

def block(*bodies):
    """A stone cut square: boxes of x, z, width, depth and height, each on the ground."""
    return recipe("object", stone={(x + a, y, z + b): SLATE for x, z, wide, deep, high in bodies for a in range(wide) for b in range(deep) for y in range(high)})


def pine(pads, trunk):
    """A pine cut into clouds: a bent trunk through `trunk`, and a flat pad of needles over each branch end. A pad is x, y, z and its radius."""
    wood, green = {}, {}

    def limb(a, b):
        steps = max(abs(b[n] - a[n]) for n in range(3)) or 1
        last = None
        for s in range(steps + 1):
            at = tuple(round(a[n] + (b[n] - a[n]) * s / steps) for n in range(3))
            if last:                                                       # steps join by faces
                for n in (1, 0, 2):
                    if at[n] != last[n]:
                        last = tuple(at[m] if m == n else last[m] for m in range(3))
                        wood[last] = BARK
            wood[at] = BARK
            last = at

    for a, b in zip(trunk, trunk[1:]):
        limb(a, b)
    for x, y, z, r in pads:
        near = min((p for p in wood if p[1] <= y - 1), key=lambda p: (p[0] - x) ** 2 + (p[2] - z) ** 2 + 2 * (p[1] - y + 1) ** 2)
        limb(near, (x, y - 1, z)) if near != (x, y - 1, z) else None
    for x, y, z, r in pads:
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                far = math.hypot(dx, dz)
                if far <= r + .3:
                    green[x + dx, y, z + dz] = NEEDLES
                if far <= r - .9:
                    green[x + dx, y + 1, z + dz] = NEEDLES
    green = {at: b for at, b in green.items() if at not in wood}
    return recipe("tree", trunk=wood, crown=green)


PINES = {
    "pine-a": pine([(4, 5, 1, 2.6), (-3, 7, -2, 2.4), (1, 9, 3, 2), (0, 11, 0, 2.6)], [(0, 0, 0), (1, 3, 0), (-1, 6, 0), (0, 10, 0)]),
    "pine-b": pine([(-4, 4, 0, 2.4), (3, 6, 2, 2.6), (1, 8, -2, 2.4)], [(0, 0, 0), (-1, 2, 0), (1, 5, 0), (1, 7, -1)]),
}


def clipped_pine():
    """A low pine on a trunk of two by two, its crown even about the middle of four blocks."""
    far = {(x, z): math.hypot(x - .5, z - .5) for x in range(-3, 5) for z in range(-3, 5)}
    trunk = {(x, y, z): BARK for x in (0, 1) for z in (0, 1) for y in range(5)}
    crown = {(x, 4, z): NEEDLES for (x, z), r in far.items() if r <= 3} | {(x, 5, z): NEEDLES for (x, z), r in far.items() if r <= 2}
    return recipe("tree", trunk=trunk, crown={at: b for at, b in crown.items() if at not in trunk})


def lantern():
    """A stone lantern, four high, about block 0, 0, 0: a foot, a post, and a lamp between two square slabs."""
    table = {(x, 2, z): (44, 13) for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(0, 2, 0): (43, 8)}
    cap = {(x, 4, z): (44, 5) for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(0, 4, 0): (98, 0), (0, 5, 0): (44, 5)}
    return recipe("object", stone={(0, 0, 0): (98, 0), (0, 1, 0): (139, 0)} | table | cap, light={(0, 3, 0): LAMP})


def folding_screen():
    """A paper screen of three leaves, folded, three high: cover on the stage. Its middle is block 0, 0, 0."""
    out = {}
    for x, z in zip(range(-4, 5), (0, 0, 1, 1, 0, 0, 1, 1, 0)):
        post = x in (-4, -1, 1, 4)
        for y in range(3):
            out[x, y, z] = POST if post else DARK if y == 0 else WHITE
    out |= {(-2, y, 0): POST for y in range(3)} | {(2, y, 0): POST for y in range(3)}
    return recipe("object", leaf=out)


def gate():
    """A timber gate across a lane of 12: two posts, a tie and a long lintel. Block 0, 0, 0 is its west end."""
    out = {}
    for x in (1, 10):
        out |= {(x, y, 0): POST for y in range(7)}
        out[x, 0, 0] = GREY
    out |= {(x, 5, 0): DARK for x in range(2, 10)}
    out |= {(x, 7, 0): DARK for x in range(-1, 13)} | {(x, 8, 0): TILE_LOW for x in range(-1, 13)}
    out[-1, 7, 0], out[12, 7, 0] = stair(164, "e", True), stair(164, "w", True)
    out |= {(x, 6, 0): FENCE for x in (4, 7)}
    return recipe("object", frame=out)


def bridge():
    """A straight bridge over the pond, two wide: eight rows from z 0 and a step at each end, its arch drawn in slabs."""
    low, high, out = (126, 1), (126, 9), {}
    for x in (0, 1):
        for z in range(-1, 9):
            reach = min(z + 1, 8 - z)                                       # rows in from the nearer end
            out[x, 1, z] = (low, SPRUCE, high, high, high)[reach]
            if reach > 2:
                out[x, 2, z] = low
    return recipe("object", board=out)


def wall_frame(deep):
    """The dress of a defence wall across a lane of 12: posts on both faces in the bays of the courts, a beam, a roof of slabs, and
    a pier down the face of the lane at each end. The bedrock is at z 1 and 2, and `deep` is how far the piers go down."""
    out = {}
    for z, back in ((0, "s"), (3, "n")):
        for x in range(12):
            if x % 6 in (0, 5):
                out |= {(x, 0, z): GREY, (x, 1, z): POST, (x, 2, z): POST}
            else:
                out[x, 2, z] = stair(164, back, over=True)
    for x in (-1, 12):
        out |= {(x, y, z): POST for z in (1, 2) for y in range(-deep, 3)}
    out |= {(x, 3, z): WOOD_LOW for x in range(-1, 13) for z in range(4)}
    return recipe("object", frame=out)


def flag():
    """A tall cloth in the team's colour on a dark pole."""
    pole = {(0, y, 0): FENCE for y in range(8)} | {(0, 8, 0): DARK, (1, 8, 0): WOOD_HIGH}
    return recipe("object", pole=pole, cloth={(1, y, 0): CLOTH for y in range(3, 8)})


# ── pads, markers and the observer ────────────────────────────────────────────────────────────────────────

def paper_lamp():
    """The marker over a goal: a paper lantern in its colour between two dark lids."""
    body = {(x, y, z): CLOTH for x in range(-2, 2) for z in range(-2, 2) for y in range(1, 5)}
    lids = {(x, y, z): DARK for x in (-1, 0) for z in (-1, 0) for y in (0, 5)}
    lids |= {(x, y, z): b for x in range(-2, 2) for z in range(-2, 2) for y, b in ((0, WOOD_HIGH), (5, WOOD_LOW)) if (x, y, z) not in lids}
    return recipe("object", wool=body, lid=lids)


HOLDERS = [(-2, -5), (3, -5)]                                              # the observer's sign holders: the corner between their blocks and signs


def tray():
    """The observer's stand: a small dry garden in a wooden tray, with its rake, about block 0, 0, 0."""
    floor, frame, stone, rake = {}, {}, {}, {}
    beds = [(-9, 1, 5, 5, (-8, 2, 2, 3, 2)), (4, 1, 4, 4, (5, 2, 2, 2, 1))]   # a bed of moss as x, z and size, and the square stone on it
    for x in range(-11, 11):
        for z in range(-8, 8):
            frame[x, -1, z] = SPRUCE
            if x in (-11, 10) or z in (-8, 7):
                frame |= {(x, y, z): DARK for y in (-1, 0, 1)}
                continue
            floor[x, 0, z] = (2, 0) if any(a <= x < a + w and b <= z < b + d for a, b, w, d, _ in beds) else (155, 3)
    for *_, (a, b, w, d, h) in beds:
        stone |= {(a + dx, y, b + dz): SLATE for y in range(1, h + 1) for dx in range(w) for dz in range(d)}
    rake |= {(x, 1, 5): BEAM_X for x in range(-1, 9)} | {(-2, 1, z): SPRUCE for z in range(3, 7)} | {(-3, 1, z): FENCE for z in (3, 4, 5, 6)}
    made = recipe("object", floor=floor, frame=frame, stone=stone, rake=rake, head={(x - 1, 2, z - 1): (144, 1) for x, z in HOLDERS})
    made["parts"][-1]["contents"] = [{"at": [x - 1, 2, z - 1], "head": STUDIO, "turn": 180} for x, z in HOLDERS]
    return made
