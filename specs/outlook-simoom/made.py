"""What Simoom builds block by block: a caravanserai round a court, a temple front cut into the rock, a pavilion of cloth, camels, tents and palms.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks of white wool in a part named `cloth` are painted
in the team's colour by a rule of the spec."""
import math

PLASTER, SAND_CUT, SAND_CHISEL, SAND = (155, 0), (24, 2), (24, 1), (24, 0)
RED_ROCK, RED_CUT, RED_CHISEL = (179, 0), (179, 2), (179, 1)
TILE, TILE_DARK, GOLD, INK = (168, 1), (168, 2), (159, 4), (159, 11)
CLOTH, LINEN, OAK, DARK, LOG = (35, 0), (35, 0), (5, 1), (5, 5), (17, 1)
LYING_X, LYING_Z, FENCE, HAY, TORCH, JAR = (17, 5), (17, 9), (188, 0), (170, 0), 50, (172, 0)
SAND_STAIR, RED_STAIR, WOOD_STAIR = 128, 180, 134
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down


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


def dome(into, x, y, z, r, block=TILE, tip=GOLD):
    """A pointed dome of tiles."""
    high = round(r * 1.35)
    for up in range(high + 1):
        reach = r * math.sqrt(max(0, 1 - (up / (high + .4)) ** 2)) + .3
        inner = r * math.sqrt(max(0, 1 - ((up + 1) / (high + .4)) ** 2)) + .3 if up < high else 0
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                if inner - 1.05 < math.hypot(dx, dz) <= reach:
                    into[x + dx, y + up, z + dz] = block
    into[x, y + high + 1, z] = into[x, y + high + 2, z] = tip


def pointed(half, y, foot):
    """Whether a place `half` from the middle of a pointed arch and `y` over the ground is open, its spring at `foot`."""
    return y < foot or half <= 2.6 - (y - foot) * .85


def caravanserai():
    """An inn of 33 by 33 round an open court of 21: arcades on four sides, a tall gate, a door at the back, one corner fallen in, stairs to the roof."""
    outer, inner, top = 16, 11, 6
    wall, trim, arch, floor, tile, cloth, inside = {}, {}, {}, {}, {}, {}, {}
    fallen = lambda x, y, z: math.hypot(x - 16, z - 16) < 7.5 - y * .25 + 1.2 * math.sin(x * 2.1 + z * 1.3)      # the south-east corner
    for x in range(-outer, outer + 1):
        for z in range(-outer, outer + 1):
            far = max(abs(x), abs(z))
            if far < inner:
                continue
            if far == outer:
                for y in range(top + 1):
                    wall[x, y, z] = SAND_CUT if y == 0 or (abs(x) == outer and abs(z) == outer) else SAND if y == top else PLASTER
                along = x if abs(z) == outer else z
                if along % 3 != 0 or abs(x) == abs(z):
                    trim[x, top + 1, z] = SAND_CUT
            elif far == inner:
                along = x if abs(z) == inner else z
                if along % 4 == 1 or abs(x) == abs(z):
                    for y in range(top):
                        arch[x, y, z] = SAND_CHISEL if y == 3 else SAND_CUT
                else:
                    arch[x, 5, z] = PLASTER
                    side = {2: -1, 0: 1}.get(along % 4)
                    if side:
                        way = ((WEST if side < 0 else EAST) if abs(z) == inner else (NORTH if side < 0 else SOUTH))
                        arch[x, 4, z] = (SAND_STAIR, way + 4)
                    else:
                        arch[x, 5, z] = TILE
            if far < outer:
                floor[x, top, z] = SAND_CUT if far == inner else OAK if (x + z) % 5 else DARK
    for x in range(-5, 6):                                                                  # the gate: a tall front with a pointed way through it
        for z in range(-18, -10):
            for y in range(12):
                edge = z in (-18, -11) or abs(x) in (3, 5) or y == 11
                for part in (wall, arch, floor, trim):
                    part.pop((x, y, z), None)
                if abs(x) < 3 and pointed(abs(x), y, 4):
                    continue
                if edge or (abs(x) == 4 and y < 1):
                    wall[x, y, z] = PLASTER if z not in (-18, -11) else TILE if abs(x) in (3,) or y in (8, 10) else TILE_DARK if y == 9 and x % 2 else PLASTER
                elif abs(x) < 3:
                    wall[x, y, z] = SAND_CUT
    for x in range(-5, 6):
        for z in range(-18, -10):
            if (x % 2 and z in (-18, -11)) or (abs(x) == 5 and z % 2):
                trim[x, 12, z] = SAND_CUT
    for side in (-1, 1):
        for y in range(4, 10):
            cloth[side * 4, y, -19] = CLOTH
        inside[side * 3, 3, -19] = (TORCH, 4)
        dome(tile, side * 4, 13, -15, 1)
        for y in (12,):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    trim[side * 4 + dx, y, -15 + dz] = SAND_CUT
    for x in (-1, 0, 1):                                                                    # the back door and one on the west side
        for y in range(3 + (x == 0)):
            wall.pop((x, y, outer), None)
            wall.pop((-outer, y, x), None)
    for x, z in ((-13, -13), (13, -13), (-13, 13)):                                         # domes on three corners
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if max(abs(dx), abs(dz)) == 3:
                    for y in (top + 1, top + 2):
                        wall[x + dx, y, z + dz] = PLASTER if y == top + 1 else TILE if (dx + dz) % 2 else INK
                    trim.pop((x + dx, top + 1, z + dz), None)
        dome(tile, x, top + 3, z, 3)
        for y in (top + 1, top + 2):
            wall.pop((x, y, z + (3 if z < 0 else -3)), None)
    for step in range(top + 1):                                                             # a flight to the roof under each side arcade
        for z in (-14, -13):
            for side, way in ((-1, WEST), (1, EAST)):
                pass
        for x in (13, 14):
            for y in range(step):
                inside[x, y, 1 - step] = SAND_CUT
            inside[x, step, 1 - step] = (SAND_STAIR, NORTH)
            inside[-x, step, step - 1] = (SAND_STAIR, SOUTH)
            for y in range(step):
                inside[-x, y, step - 1] = SAND_CUT
            if step > 1:
                floor.pop((x, top, 1 - step), None)
                floor.pop((-x, top, step - 1), None)
            if step == top:
                floor[x, top, 1 - step - 1] = floor[-x, top, step] = SAND_CUT
    for n, x in enumerate((-9, -7, 7, 9)):                                                  # what travellers leave in the arcades
        inside[x, 0, 15] = HAY if n % 2 else JAR
        inside[x, 0, -15] = JAR if n % 2 else (58, 0)
        inside[x + 1, 0, 14] = (171, (11, 14, 1, 4)[n])
        inside[x + 1, 0, 13] = (171, (11, 14, 1, 4)[n])
    for x, z, way in ((-12, 8, 1), (-12, -8, 1), (12, -8, 2), (8, 12, 3), (-8, 12, 3), (8, -12, 4), (-8, -12, 4)):
        inside.setdefault((x, 3, z), (TORCH, {1: 1, 2: 2, 3: 3, 4: 4}[way]))
    for side in (-1, 1):                                                                    # bales and boxes in the corners of the court
        for x, y, z, block in ((10, 0, -10, HAY), (10, 1, -10, HAY), (10, 2, -10, OAK), (10, 0, -9, HAY), (10, 1, -9, OAK), (10, 0, -8, OAK), (9, 0, -10, OAK), (9, 1, -10, HAY), (8, 0, -10, HAY)):
            inside[side * x, y, z] = block
        for x, y, z in ((-10, 0, 10), (-9, 0, 10), (-8, 0, 10), (-10, 0, 9), (-10, 1, 10)):
            inside[x, y, z] = JAR if (x + z) % 2 else OAK
    parts = [wall, trim, arch, floor, inside]
    for part in parts:
        for at in [at for at in part if fallen(*at)]:
            part.pop(at)
    held, reach = set(), [at for part in parts for at in part if at[1] == 0]                  # what hangs loose at the break falls with it
    solid = {at for part in (*parts, tile) for at in part}
    while reach:
        at = reach.pop()
        if at in solid and at not in held:
            held.add(at)
            reach += [(at[0] + a, at[1] + b, at[2] + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for part in (*parts, tile):
        for at in [at for at in part if at not in held]:
            part.pop(at)
    rubble = {(x, y, z): (SAND, SAND_CUT, PLASTER)[(x * 3 + z) % 3] for x in range(8, 19) for z in range(8, 19) for y in range(2) if fallen(x, 0, z) and (x * 7 + z * 11 + y * 5) % 5 == 0 and (y == 0 or (x * 7 + z * 11) % 5 == 0)}
    return recipe("object", floor=floor, wall=wall, arch=arch, trim=trim, tile=tile, cloth=cloth, inside=inside, rubble=rubble)


def temple_front():
    """A temple cut from the red rock: six columns, a broken gable over them and a round shrine in its gap. The rock of the cliff stands behind z 3."""
    rock, column, dark = {}, {}, {}
    for x in range(-11, 12):
        for y in range(23):
            for z in range(1, 4):
                rock[x, y, z] = RED_CUT if y not in (0, 10, 11) else RED_ROCK
    for x in (-10, -6, -3, 3, 6, 10):
        for y in range(10):
            column[x, y, 0] = RED_CHISEL if y in (0, 9) else SAND_CUT
            column[x, y, -1] = RED_CHISEL if y in (0, 9) else SAND_CUT
        if abs(x) != 3:
            for y in range(13, 20):
                column[x, y, 0] = RED_CHISEL if y in (13, 19) else SAND_CUT
    for x in range(-12, 13):
        for y, reach in ((10, -1), (11, -2), (12, -1)):
            for z in range(reach, 2):
                column[x, y, z] = RED_CUT if y != 11 else (RED_STAIR, SOUTH + 4) if z == reach else RED_ROCK
        for z in range(-1, 2):
            column[x, 20, z] = RED_CUT
    for x in range(4, 12):                                                                  # the halves of the gable
        for side in (-1, 1):
            for y in range(21, 21 + (x - 2) // 2 if x < 8 else 21 + (13 - x) // 2 + 1):
                column[side * x, y, 0] = column[side * x, y, 1] = RED_CUT
    for y in range(13, 21):                                                                 # the round shrine
        for dx in range(-3, 4):
            for dz in range(-2, 2):
                if math.hypot(dx, dz) <= 2.7:
                    column[dx, y, dz + 1] = RED_CHISEL if y == 13 else SAND_CUT if abs(dx) == 2 else RED_ROCK
    for up, r in enumerate((3, 2.6, 2, 1.2)):
        for dx in range(-3, 4):
            for dz in range(-3, 3):
                if math.hypot(dx, dz) <= r:
                    column[dx, 21 + up, dz + 1] = RED_CUT
    column[0, 25, 1] = column[0, 26, 1] = GOLD
    for x in range(-1, 2):                                                                  # the way in, and two blind doors
        for y in range(7):
            for z in range(-2, 4):
                rock.pop((x, y, z), None)
    for x in (-2, 2):
        for y in range(8):
            column[x, y, 0] = RED_CHISEL if y == 7 else RED_CUT
    for x in range(-1, 2):
        column[x, 7, 0] = RED_CHISEL
    for side in (-1, 1):
        for x in (8,):
            for y in range(1, 7):
                dark[side * x, y, 1] = (159, 12)
                for dx in (-1, 1):
                    column[side * x + dx, y, 0] = RED_CUT if y < 6 else RED_CHISEL
            column[side * x, 6, 0] = RED_CHISEL
            for y in range(14, 18):
                dark[side * x, y, 1] = (159, 12)
        dark[side * 2, 4, -1] = (TORCH, 4)
        for dz in (0, -1):
            column.setdefault((side * 12, 0, dz), RED_CUT)
    return recipe("object", rock=rock, column=column, dark=dark)


def colonnade(broken=False):
    """Six columns along x with a beam on them, 21 long; the broken one has lost half of its beam and two of its columns."""
    column, beam, fallen = {}, {}, {}
    for n, x in enumerate(range(-10, 11, 4)):
        tall = (8, 8, 5, 3, 8, 8)[n] if broken else 8
        for dx in (0, 1):
            for dz in (0, 1):
                column[x + dx, 0, dz] = RED_CUT
                for y in range(1, tall):
                    column[x + dx, y, dz] = RED_CHISEL if y == 7 else SAND_CUT
    for x in range(-11, 12):
        if broken and -5 < x < 5:
            continue
        for z in (0, 1):
            beam[x, 8, z] = RED_CUT
            if x % 2:
                beam[x, 9, z] = RED_ROCK
    if broken:
        fallen = {(x, 0, 3 + dz): SAND_CUT for x in range(-3, 3) for dz in (0, 1)} | {(x, 1, 3): SAND_CUT for x in range(-2, 1)}
        fallen |= {(4, 0, 3): RED_CUT, (4, 0, 4): RED_CUT, (5, 0, 3): RED_CUT}
    return recipe("object", column=column, beam=beam, fallen=fallen)


def pavilion():
    """The great tent a team spawns in: 15 by 11, striped walls, two peaks on tall poles and rugs inside."""
    w, d = 7, 5
    cloth, linen, pole, inside = {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                along = x if abs(z) == d else z
                if z == -d and abs(x) < 3:
                    continue
                for y in range(4):
                    (cloth if (along // 2) % 2 else linen)[x, y, z] = CLOTH
            peak = max(9.5 - 1.25 * math.hypot(x - 4, z) ** .82, 9.5 - 1.25 * math.hypot(x + 4, z) ** .82)
            y = max(4, round(peak))
            low = max(4, min(max(4, round(max(9.5 - 1.25 * math.hypot(x + a - 4, z + b) ** .82, 9.5 - 1.25 * math.hypot(x + a + 4, z + b) ** .82))) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            for h in range(min(low + 1, y), y + 1):
                ((cloth if math.floor((math.atan2(z, abs(x) - 4) + math.pi) / math.tau * 12) % 2 else linen))[x, h, z] = CLOTH
    for x in range(-w - 1, w + 2):                                                          # a scalloped edge that hangs over the walls
        for z in range(-d - 1, d + 2):
            if abs(x) == w + 1 or abs(z) == d + 1:
                along = x if abs(z) == d + 1 else z
                ((cloth if (along // 2) % 2 else linen))[x, 4, z] = CLOTH
                if along % 2 == 0 and not (z < 0 and abs(x) < 3):
                    cloth[x, 3, z] = CLOTH
    for side in (-1, 1):
        for y in range(9):
            pole[side * 4, y, 0] = FENCE
        for y in range(10, 14):
            pole[side * 4, y, 0] = FENCE
        for a in range(1, 4):
            for y in (12, 13):
                if a < 3 or y == 13:
                    cloth[side * 4 + a, y, 0] = CLOTH
        for y in range(4):
            pole[side * 3, y, -d] = LOG
        inside |= {(side * 5, 0, z): (WOOD_STAIR, EAST if side > 0 else WEST) for z in (-2, -1, 1, 2)}
        inside |= {(side * 6, 0, 4): (47, 0), (side * 6, 1, 4): (47, 0), (side * 5, 0, 4): JAR, (side * 3, 3, -d + 1): (TORCH, 3)}
        inside |= {(side * x, 0, z): (171, 11 if (x + z) % 2 else 4) for x in (1, 2) for z in (-1, 0, 1)}
    inside |= {(0, 0, z): (171, 14) for z in range(-3, 4)}
    return recipe("house", linen=linen, cloth=cloth, pole=pole, inside=inside)


def camel(lying=False, load=False):
    """A camel nine long that looks toward -z: one hump under a saddle cloth, a neck that dips and rises, a tail."""
    coat, dark, cloth, pack = {}, {}, {}, {}
    y0 = 0 if lying else 4
    for z in range(1, 7):
        for x in (-1, 0, 1):
            for y in range(3):
                if not (y == 0 and z == 6) and not (y == 2 and z in (1, 6) and x):
                    coat[x, y0 + y, z] = (5, 3)
    for z, high in ((2, 1), (3, 2), (4, 2), (5, 1)):
        for y in range(high):
            coat[0, y0 + 3 + y, z] = (5, 3)
    for x in (-1, 1):
        cloth[x, y0 + 3, 3] = cloth[x, y0 + 3, 4] = CLOTH
        for z in (3, 4):
            cloth[2 * x, y0 + 2, z] = CLOTH
            if load:
                pack[2 * x, y0 + 3, z] = pack[2 * x, y0 + 1, z] = HAY if z == 3 else OAK
                pack[2 * x, y0 + 2, z] = HAY if z == 3 else OAK
    for y, z in ((1, 0), (1, -1), (2, -1), (2, -2), (3, -2), (4, -2), (5, -2)):
        coat[0, y0 + y, z] = (5, 3)
    coat[0, y0 + 5, -3] = (5, 3)                                                            # the head: a stair that slopes down to the muzzle, a slab for the crown, a button for each eye
    coat[0, y0 + 5, -4] = (136, SOUTH)
    coat[0, y0 + 6, -2] = (126, 3)
    dark[1, y0 + 5, -3], dark[-1, y0 + 5, -3] = (77, 1), (77, 2)
    dark[0, y0 + 1, 7] = (5, 3)
    dark[0, y0, 7] = (159, 12)
    if not lying:
        for x in (-1, 1):
            for z in (1, 5):
                for y in range(4):
                    dark[x, y, z] = (159, 12) if y == 0 else (5, 3)
    else:
        for x in (-2, 2):
            for z in (1, 2, 5, 6):
                dark[x, 0, z] = (5, 3)
    return recipe("object", coat=coat, dark=dark, cloth=cloth, pack=pack)


def tent(wide=3, long=6):
    """A low black tent of the desert, open at its front."""
    linen, pole, inside = {}, {}, {}
    for z in range(long):
        for x in range(-wide, wide + 1):
            y = 3 - abs(x) * 2 // 3 if abs(x) < wide else 0
            linen[x, y, z] = (35, 12) if z % 3 else (35, 15)
            if abs(x) in (wide - 1, wide):
                linen[x, max(0, y - 1), z] = (35, 12)
    for x in (-wide + 1, wide - 1):
        linen[x, 1, 0] = (35, 12)
    for y in range(3):
        pole[0, y, 0] = pole[0, y, long - 1] = FENCE
    inside |= {(x, 0, z): (171, (14, 4, 1)[(x + z) % 3]) for x in (-1, 0, 1) for z in range(1, long - 1)}
    return recipe("object", inside=inside, linen=linen, pole=pole)


def cube_house(w=3, d=3, tall=5, domed=True):
    """A house of clay plaster with a dome or a roof terrace, its beams showing."""
    wall, trim, tile, inside = {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = SAND_CUT if y == 0 else PLASTER
                if (x + z) % 2 or abs(x) == w and abs(z) == d:
                    trim[x, tall + 1, z] = SAND_CUT
                trim[x, tall, z] = SAND_CUT
            else:
                trim[x, tall, z] = SAND_CUT
    for y in range(2 + 1):
        wall.pop((0, y, -d), None)
    trim[0, 3, -d] = TILE
    for x, z in ((-w, 0), (w, 0), (0, d)):
        wall.pop((x, 2, z), None)
        wall.pop((x, 3, z), None)
        trim[x, 2, z] = FENCE
        trim[x, 3, z] = FENCE
    for x in (-w + 1, w - 1):
        trim[x, tall - 1, -d - 1] = LYING_Z
    if domed:
        dome(tile, 0, tall + 1, 0, min(w, d) - 1)
    inside |= {(-w + 1, 0, d - 1): JAR, (w - 1, 0, d - 1): (58, 0), (w - 1, 0, d - 2): HAY, (-w + 1, 0, 0): (171, 11), (0, 0, 0): (171, 11), (-1, 3, -d + 1): (TORCH, 3)}
    return recipe("house", wall=wall, trim=trim, tile=tile, inside=inside)


def natural_arch(half=14, rise=11, thick=3.1):
    """A bow of rock along x that wind has cut, wider at its feet, flat enough on top to walk."""
    rock = {}
    strata = ((179, 0), (179, 0), (24, 0), (172, 0), (179, 2), (159, 1))
    for x in range(-half - 5, half + 6):
        for y in range(-3, rise + 5):
            for z in range(-6, 7):
                a = math.atan2(max(y, 0) / rise, x / half)
                cx, cy = half * math.cos(a), rise * math.sin(a)
                far = math.hypot(x - cx, (y - cy) * 1.05)
                foot = thick * (1 + .75 * max(0, 1 - y / rise) ** 1.5)
                bump = .5 * math.sin(x * .9 + y * .7) + .4 * math.sin(z * 1.3 + y * .5)
                if math.hypot(far, z * 1.05) <= foot + bump * .6:
                    rock[x, y, z] = strata[(y + round(.8 * math.sin(x * .3))) % 6]
    return recipe("object", rock=rock)


def well():
    """The well in the oasis: a wheel of jars over a shaft."""
    ring = {(x, 0, z): SAND_CUT for x in (-1, 0, 1) for z in (-1, 0, 1) if (x, z) != (0, 0)}
    post = {(x, y, 0): LOG for x in (-2, 2) for y in range(4)} | {(x, 4, 0): LYING_X for x in range(-2, 3)} | {(0, y, 0): FENCE for y in (1, 2, 3)}
    return recipe("object", ring=ring, post=post, jar={(0, 0, 0): (118, 3), (3, 0, 0): JAR, (3, 0, 1): JAR})


def jars():
    return recipe("object", jar={(0, 0, 0): JAR, (1, 0, 0): (159, 1), (0, 0, 1): (159, 1), (0, 1, 0): (44, 1), (2, 0, 1): HAY, (2, 0, 0): OAK, (1, 0, 1): OAK, (1, 1, 1): (171, 11)})


def rugs(long=7):
    """Rugs hung out to sell."""
    post = {(x, y, 0): FENCE for x in (0, long) for y in range(3)} | {(x, 3, 0): (126, 1) for x in range(long + 1)}
    rug = {(x, y, 0): (35, (14, 4, 11, 1, 9, 14)[x - 1] if y == 2 else (4, 11, 14, 11, 4, 1)[x - 1]) for x in range(1, long) for y in (1, 2) if x % 3}
    return recipe("object", post=post, rug=rug)


def lamp():
    return recipe("object", post={(0, 0, 0): SAND_CUT, (0, 1, 0): (188, 0), (0, 2, 0): (188, 0), (0, 3, 0): (TORCH, 5)})


GREEN, BLOOM = (159, 13), (171, 6)


def saguaro(tall=8, arms=((1, 3, 3), (-1, 4, 2)), along="x"):
    """A tall cactus with bent arms: each arm is a side, the height it leaves the trunk at and how far it climbs."""
    stem = {(0, y, 0): GREEN for y in range(tall)}
    flower = {(0, tall, 0): BLOOM}
    for side, start, climb in arms:
        for out, up in ((1, 0), (2, 0), *((2, k) for k in range(1, climb + 1))):
            stem[(side * out, start + up, 0) if along == "x" else (0, start + up, side * out)] = GREEN
        flower[(side * 2, start + climb + 1, 0) if along == "x" else (0, start + climb + 1, side * 2)] = BLOOM
    return recipe("object", stem=stem, flower=flower)


def barrel():
    """Three round cacti in a cluster, the largest three wide."""
    GREEN = (159, 5)
    stem = {(x, y, z): GREEN for x in (-1, 0, 1) for z in (-1, 0, 1) for y in range(3) if not (x and z) or y == 1} | {(3, 0, 0): GREEN, (3, 1, 0): GREEN, (2, 0, 2): GREEN}
    return recipe("object", stem=stem, flower={(0, 3, 0): (171, 4), (3, 2, 0): (171, 4), (2, 1, 2): (171, 4)})


def pear():
    """A cactus of flat round pads, one grown out of another."""
    pads = ("..xx......", ".xxxx..xx.", ".xxxx.xxxx", "..xx..xxxx", "...xxxxxx.", "...xxxx...", "...xxxx...", "....xx....")
    stem = {(x - 5, len(pads) - 1 - row, 0): (159, 5) for row, line in enumerate(pads) for x, mark in enumerate(line) if mark == "x"}
    return recipe("object", stem=stem, flower={(-3, 8, 0): (171, 14), (-4, 7, 0): (171, 14), (2, 7, 0): (171, 14), (4, 6, 0): (171, 14)})


def bones():
    """The ribs of something large that died in the sand."""
    bone = {(0, 0, z): PLASTER for z in range(11)} | {(0, 1, 0): PLASTER, (0, 1, -1): PLASTER, (0, 0, -1): PLASTER, (-1, 0, -1): PLASTER, (1, 0, -1): PLASTER, (0, 0, -2): PLASTER}
    for z in (2, 4, 6, 8):
        reach = 3 if z in (4, 6) else 2
        for side in (-1, 1):
            for x in range(1, reach + 1):
                bone[side * x, 0, z] = PLASTER
            for y in range(1, reach + 1):
                bone[side * reach, y, z] = PLASTER
            bone[side * (reach - 1), reach, z] = (156, EAST if side < 0 else WEST)
    return recipe("object", bone=bone)


def carpet():
    """Where those who watch stand: a flying carpet 13 by 21 with a fringe, cushions and a tea table. Its y 0 is the carpet."""
    weave, cushion = {}, {}
    for x in range(-6, 7):
        for z in range(-10, 11):
            wave = round(.9 * math.sin(z * .45)) if abs(z) > 6 else 0
            rim = min(6 - abs(x), 10 - abs(z))
            block = (35, 4) if rim == 0 else (35, 11) if rim < 3 and rim != 1 else (35, 14) if rim == 1 else (35, 4) if (abs(x) + abs(z)) % 6 == 0 else (35, 9) if (abs(x) + abs(z)) % 6 == 3 else (35, 14)
            weave[x, wave, z] = block
            if abs(z) > 6:
                weave[x, wave - 1, z] = block
    for x in (-5, -2, 2, 5):
        for z in (-11, 11):
            weave[x, round(.9 * math.sin((10 if z > 0 else -10) * .45)), z] = (35, 4)
    for x, z in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        cushion[x, 1, z] = (44, 1)
        cushion[x, 1, z + (1 if z < 0 else -1)] = (171, 14)
    cushion |= {(0, 1, 0): (188, 0), (0, 2, 0): (171, 0), (-5, 1, 0): JAR, (5, 1, 0): JAR, (-5, 2, 0): (TORCH, 5), (5, 2, 0): (TORCH, 5)}
    return recipe("object", weave=weave, cushion=cushion)


ALL = {"caravanserai": caravanserai(), "temple-front": temple_front(), "pavilion": pavilion(), "colonnade": colonnade(), "colonnade-broken": colonnade(True), "camel": camel(), "camel-loaded": camel(load=True), "camel-lying": camel(True), "tent": tent(),
       "cube-house": cube_house(), "cube-long": cube_house(4, 3, 5, False), "cube-tall": cube_house(3, 3, 8), "natural-arch": natural_arch(), "well": well(), "jars": jars(), "rugs": rugs(), "lamp": lamp(),
       "bones": bones(), "saguaro": saguaro(), "saguaro-tall": saguaro(10, ((1, 5, 3), (-1, 3, 4)), "z"), "saguaro-young": saguaro(5, ((1, 2, 1),)), "barrel": barrel(), "pear": pear(), "carpet": carpet()}
