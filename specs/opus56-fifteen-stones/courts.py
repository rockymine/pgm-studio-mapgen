"""The ground of Fifteen Stones, block by block: the courts, their floors and their faces, and the paint rules that lay them.

Every court is a rectangle in modules of six. Its floor and its face come from a short list of kinds, so two courts differ in kind and never in
colour. A face is read by its depth under the floor and by its place in a bay of six."""
from spec_helpers import solid

DARK, SPRUCE = (5, 5), (5, 1)                                              # dark oak and spruce planks
WHITE, RAKE_X, RAKE_Z = (155, 0), (155, 3), (155, 4)                       # quartz, and quartz pillars lying along x and along z
GREY, STONE, SLATE, INK = (1, 6), (98, 0), (159, 9), (159, 15)             # polished andesite, stone bricks, cyan clay, black clay
MAT, HEM = (24, 2), (159, 13)                                              # smooth sandstone, green clay
MOSS, SOIL = (2, 0), (3, 0)
LOG_UP, LOG_X, LOG_Z = (162, 1), (162, 5), (162, 9)
DARK_STAIR, QUARTZ_STAIR, STONE_STAIR, TILE_STAIR = 164, 156, 109, 114
FENCE = (191, 0)                                                           # dark oak fence

SIDES = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}
INWARD = {"n": 2, "s": 3, "w": 0, "e": 1}                                   # the stair that stands with its back to the court


def tile(blocks):
    """One outline that holds exactly the `blocks`, a set of (x, z), wherever they lie: a drawn pattern in one paint rule. The
    rectangles hang together by lines without width, walked out and back."""
    rows, open_ = {}, {}
    for x, z in blocks:
        rows.setdefault(z, set()).add(x)
    rects = []
    for z in sorted(rows):
        runs, held = set(), rows[z]
        for x in sorted(held):
            if x - 1 not in held:
                start = x
            if x + 1 not in held:
                runs.add((start, x + 1))
        for run in [run for run in open_ if run not in runs or rows.get(z - 1) is None]:
            rects.append((*run, open_.pop(run), last + 1))
        for run in runs:
            open_.setdefault(run, z)
        last = z
    rects += [(*run, z, last + 1) for run, z in open_.items()]
    ring, home = [], None
    for x0, x1, z0, z1 in sorted(rects, key=lambda rect: (rect[2], rect[0])):
        home = home or [x0, z0]
        ring += [home, [x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]]
    return {"type": "polygon", "vertices": ring + [home]}


# ── heights ───────────────────────────────────────────────────────────────────────────────────────────────


class Court:
    def __init__(self, name, x0, z0, x1, z1, top, floor, face, under=None, edged=True):
        self.edged = edged
        self.name, self.x0, self.z0, self.x1, self.z1 = name, x0, z0, x1, z1
        self.top, self.floor, self.face, self.under = top, floor, face, under

    def cells(self):
        return ((x, z) for x in range(self.x0, self.x1) for z in range(self.z0, self.z1))

    def ring(self, x, z):
        """How many blocks x, z lies inside the outline: 0 on it."""
        return min(x - self.x0, self.x1 - 1 - x, z - self.z0, self.z1 - 1 - z)


# ── faces ─────────────────────────────────────────────────────────────────────────────────────────────────

def base(cell, y, face):
    """The footing under every face, on two courses of black: slate between piers, over one course of stone, or between narrow piers."""
    if y <= 2:
        return INK
    if face == "louvre":
        return STONE if y == 4 else SLATE
    return STONE if cell in ((0, 5) if face == "shoji" else (2, 3)) else SLATE


def deck(cell, d, side):
    """The edge of a floor that stands on posts: the lip, beam ends and a beam."""
    return louvre(cell, d, side) if d < 3 else None


def shoji(cell, d, side):
    """Paper screens: white behind a lattice, between posts."""
    if d == 0:
        return (DARK_STAIR, INWARD[side] + 4)
    if d in (1, 5):
        return DARK
    if d in (2, 3, 4):
        return LOG_UP if cell in (0, 5) else FENCE
    if d == 6:
        return (DARK_STAIR, INWARD[side] + 4)
    return None


def plaster(cell, d, side):
    """A white garden wall under a coping of stone, with one square window to a bay."""
    if d == 0:
        return (STONE_STAIR, INWARD[side] + 4)
    if d == 1:
        return GREY
    if d in (2, 3, 4, 5):
        if cell in (2, 3) and d in (3, 4):
            return (DARK_STAIR, INWARD[side] + (4 if d == 3 else 0))
        return WHITE
    if d == 6:
        return (STONE_STAIR, INWARD[side] + 4)
    return None


def louvre(cell, d, side):
    """Beam ends over upright slats, dark and white by turns."""
    if d == 0:
        return (DARK_STAIR, INWARD[side] + 4)
    if d == 1:
        return (162, 5 if side in "we" else 9) if cell % 2 else DARK
    if d == 2:
        return (DARK_STAIR, INWARD[side] + 4)
    if d in (3, 4, 5):
        return LOG_UP if cell in (0, 2, 3, 5) else (QUARTZ_STAIR, INWARD[side] + (4 if d == 3 else 0)) if d != 4 else WHITE
    if d == 6:
        return DARK
    return None


FACES = {"deck": deck, "shoji": shoji, "plaster": plaster, "louvre": louvre}


# ── floors ────────────────────────────────────────────────────────────────────────────────────────────────

def raked(court, x, z, beds):
    """White gravel combed along the court, with a smooth band round every bed of moss. A wide bed has a kerb."""
    ring = court.ring(x, z)
    if ring == 0:
        return DARK
    if ring == 1:
        return GREY
    for x0, z0, x1, z1 in beds:
        inside = min(x - x0, x1 - x, z - z0, z1 - z)
        if inside >= 0:
            return GREY if inside == 0 and x1 - x0 > 4 else MOSS
        if inside == -1:
            return WHITE
    if court.name == "west-lane" and (x + 48, (z - court.z0) % 4) in {(a - 1 + 2 * ((z - court.z0) // 4 % 2), b) for a in (0, 1, -1) for b in (1, 2, 3)}:
        return GREY                                                         # stepping flags of three by three, left and right by turns
    return RAKE_X if court.x1 - court.x0 >= court.z1 - court.z0 else RAKE_Z


HEMS = {14: (4, 9), 12: (4, 7), 6: (0, 5)}                                  # where the hems lie in an inner width, so that both halves are equal


def matted(court, x, z, beds):
    """Straw mats between straight green hems, equal from every side."""
    ring = court.ring(x, z)
    if ring < 2:
        return DARK if ring == 0 else SPRUCE
    across = x - court.x0 - 2 in HEMS[court.x1 - court.x0 - 4] or z - court.z0 - 2 in HEMS[court.z1 - court.z0 - 4]
    return HEM if across else MAT


def boards(court, x, z, stones):
    """A stage of spruce boards with frames of dark oak set into it."""
    return DARK if court.ring(x, z) in (0, 3) else SPRUCE


def mossy(court, x, z, stones):
    ring = court.ring(x, z)
    return MOSS if ring > 1 or not court.edged else GREY if ring else DARK


def flagged(court, x, z, pools):
    """Grey flags: squares of stone brick by turns on a wide court, bands across a narrow way. Round a pool every flag is plain."""
    ring = court.ring(x, z)
    if ring < 2:
        return GREY if ring else DARK
    u, v = (x - court.x0 - 2) // 2, (z - court.z0 - 2) // 2
    if min(court.x1 - court.x0, court.z1 - court.z0) <= 8:
        return STONE if (v if court.z1 - court.z0 > court.x1 - court.x0 else u) % 2 else GREY
    if any(x0 - 1 <= x <= x1 and z0 - 1 <= z <= z1 for x0, z0, x1, z1, _ in pools):
        return GREY
    return GREY if (u + v) % 2 else STONE


FLOORS = {"raked": raked, "matted": matted, "boards": boards, "mossy": mossy, "flagged": flagged}


# ── the ground ────────────────────────────────────────────────────────────────────────────────────────────

class Ground:
    def __init__(self, courts, stairs, stones, pools=(), patches=()):
        self.patches = patches
        self.courts, self.stairs, self.stones, self.pools = courts, stairs, stones, pools
        self.block, self.top, self.gap = {}, {}, {}
        for court in courts:
            for at in court.cells():
                self.top[at] = court.top
                if court.under:
                    self.gap[at] = court.under                             # the air below a floor on posts: first and last course
        for x0, z0, x1, z1, bed in pools:
            for x in range(x0, x1):
                for z in range(z0, z1):
                    self.top[x, z] = bed
                    self.block[x, bed, z] = SLATE
        for x0, z0, x1, z1, foot, way in stairs:                           # a flight climbs toward `way`, one course to a row
            for x in range(x0, x1):
                for z in range(z0, z1):
                    step = {"s": z - z0, "n": z1 - 1 - z, "e": x - x0, "w": x1 - 1 - x}[way]
                    self.top[x, z] = foot + 1 + step
                    self.block[x, foot + 1 + step, z] = (STONE_STAIR, {"e": 0, "w": 1, "s": 2, "n": 3}[way])
                    for y in range(foot, foot + 1 + step):
                        self.block[x, y, z] = STONE
        for court in courts:
            self.lay_floor(court)
        for court in courts:
            self.lay_faces(court)

    def solid(self, x, y, z):
        """Whether ground fills x, y, z, on either side: the far side is the half turn."""
        at = (x, z) if (x, z) in self.top else (-x - 1, -z - 1)
        low, high = self.gap.get(at, (99, 0))
        return y <= self.top.get(at, -1) and not low <= y <= high

    def lay_floor(self, court):
        stones = [s for s in self.stones if court.x0 <= s[0] < court.x1 and court.z0 <= s[1] < court.z1]
        for x, z in court.cells():
            if self.top[x, z] != court.top:
                continue
            own = next((patch for patch in self.patches if patch.top == court.top and patch.ring(x, z) >= 0), court)
            laid = FLOORS[own.floor](own, x, z, self.pools if own.floor == "flagged" else stones)
            self.block[x, court.top, z] = laid
            if court.under:
                self.block[x, court.under[0] - 1, z] = flagged(court, x, z, ())
            for d in (1, 2):
                self.block[x, court.top - d, z] = DARK if court.under else SOIL if laid in (MOSS, SOIL) else STONE

    def lay_faces(self, court):
        for side, (dx, dz) in SIDES.items():
            along = range(court.x0, court.x1) if dz else range(court.z0, court.z1)
            line = {"n": court.z0, "s": court.z1 - 1, "w": court.x0, "e": court.x1 - 1}[side]
            for n, a in enumerate(along):
                x, z = (a, line) if dz else (line, a)
                if self.top[x, z] != court.top:
                    continue
                shown = [y for y in range(court.top, 0, -1) if self.solid(x, y, z) and not self.solid(x + dx, y, z + dz)]
                if not shown or (len(shown) < 2 and shown[0] == court.top):
                    continue
                step = shown[0] == court.top and self.solid(x + dx, shown[-1] - 1, z + dz) and len(shown) < 8
                for y in shown:
                    d = court.top - y
                    if court.under and y == court.under[0] - 1:
                        self.block[x, y, z] = GREY
                        continue
                    if any(x0 <= x + dx < x1 and z0 <= z + dz < z1 for x0, z0, x1, z1, _ in self.pools):
                        laid = GREY                                         # the rim of a pool is plain all the way down
                    elif step and d:                                          # a low step between two courts stays plain
                        laid = GREY if d % 2 else STONE
                    elif shown[0] != court.top:                             # a wall beside a floor on posts
                        laid = STONE if n % 6 in (0, 5) else SLATE
                    else:
                        laid = FACES[court.face](n % 6, d, side) or base(n % 6, y, court.face)
                    corner = self.block.get((x, y, z))
                    if d == 0 and laid != GREY and corner and corner[0] in (DARK_STAIR, STONE_STAIR):
                        laid = DARK if court.face != "plaster" else GREY   # the outer corner is whole
                    self.block[x, y, z] = laid
                    if laid == FENCE:
                        self.block.setdefault((x - dx, y, z - dz), WHITE)

    def paint(self):
        """One rule for each block and course, in one drawn outline; equal courses share a rule."""
        layers = {}
        for (x, y, z), block in self.block.items():
            if x >= 0 and (-x - 1, -z - 1) in self.top:                     # the middle is its own image: one half is stated, and the turn lays the other
                continue
            low = self.gap.get((x, z), (0, 0))[0]
            mode = "above" if y == low - 1 else "beside" if y < low else None  # below a floor on posts a rule finds its blocks by the air at them
            layers.setdefault((block, y, mode or ""), set()).add((x, z))
        rules, open_ = [], {}
        for (block, y, mode), cells in sorted(layers.items()):
            key = (block, mode, frozenset(cells))
            if key in open_ and open_[key][1] == y - 1:
                open_[key][1] = y
            else:
                open_[key] = [y, y]
                rules.append((key, open_[key]))
        return [{"id": f"court {block[0]}-{block[1]} at {low}{' ' + mode if mode else ''}", "material": solid(*block), "outline": tile(cells),
                 "masks": [{"kind": "height", "from": low, "to": high},
                           {"kind": "blocks", "blocks": ["air"], "side": mode} if mode else {"kind": "depth", "from": 1}]}
                for (block, mode, cells), (low, high) in rules]
