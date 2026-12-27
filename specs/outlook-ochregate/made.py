"""What Ochregate builds block by block: three bridges, a windmill, a water wheel, a crane, a boat, a stall and a waterfall.

Each answers a recipe. x runs across the gorge, y 0 is the course a placement states."""
import math

STONE, WALL, PLANK, LOG, FENCE, SLATE, SLAB = (98, 0), (139, 0), (5, 5), (162, 1), (191, 0), (159, 9), (126, 5)
WHITE, CREAM, WOOL, AIRY, LAMP = (159, 0), (24, 2), (35, 0), (171, 0), (89, 0)
LYING_X, LYING_Z = (162, 5), (162, 9)


def recipe(label, **parts):
    """A recipe whose later parts win a place an earlier one also states."""
    seen, rows = set(), []
    for name, blocks in reversed(list(parts.items())):
        kept = {}
        for (x, y, z), block in blocks.items():
            if (x, y, z) not in seen:
                kept[x, y, z] = block
        seen |= set(kept)
        rows.append({"name": name, "blocks": [[x, y, z, *block] for (x, y, z), block in sorted(kept.items())]})
    return {"kind": "recipe", "label": label, "parts": [part for part in reversed(rows) if part["blocks"]]}


def stone_bridge(half=9, rise=3, wide=2):
    """An arch over the river whose first step lies on the quay."""
    deck, rail = {}, {}
    level = [1 + round((rise - 1) * math.cos(x / half * math.pi / 2)) for x in range(-half, half + 1)]
    for x, h in zip(range(-half, half + 1), level):
        near = min(level[max(0, x + half - 1)], level[min(2 * half, x + half + 1)])
        for z in range(-wide, wide + 1):
            for y in range(min(h - 1, near), h + 1):
                deck[x, y, z] = STONE
            if abs(x) in (half - 2, half - 3):                                          # the abutments stand in the bank
                for y in range(-4, h):
                    deck[x, y, z] = STONE
        if abs(x) < half:
            for z in (-wide - 1, wide + 1):
                for y in range(min(h, near), h + 1):
                    deck[x, y, z] = STONE
                rail[x, h + 1, z] = LAMP if x == 0 else WALL
    return recipe("bridge", deck=deck, rail=rail)


def covered_bridge(half=16, climb=5):
    """A timber street with a roof, whose floor climbs from the lower terrace to the higher one."""
    floor, frame, roof = {}, {}, {}
    level = [round(climb * (x + half) / (2 * half)) for x in range(-half, half + 1)]
    for x, h in zip(range(-half, half + 1), level):
        before = level[max(0, x + half - 1)]
        for z in range(-3, 4):
            for y in range(before - 1 if before < h else h, h + 1):
                floor[x, y, z] = PLANK
        for z in (-3, 3):
            for y in range(before, h + 1):
                frame[x, y, z] = LYING_X
            frame[x, h - 1, z] = LYING_X
            post = x % 4 == 0
            for y in range(1, 5):
                if post:
                    frame[x, h + y, z] = LOG
            if not post:
                frame[x, h + 1, z] = FENCE
            frame[x, h + 5, z] = LYING_X
            if h != before:
                frame[x, h + 4, z] = LYING_X
        drop = 1 if before < h else 0
        for z in range(-4, 5):
            over = h + 5 + (4 - abs(z))
            for y in range(over - 1 - drop, over + 1):
                if (x, y, z) not in frame:
                    roof[x, y, z] = SLATE
    for step in range(6):                                                               # struts out of both cliffs
        for z in (-2, 2):
            for x, foot in ((-half + 1 + step, -7), (half - 1 - step, climb - 7)):
                for y in (foot + step, foot + step + 1):
                    if y < level[x + half]:
                        frame[x, y, z] = LOG
    return recipe("bridge", roof=roof, floor=floor, frame=frame)


def rope_bridge(half=41, climb=4, sag=3):
    """A plank walk on ropes from moor to moor, hung between two gates."""
    walk, rope, gate = {}, {}, {}
    level = []
    for x in range(-half, half + 1):
        share = (x + half) / (2 * half)
        level.append(round(climb * share - 4 * sag * share * (1 - share)))
    for x, h in zip(range(-half, half + 1), level):
        near = level[max(0, x + half - 1)], level[min(2 * half, x + half + 1)]
        for z in (-1, 0, 1):
            walk[x, h, z] = PLANK if x % 3 else (5, 1)
            for y in range(min(*near, h), h):
                walk[x, y, z] = PLANK
        for z in (-2, 2):
            walk[x, h, z] = PLANK
            for y in range(h, max(*near, h) + 2):
                rope[x, max(y, h + 1), z] = FENCE
    for x in (-half, half):
        h = level[x + half]
        for z in (-3, 3):
            for y in range(-2, 7):
                gate[x, h + y, z] = LOG
        for z in range(-4, 5):
            gate[x, h + 7, z] = LYING_Z
        for z in (-2, 2):
            for y in range(1, 3):
                gate[x, h + y, z] = FENCE
            gate[x, h, z] = PLANK
        gate[x, h + 6, 0] = LAMP
    return recipe("bridge", walk=walk, rope=rope, gate=gate)


def windmill(tall=17, reach=11):
    """A white tower that tapers, a dark cap and four sails that look south."""
    body, cap, sail = {}, {}, {}
    for y in range(tall):
        r = 5.4 - 2.2 * y / tall
        for x in range(-6, 7):
            for z in range(-6, 7):
                if r - 1.15 < math.hypot(x, z) <= r:
                    body[x, y, z] = STONE if y < 2 else LOG if y in (7, 13) else WHITE
    for y in range(1, 4):
        for x in (-1, 0, 1):
            for z in (4, 5, 6):
                body.pop((x, y - 1, z), None)
    for y in (9, 10):
        for x, z in ((4, 0), (-4, 0), (0, -4), (3, 0), (-3, 0), (0, -3), (5, 0), (-5, 0)):
            if (x, y, z) in body:
                body[x, y, z] = (95, 15)
    for up in range(5):
        r = 4.3 - .95 * up
        for x in range(-5, 6):
            for z in range(-5, 6):
                if math.hypot(x, z) <= r:
                    cap[x, tall + up, z] = SLATE
    hub = tall
    for z in range(3, 7):
        sail[0, hub, z] = LYING_Z
    for turn in range(4):
        dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
        ox, oy = -dy, dx
        for out in range(1, reach + 1):
            sail[dx * out, hub + dy * out, 6] = LOG
            if out > 2:
                for side in (1, 2):
                    sail[dx * out + ox * side, hub + dy * out + oy * side, 6] = WOOL if (out + side) % 4 else FENCE
    return recipe("object", body=body, cap=cap, sail=sail)


def water_wheel(radius=5):
    """An undershot wheel in the plane of the river, on a stone pier at each side."""
    wheel, stand = {}, {}
    for z in range(-radius, radius + 1):
        for y in range(-radius, radius + 1):
            away = math.hypot(z, y)
            if radius - .9 < away <= radius + .4:
                for x in (0, 1):
                    wheel[x, y + radius, z] = PLANK
            elif away < radius and (z == 0 or y == 0):
                for x in (0, 1):
                    wheel[x, y + radius, z] = LOG
    for x in (-2, -1, 2, 3):
        stand[x, radius, 0] = LYING_X
    for x in (-2, 3):
        for y in range(-2, radius):
            stand[x, y, 0] = STONE
    return recipe("object", wheel=wheel, stand=stand)


def crane():
    """A quay crane with its load over the water, which lies toward +x."""
    mast, load = {}, {}
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            mast[x, 0, z] = STONE
    for y in range(1, 9):
        mast[0, y, 0] = LOG
    for x in range(-2, 7):
        mast[x, 9, 0] = LYING_X
    for step in range(3):
        mast[1 + step, 6 + step, 0] = LOG
        mast[1 + step, 7 + step, 0] = LOG
    for y in range(5, 9):
        load[6, y, 0] = FENCE
    for x in (5, 6, 7):
        for z in (-1, 0, 1):
            load[x, 4, z] = PLANK
    load[6, 4, 0] = (170, 0)
    mast[-2, 8, 0] = STONE
    return recipe("object", mast=mast, load=load)


def boat():
    """A river boat seven long that lies along z, its y 0 in the water."""
    hull = {}
    for z in range(-3, 4):
        wide = 0 if abs(z) == 3 else 1
        for x in range(-wide, wide + 1):
            hull[x, 0, z] = PLANK
        side = wide + (abs(z) < 3)
        for x in (-side, side):
            hull[x, 0, z] = PLANK
            hull[x, 1, z] = PLANK
        if abs(z) == 3:
            hull[0, 1, z] = PLANK
            hull[-1, 0, z] = hull[1, 0, z] = PLANK
    hull[0, 1, 1] = SLAB
    return recipe("object", hull=hull)


def stall(colour):
    """A market stall five wide with a striped awning, open toward +z."""
    counter, awning = {}, {}
    for x in (-2, 2):
        for z in (-1, 1):
            for y in range(3):
                counter[x, y, z] = FENCE
    for x in (-1, 0, 1):
        counter[x, 0, 1] = PLANK
        counter[x, 0, -1] = (170, 0) if x else PLANK
    for x in range(-2, 3):
        for z in (-1, 0, 1):
            awning[x, 3, z] = (35, colour) if x % 2 else WOOL
    return recipe("object", counter=counter, awning=awning)


def waterfall(tall=15, wide=1):
    """Still water down the face of the head cliff."""
    return recipe("object", water={(x, y, 0): (9, 0) for x in range(-wide, wide + 1) for y in range(tall)})


ALL = {"stone-bridge": stone_bridge(), "covered-bridge": covered_bridge(), "rope-bridge": rope_bridge(), "windmill": windmill(),
       "wheel": water_wheel(), "crane": crane(), "boat": boat(), "stall-red": stall(14), "stall-blue": stall(11), "waterfall": waterfall()}
