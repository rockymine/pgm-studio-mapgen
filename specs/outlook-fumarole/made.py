"""What Fumarole builds block by block: the platform in the crater, a bore rig, the plant that lives off the steam, and what the ash has left.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a
paint rule of the spec."""
import math

WHITE, STEEL, GREY, ORANGE, DARK, BLACK = (155, 0), (1, 4), (43, 0), (159, 1), (159, 15), (173, 0)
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
    for z in range(6, 18):                                                                  # the whole bridge
        for x in (-1, 0, 1):
            walk[x, 0, z] = GREY if x else ORANGE if z % 3 == 0 else SMOOTH
        for x in (-2, 2):
            walk[x, 0, z] = STEEL
            walk[x, 1, z] = BARS if z % 4 else STEEL
    for z in range(-17, -11):                                                               # what is left of the other
        for x in (-1, 0, 1):
            if (x, z) not in ((1, -12), (-1, -12), (1, -13)):
                walk[x, 0, z] = GREY if x else ORANGE if z % 3 == 0 else SMOOTH
        if z < -13:
            walk[-2, 0, z] = walk[2, 0, z] = STEEL
            walk[-2, 1, z] = walk[2, 1, z] = BARS if z % 4 else STEEL
    for x in range(-13, -5):                                                                # over the lava to the ladder
        for z in (-1, 0, 1):
            walk[x, -11, z] = GREY if z else SMOOTH
    for x in (-12, -9):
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
            if abs(n) > 1:
                rail[side, 1, n] = BARS
            rail[n, 1, side] = BARS
    for x in range(-12, 13):                                                                # a beam each way to the rim, and the walk on it
        if abs(x) > 5:
            for z in (-1, 0, 1):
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


def control_hall():
    """The hall a team spawns in, 13 by 13: white panels between steel posts under a round roof, desks and bunks inside."""
    w, d, wall, post, glass, roof, inside, cloth = 6, 6, {}, {}, {}, {}, {}, {}
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(4):
                    wall[x, y, z] = ORANGE if y == 0 else WHITE
    gable = barrel(roof, w, d, 4, ORANGE, STEEL)
    for x, y in gable:
        for z in (-d, d):
            wall[x, y, z] = WHITE
    for x in (-w, w):
        for z in (-6, -2, 2, 6):
            post |= {(x, y, z): STEEL for y in range(5)}
        for z in (-4, 0, 4):
            glass |= {(x, 2, z + a): GLASS for a in (-1, 0, 1)}
    for z in (-d, d):
        glass |= {(x, y, z): GLASS for y in (5, 6) for x in range(-2, 3)}
    for x in (-1, 0, 1):
        for y in range(3):
            wall.pop((x, y, -d))
    for x in (-2, 2):
        post |= {(x, y, -d): STEEL for y in range(4)}
        cloth |= {(x + (x // 2), y, -d - 1): CLOTH for y in (1, 2)}
    post |= {(x, 3, -d): STEEL for x in (-1, 0, 1)}
    for z in (1, 3):                                                                        # bunks along one wall, desks along the other
        inside |= {(-5, 0, z): (35, 1), (-4, 0, z): (35, 0)}
    inside |= {(5, 0, z): (44, 15) for z in range(0, 5)} | {(5, 1, 1): (151, 0), (5, 1, 3): (151, 0), (4, 0, 1): (QUARTZ_STAIR, WEST), (4, 0, 3): (QUARTZ_STAIR, WEST)}
    inside |= {(x, y, 5): (47, 0) if abs(x) < 2 else STEEL for x in (-2, -1, 0, 1, 2) for y in range(3)}
    inside |= {(x, 3, 5): (TORCH, 4) for x in (-1, 1)}
    return recipe("house", wall=wall, roof=roof, post=post, glass=glass, inside=inside, cloth=cloth)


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
    """A steel post with a torch on either arm."""
    return recipe("object", post={(0, y, 0): STEEL if y < 1 else FENCE for y in range(4)} | {(0, 4, 0): ORANGE}, light={(1, 4, 0): (TORCH, 1), (-1, 4, 0): (TORCH, 2)})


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
    hut |= {(-5, y, z): STEEL if y == 1 else ORANGE for y in (1, 2) for z in (-3, 3)}
    return recipe("object", rock=rock, top=top, hut=hut)


def ember():
    """A clot on a cave's floor with a torch on it."""
    return recipe("object", rock={(0, 0, 0): DARK, (1, 0, 0): BLACK, (0, 0, 1): RED}, light={(0, 1, 0): (76, 5)})


ALL = {"ember": ember(), "vent-stub": vent(3, 1.6), "platform": platform(), "rig": rig(), "control-hall": control_hall(), "turbine-house": turbine_house(), "dome": dome(), "cooling": cooling(), "pipeline": pipeline(), "pipeline-end": pipeline(9, True),
       "vent": vent(), "vent-small": vent(3, 2), "columns": columns(), "columns-low": columns(2, 3), "columns-high": columns(1, 6), "snag": snag(), "snag-tall": snag(9, 1), "snag-low": snag(5, 2), "fallen": fallen(),
       "crawler": crawler(), "crates": crates(), "crates-b": crates(1), "cores": cores(), "mast": mast(), "lamp": lamp(), "clot": hot_heart(), "clot-small": hot_heart(1.8), "lookout": lookout()}
