# Control points and flags

## Definition

**A control point is a pad teams hold, and a flag is a banner teams carry.**

## Fields

State every point in `controlPoints`, each with its own `name`: `x`, `z`, `size` (3 to 15, unstated 7), `shape` (`square` or `disc`), `points` a second (unstated 1), `captureTime` (a duration such as `"8s"`, unstated 5) and `captureMode` (`hold` or `touch`). State `scoreLimit` with them.

A flag in `flags` states `posts` (each `x`, `z`, `height` and `turn`, 0 south, the first where it starts), `team` (empty for nobody's), `name`, `color`, `pointsRate`, `carrier` (`lowered`, `absorption`, `boost` or `none`), `carrierHearts` and `recoverTime`. Its `patterns` (each a `pattern` code and dye `color`, the first lowest) lie over its dye, and a mirrored side swaps left and right. A team's flag also takes `net` (the boxes it scores in) and `capture` (`anytime` or `home`).

A control point states `markerHeight` like a monument.

## Usage

**Name every point by a compass word or a team**, or `point named` complains: `north`, `south`, `east`, `west`, `centre`, `center`, `middle`, `mid`, or a team's id or name. A point with no name is called `Hill` by PGM and fails it.

**Use an even `size` under a half turn.** An odd pad is not its own half turn, and two stated odd pads miss each other by a block.

## Surroundings

A control point keeps pieces 10 blocks from its `x`, `z` (`piece off goal marker`).

## Check and adjust

No check judges a control point or a flag, so report every team's walk to each.
