"""The jump pads of Deux Rives: where they lie, where they throw a player, and the lines of map.xml that do it.

PGM throws a player who enters a region that an `<apply velocity>` names. The studio has no field for it, nor for a team that
starts in three places, so `python3 specs/outlook-deux-rives/pads.py maps/tdm/deux_rives/map.xml` writes both after each export.
`flight` moves a player as the 1.8 client does, and `solve` looks for the slowest throw that lands from every edge of the pad.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FASTEST = 3.9                                                   # PGM cuts each part of a velocity here
PAD = (133, 0)                                                  # an emerald block, laid nowhere else

# name: the pad's middle block with the course of the feet, the middle of the landing, how far off it may be in x and z, feet there
PADS = {
    "spawn-west": ((-8, 17, -75), (-1, -55), (1, 3), 38), "spawn-east": ((7, 17, -75), (0, -55), (1, 3), 38),
    "avenue": ((0, 17, -34), (0, -9), (5, 4), 38),
    "arc-west": ((-8, 38, -55), (-20, -40), (6, 6), 42), "arc-east": ((7, 38, -55), (19, -40), (6, 6), 38),
    "street-west": ((-35, 17, -17), (-20, -37), (6, 6), 42), "street-east": ((33, 17, -17), (18, -36), (6, 6), 38),
    "hill": ((-38, 25, -59), (-23, -66), (6, 7), 38),
    "roof-west": ((-15, 42, -34), (-2, -9), (5, 4), 38), "roof-east": ((14, 38, -34), (1, -9), (5, 4), 38),
    "court": ((35, 17, -36), (51, -46), (2, 8), 34),
    "quay-east": ((32, 13, -11), (32, 11), (3, 1.5), 13), "quay-west": ((-50, 13, -11), (-50, 11), (3, 1.5), 13),
}
LIFT = (0, 3.6, 0)                                              # the middle of the bridge under the tower, straight up through both decks


def flight(start, velocity, solid, push=0.0, ticks=160):
    """The places of a player's feet, tick by tick, and what ended the flight: `lands`, `hits` or `falls`."""
    x, y, z = start
    vx, vy, vz = velocity
    far = math.hypot(vx, vz) or 1
    ax, az = push * vx / far, push * vz / far
    path = [(x, y, z)]
    drag = .546                                                 # the first tick still has the grip of the ground
    for _ in range(ticks):
        vx, vz = vx + ax, vz + az
        nx, ny, nz = x + vx, y + vy, z + vz
        parts = max(1, math.ceil(max(abs(vx), abs(vy), abs(vz)) / .4))
        for n in range(1, parts + 1):
            px, py, pz = x + vx * n / parts, y + vy * n / parts, z + vz * n / parts
            touched = {(math.floor(px + dx), math.floor(py + dy), math.floor(pz + dz)) for dx in (-.3, .3) for dz in (-.3, .3) for dy in (0.01, .9, 1.8)}
            if any(cell in solid for cell in touched):
                before = math.floor(y + vy * (n - 1) / parts + .01)
                feet = {(math.floor(px + dx), math.floor(py + .01), math.floor(pz + dz)) for dx in (-.3, .3) for dz in (-.3, .3)}
                if vy < 0 and all(cell[1] < before or cell not in solid for cell in touched) and any(cell in solid for cell in feet):
                    path.append((px, before, pz))
                    return path, "lands"
                path.append((px, py, pz))
                return path, "hits"
        x, y, z = nx, ny, nz
        path.append((x, y, z))
        vy = (vy - .08) * .98
        vx, vz, drag = vx * drag, vz * drag, .91
        if y < 0:
            break
    return path, "falls"


def edges(pad):
    x, y, z = pad
    return [(x + .5 + dx, y, z + .5 + dz) for dx, dz in ((0, 0), (1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6))]


def on_pad(x, y, z):
    """Whether a landing sets off another pad."""
    return any(abs(x - a - .5) < 1.8 and abs(z - b - .5) < 1.8 and abs(y - c) < 1 for (a, c, b), *_ in PADS.values())


def lands(pad, velocity, aim, give, feet, solid):
    """How many of the ten throws land on the aim: from the middle and each edge, with the keys let go and with forward held."""
    good, off = 0, 0
    for start in edges(pad):
        for push in (0, .02):
            path, end = flight(start, velocity, solid, push)
            x, y, z = path[-1]
            dx, dz = abs(x - aim[0] - .5), abs(z - aim[1] - .5)
            good += end == "lands" and not on_pad(x, y, z) and abs(y - feet) < 1.1 and dx <= give[0] + 1.5 and dz <= give[1] + 1.5
            off += dx + dz
    return good, -off


def solve(solid):
    out = {}
    for name, (pad, aim, give, feet) in PADS.items():
        best = None
        for up in range(8, 40):
            vy = up / 10
            reach = 1 + .546 / .09                              # what a throw goes in all once the air has taken its speed
            for share in (.8, .86, .92, .98, 1.04, 1.1):
                vx, vz = (round((a - p) / reach * share, 2) for a, p in ((aim[0], pad[0]), (aim[1], pad[2])))
                if max(abs(vx), abs(vz)) > FASTEST:
                    continue
                score = lands(pad, (vx, vy, vz), aim, give, feet, solid)
                if best is None or score[0] > best[0][0] or (score[0] == best[0][0] and vy < best[1][1] + .15 and score > best[0]):
                    best = score, (vx, vy, vz)
        out[name] = best
    return out


def turned(x):
    return -x - 1


def boxes():
    """Every pad of the map with its throw: its name, its lowest block, one past its highest, its velocity."""
    throws = json.load(open(os.path.join(HERE, "pads.json")))
    out = []
    for name, (x, y, z) in ((name, pad[0]) for name, pad in PADS.items()):
        vx, vy, vz = throws[name]
        out.append((f"pad-red-{name}", (x - 1, y, z - 1), (x + 2, y + 1, z + 2), (vx, vy, vz)))
        a, b = turned(x), turned(z)
        out.append((f"pad-blue-{name}", (a - 1, y, b - 1), (a + 2, y + 1, b + 2), (-vx, vy, -vz)))
    out.append(("pad-lift", (-1, 17, -1), (1, 18, 1), LIFT))
    return out


STARTS = [(0, 17, -70, 0), (-46.5, 25, -57.5, -35), (41.5, 17, -57.5, 30)]     # the star, the garden of Sacré-Coeur, the court of the Louvre


def starts(text, team, places):
    """A team's `<spawn>` over several places: PGM takes the one farthest from every enemy."""
    at = text.index(f'<spawn team="{team}"')
    points = "".join(f'                <point yaw="{yaw:g}">{x:g},{y:g},{z:g}</point>\n' for x, y, z, yaw in places)
    whole = f'<spawn team="{team}" kit="spawn-kit" spread="true">\n            <regions>\n{points}            </regions>\n        </spawn>'
    end = text.index("</spawn>", at) + 8 if "spread" in text[at:text.index(">", at)] else text.index("/>", at) + 2
    return text[:at] + whole + text[end:]


def write(path):
    text = open(path).read()
    text = starts(text, "red-team", STARTS)
    text = starts(text, "blue-team", [(-x, y, -z, 180 + yaw) for x, y, z, yaw in STARTS])
    start, end = "        <!-- jump pads -->\n", "        <!-- end of the jump pads -->\n"
    if start in text:
        text = text[:text.index(start)] + text[text.index(end) + len(end):]
    say = lambda place: ",".join(f"{v:g}" for v in place)
    lines = [f'        <cuboid id="{name}" min="{say(low)}" max="{say(high)}"/>\n' for name, low, high, _ in boxes()]
    lines += [f'        <apply velocity="{say(v)}" region="{name}"/>\n' for name, _, _, v in boxes()]
    at = text.index("</regions>")
    at = text.rindex("\n", 0, at) + 1
    with open(path, "w") as out:
        out.write(text[:at] + start + "".join(lines) + end + text[at:])


if __name__ == "__main__":
    write(sys.argv[1])
