"""The hives of Honeyscar, stated as recipes: a skep is a coiled straw dome on a wooden stand."""
HAY, STAND, POST, DARK, HONEY, GOLD = (170, 0), (5, 1), (162, 1), (159, 15), (159, 4), (35, 4)


def _rows(cells):
    return [[x, y, z, *block] for (x, y, z), block in sorted(cells.items(), key=lambda c: (c[0][1], c[0][2], c[0][0]))]


def _part(kit, name, cells):
    return kit.StatedPart(name=name, blocks=_rows(cells))


def great(kit):
    """Nine across and eleven high: a stand, eight coils that narrow to a knob, and a flight hole on the north."""
    disc = lambda radius: [(x, z) for x in range(-5, 6) for z in range(-5, 6) if x * x + z * z <= radius * radius]
    stand = {(x, 0, z): STAND for x, z in disc(4.6)}
    radii = [4.3, 4.5, 4.5, 4.3, 4.0, 3.4, 2.6, 1.5]
    coils = {}
    for course, radius in enumerate(radii, 1):
        for x, z in disc(radius):
            # The straw is wound: a bale lies along the coil it is part of.
            coils[(x, course, z)] = (170, 4 if abs(z) >= abs(x) else 8)
    knob = {(0, len(radii) + 1, 0): POST, (0, len(radii) + 2, 0): POST}
    hole = {}
    for x in (-1, 0, 1):
        for y in (2, 3):
            front = min(z for (a, b, z) in coils if a == x and b == y)
            hole[(x, y, front)] = DARK
            del coils[(x, y, front)]
    honey = {}
    for x, y in ((-3, 4), (-3, 3), (3, 5), (3, 4), (2, 5), (0, 1)):
        front = min(z for (a, b, z) in coils if a == x and b == y)
        honey[(x, y, front)] = HONEY
        del coils[(x, y, front)]
    return kit.RecipeStyle(label="object", parts=[_part(kit, "stand", stand), _part(kit, "coils", coils),
                                                  _part(kit, "knob", knob), _part(kit, "flight hole", hole),
                                                  _part(kit, "honey", honey)])


def small(kit):
    """One hive of an apiary row: a plank stand, two courses of straw and a slab for a hat."""
    stand = {(x, 0, 0): STAND for x in (0, 1)}
    straw = {(x, y, 0): (170, 4) for x in (0, 1) for y in (1, 2)}
    lid = {(x, 3, 0): (126, 1) for x in (0, 1)}
    return kit.RecipeStyle(label="object", parts=[_part(kit, "stand", stand), _part(kit, "straw", straw),
                                                  _part(kit, "lid", lid)])
