"""What Quicklime builds block by block: bottle kilns, the burners' houses, the great bridge, the crystals and what lies about a plaster works.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a
paint rule of the spec."""
import math

BRICK, BRICK_SLAB, STONE, COBBLE, WALL, CLAY = (45, 0), (44, 4), (98, 0), (4, 0), (139, 0), (172, 0)
WHITE, SMOOTH, PILLAR, GLASS, PALE = (155, 0), (43, 7), (155, 2), (95, 0), (35, 0)
GLOW, HOT, SOOT, COAL, COPPER = (159, 1), (159, 4), (159, 15), (173, 0), (172, 0)
SPRUCE, DARK, LOG, LYING_X, LYING_Z, FENCE = (5, 1), (5, 5), (17, 1), (17, 5), (17, 9), (188, 0)
CLOTH, TORCH, HAY, SAND, PANE = (35, 0), 50, (170, 0), (24, 2), (160, 1)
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


def kiln(tall=17, r0=5.4):
    """A bottle kiln: a brick bottle with iron-dark hoops, its fire seen through four mouths, soot at its neck."""
    shell, hoop, fire = {}, {}, {}
    for y in range(tall):
        t = y / tall
        r = r0 - .3 * abs(y - 3) / 3 if t < .35 else r0 * (1 - (t - .35) * 1.25) if t < .8 else r0 * .42
        ring(shell, 0, y, 0, r, STONE if y == 0 else SOOT if y > tall - 3 else BRICK, 1.5)
        if y in (5, 9):
            ring(hoop, 0, y, 0, r + .1, SOOT, .9)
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
    for x in range(-2, 3):
        for z in range(-2, 3):
            if abs(x) + abs(z) < 4:
                fire[x, 0, z] = GLOW if (x + z) % 2 else HOT
                fire[x, 1, z] = HOT if (x + z) % 2 else GLOW
    return recipe("object", shell=shell, hoop=hoop, fire=fire)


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


def great_bridge(span=22):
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
    """A swinging crane at the edge of the gorge: a post, a boom of two beams, a block of gypsum on its chain."""
    post = {(0, y, 0): LOG for y in range(10)} | {(x, 0, z): LYING_X if x else LYING_Z for x, z in ((1, 0), (2, 0), (-1, 0), (-2, 0), (0, 1), (0, 2), (0, -1), (0, -2))}
    boom = {(x, 9, 0): LYING_X for x in range(-4, 9)} | {(x, 10, 0): (126, 1) for x in range(0, 6)} | {(n + 1, 5 + n, 0): SPRUCE for n in range(4)} | {(n + 2, 5 + n, 0): SPRUCE for n in range(3)}
    load = {(8, y, 0): FENCE for y in range(4, 9)} | {(x, y, z): WHITE for x in (7, 8, 9) for y in (2, 3) for z in (-1, 0, 1)}
    back = {(-4, 8, 0): STONE, (-4, 7, 0): STONE, (-3, 8, 0): STONE}
    return recipe("object", post=post, boom=boom, load=load, back=back)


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


def drift():
    """What those who watch stand on: a floating shelf of white rock with a crystal on it. y 0 is its floor."""
    rock, top, thing = {}, {}, {}
    for x in range(-10, 11):
        for z in range(-8, 9):
            far = math.hypot(x / 9.6, z / 7.6) + .06 * math.sin(3 * math.atan2(z, x) + 1)
            if far <= 1:
                top[x, 0, z] = WHITE if (x // 3 + z // 3) % 3 else (1, 3)
                deep = round(12 * (1 - far) ** .8) + 1
                for y in range(1, deep + 1):
                    rock[x, -y, z] = WHITE if y < 3 else (159, 0) if y < 5 else CLAY if y < 6 else (159, 12) if y < 9 else SOOT if y % 3 else GLOW
    for part in crystal(((.45, .2, 9, 2), (-.35, .3, 7, 2), (.1, -.5, 6, 1)))["parts"]:
        for x, y, z, *block in part["blocks"]:
            thing[x + 5, y + 1, z + 1] = tuple(block)
    for part in cart()["parts"]:
        for x, y, z, *block in part["blocks"]:
            thing[x + 1, y + 1, z - 5 + 1] = tuple(block)
    thing = {at: block for at, block in thing.items() if not (abs(at[0]) < 3 and abs(at[2]) < 3)}
    thing |= {(-5, y, z): BRICK if y == 1 else STONE for y in (1, 2) for z in (-3, 3)}
    return recipe("object", rock=rock, top=top, thing=thing)


ALL = {"kiln": kiln(), "kiln-tall": kiln(21, 5.9), "kiln-low": kiln(13, 4.4), "hall": burners_hall(), "house": house(), "house-long": house(3, 6), "house-high": house(3, 4, 6), "shed": mixing_shed(), "rack": rack(), "cart": cart(),
       "crystal": crystal(((.5, .15, 12, 2), (-.4, .35, 9, 2), (.05, -.45, 8, 2), (-.55, -.3, 6, 1))), "crystal-tall": crystal(((.35, -.1, 17, 3), (-.45, .3, 11, 2), (.2, .55, 8, 2))), "crystal-low": crystal(((.6, .1, 7, 2), (-.3, -.5, 5, 1))),
       "crystal-cave": crystal(((.55, .1, 7, 2), (-.5, .3, 6, 1))), "bridge": great_bridge(), "crane": crane(), "blocks": blocks(), "sacks": blocks(1), "lamp": lamp(), "cordwood": wood_stack(), "drift": drift()}
