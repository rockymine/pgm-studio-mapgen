# opus56-tenterdown

Capture the wool, sixteen a side, half turned about 0, 0. Two dyers' villages, Madder and Woad, on a chalk down with a
strait of void between them. The report is `reports/opus56-tenterdown.md`.

## How it plays

- **The strait.** 36 blocks of void between two broad fronts, with a bay in the middle of each. A chalk stack stands half way and carries
  a drying loft of two floors with a ladder on each side.
- **The chalk pit.** A hole of 32 by 22 lies between the front and the spawn. Every way in goes round it.
- **West.** Rows of tenter frames give cover up to the fulling mill, the leat and a bridge the defence crosses. The fulling wool stands in the
  outer corner behind a bedrock wall three blocks high.
- **East.** The open bleach field under a great oak leads past the dye yard to the fleece wool, behind a second wall and a sheepfold.
- **Home.** The spawn hall faces the pit with an iron cube on each side of its door. A hill with a chalk ram stands behind it.

| Measure | Value |
|---|---|
| Attack walk to a wool | 205 to 215 blocks |
| Defence walk to a wool | 85 to 93 blocks |
| Ground off every way | 14.8 %, at most 12 is asked |
| Steps beyond a walk | 4.8 % |
| Props | 84 placed, none declined |

## Techniques

- One polygon with height knots is the whole half; hills and house sites are modifiers over it.
- The ram and the yards are `paint` rules near a modifier of rise 0, so they follow the ground.
- Cloth is stained clay and carpet, so no scenery yields a wool.
- Bridge, wheel and loft are layers of a thing; frames, vats, bales, webs and the fold are stated recipes.

## What went wrong

- Patches with `height_mode: "drape"` over the height knots sank the ground round them to y 2. They are gone.
- The wool rooms stand flush with the void, which leaves a row of floor stones in view.
- The hill is out of play, and the observer's stand is bare.
