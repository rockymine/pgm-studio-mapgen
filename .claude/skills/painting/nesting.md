# One pattern over another

## Definition

**One pattern over another is a second paint rule with a mask**, not a pattern inside a pattern.

## Usage

**Name a material that is used twice**, and keep a material to few stops.

**State a `noise` with the main set in the middle and the patches at the ends.** Each stop takes an equal band, so neighbouring stops are neighbours on the ground. `[dirt, clay, orange, orange]` rings dirt with clay, `[clay, orange, orange, dirt]` keeps them apart. Even shares are a `cell`, since a noise's middle stop takes about half.

**Lay patches of one set inside another**, each patch a set of its own, so no bare block lands against another. Which sits inside which matters: dirt in the middle, hardened clay round it and orange outside works, clay inside a ring of dirt does not.

**Grain ground noise at `scale` 2**, patches about five blocks across. Three is too random and seventeen reads as large splotches. A large patch is a shape, such as a shallow pit one block down with its own theme.

**Keep `voronoi` out of the ground**, since it draws a net. It belongs in `fill`, in stone, its bands being depths inward from a cell edge.

Example: patches of coarse dirt over grass as a second rule.

```json paint
{"id": "worn", "material": {"kind": "solid", "id": 3, "data": 1},
 "masks": [{"kind": "depth", "to": 1}, {"kind": "noise", "seed": 2, "scale": 2, "to": 0.3}]}
```

## Check and adjust

`POST /terrain/material-preview` draws a pattern.
