# Opus 5.6, two whole maps

Studio: one of the session's own. Nothing was written to the deployed studio.

## What I set out to build

**Two places a player can name after one look, which share neither mode nor theme.** Crumbs is stylised and playful: a picnic at the size of ants, king of the hill. Above the Weather is close to nature: an observatory on volcanic cinder over the clouds, destroy the monument. Each place was planned as one sentence before anything was drawn, and every piece belongs to it.

## What it cost

| Map | Model | First store to last export | Stores | Output tokens |
|---|---|---|---|---|
| Crumbs | Opus 5.6 | 9 minutes | 13 | not known |
| Above the Weather | Opus 5.6 | 11 minutes | 9 | not known |

The minutes are those of the studio's change list, 31 December. The planning and the drawing of the pieces of Crumbs came before its first store and are not in them. There has been no round of feedback yet.

## What the skills left out

| Wanted | Tried | What settled it |
|---|---|---|
| rock hanging under a flat map | `underside` on a layer with `base_y` 0 | it shows only if the layer's `base_y` is raised and its shapes are thin; `layers.md` does not say so |
| a piece painted in the team's colour | `paint` on the piece | refused outside pieces with `for`; a map rule with `of` the piece and `parts` does it |
| a control point of even size on the middle | anchor 0 | it covers anchor -3 to +4, so the anchor is -1; `points.md` speaks of the block before the edge without the number |
| a trail that ends in the open | a rule with the label `path` | it has to end at a place, so the rule stands without the label |
| a rule lifted for one goal | `"for": ["receiver"]` on `goal on a path` | refused: the statement of this rule under `GET /rules` names `goal` alone, so it is lifted for every goal or for none |

## What the studio got wrong

- **`goal over the void` complains about both spawns of Above the Weather.** The ground there is a floating layer. `GET /column?at=1,77` shows the marker block 36 at y 0, and the walk and the export treat the column as ground.
- **The break times of the report take obsidian for a monument that states no `materials`.** The recipe held lapis only and `map.xml` said `LAPIS_BLOCK`, while the report said "obsidian: 7.5 s, diamond pickaxe". With `materials` stated the report is right.
- **A walk with `aim=travel` prefers three placed blocks to a short way round**, also on a map where nobody can build. Asked with `aim=reach`, the same walks place none.

## What I got wrong

- I took the basket of Crumbs for closed, because the walk placed four blocks. It climbed over the ant hill to save steps; the basket was open all the time.
- My helper that joins diagonal blocks jumped onto the block it should reach and looped for ever. It now goes one step at a time.
- The first clouds were placed by distance alone and most were declined. Clouds may now touch each other, and keep off the coast and the peaks.

## What worked the first time

- A height function sampled into one mesh, with level places blended in. No modifier was needed.
- Every slope was checked for the known fault, a mesh over other ground that disappears. Neither map lays one mesh over another.

## Lifted rules

| Map | Rule | For | Why |
|---|---|---|---|
| Crumbs | `piece off goal`, `piece off goal marker` | the pieces on the cloth | the cake is the room of the goal, and the plates are laid with food |
| Crumbs | `piece off object` | cake server, spoon, cake, jam jar | a ramp has to touch what it leads onto |
| Crumbs | `object stands whole` | grass, daisies, clover, ants, spoon | roots and feet stand in the slope |
| Crumbs | `piece keeps clear`, `piece off kept clear`, `piece off door approach`, `piece back from road` | ant hill | it is the spawn's own house |
| Weather | `piece off goal`, `piece off goal marker`, `piece keeps clear` | wagon, receiver platform | the goal stands on them |
| Weather | `piece keeps clear`, `piece off door approach`, `piece back from road` | lodge | it is the spawn's own house |
| Weather | `cloud over ceiling`, `cloud in open air` | clouds | they are the sea below, and may touch each other |
| Weather | `piece held` | the three peaks | far mountains whose feet lie in the clouds |
| Weather | `object stands whole` | receiver platform, knoll dome, silverswords | legs in the slope of the bowl, plants and one wall on a slope |
| both | `observer floor level` | observer | it stands on the butterfly, and in the basket of the balloon |

## Complaints left

| Map | Complaint | Measured | Why it stays |
|---|---|---|---|
| Crumbs | `piece off object` | a leaf of one daisy touches the basket at (65, 31) | it hangs over the lid |
| Weather | `ground off ways` | 21 % of the ground, 1093 blocks at (-32, -79) | the cones behind the goals, which carry the outline of the map |
| Weather | `goal spawn ratio` | 2.91 for the mirror, 3 asked | a longer way would push the dome to the edge |
| Weather | `goal on a path` | 12 blocks from the receiver to paving, 6 asked | the catwalk is its way |
| Weather | `no corner touch` | receiver and its platform | the platform rings the goal and leaves it free |

## Questions of play I decided

- Crumbs hands out no blocks at all. The kit is the studio's for maps without building.
- The points give 2, 1 and 1 a second and the match ends at 1000. A team that holds only the centre needs 8 minutes and 20 seconds. All four numbers are guesses.
- 27 blocks of lapis fall to one player in about 16 seconds. If that is too fast, a harder block is one word in `build-spec.py`.
