"""What Four Suns builds block by block: the hollow pyramid, shrines, a ball court, stone heads, stalls and jungle giants.

What is built is sandstone, end stone, clay, prismarine and gold, and it crumbles in those alone.

Each answers a recipe. y 0 is the lowest course, and a front looks toward -z."""
import math

LIME, CUT, SMOOTH = (24, 0), (24, 1), (24, 2)                                            # sandstone
RED, ORANGE, YELLOW, CLAY = (159, 14), (159, 1), (159, 4), (172, 0)
END, SLAB = (121, 0), (44, 1)
SEA, SEA_DARK, GOLD = (168, 1), (168, 2), (41, 0)
COBBLE, MOSSY, STONE, BRICK, BRICK_MOSS, CARVED = (4, 0), (48, 0), (1, 0), (98, 0), (98, 1), (98, 3)
STEP, WALL, TORCH, VINE = 128, (139, 0), (50, 5), 106
TRUNK, TRUNK_BARK, LEAF, PALM_LEAF = (17, 3), (17, 15), (18, 7), (18, 7)
LOG_X, LOG_Z, PLANK = (17, 7), (17, 11), (5, 3)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                    # what a stair climbs toward; 4 more turns it head down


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
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items())]})
    return Recipe(label, [part for part in reversed(rows) if part["blocks"]])


def grain(*at):
    value = math.sin(sum(part * by for part, by in zip(at, (12.9898, 78.233, 37.719)))) * 43758.5453
    return value - math.floor(value)


def fill(x0, x1, y0, y1, z0, z1, block):
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


def ring(half, y, block, low=None):
    """The outline of a square from -half to half - 1, so that its middle is a block edge."""
    low = -half if low is None else low
    return {(x, y, z): block for x in range(low, half) for z in range(low, half) if x in (low, half - 1) or z in (low, half - 1)}


def eave(half, y):
    """Stairs head down round a square, one block outside it."""
    out = {}
    for n in range(-half, half):
        out[n, y, -half - 1], out[n, y, half] = (STEP, SOUTH + 4), (STEP, NORTH + 4)
        out[-half - 1, y, n], out[half, y, n] = (STEP, EAST + 4), (STEP, WEST + 4)
    return out


def sand(x, y, z):
    """Old masonry: sandstone with patches of smooth stone and end stone."""
    patch = grain(math.floor((x + y) / 3), math.floor(y / 2), math.floor((z - y) / 3))
    return END if patch > .8 else SMOOTH if patch > .62 else LIME


TIERS = ((22, 0, 4), (17, 5, 7), (13, 8, 10), (9, 11, 13))                               # half width, lowest and top course
ROOM = {**{y: 11 for y in range(6)}, 6: 9, 7: 7, 8: 5}                                   # half width of the room at each course


def quarter_turns(blocks):
    """A quarter and its three turns. A stair's direction turns with it."""
    out, onto = {}, {NORTH: EAST, EAST: SOUTH, SOUTH: WEST, WEST: NORTH}
    for _ in range(4):
        out.update(blocks)
        blocks = {(-z - 1, y, x): (kind, onto[data % 4] + data // 4 * 4) if kind == STEP else (kind, data) for (x, y, z), (kind, data) in blocks.items()}
    return out


def pyramid():
    """The pyramid, hollow. On each face a gate leads into the room, two short stairs climb to a landing over it and one wide stair goes on to the temple."""
    body, band, face, hole = {}, {}, {}, set()
    for half, low, high in TIERS:
        for x in range(-half, half):
            for z in range(-half, half):
                for y in range(low, high + 1):
                    body[x, y, z] = sand(x, y, z)
        for (x, y, z) in ring(half, high, RED):
            corner = abs(x + .5) > half - 1 and abs(z + .5) > half - 1
            band[x, y, z] = GOLD if corner else RED
        for (x, y, z) in ring(half, low, CUT):
            band[x, y, z] = CUT
    for (x, y, z) in ring(17, 6, SEA):
        band[x, y, z] = SEA
    for y, half in ROOM.items():
        hole |= {(x, y, z) for x in range(-half, half) for z in range(-half, half)}
    hole |= {(x, y, z) for x in range(-3, 3) for z in range(-3, 3) for y in range(9, 14)}
    gate = {(x, y, z) for x in range(-3, 3) for z in range(11, 22) for y in range(4)}
    for x in (-4, 3):
        for y in range(4):
            face[x, y, 21] = SEA if y % 2 else GOLD
            face[x, y, 11] = SEA
    for x in range(-4, 4):
        face[x, 4, 21] = GOLD if x in (-1, 0) else SEA
    for n in range(5):                                                                  # the two short stairs
        for first in (6, -10):
            for x in range(first, first + 4):
                face[x, n, 26 - n] = (STEP, NORTH)
                for y in range(n):
                    face[x, y, 26 - n] = sand(x, y, n)
            for x in (first - 1, first + 4):
                for y in range(n + 1):
                    face[x, y, 26 - n] = GOLD if n == 0 else RED if y == n else LIME
    for n in range(9):                                                                  # the wide stair
        y, z = 5 + n, 19 - n
        for x in range(-4, 4):
            face[x, y, z] = (STEP, NORTH)
            for under in range(max(5, y - 5), y):
                face[x, under, z] = sand(x, under, z)
        for x in (-6, -5, 4, 5):
            for under in range(max(5, y - 5), y + 1):
                face[x, under, z] = LIME
            face[x, y + 1, z] = RED if n % 3 else GOLD
    for z in (9, 10):
        for x in range(-6, 6):
            for y in (11, 12, 13):
                face[x, y, z] = LIME if y < 13 else SMOOTH
    for x in range(-5, 5):                                                              # a landing over the gate, where the short stairs meet the wide one
        for z in (22, 23):
            face[x, 4, z] = SMOOTH if z == 22 else GOLD if x in (-1, 0) else SEA
    for x in (-5, -4, 3, 4):                                                            # serpents' heads carry it
        for y in range(4):
            face[x, y, 22] = LIME
            face[x, y, 23] = SEA_DARK if y in (0, 2) else SEA
        face[x, 1, 24] = SEA
    for x in (-5, 4):
        face[x, 2, 23] = GOLD
    for x in (7, 8):                                                                    # four pillars and four torches in the room
        for z in (7, 8):
            for y in range(6):
                face[x, y, z] = GOLD if y in (0, 5) else RED if y in (1, 4) else ORANGE
    face[10, 0, 10], face[10, 1, 10] = SEA, (50, 5)
    turned = quarter_turns(face)
    hole |= {(x if n == 0 else -z - 1 if n == 1 else -x - 1 if n == 2 else z, y, z if n == 0 else x if n == 1 else -z - 1 if n == 2 else -x - 1) for x, y, z in gate for n in range(4)}
    body = {at: block for at, block in {**body, **band}.items() if at not in hole}
    for (x, y, z) in list(body):                                                        # edges that have crumbled
        for half, low, high in TIERS:
            edge = max(abs(x + .5), abs(z + .5)) > half - 1
            if edge and y == high and min(abs(x + .5), abs(z + .5)) > 7 and grain(x // 2, y, z // 2) > .82:
                body[x, y, z] = SLAB
    house = {(x, y + 14, z): block for part in temple()["parts"] for x, y, z, *block in part["blocks"]}
    return recipe("object", body=body, face=turned, temple=house)


def temple():
    """The house of the sun on the pyramid: open to four sides, over the shaft."""
    posts, lintel, roof, comb = {}, {}, {}, {}
    for x in (-6, -5, 4, 5):
        for z in (-6, -5, 4, 5):
            for y in range(6):
                posts[x, y, z] = GOLD if y in (0, 5) else RED if y in (1, 4) else ORANGE
    for y, block in ((5, YELLOW), (6, SEA), (7, RED)):
        for inner in (6, 5):
            lintel.update(ring(inner, y, block))
    lintel.update(eave(6, 7))
    for n, half in enumerate((6, 5, 4)):
        roof.update(ring(half, 8 + n, CUT))
        roof.update(ring(half - 1, 8 + n, END))
    for dx, dz in ((1, 0), (0, 1)):                                                     # two crossed combs, the same from every side
        for n in range(-4, 4):
            for y in range(11, 15):
                if abs(n + .5) < 4.5 - (y - 11):
                    for side in (-1, 0):
                        comb[(n, y, side) if dx else (side, y, n)] = GOLD if y == 14 or abs(n + .5) < 1 else (RED, YELLOW, SEA)[(y - 11) % 3]
    comb.update(fill(-3, 2, 10, 10, -3, 2, LIME))
    return recipe("object", posts=posts, roof=roof, comb=comb, lintel=lintel)


def stair():
    """Five treads up to a terrace, 8 wide, climbing toward +z. Its place is the terrace's edge."""
    treads, body = {}, {}
    for n in range(5):
        for x in range(-4, 4):
            treads[x, n, n - 5] = (STEP, SOUTH)
            for y in range(n):
                body[x, y, n - 5] = sand(x, y, n)
        for x in (-5, 4):
            for y in range(n + 1):
                body[x, y, n - 5] = GOLD if n == 0 else RED if y == n else LIME
    return recipe("object", body=body, treads=treads)


def shrine():
    """The house a team wakes in: 12 by 12 about a block edge, open to the front. Its cornice, course 5 outside the walls, is laid in the team's colour by a layer."""
    walls, roof, comb = {}, {}, {}
    for y in range(6):
        for (x, _, z) in ring(6, y, LIME):
            door = z == -6 and -3 <= x <= 2 and y < 4
            side = x in (-6, 5) and -2 <= z <= 1 and 1 <= y <= 3
            if not door and not side:
                walls[x, y, z] = RED if y == 0 else (YELLOW if (x + z) % 4 < 2 else ORANGE) if y == 4 else sand(x, y, z)
    for x in (-6, 5):
        for z in (-6, 5):
            for y in range(6):
                walls[x, y, z] = CUT
    for x in (-4, 3):
        for y in range(5):
            walls[x, y, -6] = GOLD if y == 4 else SEA
    for n, half in enumerate((6, 5, 4)):
        roof.update(ring(half, 6 + n, RED if n == 0 else CUT))
        roof.update(ring(half - 1, 6 + n, END))
    roof.update(fill(-3, 2, 9, 9, -3, 2, LIME))
    for x in range(-4, 4):
        for y in range(9, 13):
            if (x + .5) ** 2 / 14 + (y - 9) ** 2 / 12 <= 1.2 and not (y == 10 and x in (-3, 2)):
                comb[x, y, 0] = GOLD if y in (10, 11) and x in (-1, 0) else (YELLOW, RED, SEA, RED)[y - 9]
    return recipe("house", walls=walls, roof=roof, comb=comb)


def court_wall():
    """One long side of the ball court, 21 blocks along z: a bench to climb toward +x, a wall with a gold ring in its middle."""
    bench, wall, goal = {}, {}, {}
    for z in range(-10, 11):
        bench[0, 0, z] = (STEP, EAST)
        bench[1, 0, z], bench[1, 1, z] = LIME, (STEP, EAST)
        for x in (2, 3):
            for y in range(3):
                wall[x, y, z] = RED if y == 2 else sand(x, y, z)
    for y, z in ((3, -1), (3, 0), (3, 1), (4, -1), (4, 1), (5, -1), (5, 0), (5, 1)):
        goal[2, y, z] = goal[3, y, z] = GOLD if y == 5 or z == 0 else SEA
    return recipe("object", bench=bench, wall=wall, goal=goal)


def great_head():
    """A giant's stone head, half sunk, that looks toward -z."""
    stone, face, moss = {}, {}, {}
    for x in range(-3, 4):
        for y in range(0, 8):
            for z in range(-3, 4):
                if (abs(x) / 3.6) ** 2.6 + (abs(y - 3) / 5) ** 2.6 + (abs(z) / 3.6) ** 2.6 <= 1:
                    stone[x, y, z] = CUT if y == 5 else sand(x, y, z)
                    if y > 5 and grain(z, x, y) > .5 or z > 1 and grain(y, z, x) > .6:
                        moss[x, y, z] = END
    for x in range(-2, 3):
        face[x, 1, -4] = CUT                                                           # lips
        face[x, 5, -4] = GOLD if x == 0 else SEA                                      # helmet band
    for y in (2, 3, 4):
        face[0, y, -4] = SMOOTH
    face[-1, 2, -4] = face[1, 2, -4] = SMOOTH
    for x in (-2, 2):
        face[x, 3, -3] = SEA_DARK
    return recipe("object", stone=stone, moss=moss, face=face)


def stall(cloth):
    """A market stall 5 by 4, its counter toward -z."""
    wood, goods, roof = {}, {}, {}
    for x in (-2, 2):
        for y in range(4 if x else 3):
            wood[x, y, -1] = wood[x, y, 2] = (188 + 2, 0)                                # jungle fence
    wood.update(fill(-1, 1, 0, 0, -1, -1, PLANK))
    goods[-1, 1, -1], goods[1, 1, -1] = (103, 0), (86, 2)
    goods[0, 0, 2], goods[1, 0, 2] = (170, 0), (170, 0)
    for z in range(-2, 4):
        for x in range(-3, 4):
            roof[x, 4 if 0 <= z <= 1 else 3, z] = (35, cloth if x % 2 else 4)
    wood = {k: v for k, v in wood.items() if k not in roof}
    for x in (-2, 2):
        for z in (0, 1):
            wood[x, 3, z] = PLANK
    return recipe("object", wood=wood, goods=goods, roof=roof)


def lookout():
    """A small shrine on the crag: four posts and a stepped roof, 6 by 6."""
    posts, roof = {}, {}
    for x in (-3, 2):
        for z in (-3, 2):
            posts.update(fill(x, x, 0, 3, z, z, RED))
            posts[x, 0, z] = CUT
    roof.update(fill(-3, 2, 4, 4, -3, 2, LIME))
    roof.update(ring(3, 4, GOLD))
    roof.update(eave(3, 4))
    roof.update(fill(-2, 1, 5, 5, -2, 1, CUT))
    roof.update(fill(-1, 0, 6, 6, -1, 0, GOLD))
    return recipe("object", posts=posts, roof=roof)


def giant(tall, seed):
    """A kapok over the city: a trunk 3 wide with buttress roots, flat crowns on wide boughs, vines."""
    wood, leaves, vines = {}, {}, {}
    for y in range(-3, tall):
        for x in range(-1, 2):
            for z in range(-1, 2):
                if abs(x) + abs(z) < 2 or y < tall - 5:
                    wood[x, y, z] = TRUNK_BARK
    for n, (dx, dz) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        for out in range(2, 6):
            for y in range(-3, 8 - out * 2 + (n + seed) % 2):
                wood[dx * out, y, dz * out] = TRUNK_BARK

    def crown(cx, cy, cz, reach):
        for x in range(-reach, reach + 1):
            for z in range(-reach, reach + 1):
                far = math.hypot(x, z) + 1.3 * grain(cx + x, cy, cz + z)
                for y, share in ((-1, 1), (0, 1.05), (1, .8), (2, .45)):
                    if far <= reach * share and not (y == -1 and far < reach - 2.2):
                        leaves[cx + x, cy + y, cz + z] = LEAF
        for turn in range(14):
            x, z = round(reach * .8 * math.cos(turn * .45 + seed)), round(reach * .8 * math.sin(turn * .45 + seed))
            if (cx + x, cy - 1, cz + z) in leaves and grain(turn, seed) > .45:
                for y in range(2, 4 + int(5 * grain(seed, turn))):
                    leaves[cx + x, cy - y, cz + z] = LEAF if y == 2 else (VINE, 15)

    crown(0, tall, 0, 7)
    for n in range(3):
        turn = seed * 1.3 + n * 2.1
        top, reach = tall - 5 - 2 * n, 6 + n % 2
        for step in range(1, reach * 2 + 1):
            t = step / 2
            x, z, y = round(t * math.cos(turn)), round(t * math.sin(turn)), top - 3 + round(t * .5)
            for at in ((x, y, z), (x, y - 1, z)):
                wood[at] = TRUNK_BARK
        crown(x, top + 1, z, 4 + (n + seed) % 2)
    vines = {at: block for at, block in leaves.items() if block[0] == VINE}
    leaves = {at: block for at, block in leaves.items() if block[0] != VINE}
    return recipe("tree", leaves=leaves, wood=wood)


def palm(tall, lean):
    wood, leaves, x = {}, {}, 0
    for y in range(-1, tall):
        wood[x, y, 0] = TRUNK
        if y and y % 4 == 0 and x < lean:
            x += 1
            wood[x, y, 0] = TRUNK
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        far = 3 if dx and dz else 5
        px, pz = 0, 0
        for out in range(1, far):
            y = tall + (0 if out < 2 else 0 if out < 3 else -1)
            for at in ({(px + dx, y, pz), (px + dx, y, pz + dz)} if dx and dz else {(px + dx, y, pz + dz)}):
                leaves[x + at[0], at[1], at[2]] = PALM_LEAF
            px, pz = px + dx, pz + dz
            if out == 3 or (out == 2 and dx and dz):
                leaves[x + px, tall, pz] = PALM_LEAF
    leaves[x, tall, 0] = leaves[x, tall + 1, 0] = PALM_LEAF
    return recipe("tree", leaves=leaves, wood=wood)


ALL = {"pyramid": pyramid(), "stair": stair(), "shrine": shrine(), "court-wall": court_wall(), "great-head": great_head(), "stall-red": stall(14), "stall-orange": stall(1), "lookout": lookout(),
       "giant-a": giant(24, 1), "giant-b": giant(20, 2), "giant-c": giant(27, 4), "palm-a": palm(8, 2), "palm-b": palm(10, 1), "palm-c": palm(6, 1)}
