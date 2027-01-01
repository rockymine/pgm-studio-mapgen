"""What Quicklime builds block by block: bottle kilns, the burners' houses, the great bridge, the crystals and what lies about a plaster works.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a
paint rule of the spec."""
import math

BRICK, BRICK_SLAB, STONE, COBBLE, WALL, CLAY = (45, 0), (44, 4), (98, 0), (4, 0), (139, 0), (172, 0)
WHITE, SMOOTH, PILLAR, GLASS, PALE = (155, 0), (43, 7), (155, 2), (95, 0), (35, 0)
GLOW, HOT, SOOT, COAL, COPPER = (159, 1), (159, 4), (159, 15), (173, 0), (172, 0)
SPRUCE, DARK, LOG, LYING_X, LYING_Z, FENCE = (5, 1), (5, 5), (17, 1), (17, 5), (17, 9), (188, 0)
CLOTH, TORCH, HAY, SAND, PANE = (35, 0), 50, (170, 0), (24, 2), (160, 1)
CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"  # the heads over the signs
STONE_STAIR, WHITE_STAIR, WHITE_SLAB, STONE_SLAB = 109, 156, (44, 7), (44, 5)
BRICK_STAIR, DARK_STAIR, SPRUCE_STAIR = 108, 164, 134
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


def toward(dx, dz):
    """The way a stair climbs that stands at dx, dz and leans on the middle."""
    return (EAST if dx < 0 else WEST) if abs(dx) >= abs(dz) else (SOUTH if dz < 0 else NORTH)


def plume(into, x, y, z, tall, wide=1.4, lean=1):
    """Smoke that widens and drifts as it rises, thin at its end."""
    for up in range(tall):
        r = wide * (.7 + up / tall * .9)
        cx, cz = x + lean * up * .35 + .6 * math.sin(up * .7), z + .8 * math.sin(up * .5)
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if math.hypot(dx, dz) <= r and (up < tall * .6 or (dx * 3 + dz * 5 + up) % 3):
                    into[round(cx) + dx, y + up, round(cz) + dz] = (95, 7) if up < 3 else (95, 8) if up < tall * .55 else (95, 0)


def kiln(tall=17, r0=5.4):
    """A bottle kiln: a brick bottle rounded off with stairs, two dark hoops, a hooded mouth on three sides with its fire behind it, soot and smoke at its neck."""
    shell, hoop, fire, ease, smoke, trim = {}, {}, {}, {}, {}, {}
    radius = lambda y: r0 - .3 * abs(y - 3) / 3 if y / tall < .35 else r0 * (1 - (y / tall - .35) * 1.25) if y / tall < .8 else r0 * .42
    span = range(-math.ceil(r0) - 1, math.ceil(r0) + 2)
    for y in range(tall):
        ring(shell, 0, y, 0, radius(y), STONE if y == 0 else SOOT if y > tall - 3 else BRICK, 1.5)
        for dx in span:
            for dz in span:
                far = math.hypot(dx, dz)
                if y and radius(y) + .3 < far <= radius(y - 1) + .3:                        # where the wall steps in, a stair leans on it
                    ease[dx, y, dz] = (BRICK_STAIR, toward(dx, dz))
    for y in (5, 9):
        ring(hoop, 0, y, 0, radius(y) + .1, SOOT, .9)
    ring(trim, 0, tall, 0, radius(tall - 1), STONE_SLAB, .9)
    R = round(r0)
    for dx, dz in ((1, 0), (-1, 0), (0, -1)):
        for a in (-1, 0, 1):
            for y in range(3 if a else 4):
                for deep in (0, 1, 2):
                    x, z = dx * (R - deep) + dz * a, dz * (R - deep) + dx * a
                    if deep == 0:
                        shell[x, y, z] = STONE
                    if y < 3 and a == 0 and deep == 0:
                        shell.pop((x, y, z), None)
                    elif a == 0 and deep:
                        shell.pop((x, y, z), None)
                        if y < 3 and deep == 1:
                            fire[x, y, z] = HOT if y == 1 else GLOW
            trim[dx * (R + 1) + dz * a, 3, dz * (R + 1) + dx * a] = (STONE_STAIR, toward(dx, dz) + 4) if a else STONE_SLAB   # the hood over the mouth
            if a:
                trim[dx * (R + 1) + dz * a, 0, dz * (R + 1) + dx * a] = (STONE_STAIR, toward(dx, dz))
    for x in range(-2, 3):
        for z in range(-2, 3):
            if abs(x) + abs(z) < 4:
                fire[x, 0, z] = GLOW if (x + z) % 2 else HOT
                fire[x, 1, z] = HOT if (x + z) % 2 else GLOW
    plume(smoke, 0, tall - 1, 0, 12, 1.3)
    ease = {at: block for at, block in ease.items() if at not in shell}
    return recipe("object", smoke=smoke, ease=ease, shell=shell, hoop=hoop, fire=fire, trim=trim)


def frame(w, d, tall, posts, wall_block=BRICK, gate=1):
    """Brick walls between log posts, a gate `2 gate + 1` wide in front."""
    wall, post = {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(tall):
                    wall[x, y, z] = STONE if y == 0 else wall_block
                wall[x, tall, z] = LYING_X if abs(z) == d else LYING_Z
                if (abs(x) == w and abs(z) == d) or (abs(z) == d and x in posts) or (abs(x) == w and z in posts):
                    post |= {(x, y, z): LOG for y in range(tall + 1)}
    for x in range(-gate, gate + 1):
        for y in range(3):
            wall.pop((x, y, -d), None)
            post.pop((x, y, -d), None)
    for x in (-gate - 1, gate + 1):
        post |= {(x, y, -d): LOG for y in range(4)}
    post |= {(x, 3, -d): LYING_X for x in range(-gate, gate + 1)}
    return wall, post


def gable_roof(w, d, base, stair=DARK_STAIR, plank=DARK, over=1):
    """A pitched roof with its ridge along z, one block out all round, and gables of planks under it."""
    roof, gable = {}, {}
    for z in range(-d - over, d + over + 1):
        for x in range(-w - over, w + over + 1):
            y = base + w + over - abs(x)
            if x == 0:
                roof[x, y - 1, z], roof[x, y, z] = plank, (126, 5)
            else:
                roof[x, y - 1, z] = (stair, EAST if x < 0 else WEST)
                if abs(z) == d + over and abs(x) < w + over:
                    roof[x, y - 2, z] = (stair, (WEST if x < 0 else EAST) + 4)
    for z in (-d, d):
        for x in range(-w + 1, w):
            for y in range(base, base + w - abs(x)):
                gable[x, y, z] = SPRUCE
    return roof, gable


def burners_hall():
    """The hall a team spawns in, 13 by 13: brick between spruce posts, a high dark roof, bunks, a table and a hearth."""
    w, d = 6, 6
    wall, post = frame(w, d, 4, (-3, 3))
    roof, gable = gable_roof(w, d, 5)
    glass, inside, cloth = {}, {}, {}
    for z in (-5, -4, -2, -1, 1, 2, 4, 5):
        if z not in (-5, 5):
            glass |= {(x, y, z): PANE for x in (-w, w) for y in (1, 2)}
    for x in (-3, 3):
        for y in (1, 2):
            cloth[x, y, -d - 1] = CLOTH
    for z in (-3, 3):
        inside |= {(x, 5, z): LYING_X for x in range(-w + 1, w)}
    for z in (0, 2, 4):
        inside |= {(-5, 0, z): (35, 14), (-4, 0, z): (35, 0)}
    inside |= {(3, 0, z): SPRUCE for z in (0, 1, 2)} | {(4, 0, z): (SPRUCE_STAIR, EAST) for z in (0, 2)} | {(2, 0, 1): (SPRUCE_STAIR, WEST)}
    inside |= {(x, y, 5): BRICK for x in (-1, 0, 1) for y in range(3)} | {(0, 0, 5): (61, 2)} | {(0, y, 5): COBBLE for y in range(3, 13)} | {(0, 13, 5): WALL}
    inside |= {(-2, 2, 5): (TORCH, 4), (2, 2, 5): (TORCH, 4)}
    return recipe("house", wall=wall, gable=gable, roof=roof, post=post, glass=glass, inside=inside, cloth=cloth)


def house(w=3, d=4, tall=4):
    """A burner's house: brick below, spruce above the beam, a cobble chimney."""
    wall, post = frame(w, d, tall, (0,) if d > 4 else (), gate=0)
    roof, gable = gable_roof(w, d, tall + 1)
    glass = {(x, y, z): PANE for x in (-w, w) for z in (-2, 2) for y in (1, 2)}
    inside = {(-w + 1, 0, d - 1): (35, 14), (-w + 1, 0, d - 2): (35, 0), (w - 1, 0, 0): (58, 0), (w - 1, 0, d - 1): (47, 0), (w - 1, 1, d - 1): (TORCH, 5)}
    inside |= {(0, y, d - 1): COBBLE for y in range(1, tall + w + 3)} | {(0, 0, d - 1): (61, 2), (0, tall + w + 3, d - 1): WALL}
    return recipe("object", wall=wall, gable=gable, roof=roof, post=post, glass=glass, inside=inside)


def mixing_shed():
    """An open shed on posts over three vats of plaster, with sacks and a paddle on a shaft."""
    post, roof, vat, shaft = {}, {}, {}, {}
    for x in (-6, -2, 2, 6):
        for z in (-3, 3):
            post |= {(x, y, z): LOG for y in range(4)}
    post |= {(x, 4, z): LYING_X for x in range(-6, 7) for z in (-3, 3)}
    for x in range(-7, 8):
        for z in range(-4, 5):
            y = 5 + 4 - abs(z)
            roof[x, y - 1 if z else y, z] = (DARK_STAIR, SOUTH if z < 0 else NORTH) if z else (126, 5)
            if z == 0:
                roof[x, y - 1, z] = DARK
    for x in (-6, 6):
        for z in range(-2, 3):
            for y in range(5, 8 - abs(z)):
                roof[x, y, z] = SPRUCE
    for c in (-4, 0, 4):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                vat[c + a, 0, b] = COBBLE if a or b else WHITE
        vat[c, 1, 0] = FENCE
        shaft |= {(c, y, 0): FENCE for y in (2, 3)}
    shaft |= {(x, 4, 0): LYING_X for x in range(-6, 7)}
    shaft |= {(x, 4, z): LYING_Z for x in (-6, 6) for z in (-2, -1, 1, 2)}
    return recipe("object", post=post, roof=roof, vat=vat, shaft=shaft)


def rack():
    """Slabs of plaster drying on a frame."""
    frame_, slab = {}, {}
    for x in range(0, 9, 4):
        for z in (0, 2):
            frame_ |= {(x, y, z): LOG if y < 3 else SPRUCE for y in range(4)}
    for y in (1, 3):
        for x in range(9):
            if x % 4:
                slab[x, y, 1] = WHITE if (x + y) % 3 else (24, 2)
                frame_[x, y, 0] = frame_[x, y, 2] = SPRUCE if y == 1 else (126, 1)
        for x in (0, 4, 8):
            frame_[x, y, 1] = SPRUCE
    return recipe("object", frame=frame_, slab=slab)


def cart():
    """A cart of raw gypsum on two high wheels, its shafts on the ground."""
    bed, wheel, load = {}, {}, {}
    for x in (-1, 0, 1):
        for z in range(-2, 3):
            bed[x, 1, z] = SPRUCE
    for side in (-2, 2):
        wheel |= {(side, y, z): DARK for y, z in ((0, 0), (1, -1), (1, 1), (2, 0))} | {(side, 1, 0): LYING_X}
    bed |= {(x, 1, z): SPRUCE for x in (-1, 1) for z in (-3, -4)} | {(x, 0, -4): SPRUCE for x in (-1, 1)}
    bed |= {(x, 2, 2): (126, 1) for x in (-1, 0, 1)}
    load |= {(x, 2, z): WHITE for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(0, 3, 0): WHITE, (0, 3, 1): SAND, (-1, 3, 0): WHITE}
    return recipe("object", bed=bed, wheel=wheel, load=load)


def crystal(beams):
    """Blades of gypsum out of one foot. A beam states its lean in x and z, its length and its thickness."""
    out = {}
    for n, (lx, lz, long, thick) in enumerate(beams):
        last = (0, 0, 0)
        for step in range(long * 2):
            t = step / 2
            x, z, y = lx * t, lz * t, t * math.sqrt(max(.1, 1 - lx * lx - lz * lz))
            here = (round(x), round(y), round(z))
            for corner in ((here[0], last[1], last[2]), (here[0], last[1], here[2])):       # a step to the side is taken before the step up
                for a in range(thick):
                    for b in range(thick):
                        out.setdefault((corner[0] + a, corner[1], corner[2] + b), GLASS if t > long * .72 else WHITE)
            last = here
            for a in range(thick):
                for b in range(thick):
                    block = GLASS if t > long * .72 else SMOOTH if (n + a + b) % 2 else WHITE
                    out[round(x) + a, round(y), round(z) + b] = block
    keep = {}
    for (x, y, z), block in out.items():                                                    # nothing loose: a block needs a neighbour by face
        if any((x + a, y + b, z + c) in out for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            keep[x, y, z] = block
    return recipe("object", blades=keep)


def great_bridge(span=26):
    """The bridge over the fire: three brick arches on stone piers, five wide, parapets with lamps. It runs along x, y 0 is the deck."""
    deck, pier, arch, rail = {}, {}, {}, {}
    half = span // 2
    for x in range(-half, half + 1):
        for z in range(-2, 3):
            deck[x, 0, z] = STONE if abs(z) == 2 else BRICK if x % 4 == 0 else CLAY
        for z in (-3, 3):
            deck[x, 0, z] = STONE
            rail[x, 1, z] = STONE if x % 5 == 0 else WALL
        near = min(abs(x - c) for c in (-4, 4))
        drop = 1 + (4 if near < 2 else 2 if near < 3 else 1 if near < 4 else 0)
        for y in range(1, drop + 1):
            for z in range(-2, 3):
                arch[x, -y, z] = BRICK
    for c in (-4, 4):
        for a in (-1, 0, 1):
            for z in range(-2, 3):
                for y in range(5, 17):
                    pier[c + a, -y, z] = STONE if y < 13 else COAL
    for x in range(-half, half + 1, 5):
        for z in (-3, 3):
            if x % 10 == 0 and abs(x) < half:
                rail |= {(x, 2, z): FENCE, (x, 3, z): BRICK, (x, 4, z): (TORCH, 5)}
    return recipe("bridge", pier=pier, arch=arch, deck=deck, rail=rail)


def crane():
    """A swinging crane at the edge of the gorge: a stepped foot, a braced mast, a boom of two beams, a round counterweight and a block of gypsum on its chain."""
    foot = {(x, 0, z): STONE for x in (-1, 0, 1) for z in (-1, 0, 1)}
    foot |= {(x, 0, z): (STONE_STAIR, toward(x, z)) for x in range(-2, 3) for z in range(-2, 3) if max(abs(x), abs(z)) == 2 and abs(x) + abs(z) < 4}
    post = {(0, y, 0): LOG for y in range(1, 13)}
    post |= {(x, 1, z): (SPRUCE_STAIR, toward(x, z)) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    boom = {(x, 11, z): LYING_X for x in range(-6, 11) for z in (-1, 1)} | {(x, 11, 0): SPRUCE for x in (-6, -3, 3, 6, 10)} | {(0, 11, z): LYING_Z for z in (-1, 1)}
    boom |= {(n + 1, 7 + n, 0): (SPRUCE_STAIR, EAST + 4) for n in range(4)} | {(-n - 1, 7 + n, 0): (SPRUCE_STAIR, WEST + 4) for n in range(4)}
    boom |= {(n + 1, 12 - (n > 5) * 0, 0): FENCE for n in range(0)} | {(0, 13, 0): (126, 1)}
    weight = {}
    for y in range(4):                                                                      # a drum of stone hung under the short arm
        for x in range(-7, -3):
            for z in range(-2, 2):
                corner = x in (-7, -4) and z in (-2, 1)
                edge = x in (-7, -4) or z in (-2, 1)
                if corner:
                    continue
                if edge and y in (0, 3):
                    weight[x, 7 + y, z] = (STONE_STAIR, toward(x + 5.5, z + .5) + (4 if y == 0 else 0))
                else:
                    weight[x, 7 + y, z] = STONE if edge else COBBLE
    chain = {(9, y, 0): (101, 0) for y in range(5, 11)}
    load = {(x, y, z): WHITE for x in (8, 9, 10) for y in (2, 3) for z in (-1, 0, 1)} | {(x, 4, z): WHITE_SLAB for x in (8, 10) for z in (-1, 0, 1)} | {(9, 4, z): SPRUCE for z in (-1, 0, 1)}
    return recipe("object", foot=foot, load=load, boom=boom, post=post, chain=chain, weight=weight)


def trestle(at, z0, z1, deck, ground):
    """The charging bridge: stone goes on it from the mesa to the shoulder of the tall kiln. Its bents stand on the ground, whose top course `ground` answers."""
    plank, beam, leg, rail, load = {}, {}, {}, {}, {}
    for z in range(z0, z1 + 1):
        for x in range(-2, 3):
            plank[at + x, deck, z] = DARK if abs(x) == 1 else SPRUCE
        beam[at - 2, deck - 1, z] = beam[at + 2, deck - 1, z] = LYING_Z
        if (z - z0) % 4 == 0:
            for x in (-3, 3):
                rail |= {(at + x, deck, z): SPRUCE, (at + x, deck + 1, z): FENCE}
        rail[at - 3, deck + 1, z] = rail[at + 3, deck + 1, z] = FENCE
        for x in (-3, 3):
            rail.setdefault((at + x, deck, z), (126, 9))
    for z in range(z0 + 7, z1, 8):
        low = [ground(at + side * 3, z) for side in (-1, 1)]
        mid = (deck + max(low)) // 2
        for side, foot in zip((-1, 1), low):                                                # a leg steps out by one at the tie beam
            leg |= {(at + side * 2, y, z): LOG for y in range(mid + 1, deck - 1)} | {(at + side * 3, y, z): LOG for y in range(foot + 1, mid)}
        beam |= {(at + x, deck - 1, z): LYING_X for x in range(-2, 3)} | {(at + x, mid, z): LYING_X for x in range(-3, 4)}
        for n, x in enumerate((-1, 0, 1)):
            leg[at + x, mid + 1 + n, z] = (SPRUCE_STAIR, EAST)
    for z in (z0 + 14, z0 + 20, z0 + 38):                                                   # trucks of stone on the way
        for x in (-1, 0, 1):
            for dz in range(4):
                load[at + x, deck + 1, z + dz] = (173, 0) if dz in (0, 3) and x else (SPRUCE_STAIR, (SOUTH if dz == 0 else NORTH) + 4) if dz in (0, 3) else (126, 13)
                load[at + x, deck + 2, z + dz] = SPRUCE if x or dz in (0, 3) else WHITE
        load |= {(at, deck + 3, z + 1): WHITE, (at, deck + 3, z + 2): WHITE_SLAB}
    return recipe("bridge", **{name: {(x, y - 1, z): block for (x, y, z), block in part.items()} for name, part in (("leg", leg), ("beam", beam), ("plank", plank), ("rail", rail), ("load", load))})


def lit(beams):
    """A crystal for a dark hall, with light in its feet and in its blades."""
    built = crystal(beams)
    rows = []
    for part in built["parts"]:
        for x, y, z, *block in part["blocks"]:
            rows.append([x, y, z, *((169, 0) if (x * 3 + y * 5 + z * 7) % 9 == 0 else tuple(block))])
    return Recipe("object", [{"name": "blades", "blocks": rows}])


def blocks(kind=0):
    """Sawn blocks of gypsum, or sacks of plaster under a sheet."""
    if kind:
        return recipe("object", sacks={(x, 0, z): PALE for x in range(3) for z in range(2)} | {(x, 1, 0): PALE for x in range(2)} | {(3, 0, 0): SPRUCE, (3, 1, 0): SPRUCE, (3, 0, 1): HAY})
    return recipe("object", stack={(x, y, z): WHITE for x in range(4) for y in range(2) for z in range(2)} | {(x, 2, z): SMOOTH for x in (0, 1) for z in (0, 1)} | {(x, 0, 2): SAND for x in (0, 1)})


def lamp():
    return recipe("object", post={(0, 0, 0): STONE, (0, 1, 0): FENCE, (0, 2, 0): FENCE, (0, 3, 0): BRICK}, light={(0, 4, 0): (TORCH, 5)})


def wood_stack():
    """Cordwood for the kilns."""
    return recipe("object", wood={(x, y, z): LYING_Z for x in range(5) for y in range(3) for z in (0, 1) if y < 2 or 0 < x < 4}, post={(x, y, 0): SPRUCE for x in (-1, 5) for y in range(3)})


def flight(wide=9, drop=3):
    """A stair of brick between two cheeks that comes down from a terrace toward -z. y 0 is its lowest step and z 0 the step at the top."""
    step, cheek = {}, {}
    half = wide // 2
    for n in range(drop):
        for x in range(-half, half + 1):
            step[x, drop - 1 - n, -n] = (BRICK_STAIR, SOUTH)
            step |= {(x, y, -n): BRICK for y in range(drop - 1 - n)}
        for x in (-half - 1, half + 1):
            cheek |= {(x, y, -n): BRICK for y in range(drop - n)} | {(x, drop - n, -n): STONE_SLAB}
    for x in (-half - 1, half + 1):
        cheek |= {(x, y, 0): STONE for y in range(drop + 1)} | {(x, drop + 1, 0): FENCE, (x, drop + 2, 0): (89, 0), (x, drop + 3, 0): STONE_SLAB}
    return recipe("bridge", step=step, cheek=cheek)


def parapet(edge, gaps):
    """A low wall along the rim of a terrace, with a pier every fifth block. `edge` is a row of blocks, `gaps` the ones left out."""
    wall = {}
    for n, (x, z) in enumerate(edge):
        if (x, z) in gaps:
            continue
        if n % 5 == 0 or any((x + a, z + b) in gaps for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            wall |= {(x, 0, z): BRICK, (x, 1, z): STONE_SLAB}
        else:
            wall[x, 0, z] = WALL
    return recipe("object", wall=wall)


def dais():
    """The place of the monument: two round steps of stone about a floor of brick and white, and four lamps."""
    step, floor, lamp_ = {}, {}, {}
    for x in range(-10, 11):
        for z in range(-10, 11):
            far = math.hypot(x, z)
            if far <= 6.4:
                floor[x, 1, z] = STONE if far > 5.4 else BRICK if far > 4.4 else WHITE if far > 1.5 else SMOOTH
                floor[x, 0, z] = STONE
            elif far <= 7.4:
                step[x, 1, z], step[x, 0, z] = (STONE_STAIR, toward(x, z)), STONE
            elif far <= 8.4:
                step[x, 0, z] = STONE
            elif far <= 9.4:
                step[x, 0, z] = (STONE_STAIR, toward(x, z))
    for x, z in ((4, 4), (-4, 4), (4, -4), (-4, -4)):
        lamp_ |= {(x, 2, z): STONE, (x, 3, z): WALL, (x, 4, z): WALL, (x, 5, z): (89, 0), (x, 6, z): STONE_SLAB}
    return recipe("bridge", step=step, floor=floor, lamp=lamp_)


def limelight():
    """The monument: a glowing lump of quicklime, a cube of gold three wide without its corners."""
    return recipe("monument", body={(x, y, z): (41, 0) for x in (-1, 0, 1) for y in range(3) for z in (-1, 0, 1) if not (x and z and y != 1)})


def flame():
    """The marker over the monument: a drop of fire in the team's colour, white at its heart."""
    cloth, heart = {}, {}
    for y, reach in enumerate((.5, 1.5, 2.3, 2.3, 1.8, 1.2, .8, .3, .3)):
        for x in range(-2, 3):
            for z in range(-2, 3):
                if math.hypot(x, z) <= reach:
                    (heart if y in (2, 3) and abs(x) + abs(z) == 2 and x * z == 0 else cloth)[x, y, z] = CLOTH
    return recipe("object", cloth=cloth, heart={at: WHITE for at in heart})


def spawn_pad():
    """Cloth round a light, in the team's colour."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z}, light={(0, 0, 0): (138, 0)})


def drift():
    """The floating shelf of those who watch, about the block they stand on: worn white rock in beds, a grove of crystals at its back, a loaded cart and a crate of blocks."""
    rock, top, thing, scrub = {}, {}, {}, {}
    beds = lambda y: WHITE if y < 3 else (159, 0) if y < 5 else CLAY if y < 6 else (159, 12) if y < 9 else SOOT if y % 3 else GLOW
    high = lambda x, z: max(0, round(3.4 * math.exp(-((x + 8) ** 2 + (z - 8) ** 2) / 30) + 2.6 * math.exp(-((x - 9) ** 2 + (z - 9) ** 2) / 22)))
    ground = {}
    for x in range(-18, 19):
        for z in range(-11, 19):
            dx, dz = x, z - 3
            way = math.atan2(dz, dx)
            far = math.hypot(dx / 15, dz / 11) + .07 * math.sin(3 * way + 1) + .04 * math.sin(7 * way)
            if far <= 1:
                ground[x, z] = high(x, z)
                for y in range(-round(15 * (1 - far) ** .7) - 1, ground[x, z] + 1):
                    rock[x, y, z] = beds(-y)
                if (x * 5 + z * 3) % 11 < 2 and y > 0:
                    rock[x, y, z] = (159, 0)
    def put(made_, ax, az, turn=False):
        for part in made_["parts"]:
            for x, y, z, *block in part["blocks"]:
                at = (ax + (z if turn else x), az + (x if turn else z))
                if at in ground or y > 3:
                    thing[at[0], y + 1 + ground.get((ax, az), 0), at[1]] = tuple(block)
    put(crystal(((.4, .2, 13, 3), (-.35, .3, 9, 2), (.1, -.5, 7, 2), (-.5, -.2, 6, 1))), 7, 9)
    put(crystal(((-.4, .15, 10, 2), (.35, .35, 7, 2), (-.1, -.5, 5, 1))), -8, 8)
    put(crystal(((.55, .1, 5, 1), (-.4, .4, 4, 1))), -11, 0)
    put(cart(), 10, 0)
    put(blocks(), -5, 11)
    for x, z in ground:
        if (x, ground[x, z] + 1, z) not in thing and math.hypot(x, z) > 4 and not (z < 0 and abs(x) < 6) and (x * 7919 + z * 104729) % 19 == 0:
            scrub[x, ground[x, z] + 1, z] = (32, 0)
            rock[x, ground[x, z], z] = (12, 0)
            rock[x, ground[x, z] - 1, z] = SAND
    for x in (-2, 0, 2):
        pass
    top |= {(x, 0, z): BRICK if (x + z) % 2 else STONE for x in (-1, 0, 1) for z in (-1, 0, 1)}
    top[0, 0, 0] = WHITE
    built = recipe("object", rock=rock, top=top, thing=thing, scrub=scrub)
    heads = [(-3, 2, -5), (2, 2, -5)]
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 180} for at in heads]})
    return built


ALL = {"kiln": kiln(), "kiln-tall": kiln(21, 5.9), "kiln-low": kiln(13, 4.4), "hall": burners_hall(), "house": house(), "house-long": house(3, 6), "house-high": house(3, 4, 6), "shed": mixing_shed(), "rack": rack(), "cart": cart(),
       "crystal": crystal(((.5, .15, 12, 2), (-.4, .35, 9, 2), (.05, -.45, 8, 2), (-.55, -.3, 6, 1))), "crystal-tall": crystal(((.35, -.1, 17, 3), (-.45, .3, 11, 2), (.2, .55, 8, 2))), "crystal-low": crystal(((.6, .1, 7, 2), (-.3, -.5, 5, 1))),
       "crystal-cave": lit(((.55, .15, 11, 2), (-.5, .3, 8, 2), (.1, -.6, 7, 1))), "bridge": great_bridge(), "crane": crane(), "blocks": blocks(), "sacks": blocks(1), "lamp": lamp(), "cordwood": wood_stack(), "flight-wide": flight(), "flight": flight(5), "dais": dais(), "limelight": limelight(), "flame": flame(), "spawn-pad": spawn_pad(), "drift": drift()}
