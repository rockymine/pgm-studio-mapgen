"""Pillar Dash: build the world and write map.xml.

    python gen.py <build-dir> <map.xml path> [report path]

The world holds what never changes: the segment templates in a storage row (PGM captures and clears them at
load), the start grids of every area, and the lobby. The courses themselves are assembled by map.xml at match
time, one lane at a time, from the templates.
"""
import sys

from pgmvox import B, World

import course as C

SEED = 20261210
PER_TIER = 8
LANES = 40
LANE_W = 16                       # nine blocks of lane and seven of void, wider than any jump
LANE_X0 = -320
BASE = 40                         # height of every start pad
AREAS = 16                        # five rounds and eleven replays; every round gets an area of its own
AREA_DZ = 400                     # past the view distance of anyone in the area before
AREA_Z0 = 400                     # the first area, past the view distance of the lobby
STORE = (-320, 70, -140)         # template storage row: x, y, z of template 0's box
STORE_DX = 12
LOBBY = (0, BASE + 8, -40)
VOID_Y = BASE - 18                # below this a runner is sent back to the start

ROUNDS = {                        # round: (segments, cut-off seconds)
    1: (5, 75), 2: (6, 90), 3: (7, 105), 4: (8, 120), 5: (9, 140),
}
QUALIFY = 0.75                    # the share of runners that goes through each round before the last
PER_LANE = 1                      # runners sharing one lane; more than one makes runners invisible
TIER_DROP = 0.4                   # chance a segment comes from the tier below the round's
ROUND_STACKS = 3                  # stacks of wool a runner is given at the start of every round


def lane_cx(lane):
    return lane * LANE_W + LANE_X0 + 4


def area_z(area):
    return AREA_Z0 + area * AREA_DZ


def build_world(templates):
    zmin = STORE[2] - 10
    w = World(LANE_X0 - 6, zmin, LANES * LANE_W + 12, LOBBY[2] + 10 - zmin, sy=96)
    parts = [w]

    # templates in their storage row, each at the tight bounds of its blocks
    regions = []
    for tid, tier, elements, length, dy, moves, spent in templates:
        sx, sy, sz = STORE[0] + tid * STORE_DX, STORE[1], STORE[2]
        blocks = C.blocks_of(elements)
        for x, y, z, bid, d in blocks:
            w.set(sx + x, sy + y, sz + z, bid, d)
        lo, hi = C.bounds(blocks)
        regions.append(((sx + lo[0], sy + lo[1], sz + lo[2]), (sx + hi[0] + 1, sy + hi[1] + 1, sz + hi[2] + 1), lo))
    fx, fy, fz = STORE[0] + len(templates) * STORE_DX, STORE[1], STORE[2]
    fblocks = C.finish_blocks()
    for x, y, z, bid, d in fblocks:
        w.set(fx + x, fy + y, fz + z, bid, d)
    lo, hi = C.bounds(fblocks)
    finish = ((fx + lo[0], fy + lo[1], fz + lo[2]), (fx + hi[0] + 1, fy + hi[1] + 1, fz + hi[2] + 1), lo)

    # start grids: a glass box per lane on a pillar, its front wall the gate
    for area in range(AREAS):
        z0 = area_z(area)
        a = World(LANE_X0 - 6, z0 - 2, LANES * LANE_W + 12, 10, sy=96)
        parts.append(a)
        colour = C.COLOUR[min(area + 1, 5)]
        for lane in range(LANES):
            cx = lane_cx(lane)
            for x in range(cx - 2, cx + 3):
                for z in range(z0, z0 + 5):
                    rim = x in (cx - 2, cx + 2) or z == z0
                    a.set(x, BASE, z, B.STONEBRICK if rim else B.STAINED_CLAY, 0 if rim else colour)
            a.set(cx, BASE, z0 + 4, B.SEA_LANTERN)
            for y in range(BASE + 1, BASE + 4):
                for z in range(z0, z0 + 5):
                    a.set(cx - 2, y, z, B.GLASS)
                    a.set(cx + 2, y, z, B.GLASS)
                for x in range(cx - 1, cx + 2):
                    a.set(x, y, z0, B.GLASS)
                    a.set(x, y, z0 + 4, B.STAINED_GLASS, colour)               # the gate
            for depth in range(1, 9):                                        # the pillar under it
                r = 2 if depth <= 2 else (1 if depth <= 5 else 0)
                for x in range(cx - r, cx + r + 1):
                    for z in range(z0 + 2 - r, z0 + 3 + r):
                        a.set(x, BASE - depth, z, B.STONEBRICK, 0 if depth < 6 else 2)

    # the lobby: a quartz deck looking down the first start grid
    lx, ly, lz = LOBBY
    for x in range(lx - 10, lx + 11):
        for z in range(lz - 5, lz + 6):
            edge = abs(x - lx) == 10 or abs(z - lz) == 5
            w.set(x, ly, z, B.QUARTZ, 1 if edge else 0)
            if edge:
                w.set(x, ly + 1, z, B.STAINED_GLASS, 0)
    for depth in range(1, 6):
        r = 4 - depth // 2
        for x in range(lx - r, lx + r + 1):
            for z in range(lz - r, lz + r + 1):
                w.set(x, ly - depth, z, B.QUARTZ, 2)
    rules = [
        ("Pillar Dash", "Every runner", "gets the same", "course."),
        ("Rounds", "Five rounds,", "each one", "harder."),
        ("Qualify", "First 75%", "to the emerald", "go through."),
        ("Falling", "sends you back", "to the start.", "Keep going!"),
        ("Final", "First to finish", "wins.", ""),
    ]
    for i, lines in enumerate(rules):
        w.sign(lx - 6 + i * 3, ly + 1, lz + 4, lines, rot=8)
    spawn = (lx, ly + 1, lz)
    return parts, regions, finish, spawn


def write_templates(path, templates):
    """Every template as the bot reads it: its elements in local coordinates and the move onto each."""
    import json
    out = []
    for tid, tier, elements, length, dy, moves, spent in templates:
        out.append({
            "id": tid, "tier": tier, "length": length, "dy": dy, "entry_ty": C.ENTRY_TY,
            "elements": [{"kind": e.kind, "x0": e.x0, "x1": e.x1, "z0": e.z0, "z1": e.z1, "ty": e.ty} for e in elements],
            "moves": [{"kind": k, "blocks": b} for k, sl, b, ek in moves],
        })
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"lane_w": LANE_W, "lane_x0": LANE_X0, "base": BASE, "area_z0": AREA_Z0, "area_dz": AREA_DZ,
                   "templates": out}, f, indent=1)


def write_report(path, templates):
    with open(path, "w", encoding="utf-8") as f:
        f.write("Pillar Dash segment templates: every move measured against the 1.8 sprint-jump model.\n")
        f.write("jump:slack is a jump and what it has to spare; bridge/climb:N costs N placed blocks.\n\n")
        for tid, tier, elements, length, dy, moves, spent in templates:
            blocks = C.blocks_of(elements)
            kinds = " ".join(e.kind for e in elements)
            f.write(f"seg-{tid:02d}  tier {tier}  length {length:2d}  dy {dy:+d}  blocks {len(blocks):3d}  "
                    f"asks {spent} placed\n    {kinds}\n    ")
            f.write("  ".join(f"{k}:{s:.2f}" if s is not None else f"{k}:{b}" for k, s, b, _ in moves) + "\n")
        total = [len(C.blocks_of(t[2])) for t in templates]
        f.write(f"\nblocks per segment: min {min(total)}, mean {sum(total) / len(total):.1f}, max {max(total)}\n")
        for tier in sorted(C.TIERS):
            ts = [len(C.blocks_of(t[2])) for t in templates if t[1] == tier]
            f.write(f"  tier {tier}: mean {sum(ts) / len(ts):.0f} blocks\n")


def mapxml(templates, regions, finish, spawn):
    n_t = len(templates)
    dy_sets = "\n".join(f'                <set var="seg_dy" index="{t}" value="{dy}"/>'
                        f'<set var="seg_len" index="{t}" value="{length}"/>'
                        f'<set var="seg_blk" index="{t}" value="{spent}"/>'
                        for t, _, _, length, dy, _, spent in templates)
    structures = "\n".join(
        f'        <structure id="seg-{t}" air="false"><region><cuboid min="{a[0]},{a[1]},{a[2]}" '
        f'max="{b[0]},{b[1]},{b[2]}"/></region></structure>'
        for t, (a, b, lo) in enumerate(regions))
    fa, fb, flo = finish
    structures += (f'\n        <structure id="finish" air="false"><region><cuboid min="{fa[0]},{fa[1]},{fa[2]}" '
                   f'max="{fb[0]},{fb[1]},{fb[2]}"/></region></structure>')
    # a template's blocks start lo inside its box; the box sits at (lane x, cursor y - ENTRY_TY, cursor z + 1).
    # A paste lands one block short of the point given on every axis (measured in game), hence the + 1.
    dispatch = "\n".join(
        f'        <action filter="tp={t}"><paste-structure structure="seg-{t}" x="px + {lo[0] + 1}" '
        f'y="py - {C.ENTRY_TY} + {lo[1] + 1}" z="pz + 1 + {lo[2] + 1}" update="false"/></action>'
        for t, (a, b, lo) in enumerate(regions))
    gates = "\n".join(
        f'        <cuboid id="gate-{a}" min="{LANE_X0 - 1},{BASE + 1},{area_z(a) + 4}" '
        f'max="{LANE_X0 + LANES * LANE_W},{BASE + 4},{area_z(a) + 5}"/>' for a in range(AREAS))
    open_gate = "\n".join(
        f'                <action filter="att={a}"><fill region="gate-{a}" material="air" update="false"/></action>'
        for a in range(AREAS))
    round_sets = "\n".join(
        f'                <action filter="rnd={r}"><set var="k_segs" value="{k}"/><set var="cut_t" value="{s * 10}"/></action>'
        for r, (k, s) in ROUNDS.items())
    zend = area_z(AREAS) + 60
    lanes = "\n".join(f'    <cuboid id="lane-{n}" min="{n * LANE_W + LANE_X0},0,-60" max="{n * LANE_W + LANE_X0 + C.WIDTH},256,{zend}"/>'
                      for n in range(LANES))
    applies = "\n".join(f'    <apply region="lane-{n}" block-place="own-{n}"/>' for n in range(LANES))
    owns = "\n".join(f'    <all id="own-{n}"><variable var="lane">{n}</variable><filter id="ph-run"/></all>' for n in range(LANES))
    round_items = "\n        ".join('<item material="wool" amount="64"/>' for _ in range(ROUND_STACKS))
    invis = ('<effect duration="oo" amplifier="0">invisibility</effect>' if PER_LANE > 1 else "")
    sx, sy, sz = spawn
    return f'''<map proto="1.5.1">
<name>Pillar Dash</name>
<version>1.0.0</version>
<objective>Race your own course. The slowest are knocked out every round; the first to finish the last round wins.</objective>
<gamemode>arcade</gamemode>
<created>2026-12-10</created>
<phase>development</phase>
<authors>
    <author uuid="fe3608b7-d105-4029-8800-34b3147065b6"/> <!-- rockymine -->
</authors>
<constants>
    <constant id="PREFIX">`b`l[Pillar Dash]`r</constant>
</constants>
<players max="{LANES * PER_LANE}" show-name-tags="{str(PER_LANE == 1).lower()}"/>
<blitz>
    <lives>1</lives>
    <broadcastLives>false</broadcastLives>
</blitz>
<time>30m</time>
<hunger depletion="false"/>
<disabledamage>
    <damage>FALL</damage>
    <damage>ENTITY_ATTACK</damage>
    <damage>PROJECTILE</damage>
    <damage>SUFFOCATION</damage>
</disabledamage>
<kits>
    <kit id="runner">
        <clear/>
        <game-mode>survival</game-mode>
        <effect duration="oo" amplifier="0">night vision</effect>
        {invis}
    </kit>
    <!-- a round's blocks, in one kit so the clear and the stacks land together -->
    <kit id="round-blocks">
        <clear/>
        {round_items}
    </kit>
</kits>
<spawns>
    <spawn kit="runner" yaw="0" region="lobby"/>
    <default yaw="0" region="lobby"/>
</spawns>
<regions>
    <cylinder id="lobby" base="{sx + 0.5},{sy},{sz + 0.5}" radius="3" height="1"/>
    <below id="fallen" y="{VOID_Y}"/>
{gates}
{lanes}
    <!-- a runner places blocks in their own lane only, while the round runs; nothing is ever broken -->
{applies}
    <apply block-place="never" block-break="never"/>
</regions>
<filters>
    <all id="ap"><participating/><alive/></all>
{owns}
    <variable id="ph-prep" var="phase">1</variable>
    <variable id="ph-run" var="phase">2</variable>
    <variable id="ph-cut" var="phase">3</variable>
    <offset id="on-finish" vector="~0,~-1,~0"><material>emerald block</material></offset>
</filters>
<structures>
{structures}
</structures>
<variables>
    <!-- the match: which round, which area its courses are pasted into, and the phase it is in -->
    <variable id="phase" scope="match"/>
    <variable id="rnd" scope="match" default="1"/>
    <variable id="att" scope="match"/>
    <variable id="n_alive" scope="match"/>
    <variable id="n_lanes" scope="match"/>
    <variable id="lane_off" scope="match"/>
    <variable id="qualify" scope="match"/>
    <variable id="fin_count" scope="match"/>
    <variable id="rem" scope="match"/>
    <variable id="clock" scope="match"/>
    <variable id="cut_t" scope="match"/>
    <variable id="time_left" scope="match"/>
    <variable id="k_segs" scope="match"/>
    <variable id="z0" scope="match"/>
    <variable id="cy" scope="match"/>
    <variable id="cz" scope="match"/>
    <variable id="fin_y" scope="match"/>
    <variable id="fin_z" scope="match"/>
    <variable id="tier" scope="match"/>
    <variable id="tpl" scope="match"/>
    <variable id="prev" scope="match" default="-1"/>
    <variable id="dprev" scope="match"/>
    <variable id="tmp" scope="match"/>
    <variable id="lx" scope="match"/>
    <variable id="paste_ix" scope="match" default="{LANES}"/>
    <variable id="pasted" scope="match"/>
    <variable id="counter" scope="match"/>
    <variable id="cur_lane" scope="match"/>
    <array id="seg_dy" size="{n_t}" scope="match"/>
    <array id="seg_len" size="{n_t}" scope="match"/>
    <array id="seg_blk" size="{n_t}" scope="match"/>

    <array id="seq_t" size="12" scope="match"/>
    <array id="seq_y" size="12" scope="match"/>
    <array id="seq_z" size="12" scope="match"/>
    <array id="lane_alive" size="{LANES}" scope="match"/>
    <!-- a runner: their lane, their place in it, and how their round went -->
    <variable id="lane" scope="player" default="-1"/>
    <variable id="slot" scope="player"/>
    <variable id="finished" scope="player"/>
    <variable id="position" scope="player"/>
    <variable id="fin_time" scope="player"/>
    <variable id="lost" scope="player"/>
    <variable id="dxl" scope="player"/>
    <variable id="dl" scope="player"/>
</variables>
<actions>
    <!-- the templates' rise and length, read when a course is assembled -->
    <trigger scope="match" filter="always">
        <action>
{dy_sets}
        </action>
    </trigger>

    <function id="paste-seg" scope="match" params="px,py,pz,tp">
{dispatch}
    </function>

    <!-- the match starts: number the runners into lanes, centred on the grid, and start round one -->
    <trigger scope="match" filter="match-started">
        <action>
            <set var="counter" value="0"/>
            <switch-scope inner="player" filter="participating">
                <set var="counter" value="counter + 1"/>
            </switch-scope>
            <set var="n_lanes" value="ceil(counter / {PER_LANE})"/>
            <set var="lane_off" value="floor(({LANES} - n_lanes) / 2)"/>
            <set var="counter" value="0"/>
            <switch-scope inner="player" filter="participating">
                <set var="lane" value="floor(counter / {PER_LANE}) + lane_off"/>
                <set var="slot" value="counter - floor(counter / {PER_LANE}) * {PER_LANE}"/>
                <set var="counter" value="counter + 1"/>
            </switch-scope>
            <set var="phase" value="1"/>
        </action>
    </trigger>

    <!-- a round is prepared: count who is left, draw the course, and queue its lanes for pasting -->
    <trigger scope="match" filter="ph-prep">
        <action>
            <set var="n_alive" value="0"/>
            <repeat times="{LANES}" index="i"><set var="lane_alive" index="i" value="0"/></repeat>
            <switch-scope inner="player" filter="participating">
                <set var="n_alive" value="n_alive + 1"/>
                <set var="lane_alive" index="lane" value="1"/>
                <set var="finished" value="0"/>
                <set var="position" value="0"/>
            </switch-scope>
            <set var="qualify" value="max(1, min(n_alive - 1, ceil(n_alive * {QUALIFY})))"/>
            <action filter="rnd=5.."><set var="qualify" value="1"/></action>
            <set var="fin_count" value="0"/>
            <set var="rem" value="qualify"/>
            <set var="clock" value="0"/>
{round_sets}
            <set var="time_left" value="cut_t"/>
            <set var="z0" value="{AREA_Z0} + att * {AREA_DZ}"/>
            <set var="cy" value="{BASE}"/>
            <set var="cz" value="z0 + 4"/>
            <set var="prev" value="-1"/>
            <repeat times="k_segs" index="j">
                <repeat times="12">
                    <set var="tier" value="max(1, rnd - floor(random() + {TIER_DROP}))"/>
                    <set var="tpl" value="(tier - 1) * {PER_TIER} + floor(random() * {PER_TIER})"/>
                    <set var="tmp" value="cy + seg_dy[tpl] - {BASE}"/>
                    <set var="dprev" value="tpl - prev"/>
                    <break filter="all(tmp=0..18,not(dprev=0))"/>
                </repeat>
                <set var="seq_t" index="j" value="tpl"/>
                <set var="seq_y" index="j" value="cy"/>
                <set var="seq_z" index="j" value="cz"/>
                <set var="cy" value="cy + seg_dy[tpl]"/>
                <set var="cz" value="cz + seg_len[tpl]"/>
                <set var="prev" value="tpl"/>
            </repeat>
            <set var="fin_y" value="cy"/>
            <set var="fin_z" value="cz"/>
            <set var="pasted" value="0"/>
            <set var="paste_ix" value="0"/>
            <action filter="qualify=2..">
                <message title="`b`lRound {{r}}" subtitle="`7The first `f{{q}} `7of `f{{n}} `7go through">
                    <replacements>
                        <decimal id="r" value="rnd"/>
                        <decimal id="q" value="qualify"/>
                        <decimal id="n" value="n_alive"/>
                    </replacements>
                </message>
            </action>
            <action filter="qualify=..1">
                <message title="`b`lFinal round" subtitle="`eFirst to the emerald wins!"/>
            </action>
        </action>
    </trigger>

    <!-- one lane is pasted every two ticks, so no single tick places a whole round -->
    <trigger scope="match">
        <filter><pulse period="0.1s" duration="0.05s" filter="all(ph-prep,paste_ix=..{LANES - 1})"/></filter>
        <action>
            <repeat times="{LANES}">
                <break filter="paste_ix={LANES}.."/>
                <set var="tmp" value="lane_alive[paste_ix]"/>
                <set var="lx" value="paste_ix * {LANE_W} + {LANE_X0}"/>
                <set var="paste_ix" value="paste_ix + 1"/>
                <action filter="tmp=1..">
                    <repeat times="k_segs" index="j">
                        <call function="paste-seg" px="lx" py="seq_y[j]" pz="seq_z[j]" tp="seq_t[j]"/>
                    </repeat>
                    <paste-structure structure="finish" x="lx + {flo[0] + 1}" y="fin_y - {C.ENTRY_TY} + {flo[1] + 1}" z="fin_z + 1 + {flo[2] + 1}" update="false"/>
                    <!-- its runners go in as soon as their lane is down, so arrivals spread over the paste -->
                    <set var="cur_lane" value="paste_ix - 1"/>
                    <switch-scope inner="player" filter="participating">
                        <set var="dl" value="lane - cur_lane"/>
                        <action filter="dl=0">
                            <action id="to-start"/>
                            <kit id="round-blocks"/>
                        </action>
                    </switch-scope>
                </action>
                <break filter="tmp=1.."/>
            </repeat>
            <action filter="paste_ix={LANES}..">
                <set var="pasted" value="1"/>
            </action>
        </action>
    </trigger>

    <action id="to-start" scope="player">
        <teleport x="lane * {LANE_W} + {LANE_X0 + 4} + 0.5 + ((slot + 1) % 3) - 1"
                  y="{BASE + 1}" z="z0 + 2.5 - floor(slot / 3)" yaw="0" pitch="0"/>
        <velocity x="0" y="0" z="0"/>
    </action>

    <action id="to-finish" scope="player">
        <teleport x="lane * {LANE_W} + {LANE_X0 + 4} + 0.5" y="fin_y + 1" z="fin_z + 5.5" yaw="0" pitch="0"/>
        <velocity x="0" y="0" z="0"/>
    </action>

    <!-- every course is down and every runner in their box: count down, then open the gates -->
    <trigger scope="match">
        <filter><after duration="4s" filter="all(ph-prep,pasted=1)" message="`aGo in {{0}}"/></filter>
        <action>
{open_gate}
            <sound key="note.pling" pitch="2"/>
            <message title="`a`lGO!"/>
            <set var="phase" value="2"/>
        </action>
    </trigger>

    <!-- the round clock, in tenths of a second, and the cut-off -->
    <trigger scope="match">
        <filter><pulse period="0.1s" duration="0.05s" filter="ph-run"/></filter>
        <action>
            <set var="clock" value="clock + 1"/>
            <set var="time_left" value="cut_t - clock"/>
        </action>
    </trigger>
    <trigger scope="match">
        <filter><pulse period="0.5s" duration="0.05s" filter="ph-run"/></filter>
        <action>
            <message actionbar="`a{{f}}`7/`a{{q}} `7through  `8|  `e{{s}}s `7left">
                <replacements>
                    <decimal id="f" value="fin_count"/>
                    <decimal id="q" value="qualify"/>
                    <decimal id="s" value="ceil(time_left / 10)"/>
                </replacements>
            </message>
        </action>
    </trigger>

    <!-- a runner reaches the emerald: their place and time, as The Funky Queen records a race -->
    <trigger scope="player">
        <filter><pulse period="0.2s" duration="0.1s" filter="all(ph-run,finished=0,ap)"/></filter>
        <action filter="on-finish">
            <set var="finished" value="1"/>
            <set var="fin_count" value="fin_count + 1"/>
            <set var="position" value="fin_count"/>
            <set var="fin_time" value="clock"/>
            <set var="rem" value="qualify - fin_count"/>
            <sound key="random.levelup"/>
            <message title="`a`l#{{p}}" subtitle="`7through in `f{{t}}s">
                <replacements>
                    <decimal id="p" value="position"/>
                    <decimal id="t" value="fin_time / 10" format="0.0"/>
                </replacements>
            </message>
        </action>
    </trigger>

    <!-- a fall: back to the start of the round, or onto the pad for a runner already through -->
    <trigger scope="player" filter="all(ap,fallen)">
        <action>
            <action filter="finished=1"><action id="to-finish"/></action>
            <action filter="finished=0"><action id="to-start"/></action>
        </action>
    </trigger>

    <!-- out of the lane: back to the start, as a fall is -->
    <trigger scope="player">
        <filter><pulse period="0.25s" duration="0.05s" filter="all(ph-run,ap)"/></filter>
        <action>
            <set var="dxl" value="player.x - (lane * {LANE_W} + {LANE_X0} + {C.WIDTH / 2})"/>
            <action filter="any(dxl=..-7,dxl=7..)">
                <action filter="finished=1"><action id="to-finish"/></action>
                <action filter="finished=0"><action id="to-start"/></action>
            </action>
        </action>
    </trigger>

    <!-- the round ends when the spots are filled or the time is up -->
    <trigger scope="match" filter="all(ph-run,rem=..0)" action="phase := 3"/>
    <trigger scope="match" filter="all(ph-run,time_left=..0)" action="phase := 3"/>

    <!-- the cut, as TNT Tag ends a round: every runner not through is out -->
    <trigger scope="match" filter="ph-cut">
        <action>
            <action filter="fin_count=1..">
                <switch-scope inner="player" filter="all(ap,finished=0)">
                    <set var="lost" value="1"/>
                    <message title="`c`lToo slow!" subtitle="`7Knocked out in round {{r}}">
                        <replacements><decimal id="r" value="rnd"/></replacements>
                    </message>
                    <kit><effect duration="3" amplifier="10">instant damage</effect></kit>
                </switch-scope>
                <set var="rnd" value="min(5, rnd + 1)"/>
            </action>
            <action filter="fin_count=0">
                <message text="${{PREFIX}} `7Nobody reached the emerald. The round is run again."/>
            </action>
            <set var="att" value="att + 1"/>
            <!-- every area used: the match ends rather than paste a round over an old one -->
            <action filter="att={AREAS}..">
                <message text="${{PREFIX}} `7Every course area has been raced. The match ends here."/>
                <set var="timelimit" value="0"/>
            </action>
        </action>
    </trigger>
    <trigger scope="match">
        <filter><after duration="4s" filter="ph-cut" message="`7Next round in {{0}}"/></filter>
        <action>
            <set var="phase" value="1"/>
        </action>
    </trigger>
</actions>
</map>
'''


def main():
    build_dir, xml_path = sys.argv[1], sys.argv[2]
    report = sys.argv[3] if len(sys.argv) > 3 else None
    templates = C.build_all(SEED, PER_TIER)
    parts, regions, finish, spawn = build_world(templates)
    import shutil
    shutil.rmtree(build_dir, ignore_errors=True)
    for i, part in enumerate(parts):
        part.save(f"{build_dir}/part-{i}", "Pillar Dash", spawn)
    with open(xml_path, "w", encoding="utf-8") as f:
        f.write(mapxml(templates, regions, finish, spawn))
    if report:
        write_report(report, templates)
        write_templates(report.replace('segments.txt', 'segments.json'), templates)
    print(f"{len(templates)} templates, {len(parts)} world parts")


if __name__ == "__main__":
    main()
