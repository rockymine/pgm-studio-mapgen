"""What Dog Ear builds block by block: cards that stand up out of a page, the quill, the ink and what a reader leaves on a book.

Each answers a recipe. The front looks toward -z and y 0 stands on the page. White wool in a part named `cloth` takes the team's colour by a paint
rule of the spec."""
import math

from spec_helpers import recipe

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
PAPER, PAPER_SLAB, PAPER_TOP, CREAM, CLOTH = (155, 0), (44, 7), (44, 15), (24, 2), (35, 0)
GREY, LIGHT, BLACK, BLUE, SKY, LIME, GREEN, LEAF, YELLOW, ORANGE, RED, PINK, BROWN, PURPLE, CYAN = ((35, n) for n in (7, 8, 15, 11, 3, 5, 13, 13, 4, 1, 14, 6, 12, 10, 9))
MOSS, UMBER, OCHRE, SLATE, RUST, ROSE = (159, 13), (159, 12), (159, 4), (159, 9), (159, 14), (159, 6)
INK, OAK, BIRCH, SPRUCE, DARK, GOLD, GLOW, IRON, LANTERN = (49, 0), (5, 0), (5, 2), (5, 1), (5, 5), (41, 0), (89, 0), (42, 0), (169, 0)
LADDER, BARS, TORCH, SHELF = 65, (101, 0), 50, (47, 0)
PAPER_STAIR, SPRUCE_STAIR, DARK_STAIR, OAK_STAIR = 156, 134, 164, 53
EAST, WEST, SOUTH, NORTH = 0, 1, 2, 3                                                       # what a stair climbs toward; 4 more turns it head down


# ---------------------------------------------------------------- cards

def card(cells, z=0, edge=PAPER, along="x", tab=True):
    """A flat figure standing on the page: `cells` maps (u, y) to a block. Its rim is bare paper, and a glued tab holds its foot."""
    built = {}
    for (u, y), block in cells.items():
        rim = edge and any((u + a, y + b) not in cells for a, b in ((1, 0), (-1, 0), (0, 1)))
        built[(u, y, z) if along == "x" else (z, y, u)] = edge if rim else block
        if tab and y == 0:
            built[(u, 0, z - 1) if along == "x" else (z - 1, 0, u)] = PAPER_SLAB
    return built


def drawn(art, key):
    """The cells of a figure drawn as rows of letters, the lowest row last, about the middle of its width."""
    rows = [row for row in art.strip("\n").split("\n")]
    wide = max(map(len, rows))
    return {(u - wide // 2, len(rows) - 1 - n): key[letter] for n, row in enumerate(rows) for u, letter in enumerate(row) if letter in key}


def under(line, colour, x0, x1):
    """The cells under a skyline, `line(u)` its top course."""
    return {(u, y): colour(u, y, round(line(u))) for u in range(x0, x1 + 1) for y in range(round(line(u)) + 1)}


def peaks(line, x0, x1, low, high, snow=None):
    return under(line, lambda u, y, top: snow if snow and top - y < 3 + (u % 3 == 0) and top > 7 else high if (y * 2 + u) % 7 > 2 or y > 4 else low, x0, x1)


def hills(seed=0, wide=11, tall=7):
    """A range in two cards, the lower one in front: cover for one or two players each."""
    back = peaks(lambda u: tall * (1 - abs(u - 2) / (wide + 1)) + 1.4 * math.sin(u * 1.1 + seed), -wide + 2, wide, SLATE, CYAN, PAPER)
    front = peaks(lambda u: 2.4 + 1.5 * math.cos(u * .55 + seed), -wide, wide - 3, MOSS, LIME)
    return recipe("object", back=card(back, 2), front=card(front, -1))


def tree(kind="round", tall=9):
    """Two cards slotted into each other."""
    cells = {(0, y): BROWN for y in range(tall // 2)}
    if kind == "round":
        r, mid = tall * .34, tall * .66
        cells |= {(u, y): GREEN if (u + y) % 4 else LIME for u in range(-7, 8) for y in range(2, tall + 5) if math.hypot(u, y - mid) <= r + .3}
    else:
        cells |= {(u, y): LEAF if y % 3 else MOSS for y in range(2, tall + 1) for u in range(-6, 7) if abs(u) <= (tall - y) * .3 + (2 - (y - 2) % 3) * .6}
    return recipe("object", one=card(cells), two=card(cells, along="z"))


def castle():
    """The paper castle: a gate card, a keep card behind it and folds between them, with a walk behind the battlements."""
    def wall(u, y, top):
        return LIGHT if (y + (u // 3)) % 4 else PAPER
    front = under(lambda u: 12 if 9 <= abs(u) <= 13 else 7 + (u % 2 == 0) if abs(u) > 3 else 9 + (u % 2 == 0), wall, -13, 13)
    for tower in (-11, 11):
        front |= {(tower + u, y): PURPLE for y in range(13, 19) for u in range(-3, 4) if abs(u) <= (18.5 - y) * .6}
        for y in (5, 6, 9, 10):
            front[tower, y] = GOLD if y in (5, 9) else BLACK
    back = under(lambda u: 19 if 6 <= abs(u) <= 9 else 15 + (u % 2 == 0) if abs(u) < 6 else 10, wall, -11, 11)
    for tower in (-7, 8):
        back |= {(tower + u, y): PURPLE for y in range(20, 27) for u in range(-4, 5) if abs(u + .5 * (tower < 0) - .5 * (tower > 0)) <= (26.5 - y) * .55}
    back |= {(u, y): BLACK for u in (-3, -2, 2, 3) for y in (10, 11, 12)} | {(u, y): GOLD for u in (-3, -2, 2, 3) for y in (10,)}
    gate = {(u, y) for u in range(-2, 3) for y in range(6) if y < 4 or abs(u) < 6 - y}
    door = {(u, y) for u in range(-1, 2) for y in range(4)}
    front = {at: block for at, block in front.items() if at not in gate}
    back = {at: block for at, block in back.items() if at not in door}
    one, two = card(front, 0), card(back, 9)
    folds = {}
    for z in range(1, 9):
        for side in (-13, 13):
            x = side + (-1 if side > 0 else 1) * (z // 4)                                   # the folds run in toward the keep
            for y in range(8 + (z % 2 == 0)):
                folds[x, y, z] = PAPER if y > 6 else LIGHT if (y + z // 3) % 4 else PAPER
            if z % 4 == 0:
                folds |= {(side + (-1 if side > 0 else 1) * (z // 4 - 1), y, z): PAPER for y in range(8)}
    walk = {(x, 5, z): SPRUCE for x in range(-12, 13) for z in (1, 2) if abs(x) > 3 or True}
    walk |= {(x, 5, z): SPRUCE for z in range(3, 9) for x in (-11, -10, 10, 11)}
    ladder = {(-9, y, 8): (LADDER, 2) for y in range(5)} | {(9, y, 8): (LADDER, 2) for y in range(5)} | {(x, 5, 8): SPRUCE for x in (-10, 10)}
    flag = {(0, y, 9): (85, 0) for y in range(17, 22)}
    cloth = {(x, y, 9): CLOTH for x in range(1, 5) for y in (20, 21) if x < 4 or y == 21} | {(x, y, -1): CLOTH for x in (-5, 5) for y in range(3, 7)}
    yard = {(x, 0, 6): (OAK_STAIR, SOUTH) for x in (-6, -5, 5, 6)}
    keep = {at for at in one if at[2] == -1 and abs(at[0]) <= 2} | {at for at in two if at[2] == 8 and abs(at[0]) <= 1}
    clean = lambda part: {at: block for at, block in part.items() if at not in keep}
    return recipe("object", folds=folds, walk=walk, back=clean(two), front=clean(one), ladder=ladder, yard=yard, flag=flag, cloth=cloth)


DRAGON = """
..................gg.......
.................ggggg.....
.....rr.........ggyeggg....
....rrrr........gggggggg...
...rrrrrr......ggg..ggoo...
..rrgrrgrr.....ggg...oooo..
.rrrgrrgrrr...gggo.....o...
.rrggrrggrrr..ggoo.........
rr.ggrgg.rrrggggo..........
r..gg.gg..ggggggo..........
...g...ggggggggoo..........
g......gggggggooo..........
gg....ggggggggooo..........
.gg..gggggggggoo...........
..gggggg.ggg.gggg..........
...gggg..ggg..ggg..........
.....gg..gg...gg...........
....ggg.gggg.gggg..........
"""


def dragon():
    """A dragon in one card, its wing a second card before it, breathing fire toward the gate."""
    key = {"g": LIME, "o": OCHRE, "y": PAPER, "e": BLACK, "r": ORANGE}
    cells = drawn(DRAGON, key)
    body = {at: block if block != ORANGE else GREEN for at, block in cells.items()}
    wing = {(u, y): block for (u, y), block in cells.items() if block == ORANGE or (block == LIME and y > 8 and u < -1)}
    return recipe("object", body=card(body, 0, edge=None), wing={at: b for at, b in card(wing, -1, edge=None, tab=False).items()})


SHIP = """
............b..............
............bcccc..........
............bccc...........
.......wwwwwbwwww..........
......wwwwwwbwwwww...b.....
......wwwswwbwwwww..wbww...
......wwwsswbwwwww.wwbwww..
.b....wwwwwwbwwwww.wwbwww..
.bb....wwwwwbwwww..wwbwww..
..bb........b.......wbww...
...bbwwwwwwwbwwwwww..b.....
....bwwwwwwwbwwwwwww.b..nn.
.....wwwwwwwbwwwwwww.bnnnn.
......wwwww.b.wwwww..bnnnn.
.nn.........b........nnnnn.
.nnnnnnnnnnnnnnnnnnnnnnnnn.
..nnnngnnnngnnnngnnnngnnn..
...nnnnnnnnnnnnnnnnnnnnn...
....nnnnnnnnnnnnnnnnnnn....
......nnnnnnnnnnnnnnnn.....
"""


def ship():
    """A ship between two rows of waves, each row a card."""
    key = {"b": BROWN, "w": PAPER, "s": RED, "c": CLOTH, "n": SPRUCE, "g": GOLD}
    cells = drawn(SHIP, key)
    hull = {(u, y): b for (u, y), b in cells.items() if b in (SPRUCE, GOLD)}
    wave = lambda phase, tall: under(lambda u: tall + 1.5 * abs(math.sin(u * .45 + phase)), lambda u, y, top: PAPER if y == top else BLUE if top - y < 3 else GREY, -15, 15)
    deck = {(u, 5, z): SPRUCE for u in range(-11, 11) for z in (1, 2)}
    rail = {(u, 6, 2): (188, 0) for u in range(-10, 10)}
    return recipe("object", far=card(wave(1.2, 3), 4, tab=False), deck=deck, rail=rail, figure=card({at: b for at, b in cells.items() if b != CLOTH}, 0, edge=None, tab=False),
                  cloth={(u, y, 0): CLOTH for (u, y), b in cells.items() if b == CLOTH}, hull=card(hull, -1, edge=None, tab=False), near=card(wave(0, 1), -4))


def moon():
    """A crescent and stars on strips of paper, over the sea."""
    cells = {(u, y): YELLOW for u in range(-7, 8) for y in range(10, 26) if math.hypot(u, y - 18) <= 6.4 and math.hypot(u + 3.2, y - 19.6) > 5.2}
    strip = {(1, y, 0): PAPER for y in range(13)} | {(1, y, 1): PAPER for y in range(3)}
    stars, held = {}, {}
    for u, y in ((-5, 11), (6, 23), (-6, 25), (6, 12)):
        stars |= {(u + a, y + b, 1): GOLD for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
        held |= {(u, k, 1): BARS for k in range(y - 1)}
    return recipe("object", strip=strip, moon=card(cells, 0, edge=None, tab=False), held=held, stars=stars)


def serpent():
    """Three coils and a head that rise out of the ink."""
    cells = {}
    for mid, r in ((-9, 4), (-1, 3.4), (6, 2.6)):
        cells |= {(u, y): CYAN if (u + y) % 5 else LIME for u in range(-15, 12) for y in range(7) if r - 2 < math.hypot(u - mid, y) <= r + .3}
    cells |= {(u, y): CYAN for u in (11, 12) for y in range(9)} | {(u, y): CYAN for u in range(10, 17) for y in (8, 9, 10)} | {(15, 7): RED, (12, 11): LIME, (11, 11): LIME, (14, 10): BLACK}
    return recipe("object", body=card(cells, 0, edge=None))


# ---------------------------------------------------------------- the reader's things

def quill(tall=30):
    """A quill that writes: its nib stands over 0, 0 and the feather leans back and to the side."""
    shaft, vane, nib = {}, {}, {}
    for y in range(tall):
        lean = y * .55
        x, z = -round(lean * .75), round(lean * .75)
        if y < 5:
            nib[x, y, z] = GOLD if y < 3 else (152, 0) if False else OCHRE
            nib[x, y + 1, z] = GOLD if y < 2 else OCHRE
            continue
        for dx, dz in ((0, 0), (1, 0), (0, -1)):
            shaft[x + dx, y, z + dz] = PAPER
        if y > 10:
            wide = min((y - 9) * .8, 5.5, (tall + 1 - y) * .9)
            for k in range(-round(wide), round(wide * .75) + 1):                              # the barbs lie across the lean and hang
                drop = abs(k) // 2
                if (y + k) % 9 != 4 or abs(k) < 3:
                    vane[x + k, y - drop, z + k] = CLOTH if abs(k) >= wide - 1.6 else LIGHT if (y + abs(k)) % 4 == 0 else (35, 0)
                    vane[x + k + 1, y - drop, z + k] = CLOTH if abs(k) >= wide - 1.6 else LIGHT if (y + abs(k)) % 4 == 0 else (35, 0)
    tint = {at: block for at, block in vane.items() if block == CLOTH}
    trim = {at for at in vane if at[1] > tall * .62}
    return recipe("object", vane={at: PAPER if b == CLOTH else b for at, b in vane.items()}, cloth={at: CLOTH for at in tint if at in trim}, shaft=shaft, nib=nib)


def drop():
    """The monument: a drop of ink, wide below and drawn to a point."""
    rows = ((0, 1.1), (1, 1.5), (2, 1.1), (3, .5))
    return recipe("monument", ink={(x, y, z): INK for y, r in rows for x in (-1, 0, 1) for z in (-1, 0, 1) if math.hypot(x, z) <= r})


def cork():
    """The cork of the inkwell, lying on its face: a round stand two high with a sunk ring."""
    body, foot = {}, {}
    for x in range(-5, 6):
        for z in range(-5, 6):
            far = math.hypot(x, z)
            if far <= 4.4:
                body[x, 0, z] = OAK if (x * 3 + z * 5) % 7 else SPRUCE
            if far <= 3.4:
                body[x, 1, z] = SPRUCE if far > 2.4 else OAK
            elif far <= 4.4:
                turn = (WEST if x > 0 else EAST) if abs(x) >= abs(z) else (NORTH if z > 0 else SOUTH)
                foot[x, 1, z] = (OAK_STAIR, turn)
    return recipe("object", body=body, foot=foot)


def inkwell():
    """The inkwell on its side, its mouth toward -z: a flask of blue glass bound in brass, ink still in it."""
    glass, ink, brass = {}, {}, {}
    for z in range(0, 17):
        r = 3.0 if z < 4 else 3.0 + (z - 3) * 1.5 if z < 7 else 7.2
        for x in range(-9, 10):
            for y in range(0, 17):
                far = math.hypot(x, y - 7)
                if far > r + .3:
                    continue
                if z == 16 or far > r - 1:
                    (brass if z in (0, 7, 15) else glass)[x, y, z] = (155, 0) if z == 0 else (159, 4) if z in (7, 15) else (95, 11)
                elif y < 5 and z > 3:
                    ink[x, y, z] = BLACK if y == 4 else (159, 15)
    pour = {(x, y, z): BLACK for x in (-1, 0, 1) for y in range(0, 5) for z in (-1,) if y < 5 - abs(x)} | {(x, 4, z): BLACK for x in (-1, 0, 1) for z in range(0, 5)}
    rest = {(x, y, z): PAPER for x in range(-3, 4) for y in (0, 1) for z in (4, 5, 6) if (x, y, z) not in glass}
    return recipe("object", rest=rest, glass=glass, ink=ink, brass=brass, pour=pour)


def pencil(long=24):
    """A pencil lying along x: six sides, a cut cone and a lead, a rubber in brass at the far end."""
    body, stripe = {}, {}
    face = {(0, 0), (0, 1), (1, -1), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1)}
    for x in range(long):
        for y, z in face:
            if x < 3:
                continue
            body[x, y, z] = OAK if x < 6 else PINK if x >= long - 3 else (159, 7) if x >= long - 5 else YELLOW if z in (0, 1) else ORANGE
        body |= {(x, 1, z): OAK if x else BLACK for z in (0, 1) if x < 3}
        if x in (1, 2):
            body |= {(x, 0, z): OAK for z in (0, 1)}
    body[0, 0, 0] = body[0, 0, 1] = BLACK
    return recipe("object", body=body)


def rubber():
    """A rubber with worn corners, half in its sleeve."""
    body = {(x, y, z): PINK if x < 3 else BLUE if x < 4 else PAPER for x in range(8) for y in range(3) for z in range(4) if not (x == 0 and (y == 2 or z in (0, 3)))}
    crumbs = {(-2, 0, 1): (44, 7), (-3, 0, 3): (44, 7), (-1, 0, -1): (44, 7)}
    return recipe("object", body=body, crumbs=crumbs)


def clip():
    """A paper clip that stands on edge, a frame to run through."""
    wire = {(x, 0, 0): IRON for x in range(1, 13)} | {(x, 6, 0): IRON for x in range(1, 12)} | {(x, y, 0): IRON for x in (0, 13) for y in range(1, 5)} | {(1, 5, 0): IRON, (12, 5, 0): IRON, (1, 0, 0): IRON}
    wire |= {(x, 4, 0): IRON for x in range(4, 13)} | {(3, y, 0): IRON for y in range(2, 4)} | {(3, 4, 0): IRON, (3, 1, 0): IRON} | {(x, 1, 0): IRON for x in range(3, 10)}
    return recipe("object", wire=wire)


def ribbon(z0, z1, high):
    """The bookmark: a band of cloth out of the gutter, over the edge of the page and on through the air in waves."""
    cloth, hem = {}, {}
    last = None
    for z in range(z1, z0 - 1, -1):
        y = high(z)
        for x in range(-2, 3):
            if z == z0 and abs(x) < 1 or z == z0 + 1 and x == 0 and False:
                continue                                                                    # the swallow tail
            (hem if abs(x) == 2 else cloth)[x, y, z] = PAPER if abs(x) == 2 and z % 2 else CLOTH
            if last is not None and last != y:
                for step in range(min(last, y), max(last, y) + 1):
                    cloth[x, step, z] = CLOTH
        last = y
    return recipe("bridge", cloth=cloth | {at: CLOTH for at, b in hem.items() if b == CLOTH}, hem={at: b for at, b in hem.items() if b != CLOTH})


def candle():
    """The reader's candle in its dish: a thick stump with runs of wax, a wick and a flame."""
    dish, wax, fire = {}, {}, {}
    for x in range(-6, 7):
        for z in range(-6, 7):
            far = math.hypot(x + .5, z + .5)
            if far <= 5.6:
                dish[x, 0, z] = (159, 4)
                if far > 4.4:
                    dish[x, 1, z] = OCHRE
            for y in range(1, 15):
                lean = 3.2 + (.9 if math.sin(3 * math.atan2(z + .5, x + .5) + 1) > .4 and y < 9 + 3 * math.sin(math.atan2(z + .5, x + .5)) else 0) + (.7 if y < 3 else 0)
                if far <= lean and not (y == 14 and far < 2):
                    wax[x, y, z] = PAPER if (x + z + y) % 6 else (35, 0)
    wick = {(x, y, z): BLACK for x in (-1, 0) for z in (-1, 0) for y in (14, 15)}
    for y, r in enumerate((1.5, 2.1, 2.1, 1.7, 1.2, .8, .8)):
        for x in range(-3, 3):
            for z in range(-3, 3):
                if math.hypot(x + .5, z + .5) <= r:
                    fire[x, 16 + y, z] = GLOW if y in (1, 2) and math.hypot(x + .5, z + .5) < 1 else (95, 4) if y > 3 else (95, 1)
    return recipe("object", dish=dish, wax=wax, wick=wick, fire=fire)


def plane(size=9, dip=0):
    """A folded paper plane that flies toward -z: two wings, a keel and a crease."""
    wing, keel, fold = {}, {}, {}
    for z in range(-size, size + 1):
        half = (z + size) * .55
        for x in range(-round(half), round(half) + 1):
            wing[x, 0, z] = CREAM if (abs(x) - (z + size) // 5) == 0 else PAPER
        for y in range(-1, -1 - round((z + size) * .28), -1):
            keel[0, y, z] = LIGHT
        fold[0, 0, z] = LIGHT
    return recipe("object", wing=wing, keel=keel, fold=fold)


def flock(seat):
    """The paper planes round the books, far and near, in one piece about the block `seat`."""
    parts = {}
    for n, (x, y, z, size, way) in enumerate(seat):
        built = plane(size)
        blocks = {}
        for part in built["parts"]:
            for a, b, c, *block in part["blocks"]:
                b += (c + size) // 5
                at = {0: (a, c), 1: (-c, a), 2: (-a, -c), 3: (c, -a)}[way]
                blocks[x + at[0], y + b, z + at[1]] = tuple(block)
                if c % 5 == (-size) % 5 and c > -size:
                    blocks[x + at[0], y + b - 1, z + at[1]] = tuple(block)
        parts[f"plane-{n}"] = blocks
    return recipe("object", **parts)


def crane():
    """The marker: a folded crane in the team's colour."""
    cloth = {(0, y, z): CLOTH for y, z in ((0, 0), (0, 1), (1, 0), (1, 1), (1, -1), (2, -2), (3, -3), (4, -3), (4, -4), (2, 2), (3, 3), (4, 4), (2, -1), (3, -2), (2, 1), (3, 2), (4, 3), (1, 2))}
    white = {}
    for side in (-1, 1):
        for k in range(1, 6):
            for z in range(-1, 3 - k // 3):
                (white if k == 3 else cloth)[side * k, 1 + k // 2 + (0), z] = PAPER if k == 3 else CLOTH
                if k % 2 == 0:
                    (white if k == 3 else cloth)[side * k, k // 2, z] = CLOTH
    return recipe("object", cloth=cloth, white=white)


def spawn_pad():
    """A seal of wax round a light, in the team's colour."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z}, light={(0, 0, 0): GLOW})


def cottage():
    """The house of the first page: walls of card with bare edges, a roof like an opened book, and a reader's room in it."""
    wall, roof, floor, room, glass, cloth = {}, {}, {}, {}, {}, {}
    for x in range(-7, 8):
        for z in range(-6, 7):
            floor[x, -1, z] = DARK if abs(x) == 7 or abs(z) == 6 else SPRUCE if (x + z) % 2 else OAK
            if abs(x) == 7 or abs(z) == 6:
                for y in range(6):
                    corner = abs(x) == 7 and abs(z) == 6
                    wall[x, y, z] = PAPER if corner or y in (0, 5) else OCHRE if (x + z + y) % 5 else CREAM
    for y in range(4):
        for x in range(-2, 3):
            if y < 3 or abs(x) < 2:
                wall.pop((x, y, -6), None)
    for x in (-5, -4, 4, 5):
        for y in (2, 3):
            wall.pop((x, y, -6), None)
            glass[x, y, -6] = (160, 0)
    for side in (-7, 7):
        for z in (-3, -2, 2, 3):
            for y in (2, 3):
                wall.pop((side, y, z), None)
                glass[side, y, z] = (160, 0)
    for z in range(-8, 9):                                                                  # the ridge runs front to back, the pages of the roof hang over
        for k in range(0, 10):
            y = 6 + (9 - k) * 3 // 4 - 1
            for x in {k, -k}:
                (cloth if abs(z) != 8 and k not in (0, 9) else roof)[x, y, z] = CLOTH if abs(z) != 8 and k not in (0, 9) else PAPER
                if k and 6 + (10 - k) * 3 // 4 - 1 != y and abs(z) != 8:
                    cloth[x, y + 1, z] = CLOTH
                elif k and 6 + (10 - k) * 3 // 4 - 1 != y:
                    roof[x, y + 1, z] = PAPER
    for x in range(-6, 7):
        for y in range(6, 6 + (9 - abs(x)) * 3 // 4 - 1):
            for z in (-6, 6):
                wall[x, y, z] = OCHRE if (x + y) % 5 else CREAM
    room |= {(x, y, 5): SHELF for x in range(-6, -1) for y in range(3)} | {(x, y, 5): SHELF for x in range(2, 7) for y in range(3)}
    room |= {(5, 0, 1): (SPRUCE_STAIR, EAST), (5, 0, -1): (DARK_STAIR, 4 + WEST), (5, 0, -2): (DARK_STAIR, 4 + WEST), (5, 1, -2): (TORCH, 5)}
    room |= {(-5, 0, 1): (SPRUCE_STAIR, WEST), (-5, 0, -1): (DARK_STAIR, 4 + EAST), (-5, 0, -2): (DARK_STAIR, 4 + EAST), (-5, 1, -2): (TORCH, 5)}
    beam = {(x, 5, z): DARK for x in range(-6, 7) for z in (-3, 3)} | {(x, 4, z): (89, 0) for x in (-3, 3) for z in (-3, 3)}
    stock = {(x, 0, 5): (54, 2) for x in (-1, 1)} | {(0, y, 5): SHELF for y in range(3)}
    built = recipe("house", floor=floor, wall=wall, glass=glass, beam=beam, room=room, roof=roof, cloth=cloth, stock=stock)
    goods = [{"slot": n, "item": material, "count": 64} for n, material in enumerate(("planks", "planks", "cobblestone", "cobblestone", "fence", "stone_button", "stone_pressure_plate", "ladder", "glass"))]
    next(part for part in built["parts"] if part["name"] == "stock")["contents"] = [{"at": [x, 0, 5], "items": goods} for x in (-1, 1)]
    return built


def stand():
    """Where the watchers stand: a great paper plane, a scrap of a page as its floor, and a small flock on its tail."""
    size = 17
    wing, keel, fold, thing = {}, {}, {}, {}
    for z in range(-size + 5, size - 1):
        half = (z + size) * .62
        for x in range(-round(half), round(half) + 1):
            wing[x, 0, z] = CREAM if abs(x) == (z + size) // 4 or abs(x) == round(half) else PAPER
            if abs(x) > half - 1 and z > 2:
                wing[x, 1, z] = PAPER
        for y in range(-1, -2 - round((z + size) * .3), -1):
            keel[0, y, z] = LIGHT if y % 3 else PAPER
        if abs(z) > 1:
            fold[0, 0, z] = LIGHT
    for ax, az in ((-9, 10), (9, 10)):                                                      # an inkpot and a stack of small books
        if ax < 0:
            thing |= {(ax + x, y, az + z): (95, 11) for x in range(-2, 3) for z in range(-2, 3) for y in (1, 2, 3) if math.hypot(x, z) < 2.6} | {(ax + x, 4, az + z): PAPER for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z}
            thing |= {(ax, y, az): BLACK for y in range(1, 5)} | {(ax + k // 2, 5 + k, az): PAPER for k in range(8)} | {(ax + k // 2 + 1, 5 + k, az): (35, 0) for k in range(1, 8)}
        else:
            for n, (colour, a, b) in enumerate(((RED, 3, 2), (BLUE, 2, 2), (GREEN, 2, 1))):
                thing |= {(ax + x, 1 + n * 2, az + z): colour for x in range(-a, a + 1) for z in range(-b, b + 1)}
                thing |= {(ax + x, 2 + n * 2, az + z): PAPER if x < a else colour for x in range(-a, a + 1) for z in range(-b, b + 1)}
            thing |= {(ax, 7, az): (TORCH, 5)}
    pad = {(x, 0, z): BLUE if (x + z) % 2 else PAPER for x in (-1, 0, 1) for z in (-1, 0, 1)}
    aside = lambda part: {(z, y, -x): block for (x, y, z), block in part.items()}            # the nose points west, over the books
    built = recipe("object", **{name: aside(part) for name, part in (("wing", wing), ("keel", keel), ("fold", fold), ("pad", pad), ("thing", thing))})
    heads = [(-6, 2, -3), (-6, 2, 3)]                                                       # over the block with the map's name, left of the author
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]})
    return built


ALL = {"hills": hills(0, 14, 10), "hills-low": hills(2, 11, 7), "tree": tree(tall=11), "tree-tall": tree(tall=14), "fir": tree("fir", 14), "castle": castle(), "dragon": dragon(), "ship": ship(), "moon": moon(), "serpent": serpent(), "quill": quill(),
       "drop": drop(), "cork": cork(), "inkwell": inkwell(), "pencil": pencil(), "rubber": rubber(), "clip": clip(), "candle": candle(), "crane": crane(), "spawn-pad": spawn_pad(), "cottage": cottage(), "stand": stand()}
