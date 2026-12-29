---
name: houses
description: Build houses and halls: styles, wings, storeys, roofs, material rulings. Load before placing or styling a building.
---

# Houses

**A house is a form and a paint.** The form states the parts and their sizes and builds them in oak. The paint is a list of
paint rules that gives the parts their blocks. Start from a shipped form and a shipped paint, and look at the house in
section before building a world.

## Decide

- **Each house has a reason and a kind.** Fewer, each placed for a reason.
- **A row differs in height and footprint only**: one form, one of them a storey taller. Variety is shape (hall
  against wing), not five styles.
- **A house is never in the ground's tone family**, and never inside a hill.
- **Every house of a map is in one theme.** One house of another theme strikes the eye at once.
- **Houses fit the setting.** A board with its own theme, such as a clock works, builds its own houses in that theme and
  leaves the stock ones out.
- **The spawn and wool room buildings take the theme too.** State a form and a paint of their own in `roomStyles` for
  `spawn` and for `wool`.
- **A spawn or a wool room can have a building of your own.** Draw it as a block recipe labelled `house` and place it with
  `room`. Skill `spawns-and-rooms`, "An object as the room's house".
- **Vary which way houses run.** A ridge follows the longer side, and a square one runs along x. State some footprints
  deeper in z than wide in x, above all out in the landscape.
- **Vary proportions.** Long and narrow, deep, and near square, not one size. The 9 by 7 the report offers as a seat
  is a probe, not a size to build.
- **Use wings in a settlement.** Two rectangles that share a whole side make an L or a T: a hall with a side wing.
- Join houses with paths; a village reads by proximity and alignment.
- **The parts of a house differ in material**: a chimney, a frame, a plinth and a roof are each seen for what they are. A chimney takes
  a rough stone that the wall beside it does not have.
- **A house a player can enter is furnished** for what it is, and the way through it stays free.
- **A chest stands clear of the posts and beams** of its house. Look into the room after the build.

## State it

- A `house` piece: `wings` (one or more; see below), `front` (the side with the door: `north`, `south`, `west`, `east`), `recipe`
  and `paint`. Both are a key or a library name. The form stands in `dressing.recipes` as `{"kind": "house", "shell": …}`, the
  paint in `dressing.paints` as a bare list of rules.
- `roomStyles` takes `{"wool": {"style": …, "paint": […]}}`.
- **A house without a paint is plain oak.** `storeys` lists the rooms from the ground up, one at least.
- **A paint names parts and heights, not storeys.** `parts: ["wall"]` is every wall, and a `height` mask keeps it to some
  courses, counted from the floor of the house. The courses of a stilt storey are its stilts.
- **The same form in several paints makes a street.** Several houses name one `recipe` and a `paint` each.
- **A house needs no level ground made for it.** Its floor is the lowest ground under its walls, and it digs out what stands
  higher. Over 3 blocks of digging is a complaint (`site dug`), so run a house along the slope, not up it.
- **The door goes on the downhill side.** A door facing uphill opens into the bank, and `house entered` complains.
- Wing corners are inclusive; a roughly square hall ties its ridge `AlongX`. A wing is capped at 192 blocks.
- A shell's wall is `clear + 1` courses. A straddle over a pit wall may carve it away: check the footprint.

- **A rule of the map can name the house too** and lies over its paint. A yard round it is such a rule (skill `painting`,
  *Paint a house*).

## A second wing

```json
{"kind": "house", "id": "hall", "x": 0, "z": 0, "front": "south", "recipe": "cottage", "paint": "clay",
 "wings": [{"corners": [[0, 0], [11, 6]]},
           {"corners": [[7, 7], [11, 12]]}]}
```

A hall 12 by 7 with a side wing 5 by 6, an L. The second wing starts on the row after the first one ends, and its
whole side lies against it.

`POST /preview` with the piece in `dressing.pieces`, and what it names in
`dressing.recipes` and `dressing.paints`, draws it from every side. With `?format=text` it lists the complaints: `wings share no block` for an overlap, `wings share a whole side` for a side that hangs past.
A gap between the wings raises no complaint, so check that they touch.

## Material rulings

- No footing, no shed roof. A porch roof may be one block.
- A log is a post or a beam, never a wall. Posts upright, beams lying, sawn ends out, no bark-on-all-sides logs.
- Beam ends need a laid log course and log posts. No laid log at the foot of a wall.
- The gable is never the overhang's block (spruce planks under a dark oak overhang works).
- No checker in the posts' own log.
- No birch log in a building (nothing checks this). No grass, podzol, mycelium or farmland walls. No snow or ice.
- A storey over stilts names its floor. A library form is named for what it is (`GET /house-styles/name-words`).

## Routes

`GET /house-styles` (and `/doors`), `GET /house-paints`,
`POST /house-styles/preview` (a form, a paint or both, as columns),
`POST /preview` (a house from every side),
`POST /map/{slug}/sketch/placement?for=<style or id>` (where it may stand; a house style takes `width` and `depth`).

## Checks

`house with a footing`, `unknown roof form`, `beams without timber`, `beams without posts`, `log at the foot`,
`gable as verge`, `checker in post wood`, `wall of a surfacing block`, `house of snow or ice`,
`storey without a floor`, `house name in the library`, `house entered`, `house floor hidden`, `house stands out`,
`house on gentle ground`, `piece off goal`, `piece off goal marker`, `site not level`, `way past wide`.

**A house that belongs beside a goal lifts the rule for it.** A later line in `dressing.placement` with that rule's id,
`for` the house and no masks exempts it, and the criteria read lists what was let through, with the distance. The same
holds for `piece keeps clear`, `piece off door approach` and `piece off kept clear`.
