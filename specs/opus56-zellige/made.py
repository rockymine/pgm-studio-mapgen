"""What Zellige builds block by block: the pavilion, the gates, the lantern that holds the lava, the garden in pots and the carpet the watchers fly on.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. Buildings are even: their middle is the corner of the blocks -1 and 0.
White clay in a part named `shade` and white wool in a part named `cloth` take the team's colour by a paint rule of the spec."""
import math

from spec_helpers import fill, recipe

CLAUDE, STUDIO = "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec", "d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371"
CLOTH, SHADE, PLASTER, PILLAR, LAPIS, TEAL, GOLD, OBSIDIAN, LAVA = (35, 0), (159, 0), (155, 0), (155, 2), (22, 0), (168, 1), (41, 0), (49, 0), (11, 0)
TILE, DARK_TILE, SAND, CARVED, SMOOTH, CLAY, WATER, BULB, BARS = (168, 2), (168, 0), (24, 0), (24, 1), (24, 2), (172, 0), (9, 0), (89, 0), (101, 0)
CEDAR, CEDAR_FENCE, LOG, ORANGE = (5, 1), (188, 0), (17, 1), (35, 1)
EVEN = lambda at: abs(at + .5)                                                              # how far a block lies from the middle of an even building


def arch(x, y, half, spring):
    """Whether x, y lies in the opening of a horseshoe arch: straight up to `spring`, then a round that is wider than the way below it."""
    if y < spring:
        return EVEN(x) < half - .4
    return math.hypot(EVEN(x), y - spring - half * .35) < half + .35


def roof(half, y, tile=TILE, ridge=DARK_TILE):
    """A roof of glazed tiles in steps over an even square, its four ridges darker, a gold ball on top."""
    out = {}
    for k in range(half + 1):
        r = half + .5 - k
        for x in range(-half - 1, half + 1):
            for z in range(-half - 1, half + 1):
                u, v = EVEN(x), EVEN(z)
                if max(u, v) == r or max(u, v) == r - 1:
                    out[x, y + k, z] = ridge if u == v else tile
    out |= {(x, y + half + 1, z): GOLD for x in (-1, 0) for z in (-1, 0)}
    return out


# ---------------------------------------------------------------- the spawn and the gates

def pavilion():
    """The team's spawn: a white pavilion ten blocks square, a horseshoe arch in front, a frieze of tiles, a green roof."""
    wall, frieze, shade, room, lamp = {}, {}, {}, {}, {}
    for x in range(-5, 5):
        for z in range(-5, 5):
            if not (x in (-5, 4) or z in (-5, 4)):
                continue
            along = z if x in (-5, 4) else x
            for y in range(8):
                if z == -5 and arch(x, y, 3, 3):
                    continue
                if x in (-5, 4) and 2 <= y <= 4 and EVEN(z) < 2 or z == 4 and 2 <= y <= 4 and EVEN(x) in (2.5,):
                    frieze[x, y, z] = CEDAR_FENCE
                elif y == 0:
                    frieze[x, y, z] = LAPIS
                elif y == 7:
                    shade[x, y, z] = SHADE
                elif y == 6:
                    frieze[x, y, z] = (LAPIS, TEAL)[int(EVEN(along) + .5) % 2]
                else:
                    wall[x, y, z] = PILLAR if x in (-5, 4) and z in (-5, 4) else PLASTER
    room |= {(x, 0, 3): (54, 2) for x in (-2, 1)} | {(x, 0, 3): CEDAR for x in (-1, 0)} | {(side, y, 3): LOG for side in (-4, 3) for y in (0, 1)}
    room |= {(x, 1, 3): GOLD for x in (-1, 0)}
    lamp |= {(x, 6, z): BULB for x in (-1, 0) for z in (-1, 0)} | {(x, 7, z): CEDAR for x in range(-4, 4) for z in range(-4, 4)}
    built = recipe("house", wall=wall, frieze=frieze, shade=shade, tiles=roof(5, 8), room=room, lamp=lamp)
    goods = [{"slot": n, "item": material, "count": 64} for n, material in enumerate(("planks", "planks", "cobblestone", "cobblestone", "fence", "stone_button", "stone_pressure_plate", "ladder", "glass"))]
    next(part for part in built["parts"] if part["name"] == "room")["contents"] = [{"at": [x, 0, 3], "items": goods} for x in (-2, 1)]
    return built


def gate():
    """A gate across a lane twelve blocks wide: a horseshoe arch eight wide between two piers, merlons on top."""
    wall, frieze, shade = {}, {}, {}
    for x in range(-6, 6):
        for z in (-1, 0):
            for y in range(12):
                if arch(x, y, 4, 3):
                    continue
                if y == 11:
                    if EVEN(x) in (.5, 2.5, 3.5, 5.5):
                        shade[x, y, z] = SHADE
                elif y == 10 or y == 0:
                    frieze[x, y, z] = LAPIS
                elif arch(x, y, 5, 3) and y >= 3:
                    frieze[x, y, z] = (TEAL, PLASTER)[int(math.degrees(math.atan2(y - 4.4, EVEN(x))) // 18) % 2]
                else:
                    wall[x, y, z] = PLASTER
    return recipe("object", wall=wall, frieze=frieze, shade=shade)


# ---------------------------------------------------------------- the goal

def lantern():
    """The core: a lantern of obsidian six blocks wide round three courses of lava, its corners and its cap of gold."""
    casing = {(x, y, z): OBSIDIAN for x in range(-3, 3) for y in range(5) for z in range(-3, 3) if (x in (-3, 2)) + (z in (-3, 2)) + (y in (0, 4)) == 1}
    frame = {(x, y, z): GOLD for x in (-3, 2) for z in (-3, 2) for y in range(5)} | {(x, y, z): GOLD for y in (0, 4) for x in range(-3, 3) for z in range(-3, 3) if (x in (-3, 2)) != (z in (-3, 2))}
    cap = {(x, 5, z): GOLD for x in range(-2, 2) for z in range(-2, 2)} | {(x, 6, z): GOLD for x in (-1, 0) for z in (-1, 0)} | {(x, y, z): BARS for x in (-1, 0) for z in (-1, 0) for y in range(7, 10)}
    return recipe("core", casing=casing, frame=frame, cap=cap, lava=fill(-2, 1, 1, 3, -2, 1, LAVA))


# ---------------------------------------------------------------- the court

def fountain():
    """A star-shaped basin eight blocks wide, its water a block deep, a bowl on a pillar in the middle."""
    rim, water, pillar = {}, {}, {}
    star = lambda x, z, r: max(EVEN(x), EVEN(z)) < r * .8 or EVEN(x) + EVEN(z) < r * 1.2
    for x in range(-5, 5):
        for z in range(-5, 5):
            if star(x, z, 4):
                if star(x, z, 3):
                    water[x, 0, z] = WATER
                else:
                    rim[x, 0, z] = (LAPIS, PLASTER)[(x + z) % 2]
    pillar |= {(x, y, z): PILLAR for x in (-1, 0) for z in (-1, 0) for y in (0, 1)} | {(x, 2, z): PLASTER for x in range(-2, 2) for z in range(-2, 2) if EVEN(x) + EVEN(z) < 3} | {(x, 3, z): TEAL for x in (-1, 0) for z in (-1, 0)}
    return recipe("object", rim=rim, water=water, pillar=pillar)


def orange_tree():
    """An orange tree clipped to a ball, in a square pot."""
    pot = {(x, y, z): (CLAY, LAPIS)[y] for x in range(-2, 2) for z in range(-2, 2) for y in (0, 1) if y == 0 or x in (-2, 1) or z in (-2, 1)} | {(x, 1, z): (3, 2) for x in (-1, 0) for z in (-1, 0)}
    stem = {(x, y, z): LOG for x in (-1, 0) for z in (-1, 0) for y in (2, 3)}
    crown = {(x, y, z): (18, 7) for x in range(-3, 3) for y in range(4, 9) for z in range(-3, 3) if math.dist((x, y, z), (-.5, 6, -.5)) < 3.1}
    fruit = {at: ORANGE for at in ((-3, 6, 0), (2, 6, -1), (0, 7, -3), (-1, 5, 2), (-2, 8, 0), (1, 5, -3)) if at in crown}
    return recipe("object", pot=pot, stem=stem, crown=crown, fruit=fruit)


def cypress(tall=9):
    """A cypress clipped to a needle, in a square pot."""
    pot = {(x, 0, z): CLAY for x in range(-2, 2) for z in range(-2, 2)}
    crown = {(x, y, z): (18, 5) for y in range(1, tall + 1) for x in range(-2, 2) for z in range(-2, 2) if max(EVEN(x), EVEN(z)) < 1 or y < tall - 2 and EVEN(x) + EVEN(z) < 2.5}
    return recipe("object", pot=pot, crown=crown)


def stall():
    """A stall under a striped awning, crates of spice below it."""
    post = {(x, y, z): CEDAR_FENCE for x in (-3, 2) for z in (-2, 1) for y in range(4)}
    cloth = {(x, 4 + (z in (-1, 0)), z): CLOTH for x in range(-3, 3) for z in range(-3, 3) if (x + 3) % 2}
    white = {(x, 4 + (z in (-1, 0)), z): PLASTER for x in range(-3, 3) for z in range(-3, 3) if (x + 3) % 2 == 0}
    post |= {(x, 4, z): CEDAR for x in range(-3, 3) for z in (-1, 0)}
    goods = {(x, 0, z): CEDAR for x in range(-2, 2) for z in (-1, 0)} | {(-2, 1, z): (159, 1) for z in (-1, 0)} | {(-1, 1, z): (159, 4) for z in (-1, 0)} | {(0, 1, z): (159, 14) for z in (-1, 0)} | {(1, 1, z): (159, 13) for z in (-1, 0)}
    return recipe("object", post=post, cloth=cloth, white=white, goods=goods)


def lamp():
    """A brass lamp on a tiled foot."""
    return recipe("object", foot={(0, 0, 0): LAPIS, (0, 1, 0): PILLAR, (0, 2, 0): PILLAR}, light={(0, 3, 0): BULB, (0, 4, 0): GOLD})


# ---------------------------------------------------------------- above the map

def carpet():
    """Where the watchers stand: a carpet in flight, waves running through it, with cushions, a teapot and a lamp aboard."""
    field, border, star, fringe, load = {}, {}, {}, {}, {}
    long, wide = range(-13, 20), range(-8, 9)
    lift = lambda x: 0 if x < 5 else round(1.6 * math.sin((x - 5) / 4.2)) if x < 17 else 1
    for x in long:
        for z in wide:
            y, edge = lift(x), min(x + 13, 19 - x, z + 8, 8 - z)
            if edge == 0 or edge == 2:
                border[x, y, z] = (35, 11) if edge == 0 else (35, 4)
            elif edge == 1:
                border[x, y, z] = (35, 14) if (x + z) % 4 else (35, 4)
            else:
                far = min(abs(x - c) + abs(z) for c in (-6, 3, 12))
                star[x, y, z] = (35, 4) if far == 4 else (35, 9) if far in (2, 3) else (35, 0) if far < 2 else (35, 14)
    for z in wide:
        if z % 2 == 0:
            fringe |= {(-14, 0, z): (35, 0), (20, lift(19), z): (35, 0), (20, lift(19) - 1, z): (35, 0)}
    load |= {(x, lift(x) + 1, z): (35, 10) for x in range(9, 13) for z in range(3, 7)} | {(x, lift(x) + 2, z): (35, 2) for x in range(10, 12) for z in range(4, 6)}
    load |= {(x, lift(x) + 1, z): (35, 9) for x in range(9, 12) for z in range(-6, -3)}
    pot = lift(8) + 1                                                                       # the teapot on its tray
    load |= {(x, pot, z): GOLD for x in range(6, 11) for z in range(-2, 3) if abs(x - 8) + abs(z) < 4} | {(x, pot + y, z): PLASTER for x in range(7, 10) for z in range(-1, 2) for y in (1, 2)}
    load |= {(8, pot + 3, 0): GOLD, (8, pot + 2, 2): PLASTER, (8, pot + 3, 3): PLASTER, (8, pot + 2, -2): GOLD, (8, pot + 1, -2): GOLD}
    built = recipe("object", field=field, border=border, star=star, fringe=fringe, load=load)
    heads = [(-6, 2, -3), (-6, 2, 3)]
    built["parts"].append({"name": "heads", "blocks": [[*at, 144, 1] for at in heads], "contents": [{"at": list(at), "head": STUDIO, "turn": 90} for at in heads]})
    return built


def marker():
    """The marker of a core: a small lamp in the owner's colour."""
    cloth = {(x, y, z): CLOTH for x in range(-2, 3) for z in range(-2, 3) for y in range(1, 5) if abs(x) + abs(z) < 4}
    return recipe("object", cloth=cloth, cap={(x, 5, z): GOLD for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(0, 6, 0): GOLD} | {(x, 0, z): GOLD for x in (-1, 0, 1) for z in (-1, 0, 1)})


def spawn_pad():
    """A star in the team's colour, four blocks wide, lit in the middle."""
    return recipe("object", cloth={(x, 0, z): CLOTH for x in range(-2, 2) for z in range(-2, 2) if not (x in (-2, 1) and z in (-2, 1))}, light={(x, 0, z): BULB for x in (-1, 0) for z in (-1, 0)})


ALL = {"pavilion": pavilion(), "gate": gate(), "lantern": lantern(), "fountain": fountain(), "orange-tree": orange_tree(), "cypress": cypress(), "stall": stall(), "lamp": lamp(), "carpet": carpet(), "marker": marker(), "spawn-pad": spawn_pad()}
