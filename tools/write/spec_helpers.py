"""Short forms for a `build-spec.py`: solid, cell, bands, fill, recipe, piece, kinds, line, road, oval, between, inside, tile, both_teams.
Put `tools/write` on sys.path to import them."""


# ── materials ─────────────────────────────────────────────────────────────────────────────────────────────

def solid(block, data=0):
    """One block."""
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *palette, rise=2):
    """Patches of the materials in `palette`, about `size` blocks across."""
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise, "palette": list(palette)}


def bands(axis, *rows, ending="hold", **rest):
    """Courses of material along `axis`; each row is (material, thickness). `ending` says what lies past the last."""
    stack = {"bands": [{"material": material, "thickness": thick} for material, thick in rows], "ending": ending}
    return {"kind": "banded", "axis": axis, "stack": stack, **rest}


# ── pieces built of blocks ────────────────────────────────────────────────────────────────────────────────

class Recipe(dict):
    """A recipe of blocks, and the kind of the piece built from it."""

    def __init__(self, piece, parts):
        super().__init__(kind="blocks", parts=parts)
        self.piece = piece


def recipe(label, **parts):
    """The recipe of a piece of kind `label` ("house", "object"). Each part maps (x, y, z) to (id, data); a later part
    wins a place an earlier one also states, and a block None leaves the place empty."""
    seen, rows = set(), []
    for name, blocks in reversed(list(parts.items())):
        kept = {place: block for place, block in blocks.items() if place not in seen}
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items()) if block]})
    return Recipe(label, [part for part in reversed(rows) if part["blocks"]])


def piece(name, x, z, style=None, **rest):
    """A piece at x, z, built from the recipe `style`, or from the one of its own name. `kinds` states its kind."""
    return {"id": name, "kind": None, "recipe": style or name, "x": x, "z": z, **rest}


def kinds(pieces, recipes):
    """Gives every piece without a kind the kind of its recipe; a recipe that states none is a tree's."""
    for entry in pieces:
        if entry["kind"] is None:
            entry["kind"] = getattr(recipes[entry["recipe"]], "piece", "tree")
    return pieces


def fill(x0, x1, y0, y1, z0, z1, block):
    """Every block of a box, both ends of each axis included."""
    return {(x, y, z): block for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


# ── outlines, for the ground and the paint ────────────────────────────────────────────────────────────────

def line(radius, *points, **rest):
    """The studio's `polyline` through the middles of the blocks at `points`, `radius` to each side."""
    return {"type": "polyline", "radius": radius, "vertices": [[x + .5, z + .5] for x, z in points], **rest}


def road(name, material, outline, **rest):
    """A path painted along `outline`, mostly a `line`."""
    return {"id": name, "label": "path", "material": material, "outline": outline, **rest}


def oval(x, z, r, deep=None, turn=0, **rest):
    """The studio's `ellipse` about the middle of the block x, z, reaching `r` along x and `deep` along z before `turn`."""
    return {"type": "ellipse", "center_x": x + .5, "center_z": z + .5, "radius": r, "radius_z": deep or r, "turn": turn, **rest}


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

def between(value, rows):
    """The height at `value`, straight between two of the rows (value, height), held level past both ends."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, one), (b, two) in zip(rows, rows[1:]):
        if value <= b:
            return one + (two - one) * (value - a) / (b - a)
    return rows[-1][1]


def inside(x, z, ring):
    """Whether x, z lies inside the outline through the points of `ring`."""
    held = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az):
            held = not held
    return held


# ── goals ─────────────────────────────────────────────────────────────────────────────────────────────────

FACING = {"north": "south", "south": "north", "west": "east", "east": "west"}


def both_teams(wools, colours):
    """Red's `wools` and their half turns for blue about 0, 0, each half turn in its colour of `colours`. An image that is left
    to the studio takes its team's own colour, and any block of that colour on the map then counts as the wool."""
    def turned(wool, colour):
        far = lambda spot: {**spot, "x": -spot["x"] - 1, "z": -spot["z"] - 1}
        (ax, az), (bx, bz) = wool["house"]["wings"][0]["corners"]
        return {**wool, "id": f"wool-blue-{colour}", "owner": "blue", "color": colour, "spawn": far(wool["spawn"]),
                "protection": [{"points": [[-x, -z] for x, z in ring["points"]]} for ring in wool["protection"]],
                "house": {**wool["house"], "wings": [{"corners": [[-bx - 1, -bz - 1], [-ax - 1, -az - 1]]}], "chests": [[bx - ax - x, bz - az - z] for x, z in wool["house"]["chests"]]},
                "doors": [{**door, "edge": FACING[door["edge"]]} for door in wool["doors"]], "monuments": [{**far(spot), "team": "red"} for spot in wool["monuments"]]}
    return wools + [turned(wool, colour) for wool, colour in zip(wools, colours)]
