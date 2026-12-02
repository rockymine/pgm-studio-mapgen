"""One team's monument on a 64x64 plot, laid out four ways, before any detail: where the spawn is, how the
lane runs, where the monument stands and how an attacker arrives. Each layout is a pgmvox raster at block
resolution, walked and measured, and drawn as a sheet for the author to iterate on.

    python layouts.py                       # renders/round1/<id>.png and renders/round1/overview.png

North (z 0) is toward the enemy; attackers enter at the plot's north edge, where the rest of a board
would be. Floors are at y 20 unless a layout says otherwise; the void is everything not drawn.
"""
import math
import os

from PIL import Image

from pgmvox.plan import graph as G
from pgmvox.plan.raster import Raster
from pgmvox.read.sketch import TEAM, SectionPanel, Sheet

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "round1")
GROUND = 20
KINDS = ["void", "floor", "lane", "plaza", "spawn", "stair", "hill", "low"]
COLOURS = {"void": (34, 38, 52), "floor": (150, 175, 110), "lane": (190, 180, 140), "plaza": (205, 200, 185),
           "spawn": (200, 120, 120), "stair": (170, 160, 130), "hill": (225, 205, 120), "low": (120, 150, 100)}
WALK = {"floor", "lane", "plaza", "spawn", "stair", "hill", "low"}
DEF, ATK = TEAM["red"], TEAM["blue"]


def plot():
    return Raster((0, 63), (0, 63), KINDS, base_h=0, base_kind="void")


# ---------- the four layouts ----------

def forecourt():
    R = plot()
    R.rect(26, 37, 52, 61, GROUND, "spawn")
    R.rect(28, 35, 30, 51, GROUND, "lane")
    R.rect(18, 45, 16, 29, GROUND, "plaza")
    R.rect(4, 11, 0, 33, GROUND, "floor")                  # west arm, from the enemy
    R.rect(12, 17, 24, 29, GROUND, "floor")
    R.rect(52, 59, 0, 33, GROUND, "floor")                 # east arm
    R.rect(46, 51, 24, 29, GROUND, "floor")
    return dict(R=R, name="A  Forecourt", spawn=(31, 56), door="north", monument=(31, 18),
                entries={"west arm": (7, 0), "east arm": (56, 0)},
                idea="straight lane from spawn to a plaza; the monument at its front edge with 16 blocks of void "
                     "in front, so attackers come round it along either arm and in from the side",
                section=("z", 18))


def corner_l():
    R = plot()
    R.rect(42, 53, 44, 55, GROUND, "spawn")
    R.rect(18, 41, 46, 53, GROUND, "lane")                 # west from the spawn ...
    R.rect(18, 25, 18, 45, GROUND, "lane")                 # ... then north: the L
    R.rect(2, 27, 2, 17, GROUND, "plaza")                  # the monument's place in the north-west corner
    R.rect(54, 61, 0, 33, GROUND, "floor")                 # the enemy's arm down the east side
    R.rect(28, 53, 2, 5, GROUND, "floor")                  # a neck from the arm along the plaza's north edge
    return dict(R=R, name="B  Corner L", spawn=(47, 49), door="west", monument=(18, 12),
                entries={"east arm": (57, 0)},
                idea="spawn off to the side, the lane turns once, the monument in a corner with two faces on void; "
                     "attackers come down the east arm and along a long exposed neck onto the plaza",
                section=("z", 8))


def terrace():
    R = plot()
    HIGH, LOW, HILL = 24, 14, 32
    R.rect(26, 37, 52, 61, HIGH, "spawn")
    R.rect(28, 35, 36, 51, HIGH, "lane")
    R.rect(18, 39, 18, 35, HIGH, "plaza")                  # the terrace, ten above the basin
    R.rect(6, 57, 0, 15, LOW, "low")                       # the basin the attackers arrive in
    R.rect(6, 13, 16, 22, LOW, "low")
    R.flight((14, 22), "e", width=(0, 3), h0=LOW + 1, n=HIGH - LOW - 1)  # a stair up the west side onto the terrace
    R.rect(46, 57, 6, 30, HILL, "hill")                    # a hill east of the terrace, eight above it
    R.flight((50, 15), "s", width=(0, 3), h0=LOW + 1, n=HILL - LOW - 1)  # climbed from the basin
    return dict(R=R, name="C  Terrace", spawn=(31, 56), door="north", monument=(28, 20),
                entries={"basin": (31, 0)}, low=LOW, high=HIGH, hill=HILL,
                idea="the monument up on a terrace over a low basin; attackers climb the stair on the west side, "
                     "or go up the higher hill to the east and bridge six blocks across onto the terrace from above",
                section=("z", 20))


def side_pocket():
    R = plot()
    R.rect(26, 37, 52, 61, GROUND, "spawn")
    R.rect(28, 35, 0, 51, GROUND, "lane")                  # the lane runs straight through: the line between spawns
    R.rect(8, 19, 28, 45, GROUND, "plaza")                 # the monument's pocket, off the line, toward home
    R.rect(20, 27, 36, 39, GROUND, "floor")                # a narrow neck from the lane into the pocket
    R.rect(0, 3, 0, 55, GROUND, "floor")                   # and the long way round: down the west edge, four from the pocket ...
    R.rect(4, 13, 50, 55, GROUND, "floor")                 # ... and up into the pocket from the south-west
    R.rect(8, 13, 46, 49, GROUND, "floor")
    return dict(R=R, name="D  Side pocket", spawn=(31, 56), door="north", monument=(12, 33),
                entries={"lane": (31, 0), "west edge": (1, 0)},
                idea="the main lane runs straight between the spawns; the monument sits in a pocket beside it, "
                     "entered through a four-wide neck from the lane, or down the west edge and in from behind",
                section=("z", 34))


LAYOUTS = {"A": forecourt, "B": corner_l, "C": terrace, "D": side_pocket}


# ---------- measuring ----------

def ring(R, m):
    """Where an attacker stands to break the monument: walkable cells within two of its 2x2 footprint."""
    mx, mz = m
    return [(x, z) for x in range(mx - 2, mx + 4) for z in range(mz - 2, mz + 4)
            if R.inside(x, z) and R.kind(x, z) in WALK and not (mx <= x <= mx + 1 and mz <= z <= mz + 1)]


def door_run(R, spawn, door):
    """Blocks of ground straight ahead of the spawn's door (SP9 wants at least 15)."""
    dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[door]
    x, z = spawn
    while R.inside(x, z) and R.kind(x, z) == "spawn":
        x, z = x + dx, z + dz
    n = 0
    while R.inside(x, z) and R.kind(x, z) in WALK:
        n += 1
        x, z = x + dx, z + dz
    return n


def measure(L):
    R = L["R"]
    E = G.graph(R, WALK)
    target = ring(R, L["monument"])
    out = {"target": target}
    D, prev = G.dijkstra(E, [L["spawn"]])
    cost, cell = G.route(D, prev, target)[:2] if len(G.route(D, prev, target)) >= 2 else (math.inf, None)
    out["own"] = cost
    out["own_path"] = G.path(prev, min((c for c in target if c in D), key=D.get)) if cost < math.inf else []
    out["enemy"] = {}
    for name, e in L["entries"].items():
        D, prev = G.dijkstra(E, [e])
        reach = [c for c in target if c in D]
        if reach:
            best = min(reach, key=D.get)
            out["enemy"][name] = (D[best], G.path(prev, best))
        else:
            out["enemy"][name] = (math.inf, [])
    # with building: an attacker may bridge over void, at three times a walked block's cost
    void = R.mask("void")
    Eb = G.graph(R, WALK, bridge=void)
    out["bridged"] = {}
    for name, e in L["entries"].items():
        D, prev = G.dijkstra(Eb, [e])
        reach = [c for c in target if c in D]
        if reach:
            best = min(reach, key=D.get)
            p = G.path(prev, best)
            built = sum(1 for c in p if R.kind(*c) == "void")
            out["bridged"][name] = (D[best], p, built)
    D, prev = G.dijkstra(E, [L["spawn"]])
    edge = [(x, 0) for x in range(64) if (x, 0) in D]
    out["half"] = min(D[c] for c in edge) if edge else math.inf
    out["jumps"] = G.jumps(R, WALK)
    out["door"] = door_run(R, L["spawn"], L["door"])
    return out


# ---------- drawing ----------

def sheet(key, L, M):
    R = L["R"]
    S = Sheet(f"DTM plot, round 1 - {L['name']}")
    m = S.map(0, 0, 63, 63, scale=8, title="THE PLOT",
              legend="north = toward the enemy; number: floor height; red: the defenders' spawn and walk; "
                     "blue: attackers' walks from the north edge; M the monument; dashed: bridged over void")
    m.raster(R, COLOURS)
    m.heights(R, min_cells=12)
    m.route(M["own_path"], DEF)
    for name, (cost, p) in M["enemy"].items():
        if p:
            m.route(p, ATK)
    for name, (cost, p, built) in M["bridged"].items():
        if built and (name not in M["enemy"] or M["enemy"][name][0] - cost > 8):
            m.route(p, (90, 160, 230), width=2)
    mx, mz = L["monument"]
    m.marker(mx + 1, mz + 1, "M", DEF)
    m.marker(L["spawn"][0], L["spawn"][1], "S", DEF)
    for name, (x, z) in L["entries"].items():
        m.marker(x, z + 1, "E", ATK)
        m.place(x, z + 4, name, colour=ATK, size=11)
    axis, at = L["section"]
    lo = min(L.get("low", GROUND), GROUND) - 6
    hi = max(L.get("hill", GROUND), L.get("high", GROUND)) + 8
    sec = SectionPanel(0, 63, lo, hi, scale=8, title=f"ACROSS AT {axis.upper()} {at}",
                       legend="true scale, looking north; the monument floats as PGM's do")
    sec.raster(R, "x" if axis == "z" else "z", at, COLOURS)
    sec.callout(mx + 1, R.h(mx, mz) + 3, "monument", dx=16, dy=-16, colour=DEF)
    S.row(sec)
    rows = [
        (f"{M['door']}", "ground ahead of the spawn door", "at least 15 (SP9)", M["door"] >= 15),
        (f"{M['own']:.0f}", "defenders: spawn to the monument", "", None),
    ]
    best = min(c for c, _ in M["enemy"].values())
    ratio = (M["half"] + best) / M["own"] if M["own"] else math.inf
    rows.append((f"{ratio:.1f}x", "enemy's walk from its spawn (estimated) / ours", "3 to 4 (GO1)",
                 3 <= ratio <= 4))
    for name, (cost, p) in M["enemy"].items():
        rows.append((f"{cost:.0f}" if cost < math.inf else "none", f"attackers walking in from the {name}",
                     "every entry reaches it", cost < math.inf))
    for name, (cost, p, built) in M["bridged"].items():
        if built:
            rows.append((f"{built}", f"blocks bridged on the cheapest built way from the {name}", "", None))
    widest = max((g for *_, g in M["jumps"]), default=0)
    rows.append((f"{len(M['jumps'])}", "jumps the layout allows", "", None))
    rows.append((f"{widest:.1f}" if widest else "-", "the widest jump", "at most 3", widest <= 3))
    S.table(rows, width=m.img.width)
    path = os.path.join(OUT, f"{key}.png")
    S.save(path)
    return path


def overview(paths):
    imgs = [Image.open(p) for p in paths]
    w = max(i.width for i in imgs)
    h = max(i.height for i in imgs)
    sheet = Image.new("RGB", (w * 2, h * 2), (246, 244, 238))
    for n, im in enumerate(imgs):
        sheet.paste(im, ((n % 2) * w, (n // 2) * h))
    path = os.path.join(OUT, "overview.png")
    sheet.save(path)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    paths = []
    with open(os.path.join(OUT, "readings.txt"), "w", encoding="utf-8") as f:
        for key, make in LAYOUTS.items():
            L = make()
            M = measure(L)
            paths.append(sheet(key, L, M))
            best = min(c for c, _ in M["enemy"].values())
            line = (f"{L['name']}: door {M['door']}, own walk {M['own']:.0f}, GO1 ~{(M['half'] + best) / M['own']:.1f}x, attackers "
                    + ", ".join(f"{n} {c:.0f}" for n, (c, _) in M["enemy"].items())
                    + ", bridged " + ", ".join(f"{n} {b} blocks" for n, (_, _, b) in M["bridged"].items()))
            print(line)
            f.write(line + "\n   " + L["idea"] + "\n")
    print(overview(paths))


if __name__ == "__main__":
    main()
