---
name: made-things
description: Build landmarks, bridges, towers and statues out of layers or block recipes. Load for any structure other than a house.
---

# Made things

**A landmark is shapes on layers, not stamped block soup.** A thing that reads as one thing names one `thing`.

## Decide

- A landmark gives a place its identity; a bridge gives it a purpose.
- A contested middle wants a structure: a double deck (legs, a floor with 3 clear below, a roof with 4) is a height
  to hold and a room to hide in.
- Draw a tunnel or wall as the solid around the space, never by cutting with a `subtract`.

## State it

- State each thing in `things` with a `kind` (`structure`, `prop`, `object`) and name it on each of its layers.
  Its layers skip the overlap and reachability walks.
- `seat: "ground"` on a layer drops it onto the ground and cuts the ground under it; one `thing` keeps layers together.
- A thing is mirrored unless its group says `mirrors: false`. A centred landmark states false. The image of block
  `z` under `mirror_z` is `-z-1`.
- A leg through a floor is two spans, so it is two layers. Odd footprints stay symmetric about the centre.
- A shape thinner than 3 cells takes a `material`, not a theme.
- `tools/sculpt/props.py` emits dome, spire, ring wall, tapered tower, arch, colonnade, ziggurat, bowl, drum tower
  and gatehouse as shapes. `tools/sculpt/solid.py` with `layers.py` compiles a voxel model into layers.
- The layer count is the number of differently painted runs in the busiest column; height has no part in it.
- A copied or hand-written block list is a style of kind `recipe` with a `label` (`object`, `tree`, `boulder` or
  `house`) and `parts`, each a `name` and `blocks` rows. A prop of kind `recipe` places it: `style`, `x`, `z`, `turn`
  and a `height` of `{"over": n}` or `{"at": y}`.
- **The blocks of a recipe touch by faces**, so a curve needs its corner blocks. `GET …/findings` lists each one that
  is missing.
- `claimsGround: false` lets a road or a way pass to a recipe without being declined; the way there is paint.
- A cloud: a `cloud` prop (`form`, `size`, `height`).

## Routes

`…/sketch/layers`, `POST /map/{slug}/sketch/props`, `POST …/sketch/columns`, `GET …/column`, `GET …/section`,
`GET …/render/isometric`.

## Checks

`thing not stated`, `thing id twice`, `unknown thing kind`, `thing inside a building`, `recipe not stated`,
`symmetry held`, `shape mirrored`, `goal mirrored`, `cloud over ceiling`, `tree off object`.
