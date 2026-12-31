# Dog Ear and Candyfloss

## What the run set out to build

Two maps by the model alone, each with a setting that no map here had: a pair of pop-up books, and a fair on a cake.

## What it cost

| Map | Model | First store to last export | Output tokens |
|---|---|---|---|
| Dog Ear | Opus 5.6 | 18 minutes | not known |
| Candyfloss | Opus 5.6 | 4 minutes, objects drawn before | not known |

There has been no feedback round yet.

## What went wrong and what worked

- `POST /preview` with every recipe side by side showed the outline of each object before a map held it. Nearly all of them were kept as first drawn.
- Two shapes on one layer do not add their heights in a way that keeps the mesh. A board under a mesh has to be a frame round it.
- Items in a chest are stated as `item` and `count`, and items in a kit as `material` and `amount`.
- A rough edge is refused on an ellipse in a paint rule, so a blot is drawn as a polygon.

## Questions of play decided here

| Question | Decision | Range |
|---|---|---|
| Size of a monument on Dog Ear | 20 blocks of obsidian, diamond pickaxe with Efficiency 1 | 9 to 27 blocks |
| Build height | 42 on Dog Ear, 40 on Candyfloss | 36 to 50 |
| Hop to the middle | 9 blocks on Dog Ear, about 11 on Candyfloss | 8 to 16 |
| Defence material | two chests in each spawn, two at each wall | one to four |

## Complaints left

| Map | Complaint | Why it stays |
|---|---|---|
| Dog Ear | `own goals apart`: 77 to 83 blocks, at most 65 | one monument stands on each page |
| Dog Ear | `opposing goals apart`: 167 to 183 blocks, at most 150 | the walk goes round by the gutter and the fold |
| Dog Ear | `goal walked to`: 1 block placed on the way to the drop on the cork | the seat of the drop is two courses over the ink |
| Dog Ear | `piece held` lifted for the quill and the planes | the quill writes by itself, and the planes fly |
| Candyfloss | `room building not too long`: 25 blocks, at most 20 | the big top is a landmark and the way to its wool is short |
| Candyfloss | `no void slit` at the front corners, 2 to 9 blocks wide | the zone is square and the coast is not |
| Both | `observer floor level` | both stands hang in the air beside the middle |
