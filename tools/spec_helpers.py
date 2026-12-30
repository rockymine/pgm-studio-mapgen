"""Short forms a `build-spec.py` and its `made.py` state a map with. Each writes what the studio reads and checks
nothing; `studio_kit` checks field names where a script wants that.

    sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
    from spec_helpers import solid, cell, bands, fill, recipe, piece, kinds, line, road, oval, between, inside
"""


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
