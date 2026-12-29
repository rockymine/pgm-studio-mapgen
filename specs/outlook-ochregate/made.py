"""What Ochregate builds block by block: three bridges, a windmill, a water wheel, a crane, a boat, a stall and a waterfall.

Each answers a recipe. x runs across the gorge, y 0 is the course a placement states."""
import math

STONE, WALL, PLANK, LOG, FENCE, SLATE, SLAB = (98, 0), (139, 0), (5, 5), (162, 1), (191, 0), (159, 9), (126, 5)
WHITE, CREAM, WOOL, AIRY = (159, 0), (24, 2), (35, 0), (171, 0)
TORCH, EMBER = 50, 76                                                                   # a torch and a redstone torch: 5 stands, 1 to 4 hang
CRATE = (25, 0)                                                                         # a note block reads as a crate
PLASTER = (155, 0)                                                                      # a second, whiter plaster
LYING_X, LYING_Z = (162, 5), (162, 9)


class Recipe(dict):
    """A recipe of blocks, and the kind of the piece built from it."""

    def __init__(self, piece, parts):
        super().__init__(kind="blocks", parts=parts)
        self.piece = piece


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
        kept = {}
        for (x, y, z), block in blocks.items():
            if (x, y, z) not in seen:
                kept[x, y, z] = block
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items())]})
    return Recipe(label, [part for part in reversed(rows) if part["blocks"]])


def stone_bridge(half=9, rise=3, wide=2):
    """An arch over the river whose first step lies on the quay."""
    deck, rail = {}, {}
    level = [1 + round((rise - 1) * math.cos(x / half * math.pi / 2)) for x in range(-half, half + 1)]
    for x, h in zip(range(-half, half + 1), level):
        near = min(level[max(0, x + half - 1)], level[min(2 * half, x + half + 1)])
        for z in range(-wide, wide + 1):
            for y in range(min(h - 1, near), h + 1):
                deck[x, y, z] = STONE
            if abs(x) in (half - 2, half - 3):                                          # the abutments stand in the bank
                for y in range(-4, h):
                    deck[x, y, z] = STONE
        if abs(x) < half:
            for z in (-wide - 1, wide + 1):
                for y in range(min(h, near), h + 1):
                    deck[x, y, z] = STONE
                rail[x, h + 1, z] = WALL
                if x == 0:
                    rail[x, h + 2, z] = (TORCH, 5)
    return recipe("bridge", deck=deck, rail=rail)


def covered_bridge(half=16, climb=5):
    """A timber street with a roof, whose floor climbs from the lower terrace to the higher one."""
    floor, frame, roof = {}, {}, {}
    level = [round(climb * (x + half) / (2 * half)) for x in range(-half, half + 1)]
    for x, h in zip(range(-half, half + 1), level):
        before = level[max(0, x + half - 1)]
        for z in range(-3, 4):
            for y in range(before - 1 if before < h else h, h + 1):
                floor[x, y, z] = PLANK
        for z in (-3, 3):
            for y in range(before, h + 1):
                frame[x, y, z] = LYING_X
            frame[x, h - 1, z] = LYING_X
            post = x % 4 == 0
            for y in range(1, 5):
                if post:
                    frame[x, h + y, z] = LOG
            if not post:
                frame[x, h + 1, z] = FENCE
            frame[x, h + 5, z] = LYING_X
            if h != before:
                frame[x, h + 4, z] = LYING_X
        drop = 1 if before < h else 0
        for z in range(-4, 5):
            over = h + 5 + (4 - abs(z))
            for y in range(over - 1 - drop, over + 1):
                if (x, y, z) not in frame:
                    roof[x, y, z] = SLATE
    for step in range(6):                                                               # struts out of both cliffs
        for z in (-2, 2):
            for x, foot in ((-half + 1 + step, -7), (half - 1 - step, climb - 7)):
                for y in (foot + step, foot + step + 1):
                    if y < level[x + half]:
                        frame[x, y, z] = LOG
    return recipe("bridge", roof=roof, floor=floor, frame=frame)


def rope_bridge(half=19, climb=3, sag=3):
    """A plank walk on ropes from moor to moor, hung between two gates."""
    walk, rope, gate = {}, {}, {}
    level = []
    for x in range(-half, half + 1):
        share = (x + half) / (2 * half)
        level.append(round(climb * share - 4 * sag * share * (1 - share)))
    for x, h in zip(range(-half, half + 1), level):
        near = level[max(0, x + half - 1)], level[min(2 * half, x + half + 1)]
        for z in (-1, 0, 1):
            walk[x, h, z] = PLANK if x % 3 else (5, 1)
            for y in range(min(*near, h), h):
                walk[x, y, z] = PLANK
        for z in (-2, 2):
            walk[x, h, z] = PLANK
            for y in range(h, max(*near, h) + 2):
                rope[x, max(y, h + 1), z] = FENCE
    for x in (-half, half):
        h = level[x + half]
        for z in (-3, 3):
            for y in range(-2, 7):
                gate[x, h + y, z] = LOG
        for z in range(-4, 5):
            gate[x, h + 7, z] = LYING_Z
        for z in (-2, 2):
            for y in range(1, 3):
                gate[x, h + y, z] = FENCE
            gate[x, h, z] = PLANK
        for z in (-3, 3):
            gate[x + (1 if x > 0 else -1), h + 4, z] = (TORCH, 1 if x > 0 else 2)
    return recipe("bridge", walk=walk, rope=rope, gate=gate)


def windmill(tall=17, reach=11):
    """A white tower that tapers, a dark cap and four sails that look south."""
    body, cap, sail = {}, {}, {}
    for y in range(tall):
        r = 5.4 - 2.2 * y / tall
        for x in range(-6, 7):
            for z in range(-6, 7):
                if r - 1.15 < math.hypot(x, z) <= r:
                    body[x, y, z] = STONE if y < 2 else LOG if y in (7, 13) else WHITE
    for y in range(1, 4):
        for x in (-1, 0, 1):
            for z in (4, 5, 6):
                body.pop((x, y - 1, z), None)
    for y in (9, 10):
        for x, z in ((4, 0), (-4, 0), (0, -4), (3, 0), (-3, 0), (0, -3), (5, 0), (-5, 0)):
            if (x, y, z) in body:
                body[x, y, z] = (95, 15)
    for up in range(5):
        r = 4.3 - .95 * up
        for x in range(-5, 6):
            for z in range(-5, 6):
                if math.hypot(x, z) <= r:
                    cap[x, tall + up, z] = SLATE
    hub = tall
    for z in range(3, 7):
        sail[0, hub, z] = LYING_Z
    for turn in range(4):
        dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
        ox, oy = -dy, dx
        for out in range(1, reach + 1):
            sail[dx * out, hub + dy * out, 6] = LOG
            if out > 2:
                for side in (1, 2):
                    sail[dx * out + ox * side, hub + dy * out + oy * side, 6] = WOOL if (out + side) % 4 else FENCE
    return recipe("object", body=body, cap=cap, sail=sail)


def water_wheel(radius=5):
    """An undershot wheel in the plane of the river, on a stone pier at each side."""
    wheel, stand = {}, {}
    for z in range(-radius, radius + 1):
        for y in range(-radius, radius + 1):
            away = math.hypot(z, y)
            if radius - .9 < away <= radius + .4:
                for x in (0, 1):
                    wheel[x, y + radius, z] = PLANK
            elif away < radius and (z == 0 or y == 0):
                for x in (0, 1):
                    wheel[x, y + radius, z] = LOG
    for x in (-2, -1, 2, 3):
        stand[x, radius, 0] = LYING_X
    for x in (-2, 3):
        for y in range(-2, radius):
            stand[x, y, 0] = STONE
    return recipe("object", wheel=wheel, stand=stand)


def crane():
    """A quay crane with its load over the water, which lies toward +x: one post, a jib of planks and a brace of stairs."""
    foot, mast, jib, load = {}, {}, {}, {}
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            foot[x, 0, z] = STONE
    for x, z, way in ((2, 0, 1), (-2, 0, 0), (0, 2, 3), (0, -2, 2)):
        for aside in (-1, 0, 1):
            foot[(x, 0, aside) if x else (aside, 0, z)] = (109, way)
    for y in range(1, 11):
        mast[0, y, 0] = LOG
    for z, way in ((-1, 2), (1, 3)):
        mast[0, 1, z] = (164, way)
        mast[0, 8, z] = (164, way + 4)
    mast[0, 11, 0] = (126, 5)
    for x in range(-3, 8):
        jib[x, 9, 0] = PLANK
    jib[8, 9, 0] = (164, 5)
    for x in range(1, 7):
        jib[x, 10, 0] = SLAB
    for x in (-3, -2):
        for z in (-1, 0, 1):
            jib[x, 8, z] = STONE
    for step in range(4):                                                              # stairs up, and stairs head down under them
        jib[1 + step, 5 + step, 0] = (164, 0)
        jib[1 + step, 4 + step, 0] = (164, 5)
    for y in range(5, 9):
        load[7, y, 0] = FENCE
    for x in (6, 7, 8):
        for z in (-1, 0, 1):
            load[x, 3, z] = (126, 13)
            load[x, 4, z] = CRATE if (x + z) % 2 else (17, 1)
    return recipe("object", foot=foot, mast=mast, jib=jib, load=load)


def boat():
    """A river boat seven long that lies along z, its y 0 in the water."""
    hull = {}
    for z in range(-3, 4):
        wide = 0 if abs(z) == 3 else 1
        for x in range(-wide, wide + 1):
            hull[x, 0, z] = PLANK
        side = wide + (abs(z) < 3)
        for x in (-side, side):
            hull[x, 0, z] = PLANK
            hull[x, 1, z] = PLANK
        if abs(z) == 3:
            hull[0, 1, z] = PLANK
            hull[-1, 0, z] = hull[1, 0, z] = PLANK
    hull[0, 1, 1] = SLAB
    return recipe("object", hull=hull)


def stall(colour):
    """A market stall five wide with a striped awning, open toward +z."""
    counter, awning = {}, {}
    for x in (-2, 2):
        for z in (-1, 1):
            for y in range(3):
                counter[x, y, z] = FENCE
    for x in (-1, 0, 1):
        counter[x, 0, 1] = PLANK
        counter[x, 0, -1] = (170, 0) if x else PLANK
    for x in range(-2, 3):
        for z in (-1, 0, 1):
            awning[x, 3, z] = (35, colour) if x % 2 else WOOL
    return recipe("object", counter=counter, awning=awning)


def waterfall(tall=15, wide=1):
    """Still water down the face of the head cliff."""
    return recipe("object", water={(x, y, 0): (9, 0) for x in range(-wide, wide + 1) for y in range(tall)})


# stairs that climb toward +x, -x, +z, -z; 4 more turns one head down
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3
TILE, TRIM, COBBLE, PANE = 109, 164, (4, 0), (102, 0)


def town_house(w=3, d=3, tall=2, gable=False, jetty=False, balcony=False, lower=WHITE, upper=WHITE, chimney=1):
    """A timber framed house 2w + 1 wide and 2d + 1 deep whose front looks toward +z.

    `jetty` pushes the upper storey one block over the street, `gable` turns a gable to it."""
    foot, wall, frame, glass, trim, roof, inside = {}, {}, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            edge = abs(x) == w or abs(z) == d
            foot[x, 0, z] = COBBLE if edge else (5, 1)
    door = -1 if w == 3 else -2
    front = d
    for storey in range(tall):
        base, skin = 4 * storey, upper if storey else lower
        front = d + 1 if storey and jetty else d
        for x in range(-w, w + 1):
            for z in range(-d, front + 1):
                if abs(x) == w or z in (-d, front):
                    post = (abs(x) == w and z in (-d, front)) or x == 0 and z in (-d, front)
                    for y in range(1, 4):
                        (frame if post else wall)[x, base + y, z] = LOG if post else skin
                    frame[x, base + 4, z] = LYING_Z if abs(x) == w and z not in (-d, front) else LYING_X
                elif storey + 1 < tall:
                    inside[x, base + 4, z] = (5, 1)
        # windows: two panes in a narrow bay, one between shutters in a wide one
        for z, out, leaf in ((front, front + 1, 5), (-d, -d - 1, 4)):
            for sign in (-1, 1):
                if not storey and z == d and sign < 0:
                    continue
                panes = (1, 2) if w == 3 else (2,)
                for x in panes:
                    for y in (2, 3) if storey else (2,):
                        wall.pop((sign * x, base + y, z), None)
                        glass[sign * x, base + y, z] = PANE
                    trim[sign * x, base + 1, out] = (TRIM, (NORTH if z > 0 else SOUTH) + 4)      # the sill
                if w > 3:
                    for x in (1, 3):
                        for y in (2, 3) if storey else (2,):
                            trim[sign * x, base + y, out] = (96, leaf)
                if storey and z > 0:
                    for x in panes:
                        trim[sign * x, base + 2, out] = (18, 4)                                    # a box of green on the sill
        middle = 0
        for x in (-w, w):
            for y in (2, 3) if storey else (2,):
                wall.pop((x, base + y, middle), None)
                glass[x, base + y, middle] = PANE
                for z in (-1, 1):
                    trim[x + (1 if x > 0 else -1), base + y, z] = (96, 7 if x > 0 else 6)
    # the door, its step and a small roof over it
    for y in (1, 2):
        wall.pop((door, y, d), None)
        frame[door, y, d] = (193, 3 if y == 1 else 8)
    trim[door, 0, d + 1] = (67, NORTH)
    if not jetty and not balcony:
        for x in (door - 1, door, door + 1):
            trim[x, 3, d + 1] = (TRIM, NORTH)
    if jetty:
        for x in (-w, 0, w):
            trim[x, 3, d + 1] = (TRIM, NORTH + 4)
    if balcony:
        for x in range(-w + 1, w):
            for z in (d + 1, d + 2):
                trim[x, 4, z] = PLANK
            trim[x, 5, d + 2] = FENCE
        for x in (-w + 1, w - 1):
            trim[x, 5, d + 1] = FENCE
            for y in range(4):
                trim[x, y, d + 2] = FENCE
        for y in (5, 6, 7):
            for x in (1, 2) if w == 3 else (1, 2, 3):
                trim.pop((x, y, d + 1), None)
        for y in (5, 6):
            glass.pop((1, y, d), None)
            wall.pop((1, y, d), None)
            frame[1, y, d] = (193, 3 if y == 5 else 8)
    # the roof: a skin of stairs, and at both ends a verge with stairs head down under it
    top = 4 * tall
    across, ends = ((-w, w), (-d, front)) if gable else ((-d, front), (-w, w))
    up, down = (EAST, WEST) if gable else (SOUTH, NORTH)
    for p in range(across[0] - 1, across[1] + 2):
        low, high = p - across[0] + 1, across[1] + 1 - p
        h, ridge = min(low, high), low == high
        climbs = up if low < high else down
        for q in range(ends[0] - 1, ends[1] + 2):
            place = (lambda y: (p, y, q)) if gable else (lambda y: (q, y, p))
            verge = q in (ends[0] - 1, ends[1] + 1)
            roof[place(top + h)] = ((5, 5) if verge else STONE) if ridge else (TRIM if verge else TILE, climbs)
            if verge and h and not ridge:
                roof[place(top + h - 1)] = (TRIM, (EAST + WEST if gable else SOUTH + NORTH) - climbs + 4)
            if ridge:
                roof[place(top + h + 1)] = SLAB if verge else (44, 5)
                if verge:
                    roof[place(top + h - 1)] = PLANK
            if q in ends:
                for y in range(top + 1, top + h):
                    wall[place(y)] = LOG if ridge and y > top + 2 else upper if tall > 1 else lower
                    if y == top + 2 and (ridge or low + 1 == high or high + 1 == low):
                        wall.pop(place(y))
                        glass[place(y)] = PANE
    if chimney:
        for y in range(top + 6):
            for z in (-2, -1) if y < top - 2 else (-2,):
                roof[chimney * (w + 1), y, z] = COBBLE
        roof[chimney * (w + 1), top - 2, -1] = (67, NORTH)
        roof[chimney * (w + 1), top + 6, -2] = WALL
        trim = {at: block for at, block in trim.items() if at[0] != chimney * (w + 1)}
    # a ladder up, a torch on a wall of each storey, a table and shelves
    for y in range(1, 4 * (tall - 1) + 1):
        inside[-w + 1, y, -d + 1] = (65, 3)
    for storey in range(tall):
        inside[w - 1, 4 * storey + 3, -d + 1] = (TORCH, 2)
        for x in range(-w + 1, w):
            inside.setdefault((x, 4 * storey + 4, 0), PLANK)
    inside[w - 1, 1, -d + 1], inside[w - 2, 1, -d + 1] = (47, 0), (58, 0)
    inside[w - 1, 2, -d + 1] = (47, 0)
    parts = {"foot": foot, "wall": wall, "inside": inside, "trim": trim, "glass": glass, "frame": frame, "roof": roof}
    return recipe("house", **parts)


def spawn_house():
    """The town house of a spawn: a hall 9 by 9 with an open gate three wide in its front, and the ground for a floor."""
    parts = {part["name"]: {tuple(row[:3]): tuple(row[3:]) for row in part["blocks"]} for part in town_house(w=4, d=4, gable=True, lower=WHITE, upper=PLASTER)["parts"]}
    gate = {(x, y, z) for x in range(-3, 4) for y in range(4) for z in (4, 5)}
    for blocks in parts.values():
        for place in list(blocks):
            if place in gate or place[1] == 0 or blocks is parts["inside"] and place[1] < 4:
                del blocks[place]
    for sign in (-1, 1):
        for y in (1, 2, 3):
            parts["wall"][sign * 3, y, 4] = WHITE
            parts["frame"][sign * 2, y, 4] = LOG
        parts["trim"][sign, 3, 4] = (TRIM, (WEST if sign < 0 else EAST) + 4)
    for x in range(-2, 3):
        parts["roof"][x, 3, 5] = (TRIM, NORTH)
    return recipe("house", **{name: {(x, y - 1, z): block for (x, y, z), block in blocks.items()} for name, blocks in parts.items()})


def camp():
    """A tent of cloth over poles, open toward +z, with a dead fire and a log before it."""
    tent, fire = {}, {}
    for z in range(-2, 2):
        for x, y in ((-2, 0), (2, 0), (-2, 1), (2, 1), (-1, 2), (1, 2), (-1, 1), (1, 1), (0, 3), (0, 2)):
            if (abs(x), y) in ((1, 1), (0, 2)) and z != -2:
                continue
            tent[x, y, z] = (35, 12) if z % 2 else (35, 0)
    tent[-1, 0, -2] = tent[0, 0, -2] = tent[1, 0, -2] = tent[0, 1, -2] = (35, 12)
    tent[-1, 0, -1] = (171, 14)
    for x, z in ((0, 4), (1, 4), (-1, 4), (0, 3), (0, 5)):
        fire[x, 0, z] = (173, 0) if (x, z) == (0, 4) else (44, 3)
    for x in (2, 3):
        fire[x, 0, 3] = (17, 5)
    return recipe("object", tent=tent, fire=fire)


def bones():
    """The skeleton of something large that lies along z, its skull at +z: a spine of blocks and slabs, ribs bent out of stairs."""
    block, low, high = (155, 0), (44, 7), (44, 15)
    away, under = {-1: (156, 0), 1: (156, 1)}, {-1: (156, 4), 1: (156, 5)}                # stairs that lean to the spine, upright and turned over
    spine, ribs, skull, limbs = {}, {}, {}, {}
    for z in range(-3, 4):
        spine[0, 4, z] = block if z % 2 else high
        if z % 2:
            spine[0, 5, z] = low
    for z, y, part in ((-4, 4, low), (-5, 3, high), (-6, 3, low), (4, 4, low), (5, 3, high), (6, 3, low)):
        spine[0, y, z] = part
    for z in (-7, -8, -9):
        spine[0, z + 9, z] = (156, 2)
    wide = ((1, 4, away), (2, 3, away), (3, 2, away), (3, 1, under), (2, 0, under))
    small = ((1, 4, away), (2, 3, away), (2, 2, under), (1, 1, under))
    for z, bend in ((-3, small), (-1, wide), (1, wide), (3, wide)):
        for side in (-1, 1):
            for x, y, turned in bend[:3] if (z, side) == (-1, 1) else bend:                # one rib is broken off
                ribs[side * x, y, z] = turned[side]
    ribs[4, 0, -1], ribs[5, 0, -1] = low, (156, 0)
    for side in (-1, 1):
        limbs |= {(side, 3, -5): away[side], (side * 2, 2, -5): away[side], (side * 2, 1, -5): under[side], (side * 2, 0, -5): (156, 2), (side * 2, 0, -4): low,
                  (side * 4, 0, 4): (156, 3), (side * 4, 0, 5): low, (side * 5, 0, 5): low}
        skull |= {(side, 2, 7): block, (side, 1, 7): (156, 6), (side, 3, 7): (156, 2), (side, 3, 8): low, (side, 2, 9): (156, 3), (side, 1, 8): high, (side, 1, 9): high,
                  (side, 1, 10): (156, 6), (side, 0, 8): low, (side, 0, 9): low, (side, 0, 10): low, (side * 2, 3, 7): under[-side], (side * 3, 4, 7): (156, 4 if side < 0 else 5)}
    skull |= {(0, 2, 7): block, (0, 3, 7): (156, 2), (0, 3, 8): low, (0, 2, 8): block, (0, 2, 9): (156, 3), (0, 1, 9): high, (0, 1, 10): high, (0, 0, 10): low}
    return recipe("object", spine=spine, ribs=ribs, limbs=limbs, skull=skull)


def willow(tall=6, wide=4, seed=1):
    """A swamp tree on roots, whose flat crown hangs down in strands. Spruce leaves keep their dark green in any biome."""
    leaf, bark = (18, 5), (17, 1)
    crown, trunk = {}, {}
    chance = lambda x, z: ((x * 73 + z * 151 + seed * 37) ** 2 // 7) % 100
    for x in range(-wide, wide + 1):
        for z in range(-wide, wide + 1):
            far = math.hypot(x, z)
            if far > wide + .3 or far > wide - .8 and chance(x, z) < 30:
                continue
            crown[x, tall, z] = leaf
            if far < wide - 1.6:
                crown[x, tall + 1, z] = leaf
            if far > wide - 1.3:
                for y in range(1, 1 + chance(z, x) % 4):
                    crown[x, tall - y, z] = leaf
    for y in range(-1, tall + 1):
        trunk[0, y, 0] = bark
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        trunk[x, tall - 1, z] = (17, 5 if x else 9)
        if (x, z) != (0, -1):
            trunk[x, -1, z] = trunk[x, 0, z] = (17, 13)
    return recipe("tree", trunk=trunk, crown=crown)


def boardwalk(length=15):
    """Old planks on posts over wet ground, some of them gone."""
    walk, posts = {}, {}
    for z in range(length):
        for x in (-1, 0, 1):
            if (x, z % 7) not in ((-1, 2), (1, 5), (1, 6)):
                walk[x, 0, z] = SLAB if (x + z) % 5 else (126, 1)
        if z % 4 == 1:
            for y in (-2, -1, 0, 1):
                posts[-1 if z % 8 == 1 else 1, y, z] = FENCE
    return recipe("bridge", walk=walk, posts=posts)


def ember():
    """A redstone torch on a cobblestone wall, for the dark."""
    return recipe("object", lamp={(0, 0, 0): WALL, (0, 1, 0): (EMBER, 5)})


def lookout():
    """A roof on four posts with a rail, at the far end of the rope bridge."""
    posts, roof = {}, {}
    for x in (-2, 2):
        for z in (-2, 2):
            for y in range(4):
                posts[x, y, z] = LOG
    for x in range(-1, 2):
        posts[x, 0, -2] = FENCE
    for z in range(-1, 2):
        posts[2, 0, z] = FENCE
    for step in range(3):
        for x in range(-3 + step, 4 - step):
            for z in range(-3 + step, 4 - step):
                edge = {-3 + step: EAST, 3 - step: WEST}.get(x)
                edge = {-3 + step: SOUTH, 3 - step: NORTH}.get(z, edge)
                if edge is not None and step < 3:
                    roof[x, 4 + step, z] = (TRIM, edge) if step % 2 == 0 else (TILE, edge)
    for x in range(-2, 3):
        for z in range(-2, 3):
            roof[x, 4, z] = PLANK
            if max(abs(x), abs(z)) < 2:
                roof[x, 5, z] = PLANK
    roof[0, 7, 0] = SLAB
    posts[-1, 2, -2], posts[1, 2, 2] = (TORCH, 1), (TORCH, 2)
    return recipe("object", posts=posts, roof=roof)


def goods(kind):
    """What stands beside a house: crates and barrels, a pile of wood, or hay and a trough."""
    if kind == "crates":
        blocks = {(0, 0, 0): CRATE, (1, 0, 0): (17, 1), (0, 0, 1): (17, 1), (0, 1, 0): CRATE, (1, 1, 0): (96, 0), (0, 1, 1): (96, 0)}
    elif kind == "wood":
        blocks = {(x, y, z): (17, 9) for z in (0, 1) for x, y in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1))}
    else:
        blocks = {(0, 0, 0): (170, 0), (1, 0, 0): (170, 4), (0, 1, 0): (170, 8), (0, 0, 1): (118, 3)}
    return recipe("object", goods=blocks)


def fence(length, lamp=False):
    """A short run of old fence beside a way."""
    blocks = {(x, 0, 0): FENCE for x in range(length)}
    blocks[0, 1, 0] = FENCE
    if lamp:
        blocks[0, 2, 0] = (TORCH, 5)
    return recipe("object", fence=blocks)


HOUSES = {"house-spawn": spawn_house(), "house-jetty": town_house(jetty=True, gable=True, lower=PLASTER), "house-eaves": town_house(chimney=-1, upper=PLASTER),
          "house-balcony": town_house(w=4, balcony=True), "house-hall": town_house(w=4, d=3, gable=True, jetty=True, lower=COBBLE, chimney=-1),
          "house-low": town_house(tall=1, lower=COBBLE), "house-farm": town_house(w=4, tall=1, chimney=-1),
          "house-mill": town_house(gable=True, lower=COBBLE), "house-store": town_house(gable=True, lower=COBBLE, chimney=-1, upper=PLASTER)}
def isle(skin, deep, seed, rise):
    """A floating rock under turf, 20 long and level for 5 blocks round 0, 0, the place of the pad. `skin` answers for a course, `rise` for how high the turf lies."""
    ground, tops = {}, {}
    for x in range(-9, 18):
        for z in range(-13, 14):
            turn = math.atan2(z, x - 3)
            edge = math.hypot(x - 3, z) / (10 + .9 * math.sin(3 * turn + seed) + .6 * math.sin(5 * turn + 2 * seed))
            if edge > 1:
                continue
            top = tops[x, z] = rise(x, z)
            low = min(-3, -round(deep * (1 - edge ** 1.7) * (.85 + .15 * math.sin(x * .7 + seed) * math.cos(z * .6))))
            for y in range(low, top + 1):
                ground[x, y, z] = (2, 0) if y == top else (3, 0) if y > top - 3 else skin(x, y, z)
    return ground, tops


def crown(at, reach, high, leaf):
    """A round head of leaves that never wither."""
    a, b, c = at
    return {(x, y, z): leaf for x in range(a - 5, a + 6) for y in range(b - 3, b + 5) for z in range(c - 5, c + 6)
            if ((x - a) / reach) ** 2 + ((y - b) / high) ** 2 + ((z - c) / reach) ** 2 <= 1 - .25 * ((x * 7 + y * 5 + z * 11) % 4 == 0)}


def outpost():
    """The butte of those who watch: a camp under an acacia, a spyglass on its tripod and a pillar of rock at the back."""
    beds = [172] * 4 + [1] * 3 + [4] + [172] * 3 + [0] + [1] * 2 + [172] * 3 + [14] + [1] * 3

    def bed(_, y, __):
        colour = beds[y % len(beds)]
        return (172, 0) if colour == 172 else (159, colour)

    ground, tops = isle(bed, 17, 2.1, lambda x, z: 1 if x > 8 + math.sin(z) else 0)
    pillar, tree, camp_at, things = {}, {}, {}, {}
    for y in range(0, 13):                                                              # the pillar: a waist, and a cap that is wider
        reach = 2.9 - .16 * y if y < 8 else 2.6 if y < 11 else 1.7
        for x in range(8, 16):
            for z in range(-9, -1):
                if math.hypot(x - 10.6, z + 4.4) <= reach:
                    pillar[x, y, z] = bed(x, y, z)
    for (x, y, z) in ((9, 1, 6), (9, 2, 6), (9, 3, 6), (8, 4, 6), (8, 5, 6), (7, 6, 6), (10, 4, 7), (11, 5, 7), (9, 4, 6), (10, 4, 6), (11, 4, 7), (8, 3, 6), (7, 5, 6)):
        tree[x, y, z] = (162, 12)
    leaves = {(a + x, y + up, c + z): (161, 4) for a, y, c, wide in ((7, 7, 6, 3.4), (11, 6, 7, 2.6)) for up in (0, 1) for x in range(-4, 5) for z in range(-4, 5)
              if math.hypot(x, z) <= wide - 1.5 * up}
    for part in camp()["parts"]:                                                        # turned to look at the pad
        for x, y, z, *block in part["blocks"]:
            camp_at[8 - z, y + 1 + tops.get((8 - z, x), 0), x] = tuple(block) if block != [17, 5] else (17, 9)
    things.update({(-5, 1, 5): FENCE, (-5, 2, 5): FENCE, (-5, 3, 5): (159, 15), (-6, 3, 5): (159, 15), (-4, 3, 5): (41, 0),
                   (3, 1, -7): CRATE, (4, 1, -7): CRATE, (4, 2, -7): (TORCH, 5), (4, 1, -6): (170, 0)})
    return recipe("object", ground=ground, pillar=pillar, leaves=leaves, tree=tree, camp=camp_at, things=things)


ALL = {"outpost": outpost(), "stone-bridge": stone_bridge(), "covered-bridge": covered_bridge(), "rope-bridge": rope_bridge(), "windmill": windmill(),
       "wheel": water_wheel(), "crane": crane(), "boat": boat(), "camp": camp(), "bones": bones(), "ember": ember(), "willow": willow(), "willow-low": willow(5, 3, 4), "boardwalk": boardwalk(), "lookout": lookout(), "crates": goods("crates"), "wood": goods("wood"), "hay": goods("hay"), "fence": fence(3), "fence-short": fence(2), "fence-lamp": fence(2, True),
       **HOUSES, "stall-red": stall(14), "stall-blue": stall(11), "waterfall": waterfall()}
