"""The map parts the studio has no twin of, and the build areas the stepwise ground states.

`Build` holds the rectangles a player may build in over void (`areas`) and those cut out of them (`holes`);
`void_bridges` and `areas_across` give the rectangles over a gap, and `mark_ground` lays the block-36 marks PGM's void
filter reads. `JumpPad`, `Crafting`, `Renewables`, `Tnt`, `Bounds`, `EnchantItem` and `ForEveryone` are parts a board
states that the studio does not write; each writes its own element through `play.mapxml`.

A map's kit, build rule, match, zones, shops, spawners and standard rules are the studio's: `MapStandards`,
`MatchGenerator`, `ModesGenerator`, `ZoneGenerator`, `ShopGenerator`, `SpawnerGenerator`, `BuildGenerator` and
`MapXmlComposer` in `pgm-studio`.
"""
from dataclasses import dataclass, field

import numpy as np

from pgmvox.core.blocks import LIQUID
from pgmvox.play.mapxml import E, negative, union
from pgmvox.play.objectives import Objective


# ---- actions ------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class EnchantItem:
    """An action: the player's `material` item enchanted to `level`, whatever it carried before."""
    material: str
    enchantment: str
    level: int

    def element(self):
        return E("action", E("enchant-item", E("find", material=self.material), ignore_metadata=True,
                             enchantment=self.enchantment, level=self.level))


@dataclass
class ForEveryone:
    """An action: `kit` given to every player in the match that `filter` lets through."""
    filter: str
    kit: object

    def element(self):
        return E("action", E("switch-scope", E("switch-scope", self.kit.inline(), inner="player", filter=self.filter),
                             inner="match"))


# ---- building -----------------------------------------------------------------------------------------------------
@dataclass
class Build:
    """Where a player may build over the void: rectangles `areas` (x0, z0, x1, z1, inclusive blocks) less `holes`.
    The world carries the marks the void rule reads: `mark_ground` lays them."""
    areas: list = field(default_factory=list)
    holes: list = field(default_factory=list)


def void_bridges(land, x0, z0, width=5):
    """Build areas over the void between pieces of land, for `Build.areas`: for every piece but the largest, a
    rectangle (x0, z0, x1, z1) `width` across over the void on the shortest line from it to the nearest other
    piece, its ends a block onto each. `land` is a mask over the world's columns (land[x - x0, z - z0]). The
    studio's build regions in `zones` across a gap are the same rectangles."""
    from scipy import ndimage as ndi
    lab, n = ndi.label(land)
    if n < 2:
        return []
    sizes = ndi.sum(land, lab, range(1, n + 1))
    order = [int(j) + 1 for j in np.argsort(-sizes)]
    out = []
    for p in order[1:]:
        others = land & (lab != p)
        d, (ii, kk) = ndi.distance_transform_edt(~others, return_indices=True)
        cells = np.argwhere(lab == p)
        a = cells[np.argmin(d[cells[:, 0], cells[:, 1]])]
        b = (ii[a[0], a[1]], kk[a[0], a[1]])
        (ax, az), (bx, bz) = (a[0] + x0, a[1] + z0), (b[0] + x0, b[1] + z0)
        half = width // 2
        if abs(bx - ax) >= abs(bz - az):
            mz = (az + bz) // 2
            out.append(tuple(int(v) for v in (min(ax, bx), mz - half, max(ax, bx), mz - half + width - 1)))
        else:
            mx = (ax + bx) // 2
            out.append(tuple(int(v) for v in (mx - half, min(az, bz), mx - half + width - 1, max(az, bz))))
    return out


MARK = 36                                # block 36 at y 0: PGM removes it on load and remembers the column as ground


def areas_across(land, x0, z0, a, b, along="x"):
    """Build areas over the void between two facing edges: rows z = a and z = b of a land mask over the world grid
    at (x0, z0) (or columns x = a and x = b with along="z"). Every run where both edges have land gives the
    rectangle of void between them, (x0, z0, x1, z1) inclusive, for `Build(areas=...)`."""
    land = np.asarray(land, bool)
    lo, hi = sorted((a, b))
    if along == "x":
        ok, base = land[:, a - z0] & land[:, b - z0], x0
    else:
        ok, base = land[a - x0, :] & land[b - x0, :], z0
    out, j = [], 0
    while j < len(ok):
        if not ok[j]:
            j += 1
            continue
        e = j
        while e + 1 < len(ok) and ok[e + 1]:
            e += 1
        if along == "x":
            out.append((j + base, lo + 1, e + base, hi - 1))
        else:
            out.append((lo + 1, j + base, hi - 1, e + base))
        j = e + 1
    return out


def mark_ground(w):
    """Lay the mark PGM's void filter reads under every column holding a block that is neither air nor liquid, so a
    player may place and break blocks there: block 36 at y 0. A column with only a core or a monument in it is marked
    too, with the air under it, since its blocks must be broken and the hole under it built in. A board floating clear
    of y 0 has no ground PGM can see without it, and its void rule refuses every block. Returns the number of columns
    marked."""
    body = w.ids[:, 1:, :]
    ground = ((body != 0) & ~np.isin(body, list(LIQUID))).any(axis=1)
    w.ids[:, 0, :][ground] = MARK
    w.dat[:, 0, :][ground] = 0
    return int(ground.sum())


# ---- parts the studio does not write ---------------------------------------------------------------------------------

@dataclass
class Crafting:
    """Recipes nobody may craft: `disable` names the results. A board that disables the crafting table, and holds
    none, leaves nothing to make a fence, a fence gate, iron bars or stairs from a kit's planks: the anti-climb
    staircases and the fence-gate crowns of a late match are not built."""
    disable: tuple = ("crafting table",)

    def write(self, doc):
        doc.add(E("crafting", [E("disable", text=m) for m in self.disable]))


@dataclass
class Renewables:
    """Ground that grows back: each box in `boxes` returns to the world it was built as, `rate` blocks a second
    over its whole volume, never within `avoid` blocks of a player; `grow` lets it come back only next to what
    already stands. A pit dug in front of a wall and a middle dug to bedrock fill in again."""
    boxes: list
    rate: float = 1.0
    avoid: int = 3
    grow: bool = True
    id: str = "renews"

    def write(self, doc):
        rid = doc.region(self.id, union(*[b.cuboid() for b in self.boxes]) if len(self.boxes) > 1
                         else self.boxes[0].cuboid())
        attrs = {"region": rid, "avoid-players": self.avoid}
        if self.rate != 1.0:
            attrs["rate"] = self.rate
        if self.grow:
            attrs["grow"] = "true"
        doc.add(E("renewables", E("renewable", **attrs)))


@dataclass
class Tnt:
    """How TNT behaves: `instant` lights it as it is placed, `damage` lets its blast break blocks (each block still
    passing the map's block-break rules), `yield_` is the share of broken blocks that drop, `power` the blast's
    size (4 is the game's), `fuse` its time to go off."""
    instant: bool = True
    damage: bool = True
    yield_: float = None
    power: float = None
    fuse: str = None

    def write(self, doc):
        on = {True: "on", False: "off"}
        kids = [E("instantignite", text=on[self.instant]), E("blockdamage", text=on[self.damage])]
        kids += [E(tag, text=v) for tag, v in (("yield", self.yield_), ("power", self.power), ("fuse", self.fuse))
                 if v is not None]
        doc.add(E("tnt", *kids))



@dataclass
class JumpPad(Objective):
    """A box that throws whoever steps in along `velocity` (x, y, z), turned with the board; `block` is laid under
    the box's floor when stamped. A `safe` pad spares its rider the fall: no fall damage from the launch until they
    have left every pad for a second and stood on the ground."""
    id: str
    box: object
    velocity: tuple
    block: tuple = None
    team: str = None
    safe: bool = False

    def turned(self, sym):
        from dataclasses import replace
        from pgmvox.core.orient import OPS
        vx, vy, vz = self.velocity
        tx, tz = OPS[sym.op](vx, vz)
        return replace(self, box=self.box.image(sym), velocity=(tx, vy, tz))

    def stamp(self, w):
        if self.block:
            for x, z in self.box.cells():
                w.set(x, self.box.y0 - 1, z, *self.block)

    def write(self, doc, teams):
        kit = None
        if self.safe:                                  # a safe pad's box is named inside the union of every pad
            kit = "used-jump-pad"
            if "jump-pads" not in doc.ids():
                _safe_landing(doc)
            if self.id in doc.ids():
                raise ValueError(f"region id {self.id!r} is taken")
            doc.root.find(".//regions/union[@id='jump-pads']").append(self.box.cuboid(id=self.id))
            rid = self.id
        else:
            rid = doc.region(self.id, self.box.cuboid())
        doc.apply(region=rid, kit=kit, velocity=",".join(f"{v:g}" for v in self.velocity))

    def cells(self):
        return self.box.cells()

    def marker(self):
        x, z = self.box.centre()
        return (int(x), int(z), "J")


def _safe_landing(doc):
    """The machinery every safe pad shares: a player variable set by the pad's kit, a give that clears it once the
    rider is off the pads and grounded, and fall damage denied while it is set."""
    doc.region("jump-pads", union())
    setv = lambda v: E("kit", E("action", E("set", var="fall_variable", value=v), scope="player"))   # noqa: E731
    doc.kit("used-jump-pad", E("action", E("set", var="fall_variable", value=1), scope="player"))
    doc.child("kits").append(E("give", E("filter", E("all", E("after", E("not", E("region", id="jump-pads")),
                                                               duration="1s"),
                                                     E("after", E("grounded"), duration="0.2s"))), setv(0)))
    doc.add(E("variables", E("variable", id="fall_variable", scope="player", default=0)))
    doc.add(E("damage", E("deny", E("all", E("cause", text="fall"), E("variable", text=1, var="fall_variable")))))



@dataclass
class Bounds(Objective):
    """The edge of play: nobody may go outside `box`, nor build out there when `build` is False."""
    box: object
    message: str = "You may not leave the map!"
    build: bool = True
    id: str = "outside"
    team: str = None

    def write(self, doc, teams):
        rid = doc.region(self.id, negative(self.box.cuboid()))
        doc.apply(enter="never", block=None if self.build else "never", region=rid, message=self.message)
