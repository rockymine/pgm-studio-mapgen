# Fairwind and Fairwind Mini (`outlook-fairwind`, `outlook-fairwind-mini`)

A new design on the composition of Slipway. Worlds in `maps/dtcm/fairwind` and `maps/dtcm/fairwind_mini`.

## What it is

Two teams, two monuments each, in a painted harbour town under a half turn.

A brig lies in the middle of the harbour. West of her a hull stands in frame on a building slip, and the crane beside it lowers the first monument into
the hull. East lies the port with a car park, and the second monument floats over a compass in its paving.

The town climbs behind the slip, a second settlement stands over the port, and one street joins the two. Each side has a balloon tied down on its
headland, a windmill, a barn and two fields of tulips. Observers stand in the basket of a third balloon beside the board.

## The two sizes

| | Fairwind | Fairwind Mini |
|---|---|---|
| Players a team | 28 | 12 |
| Harbour water, quay, spawn | y 12, 14, 26 | y 6, 7, 13 |
| Own walks, west and east | 106 and 93 | 54 and 47 |
| Enemy walks, west and east | 178 and 187 | 79 and 94 |
| Build ceiling | y 46 | y 30 |
| Brig | 14 wide, with a hold | 8 wide, deck only |
| House | 9 wide, up to two storeys of 4 | 5 wide, up to two storeys of 3 |

Townside Mini was the model. It halves lengths and heights alike, draws its buildings again at the smaller size, and takes 12 players a team where Townside
takes 30.

## How it plays

- The brig is the short way across. On the full map two cargo ports lead straight through her hold, and two stairs lead from it to the deck. On the mini
  the way leads over the deck.
- The headlands are the long ways round, on foot and dry.
- The slip runs down into the water, so a swimmer comes up under the hull. A stair and staging lead in from the town's side.
- The car park is open ground, with cars and a store as its only cover.

## Techniques

- One plan, `fairwind.py`, states every place in blocks of the full map and lays it out at a scale. Each folder's `build-spec.py` names the scale.
- `made.py` draws each thing from its sizes, so no shape is cut in half.
- The ground is one mesh from a height function, and each house levels its own plot in it.
- The slip and its crane are layers of one thing, since no prop may stand at a goal.

## What went wrong

- The plants grew nowhere at first. The mask named `grass`, which is the plant, and the ground is `grass block`.
- The first observer stood on top of the balloon. Stated `signHolders` put it into the basket.
- On the mini the ten blocks round a goal weigh double. Its houses also stand closer than half of the full map's gaps
  allow, since a roof keeps its overhang. Nine houses, a store, two roads and a field moved by a few blocks. One house, one shed and some goods are left out.
- `goal near own spawn` and `own goals apart` complain on the full map. The author's places for spawns and monuments are kept, and Slipway had nearly the
  same walks.
- 13.7 percent of the full map's ground lies on no way, over the 12 a complaint asks for. It is the headlands with their balloons and meadows.
