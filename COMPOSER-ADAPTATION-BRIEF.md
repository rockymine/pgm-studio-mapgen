# Composer adaptation brief

A composed board is a **suggestion**, not a finished map. This brief is what the repository's author stated about
that gap, what was measured off the composer to confirm it, and what an authoring agent is
therefore expected to do with a board it pulls off `GET /api/compose`.

It is what `AUTHORING-BRIEF.md` §4 sends a capture board's author here for. The fifteen boards that looked
like each other are why the composer's output is refused as a finished thing, not why the composer is
avoided.

---

## 1. What the composer is for, and where it stops

**What it buys.** The composer knows how a CTW board is put together: a hub with a spawn hung off it, one
or two wool approaches hanging off the hub's real free surface, a frontline fronting it, a mid band between
the two fanned images with a row of stepping stones in it, and a land budget that keeps a wool board about
a third land. That arrangement is
the thing that is hard to invent and easy to get wrong, and a board drawn from scratch that ignores it
comes out illogical in ways no gate catches. **Take the arrangement.**

**Where it stops.** A composed board is handed over as a sketch: one shape per box and the intent it is played by.

| The composer does not | So the board arrives |
|---|---|
| tier or elevate the ground | the mid carries a row of stones, and `MidForm` decides where they stand — `SingleRank` astride the axis so each stone merges with its own image, `DoubleRank` clear of it so each team meets its own first, `None` for an open crossing. `MidGrain` cuts the row `Broad` or `Fine`, and a `SplitBand` makes the bay between two crossings the island. Every shape stands at one height, so a tiered island is authored downstream |
| draw anything but rectangles | every piece it lays is an axis-aligned rectangle; there is no curve, no spur, no taper anywhere in the board |
| model an intra-team build zone | the mid band is the build area. No encased pad between a team's own islands, no defender-egress bridge |
| carry layers | one storey. No bottom lane, no top lane, no tunnel, no undercroft |
| make four-team boards | `GET /api/compose` answers **400** for `rot_90` and for `teams=4` |
| balance its own wools | see below — this is the one that bites |

**It does place defence walls**, one across each wool approach where a seam qualifies and two on a donut, so
check where they stand before adding another.

The composer's work is the board's *arrangement*. Everything that makes a place — the shape of the ground, the
second storey, the edge that is not a straight line, the island — is downstream of it and is yours.

## 2. The lopsided wool, measured

This is the author's observation and it is real. On a two-wool board the two wools are routinely **not**
equidistant from the spawn that has to attack them. Straight-line cell distance from the attacking (enemy)
spawn to each wool room, off boards an earlier composer version answered:

| Request | seed | wool-a → enemy spawn | wool-b → enemy spawn | worst ratio |
|---|---|---|---|---|
| p20 `rot_180` | 0 | 138 blocks | 94 blocks | **1.47×** |
| p20 `rot_180` | 1 | 132 | 98 | **1.35×** |
| p20 `rot_180` | 2 | 142 | 93 | **1.53×** |
| p30 `rot_180` | 0 | 138 | 99 | **1.39×** |
| p30 `rot_180` | 3 | 129 | 100 | **1.29×** |
| p20 `rot_180` | 3 | 127 | 118 | 1.08× (this one is fine) |

The shape of the fault is always the same: **wool-a is seated deep behind the hub at the far end of the
board, wool-b is a short spur off the hub's flank near the front line.** One wool is a raid and the other is
a walk-in. The `goal spawn ratio` band does not catch it — it is measured per goal against that goal's own spawn, and each
of them passes on its own.

**Fixing it is adaptation work, not a nudge.** Moving the near wool further out, moving the deep wool in,
re-hanging one of them off a different face of the hub, giving the near one a wall and the far one a
shortcut — all legitimate. What is not legitimate is shipping the 1.5× and not mentioning it.
`GET /api/map/{slug}/walk?from=x,z&to=x,z&team=` walks one journey over the built ground — run it from the
attacking spawn to each wool, before and after.

## 3. Four teams are drawn, not composed

**The library holds two-team boards, so `GET /api/compose` refuses four teams.** A four-team board is drawn: its
symmetry is `rot_90`, set on the map with `PUT /api/map/{slug}/intent/symmetry`. A unit fanned four ways has to
fit a quadrant, or it collides with its own images, so shape the unit before turning the symmetry.

**Destroy objectives are two-team only.** A `rot_90` board is CTW and cannot carry a destroyable or a core.

## 4. What to do with the board you pulled

The composer gives a direction. These are the instruments that turn a direction into a place. Reach for
them by name; every one of them is documented and none of them is new.

**Deform the footprint.** A composed rectangle is reshaped one point at a time.
`PATCH …/sketch/shapes/{id}/vertices/{index}` moves one vertex and leaves every other exactly where it was,
`POST …/vertices {"after": n}` adds one, and `DELETE` takes one out; a spec states them as `editShapes`, an
ordered list per shape replayed before any bend.

**`bendShapes` is the roughener.** It moves every cut point at once, so `side: out|in|both` decides whether
the outline bloats, holds its footprint or wanders.

Widen an approach, taper a spur, eat a bite out of a hub flank, make one edge read as a coast.

**Do not add a second shape on top to enlarge the first, and do not `subtract` into it to shrink it.** That
is the move that produces a board nobody can read.

**Cut with `subtract`.** A `subtract` removes ground entirely and is the instrument for a channel or a chasm.
No modifier cuts a hole.

**Add the mid the composer did not.** A board takes more than one build area (`POST …/intent/pieces`,
`{"kind": "buildArea", …}`). A centre island is a shape seated in the mid band with build area either side of
it; stepping stones are the same idea at a smaller grain. A water lane (`{"kind": "waterLane", …}`) is closed at the first tick and opens 45 minutes in, which is a second crossing that
arrives late — it can never be the connection the lint reads a board as joined by.

**Add the intra-team build zone.** This is the **team transient-link**, the **defender-egress bridge**: a build region every interfacing component of which touches only *one*
team's islands — the encased pad between a team's own islands, the bridge off the back of the spawn. It is
measured by `team stepping stones`, which complains of more than 2. The composer models none; a board
that chops a piece off its own team's ground and bridges it back has one. It is a lane a defender owns and
an attacker cannot flank, and it changes how a team rotates between its two wools.

**Add or move a wall.** `POST …/intent/pieces` with `{"kind": "wall", "points": [[x, z], …]}` lays bedrock two
thick and three courses over the highest ground it crosses, and `PUT …/intent/pieces/{id}/line` moves one.
`wall apart from wool room` complains of one on the room — the device belongs an approach out, around 15
blocks from it.

**Add the second dimension.** `addLayers` is `[{id, name, base_y, shapes, groups, below?}]`: the storeys a
composed board lacks. A tunnel, an underpass, a bottom lane, a deck over a lower street, a bridge a raider
walks out along are all of them this.

**The stack is written bottom-up and the painter walks it in document order.** A storey listed after one
that stands over it finds no stone left to paint. An undercroft goes *before* the composed ground, and
`below` is what puts it there.

**A placement names its storey with `layer`.** Naming none takes the top surface, which on a roofed goal is
the roof.

**And on a stacked board, every layer's bands run over its own span.** Each layer, a thing's included, is
painted from its own floor to its own top, so `column` a cell where two plain layers overlap before believing
any render.

Draw a tunnel, a wall or an undercroft as the **complement of the space** — the solid around the hole —
rather than cutting it with a `subtract`: `drawn over a subtract` reads a subtract as the board's negative space and refuses
any add that fills it, on any layer.

**Sculpt, where a landmark is wanted.** `tools/sculpt/props.py` emits `dome`, `spire`, `ring_wall`,
`ellipse_wall`, `tapered_tower`, `arch`, `colonnade`, `ziggurat`, `bowl`, `crenellated_wall`, `drum_tower`
and a composite `gatehouse` as ordinary sketch shapes — circles and polygons with a floor and a height, not
stamped block soup. Give the layer a `thing`, stated in `things`, which keeps the `layers overlap` pair walk
and the `island not reached` reachability walk off it.

**Flow with a polyline.** The rasterizer splines a polyline's points before offsetting the band, so four
points draw as a curve — a wall, a lane, a watercourse. Never a chain of rectangles.

## 4a. What the adaptation must not break

These are the repository author's rulings, and they bind. `pgm-studio/docs/gameplay/approaches.md` is where
they live in full; this is what they mean when a composed board is being reshaped.

**Sixteen blocks is the floor for a bay touching a goal or a spawn.** Negative space between two pieces is
crossed by jumping long before it is crossed by building. A short gap between a frontline and a wool room, or
between a spawn and a wool room, lets a player tower at the near edge and jump straight in, and the approach
the board was built around stops mattering.

A plain hole in a team's own ground may be twelve.

**The number is in blocks, never in cells.** The composer's own floor is two cells, which is eight blocks at
the default scale and ten at cell 5, so a cell count is not the thing to copy.

Three of this run's boards went under it while reshaping: `opus5-quadrangle` left five cells-worth between its
spawn and the wool-b enclosure (six blocks in the built world), `opus5-medlock-drift` five between `clamp-head`
and its wool room, `opus5-sallyport` five between `hub-back` and `wool-a-s`. Measure every gap a move opens —
the composer never emits one under ten, so a short bay on an adapted board is always the adaptation's.

**A wool room is defended from its corner.** The room wants **two faces on void**: it sits in a corner, a
defender holds two lines, an attacker picks between two. Three faces open is the ordinary composed shape and
is fine.

**A room with ground on every side is the failure.** There is nothing to hold and nowhere for the fight to
be, and the room becomes a spot in a field rather than a place.

It happens by adding area around the room while reshaping the ground near it, so when a ring is bent or a
vertex moved near a wool room, check what the room still fronts onto.

A room at the end of a spur is the milder failure: defensible, and one queue.

**The defence wall is meant to be in the way.** A wall is bedrock across the approach, and
blocking the way into a wool is its entire purpose: it gives the defence a prepared line before it has built
anything and costs a tunneller the shortcut. Reading a walled approach as a wool that cannot be reached is
reading the wall as damage.

**One wall on one way in**, narrow enough to be a line rather than a barricade.

**No ground pulled out past its ends**, and this is the part reshaping breaks. A wall spans the line it states,
so terrain widened beyond that line leaves an open shoulder beside it, and a wall players stroll around is
only in the defence's way. Move the wall with the approach; `wall not rounded` complains where ground runs past
either end.

## 5. Terraform: the instrument, and the danger

**Terraform is not the board.** The author's words: relief should be used, and *solid structural areas are
likewise important*; overdoing it is a danger. What that means concretely:

**Pick the areas.** Some areas of the board carry terrain that reads as natural: a rise, a bank, a dale, a
hillside. Those are the masks of the layout's `modifiers[]` — Hills, Hollows and Roughness — run in list order
over the built ground.

**Other shapes are explicitly kept out of the stack**, and that is stated rather than left to happen. A shape
carrying `relief_scope: "hold"` keeps its own column, and the modifiers reshape the ground around it up to its
edge, so the made ground and the grown ground meet at a **face** rather than being graded into each other. That
face is the join, and it is where a stair, a flight or a wall goes. A shape stating a `height_mode` is held
without a scope, and a shape stating neither follows the modifiers.

A frontline that has to be fought over, a wool room's apron, a causeway, a keep's yard: those are ground
that should be flat and stated to be flat, and a Level holds a height out to `inner` and eases back to the
ground by `outer`.

**Finish the ground by its angle, not by its height.** A theme hung on shapes or on height bands paints
a board flat from above however much slope is under it. Give the ground theme's surface a `banded` material
on the **`slope`** axis — a thickness on that axis is a span of degrees, so one stack finishes the flat, the
shoulder and the face of the same hill. Read `GET …/incline?format=text` before choosing where the bands
cut: it answers how much ground stands in each ten degrees, which is the only thing that says whether a cut
lands where you think it does.

## 6. Placing buildings

**House placement is restricted, so buildings block paths less.** `way past wide` complains, the passage is measured eight blocks past every side, a lane is not a way round, and a village is
one block of buildings. And `POST /api/map/{slug}/sketch/seats?kind=&width=&depth=` now answers the question
**forwards** — where a prop of that kind and footprint *may* stand, over the whole board, including the way
past a building and the groups the pass forms — instead of you guessing and reading the decline. Use it
before placing buildings, not after.

## 7. The bar

A board is finished when all of these are true, and each one is a read rather than an opinion:

- `GET …/preflight` ends **`export gate OPEN`**, per team.
- `GET …/walk` from the attacking spawn to each wool puts §2's ratio near 1, or deliberately not.
- `03-slopes.txt`, `06-claims.txt` and `04-routes.txt` have been read **before** any picture was opened.
- `GET …/coverage` is not carrying a quarter of the board as dead ground. Nothing refuses on this, which is
  exactly why it goes unrun. One board went 62.0% dead → 17.9% by moving its objective twelve blocks off the
  centre line and taking ten blocks off the width.
- `05-themes.txt` has no theme registered that painted nothing, and none at a fraction of a percent.
- The instrument count over your own finish (`pgm-board-warmup` §4) is not four zeros.

And the one that is not a read: **the board is about something, and the sentence was written before the
first shape.**

## 8. Free

No topic is assigned. What the board is, what it is made of, where things stand, and what it is called are
the author's — yours. The only thing being directed is that the composed arrangement is a starting point
and the board that ships is not it.
