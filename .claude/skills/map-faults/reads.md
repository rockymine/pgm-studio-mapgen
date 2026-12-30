# Which read answers which question

## Definition

**Find the question in a table before you write code that computes an answer.** Each read asks the built or drawn map; `?format=text` answers in characters.

## Usage

**Read a place.** All routes begin with `/map/{slug}`.

| The question | The read |
|---|---|
| What did the author say here? | `GET /notes?status=open`, and each note's `anchor` is the place |
| What is at this coordinate, layer by layer? | `GET …/column?at=x,z`; every other read is a projection |
| Does it climb? Is a flight walkable? | `GET …/transect?points=x,z;x,z&beside=2` across the whole crossing |
| Is a shape in the world at all? | `column` at a cell it should own |
| Did a piece land on both sides? | `column` at the exact image |
| Where does the ground change height? | `GET …/slopes` |
| How steep is the ground? | `GET …/incline`; its first row is how much ground stands under ten degrees |
| Where may a piece stand? | `POST …/sketch/placement?for=<kind>` with the layout in the body |
| May this piece stand at a few places? | the same with its id, then `tools/loop.py --candidates <pieceId> x,z` |
| How high is the ground along a line? | `tools/loop.py --profile x=<x>,z=<a>..<b>,step=1` |
| Where does a rule or note point? | `GET …/render/debug?box=x0,z0,x1,z1`, with `distance`, `artefacts=lip`, `tone=angle` or `highlight` |
| Is this section what I think? | `GET …/section?axis=&at=&from=&to=`; `axis` is the direction of the cut |

**Read the whole map.**

| The question | The read |
|---|---|
| Is it joined up, per team? | `GET …/preflight` |
| Which ground do players use? | `GET …/coverage` |
| Which themes share a seam? | `GET …/themes/census` |
| Does the finish look right to a player? | `GET …/render/eye?look=x,z`, or `from=x,z` |
| Do the pieces stand in the right relation? | `GET …/findings` before modifiers |
| Is this the export's verdict? | `GET …/preflight`, without building an export |
| What does a word or a rule mean? | `GET /glossary?term=<word>`, `GET /rules?rule=<name>` |
| What is each limit? | `GET /rules?format=text` |

### Walk the map

`GET …/walk?from=&to=&aim=` answers how a player gets there. `from`, `to` and `via` take `x,z`, `x,z,y`, a piece id, or `spawn`, `wool`, `monument`, `core`, `goal`, `hill`, `flag`, score box and `spawner`, with `own` or `enemy` before them and `team` to tell which. Several `via` places are separated by `;`.

`wide=4&high=3` asks for a way with that room, with steps of one block and drops of up to 3. The answer says how wide the way was `found` and names its narrowest place.

| `aim` | The route | What it shows |
|---|---|---|
| `travel` | the shortest | the length |
| `reach` | the fewest placed blocks | whether the place is reached on foot |
| `comfort` | the least along edges, up to 10 blocks longer | whether there is room on the way |
| `careful` | the shortest, jumps charged as walking | whether it goes without a jump |

**Ask for every way a player should take, with more than one `aim`.** `reach` with 0 placed and `comfort` with a block placed is a narrow place; widen it. Two places listed more than a block apart mean that the player jumps. Name the storey with `y` at both ends of an elevated goal.

To lay ground from places, give an approved places document and `<base>.takeover.json`; `tools/drive.py` takes each place over as a shape (`ground`).

## Check and adjust

`transect`, `walk` and `path` give where a player's feet are, one above the block `column` prints. A transect climbs onto a deck at most two blocks up and passes under a higher one, marked `under`.

`section`, `heightmap`, `slopes` and `transect` read the ground that is left when the build ends, and look through a fluid to its bed. `incline` and `artefacts` read the drawn ground.

**A clean findings list is about the drawing.** A discarded shape, a folded ring or a dropped key all pre-flight open; `column` and `transect` show them. `coverage` is the only read that shows whether routes reach ground, and no rule refuses on it.
