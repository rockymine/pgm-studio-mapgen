# Distances and collisions

## Definition

**`GET /map/{slug}/measure` answers one line for each copy of a piece.** `piece` names what is measured, `measure` is written as `/criteria?format=text` prints it, and `against` is a kind, a use, a region or an id.

## Usage

| Question | Words |
|---|---|
| How far is this house from a path? | `piece=house:kiosk&measure=distance, flat line, least&against=path` |
| What took blocks from this house? | `piece=house:kiosk&measure=extent, count, count, lost&against=shape,modifier,fix,carve,room,ground` |
| Which pieces stand close to another? | `piece=object,house,tree,boulder,chest&measure=distance, flat line, least&against=object,house,tree,boulder,chest&within=2` |

**Ask whether two pieces really touch** with `GET /map/{slug}/record?piece=<one>&did=stands&masks=[{"kind":"blocks","of":"<other>","side":"around"}]&format=text`. It names the touching blocks, and an answer without a step means they do not touch. `of` takes one id, of a shape, a fluid, a house or an object, and refuses a path, a spawn and the observer.

**Find collisions with `GET /map/{slug}/criteria?format=text&piece=object,house,boulder`.** `object stands whole` and `piece stands whole` name what holds lost blocks.

**The distance differs by direction, and the smaller number is right.** A piece counts another only up to its own top, so a boulder under a high crown answers 3 and the tree answers 0 for the same pair. Read a pair from both sides, or ask the taller piece.

Distance is measured from above to the nearest neighbour only; 0 shares a column and 1 stands beside it, and the heights may differ. A distance looks 16 blocks unless `within` states up to 64. Only `distance, fewest blocks walk` and `extent, across, ratio, neck` take `own` or `enemy`.

## Surroundings

**Ask for one free block between pieces with a line of the map.** The statement of `piece off object` holds a mask with `within` 0, and a line with `within` 1 in `dressing.placement` declines a piece that touches an object.

```text
{"id": "piece off object", "for": ["boulder", "object", "chest", "house"],
 "masks": [{"kind": "blocks", "of": "object", "side": "across", "within": 1, "not": true}]}
```

## Check and adjust

**Ask again after every move of a piece.** Contact alone is no fault: a chest stands at its wall, a cable at its pylon.
