# Generation notes — what the API does not say

Everything here was learned by driving the live API and reading a column back. `ORDER-OF-WORK.md` is the page
that comes first and says *when* each decision is made; this is what none of the studio's own answers can say
about the instruments, in twelve chapters in that same order. Open the chapter for the stage being worked
on rather than the file.

**What the studio can state about itself is not repeated here**: the routes and their fields are in
`GET /api/openapi/v1.json`, every rule id is in `GET /api/rules` with what it means and how to fix it, and a
posted field that went unread comes back as `field not read` naming its own JSON path.

This file is only what none of those can say — a fact about how two correct mechanisms interact, a number a
gate does not check, a read-back that lies.

**A fault the studio has since fixed does not belong here.** An entry naming a task id as an open gap is a
debt that comes due the moment the task ships, and it then reads as a limitation the studio no longer has —
so every claim is checked against the running API, and against the source where two answers disagree, before
it is kept. This file carries no task ids for that reason.

**And what a technique card demonstrates is not repeated here either.** `techniques/` is twenty-two cards,
each one instrument worked through on a committed board with the reads that prove it, so where a card exists
this file states the claim in a sentence and points at it. What stays is what a card cannot be: the fact that
two correct instruments interact, the number no gate checks, the read-back that lies, and the author's own
rulings — those last are `WHAT-A-BOARD-IS-MADE-OF.md`'s where they are about how a board should look.

---

## The board, before anything is drawn

What is decided before a shape exists, and what cannot be recovered by deciding it later.

### Construction before dressing: a coherent terrain first, platforms as layers

The first drawing states the board's **arrangement** — which ground is where, at what height, next to what. It is not
the board's finished shape, and cutting it into more shapes to get a shape is the failure this section exists to name.

The worked failure is **13 shapes at 6 surface heights**, then
`themeByHeight` mapping each of those 6 heights to a theme. The theme partition is therefore the height
partition, which is the shape partition — the board's look is decided by how it happened to be cut up rather
than by any reading of the terrain, and it comes out chopped instead of coherent.

The order that works is the other way round. Author the terrain the map is played on as **one shape**, or as
few as the arrangement genuinely needs, and reshape it per vertex until it reads as ground. Then put the
platforms a match needs — a monument shelf, a middle plateau — on **layers over it**, which is what a layer
is for: `addLayers` with a `base_y`, a footprint, and its own theme. Those 13 shapes are one terrain shape
plus two platforms.

A shape earns its place by stating something the arrangement needs: a height a lane climbs, the ground a room is
seated on, a footprint the symmetry fans. A shape that exists only so a theme can be hung on it should not exist.

---

## The arrangement

The arrangement is which ground is where, at what height, next to what, and every rule here is about a
relation between two areas of ground.

### Read the arrangement as a grid

`GET /api/map/{slug}/render/debug?format=text` answers the stored board as a grid, and it takes `box=x0,z0,x1,z1`
to cut it down. Take one before dressing anything.

The faults that cost the most are **relations between two areas**, and a grid is the only view that puts two
of them on the same rows:

```
  -1 |    MMMMMMMMMMMMMMMM    |     M = a neutral bar, sixteen wide
   1 |          NNNN    OOOO  |     N = the build zone that reaches it, four
```

Sixteen against four is a landform most of which no journey reaches, and it is one glance. The renders that
get looked at instead — the ground map, the heightmap, the theme swatches — are pictures of a *world*, and a
picture makes a long bar look like a good idea. Nothing in the picture states the width of the window that
reaches it. The same grid catches the rest of the family: a wool room touching the spawn apron (`lane width`), an
approach whose wall can be walked round because the ground reaches past it, a spur that connects to nothing.

### On half a box the goal bands cannot all hold

Four terms measure where a goal stands and every one of them is a band with two ends. The ratio of the enemy
walk to the author's own wants **[3.0, 4.0]**; the walk from its own spawn wants **[40, 90]** blocks; two
goals of one team want **[35, 65]** between them; and the two teams' goals want **[85, 150]**.

With the doors 134 blocks apart on a 130 × 120 board and a goal a distance `d` along the line between them,
that is `d` in [27, 34], `d` ≥ 40 and `134 − 2d` ≥ 85 — three of them with no common point. A board too small
cannot satisfy them, and neither can one whose halves are too far apart to be reached.

All four are complaints, so a board may take `d` = 33 — the ratio in band, the other two read and left —
where the built ground makes the enemy's walk longer than the straight line, as a beck with one bridge does.

### Reachable is not used, and every gate before coverage measures the first one

`team gap width` on the strait, the traversability components, the goal ratios, the group symmetry error — every gate a
board passes before it exports asks whether ground **can be got to**. None asks whether any journey **goes
there**. A board can pass all of them while carrying whole landforms no player has a reason to walk.

`GET /api/map/{slug}/coverage` is the read that answers the other question. Two builds of one board differing in a single decision read **27.2%** of their ground dead and **0.8%**.
The first spanned its neutral bar `x −40..40` while the build zone crossing it spanned `x −10..10`, so every
journey over the bar was a bridge through that twenty-block window and the ground either side of it was dead
by construction. The second cut the bar to the build zone's own width.

The general shape of the mistake: **a mid-board stepping stone is used only across the width of the build zone
that reaches it**, and the corridor margin buys back six blocks and no more.

A water lane buys back none — a lane sits outside the build slice and therefore outside the navigable set, so
no route is walked through one.

Coverage is a **measurement, not a gate**: nothing refuses on it, which is exactly why a run that does not
read it lets a board ship with a third of its ground unused.

### A hole is ground no shape covers, or a subtract

**A hole is made by arrangement or cut with a layout `subtract`.** Shapes that ring a gap leave one, and a
`subtract` shape cuts one through ground that is already drawn.

**A wool board is where holes belong.** Over 400 boards composed at `players=32`, `rot_180`, 63% of hubs are
`ring` or `double-hole`, 19% of frontlines are `twin`, and 10% of wool approaches are `donut` — all bodies
with a void in them. Of the 98 shape cards, 73 are donuts. `docs/gameplay/match-flow.md` §3.2 is what the holes
are for.

### A lower shape enclosed by higher ones is not a cut

**The rasterizer gives a contested column to the taller add.** A `beck` shape at surface 7 with ground at 12
either side of it exists, is listed in its group and never appears in the world. Measured: a transect across it
read `11 11 12 12 13 13 14` straight over the top, the fluid prop drawn for its bed sat on the surface like a
puddle, and `GET …/preflight` answered **export gate OPEN**.

What cuts it is an `addShapes` entry with **`override: true`**, which moves the shape into the second pass of
`((adds − subtracts) ∪ override-adds) − override-subtracts` and overwrites the column it lands on outright.

### A wool room needs a way in

`room unreachable` refuses a wool room that shares no edge with other ground or a build area, so no door can
be cut into it. Draw the ground up to the room rather than round a gap.

### A wool room's foundation is bedrock to y 0, so it needs land on all four sides

A stamped wool room fills its whole rectangle and fills **downward in bedrock**: the column under
such a room reads floor at `y 25` and bedrock from `y 24` to `y 0`. Nothing about that is visible
in a plan view or at the export gate. It is visible in the world as a 25-course
bedrock cliff wherever the cell beside the room is void or lower, which on a board where the room is the
full width of the spur it hangs off is every cell of two of its four sides.

So a room gets ordinary ground either side of it and behind, all at the same height. Read
back, the ground either side of the room is the room's floor and the room's own wall starts at it: the plinth is
under the land rather than beside it.

### A spawn hall gets one door unless it states more

A spawn that states no door gets one, on the wall its facing leans into. State the doors with
`PUT /api/map/{slug}/intent/pieces/{id}/doors`, and read back what a room is built with from
`GET …/intent/pieces/{id}/doors` and `GET …/intent/pieces/{id}/interior`.

`facing` takes eight values, the four walls plus the four corners — `back-right` on a corner hall points the
player between two walls and yaws `315`, which names no wall at all. The **march between two rooms is an
approach the dressing keeps clear at both ends**: `kept clear ground` declined a tree at four separate
positions along one before it was moved off the march entirely. Read `06-claims.txt` before seating a prop near
a room, not after.

### The iron cube stands OUTSIDE the room shell

`iron does not fit` reads *"inside the piece"* and it is easy to read that as *inside the room*. The cube is `IronSpan`
square, stands **in the ring between the shell and the edge of the room's region**, and holds `IronGap` blocks of clear air
to the wall.

On a 20 × 20 region whose shell is inset one and five in front of the door, that ring is the five-block door
apron and nothing else: the cube fills it, three blocks of cube and two of air, and anywhere in the hall is
unplaceable. Shrinking the building widens the ring.

**An iron marker builds one of two structures, and where it is stated decides which.**
A marker on the spawn rides
`SpawnIntent.Iron`, is resolved beside the framed room, and comes out a **3 × 3 × 3** block sized to the slot
the framing carved for it. A standalone iron cube, listed with the intent's structures, stamps a plain
**4 × 4 × 4** cube.

**An iron marker beside a spawn takes a bite out of the building rather than adding to it.** Measured on one
board: the spawn cube framed 18 blocks wide with the marker absent and 14 with it present, and the four blocks
given up are exactly where the armoury stands.

**An iron cube away from the spawn is no fault, and only the spawn-bound one regrows.** The studio writes
the renewal of the spawn's cube into the `map.xml`; a standalone cube is mined once.


### A wall closes one line, not a route

A wall is bedrock two thick along its `points`, three courses over the highest ground it crosses, added with
`POST /api/map/{slug}/intent/pieces` as `{"kind": "wall", "points": [[x, z], …]}`. It closes exactly that line. A
`donut` wool box has a lane down **each** side of its hole, and a wall on one is walked past on the other.

**Count the ways round the thing before counting the walls.** `wall not rounded` complains where ground a player
stands on runs past either end, so run the wall from void to void, and bend it where the straight line cannot.
Where the ground is too wide to close, cut a neck into it and wall the neck.

**Stand it apart from the room.** `wall apart from wool room` complains of a wall that shares a face with the
room, `wall back from wool room` wants 10 blocks between them, and `approach wall mouth` wants the way it
closes to be 10 to 20 blocks wide. A defence chest is its own piece, and one placed beside a wall fronts away from it.


### On a bridging board the gaps are the design, so state them first

Six-block gaps between groups answer `corridor width` (a corridor under ten wide), `void hop` (a hop outside 10–20)
and `team gap width` (a strait outside 15–40) on every pair, and they are right: a six-block gap is a running
jump. Fix the four numbers — the hops and the strait — and fit the groups round them.

---

## A board somebody else arranged

What the composer answers, what it does not, and what taking one of its boards over costs.
This section is how to browse the composer at all, and the rulings.

### Browsing the composer is a two-call loop over a library, and its census is the vocabulary

`GET /compose?players=&symmetry=&from=&count=&hub=&front=&wools=` returns a page of the studio's board
library, fewest complaints first: cards carrying the descriptor that names each board, its complaints, a
structural read and a picture. `POST /compose/map` makes a map of one and answers its slug: a sketch with one shape per box and the
intent it is played by, read back by slug like any map.

**The library is 500 boards per size band and symmetry, composed ahead of time, and nothing is composed on
request.** A page is a read, the feed ends where the library does (`end`), `matching` counts the filter's
matches across the whole library, and `observed` counts every board held for the settings
(`pgm-studio/docs/tools/generator.md`).

The vocabulary it filters on: hubs `ring|bar|double-hole|twin|P|G|single`, frontlines `twin|single|bar|none`,
wools `i|l|donut|u|h|clamp`. **There is no `u` frontline** — `u` is a wool family, and the frontline that
reads as a U opening forward is `twin`, a bar with two prongs off it.

**The cell is a drawing scale and the composer draws on four blocks**, so every width it builds to is stated
in blocks and divided by the cell; the library holds the four-block cell only. **10 and 12 players give
identical boards**, because the count names a size band rather than a budget of its own, so the library holds a
board once per band and labels it with the count asked for.

Hub forms seen in 48 seeds at 16 players: `bar`, `ring`, `single`, `twin`, `g`, `double-hole`, `p`; wool
shapes `i`, `l`, and `donut` five times in forty-eight — five pieces round a hole.

### A composed unit is offset, not symmetric about the centre line

`players=24&symmetry=rot_180&wools=i` pins a team unit of **142 proxy cells** — hub 66, frontline 30 + 14,
spawn 6 and its room 6, two wools 10 each — on a **22 × 36** bbox, and both halves with the mid come to about
**0.36** fill: about a third of the bounding rectangle is land.

The shape that gets there spans `x −11..3` of a board running `−11..11`: the unit is **offset**, its own
`rot_180` image takes the other side, and the two interlock so that each row is about half land. A unit
authored symmetric about `x = 0` fills **0.774** of its own bounding rectangle, and is complained of by `front line width`
for the 24-cell frontline that shape produces and by `lane length` for its chain. Both name symptoms; the cause is the
arrangement.

### The composer's holes are made by arrangement, and nothing marks them

A double-hole hub's two slots and a U wool's notch are the *shape of the pieces*, not a region: no field
names them and no gate defends them. The predicate to find one is a void cell with land in
all four directions within reach — open sea is void with nothing beyond it, and a shape may hang over that.

**A hole is never scenery, and nothing but this sentence defends one.** What the composer encircles is ground
players go round, and the walls a board hangs on it are drawn to guard exactly that ground; filling it makes
them guard nothing (the author's ruling). Both ways of filling one store at **200** with `drawn over a subtract` — a plain add
draws nothing, an override add fills it — so the complaint is the whole of the defence. Where the void wants
to change shape, **redraw the subtract** rather than writing an add over it.

### Three rulings about taking a board over, which are the author's and not a gate's

**Ground taken out for a build area is the cheapest edit that changes how a board is fought over.** Take it
out of the layout and add a build area over its rectangle (`POST …/intent/pieces`, `{"kind": "buildArea", …}`). On a `rot_180` board with one wool a team both sides spawn, turn the same way and run past each
other down the lane furthest from their own spawn; taking that lane out means an attacker takes the near lane
or bridges under fire, and the two teams meet instead of trading.

**A wall is a barrier with no gate, and that barrier is the feature.** Three courses of bedrock over the highest
ground it crosses, two columns deep: a defender builds on it and cannot lose it, and its height is what an
attacker bridges. It goes on the approach and not in the hub, and `wall apart from wool room` complains of one
on the room itself.

**Never chamfer a corner a build zone or the front line attaches to.** Taking a compiled outline's corner back
is an ordinary layout edit, but a diagonal on an edge somebody bridges from leaves them a triangle of ground
nobody can build on. Take the corner off the outer coast, where a coast is only a coast.

### A contested middle wants a structure, and a structure is one thing's layer per span

The neutral holm both teams bridge to is the ground most worth building on, and a flat island is nothing to
arrive at. What it wants is a **double deck** — four legs at the corners, a floor with three blocks clear
under it and a roof with four clear between — so the same piece is a height to hold and a room to hide in
(the author's ruling).

**A leg passing a floor is two spans in one column, which one layer cannot hold.** Cut the legs at each floor
instead and give every span its own layer naming one `structure` thing. Make the footprint **odd in both axes about
the centre** and it is its own `rot_180` image; an even span is one block off-centre, which on a rotational
board is one team's middle.

### On a composed board the props are searched for, and the search is not the authority

Every arm is ten blocks wide with a road down the middle and void around it, so there is no landscape to
place by eye — fourteen declines on one board, half of them `prop with no ground`. A search over the
authored half is instant and answers the truth, and three things decide whether it answers about the board
you have.

**Store the compiled intent first**, because the rooms, the doors and the spawns are not in the claims map
until then. **Test every candidate's `rot_180` image** as well as the candidate. And **ask it of a board with
no props on it**, because a tree raises its own column's top and claims the cells its crown covers.

**What it answers is where a prop MAY stand, and how many stand there is the author's.** Planting every site a
legal field offers is a forest, and a board of ten-block corridors has no room for one.
`WHAT-A-BOARD-IS-MADE-OF.md` §where a tree stands carries his rules, and the card carries the worked field
region by region — including the two the studio enforces by itself, a wall's approach and a one-cell tread,
which answer **0** legal cells without being asked.

**A search is also narrower than the studio, so check a site against the dressing pass.** A filter that keeps
only cells with eight level neighbours refuses every **rim** cell, because beyond a rim is void and a
neighbour that is not ground fails the test; what the studio asks is ground under the trunk, three clear of
the paving, unclaimed and not kept clear. On a bar twelve deep with a five-wide road down it the rim is the
only row left, so the search's silence there is conservatism and not a refusal.

---

## The layout

What a refinement is keyed onto.

### The compiler groups groups by mirror, not by landmass

Every fanned piece lands in one group called `team` however many separate rocks they are, and every
on-axis piece in `neutral`. An archipelago of a team group plus a flanking skerry is therefore **one**
group `team` covering two landmasses.

Two consequences worth having before authoring one. **Nothing on `neutral` is mirrored for you**: a non-fanned
group stamps its shapes once, so every shape on it has to be authored as an explicit pair about
the origin or the two teams play different ground in the middle.

And **an authored shape naming no group joins the first one**, which on a compiled board is the fanned one,
so it is fanned. That is right for a shape meant to be a team's, and right for one on an on-axis group **only
if that group is its own rot_180 image** — authoring such a ring as half its points plus their negations makes
it exactly that, at no cost. A shape that belongs somewhere else names its group.

### `shapePropsById` reaches a compiled shape's geometry, not only its knobs

`tools/README.md` lists the mergeable fields as `relief_scope`, `controls`, `anchor_heights` and
`height_mode`. The merge is a plain dict update over the stored shape, so **`vertices` merges too** —
which is what lets three rectangles that fuse into one polygon be replaced by a
hand-authored ring with a full handle table. A 24-vertex ring and 24 control entries posted this way draw
no `field not read`. Pieces at one `surface` fuse into one shape, so keeping every generating piece at the same
height is what makes there be exactly one shape to replace.

### `PUT …/sketch` replaces

`PUT …/sketch` replaces the blob verbatim and is what an edit loop wants. A spec-driven build states a whole
source every time instead: `drive.py` stores through `PUT /map/{slug}/source`, which replaces the map at the
slug outright.

---

## Shapes

A shape is drawn on a layer and resolved against every other shape there. Its height, its edge and its footprint are three separate statements, and each has its own field.

### A fluid prop fills its own band, not the level it finds

A fluid prop states the level it fills to, and it fills **its own band** rather than the pan it stands in: a
level above the ground around it floods outward to wherever that level still holds, and a level below the
bed's own floor fills nothing. The bed is carved first and the fill is stated second.

`techniques/water` is the worked card — six bodies of water, one of them lava, and five ways to lose one.

### A flight's anchor is an absolute height, and a modifier does not move it

A flight states the height it starts from as a number, and the modifier stack leaves a shape stating a
`height_mode` where it was told: reshape the ground under it and the flight stays put, landing proud of the pan
or buried in it. `…/walk` is the read that says so. `techniques/ramp-and-stair` is the worked card — a tilted
polygon against a stack of plates, and which one walks.

### `height: N` puts the top block at `y = N−1`

Confirmed at every tier on every board that has traced a real map. Any plan matching absolute heights is one
low until this is applied.

### Among the shapes of one layer, the taller override-add wins the column — not the later one

`RasterGroup` resolves a layer as `((adds − subtracts) ∪ override-adds) − override-subtracts`, and both sets
are accumulated through `MergeCell`, where **the taller surface wins**. Only the *set* an override-add belongs
to is privileged; within that set, document order decides nothing.
`techniques/combined-shapes` is the worked card.

**So a wall that meets a ramp is drawn in halves, one either side of it.** An end wall drawn as one rectangle
across the mouth of a ramp is 15 courses where the ramp under it is 7, so the wall wins every column they share
and the way down ends in solid rock — measured, a three-block plug sealing both mouths, with `island not reached` reporting
676 and 294 places of standable ground with no route onto them. The general form: on one layer, anything
shorter than what crosses it is not in the world there.

The cheap check is a column transect down the way in. A ramp that works reads one course of fall every two
blocks the whole way; a plugged one reads a solid run where the air should be, and the export gate stays open
either way.


### A subtract's `floor` and `height` are not read: the whole column goes

`RasterGroup` resolves the subtract side of a group as a **set of columns to delete**, so the shape's own
height never enters the calculation — `height: 1` and `height: 40` on one footprint carve the same
channel. Only the shape's own bounds are checked, and `unbuildable height` complains about a height past the world roof
while carving exactly as before.

Relief moves a surface and a subtract removes it. What puts ground back over a cut is an override add at a
floor **above** the subtract's, which bridges it; the same shape at the cut's own floor refills it.
`techniques/cutting-a-hole` is the worked card.

### A ring is one polygon, and it is what a floor that rises or a surface that falls is drawn with

Nesting settles a contest by height — the taller add wins the column and brings its own floor — so nested
shapes write any field that **rises** inward from one shared floor with no subtraction and no complaint. A
ziggurat, a cone and a solid dome are all that one move.

**A rising floor is right in the world and wrong in the report** (every nested pair is a span the layer had to
drop: eleven discs as a hollow dome raise **sixteen** `stacked in one layer`), and **a falling surface is wrong in the world and
silent** (eleven nested discs as an amphitheatre build a flat plate 22 cells across, with no finding of any
kind).

**What both cases want is shapes that do not overlap, which is what a ring is.** An outline is filled even-odd,
so one polygon — the outer circle, a slit inward, the inner circle the other way round, and back — is an
annulus with no subtract in it. `techniques/sculpture-with-layers` is the worked card.


### An override add follows the modifiers unless it says otherwise

Override decides who wins the column among the shapes on a layer and says nothing about the modifier stack, so a
Hill's or a Level's surface replaces the top of a wall, a flight, a hill or a rim inside its mask as readily as
it does bare ground.

A thing keeps its stated top with `"height_mode": "level"` and `"skirt": 0` — level for an absolute
top, skirt zero for a sheer face — because an erected shape is applied over ground the modifiers have already
made. `relief_scope: "hold"` keeps the shape's own column out of the stack. One or the other, never both.

An override add carrying neither leaves a twenty-seven-course wall level with the ground beside it.

### An override add standing in ground keeps the ground under its floor

An override add overwrites the column it lands on, and where the ground's ordinary span reaches the override's
floor the built column runs from the ground's floor to the override's top. So a wall traced along a lip may
state a floor a few courses under the bed — `floor: 12` against a bed at 17 — and the bed is still under it.

A deck stated above the ground's top keeps the air beneath it, and a slab over open void still lays the
bedrock plate below.

Measured: canal walls, a spawn stair and cairn walls standing over a void from y0 to their floors cost
25,000 blocks of hand fill under them, where the same layout with the ground kept costs none.

### `skirt` decides whether an erected shape is a landform or a monument

Probed on flat ground: a `skirt` of **0** builds the edge as one sheer step of the whole lift, a skirt of about
**half the lift** builds two-block risers, and a skirt **at or over the lift** builds one-block risers all the
way round. So `raise 7, skirt 10` is an outcrop a player strolls up and `raise 7, skirt 0` is a standing stone,
from the same two fields.

**`skirt` is one number for the whole outline**, so an outcrop is uniformly walkable or uniformly steep;
`anchor_heights` tilts the *top*, not the edge, and there is no per-vertex skirt.

**Grass painted back over it is the rest of the merge, and it is free.** A path prop replaces the surface
finish and adds no cell, so two to five `worn` brushes with a grass pave, drawn as tongues over a crag's
shoulders, let the rock show through instead of the grass stopping dead at the shape's outline.


### An erected shape is the pillar idiom, and its theme has to go in `fill`

`height_mode: raise` with `skirt: 0` and `floor: 0` is one abstract monolith: the top stands a stated amount
over whatever ground the footprint covers, the face is sheer on every side, and `anchor_heights` slants that
top per vertex. Leave `controls` off entirely and the corners stay sharp, which is what makes a stone read as
broken rock. This is a **different device** from a stack of plates at successive `height`: plates are a
staircase, a raise is a thing standing in the terrain.

**Put the pillar theme's `banded` stack in `fill` as well as `surface`.** The surface bucket is the top few
courses, so a stack stated only there bands the head of a 30-block monolith and leaves the whole face plain —
and the face is the entire point.

**And take the pillar out of the ground's tone family.** On a board whose exposed ground is stone, a pillar
painted andesite and cobble is terrain wearing a different seed, and `render/debug?tone=paint` shows it as ground. The
rule the brief states for a building is the rule for an erected landform too.


### `height_mode: sink` is a quarry, and its anchors are its depth

`sink` cuts the footprint into the ground it stands on and `anchor_heights` states how deep, so a quarry, a
dock and a sunken yard are one shape rather than a subtract and a refill.


### `height_mode: raise` measures from the median ground under its whole footprint

The top is a fixed amount above "the ground under it, **read at the covered cells' median**": one number for
the shape, not a value per cell. The consequence is the one that bites on a slope — the median is the middle of
the range the footprint straddles, so an outcrop lying across a terrain step stands `median + anchor` high while
its foot on the low side is much lower, and the face a player meets there is the lift **plus the step**.

A crag with a lift of 7 across a nine-block step read as a fourteen-block wall, and no readback mentions it. A
`transect` across the footprint before building says how large the step is.

### A raise over void builds from its own floor

Past the coast there is no ground to read, so the column falls back to the shape's `floor` and a ring
that overhangs the sea by two cells builds two seven-block stubs at bedrock beside the group. It is
terrain, so nothing declines it. Audit every ring for sea cells as well as hole cells before using it.

### A shape that holds keeps a vertical-sided crown

A shape carrying `relief_scope: "hold"` and no `height_mode` keeps the column it was drawn with — a flat crown on
vertical sides — while the modifiers reshape the ground up to its edge. A `height_mode` of `level` states the
same crown at an absolute height and is the other way to ask.

### A shape declaring a `height_mode` needs no `relief_scope`

A `height_mode` says the shape stands **out** of the ground, applied over ground the modifiers have already made,
and it holds against the stack without a scope. `relief_scope` is `hold` or absent: `hold` keeps the shape's own
column out of every modifier and absent lets the modifiers reshape it. `techniques/made-ground` is the worked
card.

**A `skirt` is paid for from every side at once, so one over half the shape's narrow dimension leaves no top.**
On a 26-deep plate: `skirt` 0 leaves all 26 cells at the stated height, `skirt` 6 leaves 15, and `skirt` 14
leaves **2**.

### A ramp between two tiers is four fields and works first time

`height_mode: "level"` plus `anchor_heights` is a tilted plane — vertices in order, one height each:

```json
{ "id": "ramp-d", "type": "polygon", "operation": "add", "floor": 0,
  "height": 22, "height_mode": "level", "skirt": 0,
  "vertices": [[-46,68],[-34,68],[-34,82],[-46,82]], "anchor_heights": [22,22,26,26] }
```

Measured down `x = −40`, joining a shelf at 22 to a crest at 26: z66 → y20, z70 → y22, z74 → y23, z80 → y25.
A path prop laid over it paves the slope, so the ramp reads as a built stair. Four of these turn a stack of
terraces from a series of one-way drops into a zigzag climb.

### A ramp at one course a cell builds as treads of two, and a two-block rise is a placed block

A ramp falling one course per cell rasterises as treads of two, because a cell is two blocks and the fall is
taken once per cell: what a player meets is a two-block rise, which is a placed block rather than a walk.
**Run at least twice the rise** and the treads come out one course each. `techniques/ramp-and-stair` is the
worked card, with the same climb built both ways.


### Three points and a plane is how you tilt a shape deliberately

`anchor_heights` states a height per vertex, and three points define the plane the rest of the shape is fitted
to — so a deliberate tilt is three anchors chosen for the plane you want rather than a number per corner
adjusted until it looks right. `techniques/ramp-and-stair` is the worked card.


### `rot_180` maps a shape centred on the origin onto itself, so a central lake may be any shape

The mirror does not force a circle; assuming it does is what produces one. Any outline with a
half-turn in it is already symmetric, so a profile of radii covering **half** a turn, repeated at
θ+180°, gives a lobed, elongated or kidney-shaped water that fans without error. Smoothstep between
the profile's entries or the outline comes out faceted, and give the helper a `swell` so an outer
ring can depart from a circle less than the waterline while staying the same shape — that is what
keeps a beach an even band round a shore that is nowhere an arc.

### A thing's layer is built once unless its group says it mirrors

A layer's shapes are fanned onto the symmetry's orbit axes only where the group carrying them has
`mirrors: true`. A group is the unit, not the layer and not the shape, and both `SketchGroup.Mirrors` on the
wire and `tools/sculpt/props.py`'s `LayerBuilder` default it to `true`, so everything a team owns is fanned
without asking. Every factory in that module forwards `**kw`, so `mirrors=False` is how a landmark seated on
the symmetry centre says it is already its own image.

**Nothing reports the difference.** The store answers 200, `preflight` opens, and its mirror check reads
spawns, wool rooms and build zones rather than made geometry, so a curtain wall, a gatehouse or a cloister
built for one team and no other passes every gate the pipeline has. On a `rot_90` board three of the four
teams simply have no castle; on `rot_180` one side has one and the other does not.

`GET /api/map/{slug}/column` is what sees it, and the image coordinate has to be exact: the reflection of
block `z` is **`−z−1`**, not `−z`, so under `mirror_z` the image of `(x, z)` is `(x, −z−1)`, under `rot_180`
it is `(−x−1, −z−1)`, and under `rot_90` it is `(−z−1, x)`. Probing `(x, −z)` lands one block off the
image and reports a difference on a board that is exactly symmetric.

A structure that *is* its own image — one centred on the origin under `rot_180`, or on `z = 0` under
`mirror_z` — keeps `mirrors: false`, and then its own shapes have to be symmetric too: eight causeway
trestles at `z −10, −5, 1, 6` are not, and the deck above them is, so the two teams meet a neutral
crossing propped at different spacings.

### A group that does not mirror stamps its shapes once; its dressing still fans

Two different rules, and they are easy to swap. `SketchRasterizer` mirrors a shape only when its
**group meta** says `mirrors`, so a middle group built as its own `rot_180` image stamps each of
its shapes exactly once — a second crag on the far lobe has to be written out,
`[[-x, -z] for x, z in ring]` with the same anchor heights, which turns the plane with the ring.
`Decorator` fans **every prop over the map's symmetry order** regardless, so a stand of trees on one
lobe is already the stand on the other, and scattering a second one there finds no room.

### Bending is a roughener; reshaping is per vertex

A bend moves every cut point on a ring at once by a formula. That is right where a whole edge should read
rougher and wrong where one place should differ from the others — pulling a bay, widening one flank, cutting
the notch a lane runs through. Those are one point each, and a bend does them by making the entire outline
uniformly wobbly and the one place unchanged.

The three routes are `PATCH …/shapes/{id}/vertices/{index}` (move one point), `POST …/vertices` with
`{"after": n, "x": …, "z": …}` (add one on that edge; the answer says the index it landed at) and
`DELETE …/vertices/{index}`. **Every other point of the outline is exactly where it was drawn after each of
them**, which is the property the whole thing exists for: a board's shapes abut, and an edit that drags a
ring's other points opens ground between two that were flush. `techniques/flat-ground` is the worked card.

State the point in the insert rather than splitting first and moving second: the one call is atomic, so a point
that would fold the ring leaves the outline untouched. Omitting `x`/`z` is the midpoint anchor — a corner half
way along a wall, placed before it is decided where it goes.

**A spec states them under `editShapes`**, an ordered list per shape replayed after the store and **before**
any bend, since a bend resamples whatever ring it is given. Each op names exactly one index — `after` inserts,
`index` moves, `remove` drops — and one naming none or two stops the run rather than guessing. The indices
shift as the ring grows, which is why the run prints where each point landed.

**A hand works at a larger scale than a bend does.** One board's four ground shapes, reshaped by hand from four
vertices to between six and eleven, grew 14,250 blocks² of compiled rectangle into 16,008 drawn — and of the 36
drawn vertices, 19 sit outside the rectangle they came from by 2 to 20 blocks. That is not reachable by any
whole-ring transform, and it is reachable one point at a time.


### The bend is the studio's, and the side is the author's

`POST …/shapes/{shapeId}/bend` draws a compiled outline as a coast. **The outline's own vertices never move** —
that is the rule that makes one safe, and it is the studio's.

Which way the cut points go is `side`: `out` is the default and is the slight bloat that makes a compiled
rectangle read as land, `in` keeps the drawn footprint where shapes abut on a measured strait, and `both`
wanders across the drawn line. The side is decided by offering each inserted point both perpendiculars
and taking the one that lands where it was asked to — right for a ring wound either way and for a concave
stretch as readily as a convex one, which a shoelace sign is not.


### A vertex insert names the edge leaving that vertex, and the index moves under it

`POST …/sketch/shapes/{id}/vertices {"after": n}` inserts on the edge from vertex *n* to *n+1*, so the index
to state is the one **before** the edge wanted — and after a run of inserts it is not the index that edge
started at. Ten inserts on a six-vertex ring put the west flank at index 9 rather than 8, and `{"after": 8}`
landed on the board's own back edge and folded the ring.

A folded ring refuses nothing. The store answered 200, the export answered 200, `preflight` answered **export
gate OPEN**, and the world carried **ten blocks of void inside the landmass** at `x −30, z 40..49`. A transect
is what found it. Count the indices as the ring grows, or read back the index each insert answers with.

### Bézier `controls` — the semantics, and where the curve actually is

`controls` is per vertex and states the handles of the curve leaving that vertex, so a ring's curve lies
between its points rather than through them: the drawn outline is what the vertices *suggest*, and the built
coast bulges outside the ring on a convex stretch and inside it on a concave one. Anything measured against the
authored polygon — a prop's footprint, a strait's width — is measured against the wrong line.

`techniques/curved-outlines` is the worked card, with the tangent continuity a closed ring needs and what each
handle length does to the coast.


### A corner recipe does not make a coastline: a closed ring wants tangent continuity

Handles chosen per corner give a ring that is smooth at each vertex and kinked between them. What a coastline
wants is the handles of the edge arriving and the edge leaving to be collinear at every vertex, which is one
rule over the whole ring rather than a recipe per corner. `techniques/curved-outlines` is the worked card.


---

## Layers

A layer is a slab keeping one span per column, so a cell may be on several and the air between them is the feature. What reads a stacked board reads one number per column, and that is where the surprises are.

### A layer is a slab with its own base_y, and the air between two of them survives

`layers[]` replaces the legacy single `layout`: each entry is `{id, name, base_y, layout:{shapes,
groups}}`, and a cell's column is that layer's `[floor, top]` shifted by `base_y`. The same `(x, z)`
may appear on several layers, which is the whole feature — two solid spans in one column with air
between them.

```python
if not layout.get("layers"):                     # the compiled document carries `layers: null`
    layout["layers"] = [{"id": "ground", "name": "Ground",
                         "base_y": 0, "layout": layout.pop("layout")}]
layout["layers"].append({"id": "terrace", "name": "Terrace", "base_y": 20,
                         "layout": {"shapes": [...], "groups": [...]}})
```

**Pop the old `layout` key.** `SketchRasterizer.ResolveLayers` reads `layers` *or* `layout` and
returns on the first, but `SketchLayout.IslandIds` reads both without an early return, so leaving it
behind doubles every group id.

**`floor` is the underside**, measured inside the layer: `base_y 20` + `floor 4` is a soffit at y24, and the
slab's thickness is its solved surface minus that.

**The modifiers run over every layer that draws no thing, as a world y**, so a Level's `top` and a
Hollow's `floor` are heights read off `column` on an upper storey as on the ground.

**The gap survives because `TerrainPainter.Paint` writes only over stone.** Its band stack runs
bedrock-to-top and would fill the air between two slabs; the stone-only invariant is the one line
that makes stacking work.

### The order a stack is written in is a tiebreak, and nothing else

`TerrainPainter.Paint` orders the layers by the lowest surface each one carries and paints each over its
own span, so a storey's bands stop at its own floor and the document's order is a tiebreak between layers
standing at one height. A storey listed after one that stands over it is painted correctly either way.

A shape the refinement draws naming no layer does not depend on it either: it joins the compiled ground,
wherever `addLayers` with `"below": true` has put that in the stack.

**`stack out of order` reports where the list is not in the order the world builds.** The list is what a reader and the
storey strip walk and `base_y` is what the world is built from, so the two disagreeing is worth saying even
though nothing is lost. A sculpture drawn out of layers has no stacking order to be in, which is what a
layer's `thing` says.

### Two layers may share one course and no more

A layer's segment top is `base_y + height` while its built top block is one lower, so two layers whose
spans meet exactly share one course and build correctly. **One lower than that is `layers overlap`**, and the slab is
absorbed exactly where the layer below reaches it. `techniques/stacking-layers` is the worked card — two solid
spans in one column, and the three ways the air between them is lost.


### `thing` and `seat: "ground"` are what a layer says when it is a thing rather than terrain

**A sketch states its things once, in `things`, each an `id` and a `kind`.** The kind is `structure` (a game
piece stamped or derived), `prop` (a decorative piece with variables that brings its own paint) or
`object` (a fixed body placed by id and only turned). A layer names the thing it is a slice of with
`thing`; a thing `things` does not state is `thing not stated` and is read as an object.

A layer naming no thing is ground, and every stacking rule is written for ground: `layers overlap` reads two layers
whose spans meet as a lost gap and `island not reached` reads an overhang as standable ground nothing reaches. Neither is
true of a sculpture, and a layer's `thing` is what takes it out of both walks. Measured on one board of
twenty things, all fourteen `island not reached` findings were ground layers — a torus on edge, a hollow sphere and a
wheel raised none between them.

**`seat: "ground"` is what puts one on the ground, and it reads the ground itself.** A shape on an ordinary
layer states an absolute floor, so on a grade it is buried at one end or hanging at the other whatever
number is chosen. A seated layer is dropped until its lowest floor is one above the lowest ground under its
footprint, and the terrain under that footprint is then **cut to that course**, so the thing beds in rather
than perching on the uphill side.

Measured on one grade: a crate stated at `base_y` 15 — read off `POST …/sketch/columns` as the highest ground
under it — came out brick y15–19 over a gap at y14 and grass at y13. The same crate ten blocks away stating
no height at all came out brick y12–16 on grass at y11, where the grade beside it tops at y13.

**One `thing` is what keeps a thing in one piece.** A sculpture is one thing to an author and many layers to
the rasterizer, and layers naming the same `thing` are seated together over the union of what they cover —
without it a two-layer wheel would be seated twice, by different amounts, and come apart at its run boundary.

### A thing that cannot be drawn is written as a solid and compiled, and the layer count is then measured

`tools/sculpt/solid.py` states a model — boxes, ellipsoids, frusta, tori, revolves, swept tubes, lifted
sheets, and union, intersect, difference and shell over them — and `tools/sculpt/layers.py` compiles
`{(x, y, z): material}` into layers by run index. Nothing states a layer count: a column's blocks split into
maximal runs of one material, the n-th run of every column goes on layer n, and the stack is as deep as the
busiest column is complicated.

**On a shape a hand would have drawn it draws exactly that**, which is why it is the top of one ladder rather
than a second system: a 32 × 2 × 7 wall written as a `box` compiled to **one layer and one rectangle**, the
same rectangle the hand states. A torus on edge came out two layers and 116 shapes from 1,472 blocks; a
hollow sphere two thick, two layers and 190 shapes — two runs is what a hollow ball has, whatever its radius.

**What it costs is editability and `palette shows only its edge`.** A compiled document is rectangles that happen to look like a
wheel, where a drawn one is a circle with a radius an author can still drag; and every compiled shape is a
thin strip, so 217 of one board's 240 `palette shows only its edge` shapes were the compiled four of twenty panels. A compiled
thing wants a solid theme or a material, never five buckets. `techniques/sculpture-with-layers` is the
worked ladder, one shape to a compiled solid.

### What a thing costs in layers is its columns, not its palette

A layer holds one span per column and a run of one block is what a span is, so the question a layer count
answers is how many separately-painted runs the busiest column of a thing passes through.

Measured on one box, 12 × 12 and nine courses: one paint is **one** layer; the same box in three horizontal
bands is **three**, because its column reads sandstone, then stone brick, then planks, and a layer cannot
hold three; three paints as three boxes side by side is **one**, because no column passes through two of
them. A solid with one run per column is one layer of geometry and as many of colour as it has bands.

### Everything downstream of a stacked cell reads one number: the surface top

Every read and every pass past the rasterizer takes a cell's **surface top** and nothing else, which has four
consequences. **A placement climbs onto the upper layer by itself.** **The covered ground keeps its own
paint**, because the painter hands each layer its own floor. **A covered floor is not in `themes/census`**, so
a board's paint figures are about its roofs. And **the covered ground cannot be dressed** — the pass seats on
the surface top, so nothing can be placed under a deck.


### A ground ramp meets an upper slab by touching it, and nothing else is needed

**Overlap the two footprints by a column** and the ramp arrives: no join, no shared course, no field to state.
**`island not reached` at the store door is what reports the miss**, and it is silent on the join itself — a ramp that lands
one block short reads as standable ground with no route onto it.


### Lifting the ground to make room for a storey under it moves the markers too

`shapePropsByHeight` moves the landmass's **floor** and leaves its surface where it was, which is what makes
room for a storey underneath. The intent states where the spawns and the goals sit, so moving the refinement alone
leaves every marker at its old height under ground that has risen — thirteen courses under, on one measured
board — and the buildability check then reports every placement as over open void.

**A placement reads as over open void unless its column has a span at Y = 0.** A storey resting at `floor: 1`
leaves the whole board without one, so the board that looks right in a section answers wrong at the gate.

### The bedrock floor goes under what rests on it, and under nothing else

`TerrainBuilder.Build` writes bedrock at y0 under a column whose own floor is the bedrock course or the
first block over it. A bridge slab across a strait, a deck overhanging a court and any layer standing at a
`base_y` of its own stand on nothing and are plated with nothing, so the fall under them stays void and those
columns stay out of the Y0 set a void filter reads.

A one-thick slab at `floor: 0` writes no stone at all and the bedrock is its whole ground, which is why the
test reads the floor rather than what the fill wrote.

Measured on a deck oversailing its court by four columns: out past the court's edge the column is **one solid
block** — the deck's own course, no fill under it and no bedrock. `techniques/stacking-layers` is the worked
card for all of this.

### A channel's line is the lowest surface its band crosses, and everything over that line is emptied to it

**This is the one sentence most of a fluid prop's behaviour follows from.** The body takes the lowest surface
its band crosses and empties every column over that line down to it, so **a channel run down a fall is built as
a trench, not as a beck**. **A bridge is bitten through only when the prop names no layer**, and naming one is
the whole fix — every prop kind takes the field. `techniques/water` is the worked card.


### A prop's claim is a claim of one storey

`GroundClaims` is keyed on the layer as well as the cell and each placement is handed one storey's
view of it, so two props are in each other's way only where they share ground: a building on the
`deck` layer at y38 and one on `ground` at y18 do not collide, and neither does an oak on a floating
group and the river under it. `ground taken` and `road standoff` both read that book, so the standoff to a
road is measured against roads on the prop's own storey. Two props on the **same** layer still have
to be moved apart on the ground.

### A goal states its storey in the intent

An entry of the intent's `destroyables` or `cores` carries `layer`, beside its `anchor` and `float`. A goal
naming none resolves against the highest layer, so a monument stated for a hall lands on the deck roofing it,
with nothing declined. Naming a layer the board has no ground on is a `no such layer` decline for a prop; for a
goal it is the top surface again.

### A stroke ignores `layer`, so a floor with a roof over it is marked with a shape

A stroke reads the surface top of every column it crosses, whatever layer that top belongs to, so it cannot be
kept to one storey. **Mark a covered floor with a shape instead** — a shape states its layer and a stroke does
not.


---

## Painting

A theme is stated on a shape and a cell goes to one of them. What decides which is not what decides the column's height, and the two answers differ more often than they agree.

### Height and paint resolve overlaps by *different* rules

Height goes to the **taller** shape and paint to the **smallest themed** shape whose top is that tallest top,
so the shape that owns a cell's height and the shape that owns its paint need not be the same one. **Check
which way round each join sits before building.** `techniques/combined-shapes` is the worked card.


### A shape owns the paint on a cell only where its own drawn top is the tallest drawn top there

The paint of a cell goes to the smallest themed shape whose **drawn top** is the tallest drawn top there, so a
patch that is shorter than what it lies on paints nothing. **A shape stating no height at all is one course at
bedrock, not "no opinion"**, and **`override: true` does not rescue a brush that is too short** — override
decides a set, not a height.

**So the form a patch takes is the ground's own `floor` and `height`, and the modifier stack settles the height.**
A shape declaring a `height_mode` is a candidate whatever its height and is never flush, which is why a patch
meant to lie in the ground must not declare one. `techniques/painting-a-patch` is the worked card.


### A fill pattern is a plane until it states a `rise`, and the studio complains of one without

A sampled field with no vertical period resolves every block of a column alike, so a face of it comes out in
vertical stripes. **`flat pattern on a face` complains of a fill or wall pattern that states no `rise`**, and two or three courses
against a `cellSize` of nine or ten is what the committed bodies use. **The criterion
`surface one course` complains of a surfacing block with a full block over it** — only plants, leaves and snow
lie on grass. Both are stored and built as stated, so read the complaints before the picture.


### A voronoi's bands are rings inward from a cell boundary, and the last one takes the rest

`VoronoiMaterial.Resolve` walks the band list and stops **one short**, returning `Bands[^1]` for
everything the earlier bands did not claim. The value it walks is the Worley `F2 − F1` gap — small
against a cell boundary, largest at a cell's centre — so the bands are **depths measured inward from
the boundary**, not weights over an area, and the last band's stated thickness is read by nothing.

So `voronoi(seed, 7, [(SAND, 4), (RED_SAND, 2), (GRAVEL, 1)])` is not *sand with a seventh of
gravel*; it is a **gravel bed with sand along the cracks**, because gravel takes every cell interior.
Write the ground the board is made of **last** and put the veining before it:
`[(GRAVEL, 1), (RED_SAND, 2), (SAND, 1)]` is a sand wadi with gravel in the cracks and a red margin
round each patch. A voronoi is a diagram, not a mixture.

### A theme has no bucket keyed on elevation, so rock above a treeline is a second shape

A modifier moves the surface inside its mask and a theme is scoped to a shape, so nothing paints by altitude:
`banded`'s axis is `depth` or `inward`, and a pattern's `rise` makes its field three-dimensional rather than
selecting by height. Ground that changes material where it gets high is a second shape standing where the
high ground is, with `relief_scope: "hold"` and its own theme.

### A cliff's strata belong in the `wall` bucket, because a cliff is what that bucket paints

**The wall is the column's body at an edge, not a coat on a slope**: the bucket paints the face a drop
exposes, so a cliff's strata go there and nowhere else. **`rimEdges` decides how much the rim claims and the
difference is large** — `void` caps every edge over nothing, and a piece standing over void is rim all the way
round. **A `height` stack leaves everything under its own `from` to the bucket beneath**, and one block is
enough. `techniques/theme-buckets` is the worked card, one bucket at a time over one ground.


### A shape thinner than three cells has no interior column, so a theme paints it out of two buckets

A column is interior only where it has ground on all eight sides, so a wall two cells wide has none: every
column of it is an edge, the rim and the wall are the only buckets that reach it, and the theme's surface
stack is nowhere on the thing. `palette shows only its edge` says so at the store door and names the layer and a coordinate.

Measured side by side on one board: a rectangle stated at ±1 comes out **two** cells wide and every column
reads chiseled brick over plain — rim, then wall — while a polyline of radius 1.5 beside it comes out
**three**, and its middle column reads mossy brick, plain brick, then stone: surface, then fill. One cell of
width is the difference between a theme using two buckets and one using four, which is why a thing thinner
than that is painted with a material instead.

### A shape that states a `material` and no `theme` is counted under the ground it stands on

`GET …/themes/census` files a cell by the theme of the group it belongs to, so a shape carrying only a
`material` never appears as its own entry. On one board of sixteen pads the ground theme came back with
**seven** distinct surface blocks — grass, sandstone, planks, stone and three bricks — because four
sculptures on it were painted by material rather than themed, and the themed ones accounted for the other
entry's two.

### `globals.surface` is a floor and the theme's `surface.depth` is a thickness

They are different numbers and they interact: a board flattened at 9 under a stack 9 deep has exactly
one stack's worth of ground, so a coast rim cut one block into it leaves two blocks standing over the
void. Raising the ground's surface is what buys the stack room to be a soil profile — turf, dirt,
gravel, rock — which is what a cliff face is made of when `rim` and `wall` are both off.

### A theme and a house style are snapshots, and `field not read` does not reach inside them

Everywhere else, a field the studio did not read comes back named. A **theme** and a **house style** are
stored as opaque snapshots, so a misspelled field inside one is dropped in silence and the pattern renders as
a flat swatch at 200.

**`GET /api/terrain/patterns` is the field list** — fourteen kinds with their exact field names. The ones that
have been guessed wrong: `noise` takes `stops`, not `palette`; `voronoi` takes `bands` of `{material, depth}`,
not `palette`; `checker` takes `even`/`odd`, not `a`/`b`; `banded`'s axis is `axis`/`beyond` over a `stack`,
and there is no `inset`; `teamTint` takes `blockId` and `neutral`. Read the endpoint rather than the type name,
and preview what you wrote: `POST /api/terrain/material-preview?format=png` answers the pattern as an image.

**A theme's `fill` is what fills a tall shape; the surface is only its top courses.** A 44-block hoodoo banded
through `surface` alone comes out banded in its top four courses and plain below. Put the `banded` stack in
`fill` as well and the strata run the whole column.

**A style fork that repaints `wall` and not `storeys[*].wall` is half a fork.** The storey stack carries its
own wall, and on a two-storey preset the storey is most of what a section shows. The exception is `Stilts`,
whose whole idiom *is* storey 0's wall (air over a beam course) — repaint that and the stilts disappear.

---

## Buildings

A house is placed by hand rather than scattered, so the gates that filter a prop do not filter it.

### A room's building defaults to its region, and `house` separates the two

The default shell is the room's region inset one block on every side where the room states no house, so
a **20 × 20** spawn region stamps an **18 × 18** house — a hall, not a spawn hut. `house.wings`
states it instead, written with `PUT …/intent/pieces/{id}/house`; `room outside its piece` refuses a room that
reaches outside its ground, and the `room building not too long` cap reads the rectangle the export
actually stamps — the stated one, or the default.

So a wide protected apron with a small house on it is expressible, since the region is still the protection
and the spawn's own ground.

Watch the marker parity while shrinking it (`marker between grid and block`): a room of an even width takes a whole
`at`, an odd number takes a half, and mixing them is a complaint.

### A placed building is capped at 192 blocks of wing, and a storey wall at `clear + 1` courses

The cap is on the wing's own length, and a storey's wall is `clear + 1` courses whatever else the style says.
**`POST /terrain/prop-preview` is the read for a multi-wing house** — it answers the whole building against a
theme without building a world.


### `site not level` is gated on the building's own height, not on the wall it stands against

A house straddling the rim of a pit eats the wall. The decline fires at a rise of `wallCourses + 2 × roof
pitch` — 7 for a one-storey shell, 13 for a two-storey one — so **the taller the building, the deeper the
pit wall it may quietly carve away**. A one-storey shell is refused at rises of 11 and 12 where a two-storey
one is allowed all three.

Built, the column under such a house has lost every course above its floor while the column one cell outside
the footprint is whole. Check a footprint against the rim it sits on rather than against the rule.

### Wing corners are inclusive, and the joint roles are ridge-derived

A wing's rect is inclusive at both ends, so a wing stated the way a rectangle usually is comes out a block
longer than intended. **Which rectangle is the hall and which the wing follows from the ridges**, not from the
order they are written: **a roughly square hall ties its ridge `AlongX`, which is `ridges not end to end` waiting to happen.**
`techniques/a-house-and-its-wings` is the worked card. All five house-joint rules are
complaints: the house is built with the joint as it was drawn.


---

### `roomStyles` has three states and the third one is a placeholder

`roomStyles` binds a shell for `wool` and for `spawn`, and each of the three things it can say means
something different: an **object** is the bound style, an explicit **`null`** is open ground with no
building, and an **absent** key is that kind's built-in shell — a bedrock box.

The third is the one that costs a build, because nothing is wrong with the document. A board whose key the
studio does not bind stores at 200, pre-flights **OPEN**, exports at 200, and builds its rooms as the box:
`y24 Bedrock · y16 Bedrock` where the bound style reads `y26 Bricks · y16 Gravel`.

**No rule complains about a room left in the box.** The criterion `bedrock where allowed` counts its bedrock, and
the eye scene shows it. Bind both keys of `roomStyles`, or state `null`, before the first build.

Two things name a wrong key. The per-part route refuses an unknown part outright — 400, *"a map binds a shell for
wool and spawn, and nothing else"* — and the whole-layout write names the key under `field not read`, because the
unread walk descends into the type and reports a property it has nowhere to keep. Read those findings and a
mis-keyed shell cannot reach a world.

### A house style in a dressing document is not a house style

`roomStyles` takes a bare `HouseStyle`. `dressing.styles` takes a `PropStyle`, which is polymorphic — so the
same document two keys away needs the discriminator: `{"kind": "house", "shell": <HouseStyle>}`. Without it
the answer is **`unreadable field`** naming the recipe and the field, and the same holds for any material inside the
shell that names no `kind` — a storey `deck` written as a band stack is `shell.storeys[1].deck`.

---

## Dressing

The dressing pass seats props against a book of claims. A decline arrives on a 200 and means the thing is not in the world, so what the pass will refuse is worth knowing before it is asked.

### A thing built out of terrain has to say so, or a road and a river will eat it

An override add on the ground layer — a town wall, a crop bed, a well's rim, a flight of stairs — is written
by the painter with a theme like any other ground, so nothing separates it from the sand beside it.

A stroke repaints the top block of every column it crosses, and a channel takes the *lowest* surface its band
crosses as its line and cuts every other column in the band down to it: a wall standing seventeen
courses over a river comes out as a hole through the wall, filled with water.

Mark such a shape `keepClear` and its columns join the dressing keep-out exactly, with no margin, so a road
still runs through a gate. A keep-out **stops** a prop rather than routing one, so a stroke that would have
crossed the marked shape wants redrawing too.

### A standing stone is terrain, and `keepClear` is what makes the pass see it

An authored shape is ground as far as the dressing pass is concerned: **without `keepClear` a prop does not
stand beside the shape, it stands on top of it**, and nothing reports that. **An authored shape needs a field
for each pass it crosses** — `keepClear` for the props, and the same shape named by a stroke's own exclusions
for the paving.


### A prop is judged at every image of its orbit

A rock beside a building on an on-axis group is a rock inside that building's own rot_180 twin, and the pass
declines the whole prop rather than the image — so a site filter that tests only the authored cell is testing
half the map. Measured: three of one build's four declines were images rather than originals. Test `(x, z)`
and its orbit image against everything.

### The authored ring is not the coast

A Bézier edge bulges *outside* the vertex polygon on a convex stretch and *inside* it on a concave one, so
testing a footprint against the raw vertices rejects good sites and passes bad ones. One house corner sat 1.5
blocks inside the drawn polygon and 1 block past the built shore, and `prop with no ground` was the first thing to say so.

Flatten every ring at the rasterizer's own 16 samples per edge before testing anything against it.

### A decline and a complaint are two answers, and only one takes the prop out of the world

Both arrive in the dressing read's `declines` array on a 200, and the `severity` field is the whole
difference. A **decline** means the prop was never written; a **complaint** means it stands, minus what was
cut off it. Measured on one board of 124 props: 20 declines and 4 complaints among 24 entries.

**`prop cut off` is the report that matters for a body.** It carries no `severity`. *"seats clear of what it then reaches into: 62 of its
99 blocks are inside something already standing and were not written, and that cut 0 more off its own
footing, which stand in the air. 37 block(s) are in the world"* — a rock seated at the foot of a 63° face.
A prop seats on its **feet** and is then written wherever it meets air, so standing clear of something is not
the same as fitting beside it.

### A copied tree is a recipe with a body, and the body is the whole of it

A style of kind `recipe` labelled `tree` carries the blocks that were cut out of a world, so its footprint, its foot and its crown are
whatever was cut rather than whatever was asked for. **A body's foot is every cell of its lowest course**, and
that is what a standoff is measured from — a nine-cell foot owes three blocks from each of its nine.

**A hand-built crown is not symmetric and not even solid, and a tree still holds the whole disc out to its
farthest leaf**, holes and all, so what decides a spacing is that radius: ten for `large-pine-1`, which admits
a neighbour twelve along x and not before. `techniques/trees-and-boulders` has both bodies measured against a
template.


### A prop is tested at its lowest course and claims everything it covers, and every distance follows

The pass seats a prop by its **lowest course** and then claims every cell the whole prop covers — a tree the
disc out to its farthest leaf — which is what makes a crown a keep-out and a trunk a seat. **So what two trees need between them is one crown and not two**,
and **a boulder's standoff is measured from its body**, so its centre owes the standoff plus its own reach.
`techniques/trees-and-boulders` is the worked card, one ladder per rule.


### `ground taken` between props is footprint overlap, not a standoff

Two props contest only where their claimed cells overlap: there is no margin between them beyond their own
footprints. **The pass runs by kind** — fluids, strokes, houses, boulders, trees, flora — and the document's
order is the order only within a kind, so a rock written after an oak is still placed before it.


### A path's band follows the spline, not your polyline

A polyline's points are run through a centripetal Catmull-Rom spline at eight samples a segment before the
band is offset, so four clicked points become a twenty-five-point centreline and the band is wider of the
corners than the points suggest. **A building may end a road and never stand across one** (`road cut by a building`).
`techniques/polylines` is the worked card.


---

### `road standoff` measures to the cells a stroke claims, and a wide brush is still a road

The standoff is measured to the **paved cells**, not to the centreline, so a wide brush is a keep-out as wide
as itself plus the kind's standoff — three for a tree, two for a boulder. **A `solid` band has a constant edge
and a `rough` one does not**, so a rough brush's keep-out is a range rather than a number.
`techniques/trees-and-boulders` prices both against a measured ladder.


### `boulder on a face` is a rock's rule and nobody else's, and it complains rather than refusing

Only a boulder is asked about the grade it stands on, and the answer is a **complaint**: the rock is in the
world, leaning. **The angle it compares against is the theme's own cliff band, not a constant**, so the same
face complains under one paint and not under another.


### Only `worn` spends `coverage` — `rough` fills its band solid

`coverage` is read by `worn` alone: `rough` fills its band solid and wanders the band's edge instead. **A
stroke prop takes five styles and a polyline shape takes three**, and `stones` spaces discs along arc length,
which is the stepping-stone crossing nothing else draws. **A seam wants two tongues with their bands left
whole**, and the mixing belongs in the pave rather than in the brush.
`techniques/painting-with-a-stroke` is the worked card.


### A pave is a full terrain material, but a stroke answers only one of its four axes

A `pave` takes any terrain material, but a stroke hands it only the **surface** axis, so a path cannot be
banded across its own width by its material — that takes two strokes, one inside the other.


### A stroke is turned away by `keepClear`, and by a stamped block, and by nothing else

A stroke repaints the top course of every column it crosses, and the only things that stop it are a shape
stating `keepClear` and a block a stamp has already placed. **A bridge needs no marking, because it is not on
the layer the stroke names** — a stroke ignores `layer` and reads the surface top, so a deck over a gorge is
out of its way by construction. `techniques/painting-with-a-stroke` is the worked card.


---

## The export

Two gates are heard for the first time at the export, after the whole world is built, and nothing earlier predicts them.

`techniques/objectives-and-clearances` is the worked card: one island with a monument, a core and a wool on
it, and the same board exported again with one fault in it at a time.

### `float` is geometry and `leak` is an attribute, and a goal at float 0 is not a goal

**A goal's base is the standing level plus its `float`**, so the float is what lifts a monument off the ground
and `leak` is a word about what happens when it is broken. A goal at `float` 0 is not a goal: a core on the
ground cannot leak and a destroyable on the ground is trivially covered.
`techniques/objectives-and-clearances` is the worked card — what `float` builds, where `leak` lives, and the
two gates heard only at the export.


### A goal in a room is refused at 409, a prop in its clearance is only reported

**`goal outside spawns` and `goal outside wool rooms` refuse a monument or core that overlaps one of those
rooms.** A goal over the void is judged by `goal beside land`, `goal clear of edge` and `goal over land
beside`, which are complaints. **`prop in a goal's clearance` is a decline at 200**: the prop is left out and
the board exports.


### A placement carrying `"stamp": null` voids the whole intent PUT

The call answers **200** with an empty body and stores nothing — not the placement, not the teams, not
`maxPlayers`. Omit the field rather than stating it null. It is the only call in the studio that reports
success for having done nothing.

### The keep-out of `prop in a goal's clearance` is bigger than it sounds, and it is the first thing a prop hits

A **10-block square about the goal's anchor** — 441 cells reaching Chebyshev 10 — tested against a prop's
footprint **plus its eaves**, and against **every orbit image** of it. It is the first thing a prop near a
monument hits, and `techniques/objectives-and-clearances` has the ladder that finds its edge.


### Cut the holes first, then place the goal

A goal placed before a sally port is cut through the ground under it ends up overhanging the void, and nothing
says so until the built board is judged.

### The export does not object to a goal underground

A goal over the void is judged against the land, which is the
set of `(x, z)` the rasterizer produced across **every** layer, so a column under a slab is land.
`everything reached` reads the same spans and a cell on two layers answers twice, so an undercroft is a place the
walk can stand in. A monument sealed under a concourse exports at 200 as long as something walks to
it. Where that way in is a ramp without headroom, `island not reached` names the places nothing can reach — 3,336 of
them on one measured board.

### An erected shape raises the build cap twenty blocks above itself

The ceiling is `BuildCeiling.Of(highestGround)` — the tallest **terrain** column plus 20 — and an erected
shape is a terrain column. Five hoodoos topping at y43 over ground topping at y14 wrote
`<maxbuildheight>64</maxbuildheight>`: twenty-one blocks of clear air over the picket they were meant to be
un-bridgeable above.

**Erected terrain cannot be used as an unbridgeable wall.** It is an obstacle nobody climbs; it is not one
nobody bridges. The same arithmetic means one tall shape hands the whole board a ceiling it did not want.

### A board whose ground crosses the origin gets a bedrock observer platform in its middle

A composed board's intent puts the observer over the centre, a bedrock pad above the middle of the board. State
`observer` in the intent to move it; a height of 55–60 keeps it out of the way.

---

## Reading it back

Every read but one is a projection. Which one to reach for is decided by what the question is about, and the picture is never the answer to a question about a number.

**One route draws every flat picture of a board: `render/debug`.** Its query words choose what it shows. `tone` colours
the columns by block, family, piece, stage, paint, angle, reach, mirror or walk cost, and `contour`, `cut`, `steps`,
`distance`, `artefacts`, `highlight` and `outline` draw over it. `format=text` answers the same as words.

**Three routes draw in the round: `render/eye`, `render/isometric` and `render/xray`.** They are for how a board looks.

The rest answer numbers: `column` at a coordinate, `transect` along a line, `slopes` over the board as steps, `incline`
over it as **angles**, `walk` and `reach` for what a journey costs, `stroke` for a band, and `themes/census` for what the
board is made of.

The schema names each route's own query words, and every summary says what it draws and where it is known to
mislead, so what follows is only what a summary cannot hold.

### `column` is the only honest answer

Every other read is a projection. Probe the coordinate you already expect something at — the `pgm-board`
skill's lookup table is the rest of this subject.


### `walk` is the read that says what ground costs

`reach` answers whether a board joins up; `walk` answers what crossing it charges between two stated
cells — whether it can be reached, how far in blocks, how many blocks a player must **place**, and what it
falls. **A step it calls `barrier` is a step, not a verdict**: a four-course bedrock wall is bridged rather
than walked, and the read has no word for that (`pgm-studio`'s `WS69`). The `pgm-board` skill's table says
which read answers which question.


### Only two reads keep Y, and one of them is the section

The plan of `render/debug`, `heightmap`, `coverage` and the walk all project to one height per column, so a hall under a
deck exists in none of them. The isometric preview stacks layers, and `section` cuts a plane:

    GET /map/{slug}/section?axis=x&at=<z>&from=<x0>&to=<x1>&ymin=&ymax=

`render/debug?cut=z:N` draws the same cut as a picture.

**`axis` names the direction the cut runs, so `at` is the other coordinate** — `axis=x` takes a z,
`axis=z` takes an x, and an `at` outside the world is refused with the range it could have taken.

### A section samples one plane

**It samples one plane unless `depth` says otherwise**, so a cut through a house that misses its walls reads
floor, air, roof — a correct reading of that plane rather than a broken building. `depth` projects that many
blocks behind the cut, each column taking the nearest block there.

An `at` outside the world is refused, and the refusal names the range a cut can be taken at.

### `layer` names a sketch layer, and a kind of thing is asked for by its family

`render/debug?layer=under` draws the undercroft and nothing over it. A name the board has no layer for is **422 `no such subject`**, and
the refusal lists the ones it carries.

Whether the props landed where they were put is `render/debug?tone=family&only=tree;house`, which works on a stacked board
too.

### A storey read only reaches its own top where the spans are read half-open

`ColumnSegment` is `[YFloor, YTop)`. A board whose lower layer meets the one over it with no gap —
rock at `under[1..18]` under `ground[18..28]`, which is what stating the rock under a landmass looks
like — is the case a closed reading gets wrong: nothing is found above, the storey is handed the rest
of the world, and `?layer=under` draws the surface under the undercroft's name. A layer with air over
it reads correctly either way, so the half-open reading is what makes a storey read answer for the
board's lower layers at all.

The provenance record travels with it: a claim is recorded per column and carries no course, so under
a storey read it describes the column's top rather than the course being drawn. It is narrowed with
the world now — terrain at or below the layer's own top, the recorded claim only where the storey
shows the column's own top — and the picture's legend says which reading it used.

### The provenance sidecar records an intent to claim, not the blocks

A structure read says which reading it used — `STRUCTURE READING: RECORDED PROVENANCE` where the sidecar is
there, and the material estimate where it is not. Its owners list is a literal census of the dressing, and a prop
that landed nothing has no row at all:

```python
import json; from collections import Counter
p = json.load(open('specs/<slug>/provenance.json'))
print(Counter(o['kind'] for o in p['owners']))
```

The export writes it into the world's own `region/`; the driver moves it beside the documents, because
`maps/<mode>/<name>/` is what a game server is handed. A CLI read-back pointed at that region directory finds no
record and falls back to the material estimate, stating which reading it used on its scale line.

A claim is the walk that stamped it, so a structure is recorded at exactly the cells it fills. A wall read
from a render is the width it plays, which is what decides whether it can be built over.

---

## What an answer says

A 200 is not a promise that everything posted survived, and two documents are stored as snapshots no finding reaches inside.

### A field the intent does not carry is a 200 with a `field not read` beside it

`PUT /map/{slug}/intent` stores what it reads and reports what it did not as `field not read`, naming the JSON path — so
a key the record has no field for costs nothing, changes nothing, and answers 200. A board posted that way
**stores, pre-flights OPEN and exports a world missing whatever the key was for**, and that line is the
only report of it. Read those lines on every intent write; they are the difference between a field that landed
and a field that was spelled at a version of the studio that no longer exists.

### A material's `kind` is written first, though it no longer has to be

The reader takes `kind` wherever it sits, so a style round-tripped through a formatter, a re-serializer or
`json.dumps(…, sort_keys=True)` still previews.

Write materials `kind` first anyway. It is what every committed theme and style here states, and a build
older than this one reads the discriminator positionally — where it does, moving the key and nothing else
turns a document that answers 200 into a **400 naming a kind that is right there**.

### Two words differ between a save request and a snapshot

`porch.edge: "front"` is a save-request word. On a **snapshot** — `preview-snapshot`, `roomStyles`, a dressing
`style` — the field is a nullable enum and the word for "the door wall" is **`null`**; `"front"` refuses with
`unreadable request`. Same document, two layers, two vocabularies.

---
