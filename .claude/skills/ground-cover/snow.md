# Snow

## Definition

**Snow is paint rules too.** The example `snow` of `GET /examples` lays it from a height up, deeper beside a step, on open ground and on studio roofs, and none under a deck.

## Usage

**State the snow rules after the plants**, and give the map a cold biome with them.

**Keep snow out of a house drawn from blocks** with a mask on each ground rule. It also keeps the ground under an eave bare.

Example: the mask for a house.

```json mask
{"kind": "blocks", "of": "house", "side": "above", "within": 16, "not": true}
```

For a house drawn and placed as an object, `of` takes its id. A house whose roof lies more than 16 blocks over its floor still gets snow inside.

**Snow the roof of a house drawn from blocks with full snow blocks (80)**, because a slab carries no snow layer.

## Check and adjust

The rule `snow shallow` complains about snow over 2 blocks deep.
