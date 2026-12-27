"""What Ochregate builds block by block: three bridges, a windmill, a water wheel, a crane, a boat, a stall and a waterfall.

Each answers a recipe. x runs across the gorge, y 0 is the course a placement states."""
import math

STONE, WALL, PLANK, LOG, FENCE, SLATE, SLAB = (98, 0), (139, 0), (5, 5), (162, 1), (191, 0), (159, 9), (126, 5)
WHITE, CREAM, WOOL, AIRY, LAMP = (159, 0), (24, 2), (35, 0), (171, 0), (89, 0)
CRATE = (25, 0)                                                                         # a note block reads as a crate
PLASTER = (155, 0)                                                                      # a second, whiter plaster
LYING_X, LYING_Z = (162, 5), (162, 9)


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
    return {"kind": "recipe", "label": label, "parts": [part for part in reversed(rows) if part["blocks"]]}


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
                rail[x, h + 1, z] = LAMP if x == 0 else WALL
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
        gate[x, h + 6, 0] = LAMP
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
                roof[chimney * (w + 1), y, z] = (98, 0) if y % 5 else COBBLE
        roof[chimney * (w + 1), top - 2, -1] = (TILE, NORTH)
        roof[chimney * (w + 1), top + 6, -2] = WALL
        trim = {at: block for at, block in trim.items() if at[0] != chimney * (w + 1)}
    # a ladder up, a lamp in each ceiling, a table and shelves
    for y in range(1, 4 * (tall - 1) + 1):
        inside[-w + 1, y, -d + 1] = (65, 3)
    for storey in range(tall):
        inside[0, 4 * storey + 4, 0] = LAMP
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
    """The ribs of something large, half in the ground."""
    ribs = {(0, 0, z): (155, 2) for z in range(-5, 7)}
    for z in range(-4, 5, 2):
        wide, tall = (3, 4) if abs(z) < 3 else (2, 3)
        for side in (-1, 1):
            for x in range(1, wide + 1):
                ribs[side * x, 0, z] = (155, 2)
            for y in range(1, tall):
                ribs[side * wide, y, z] = (155, 2)
            ribs[side * (wide - 1), tall - 1, z] = (155, 2)
    for x in (-1, 0, 1):
        for y in (0, 1):
            for z in (7, 8):
                ribs[x, y, z] = (155, 0)
    ribs[-1, 1, 8] = ribs[1, 1, 8] = (173, 0)
    return recipe("object", ribs=ribs)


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
    roof[0, 6, 0] = LAMP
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
        blocks[0, 2, 0] = LAMP
        blocks[0, 3, 0] = SLAB
    return recipe("object", fence=blocks)


HOUSES = {"house-spawn": spawn_house(), "house-jetty": town_house(jetty=True, gable=True, lower=PLASTER), "house-eaves": town_house(chimney=-1, upper=PLASTER),
          "house-balcony": town_house(w=4, balcony=True), "house-hall": town_house(w=4, d=3, gable=True, jetty=True, lower=COBBLE, chimney=-1),
          "house-low": town_house(tall=1, lower=COBBLE), "house-farm": town_house(w=4, tall=1, chimney=-1),
          "house-mill": town_house(gable=True, lower=COBBLE), "house-store": town_house(gable=True, lower=COBBLE, chimney=-1, upper=PLASTER)}
ALL = {"stone-bridge": stone_bridge(), "covered-bridge": covered_bridge(), "rope-bridge": rope_bridge(), "windmill": windmill(),
       "wheel": water_wheel(), "crane": crane(), "boat": boat(), "camp": camp(), "bones": bones(), "lookout": lookout(), "crates": goods("crates"), "wood": goods("wood"), "hay": goods("hay"), "fence": fence(3), "fence-short": fence(2), "fence-lamp": fence(2, True),
       **HOUSES, "stall-red": stall(14), "stall-blue": stall(11), "waterfall": waterfall()}
