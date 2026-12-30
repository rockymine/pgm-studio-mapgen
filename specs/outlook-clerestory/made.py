"""What Clerestory builds block by block: church windows that hang in the void, two chapels, a crossing, what stands in a cloister garden, and the
recipes that take the place of the studio's goal marker, spawn pad and observer floor.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Blocks in a part named `cloth` or `pane` are painted in the
team's colour by a rule of the spec."""
import math

BRICK, MOSSY, PIER, CARVED, SLAB, WALL = (98, 0), (98, 1), (1, 6), (98, 3), (44, 5), (139, 0)
PANE, WHITE, CLOTH = (160, 0), (160, 0), (35, 0)                                       # panes are dyed, the inlay stays white
FENCE, TORCH = (191, 0), 50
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


SILL, FIELD, HEAD = 6, 5, 21                                                             # the first bar, a field with its bar, the bar under the head


def glazing(u, y, high, bays=3, bay=7):
    """What a window wall holds at `u` along it and `y` over its foot, or nothing: piers, then in every bay straight fields of the team's glass
    with two by two white inlaid, a pointed head, and a quatrefoil over it."""
    pier = u % bay == 0
    foot = 2 + round(2.6 * abs(math.sin(math.pi * u / bay)))                                # the wall ends below in points under its piers
    if pier:
        return "stone", PIER if y < high else WALL
    if y < foot - 1 or y >= high:
        return None
    x = u % bay - bay / 2
    mid = abs(x) < 1
    if SILL < y < HEAD and (y - SILL) % FIELD:
        return ("inlay", WHITE) if mid and (y - SILL) % FIELD in (2, 3) else ("pane", PANE)
    if HEAD < y <= HEAD + 4 and abs(x) < (3, 2, 2, 1)[y - HEAD - 1]:
        return ("inlay", WHITE) if mid and y - HEAD in (2, 3) else ("pane", PANE)
    if quatrefoil(x, y - (high - 4.5), 1.6):
        return ("inlay", WHITE) if mid and abs(y - (high - 4.5)) < 1 else ("pane", PANE)
    return "stone", BRICK if (u * 3 + y) % 8 else MOSSY


def window(dye, high=33, bays=3, root=3):
    """Two walls of glass that meet in a corner at x 0, z 0 and run along x and along z. y 0 is the tip of the piers."""
    parts = {"stone": {}, "pane": {}, "inlay": {}}
    for u in range(7 * bays + 1):
        for y in range(high + 1):
            found = glazing(u, y, high, bays)
            if found:
                part, block = found
                if part == "pane":
                    block = (160, dye)
                parts[part][u, y, 0] = parts[part][0, y, u] = block
    for k in range(bays + 1):                                                               # the piers stand out on both faces and end in a spike
        u = 7 * k
        for y in range(3, high - 2):
            for off in (-1, 1):
                if (u, off) != (0, 1):
                    parts["stone"][u, y, off] = parts["stone"][off, y, u] = PIER if y % 9 else CARVED
        for y in (high + 1, high + 2):
            parts["stone"][u, y, 0] = parts["stone"][0, y, u] = WALL
    for k in range(bays + 1):                                                               # every pier runs down to the floor of the world
        u = 7 * k
        for y in range(-root, 3):
            parts["stone"][u, y, 0] = parts["stone"][0, y, u] = PIER
            if y < -root + 2:
                for off in (-1, 1):
                    if u:
                        parts["stone"][u, y, off] = parts["stone"][off, y, u] = BRICK
    return recipe("object", **parts)


# ---------------------------------------------------------------- the chapels

def chapel(half=6, tall=6, doors=("north", "west"), altar=True):
    """A square chapel 2 half + 1 across under a steep four sided roof, a tall window in the middle of each closed side and a gate in each open one."""
    wall, pier, pane, inlay, roof, cloth, inside = {}, {}, {}, {}, {}, {}, {}
    sides = {"north": lambda a, o: (a, -half - o), "south": lambda a, o: (a, half + o), "west": lambda a, o: (-half - o, a), "east": lambda a, o: (half + o, a)}
    for name, at in sides.items():
        for a in range(-half, half + 1):
            for y in range(tall):
                x, z = at(a, 0)
                if name in doors and lancet(a, y, 3.9, 5.4):
                    continue
                if name not in doors and abs(a) < half and y and lancet(a if half < 6 else abs(a) - 2.5, y - 1, 3.4 if half >= 6 else 4.4, tall - 1):
                    b = a if half < 6 else abs(a) - 2.5
                    (pane if (abs(b) > .9 or y in (1, 4)) else inlay)[x, y, z] = PANE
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
    pier[0, top, 0] = CARVED                                                                # a finial: a knop, a ring of slabs, a spike
    pier[0, top + 1, 0] = WALL
    for a, b, way in ((1, 0, WEST), (-1, 0, EAST), (0, 1, NORTH), (0, -1, SOUTH)):
        pier[a, top, b] = (109, way)
    pier[0, top + 2, 0] = (44, 5)
    for x in range(-half, half + 1):
        for z in range(-half, half + 1):
            if max(abs(x), abs(z)) == half and (x, tall - 1, z) not in wall:
                wall[x, tall - 1, z] = BRICK
    if altar:                                                                               # a corner sofa round a low table, in the far corner
        far = half - 1
        inside |= {(x, 0, far): (109, SOUTH) for x in range(far - 3, far)}
        inside |= {(far, 0, z): (109, EAST) for z in range(far - 3, far)}
        inside[far, 0, far] = (44, 5)
        inside[far - 2, 0, far - 2] = FENCE
        inside[far - 2, 1, far - 2] = (171, 14)
    else:                                                                                   # the books of the chapel, one stack either side
        inside |= {(x, y, z): (47, 0) for y in (0, 1) for x, z in ((-half + 1, -half + 1), (-half + 1, -half + 2), (-half + 2, -half + 1))}
    for y in range(tall - 1, tall + 2 * half):                                              # a ring of candles on a rod
        inside[0, y, 0] = FENCE
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inside[a, tall - 1, b] = FENCE
        inside[a, tall, b] = (TORCH, 5)
    return recipe("house", wall=wall, pane=pane, inlay=inlay, roof=roof, pier=pier, cloth=cloth, inside=inside)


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

def bed(bush):
    """A square raised bed four across: a stone kerb one block high round the soil, and four tall flowering bushes."""
    across = range(-1, 3)
    kerb = {(x, 0, z): PIER for x in across for z in across if x in (-1, 2) or z in (-1, 2)}
    soil = {(x, 0, z): (2, 0) for x in (0, 1) for z in (0, 1)}
    bloom = {(x, y, z): block for x in (0, 1) for z in (0, 1) for y, block in ((1, (175, bush)), (2, (175, 8)))}
    return recipe("object", kerb=kerb, soil=soil, bloom=bloom)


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


def potted(tree):
    """A tree of a family standing in a pot: the roots at its foot give way to a ring of stone one block high round the trunk."""
    wood = next(part for part in tree["parts"] if part["name"] == "foot")["blocks"][0][3:]
    ring = [[x, 0, z, *PIER] for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z]
    kept = [part for part in tree["parts"] if part["name"] != "foot"]
    return tree | {"parts": [{"name": "foot", "blocks": [[0, 0, 0, *wood]]}, {"name": "pot", "blocks": ring}, *kept]}


def tread(long):
    """A row of brick stairs along z that climb toward -x, a block of the frame's stone at either end."""
    return recipe("object", stair={(0, 0, z): (108, WEST) for z in range(1, long - 1)}, frame={(0, 0, z): PIER for z in (0, long - 1)})


def candle():
    """A tall iron candlestick."""
    return recipe("object", post={(0, 0, 0): WALL, (0, 1, 0): FENCE, (0, 2, 0): FENCE, (0, 3, 0): PIER}, light={(0, 4, 0): (TORCH, 5)})


# ---------------------------------------------------------------- what stands in for the studio's pieces

WOOL_BLOCK = (35, 0)


def marker():
    """A quatrefoil of wool that stands upright in both ways, the shape of the lights in the windows."""
    cells = {}
    for u in range(-3, 4):
        for y in range(0, 7):
            x, up = u, y - 3
            lobes = any(math.hypot(x - a, up - b) <= 1.3 for a, b in ((1.8, 0), (-1.8, 0), (0, 1.8), (0, -1.8)))
            heart = abs(x) <= 1 and abs(up) <= 1
            if lobes or heart:
                cells[u, y, 0] = cells[0, y, u] = WOOL_BLOCK
    return recipe("object", marker=cells)


def pad():
    """The pad a player arrives on: a small quatrefoil flush in the floor, cream with the team's clay at its heart."""
    cells = {}
    for x in range(-2, 3):
        for z in range(-2, 3):
            if max(abs(x), abs(z)) == 2 and min(abs(x), abs(z)) > 0:
                continue
            if x == z == 0 or (abs(x) + abs(z) == 1):
                cells[x, 0, z] = (159, 0)
            elif abs(x) + abs(z) == 2 and max(abs(x), abs(z)) == 2:
                cells[x, 0, z] = (159, 0)
            else:
                cells[x, 0, z] = WOOL_BLOCK
    return recipe("object", pad=cells)


CLAUDE_HEAD = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec"
STUDIO_HEAD = "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"


def stand(r=9):
    """The rose those who watch stand on, a wheel of eight lights about a hub, even so that it is its own image about the middle of the map.

    The point is block 0, 0 and the middle of the map lies at its low corner, so the rose runs from -r - 1 to r. Over it stand the two heads on
    pillars with their names, and four banners in the colours of the teams."""
    stone, pane = {}, {}
    contents = []
    for x in range(-r - 1, r + 1):
        for z in range(-r - 1, r + 1):
            dx, dz = x + .5, z + .5
            far, way = math.hypot(dx, dz), math.atan2(dz, dx)
            if far > r + .6:
                continue
            spoke = min(abs((way - k * math.tau / 8 + math.pi) % math.tau - math.pi) for k in range(8)) * far < .75
            if far > r - .6:
                stone[x, 0, z] = PIER
                stone[x, 1, z] = SLAB
            elif far < 2.9:                                                                 # the hub in the floor's clays
                stone[x, 0, z] = (159, 0) if far < 1.2 or far > 2 else (172, 0)
            elif spoke:
                stone[x, 0, z] = (159, 12)
            elif abs(far - 5.6) < .55:
                stone[x, 0, z] = (159, 0)
            else:
                quarter = int((way + math.pi) / (math.tau / 4)) % 4                         # north west, north east, south east, south west
                pane[x, 0, z] = (95, (4, 13, 14, 11)[quarter] if far > 5.6 else 0)
    props, heads, names, cloth = {}, {}, {}, {}
    for x, head, lines in ((-4, STUDIO_HEAD, [("PGM Studio", "dark_blue")]), (3, CLAUDE_HEAD, [("Claude", "gold")])):
        z = -6
        for y in (1, 2):
            props[x, y, z] = PIER
        heads[x, 3, z] = (144, 1)
        contents.append(("heads", {"at": [x, 3, z], "head": head, "turn": 180}))
        names[x, 2, z + 1] = (68, 3)
        contents.append(("names", {"at": [x, 2, z + 1], "lines": [{"text": text, "color": color, "bold": True} for text, color in lines]}))
    for (x, z, turn), color in zip(((-7, -1, 12), (6, -1, 4)), ("light_gray", "light_gray")):
        pass
    for (x, z, data, dye) in ((-6, -6, 14, "blue"), (5, -6, 2, "red"), (5, 5, 6, "green"), (-6, 5, 10, "yellow")):
        props[x, 1, z] = PIER
        cloth[x, 2, z] = (176, data)
        contents.append(("cloth", {"at": [x, 2, z], "color": dye, "patterns": [{"pattern": "mr", "color": "white"}, {"pattern": "mc", "color": dye}, {"pattern": "bo", "color": "gray"}]}))
    built = recipe("object", pane=pane, stone=stone, props=props, heads=heads, names=names, cloth=cloth)
    for part in built["parts"]:
        mine = [entry for name, entry in contents if name == part["name"]]
        if mine:
            part["contents"] = mine
    return built


GLASS = {"red": 14, "blue": 11, "yellow": 4, "green": 13}
ALL = {**{f"window-{team}": window(dye) for team, dye in GLASS.items()}, "chapel-spawn": chapel(half=6), "chapel-wool": chapel(6, 6, ("south", "east"), altar=False), "crossing": crossing(),
       "bed-red": bed(4), "bed-pink": bed(5), "tomb": tomb(), "screen": screen(), "tread-nave": tread(16), "candle": candle(),
       "marker": marker(), "pad": pad(), "stand": stand()}
