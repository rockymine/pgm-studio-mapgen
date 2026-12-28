"""What Clerestory builds block by block: church windows that hang in the void, two chapels, a crossing and what stands in a cloister garden.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks in a part named `cloth` or `pane` are painted in the
team's colour by a rule of the spec."""
import math

BRICK, MOSSY, PIER, CARVED, SLAB, WALL = (98, 0), (98, 1), (1, 6), (98, 3), (44, 5), (139, 0)
PANE, CLEAR, CLOTH, IRON = (95, 0), (20, 0), (35, 0), (101, 0)
OAK, FENCE, LEAF, DARK_LEAF, TORCH = (5, 5), (191, 0), (18, 4), (18, 5), 50
STAIR, SLATE = 109, 109                                                                     # stone brick
ROOF, RIDGE = 164, (5, 5)                                                                   # dark oak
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


def fill(x0, x1, y0, y1, z0, z1, block):
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


# ---------------------------------------------------------------- glass

def lancet(x, y, wide, tall):
    """Whether a place lies in a pointed window `wide` across with its foot at y 0 and its point at `tall`."""
    half = wide / 2
    spring = tall - wide
    if not 0 <= y < tall or abs(x) >= half:
        return False
    return y < spring or abs(x) < half * (1 - ((y - spring) / wide) ** 1.7)


def quatrefoil(x, y, r):
    """Whether a place lies in four round leaves about 0, 0."""
    return any(math.hypot(x - a, y - b) < r for a, b in ((r * .85, 0), (-r * .85, 0), (0, r * .85), (0, -r * .85)))


def glazing(u, y, high, bays=3, bay=7):
    """What a window wall holds at `u` along it and `y` over its foot, or nothing: piers, pointed lights with a quatrefoil over each, a parapet."""
    pier = u % bay == 0
    foot = 2 + round(2.6 * abs(math.sin(math.pi * u / bay)))                                # the wall ends below in points under its piers
    if pier:
        return "stone", PIER if y < high else WALL
    if y < foot - 1:
        return None
    if y < foot + 2 or y >= high - 1:
        return ("stone", BRICK if (u + y) % 7 else MOSSY) if y < high else None
    x = u % bay - bay / 2
    head = high - 8
    if lancet(x, y - foot - 2, 6.2, head - foot - 2):
        if (y - foot) % 6 == 0:
            return "stone", BRICK
        edge = not lancet(x, y - foot - 2, 4.2, head - foot - 4) or y == foot + 2
        diamond = abs(x) + abs((y - foot) % 6 - 3) < 1.6
        return ("pane", PANE) if edge or diamond else ("clear", CLEAR)
    if quatrefoil(x, y - (high - 4.5), 1.6):
        return "pane", PANE
    return "stone", BRICK if (u * 3 + y) % 8 else MOSSY


def window(high=33, bays=3):
    """Two walls of glass that meet in a corner at x 0, z 0 and run along x and along z. y 0 is the tip of the piers."""
    parts = {"stone": {}, "pane": {}, "clear": {}}
    for u in range(7 * bays + 1):
        for y in range(high + 1):
            found = glazing(u, y, high, bays)
            if found:
                part, block = found
                parts[part][u, y, 0] = parts[part][0, y, u] = block
    for k in range(bays + 1):                                                               # the piers stand out on both faces and end in a spike
        u = 7 * k
        for y in range(3, high - 2):
            for off in (-1, 1):
                if (u, off) != (0, 1):
                    parts["stone"][u, y, off] = parts["stone"][off, y, u] = PIER if y % 9 else CARVED
        for y in (high + 1, high + 2):
            parts["stone"][u, y, 0] = parts["stone"][0, y, u] = WALL
    return recipe("object", **parts)


def rose(r=9):
    """The round window those who watch stand on, laid flat: a wheel of eight lights about a hub. Its y 0 is the floor."""
    stone, pane, clear = {}, {}, {}
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            far, way = math.hypot(x, z), math.atan2(z, x)
            if far > r + .4:
                continue
            spoke = min(abs((way - k * math.tau / 8 + math.pi) % math.tau - math.pi) for k in range(8)) * far < .55
            if far > r - .7:
                stone[x, 0, z] = PIER
                stone[x, 1, z] = SLAB
            elif far < 2.3 or spoke or abs(far - 5.4) < .5:
                stone[x, 0, z] = CARVED if far < 1 else BRICK
            else:
                pane[x, 0, z] = (95, (14, 4, 11, 5)[int((way + math.pi) / math.tau * 8) // 2 % 4]) if far > 5.4 else (95, 0)
    for z in (-5, 5):
        stone[0, 1, z] = stone[0, 0, z] = PIER
    return recipe("object", clear=clear, pane=pane, stone=stone)


# ---------------------------------------------------------------- the chapels

def chapel(half=6, tall=6, doors=("north", "west"), altar=True):
    """A square chapel 2 half + 1 across under a steep four sided roof, a tall window in the middle of each closed side and a gate in each open one."""
    wall, pier, pane, clear, roof, cloth, inside = {}, {}, {}, {}, {}, {}, {}
    sides = {"north": lambda a, o: (a, -half - o), "south": lambda a, o: (a, half + o), "west": lambda a, o: (-half - o, a), "east": lambda a, o: (half + o, a)}
    for name, at in sides.items():
        for a in range(-half, half + 1):
            for y in range(tall):
                x, z = at(a, 0)
                if name in doors and lancet(a, y, 3.9, 5.4):
                    continue
                if name not in doors and abs(a) < half and y and lancet(a if half < 6 else abs(a) - 2.5, y - 1, 3.4 if half >= 6 else 4.4, tall - 1):
                    b = a if half < 6 else abs(a) - 2.5
                    (pane if (abs(b) > .9 or y in (1, 4)) else clear)[x, y, z] = PANE if (abs(b) > .9 or y in (1, 4)) else CLEAR
                    continue
                wall[x, y, z] = MOSSY if (a * 5 + y * 3 + half) % 11 == 0 else BRICK
        for a in (-half, half) if name not in doors else ():                                # buttresses at the corners of the closed sides
            for y in range(tall - 1):
                x, z = at(a, 1)
                pier[x, y, z] = PIER
            x, z = at(a, 1)
            pier[x, tall - 1, z] = (44, 5)
        if name in doors:
            for a in (-3, 3):
                x, z = at(a, 0)
                cloth |= {(x, y, z): CLOTH for y in (1, 2, 3)}
    for x in range(-half - 1, half + 2):
        for z in range(-half - 1, half + 2):
            ring = half + 1 - max(abs(x), abs(z))
            for step in (0, 1):
                y = tall + 2 * ring + step
                if ring > half - 1:
                    y = tall + 2 * (half - 1) + step
                way = (EAST if x < 0 else WEST) if abs(x) > abs(z) else (SOUTH if z < 0 else NORTH)
                roof[x, y, z] = RIDGE if step == 0 and ring else (ROOF, way)
    top = tall + 2 * half
    for y in range(top, top + 3):
        pier[0, y, 0] = WALL
    for x in range(-half, half + 1):
        for z in range(-half, half + 1):
            if max(abs(x), abs(z)) == half and (x, tall - 1, z) not in wall:
                wall[x, tall - 1, z] = BRICK
    if altar:
        for a in (-3, 3):
            inside[a, 0, half - 1] = PIER
            inside[a, 1, half - 1] = (TORCH, 5)
            inside[half - 1, 0, a] = PIER
            inside[half - 1, 1, a] = (TORCH, 5)
    if altar:                                                                               # pews that look to the altar corner
        for z in (-half + 2, -half + 4):
            inside |= {(x, 0, z): (164, NORTH) for x in range(-half + 1, -1)}
    else:                                                                                   # the books of the chapel
        inside |= {(x, y, z): (47, 0) for y in (0, 1) for x, z in ((-half + 1, -half + 1), (-half + 2, -half + 1), (-half + 1, -half + 2))}
    for y in range(tall - 1, tall + 2 * half):                                              # a ring of candles on a rod
        inside[0, y, 0] = FENCE
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inside[a, tall - 1, b] = FENCE
        inside[a, tall, b] = (TORCH, 5)
    return recipe("house", wall=wall, pane=pane, clear=clear, roof=roof, pier=pier, cloth=cloth, inside=inside)


def crossing(reach=9):
    """Four piers with pointed arches between them and two ribs that cross over the middle, open to the sky. x 0, z 0 is a corner of four blocks."""
    stone, pier, light = {}, {}, {}
    even = lambda a: a if a >= 0 else -a - 1                                                # the image of a block about the corner of four
    for x in range(-reach - 2, reach + 2):
        for z in range(-reach - 2, reach + 2):
            a, b = even(x), even(z)
            if a >= reach - 1 and b >= reach - 1 and a + b < 2 * reach + 2:
                for y in range(13):
                    pier[x, y, z] = CARVED if y in (0, 8) else PIER
                if a == b == reach:
                    pier |= {(x, 13, z): PIER, (x, 14, z): WALL, (x, 15, z): WALL}
                elif a + b < 2 * reach + 1:
                    pier[x, 13, z] = PIER if a == b else SLAB
            for along, across in ((a, b), (b, a)):
                if across == reach and along < reach - 1:                                   # the four arches
                    under = 12 - 5 * (along / (reach - 1)) ** 2.2
                    for y in range(math.ceil(under), 14):
                        stone[x, y, z] = MOSSY if (x * 3 + z * 5 + y) % 9 == 0 else BRICK
                    if along % 3 == 0:
                        stone[x, 14, z] = WALL
            if abs(a - b) == 0 and a < reach - 1:                                           # the ribs
                y = 13 + round(4 * (1 - (a / (reach - 1)) ** 1.8))
                stone[x, y, z] = stone[x, y - 1, z] = PIER
                if a < reach - 2:
                    stone[x, y, z] = PIER
            if abs(a - b) == 1 and max(a, b) < reach:
                y = 13 + round(4 * (1 - (max(a, b) / (reach - 1)) ** 1.8))
                stone[x, y, z] = PIER
    for x in (-1, 0):
        for z in (-1, 0):
            for y in (13, 14, 15):
                light[x, y, z] = FENCE
            light[x, 12, z] = FENCE
    for a in (-2, 1):
        for b in (-1, 0):
            light[a, 12, b] = light[b, 12, a] = FENCE
            light[a, 13, b] = light[b, 13, a] = (TORCH, 5)
    return recipe("object", stone=stone, pier=pier, light=light)


# ---------------------------------------------------------------- the garden

def cypress(tall=9):
    """A narrow dark tree, widest a third of the way up."""
    trunk, crown = {(0, y, 0): (17, 13) for y in range(-1, tall - 1)}, {}
    for y in range(1, tall + 2):
        share = y / tall
        if y < tall:
            crown |= {(x, y, z): DARK_LEAF for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        if .15 < share < .62:
            crown |= {(x, y, z): DARK_LEAF for n, (x, z) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))) if (y + n) % 4}
        if y >= tall - 1:
            crown[0, y, 0] = DARK_LEAF
    return recipe("tree", crown=crown, trunk=trunk)


def roses(long=5):
    """A bed of roses along x in a kerb of slabs."""
    kerb = {(x, 0, z): SLAB for x in range(-1, long + 1) for z in (-1, 0, 1) if x in (-1, long) or z}
    return recipe("object", kerb=kerb, leaf={(x, 0, 0): LEAF for x in range(long)}, bloom={(x, 1, 0): (171, 14 if x % 2 else 6) for x in range(long)})


def tomb():
    """A knight at rest on his tomb, cover for two."""
    base = fill(0, 4, 0, 0, 0, 2, BRICK) | {(x, 1, z): SLAB for x in range(5) for z in (0, 2)}
    man = {(0, 1, 1): (155, 0), (1, 1, 1): (155, 0), (2, 1, 1): (155, 0), (3, 1, 1): (155, 0), (4, 1, 1): (44, 7), (1, 2, 1): (44, 7), (0, 2, 1): (44, 7)}
    return recipe("object", base=base, man=man)


def screen(long=9):
    """A low length of broken arcade along x, cover to stand behind."""
    stone = {}
    for x in range(long):
        high = (4, 5, 5, 4, 4, 3, 2, 3, 1)[x % 9]
        for y in range(high):
            if x % 4 in (1, 2, 3) and 1 <= y <= (3 if x % 4 == 2 else 2):
                continue
            stone[x, y, 0] = PIER if x % 4 == 0 else MOSSY if (x + y) % 4 == 0 else BRICK
    return recipe("object", stone=stone)


def tread(long):
    """A row of brick stairs along z that climb toward -x."""
    return recipe("object", stair={(0, 0, z): (108, WEST) for z in range(long)})


def candle():
    """A tall iron candlestick."""
    return recipe("object", post={(0, 0, 0): WALL, (0, 1, 0): FENCE, (0, 2, 0): FENCE, (0, 3, 0): SLAB}, light={(0, 4, 0): (TORCH, 5)})


def font():
    """A basin of water on eight sides."""
    rim = {(x, 0, z): (STAIR, WEST if x > 0 and abs(z) < 2 else EAST if abs(z) < 2 else NORTH if z > 0 else SOUTH) for x in range(-2, 3) for z in range(-2, 3) if max(abs(x), abs(z)) == 2 and abs(x) + abs(z) < 4}
    rim |= {(x, 0, z): PIER for x in (-1, 1) for z in (-1, 1)}
    return recipe("object", rim=rim, water={(x, 0, z): (9, 0) for x, z in ((0, 1), (0, -1), (1, 0), (-1, 0))}, stem={(0, 0, 0): PIER, (0, 1, 0): WALL, (0, 2, 0): (44, 7)})


ALL = {"window": window(), "rose": rose(), "chapel-spawn": chapel(), "chapel-wool": chapel(5, 6, ("south", "east"), altar=False), "crossing": crossing(), "cypress": cypress(), "cypress-low": cypress(7), "roses": roses(),
       "tomb": tomb(), "screen": screen(), "tread-nave": tread(16), "candle": candle(), "font": font()}
