# Faults from the history: what agent-made maps got wrong, and which of it a check could see

**This catalogue lists the faults the written record shows in maps made by agents, sorts them into ten
classes, and says for each class how it is caught today and what became of the lesson.** It is the material
for turning each kind of fault into an automatic evaluation. One instance a row is in `faults.csv`, with 448
rows from 2 July to 27 November 2026; every count below was taken from that file by a short script, and the
regular expressions behind the lesson counts are given where they are used.

**The headline is in three sentences.** The faults that stop a map loading or a match being won stopped
occurring on studio-built boards in mid-September, because the studio grew gates for them; they came back
in October on the freeform (pgmvox) boards, which bypass those gates. Geometry and terrain faults kept
occurring to the end, but by September the agents themselves found most of them with the studio's text
reads and fixed them on the board. What was never caught by anything but a person is look and play:
flatness, emptiness, colour, density, objective siting and size, and the shape of the whole board.

## 1. What was read, and how the rows were taken

**The record is the run reports, the reviews, the studio's fault pool and the history of the test
evenings.** Read in full: the fault sections of all 93 files under `reports/` ("What I got wrong", "What
went wrong", "The author's round", "What the review found", the findings tables), the same sections of 32
early reviews under `review/`, `pgm-studio/docs/tools/mapgen-review.md` (the `MG` pool of the first fifteen
maps), `analysis/freeform-vs-studio/playtest-feedback-2026-10-10.md` (the October viewing, 30 items), and
from `film/history/`: `HISTORY.md` chapters 8–17, `research/06`, `14`, `16`, `17`, the staff chat of
October and the author's account (instalments 1–17, 35–38). `WHAT-A-BOARD-IS-MADE-OF.md`,
`AUTHORING-BRIEF.md`'s claims and the `pgm-board` skill were read for where each lesson ended up, and the
studio's `FEATURES.md` and `git log -S` for the dates of the rules.

**A row is one fault on one board, or one fault named once for a batch.** Where the record names a fault
over a set ("35 of 98 trees not on soil", "eleven of twelve build zones end on a straight line", the MG
entries over fifteen boards) it is one row, so the counts under-weight faults that were common and named in
aggregate. A row is dated by the report's first commit (`git log --diff-filter=A`), by the playtest's
date, or by the history's date for what the author recalled.

**A model's judgement of its own board is marked.** `self_report = yes` on 293 rows means the fault, its
finding and its remedy come from the agent that built the board, in its own report. That is weaker
evidence than a gate, a person or a match, and the 155 rows marked `no` — found by the author, staff,
players, a playtest or a reviewer who was not the builder — are the ones to trust most. Where the agent
reported that the *author* said something, the row is marked `no` and the found-by is `person`.

| found by | rows | what it means |
|---|---|---|
| person | 145 | the author (rockymine), Ruediger, TTtie, staff or a reviewing orchestrator looked at it |
| readback | 139 | a studio text read: `column`, `transect`, `walk`, `coverage`, `themes/census`, `incline`, `relief/read` |
| gate | 84 | a refusal or complaint by rule id (`EX1`, `OB17`, `SK9`, `HS4`, `DR-*`, …) |
| picture | 29 | a render the agent looked at |
| self-check | 21 | the agent noticed by reasoning, no read named |
| playtest | 13 | seen in a match or a walk on the server |
| source | 11 | found by reading the emitted `map.xml` or the studio's code |
| player | 6 | a player's or the audience's words |

## 2. The taxonomy

**The classes were built from the instances, and ten of them carry every row.** The brief proposed eight;
the record needed two more, because a large share of what went wrong was neither the map nor the agent's
method but the document the agent wrote (`input`) or the studio silently doing something other than asked
(`studio`). Both matter to an evaluation: an input fault is already refused by a gate, and a studio fault is
a defect of the instrument, not of the board.

| class | rows | first | last | how it is found (top) | what became of it (top) |
|---|---|---|---|---|---|
| geometry | 82 | 27 Jul | 27 Nov | readback 41, gate 18, person 16, playtest 4 | fixed on board 60, brief 11, studio rule 6 |
| gameplay | 70 | 21 Jul | 27 Nov | person 32, gate 15, readback 13, player 4, playtest 3 | board 36, nothing 18, studio rule 7, question 4 |
| structure | 50 | 2 Jul | 22 Oct | person 28, readback 7, gate 6, picture 5 | board 29, studio rule 7, nothing 7, brief 4 |
| terrain | 48 | 12 Aug | 10 Oct | readback 20, person 12, picture 9 | board 37, brief 8 |
| paint | 43 | 2 Jul | 9 Oct | person 14, readback 11, picture 9, self 6 | board 18, brief 10, nothing 9, skill 3 |
| finish | 37 | 6 Aug | 9 Oct | person 18, gate 11, readback 6 | board 17, brief 6, skill 5, nothing 4 |
| process | 35 | 12 Aug | 29 Sep | readback 13, person 7, gate 7, self 5 | nothing 17, brief 9, skill 6 |
| studio | 35 | 14 Aug | 10 Oct | readback 20, gate 6, person 5 | studio fix 16, nothing 11, studio rule 4 |
| contract | 24 | 2 Jul | 27 Nov | person 13, source 6, playtest 4 | board 10, studio fix 7, studio rule 3 |
| input | 24 | 14 Aug | 10 Oct | gate 15, readback 8 | board 12, brief 5 |

### 2.1 Contract: the map does not load, or a goal cannot be won

**A contract fault is one where `map.xml` or the world is wrong in a way PGM enforces.** 24 rows. The
typical case is the 245-byte `map.xml` of two Haiku boards on 14 August, reported "verified working", with
no teams, no spawns and no objectives (`README.md:166`; history `research/03`); TTtie's line for another is
"10 lines of xml, no teams, no nothing" that passed the test (`research/17` §5). Around it: the first world
crashed the mapdev server on 2 July, a destroy board shipped as `ctw` with "Capture the enemies' wools!"
(`reports/opus-run1.md:268`), a no-void rule missing so a permanent channel was bridgeable from the first
tick (`opus-run1.md:140`), `voidEnforcement` closing a capture board's own crossings
(`reports/opus5-composer-adaptation-layers.md:101`), `maxPlayers` read as a total and shipped 48 against 48
(`opus5-liminal-dtm-ii-run.md:295`), Aerie's XML that the author calls unplayable (account §11, §12).

**Detected today mostly by gates, on studio boards.** The export gates (`EX1` per-team traversability,
`OB17` goal over void, `OB29` capture-board gates, `DC3` the obsidian limit), the kit pairing
(`DestroyKitPairing`) and the per-team objective line were each added after a row here. `maxPlayers`
remains unchecked: "Nothing checks it, because nothing can: both readings are legal boards." The October
freeform rows (an obsidian monument with no diamond pickaxe, hills with no colour-changing block, a team
boxed in at spawn, monuments not floating) are all faults the studio's own stamps prevent and pgmvox did not
(`playtest-feedback-2026-10-10.md`, which counts 9 of 30 the studio "would have caught").

### 2.2 Geometry: unreachable, sealed, void where land was meant, land where void was meant

**A geometry fault leaves a place a player cannot reach, cannot leave, or falls out of.** 82 rows, the
largest class. Typical: 102 void columns along z 29 where a land polygon and a plan tier did not meet,
"Nothing checks that they meet. The build exported clean, the traversability gate passed, and the void
only surfaced because the author looked at the picture and asked" (`reports/ashen-quarry-report.md:39`).
The class carries a long run of the same mechanism: a later relief mark, a push, a paint patch or a wall
silently changes the ground under a flight, a door or a spawn — a twelve-block bedrock wall in front of a
spawn door (`opus5-composer-adaptation-ground.md:198`), a paint patch drawn after a flight deleting it
(`opus5-agent-b-run.md:223`), a cliff-top wall across the head of a ramp (`:217`), a flight cut as a
five-block trench across a knoll (`opus5-hushwater.md:69`). Two geometry faults were seen in play:
Hollowmarch's frontline led players into the void (history ch. 8; account §11), and Hello World Micro's
moving wool room dropped players out of the world (account §1).

**Detected today by reads the agent must remember to take.** Whole-board connectivity is gated (`EX1`,
pre-flight, `WX6`, `SK9`/`SK10`/`SK13`/`SK18`), and that is why the unreachable-objective case is gone.
Local breaks — a lip, a plug, a pit at a stair's foot — pass every gate: "the flight walked end to end, the
relief read had no seam, the gate was open" (`opus5-composer-adaptation-structure.md:109`). 41 of the 82
were found by a `transect` or `column` the agent chose to take. The author named one rule that became a
check from play: the frontline must sit inside the build zone (account §11).

### 2.3 Gameplay shape: distances, balance, size, choke, defence, length

**A gameplay fault is a board that can be walked but plays wrong.** 70 rows. The typical early case is
Ashfall Scar, the author's "500-wide" map (250 × 190 when measured): flat, the whole game on one line, the
objectives within 70 blocks so the fight is a moshpit with no flanking (account §1, §12). Later cases:
three agents independently put the goal straight out of the door on the centre line at `L/5`, because
`GO1`'s band rewards it (`reports/opus5-orchestrated-run.md:98`); two monuments 28 blocks apart on a 68-wide
board — "one objective with two health bars" (`opus5-run9-brackenfold.md:58`); a river crossable everywhere
on a board whose sentence is three fords "and nowhere else", with every gate green
(`opus5-relief-run-b.md:198`); Kilnholt Cut's tunnel, a zero-cost route round the fight "until players
figured out there was a tunnel" (history ch. 9). Dead ground is the most frequent measured instance (Wheal
Hazel 27.2%, Block Realm 46%, Fellgate 46%, Pippin Coomb 42.7%).

**Detected today by numbers for distances and by nobody for the rest.** The bands `GO1`/`GO3`/`GO4`,
`CT12`, `G2`/`G5`, `FR6`, `LN2`, `G8` fill-ratio and dead-share, `WL9`/`WL10` and `plan/flow` coverage are
gates or scores, and they caught 15 rows. They also produced faults of their own: `GO1` and `GO4` do not
intersect on a 158-block lane (`opus5-weirbank-run.md:27`), and an agent doubled a board for a scoring term
it read as a refusal (`opus5-quatrefoil-run.md:64`). 32 of 70 were found by a person, and 18 were left as
they were. Match length has no check at all; the record has one fact about it: no destroy match of the
project lasted longer than 15 min 47 s (history ch. 15).

### 2.4 Terrain: flat, stepped, sheer, a ramp where a cliff was meant

**A terrain fault is ground of the wrong form.** 48 rows. The author's review of four destroy landscapes
on 24 September is the class in one sentence: "too much of each board was pinned" — a flat bench, a flat
strip at every front, long slopes "as smeared ramps or staircases" (`reports/opus55-dtm-terrain.md:44`).
The opposite form is a cliff that is a ramp: Ruddle Brink's scarp read "walked end to end, worst step 2",
"which made the board's identity sentence false while every gate stayed green" (`opus5-relief-run-a.md:132`).
Rectangles that never stopped being rectangles are the other half: the first fifteen "look like plans
rather than like places" (MG34), Fable's destroy boards "were squares" (`fable-four-boards-run.md:35`),
Abbeymoor's terrain "a little clunky" (`exp-abbeymoor-studio.md:181`).

**Detected today in part.** `RL5` complains under 30% level and `RL3` names a seam; `relief/read` gives
`level` and `largestField`, `incline` a histogram. Nothing measures over-pinning, outline straightness or
whether a stated landform (a cliff, a ford, a pit) has the form its sentence claims; 37 of 48 were fixed on
the board after a read or a person.

### 2.5 Paint and theme: flat from above, banded, one grey, clashing

**A paint fault is ground of the wrong colour, or of one colour.** 43 rows. Early: grey boxes of stone and
bedrock ("is this just the greybox?", history `research/16` §3); one blanket theme (MG2); "every green" of a
prepared list on one map, slime blocks, quartz with end stone as "a strange desert" (account §3, §10). Later
the faults were subtler and nearly all silent: a paint patch that paints nothing at 200 with the gate open
(`opus5-relief-run-b.md:168`, `sonnet5-fellgrave-hollow.md:43`), 64% of a board stated grey before a band
was cut (`opus5-hushwater.md:59`), slope bands cut at another board's angles so one band holds every cell
(`opus5-orchard-holm.md:64`), strata in three shades of one grey (`opus5-scarrow-delph-run.md:271`), "a red
ramp on yellow sand" (`opus5-orchestrated-run.md:82`), stained clay that reads "as chocolate" in the real
textures (`opus55-notes-run.md:203`).

**Detected today by a census nobody gates and by eye.** `themes/census`, `incline` and the theme preview
answer the measurable half; `PT1`/`PT4`/`SK23` refuse a few malformed stacks. Whether a palette harmonises,
clashes or reads as one grey is answered by nothing but a person, and the lesson lives in
`WHAT-A-BOARD-IS-MADE-OF.md`'s "What a board is painted with", which opens by saying "None of it is
enforced anywhere".

### 2.6 Structure: floating, buried, wrong scale, the bedrock box, repetition

**A structure fault is a building, room or objective block in the wrong place, size or form.** 50 rows.
Early: "buildings turned toward the void so players fell out", "terrain continuing under buildings leaving
gaps", a wool room's bedrock slab "carrying a monument and being deformed by the terrain" (account §3);
every house the same house (MG33); rooms left as the default bedrock box (account §1;
`opus5-four-game-maps.md:54`). Later: a barn standing in a cut — "a house in a hill"
(`whitstone-weald.md:242`), a barn straddling two ground levels (`opus5-agent-b-run.md:210`), flats three
storeys tall on a board whose highest ground is y27 (`opus5-smallboards-run.md:106`). The October freeform
viewing added scale: carpets 50% too large, outer walls too thick, terrain outside too large.

**Detected today well for footing and poorly for scale.** `WX11`, `DR-SLOPE`, `DR-DIG`, `DR-CLAIM`,
`DR-PASS`, `HS4`–`HS19` and `WX14` (a room left in the built-in shell) each came out of a row here. Scale,
silhouette and repetition are prose (`WHAT-A-BOARD` "What a building is made of").

### 2.7 Finish: trees, ground cover, density, where made ground meets grown

**A finish fault is dressing that is wrong for the place.** 37 rows. The largest single fault of the
orchestrated run: "Thirty-five of ninety-eight trees are not seated on soil" — on packed ice, coal ore, a
ruin's masonry and another tree's leaves (`opus5-orchestrated-run.md:113`), which no gate asked until
`DR-ROOT` (22 September). Density runs both ways: 17,629 leaves against 173 (MG11), "too many trees" on
Whinberry Ring, Overgrowth, Frostholm, Cloudhaven and Lantern Pass's bamboo. Emptiness is the author's most
repeated word: Gypsum Reach and Sootcombe "empty" — "sand over twenty blocks of sandstone with no stone under
it, there is no dirt or grass for a tree to stand in, two houses stand by a path, the frontlines are bare"
(`opus55-notes-run.md:103`); Millrace needed ten person-hours of theming and dressing (history ch. 8).

**Detected today by gates for placement and by nobody for amount.** The `DR-*` declines catch where a prop
may not stand; 14 rows of "placed by eye, then declined" show agents learning to ask `sketch/seats` first.
How many trees, and whether a board is empty, has no check.

### 2.8 Process: the agent's method

**A process fault is how the agent worked, not what it built.** 35 rows, the last on 29 September. The
recurring forms: reading a picture for a number ("I read a magenta render as a broken map",
`opus-run2.md:209`); filing a gap from a stale document (the "every DTC board unwinnable" claim,
`opus-run1.md:116`, now `CLAUDE.md`'s worked example); writing a second copy of a read (three
ground-finders, two wrong, `opus5-run6-7-showcase-and-sandcaster.md:76`; `tools/mapgen` itself); reading
another board's spec instead of the cards, which the author stopped a run over (`opus5c-run1.md:74`);
reading half an answer (`lint` without `violations`, `opus5-weirbank-run.md:16`).

**Detected today by nothing automatic; the remedies are all prose.** 17 rows had no remedy and 15 became a
sentence in a brief or a skill. These are not candidates for a board evaluation but for a run evaluation.

### 2.9 Input and studio: the document was wrong, or the instrument was

**An input fault is a wrong field, word or unit in what the agent posted.** 24 rows: degrees for radians,
half-blocks for blocks, `plan: 1` copied from an old spec, invented material field names. 15 were refused by
a gate that named the path, which is why the class is short-lived on any one agent.

**A studio fault is the studio silently building something other than asked.** 35 rows. The worst were
silent drops at 200: a prop list emptied by a field order (`review/sonnet-holdfast.md:56`), path bands
dropping five of eleven houses (`review/quillon-barrow.md:87`), a `rot_90` board with relief on two of four
quarters while `symErr` read 0 (`opus5-quatrefoil-run.md:23`, fixed `WE75`), a team tint red everywhere
(`opus5-casemate-run.md:104`, now `PT5`). 16 became studio fixes. They belong in an evaluation only as a
reason to distrust a read: "A gate that drops something without saying so does not just cost a build cycle
— it teaches the wrong contract, and the wrong contract then gets written down" (`opus5-run4.md:194`).

### 2.10 A worked example: the 27-block obsidian monument

**The oversized obsidian monument is the model of a fault the simple checks cover.** Three trial boards of
14 August put obsidian in a destroyable far past what a match can break: Basalt Reach (Opus 5) and Corvid
Hollow (Sonnet 4.5) a `cube-3` of 27 blocks, Tallow Mirefast (Opus) a `column-plus` of 15. The author's
review that day filed it as studio `B162`, "An obsidian destroyable may carry at most three obsidian
blocks, and three maps carry 27, 27 and 15", swept over all 21 folders by parsing the intent JSON (studio
`705a77c6`; history `research/14` §2.1). Aerie's "27-block monuments" are recalled with it (account §10).

**The reason is a gameplay ruling, in rockymine's words of 30 November.** Too many obsidian blocks are hard
to break and "at some point it simply becomes dull"; players defend their monuments very closely; a team
would have to destroy 27 such blocks, possibly twice; and pickaxes gaining efficiency over a match does not
help. "We then limited it to 3 as that's kind of what you find elsewhere." "It is a gross fault that also
did not last long." In his account the limit is three blocks in total per monument; the studio offers a
1 × 2 and a 1 × 3 pillar as defaults with obsidian as their default material, and a 3 × 3 × 3, on which the
fault system does not allow obsidian.

**The remedy is a constant, and the code agrees with the account in substance.** Studio `cf122593`
(19 August, "a goal says what it could not be built as") added `DestroyableMaterials.ObsidianLimit = 3`
(`src/PgmStudio.Domain/DestroyableMaterials.cs:45`) with `Bulk = "ender stone"` (`:49`): `Resolve` counts
the style's blocks and, when obsidian exceeds three, builds the goal in ender stone instead (`:77–78`) and
raises `DC3` (`ObjectiveRules.StyleMaterial`, `src/PgmStudio.Domain/ObjectiveRules.cs:25`) with "is N
blocks, more than 3 blocks of obsidian" (`:84`). `DC3` is a correction with a complaint, not a refusal: the
goal stands, in another block. The default destroyable is `pillar-3` in obsidian
(`src/PgmStudio.Client/Features/Configure/DestroyableAuthoring.cs:28`; `PlanModel.cs:557` "empty =
pillar-3"), and the styles offered are `pillar-1`, `pillar-2`, `pillar-3`, `cube-3`, `cube-4` and
`column-plus` (`DestroyableStyles.cs:30–32`). Boards after it were told: "I asked for obsidian and got told.
`DC3`" (`reports/opus5-overwall-run.md:90`), and Hollow Crown's obsidian came back as ender stone
(`review/haiku-r5-hollow-crown.md:37`). The record shows no oversized obsidian goal on a studio board
after 19 August; whether one exists was not swept.

**What makes it a model is the shape of the check, not the subject.** The number is cheap — a block count
read off `map.xml`'s destroyable region and its material. The threshold is not derivable from the code: it
came from a person's judgement of how a raid feels, cross-checked against what the human corpus does
("every second corpus destroyable is" a one-to-three-block pillar, in the constant's own docstring). Every
lesson in §4 that is marked *threshold on an existing read* has the same shape and wants the same two
inputs: a ruling from the author and a distribution from the corpus. The September ruling that a
destroyable at forty blocks from its spawn should be a `cube-3` of ender stone (27 blocks), "because the
break has to cost something when the walk does not" (`opus5-orchestrated-run.md:110`), is the same scale
seen from the other side: the limit is on obsidian, the slow block, and the cost of a break is a second
number tied to the walk.

## 3. The trend: what stopped, when, and what stopped it

**Contract faults stopped on studio boards by mid-September, and returned only off the studio.** The last
studio-built contract row is Crossdyke's `voidEnforcement` closing its own crossings (16 September); the
field was dropped from the studio on 20 September and 22 worlds re-exported (mapgen commit "Drop
voidEnforcement"). Every contract row after that is a freeform or arcade board: seven at the October viewing
and two at the arcade evening of 27 November (Loomfall's players standing on the wool blocks, Spark's
observer spawn and slow fall death). What stopped them was gates and stamps, dated in the studio:
kit pairing `B81` (by 14 August), goal over void `B82`/`OB17`, the rule set `B80`, `EX1` per-team
traversability (15 August), `DC3` (19 August), `PL12` (16 August), `WX11` and `HS7` (25 August), `OB27`–`OB29`
(14 September), `WX14` (27 September). This is the date behind "simple faults mostly do not happen any more":
they stopped where the studio's gates run.

| month | rows | found by person | found by a gate | found by a read |
|---|---|---|---|---|
| July | 7 | 2 (+3 playtest, 2 player) | 0 | 0 |
| August | 199 | 63 | 34 | 64 |
| September | 183 | 37 | 47 | 70 |
| October | 53 | 41 | 3 | 5 |
| November | 6 | 2 (+4 playtest) | 0 | 0 |

**Input, studio and process faults thinned out by the end of September.** The last process row is of
29 September; the last input and studio-defect rows are of 10 October, one each, on the controlled
Abbeymoor run. They stopped
because the refusals name their JSON path (`RQ1`/`RQ3`/`DR-DOC`), because the warm-up skill and the brief
carry the method, and because `drive.py` reads every board back after every store, so no run has to
remember the reads (mapgen commit of 19 August, "The three reads that refuse nothing are on the driver").

**Geometry and terrain faults never stopped; who finds them changed.** In August, geometry rows were found
by a person or a read in equal parts; in September 40 rows, nearly all by a transect, `column` or `walk`
the agent took itself, and fixed on the board. The mechanism behind most of them — a later mark, push or
shape silently changing the ground under a flight or a door — is a property of the layered relief model and
is still answered only by prose ("a later mark wins", "paint before flights", "ground first"). The latest
person-found geometry rows are the hub walls of 23 September and the fire-and-ice variants of November,
every one of which "passed some check that existed at the time" (history ch. 12).

**Look and play were only ever found by a person or in a match.** Of the 70 gameplay rows, 32 were found by
a person and 7 by players or a match; of 43 paint rows 14 by a person and 9 by a picture. The latest boards
still carry them: emptiness (28 September), density (October), objective siting (Hollow Mesa's core "fully
underground, impossible to find", Hollowcrown's monument in a tower), scale (October), Lantern Pass "a little
too short" (27 November). The freeform boards changed which of these occur — the staff saw them as
"touched up" — but not how they are found.

## 4. Lessons that live only in prose

**These are the candidates for new checks, ranked by how often the record shows the fault.** A lesson
counts here when its only remedy is a sentence in `WHAT-A-BOARD-IS-MADE-OF.md`, `AUTHORING-BRIEF.md`,
`GENERATION-NOTES.md`, `CLAUDE.md` or the `pgm-board` skill. The counts are rows of `faults.csv` whose
`fault` matches the pattern given, with the number not found by a gate in brackets — so they are upper
bounds on topic and lower bounds on frequency, since aggregate rows count once.

| # | lesson (where it lives) | rows (not by gate) | pattern | a number exists? |
|---|---|---|---|---|
| 1 | A flight, door or route is broken by a later mark, push or shape: walk every one ("a later mark wins", "paint before flights", "ground first"; skill) | 48 (44) | `flight\|stair\|ramp\|lip\|plug\|trench\|BARRIER\|DROP\|way out…` | **yes** — `transect` barrier and drop along each authored flight and each spawn and wool door; threshold barrier > 0 |
| 2 | Objective siting: not on the centre line out of the door, not hidden, not too close, not oversized ("a solved arrangement is what gets reused", the cube-3 ruling) | 41 (32) | `monument\|goal\|core\|objective…` | **partly** — lateral offset, own/enemy walk, spacing between a team's goals, block count; thresholds are rulings still to be taken |
| 3 | Tone and palette: a hue jump is a boundary, three or four blocks of one tone, strata not one grey, an erected shape leaves the ground's family (WHAT-A-BOARD "What a board is painted with") | 35 (33) | `grey\|green\|tone\|hue\|stained clay\|strata\|palette…` | **partly** — tone family per border cell against slope change at the border; harmony itself is look |
| 4 | A build zone meets the coast it bridges and does not end on a straight line; a declared void is never filled; a hole is never scenery (orchestrated run; notes of 26 Aug) | 26 (25) | `build zone\|void` | **yes** — zone outline against land outline: share of zone edge not on a coast, straight runs across the board |
| 5 | Relief is not pinned flat; an area mark only where flat is the point (GENERATION-NOTES relief chapter) | 23 (23) | `flat\|table\|pinned\|plate\|smeared…` | **yes** — `relief/read` `level` and `largestField`; `RL5` is a 30% floor, an over-pinning ceiling is missing |
| 6 | Tree density and seat: two species, a crown holds its disc, nothing where a player arrives, trees on soil (WHAT-A-BOARD "Where a tree stands") | 23 (20) | `trees?\|bamboo\|canopy\|wood` | **partly** — trees per land cell and leaves per board (MG11 states 1,000–5,000 at that size); `DR-ROOT` now gates the seat |
| 7 | Every place has a reason; an empty board is a fault; dead ground is cut away (WHAT-A-BOARD "A board is a small world") | 21 (20) | `dead\|empty\|nothing else\|bare` | **partly** — dead share is measured (`plan/flow`, `G8`), emptiness is look; the author's own map has dead ground "that makes sense" |
| 8 | A theme or patch that paints nothing, or one theme on the whole board: read the census every build (skill; "Three themes is a map") | 11 (10) | `paint(s\|ed)? nothing\|one theme\|zero cells\|inert…` | **yes** — `themes/census`: every registered theme above a floor, none above a ceiling |
| 9 | Outlines are not rectangles or ruled lines; the made edge is cut one vertex at a time (MG34; WHAT-A-BOARD "Where made ground meets grown") | 9 (7) | `rectangle\|square\|straight line\|ruled line\|bathtub\|clunky` | **yes** — share of coast length in axis-aligned straight runs longer than N blocks |
| 10 | Finish the ground by its angle, cut the bands off this board's `incline` (CLAUDE.md; skill) | 3 (2) on slope bands, inside #8 and #3 | — | **yes** — every slope band holds a share of cells within a band read off `incline` |

**Three of the ten are a threshold on a read that exists today.** Lessons 1, 5 and 8 need no new
instrument: `transect` over each authored flight and door, `relief/read`'s `level`, and `themes/census` are
already written to `out/reports/<slug>.txt` on every drive. What is missing is the threshold and the
decision to fail on it. Lessons 4, 9 and 10 need one small measurement each over geometry the studio
already holds. Lessons 2, 3, 6 and 7 have a number for part of the claim and a look for the rest; there the
cube-3 model (§2.10) applies — the number is cheap, and the threshold has to come from the author and the
corpus.

**Two further lessons are frequent and are not about the board.** "Props placed by eye are props declined"
(14 rows, 3 not by a gate) is already caught; the lesson is the cost, and `sketch/seats` answers it. The
process lessons (§2.8) — read the text before the picture, a spec is dated evidence, do not write a second
copy of a read — belong to an evaluation of a run rather than of a map.

## 5. What people said about look and play

**These statements are the raw material for any aesthetic evaluation, and are not turned into thresholds
here.** Quoted verbatim where the source is quotable under the history's names rule (`film/history/README.md`
"Names"): the forum thread and the direct messages by role only; the author, Ruediger, TTtie and the
October staff chat by name. Where the source is a summary — the author's spoken account, the October notes
sorted by an agent — it is marked *summary*.

### 5.1 Alike, samey, structured

- "Early maps looked and played alike." — rockymine, account §1 (*summary*).
- "nearly all maps break down to the same shape — the joke is that all maps are the same"; the wool room
  "is always at the end of something". — rockymine on the mode itself, account §3 (*summary*).
- A fifth player in the thread "thought everything played very similarly and the end goal was unclear". —
  forum thread, 20–24 Sep, `research/17` §1 (*summary*).
- Three agents, no contact, "the same arrangement to within a few blocks". — orchestrated run review,
  `reports/opus5-orchestrated-run.md:106`.
- "AI is more structured; what it partly lacks is the creativity for the wild and for experimenting." —
  rockymine, account §17 (*summary*).
- "maps look a lot more diverse" — wylt, staff chat October, chat-4.
- "Does a four-map rotation in one palette read as a set, or as one map four times?" — an agent's open
  question, `opus5-agent-b-run.md:164`.

### 5.2 Empty, flat, plain, boring

- "is tihs jus the greybox?" — a player in chat, 2 July, `research/16` §3.
- "We are witnessing history and it's really boring." — Ruediger, 2 July, `research/16` §3.
- "How they give so much room to the imagination of the player" — Ruediger, as a joke about the stone-only
  Base maps, `research/16` §3.
- "a month or two ago we had just stone pillars and boxes as the output" — a staff member, forum thread.
- "Two maps were extremely empty; maps that look and feel empty and dreary remain a problem." — rockymine,
  account §1 (*summary*).
- "totally flat, too large, objectives so close the fight made no sense" — rockymine on early and Sonnet
  maps, account §3 (*summary*).
- "flat, nobody walks 250 blocks sideways where nothing is" — rockymine on Ashfall Scar, account §1
  (*summary*).
- "Empty is what players dislike about maps like these." — the author's review of Gypsum Reach and
  Sootcombe, paraphrased by the agent, `opus55-notes-run.md:106`.
- "Top of the mesa empty"; "Cinderfall too grey"; "ash too uniform, few lava pools, bare island stone". —
  October viewing, `playtest-feedback-2026-10-10.md` (*summary*).

### 5.3 Artificial against grown

- Fifteen boards "look like plans rather than like places". — `mapgen-review.md:291` (MG34).
- "The destroy boards were squares." "Grass and stone met on a straight line." — the author to Fable 5.1,
  `fable-four-boards-run.md:35, 42` (*summary in the agent's words*).
- "The terrain is a little clunky"; "reads like a place, the layered ruin works"; the spawn building "is
  somewhere and nowhere: it does not belong to a place". — the author's review of Abbeymoor,
  `exp-abbeymoor-studio.md:179–181` (*summary*).
- Abbeymoor in pgmvox "really looks like a place, with a nice style and a few flaws"; Slatefold pgmvox "The
  houses near the spawn stand all in one line", "too much stone in general". — the author, `research/03`
  l.275–277 (*summary written by the agent*).
- "a lot of noise" — the author on Tarnfell's seams, `opus5-tarnfell-run.md:59`.
- "it should learn to not put flowers on dirt" — TTtie, 7 August, `research/17` §5.
- "a geometric rule is not a design" — the fire-and-ice study, `research/04`.
- Maps "got prettier at the end through texture rules and telling the model where ground is dead — but
  'dead' is subjective: his own hand-built map has a dead area that makes sense." — rockymine, account §1
  (*summary*).

### 5.4 Harmonious, finished, convincing

- "those kinda finally start looking like real maps" — TTtie, 18 September, `research/17` §5.
- "are all these ones unmodified from generated state?" … "I would have assumed these were touched up" —
  mitchiii, staff chat October, chat-1.
- "its over for m*pdevs." — TTtie, staff chat October, chat-1.
- "Ok. This is a whole different class of map. From the images it looks like he cooked real hard." —
  rockymine on Riftwater, history ch. 10.
- Riftwater "essentially perfect", Gullhaven "cute", Curio Square "what I always wanted", Stratum's aesthetic,
  Penstock "great looking", Sandreach "a fun mix". — October viewing (*summary*).
- "Sunspit looked quite good from the start." Alderfen Holm "looked quite nice, felt balanced". — rockymine,
  account §11, history ch. 8 (*summary*).
- "bro i loved that map" — a fourth player, forum thread.

### 5.5 How it played: length, balance, routes

- "all the maps played today were really bad" — a third player, forum thread, 20 September.
- "I don't think any version of that ai map would play well even with edits" — the map developer, 26 April,
  of another author's AI map, `research/17` §2.
- "Now maps can look good; whether they play well is another matter and depends on layout, size and the
  number of routes. A flat map with one way to the objective fails; a monument or core needs an approach from
  above and from below." — rockymine, account §3 (*summary*).
- "Agents never think about routes beforehand; the path is only computed afterwards." — rockymine,
  account §3 (*summary*).
- Kilnholt Cut's tunnel was a route round the fight "until players figured out there was a tunnel". —
  rockymine, sessions list via history ch. 9.
- Mirkholt's forest beside a wool room, where players hid, could be set on fire. — account §35 (*summary*).
- Lantern Pass "liked but a little too short, the shooters too slow, and runners can get stuck in the
  spawn"; Lantern Drop "just worked"; Curio Square "okay". — rockymine, 27 November, account §14, §16
  (*summary*).
- Obsidian at 27 blocks: "at some point it simply becomes dull"; players defend monuments very closely. —
  rockymine, 30 November (§2.10).
- "Better than Vauxite, because Vauxite had no build height in the first test." — rockymine, 2 July,
  `research/16` §2.
- Two monuments 28 apart "is one objective with two health bars" — the author's ruling as the agent gives
  it, `opus5-run9-brackenfold.md:58`.

**Grouped, the statements name six qualities.** *Variety* across a rotation and within a board (5.1);
*fullness* — a board with reasons to be anywhere on it (5.2); *grown form* — outlines, edges and transitions
that do not read as a plan (5.3); *coherence* — a place with a style, not a swatch (5.4); *routes* — more
than one way to an objective, from above and below (5.5); and *pace* — a match that is neither a grind nor
over in a minute (5.5). Only the last two have played evidence behind them, and that evidence is thin: one
"Reported live" commit, a handful of evenings, and no match on a destroy board longer than sixteen minutes.

## 6. What could not be read

**Four parts of the record are missing or were not read.** The match recordings beyond the 2 July call do
not exist ("Real gameplay is to be recorded next", account §14), so most play faults are the author's
recollection. The forum thread and direct messages were read only through `research/17`'s quotes, since the
raw conversations are not committed. The reviews under `review/` for opus5 boards that also have a run
report were read only where the report pointed to them, and the 2,086 extracted lines of their fault
sections were sampled rather than entered row by row, so boards reviewed but not reported (about 60 of the
opus5 reviews) are under-represented. The OvercastCommunity corpora's git history was not swept for
post-play fixes to human maps; the one AI-map fix from play there is Kuusepuu CTC's (`research/06`).
