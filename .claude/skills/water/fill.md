# Bed and fill

## Definition

**Carve the bed first and state the fill second.** A fluid does not move ground.

## Fields

- A `fluid` piece states `fluid`, `shape` (`channel`, `pool` or `basin`), `outline`, `depth`, `level`, and for a `pool` `shallows`, the blocks from the shore to full depth.
- A `channel` takes a `polyline` outline with `radius` and `ends` `square`, `round` or `tapered`. A `pool` and a `basin` take a `rectangle`, a `polygon` or an `ellipse`.
- The modifier `river` carves and fills: `water` is how deep it stands, and over `bank` blocks the sides climb to the ground. `coast` floods a sea at a `level`.
- Water fills up to and including y = `level`.
- A level above the surrounding ground floods out to where the ground holds it. A level under the bed fills nothing.

## Usage

**Flood a hollow with a `basin`.** Draw it loosely round a canyon or crater and state its `level`; a lower hollow inside the outline fills too. A lake is a `crater` with a `basin` over it.

Example: a round pond.

```json piece
{"kind": "fluid", "id": "pond", "shape": "basin", "level": 7, "fluid": "water",
 "outline": {"type": "ellipse", "center_x": 6, "center_z": 5, "radius": 7}}
```

**Give a shore a `rough`** for a natural bank, such as `{"cell": 5, "share": 0.25, "seed": 3}`: `cell` is the width of a bump and `share` how far the shore moves from the middle. A brook is narrow and shallow: `radius` 2 to 3, `depth` 2, `cell` 8 and `share` 0.4.

**Keep the share small on a lake.** A `share` of 0.05 to 0.15 is a starting value: a lake of 15 blocks to the middle takes 0.15 and a `cell` of 8, and at `share` 0.3 an arm 4 wide can break.

**Level the bed of a channel that runs down a fall**, or keep the fall out of its band. Such a channel is built as a trench.

**Name a `layer`** where the channel runs under a deck or a bridge, or the piece cuts through it.

**End a bridge deck at the last column of the gap.** Blocks lying in the ground are left out, and the studio reports the bridge cut off from its feet.

## Check and adjust

`POST /map/{slug}/sketch/pieces` stores a fluid piece.
