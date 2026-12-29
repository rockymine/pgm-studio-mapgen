"""What stands in Deux Rives, as blocks in world places of the north bank. `placed` turns a model into a recipe and its piece."""
import math

from ground import BED, QUAY, STREET, WATER
from layers import compile_layers

G = STREET + 1                                                  # the first course over the street
AIR = None
QUARTZ, PILLAR, CREAM, SAND, SMOOTH_SAND, CUT_SAND = (155, 0), (155, 2), (159, 0), (24, 0), (24, 2), (43, 1)
ZINC, DARK, IRON, GLASS, PANE, BARS = (159, 9), (159, 15), (1, 6), (20, 0), (102, 0), (101, 0)
POST, LATTICE, DECK = (5, 5), (159, 12), (5, 1)                 # dark oak, brown clay, spruce
COBBLE, BRICKS, SLAB, PAD = (4, 0), (98, 0), (43, 0), (133, 0)
EAST_UP, WEST_UP, SOUTH_UP, NORTH_UP, HEAD = 0, 1, 2, 3, 4      # which way a stair climbs, and head down


class Model(dict):
    def put(self, x, y, z, block):
        if block is AIR:
            self.pop((x, y, z), None)
        else:
            self[x, y, z] = block

    def box(self, x0, y0, z0, x1, y1, z1, block):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(y0, y1 + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.put(x, y, z, block)

    def round(self, cx, cz, y, radius, block, inner=-1.0):
        """A disc about a point in blocks, where .5 is the middle of a block, or a ring outside `inner`."""
        for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
            for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
                if inner < math.hypot(x + .5 - cx, z + .5 - cz) <= radius:
                    self.put(x, y, z, block)


def placed(name, model, mirrors=True, label="object"):
    x0, y0, z0 = (min(cell[i] for cell in model) for i in range(3))
    rows = [[x - x0, y - y0, z - z0, *block] for (x, y, z), block in sorted(model.items())]
    recipe = {"kind": "blocks", "parts": [{"name": name, "blocks": rows}]}
    piece = {"kind": label, "id": name, "recipe": name, "x": x0, "z": z0, "height": {"at": y0}}
    return name, recipe, piece if mirrors else piece | {"mirrors": False}


def layered(name, model):
    """A model as layers of the sketch, for ground where the studio seats no piece. Each shape states its block."""
    layers = compile_layers(model, f"{name}-", f"{name}-", piece=name, group_name=name)
    for layer in layers:
        for shape in layer["layout"]["shapes"]:
            block, data = shape.pop("theme")
            shape["material"] = {"kind": "solid", "id": block, "data": data}
    return layers


# ---------------------------------------------------------------- the Eiffel Tower, astride the Seine

DECK_ONE, DECK_TWO, TOP = G + 20, G + 38, G + 62                # the courses its floors lie in


def between(rows, h):
    for (h0, v0), (h1, v1) in zip(rows, rows[1:]):
        if h <= h1:
            return v0 + (v1 - v0) * (h - h0) / (h1 - h0)
    return rows[-1][1]


def strut(m, start, end, block):
    """A line of blocks that touch by their faces."""
    steps = 3 * max(abs(q - p) for p, q in zip(start, end)) or 1
    last = None
    for n in range(steps + 1):
        here = [round(p + (q - p) * n / steps) for p, q in zip(start, end)]
        if last and last != here:
            for axis in (1, 0, 2):
                if last[axis] != here[axis]:
                    last = [*last[:axis], here[axis], *last[axis + 1:]]
                    m.setdefault(tuple(last), block)
        m.setdefault(tuple(here), block)
        last = here


def tower():
    m = Model()
    outer = lambda h: round(between([(0, 21), (7, 17.6), (13, 15), (20, 13), (29, 9), (38, 6), (50, 3), (62, 1)], h))
    inner = lambda h: round(between([(0, 13), (20, 7), (38, 2)], h))
    side = lambda s, v: v if s > 0 else -1 - v
    def frame(corners, panels):
        """Four upright chords, a ring and a cross on each face of every panel."""
        for h0, h1 in panels:
            low, high = corners(h0), corners(h1)
            for i in range(4):
                j = (i + 1) % 4
                at = lambda c, h: (c[0], G + h, c[1])
                strut(m, at(low[i], h0), at(high[i], h1), DECK)
        for h0, h1 in panels:
            low, high = corners(h0), corners(h1)
            for i in range(4):
                j = (i + 1) % 4
                strut(m, at(high[i], h1), at(high[j], h1), LATTICE)
                strut(m, at(low[i], h0), at(high[j], h1), LATTICE)
                strut(m, at(low[j], h0), at(high[i], h1), LATTICE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            leg = lambda h: [(side(sx, p(h)), side(sz, q(h))) for p, q in ((outer, outer), (outer, inner), (inner, inner), (inner, outer))]
            for x, z in leg(0):                                 # stone feet
                m.box(x - 1, G, z - 1, x + 1, G + 1, z + 1, SMOOTH_SAND)
            frame(leg, [(0, 7), (7, 13), (13, 19), (21, 27), (27, 32), (32, 37)])
    frame(lambda h: [(side(sx, outer(h)), side(sz, outer(h))) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))],
          [(39, 45), (45, 50), (50, 54), (54, 58), (58, 61)])
    for t in range(-13, 13):                                    # the arches between the legs, hung on uprights
        rise = lambda v: round(7 + 9 * math.sqrt(max(0, 1 - (abs(v + .5) / 13.2) ** 2)))
        low, high = sorted((rise(t), rise(t + 1 if t < 0 else t - 1)))
        for s in (14, -15):
            for h in range(low, high + 1):
                m.put(t, G + h, s, DECK); m.put(s, G + h, t, DECK)
            if t % 3 == 1:
                for h in range(high + 1, 19):
                    m.put(t, G + h, s, LATTICE); m.put(s, G + h, t, LATTICE)
    for y, half, hole in ((DECK_ONE, 15, 4), (DECK_TWO, 9, 3)):
        for x in range(-half, half):
            for z in range(-half, half):
                a, b = (x if x >= 0 else -1 - x), (z if z >= 0 else -1 - z)
                far = max(a, b)
                if far < hole:
                    continue
                m.put(x, y, z, DECK if far in (half - 1, hole) and far else POST)
                if far == half - 1:
                    m.put(x, y - 1, z, LATTICE)
                    m.put(x, y + 1, z, BARS)
                if hole and far == hole:
                    m.put(x, y + 1, z, BARS)
    m.box(-3, TOP, -3, 2, TOP, 2, POST)
    for x in range(-3, 3):
        for z in range(-3, 3):
            if x in (-3, 2) or z in (-3, 2):
                m.put(x, TOP + 1, z, BARS)
    m.box(-1, TOP + 1, -1, 0, TOP + 4, 0, LATTICE)
    m.box(-1, TOP + 5, -1, 0, TOP + 5, 0, (169, 0))
    m.box(-1, TOP + 6, -1, 0, TOP + 11, 0, (188, 0))
    return m


# ---------------------------------------------------------------- the Arc de Triomphe

def arc():
    m = Model()
    x0, z0, x1, z1 = -11, -60, 10, -51
    top = G + 20
    m.box(x0, G, z0, x1, top, z1, SMOOTH_SAND)
    m.box(x0 + 2, G + 15, z0 + 2, x1 - 2, top - 1, z1 - 2, AIR)
    for x in range(-4, 4):                                      # the great arch along the avenue
        m.box(x, G, z0, x, G + 7 + round(4 * math.sqrt(1 - ((x + .5) / 4.3) ** 2)), z1, AIR)
    for z in range(-58, -52):                                   # the small one across it
        m.box(x0, G, z, x1, G + 4 + round(3 * math.sqrt(1 - ((z + 55.0 + .5) / 3.3) ** 2)), z, AIR)
    for y, block in ((G + 13, QUARTZ), (G + 18, QUARTZ)):       # the ledges run round it, one block out
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                    m.put(x, y, z, (44, 15) if y == G + 13 else block)
    for x in range(x0, x1 + 1):                                 # shields on the attic
        for z in (z0, z1):
            if (x - x0) % 3 == 1:
                m.box(x, G + 15, z, x, G + 16, z, CUT_SAND)
    for z in range(z0 + 1, z1, 3):
        for x in (x0, x1):
            m.box(x, G + 15, z, x, G + 16, z, CUT_SAND)
    for sx in (-9, 5):                                          # the four groups of figures beside the arch
        for z, out in ((z1 + 1, 1), (z0 - 1, -1)):
            m.box(sx, G, z, sx + 3, G + 1, z, CUT_SAND)
            m.box(sx + 1, G + 2, z, sx + 2, G + 5, z, QUARTZ)
            m.put(sx, G + 2, z, QUARTZ); m.put(sx + 3, G + 4, z, QUARTZ); m.put(sx + 3, G + 3, z, QUARTZ); m.put(sx + 1, G + 6, z, QUARTZ)
    m.box(x0, top, z0, x1, top, z1, SAND)                       # the terrace on top and its parapet
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                m.put(x, top, z, QUARTZ)
                if (x + z) % 4:
                    m.put(x, top + 1, z, (44, 7))
                else:
                    m.put(x, top + 1, z, SMOOTH_SAND)
    m.box(-5, top + 1, -57, -4, top + 2, -54, SMOOTH_SAND); m.box(3, top + 1, -57, 4, top + 2, -54, SMOOTH_SAND)
    pad(m, -8, top, -55); pad(m, 7, top, -55)
    return m


# ---------------------------------------------------------------- Sacré-Coeur on its hill

def dome(m, cx, cz, y, radius, tall, block, rib):
    for h in range(tall + 1):
        t = h / tall
        r = radius * math.sqrt(max(0, 1 - t ** 2.4))
        if r > .6:
            m.round(cx, cz, y + h, r, rib if h % 3 == 2 else block, inner=r - 1.7 if h < tall - 2 else -1)


def sacre_coeur():
    m = Model()
    y = 25
    m.box(-54, y, -75, -39, y + 11, -62, QUARTZ)
    m.box(-52, y, -73, -41, y + 9, -64, DARK)
    m.box(-52, y, -61, -41, y + 7, -59, QUARTZ)                 # the porch with its three arches
    for a, b, high in ((-51, -50, 3), (-48, -45, 4), (-43, -42, 3)):
        m.box(a, y, -61, b, y + high, -59, AIR); m.box(a, y, -62, b, y + high, -62, POST)
        for x in (a, b) if b - a > 1 else ():                   # the shoulders of the middle arch
            m.box(x, y + high, -61, x, y + high, -59, QUARTZ)
    for tail, way in ((-50, -1), (-43, 1)):                     # two riders of green bronze over the porch, facing out
        for n in range(3):
            m.put(tail + way * n, y + 10, -60, (168, 1))
            if n != 1:
                m.put(tail + way * n, y + 9, -60, (168, 1))
        m.put(tail + way * 2, y + 11, -60, (168, 1)); m.put(tail + way, y + 11, -60, (168, 2)); m.put(tail + way, y + 12, -60, (168, 2))
    for x in range(-52, -40):
        m.put(x, y + 8, -59, (44, 7)); m.put(x, y + 8, -61, (44, 7)); m.put(x, y + 8, -60, (44, 7))
    for x in range(-55, -37):                                   # a ledge round the roof
        for z in range(-76, -60):
            if x in (-55, -38) or z in (-76, -61):
                m.put(x, y + 11, z, (44, 15))
    for z in range(-73, -62, 3):                                # tall windows down the sides
        for x in (-54, -39):
            m.box(x, y + 3, z, x, y + 7, z, (160, 3))
    for x in (-50, -47, -46, -43):
        m.box(x, y + 9, -62, x, y + 10, -62, (160, 3))
    for cx, cz in ((-52, -73), (-41, -73), (-52, -64), (-41, -64)):   # four small domes round the great one
        for h in range(12, 15):
            m.round(cx + .5, cz + .5, y + h, 2.3, PILLAR if h < 14 else QUARTZ, inner=1.2)
        dome(m, cx + .5, cz + .5, y + 15, 2.4, 5, QUARTZ, (1, 4))
        m.put(cx, y + 20, cz, QUARTZ); m.put(cx, y + 21, cz, (139, 0))
    for h in range(12, 18):
        m.round(-46, -68, y + h, 5.2, QUARTZ, inner=3.9)
        if h in (14, 15, 16):
            for n in range(12):
                a = math.pi * n / 6 + math.pi / 12
                m.put(math.floor(-46 + 4.7 * math.cos(a)), y + h, math.floor(-68 + 4.7 * math.sin(a)), (160, 3))
    m.round(-46, -68, y + 18, 6.0, (44, 15), inner=4.4)
    dome(m, -46, -68, y + 18, 5.2, 11, QUARTZ, (1, 4))
    m.box(-47, y + 28, -69, -46, y + 31, -68, QUARTZ); m.box(-47, y + 32, -69, -46, y + 32, -68, (44, 7))
    return m


# ---------------------------------------------------------------- the Moulin Rouge at the foot of the hill

RED, RED_WOOL = (159, 14), (35, 14)


def moulin():
    m = Model()
    x0, z0, x1, z1 = -55, -37, -40, -29
    m.box(x0, G, z0, x1, G + 6, z1, RED)
    m.box(x0 + 1, G, z0 + 1, x1 - 1, G + 5, z1 - 1, DARK)
    for x in range(x0 + 1, x1, 3):
        m.box(x, G + 1, z1, x + 1, G + 3, z1, PANE)
    m.box(-49, G, z1, -46, G + 3, z1, POST); m.box(-48, G, z1, -47, G + 2, z1, DARK)
    for x in range(x0, x1 + 1):                                 # the sign over the door, and an awning
        m.put(x, G + 5, z1 + 1, (35, 4) if x % 2 else RED_WOOL)
        m.put(x, G + 4, z1 + 1, (44, 12))
    m.box(x0, G + 7, z0, x1, G + 7, z1, (43, 0))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                m.put(x, G + 8, z, (44, 4) if (x + z) % 3 else (45, 0))
    cx, cz = -47, -33
    for h in range(8, 19):                                      # the mill on its roof
        m.round(cx, cz, G + h, 3.6 - (h - 8) * .1, RED if h % 4 else RED_WOOL, inner=2.0)
    for h, r in ((19, 3.6), (20, 2.9), (21, 2.0), (22, 1.0)):
        m.round(cx, cz, G + h, r, POST)
    hub, face = G + 17, cz + 4
    m.box(-48, hub, cz + 2, -47, hub + 1, face, POST)
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):         # four sails, each a spar with a cloth under it
        x, y = (-47 if sx > 0 else -48), (hub + 1 if sy > 0 else hub)
        strut(m, (x, y, face), (x + 8 * sx, y + 8 * sy, face), POST)
        for n in range(2, 9):
            cloth = RED_WOOL if n % 2 else (35, 0)
            for d in (1, 2):
                m.setdefault((x + n * sx, y + n * sy - d * sy, face), cloth)
    return m


# ---------------------------------------------------------------- houses

SHOPS = ((159, 13), (159, 14), (159, 11), (5, 5), (159, 10))
CLOTHS = ((35, 13), (35, 14), (35, 11), (35, 1), (35, 10))


def house(x0, z0, x1, z1, storeys, seed=0, wall=CREAM, trim=QUARTZ, cut=2, arcade=False, pads=()):
    """A block of Paris houses: shops under awnings, tall windows with balconies, a zinc roof with a flat ridge to run on.
    Returns the model and the course of the ridge."""
    m = Model()
    def held(x, z, d=0):
        if not (x0 + d <= x <= x1 - d and z0 + d <= z <= z1 - d):
            return False
        return min(x - x0, x1 - x) + min(z - z0, z1 - z) >= cut + d
    def deep(x, z):
        d = 0
        while held(x, z, d + 1):
            d += 1
        return d
    eave = G + 5 + 4 * storeys
    ridge = eave + 3
    cells = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if held(x, z)]
    outward = lambda x, z: [(dx, dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if not held(x + dx, z + dz)]
    for x, z in cells:
        d, out = deep(x, z), outward(x, z)
        if out:
            flat_x = any(dz for _, dz in out)
            u, long = (x - x0, x1 - x0 + 1) if flat_x else (z - z0, z1 - z0 + 1)
            shift = ((long - 2) % 4) // 2
            bay = (u - 1 - shift) % 4 in (1, 2) and 1 < u < long - 2 and len(out) == 1
            number = (u - 1 - shift) // 4 + (0 if flat_x else 7) + seed
            dx, dz = out[0]
            for y in range(G, eave):
                r = y - G
                if r < 5:
                    if arcade:
                        block = wall if not bay or r == 4 else AIR
                        if bay and r < 4:
                            m.put(x - dx, y, z - dz, DARK)
                    elif bay:
                        block = SHOPS[number % 5] if r in (0, 4) else PANE
                    else:
                        block = trim if r == 4 else (SMOOTH_SAND if wall == CREAM else (43, 0))
                else:
                    s = (r - 5) % 4
                    block = (PANE if s < 3 else trim) if bay else (trim if s == 3 else wall)
                m.put(x, y, z, block)
            if bay and not arcade:                              # the awning of a shop
                m.put(x + dx, G + 4, z + dz, (126, 9)); m.put(x + dx, G + 5, z + dz, (171, CLOTHS[number % 5][1]))
            for storey in ((1, storeys - 1) if storeys > 2 else (1,)):      # the balconies of the second floor and the top
                y = G + 5 + 4 * storey
                if len(out) == 1 and 1 < u < long - 2 and not arcade:
                    m.put(x + dx, y - 1, z + dz, (44, 15)); m.put(x + dx, y, z + dz, BARS)
            for dx, dz in out:
                m.put(x + dx, eave - 1, z + dz, (44, 15))
            m.put(x, eave, z, ZINC)
            if bay and storeys > 1:                             # a dormer over each bay
                m.put(x, eave, z, trim); m.put(x, eave + 1, z, PANE); m.put(x, eave + 2, z, (44, 7))
        elif d == 1:
            m.box(x, G, z, x, eave, z, DARK)
            m.box(x, eave + 1, z, x, eave + 2, z, ZINC)
        else:
            m.put(x, ridge, z, IRON if d == 2 else ZINC)
            m.put(x, ridge - 1, z, DARK)
    return m, ridge


def chimney(m, x, z, y, along_x=True, long=4):
    """A stack of cobblestone with a row of clay pots."""
    for n in range(long):
        px, pz = (x + n, z) if along_x else (x, z + n)
        m.box(px, y, pz, px, y + 2, pz, COBBLE)
        m.put(px, y + 3, pz, (140, 0) if n % 2 == 0 else (44, 3))


def skylight(m, x, z, y):
    m.box(x, y, z, x + 3, y, z + 2, (1, 6)); m.box(x + 1, y, z + 1, x + 2, y, z + 1, GLASS)


ROOF_PADS = {"block-west": -15, "block-east": 14}


def city():
    """The blocks of houses, and the ridge of each."""
    out = {}
    for name, box, storeys, seed, wall in (("block-west", (-28, -48, -11, -29), 4, 0, CREAM), ("block-east", (10, -48, 27, -29), 3, 3, SMOOTH_SAND),
                                     ("block-hill", (-32, -78, -15, -55), 3, 2, SMOOTH_SAND), ("block-louvre", (14, -78, 31, -55), 4, 1, CREAM)):
        m, ridge = house(*box, storeys, seed, wall)
        x0, z0, x1, z1 = box
        y = ridge + 1
        chimney(m, x0 + 4, z0 + 4, y); chimney(m, x1 - 7, z0 + 4, y)
        if name != "block-east":                                # the corner by the avenue is left to the jump pad
            chimney(m, x0 + 3, z1 - 3, y)
        if name != "block-west":
            chimney(m, x1 - 6, z1 - 3, y)
        skylight(m, (x0 + x1) // 2 - 1, (z0 + z1) // 2 - 4, ridge)
        if name in ROOF_PADS:
            pad(m, ROOF_PADS[name], ridge, -34)
        out[name] = m, ridge
    return out


# ---------------------------------------------------------------- the Louvre

def louvre():
    m, ridge = house(33, -78, 54, -69, 2, 0, wall=SMOOTH_SAND, trim=CUT_SAND, cut=0, arcade=True)
    wing, _ = house(49, -68, 54, -29, 2, 0, wall=SMOOTH_SAND, trim=CUT_SAND, cut=0, arcade=True)
    m.update(wing)
    for cx, cz in ((51.5 + .5, -73.5 + .5), (51.5 + .5, -31.5)):    # a domed pavilion at each end of the wing
        a, b = int(cx - 3), int(cz - 3)
        m.box(a, G + 13, b, a + 5, G + 18, b + 5, SMOOTH_SAND)
        for x in (a + 1, a + 4):
            m.box(x, G + 14, b, x, G + 16, b, PANE); m.box(x, G + 14, b + 5, x, G + 16, b + 5, PANE)
        for z in (b + 1, b + 4):
            m.box(a, G + 14, z, a, G + 16, z, PANE)
        for h, i in ((19, 0), (20, 0), (21, 1), (22, 1), (23, 2)):
            m.box(a + i, G + h, b + i, a + 5 - i, G + h, b + 5 - i, ZINC)
        m.put(a + 2, G + 24, b + 2, (41, 0)); m.put(a + 3, G + 24, b + 3, (41, 0)); m.put(a + 2, G + 24, b + 3, (41, 0)); m.put(a + 3, G + 24, b + 2, (41, 0))
    return m


PYRAMID = (34, -55, 47, -42)


def pyramid():
    m = Model()
    x0, z0, x1, z1 = PYRAMID
    for h in range(6):
        a, b, c, d = x0 + h, z0 + h, x1 - h, z1 - h
        for x in range(a, c + 1):
            for z in range(b, d + 1):
                on_x, on_z = x in (a, c), z in (b, d)
                if on_x or on_z:
                    u = (z - b) if on_x else (x - a)
                    m.put(x, G + h, z, QUARTZ if on_x and on_z else (95, 3) if (u + 2 * h) % 4 else (95, 0))
    m.box(x0 + 4, G + 4, z0 + 4, x1 - 4, G + 4, z1 - 4, (95, 0))     # carries the tip
    mid = (x0 + x1) // 2
    for z, s in ((z0, 1), (z1, -1)):                            # a way in from the north and from the south
        for h in range(4):
            m.box(mid, G, z + s * h, mid + 1, G + 2, z + s * h, AIR)
        for h in range(3):
            m.box(mid - 1, G + h, z + s * h, mid - 1, G + 2, z + s * h, QUARTZ); m.box(mid + 2, G + h, z + s * h, mid + 2, G + 2, z + s * h, QUARTZ)
        m.box(mid - 1, G + 3, z + s, mid + 2, G + 3, z + 2 * s, QUARTZ) if s == 1 else m.box(mid - 1, G + 3, z + 2 * s, mid + 2, G + 3, z + s, QUARTZ)
    return m


# ---------------------------------------------------------------- bridges, half of each, as the turn brings the other half

def bridge(x0, x1, grand=False):
    m = Model()
    rail = QUARTZ if grand else BRICKS
    for z in range(-13, 0):
        m.box(x0, STREET, z, x1, STREET, z, (1, 6)); m.box(x0 + 1, STREET, z, x1 - 1, STREET, z, (5, 1) if grand else (4, 0))
        if z % 3 == 0:
            m.box(x0 + 1, STREET, z, x1 - 1, STREET, z, (5, 5) if grand else (1, 5))
        for x in (x0, x1):
            m.put(x, STREET + 1, z, (44, 7) if grand else (139, 0))
        if z >= -8:                                             # the arch over the river
            under = STREET - 1 - round(3 * (1 - math.sqrt(max(0, 1 - ((abs(z + .5) / 8) ** 2)))))
            m.box(x0, under, z, x1, STREET - 1, z, rail)
    m.box(x0, BED + 1, -9, x1, STREET - 1, -9, AIR)
    m.box(x0, QUAY + 1, -9, x0 + 1, STREET - 1, -9, rail); m.box(x1 - 1, QUAY + 1, -9, x1, STREET - 1, -9, rail)
    if grand:                                                   # a pylon with a gilded group on either side of its head
        for x in (x0 - 1, x1):
            m.box(x, STREET + 1, -15, x + 1, STREET + 8, -14, QUARTZ)
            m.box(x, STREET + 2, -15, x + 1, STREET + 6, -14, PILLAR)
            m.box(x, STREET + 9, -15, x + 1, STREET + 9, -14, (41, 0)); m.put(x, STREET + 10, -15, (41, 0)); m.put(x + 1, STREET + 10, -14, (41, 0)); m.put(x, STREET + 11, -15, (41, 0))
    if not grand:                                               # half of the pad under the middle of the tower
        m.box(-2, STREET, -2, 1, STREET, -1, (1, 6)); m.box(-1, STREET, -1, 0, STREET, -1, PAD)
    for x in (x0, x1):
        for z in (-11, -6, -1):
            m.box(x, STREET + 1, z, x, STREET + 2, z, rail); m.put(x, STREET + 3, z, (101, 0) if not grand else (41, 0)); m.put(x, STREET + 4, z, (50, 5))
    return m


# ---------------------------------------------------------------- a river boat, a Métro train, the mouth of the Métro

def boat(x0=11, z0=-7):
    m = Model()
    long, wide = 18, 5
    for u in range(long):
        narrow = 2 if u in (0, long - 1) else 1 if u in (1, long - 2) else 0
        for v in range(narrow, wide - narrow):
            rim = v in (narrow, wide - narrow - 1) or u in (0, long - 1)
            m.put(x0 + u, WATER, z0 + v, POST)
            m.put(x0 + u, WATER + 1, z0 + v, QUARTZ if rim else DECK)
            if rim and 1 < u < long - 2 and u not in (8, 9):
                m.put(x0 + u, WATER + 2, z0 + v, (44, 7))
    for u in (3, 7, 10, 14):                                    # posts and a glass roof
        for v in (0, wide - 1):
            m.box(x0 + u, WATER + 2, z0 + v, x0 + u, WATER + 4, z0 + v, (101, 0))
    for u in range(3, 15):
        for v in range(wide):
            m.put(x0 + u, WATER + 5, z0 + v, (95, 3) if 0 < v < wide - 1 else (1, 6))
    for u in (5, 12):
        m.box(x0 + u, WATER + 2, z0 + 2, x0 + u, WATER + 2, z0 + 2, (44, 1))
    m.put(x0 + 16, WATER + 2, z0 + 2, (85, 0)); m.put(x0 + 16, WATER + 3, z0 + 2, (35, 14))
    return m


def train(x0):
    """A carriage across the middle of the tunnel with open doors, half of it."""
    m = Model()
    for z in range(-10, 0):
        for x in range(x0, x0 + 4):
            m.put(x, 3, z, (5, 1))
            if x in (x0, x0 + 3) or z == -10:
                door = z in (-7, -6, -2, -1) and x in (x0, x0 + 3)
                if not door:
                    m.put(x, 4, z, (159, 13)); m.put(x, 5, z, PANE if z % 5 else (159, 13)); m.put(x, 6, z, (159, 0))
            m.put(x, 7, z, (159, 0))
    m.box(x0 + 1, 4, -10, x0 + 2, 6, -10, AIR)
    return m


def metro_mouth(west=True):
    """The green ironwork round a stair to the Métro, with its sign over the way in."""
    m = Model()
    X = (lambda x: x) if west else (lambda x: -1 - x)
    green = (159, 13)
    for x in range(-46, -33):
        for z in (-24, -20):
            m.put(X(x), G, z, green if x % 3 == 0 else (113, 0)); m.put(X(x), G + 1, z, (113, 0)) if x % 3 == 0 else None
    for z in range(-24, -19):
        m.put(X(-33), G, z, green); m.put(X(-33), G + 1, z, (113, 0))
    for z in (-24, -20):
        m.box(X(-47), G, z, X(-47), G + 4, z, green); m.put(X(-47), G + 5, z, (35, 14))
    m.box(X(-47), G + 4, -23, X(-47), G + 4, -21, (35, 4)); m.box(X(-47), G + 5, -23, X(-47), G + 5, -21, green)
    m.put(X(-47), G + 4, -22, (35, 13))
    return m


def metro_stair(west=True):
    m = Model()
    X = (lambda x: x) if west else (lambda x: -1 - x)
    from ground import metro
    for x in range(-45, -31):
        for z in range(-23, -20):
            here, before = metro(x, z), metro(x - 1, z)
            if here is not None and before is not None and here < before:
                m.put(X(x), here + 1, z, (109, WEST_UP if west else EAST_UP))
    return m


# ---------------------------------------------------------------- the balloon of the observers

def balloon():
    m = Model()
    cx, cz, y = -83, 1, 46
    m.box(-89, y - 1, -5, -78, y - 1, 6, DECK)
    for x in range(-89, -77):
        for z in range(-5, 7):
            if x in (-89, -78) or z in (-5, 6):
                m.put(x, y - 1, z, POST); m.put(x, y, z, (188, 0) if x == -78 else (5, 1)); m.put(x, y + 1, z, (171, 14)) if x != -78 else None
    for x in (-89, -78):
        for z in (-5, 6):
            m.box(x, y, z, x, y + 15, z, (85, 0))
    for h in range(0, 24):
        t = h / 23
        r = 3.2 + 8.3 * math.sin(math.pi * min(1, .12 + t * .86)) ** .8
        for x in range(-97, -69):
            for z in range(-13, 15):
                far = math.hypot(x + .5 - cx, z + .5 - cz)
                if r - 1.4 < far <= r or (h == 23 and far <= r) or (h == 22 and far <= r and far > r - 3):
                    turn = int((math.atan2(z + .5 - cz, x + .5 - cx) / math.pi + 1) * 8) % 2
                    m.put(x, y + 15 + h, z, (41, 0) if h in (10, 11) else (35, 11) if turn else (35, 3) if h % 7 == 3 else (35, 11 if h < 4 else 0 if not turn else 11))
    return m


# ---------------------------------------------------------------- what stands in the streets, each about its own 0, 0, 0

GREEN, LOG, LEAVES, OAK_FENCE = (159, 13), (17, 0), (18, 4), (191, 0)


def tree(tall=4, reach=2):
    m = Model()
    m.box(0, 0, 0, 0, tall + 1, 0, LOG)
    for y in range(tall, tall + 4):
        r = reach if y < tall + 3 else reach - 1
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if abs(x) + abs(z) < 2 * r or (r == 1 and x * z == 0):
                    m.setdefault((x, y, z), LEAVES)
    return m


def lamp():
    m = Model()
    m.put(0, 0, 0, (139, 0)); m.box(0, 1, 0, 0, 3, 0, OAK_FENCE); m.put(0, 4, 0, (50, 5))
    return m


def column():
    """A Morris column: a round advertising pillar with a green cap."""
    m = Model()
    for x in range(-1, 2):
        for z in range(-1, 2):
            if x * z == 0:
                m.box(x, 0, z, x, 0, z, GREEN)
                m.box(x, 1, z, x, 3, z, GREEN)
                m.put(x, 4, z, GREEN); m.put(x, 5, z, (44, 0) if x or z else GREEN)
            else:
                m.put(x, 4, z, (44, 8))
    for n, (x, z) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        m.put(x, 2, z, ((35, 4), (35, 14), (35, 3), (35, 0))[n]); m.put(x, 3, z, ((35, 14), (35, 0), (35, 4), (35, 1))[n])
    m.put(0, 6, 0, (139, 0))
    return m


def kiosk():
    """A newspaper stand, open to the south."""
    m = Model()
    m.box(-2, 0, -1, 2, 2, 1, GREEN); m.box(-1, 1, 1, 1, 2, 1, AIR); m.box(-1, 1, 0, 1, 2, 0, AIR)
    m.box(-1, 0, 1, 1, 0, 1, (5, 1))
    for x, colour in ((-1, 0), (0, 14), (1, 4)):
        m.put(x, 1, 0, (35, colour))
    m.box(-2, 3, -1, 2, 3, 1, GREEN)
    for x in range(-2, 3):
        m.put(x, 3, 2, (44, 15 if x % 2 else 12))
    m.box(-1, 4, 0, 1, 4, 0, (44, 0))
    return m


def car(colour):
    m = Model()
    body, tyre = (159, colour), (35, 15)
    for z in range(0, 6):
        for x in range(0, 3):
            m.put(x, 0, z, tyre if x != 1 and z in (1, 4) else body)
            if 1 <= z <= 4:
                m.put(x, 1, z, body if z == 4 else (95, 15) if x != 1 or z in (1, 3) else body)
    for x in range(3):
        for z in (2, 3, 4):
            m.put(x, 2, z, (44, 0) if colour != 14 else (44, 1))
        m.put(x, 1, 5, (44, 0)); m.put(x, 1, 0, (44, 0))
    return m


def cafe(colour):
    """Two tables with chairs, one of them under a parasol."""
    m = Model()
    for x in (0, 5):
        m.put(x, 0, 0, OAK_FENCE); m.put(x, 1, 0, (72, 0) if x else OAK_FENCE)
        m.put(x - 1, 0, 0, (134, WEST_UP)); m.put(x + 1, 0, 0, (134, EAST_UP))
    m.box(0, 2, 0, 0, 2, 0, OAK_FENCE)
    for a in range(-1, 2):
        for b in range(-1, 2):
            m.put(a, 3, b, (35, colour) if a * b == 0 else (35, 0))
    m.put(0, 4, 0, (171, colour))
    return m


def bench():
    m = Model()
    for x in range(3):
        m.put(x, 0, 0, (134, NORTH_UP))
    return m


def books():
    """The green boxes of a second-hand bookseller on the wall over the quay, lids up."""
    m = Model()
    for x in range(5):
        m.put(x, 0, 0, GREEN)
        m.put(x, 1, 0, (47, 0) if x % 2 else GREEN)
    return m


def planter():
    m = Model()
    m.box(0, 0, 0, 1, 0, 3, (43, 0)); m.box(0, 1, 0, 1, 1, 3, LEAVES)
    return m


THINGS = {"tree": tree(), "tree-tall": tree(5, 3), "lamp": lamp(), "column": column(), "kiosk": kiosk(), "car-red": car(14), "car-blue": car(3), "car-cream": car(4),
          "cafe-red": cafe(14), "cafe-green": cafe(13), "bench": bench(), "books": books(), "planter": planter()}
HILL = 25
PLACES = [                                                      # thing, x, course, z
    *[("tree", x, G, z) for x in (-7, 6) for z in (-46, -40)], *[("planter", x, G, z) for x in (-5, 3) for z in (-46, -39)],
    ("tree", -52, G, -17), ("tree", -28, G, -17), ("tree", 26, G, -17), ("tree", 49, G, -17), ("tree", 53, G, -25),
    *[("lamp", x, G, -16) for x in (-48, -32, -10, 9, 29, 46)], ("lamp", -8, G, -30), ("lamp", 7, G, -30), ("lamp", 33, G, -56), ("lamp", 33, G, -41),
    ("column", -31, G, -26), ("column", 24, G, -25), ("column", 31, G, -52), ("column", -33, G, -50), ("kiosk", -6, G, -25), ("kiosk", 38, G, -26),
    ("car-red", 28, G, -45), ("car-blue", -31, G, -47), ("car-cream", -31, G, -33), ("car-blue", 28, G, -34), ("car-cream", 9, G, -23), ("car-red", -52, G, -25),
    ("cafe-red", -25, G, -26), ("cafe-green", 15, G, -26), ("cafe-green", -30, G, -52), ("cafe-red", 20, G, -52),
    ("bench", -36, G, -29), ("bench", 42, G, -60), ("bench", 37, G, -60), ("bench", 40, G, -37),
    *[("books", x, G, -14) for x in (-34, -9, 5, 24, 48)],
    ("tree-tall", 42, G, -64), ("tree", 36, G, -31), ("tree", 46, G, -31),
    ("tree", -36, HILL, -74), ("bench", -44, HILL, -57), ("lamp", -51, HILL, -57),
    ("lamp", -12, QUAY + 1, -13), ("lamp", 24, QUAY + 1, -13), ("lamp", -30, QUAY + 1, -13), ("bench", -24, QUAY + 1, -13), ("bench", 18, QUAY + 1, -13),
]


def underground():
    """Lights, benches, pillars and posters of both Métro lines."""
    m = Model()
    for X, wall in ((lambda x: x, 1), (lambda x: -1 - x, 2)):
        for z in (-24, -18, -8, -3):
            m.put(X(-30), 6, z, (50, wall))
        for z in (-22, -18, -9, -4):
            m.box(X(-27), 4, z, X(-27), 7, z, (155, 2)); m.put(X(-27), 4, z, GREEN); m.put(X(-27), 7, z, GREEN)
        for z in (-21, -7):
            m.box(X(-30), 4, z, X(-30), 4, z + 1, (134, EAST_UP + 4 if wall == 2 else WEST_UP + 4))
    return m


def railings():
    """The fence round the city: stone below and iron above, wherever a street ends at the edge."""
    from ground import EAST, NORTH, WEST, surface
    m = Model()
    rim = [(x, NORTH) for x in range(WEST, EAST + 1)] + [(x, z) for x in (WEST, EAST) for z in range(NORTH, 0)]
    for x, z in rim:
        y = QUAY + 1 if z >= -13 else surface(x, z)[0] + 1
        post = (x + z) % 5 == 0
        m.put(x, y, z, BRICKS if post else (43, 0))
        for h in (1, 2):
            m.put(x, y + h, z, BRICKS if post else BARS)
        m.put(x, y + 3, z, (44, 5)) if post else None
    return m


def street():
    m = Model()
    for name, x, y, z in PLACES:
        for (a, b, c), block in THINGS[name].items():
            m[x + a, y + b, z + c] = block
    m.update(railings())
    return m


def furniture():
    """The recipes of what stands in the streets and a piece for each place."""
    recipes, pieces = {}, []
    for name, model in THINGS.items():
        x0, y0, z0 = (min(cell[i] for cell in model) for i in range(3))
        rows = [[x - x0, y - y0, z - z0, *block] for (x, y, z), block in sorted(model.items())]
        recipes[name] = {"kind": "blocks", "parts": [{"name": name, "blocks": rows}]}
        kind = "tree" if name.startswith("tree") else "object"
        pieces += [{"kind": kind, "id": f"{name}-{n}", "recipe": name, "x": x + x0, "z": z + z0, "height": {"at": y + y0}} for n, (placed_name, x, y, z) in enumerate(PLACES) if placed_name == name]
    return recipes, pieces


def pad(m, x, y, z):
    """A jump pad set flush into a floor: an emerald field in a light frame."""
    m.box(x - 2, y, z - 2, x + 2, y, z + 2, (1, 6)); m.box(x - 1, y, z - 1, x + 1, y, z + 1, PAD)
