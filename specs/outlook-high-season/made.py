"""What High Season builds block by block: the hotel, the lido and beach things, the bridges between the rocks, and the reef under the water.

Each answers a recipe. The front looks toward -z and y 0 stands on the ground. White wool in a part named `cloth` takes the team's colour by a
paint rule of the spec. What stands in the water is whole blocks alone, since water leaves a gap round any other."""
import math

WHITE, SMOOTH, FIN, TEAK, DECK, DARK, LOG = (155, 0), (43, 7), (155, 2), (5, 3), (5, 1), (5, 5), (17, 3)
CYAN, TURQUOISE, SEA, LANTERN, PANE, GLASS = (159, 9), (35, 9), (168, 1), (169, 0), (160, 9), (95, 3)
SAND, SANDSTONE, STONE, ANDESITE, WALL = (12, 0), (24, 2), (1, 0), (1, 5), (139, 0)
CLOTH, TORCH, LADDER, FENCE, THATCH, SPRUCE_LOG = (35, 0), 50, 65, (190, 0), (170, 0), (17, 1)
LEAF, PALM_LEAF, POOL = (18, 7), (18, 7), (168, 1)
QUARTZ_STAIR, TEAK_STAIR, SPRUCE_STAIR, BIRCH_STAIR = 156, 136, 134, 135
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


def ring(into, x, y, z, r, block, thick=1.0):
    """One course of a round shell."""
    for dx in range(-math.ceil(r) - 1, math.ceil(r) + 2):
        for dz in range(-math.ceil(r) - 1, math.ceil(r) + 2):
            if r - thick < math.hypot(dx, dz) <= r + .3:
                into[x + dx, y, z + dz] = block


def hotel(w=13, d=6, storeys=4, back=2, taper=1, lobby=True):
    """A hotel in steps: each storey stands back from the one under it and gives it a terrace with a glass rail. A ladder at the back goes
    from the lobby to the roof. With `lobby` it is the house a team spawns in."""
    slab, wall, glass, rail, green, inside, cloth = {}, {}, {}, {}, {}, {}, {}
    high = 5

    def floor(y, half, front, block=WHITE):
        for x in range(-half, half + 1):
            for z in range(front, d + 1):
                if abs(x) == half and z == front:
                    continue                                                                # the corners in front are taken off
                slab[x, y, z] = block

    for x in range(-w, w + 1):                                                              # the lobby: columns and tall glass in front, white walls behind
        for z in range(-d, d + 1):
            if abs(x) == w or abs(z) == d:
                for y in range(high):
                    if z == -d:
                        (wall if x % 4 == (w % 4) or y == high - 1 else glass)[x, y, z] = FIN if x % 4 == (w % 4) else WHITE if y == high - 1 else PANE
                    elif abs(x) == w and z % 3 and 0 < y < 4:
                        glass[x, y, z] = PANE
                    else:
                        wall[x, y, z] = WHITE
    for x in range(-1, 2):
        for y in range(3):
            glass.pop((x, y, -d), None)
            wall.pop((x, y, -d), None)
    for x in (-2, 2):
        wall |= {(x, y, -d): FIN for y in range(high)}
    floor(high, w, -d)
    y0, half, front = high, w, -d
    for n in range(storeys):
        inner, room = half - (1 if n else 0), front + back
        for x in range(-inner, inner + 1):                                                  # the rooms: glass between white fins
            for z in range(room, d + 1):
                if abs(x) == inner or z in (room, d):
                    for y in range(y0 + 1, y0 + 4):
                        if z == room and (x + inner) % 4 or abs(x) == inner and z % 3 == 1 and y < y0 + 3:
                            glass[x, y, z] = PANE
                        else:
                            wall[x, y, z] = CYAN if z == room and y == y0 + 3 else WHITE
                if z == room and (x + inner) % 4 == 2:                                      # a door out of every second bay
                    for y in (y0 + 1, y0 + 2):
                        glass.pop((x, y, z), None)
                if (x + inner) % 8 == 0 and z > room and abs(x) < inner and z < d - 2:
                    wall |= {(x, y, z): WHITE for y in range(y0 + 1, y0 + 4)}
        for x in range(-half, half + 1):                                                    # the rail, and plants on it
            for z in range(front, room):
                if (z == front and abs(x) < half) or (abs(x) == half and z == front + 1) or (abs(x) == half and z > front):
                    rail[x, y0 + 1, z] = PANE
                if z == front and x % 6 == 0 and abs(x) < half:
                    rail.pop((x, y0 + 1, z), None)
                    slab[x, y0 + 1, z] = WHITE
                    green[x, y0 + 2, z] = LEAF
        for x in range(-inner + 2, inner - 1, 8):                                           # a bed in each room, a lounger on each terrace
            inside |= {(x, y0 + 1, d - 1): TURQUOISE, (x, y0 + 1, d - 2): (35, 4), (x + 1, y0 + 1, d - 1): (47, 0)}
        y0 += 4
        half, front = inner - taper + (1 if n else 0), room
        floor(y0, inner, room)
        if n < storeys - 1:
            half = inner
    roof = y0
    for x in range(-inner, inner + 1):
        for z in range(room, d + 1):
            if (z in (room, d) or abs(x) == inner) and not (abs(x) == inner and z == room):
                rail[x, roof + 1, z] = PANE
    for x in range(-3, 4):                                                                  # a sun roof over the bar on top
        for z in range(max(room + 1, d - 3), d):
            slab[x, roof + 4, z] = TURQUOISE if x % 2 else CLOTH
    for x in (-3, 3):
        for z in (max(room + 1, d - 3), d - 1):
            wall |= {(x, y, z): WHITE for y in range(roof + 1, roof + 4)}
    inside |= {(x, roof + 1, d - 2): TEAK for x in (-1, 0, 1)}
    lx = w - 3 if inner >= w - 2 else inner - 1                                             # the ladder up through every floor
    for y in range(roof + 1):
        for at in ((lx, y, d - 1),):
            for part in (slab, wall, inside, glass):
                part.pop(at, None)
            inside[at] = (LADDER, 2)
        wall[lx, y, d] = WHITE
    slab.pop((lx, roof, d - 1), None)
    if lobby:
        inside |= {(x, 0, 3): TEAK for x in range(-3, 4)} | {(x, 1, 3): (126, 3) for x in (-3, 3)} | {(x, y, 5): TURQUOISE if x % 2 else WHITE for x in range(-2, 3) for y in range(1, 4)}
        for side in (-1, 1):
            for z in (-3, 1):
                inside |= {(side * 9, 0, z): (TEAK_STAIR, WEST if side > 0 else EAST), (side * 7, 0, z): (TEAK_STAIR, EAST if side > 0 else WEST), (side * 8, 0, z): (171, 9)}
            inside |= {(side * 5, 0, -4): WHITE, (side * 5, 1, -4): LEAF, (side * 5, 2, -4): LEAF, (side * 11, 0, -4): WHITE, (side * 11, 1, -4): LEAF}
            inside |= {(side * 4, 3, 5): (TORCH, 4), (side * 10, 3, 5): (TORCH, 4)}
            cloth |= {(side * 4, y, -d - 1): CLOTH for y in (1, 2, 3)}
        for x in range(-3, 4):                                                              # a porch over the door
            for z in (-d - 1, -d - 2, -d - 3):
                slab[x, high, z] = CYAN if abs(x) == 3 or z == -d - 3 else WHITE
    else:
        inside |= {(0, 0, 2): TEAK, (1, 0, 2): TEAK, (-3, 0, 2): (47, 0), (0, 3, d - 1): (TORCH, 4)}
    return recipe("house" if lobby else "object", slab=slab, wall=wall, glass=glass, rail=rail, green=green, inside=inside, cloth=cloth)


def palm(tall=9, lean=2, turn=0):
    """A palm: a trunk that leans and eight fronds that arch over."""
    trunk, frond, nut = {}, {}, {}
    way = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
    last = 0
    for y in range(tall):
        out = round(lean * (y / tall) ** 1.6)
        trunk[way[0] * out, y, way[1] * out] = LOG
        if out != last:
            trunk[way[0] * last, y, way[1] * last] = LOG
        last = out
    cx, cz = way[0] * last, way[1] * last
    for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for n, (step, drop) in enumerate(((0, 0), (1, 0), (2, 0), (3, 0), (3, -1), (4, -1), (4, -2))):
            frond[cx + dx * step, tall + drop, cz + dz * step] = PALM_LEAF
        for a, b, drop in ((1, 1, 0), (2, 1, 0), (2, 2, 0), (2, 2, -1), (3, 2, -1)):
            frond[cx + dx * a - dz * b, tall + drop, cz + dz * a + dx * b] = PALM_LEAF
    frond[cx, tall + 1, cz] = PALM_LEAF
    nut |= {(cx + 1, tall - 1, cz): (17, 7), (cx, tall - 1, cz + 1): (17, 7)}
    return recipe("tree", trunk=trunk, frond=frond, nut=nut)


def parasol(colour=TURQUOISE):
    """A striped sunshade with a lounger on either side."""
    shade = {(x, 3, z): colour if (x + z) % 2 else CLOTH for x in (-1, 0, 1) for z in (-1, 0, 1)} | {(0, 4, 0): colour}
    beds = {}
    for side in (-2, 2):
        beds |= {(side, 0, 1): (QUARTZ_STAIR, SOUTH), (side, 0, 0): (44, 7), (side, 0, -1): (44, 7)}
    return recipe("object", pole={(0, y, 0): FENCE for y in range(3)}, shade=shade, beds=beds)


def cabana(colour=TURQUOISE):
    """A beach tent on four posts, cushions inside."""
    post = {(x, y, z): WHITE for x in (-2, 2) for z in (-2, 2) for y in range(4)}
    top = {(x, 4, z): colour if x % 2 else CLOTH for x in range(-2, 3) for z in range(-2, 3)} | {(x, 5, z): CLOTH if x else colour for x in (-1, 0, 1) for z in (-1, 0, 1)}
    top |= {(x, 3, 2): colour if x % 2 else CLOTH for x in (-1, 0, 1)}
    return recipe("object", post=post, top=top, seat={(x, 0, 1): TEAK for x in (-1, 0, 1)} | {(x, 1, 1): (171, 4) for x in (-1, 0, 1)})


def beach_bar():
    """The bar on the sandbank, 12 by 10: a deck, a ring of counter, thatch in three steps. It is its own half turn."""
    deck, post, roof, bar = {}, {}, {}, {}
    for x in range(-6, 6):
        for z in range(-5, 5):
            deck[x, 0, z] = DECK if (x + (x < 0)) % 3 else TEAK
            edge = min(x + 6, 5 - x, z + 5, 4 - z)
            roof |= {(x, 5 + q, z): THATCH for q in {min(edge, 3), max(0, min(edge, 3) - 1)}}
    for x in (-5, 4):
        for z in (-4, 3):
            post |= {(x, y, z): LOG for y in range(1, 6)}
    for x in range(-3, 3):
        for z in range(-2, 2):
            if x in (-3, 2) or z in (-2, 1):
                bar[x, 1, z] = TEAK
                bar[x, 2, z] = (126, 3)
    for spot in ((-3, -1), (2, 0)):
        for y in (1, 2):
            bar.pop((spot[0], y, spot[1]))
    for x in (-3, -1, 0, 2):
        bar[x, 1, 3] = bar[-x - 1, 1, -4] = (126, 1)
    bar |= {(-1, 1, -1): (118, 0), (0, 1, 0): (118, 0), (-1, 1, 0): (47, 0), (0, 1, -1): (47, 0)}
    for x in (-1, 0):
        for z in (-1, 0):
            post |= {(x, y, z): FENCE for y in range(6, 8)}
    return recipe("object", deck=deck, post=post, roof=roof, bar=bar)


def rope_bridge(dx, dz, sag=2):
    """A hanging bridge from 0, 0 to dx, dz, two or three wide, planks with ropes at the sides; y 0 is its deck at both ends."""
    deck, rope = {}, {}
    long = math.hypot(dx, dz)
    ux, uz = dx / long, dz / long
    mid = {}
    for step in range(int(long * 3) + 1):
        t = step / 3
        y = -round(sag * 4 * (t / long) * (1 - t / long))
        for off in (-1.1, -.4, .4, 1.1):
            mid.setdefault((round(ux * t - uz * off), round(uz * t + ux * off)), (y, step // 3))
    for (x, z), (y, n) in mid.items():
        deck[x, y, z] = DARK if n % 4 == 0 else DECK
    for step in range(int(long * 3) + 1):
        t = step / 3
        for off in (-2, 2):
            x, z = round(ux * t - uz * off), round(uz * t + ux * off)
            if (x, z) in mid:
                continue
            near = [mid[x + a, z + b][0] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, z + b) in mid]
            if near:
                deck[x, near[0], z] = DARK
                rope[x, near[0] + 1, z] = FENCE
    for (x, y, z) in list(deck):                                                            # where the deck drops a course the side is closed
        for a, b in ((1, 0), (0, 1)):
            for q in (y - 1,):
                if (x + a, q, z + b) in deck and (x + a, y, z + b) not in deck and (x, q, z) not in deck:
                    deck[x, q, z] = DARK
    return recipe("bridge", deck=deck, rope=rope)


def stair_bridge(rise=6, run=10):
    """A wooden stair on posts that climbs toward -z, three wide; y 0 is the course it leaves."""
    step, post = {}, {}
    y = 0
    for n in range(run):
        up = (n + 1) * rise // run
        for x in (-1, 0, 1):
            step[x, up, -n] = (SPRUCE_STAIR, NORTH) if up > y else DECK
            if up > y:
                step[x, up - 1, -n] = DECK
        for x in (-2, 2):
            step[x, up, -n] = DARK
            step[x, up - 1, -n] = DARK
            post[x, up + 1, -n] = FENCE
            if n % 4 == 1:
                post |= {(x, q, -n): SPRUCE_LOG for q in range(-12, up - 1)}
        y = up
    return recipe("bridge", step=step, post=post)


def villa():
    """A house on stilts over the water, thatched, a terrace in front and a ladder into the sea. y 0 is its deck."""
    stilt, deck, wall, roof, inside = {}, {}, {}, {}, {}
    for x in (-4, 0, 4):
        for z in (-6, -1, 4):
            stilt |= {(x, y, z): SPRUCE_LOG for y in range(-9, 0)}
    for x in range(-4, 5):
        for z in range(-6, 5):
            deck[x, 0, z] = DECK if z % 3 else TEAK
            if z == -6 or (abs(x) == 4 and z < -2):
                deck[x, 1, z] = FENCE
    deck.pop((3, 1, -6), None)
    for x in range(-3, 4):
        for z in range(-2, 4):
            if abs(x) == 3 or z in (-2, 3):
                for y in range(1, 4):
                    wall[x, y, z] = LOG if abs(x) == 3 and z in (-2, 3) else (PANE if (abs(x) == 3 and z in (0, 1) or z == 3 and abs(x) == 1) and y == 2 else TEAK)
    for x in (-1, 0, 1):
        for y in (1, 2):
            wall.pop((x, y, -2))
    for x in range(-4, 5):
        for z in range(-3, 5):
            edge = min(x + 4, 4 - x, z + 3, 4 - z)
            roof |= {(x, 4 + q, z): THATCH for q in {edge, max(0, edge - 1)}}
    inside |= {(-2, 1, 2): TURQUOISE, (-1, 1, 2): TURQUOISE, (-2, 1, 1): CLOTH, (-1, 1, 1): CLOTH, (2, 1, 2): (47, 0), (2, 2, 2): (TORCH, 5), (0, 1, 4): TEAK}
    inside |= {(4, 1, 0): TEAK, (4, 1, 1): TEAK}
    return recipe("bridge", stilt=stilt, deck=deck, wall=wall, roof=roof, inside=inside)


def pier(long=14):
    """A jetty that runs toward -z over the water, its lamps on posts. y 0 is its deck."""
    deck, post = {}, {}
    for z in range(long):
        for x in (-1, 0, 1):
            deck[x, 0, -z] = DECK if z % 3 else TEAK
        if z % 4 == 3:
            for x in (-2, 2):
                post |= {(x, y, -z): SPRUCE_LOG for y in range(-9, 2)}
    for x in range(-3, 4):
        for z in range(long, long + 5):
            deck[x, 0, -z] = DECK if z % 3 else TEAK
    for x in (-3, 3):
        post |= {(x, y, -z): SPRUCE_LOG for z in (long, long + 4) for y in range(-9, 0)}
        post |= {(x, 1, -long - 4): FENCE, (x, 2, -long - 4): (TORCH, 5)}
    return recipe("bridge", deck=deck, post=post)


def boat(colour=CYAN):
    """A motor boat. y 0 is the course of the water it lies in, so its hull is whole blocks."""
    hull, cabin = {}, {}
    for z in range(-5, 5):
        half = 2 if z > -3 else 1 if z > -5 else 0
        for x in range(-half, half + 1):
            hull[x, 0, z] = WHITE
            if abs(x) == half or z in (-5, 4):
                hull[x, 1, z] = colour if z > -5 else WHITE
            else:
                cabin[x, 1, z] = (126, 1)
    cabin |= {(x, 2, -1): PANE for x in (-2, -1, 0, 1, 2)} | {(x, y, 2): FENCE for x in (-2, 2) for y in (2, 3)} | {(x, 3, -1): PANE for x in (-2, 2)}
    cabin |= {(x, 4, z): CLOTH for x in range(-2, 3) for z in range(-1, 3)} | {(1, 1, 0): TEAK, (-1, 1, 3): (QUARTZ_STAIR, SOUTH), (1, 1, 3): (QUARTZ_STAIR, SOUTH)}
    return recipe("boulder", hull=hull, cabin=cabin)


def lifeguard():
    """The lookout of the life guards: a white cabin on legs, a ladder, a flag."""
    leg = {(x, y, z): TEAK for x in (-2, 2) for z in (-2, 2) for y in range(4)}
    box = {(x, 4, z): DECK for x in range(-2, 3) for z in range(-3, 3)}
    for x in range(-2, 3):
        for z in range(-1, 3):
            if abs(x) == 2 or z == 2:
                box |= {(x, 5, z): TURQUOISE, (x, 6, z): WHITE if z == 2 else PANE}
            box[x, 7, z] = TURQUOISE if x % 2 else CLOTH
    box |= {(x, 5, -3): FENCE for x in (-2, -1, 1, 2)} | {(0, y, -3): (LADDER, 2) for y in range(5)} | {(0, y, -2): TEAK for y in range(4)}
    return recipe("object", leg=leg, box=box, flag={(2, y, 2): FENCE for y in (8, 9, 10)} | {(1, 10, 2): (35, 14), (1, 9, 2): (35, 4)})


def net():
    """A net for ball games on the sand."""
    return recipe("object", post={(x, y, 0): TEAK for x in (-4, 4) for y in range(4)}, net={(x, y, 0): FENCE for x in range(-3, 4) for y in (2, 3)}, ball={(2, 0, -3): (35, 4)})


def boards():
    """Surf boards leaning in a rack, each its own colour."""
    out = {(x, 1, 0): TEAK for x in range(7)}
    for n, colour in enumerate(((35, 4), (35, 14), (35, 9), (35, 1))):
        out |= {(2 * n, y, -1): colour if y % 3 else CLOTH for y in range(4)}
    return recipe("object", rack=out | {(x, 0, 0): TEAK for x in (0, 6)})


def stall(colour=(35, 1)):
    """A stand for ices and drinks under an awning."""
    box = {(x, 0, z): TEAK for x in range(-2, 3) for z in (-1, 1) } | {(x, 0, 0): TEAK for x in (-2, 2)}
    box |= {(x, y, z): FENCE for x in (-2, 2) for z in (-1, 1) for y in (1, 2)} | {(x, 1, -1): (44, 7) for x in (-1, 0, 1)}
    top = {(x, 3, z): colour if x % 2 else CLOTH for x in range(-2, 3) for z in (-2, -1, 0, 1)}
    return recipe("object", box=box, top=top, goods={(-1, 1, 1): (103, 0), (0, 1, 1): (86, 1), (1, 1, 1): (103, 0)})


def lamp():
    return recipe("object", post={(0, 0, 0): WHITE, (0, 1, 0): FENCE, (0, 2, 0): FENCE, (0, 3, 0): WHITE}, light={(0, 4, 0): (TORCH, 5)})


def bed(long=7):
    """A planter with flowers and a clipped bush at each end."""
    return recipe("object", box={(x, 0, z): WHITE for x in range(long) for z in (0, 1)}, green={(x, 1, z): LEAF for x in (0, long - 1) for z in (0, 1)} | {(x, 1, 0): LEAF for x in range(1, long - 1)})


# ---------------------------------------------------------------- the reef: whole blocks, no slab or stair

def brain(r=2.4, one=(35, 6), two=(35, 2)):
    """A round coral with furrows."""
    n = math.ceil(r)
    return recipe("object", coral={(x, y, z): one if (x * x + z + y * 2) % 3 else two for x in range(-n, n + 1) for z in range(-n, n + 1) for y in range(n + 1) if math.hypot(x, y * 1.2, z) <= r})


def tubes(one=(35, 10), two=(35, 2)):
    """Pipes of coral of several heights, open and light at the top."""
    out = {}
    for x, z, tall in ((0, 0, 5), (1, 0, 3), (0, 1, 4), (-1, 0, 2), (0, -1, 3), (1, 1, 2), (-1, -1, 1)):
        out |= {(x, y, z): one if y < tall - 1 else two for y in range(tall)}
    return recipe("object", coral=out)


def fan(one=(35, 1), two=(35, 4)):
    """A flat fan on a stalk."""
    out = {(0, y, 0): one for y in range(2)}
    for x in range(-3, 4):
        for y in range(2, 6):
            if math.hypot(x, y - 2) <= 3.4 and not (y == 2 and abs(x) == 3):
                out[x, y, 0] = two if (x + y) % 3 == 0 else one
    return recipe("object", coral=out)


def table(colour=(35, 14), pale=(35, 6)):
    """A coral like a table: a foot and a wide plate."""
    out = {(0, y, 0): pale for y in range(2)}
    out |= {(x, 2, z): colour if math.hypot(x, z) > 1.5 else pale for x in range(-3, 4) for z in range(-3, 4) if math.hypot(x, z) <= 3.2}
    return recipe("object", coral=out)


def antler(one=(35, 4), two=(35, 0)):
    """Branches that fork, white at the tips."""
    out = {(0, 0, 0): one, (0, 1, 0): one}
    for dx, dz, tall in ((1, 0, 3), (-1, 0, 4), (0, 1, 4), (0, -1, 3)):
        out |= {(dx, 1, dz): one} | {(dx, y, dz): one for y in range(1, tall)} | {(2 * dx, 2, 2 * dz): one, (2 * dx, 3, 2 * dz): two, (dx, tall, dz): two}
    return recipe("object", coral=out)


def kelp():
    """Weed in tall strips, of leaves."""
    out = {}
    for x, z, tall in ((0, 0, 6), (1, 0, 4), (0, 1, 5), (1, 1, 3), (-1, 0, 3)):
        out |= {(x, y, z): (35, 13) if (y + x) % 3 else (35, 5) for y in range(tall)}
    return recipe("object", weed=out)


def sponge():
    return recipe("object", body={(x, y, z): (19, 0) for x in (0, 1) for z in (0, 1) for y in range(2 + (x == z))} | {(2, 0, 0): (19, 0), (0, 0, 2): (35, 1), (0, 1, 2): (35, 1)}, light={(1, 0, 2): LANTERN})


def wreck():
    """A cutter that went down long ago: ribs, a holed side, gold spilt from its chest."""
    hull, rib, hoard = {}, {}, {}
    for z in range(-7, 8):
        half = max(0, round(3.4 * math.sqrt(max(0, 1 - (z / 8) ** 2))))
        for x in range(-half, half + 1):
            hull[x, 0, z] = DARK
            if abs(x) == half and half:
                for y in range(1, 5 if abs(z) > 5 else 4 if z > 0 else 2):
                    if (z * 5 + y * 3 + x) % 7:
                        hull[x, y, z] = DARK if y % 2 else DECK
        if z % 3 == 0 and half:
            for x in (-half, half):
                rib |= {(x, y, z): SPRUCE_LOG for y in range(1, 5)}
    rib |= {(0, y, 1): SPRUCE_LOG for y in range(1, 6)}
    hoard |= {(1, 1, 3): (41, 0), (0, 1, 4): (41, 0), (-1, 1, 3): LANTERN}
    solid = {**hull, **rib}
    loose = {at for at in solid if at[1] and not any((at[0] + a, at[1] + b, at[2] + c) in solid for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))}
    return recipe("object", hull={at: v for at, v in hull.items() if at not in loose}, rib=rib, hoard=hoard)


def lighthouse():
    """The rock those who watch stand on, with a lighthouse. y 0 is its floor."""
    rock, top, tower = {}, {}, {}
    for x in range(-10, 11):
        for z in range(-9, 10):
            far = math.hypot(x / 9.6, z / 8.6) + .06 * math.sin(3 * math.atan2(z, x))
            if far <= 1:
                top[x, 0, z] = (2, 0) if far < .8 else SAND
                deep = round(13 * (1 - far) ** .8) + 1
                for y in range(1, deep + 1):
                    rock[x, -y, z] = SANDSTONE if y < 3 else ((STONE, ANDESITE, (1, 3))[(x // 2 + z // 2 + y // 3) % 3])
    for y in range(1, 17):
        ring(tower, 6, y, 0, 2.6 if y < 9 else 2, (35, 14) if y // 4 % 2 else WHITE, 1.2)
    ring(tower, 6, 17, 0, 3, WHITE, 9)
    for y in (18, 19, 20):
        ring(tower, 6, y, 0, 1.6, (95, 4), 1)
    ring(tower, 6, 21, 0, 2.4, (35, 14), 9)
    tower |= {(6, 18, 0): LANTERN, (6, 22, 0): (35, 14)}
    tower |= {(-5, y, z): WHITE for y in (1, 2) for z in (-3, 3)}
    for part in palm(7, 2, 2)["parts"]:
        for x, y, z, *block in part["blocks"]:
            tower.setdefault((x - 1, y + 1, z + 6), tuple(block))
    return recipe("object", rock=rock, top=top, tower=tower)


ALL = {"hotel": hotel(), "annex": hotel(6, 5, 2, 2, 1, False), "annex-high": hotel(6, 5, 3, 2, 1, False), "palm": palm(), "palm-tall": palm(12, 3, 1), "palm-low": palm(7, 2, 2), "palm-straight": palm(10, 1, 3), "parasol": parasol(),
       "parasol-gold": parasol((35, 4)), "parasol-coral": parasol((35, 1)), "cabana": cabana(), "cabana-gold": cabana((35, 4)), "bar": beach_bar(), "stairs-up": stair_bridge(), "villa": villa(), "pier": pier(), "boat": boat(), "boat-red": boat((159, 14)),
       "lifeguard": lifeguard(), "net": net(), "boards": boards(), "stall": stall(), "stall-green": stall((35, 5)), "lamp": lamp(), "bed": bed(), "brain": brain(), "brain-small": brain(1.7, (35, 1), (35, 14)), "tubes": tubes(), "fan": fan(),
       "fan-pink": fan((35, 6), (35, 2)), "table": table(), "table-blue": table((35, 3), (35, 11)), "antler": antler(), "kelp": kelp(), "sponge": sponge(), "wreck": wreck(), "lighthouse": lighthouse()}
