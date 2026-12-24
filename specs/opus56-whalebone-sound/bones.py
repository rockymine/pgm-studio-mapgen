"""What the whalers left standing, stated as recipes: the skeleton, the jaw arch, the lighthouse and a boat."""
QUARTZ, PILLAR_X, PILLAR_Y = (155, 0), (155, 3), (155, 2)
TAR, PLANK, FENCE, SLAB = (159, 15), (5, 5), (191, 0), (126, 5)


def _part(kit, name, cells):
    ordered = sorted(cells.items(), key=lambda cell: (cell[0][1], cell[0][2], cell[0][0]))
    return kit.StatedPart(name=name, blocks=[[*at, *block] for at, block in ordered])


def _recipe(kit, **parts):
    return kit.RecipeStyle(label="object", parts=[_part(kit, name.replace("_", " "), cells) for name, cells in parts.items()])


def whale(kit):
    """A whale's skeleton, 28 long and 8 high, its head to the east: ribs to walk between and a spine to walk on."""
    spine_height = {-13: 0, -12: 0, -11: 1, -10: 2, -9: 3, -8: 4, -7: 5, -6: 6, -5: 6}
    spine = {(x, spine_height.get(x, 7), 0): PILLAR_X for x in range(-13, 9)}
    # a step of the tail holds the one after it
    spine.update({(x, height - 1, 0): PILLAR_X for x, height in spine_height.items() if height})
    spine[(-4, 6, 0)] = PILLAR_X
    flukes = {(x, 0, side * z): QUARTZ for side in (-1, 1) for x, z in ((-13, 1), (-14, 1), (-14, 2), (-15, 2), (-15, 3))}
    # Half a rib from the spine down, as [y under the spine, z]
    long_rib = [(0, 1), (0, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (6, 4), (6, 3), (7, 3)]
    short_rib = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (5, 2), (6, 2)]
    ribs = {}
    for x in (-3, 0, 3, 6):
        ribs.update({(x, 7 - down, side * z): QUARTZ for side in (-1, 1) for down, z in long_rib})
    ribs.update({(-6, 6 - down, side * z): QUARTZ for side in (-1, 1) for down, z in short_rib})
    skull = {}
    for x, low, high, half in ((8, 2, 6, 2), (9, 1, 6, 2), (10, 1, 5, 2), (11, 2, 5, 1), (12, 2, 4, 1), (13, 2, 3, 1), (14, 2, 2, 0)):
        for y in range(low, high + 1):
            for z in range(-half, half + 1):
                skull[(x, y, z)] = QUARTZ
    eyes = {(9, 4, side * 2): TAR for side in (-1, 1)}
    for at in eyes:
        del skull[at]
    jaws = {(x, 0, side * z): QUARTZ for side in (-1, 1)
            for x, z in ((8, 2), (9, 2), (9, 3), (10, 3), (11, 3), (12, 3), (13, 3), (13, 2), (14, 2), (15, 2), (15, 1))}
    jaws.update({(9, 1, side * 3): QUARTZ for side in (-1, 1)})
    return _recipe(kit, spine=spine, flukes=flukes, ribs=ribs, skull=skull, eyes=eyes, jaws=jaws)


def jaw_arch(kit):
    """Two jawbones leaning together over a road that runs north to south, nine wide between the feet."""
    curve = [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (5, 5), (5, 4), (6, 4), (7, 4), (7, 3), (8, 3), (8, 2), (9, 2), (9, 1)]
    bones = {(side * x, y, 0): QUARTZ for side in (-1, 1) for y, x in curve}
    return _recipe(kit, jaws=bones, tip={(0, 9, 0): QUARTZ, (0, 10, 0): PILLAR_Y})


def lighthouse(kit):
    """Seventeen courses of white and black round a ladder, a gallery to stand on and a lamp under a tarred cap."""
    def disc(radius):
        reach = range(-5, 6)
        return {(x, z) for x in reach for z in reach if x * x + z * z <= radius * radius}

    def ring(radius):
        inner = disc(radius)
        return {(x, z) for x, z in inner if any((x + a, z + b) not in inner for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}

    top = 13
    tower = {}
    for y in range(top):
        for x, z in ring(3.3 if y < 5 else 2.9):
            tower[(x, y, z)] = TAR if y % 6 in (4, 5) else QUARTZ
    # the wall steps in once, so the course under the step carries the narrower ring as well
    tower.update({(x, 4, z): TAR for x, z in ring(2.9)})
    door = [(0, 0, 3), (0, 1, 3)]
    for at in door:
        tower.pop(at, None)
    ladder = {(0, y, -2 if (0, y, -2) not in tower else -1): (65, 3) for y in range(top + 1)}
    gallery = {(x, top, z): PLANK for x, z in disc(4.3) if (x, top, z) not in ladder}
    rail = {(x, top + 1, z): FENCE for x, z in ring(4.3)}
    lamp = {(x, top + 3, z): (89, 0) for x, z in disc(1)}
    posts = {(x, y, z): FENCE for x in (-2, 2) for z in (-2, 2) for y in (top + 1, top + 2, top + 3)}
    cap = {(x, top + 4, z): PLANK for x, z in disc(2.9)}
    cap.update({(x, top + 5, z): PLANK for x, z in disc(1.5)})
    cap[(0, top + 6, 0)] = SLAB
    return _recipe(kit, tower=tower, ladder=ladder, gallery=gallery, rail=rail, posts=posts, lamp=lamp, cap=cap)


def boat(kit):
    """A tarred rowing boat seven long, drawn up on the sand."""
    hull = {(x, 0, 0): PLANK for x in range(-3, 4)}
    hull.update({(x, 1, side): PLANK for side in (-1, 1) for x in range(-2, 3)})
    hull.update({(-3, 1, 0): PLANK, (3, 1, 0): PLANK})
    return _recipe(kit, hull=hull, thwarts={(-1, 1, 0): (126, 1), (1, 1, 0): (126, 1)})


def tryworks(kit):
    """The brick hearth the blubber was boiled on: two cauldrons over the fire and a stack behind them."""
    hearth = {(x, y, z): (45, 0) for x in range(-2, 3) for z in (0, 1) for y in (0, 1)}
    fire = {(x, 0, 1): (87, 0) for x in (-1, 1)}
    pots = {(x, 1, 1): (118, 0) for x in (-1, 1)}
    for at in (*fire, *pots):
        del hearth[at]
    stack = {(0, y, 0): (45, 0) for y in range(2, 6)}
    return _recipe(kit, hearth=hearth, fire=fire, pots=pots, stack=stack)
