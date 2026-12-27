"""What Four Suns builds block by block: the temple and stairs of the pyramid, shrines, a ball court, stone heads, stalls and jungle giants.

Each answers a recipe. y 0 is the lowest course, and a front looks toward -z."""
import math

LIME, CUT, SMOOTH = (24, 0), (24, 1), (24, 2)                                            # sandstone
RED, ORANGE, YELLOW, CREAM = (159, 14), (159, 1), (159, 4), (159, 0)
SEA, SEA_DARK, GOLD = (168, 1), (168, 2), (41, 0)
COBBLE, MOSSY, STONE, BRICK, BRICK_MOSS, CARVED = (4, 0), (48, 0), (1, 0), (98, 0), (98, 1), (98, 3)
STEP, WALL, TORCH, VINE = 128, (139, 0), (50, 5), 106
TRUNK, TRUNK_BARK, LEAF, PALM_LEAF = (17, 3), (17, 15), (18, 7), (18, 7)
LOG_X, LOG_Z, PLANK = (17, 7), (17, 11), (5, 3)
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                    # what a stair climbs toward; 4 more turns it head down


def recipe(label, **parts):
    """A recipe whose later parts win a place an earlier one also states."""
    seen, rows = set(), []
    for name, blocks in reversed(list(parts.items())):
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items())]})
    return {"kind": "recipe", "label": label, "parts": [part for part in reversed(rows) if part["blocks"]]}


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


def temple():
    """The house of the sun on the pyramid: open to four sides, over the well."""
    posts, lintel, roof, comb = {}, {}, {}, {}
    for x in (-6, -5, 4, 5):
        for z in (-6, -5, 4, 5):
            for y in range(6):
                posts[x, y, z] = CREAM if y in (0, 5) else RED if y in (1, 4) else ORANGE
    for y, block in ((5, YELLOW), (6, SEA), (7, RED)):
        for inner in (6, 5):
            lintel.update(ring(inner, y, block))
    lintel.update(eave(6, 7))
    for n, half in enumerate((6, 5, 4)):
        roof.update(ring(half, 8 + n, CUT))
        roof.update(ring(half - 1, 8 + n, LIME))
    for x in range(-4, 4):
        for y in range(11, 16):
            wide = 4 - (y - 11) // 2
            if -wide <= x < wide and (y in (11, 15) or (x + y) % 3 or abs(x + .5) > wide - 1):
                comb[x, y, -1] = comb[x, y, 0] = GOLD if y == 13 and x in (-1, 0) else (RED, YELLOW, SEA)[(y - 11) % 3]
    comb.update(fill(-4, 3, 10, 10, -3, 2, LIME))
    return recipe("object", posts=posts, roof=roof, comb=comb, lintel=lintel)


def stair(rise=14):
    """The stair up one face of the pyramid: x 1 to 5 to walk on, a painted cheek on each side. It climbs toward -z from z 13 to 0."""
    steps, cheeks = {}, {}
    for n in range(rise):
        z = rise - 1 - n
        for x in range(1, 6):
            steps[x, n, z] = (STEP, NORTH)
            for y in range(max(0, n - 4), n):
                steps[x, y, z] = LIME
        for x in (0, 6):
            for y in range(max(0, n - 4), n + 2):
                cheeks[x, y, z] = (RED, CREAM)[n // 2 % 2] if y == n + 1 else CUT
    return recipe("object", steps=steps, cheeks=cheeks)


def serpent():
    """A feathered serpent's head, mouth open toward -z, that ends a cheek of the stair."""
    head, paint, crest = {}, {}, {}
    for z in range(0, 6):
        for x in range(-2, 3):
            for y in range(0, 5):
                jaw = y == 0 or (y >= 3) or z >= 3
                if jaw and not (abs(x) == 2 and (y == 4 or z == 0)):
                    head[x, y, z] = SEA if (x + y + z) % 4 else SEA_DARK
    for x in (-1, 1):
        paint[x, 2, 0] = paint[x, 1, 0] = CREAM                                          # teeth
        paint[x * 2, 3, 2] = GOLD                                                        # eyes
    for z in range(0, 4):
        paint[0, 0, z - 1 if z else 0] = RED
    for x in range(-3, 4):
        for y in range(0, 7):
            if 2.2 < math.hypot(x, y - 2.5) <= 3.9 or (abs(x) == 3 and y < 4):
                crest[x, y, 6] = (RED, YELLOW, SEA)[(x + y) % 3]
    crest.update(fill(-2, 2, 0, 4, 6, 6, LIME))
    return recipe("object", crest=crest, head=head, paint=paint)


def shrine():
    """The house a team wakes in: 12 by 12 about a block edge, open to the front, with a roof comb."""
    walls, trim, roof, comb = {}, {}, {}, {}
    for y in range(6):
        for (x, _, z) in ring(6, y, LIME):
            door = z == -6 and -3 <= x <= 2 and y < 4
            side = x in (-6, 5) and z in (-1, 0) and 1 <= y <= 3
            if not door and not side:
                walls[x, y, z] = RED if y == 0 else CREAM if y in (1, 5) else (YELLOW if (x + z) % 4 < 2 else ORANGE) if y == 4 else LIME
    for x in (-6, 5):
        for z in (-6, 5):
            for y in range(6):
                walls[x, y, z] = CUT
    for x in (-4, 3):
        for y in range(5):
            walls[x, y, -6] = SEA if y in (1, 3) else SEA_DARK
    trim.update(eave(6, 5))
    for n, half in enumerate((6, 5, 4)):
        roof.update(ring(half, 6 + n, RED if n == 0 else CUT))
        roof.update(ring(half - 1, 6 + n, LIME))
    roof.update(fill(-3, 2, 9, 9, -3, 2, LIME))
    for x in range(-4, 4):
        for y in range(9, 13):
            if (x + .5) ** 2 / 14 + (y - 9) ** 2 / 12 <= 1.2 and not (y == 10 and x in (-3, 2)):
                comb[x, y, 0] = GOLD if y in (10, 11) and x in (-1, 0) else (YELLOW, RED, SEA, RED)[y - 9]
    return recipe("house", walls=walls, trim=trim, roof=roof, comb=comb)


def court_wall():
    """One long side of the ball court, 21 blocks along z: a bench to climb toward +x, a wall with a stone ring."""
    bench, wall, goal = {}, {}, {}
    for z in range(-10, 11):
        bench[0, 0, z] = (STEP, EAST)
        bench[1, 0, z], bench[1, 1, z] = LIME, (STEP, EAST)
        for x in (2, 3):
            for y in range(4):
                wall[x, y, z] = (CREAM, LIME, RED, CUT)[y]
        if z % 4 == 2:
            wall[3, 4, z] = CREAM
    for y, z in ((3, -1), (3, 0), (3, 1), (4, -1), (4, 1), (5, -1), (5, 0), (5, 1)):
        goal[1, y, z] = SEA
    goal[2, 4, -1] = goal[2, 4, 1] = goal[2, 5, 0] = SEA
    return recipe("object", bench=bench, wall=wall, goal=goal)


def great_head():
    """A giant's stone head, half sunk, that looks toward -z."""
    stone, face, moss = {}, {}, {}
    for x in range(-3, 4):
        for y in range(0, 8):
            for z in range(-3, 4):
                if (abs(x) / 3.6) ** 2.6 + (abs(y - 3) / 5) ** 2.6 + (abs(z) / 3.6) ** 2.6 <= 1:
                    stone[x, y, z] = BRICK if y == 5 else STONE if grain(x, y, z) > .3 else COBBLE
                    if y > 5 and grain(z, x, y) > .5 or z > 1 and grain(y, z, x) > .6:
                        moss[x, y, z] = MOSSY
    for x in range(-2, 3):
        face[x, 1, -4] = BRICK                                                           # lips
        face[x, 5, -4] = CARVED if x % 2 else BRICK                                      # helmet band
    for y in (2, 3, 4):
        face[0, y, -4] = STONE
    face[-1, 2, -4] = face[1, 2, -4] = STONE
    for x in (-2, 2):
        face[x, 3, -3] = SEA_DARK
    return recipe("object", stone=stone, moss=moss, face=face)


def stela(block=RED):
    """A carved standing stone, 3 wide and 7 high."""
    stone = {}
    for y in range(7):
        for x in (-1, 0, 1):
            if y < 6 or x == 0:
                stone[x, y, 0] = CARVED if x == 0 and y in (2, 4) else block if x == 0 or y == 5 else (BRICK, BRICK_MOSS)[(x + y) % 2]
    stone.update(fill(-1, 1, 0, 0, -1, -1, (STEP, SOUTH)))
    stone.update(fill(-1, 1, 0, 0, 1, 1, (STEP, NORTH)))
    return recipe("object", stone=stone)


def arch():
    """A corbelled gate 9 wide, 4 deep, broken on one side."""
    stone, paint = {}, {}
    for z in range(-2, 2):
        for y in range(8):
            reach = 2 if y < 4 else 2 - (y - 3)
            for x in range(-5, 5):
                off = abs(x + .5)
                if off > max(reach, 0) and not (y == 7 and x > 0 and grain(x, y, z) > .4) and not (y == 6 and x > 2 and grain(x, z, y) > .6):
                    stone[x, y, z] = (LIME, CUT, LIME, SMOOTH)[y % 4] if grain(x, y, z) > .16 else BRICK_MOSS if y > 1 else MOSSY
    for x in range(-5, 5):
        if (x, 6, -2) in stone:
            paint[x, 6, -2] = paint[x, 6, 1] = (RED, YELLOW)[x % 2]
    return recipe("object", stone=stone, paint={k: v for k, v in paint.items() if k in stone})


def columns():
    """What is left of a colonnade: four drums on a kerb, no two of a height, and one that lies."""
    stone, paint = {}, {}
    for n, tall in enumerate((5, 2, 4, 1)):
        x = n * 4 - 6
        stone.update(fill(x, x + 1, 0, tall - 1, 0, 1, SMOOTH))
        stone.update(fill(x, x + 1, 0, 0, 0, 1, CUT))
        if tall > 3:
            paint.update(fill(x, x + 1, tall - 1, tall - 1, 0, 1, RED))
    stone.update(fill(-4, 0, 0, 1, 4, 5, SMOOTH))
    return recipe("object", stone=stone, paint=paint)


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
            roof[x, 4 if 0 <= z <= 1 else 3, z] = (35, cloth if x % 2 else 0)
    wood = {k: v for k, v in wood.items() if k not in roof}
    for x in (-2, 2):
        for z in (0, 1):
            wood[x, 3, z] = PLANK
    return recipe("object", wood=wood, goods=goods, roof=roof)


def brazier():
    stone = {(0, 0, 0): CUT, (0, 1, 0): WALL, (0, 2, 0): RED, (0, 3, 0): TORCH}
    return recipe("object", stone=stone)


def hall_pillar():
    """A pillar of the hall, floor to roof."""
    stone = fill(0, 1, 0, 6, 0, 1, SMOOTH)
    stone.update(fill(0, 1, 3, 3, 0, 1, RED))
    stone.update(fill(0, 1, 6, 6, 0, 1, SEA))
    for n in (0, 1):
        stone[-1, 6, n], stone[2, 6, n], stone[n, 6, -1], stone[n, 6, 2] = (STEP, EAST + 4), (STEP, WEST + 4), (STEP, SOUTH + 4), (STEP, NORTH + 4)
    return recipe("object", stone=stone)


def lookout():
    """A small shrine on the crag: four posts and a stepped roof, 6 by 6."""
    posts, roof = {}, {}
    for x in (-3, 2):
        for z in (-3, 2):
            posts.update(fill(x, x, 0, 3, z, z, RED))
            posts[x, 0, z] = CUT
    roof.update(fill(-3, 2, 4, 4, -3, 2, LIME))
    roof.update(ring(3, 4, CREAM))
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


def sun():
    """The sun stone that hangs over the city, where those who watch stand: a disc of rings and eight rays, floor at y 1."""
    stone = {}
    for x in range(-13, 13):
        for z in range(-13, 13):
            a, b = x + .5, z + .5
            far, turn = math.hypot(a, b), math.atan2(b, a)
            ray = 9 + 4 * max(0, 1 - abs(((turn / (math.pi / 4) + .5) % 1) - .5) * 5)
            if far <= ray:
                stone[x, 1, z] = GOLD if far < 2.6 else RED if far < 4 else CREAM if far < 5 else (SEA if int((turn + 9) * 5.1) % 2 else SEA_DARK) if far < 6.6 else CUT if far < 7.6 else YELLOW if far < 9 else ORANGE
                if far < 7:
                    stone[x, 0, z] = GOLD if far < 3 else ORANGE
    for x in range(-13, 13):
        for z in range(-13, 13):
            if 8 <= math.hypot(x + .5, z + .5) < 9.1:
                stone[x, 2, z] = WALL
    return recipe("object", stone=stone)


ALL = {"temple": temple(), "stair": stair(), "serpent": serpent(), "shrine": shrine(), "court-wall": court_wall(), "great-head": great_head(), "stela": stela(), "stela-gold": stela(YELLOW), "arch": arch(),
       "columns": columns(), "stall-red": stall(14), "stall-sea": stall(9), "stall-gold": stall(4), "brazier": brazier(), "hall-pillar": hall_pillar(), "lookout": lookout(), "sun": sun(),
       "giant-a": giant(24, 1), "giant-b": giant(20, 2), "giant-c": giant(27, 4), "palm-a": palm(8, 2), "palm-b": palm(10, 1), "palm-c": palm(6, 1)}
