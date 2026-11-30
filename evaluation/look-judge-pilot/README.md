# Can a model judge the look of a board? A pilot against what people already said

**On the boards the record calls clearly good or clearly bad, two model judges shown three pictures of each
board agree with the record on 83–85% of overall judgements, and almost all of that agreement comes from easy
pairs.** Where the bad board is an August board (crude, flat, plan-shaped), the judges pick the good one in
85 of 92 judgements; where the bad board was built in September or October, in 16 of 28 — no better than chance.

**The judges are consistent, which is not the same as being right.** They agree with each other on 78 of 80 overall judgements and hardly ever flip when A and B are
swapped, so they are consistent; whether they are consistent with *the author's* taste on hard pairs is what
this pilot cannot show, and what the labelling set beside it is for.

This is a pilot. Its reference labels are 25 verdicts recalled or summarised from the record, not a fresh
labelling, and the pictures are pictures, not play. Read the numbers as the shape of an answer.

## 1. The reference verdicts

**The record yields 13 usable "good" boards and 12 usable "bad" ones, of 37 verdicts read.** Each is in
`reference-verdicts.csv` with its words, its speaker (by role where the history quotes by role), the source as
`file:line` under `pgm-studio-mapgen/` (the history is read-only and was not changed), its date, and whether
the board in `maps/` is the state the verdict was about.

| Used as good | Used as bad |
|---|---|
| riftwater, gullhaven, gullhaven_dtm, curio_square, stratum, sandreach, sunspit, alderfen_holm, abbeymoor_pgmvox, gypsum_reach, sootcombe, hollowcrown, lantern_karst | ashfall_scar, cinderfall, kilnholt_cut, mirkholt, quillon_saltworks, quillon_barrow, tallow_kilnrow, sable_marsh, cinderreach, haiku_r2_canonical, haiku_r2_ctw_mid, cairnmeadow |

**The verdicts are uneven in strength, and the CSV says which is which.** The strongest are the author's own
words on one board (Riftwater "essentially perfect", Ashfall Scar "flat, nobody walks 250 blocks sideways
where nothing is", confirmed on its render).

**Weaker verdicts are marked as such.** They are: the 10 October viewing's praise, which survives only
as an agent's one-line summary; the staff's "I would have assumed these were touched up", which is about the
set of boards shown rather than Hollowcrown or Lantern Karst alone; two session-level verdicts ("every board
built in that session was of poor quality") applied to Quillon Barrow and Tallow Kilnrow; and recollections
given on 27 November about boards of August.

**Some verdicts are only partly about look.** Sable Marsh's and Cairnmeadow's verdicts are mostly about layout
and build zones, which a picture shows only in part. Gypsum Reach and Sootcombe are "now in a good state"
after three rounds of notes, which may be as much about the notes being answered as about look.

**Seven verdicts were dropped because the board in the repository is not the board judged.** Redwash Mesa
and Cinder Reach were rebuilt the same day their notes were taken; Slatefold (pgmvox), Abbeymoor (studio),
Tarnfell and the three Fable destroy boards were revised after the criticism; Scarbutte's review was of its
terrain before it was painted. The first "empty" verdict on Gypsum Reach and Sootcombe was superseded by the
later one, and Hollow Mesa's verdict is mixed (praised with the viewing's set, faulted on its own).

**Two good boards could not be pictured.** Penstock
("great looking") and Coldstore ("finished") were kept as verdicts but dropped from the pairs: both are
roofed, and the fixed camera shows only the roof. Two set-level verdicts (MG34's fifteen boards that "look like
plans rather than like places", and TTtie's "finally start looking like real maps" on twelve boards that
include Mirkholt) are listed and not used.

**The bad set is older than the good set, and that is the pilot's main confound.** Nine of the twelve bad
boards were built in August 2026 or before; eleven of the thirteen good boards in September and October. A judge that
only recognised "early studio output" would score well here.

## 2. The pictures: one fixed protocol

**The studio's picture routes do not draw an imported map, so the pictures were drawn with the studio's own
eye renderer called from a throwaway script.** Every `render/*` route on `localhost:7894` answers `SK6`
("the map has no stored sketch layout") for the 275 maps the sweep imported, because they arrive as a
`map.xml` and a world scan with no sketch. The script loads each board's `region/*.mca` (blocks and biomes)
into a `VoxelWorld` and draws it with `PgmStudio.Minecraft.Render.EyeScene` — the renderer behind
`render/eye` and `render/picture` — in Mojang's 1.8.9 block sprites.

**The sprites are Mojang's own.** They came from the 1.8.9 client
jar, fetched from Mojang's server and checked against its SHA-1, as `docs/cloud-setup.md` and CI do with
`Textures__AcceptMojangEula=true`.

**Nothing was rebuilt.** No map was changed, and the studio was not restarted.

**Each board has three views, 900 × 600 JPEG, drawn by one rule.** The board's footprint is the 0.5th to 99.5th
percentile of the columns holding anything but bedrock; the ground height is the median column top.

| View | Camera |
|---|---|
| `_1` top | straight down over the footprint's middle, field of view 50°, the long axis across the picture, the footprint framed with 8% margin |
| `_2` corner | from the south-east, 40° down, field of view 60°, looking at the middle, pulled back until the footprint's eight corners (5th and 98th percentile heights) fit with 6% margin |
| `_3` opposite corner | the same from the north-west |

The renderer has no time of day: every picture has the same flat light and the same sky colour. Names are a
random id per board (`b41ab9_2.jpg`); `key.csv` maps them back and the judges never saw it. The 75 pictures
are 4.2 MB.

**A sample was looked at before any judge ran.** The views show what a person needs to judge look: paint,
relief, buildings, trees and outlines are all legible at this size. Two limits are visible. A roofed board shows
only its roof (why Penstock and Coldstore were dropped), and a large board's corner views lose some detail to
distance.

## 3. The pairs

**There are 40 pairs: 30 good-vs-bad, 6 good-vs-good and 4 bad-vs-bad.** Destroy boards are paired with destroy
boards and capture boards with capture boards; four pairs cross modes, because Gullhaven (free-for-all) and
Curio Square (arcade) have no partner of their own mode. Each board appears 2–4 times; the two flat Haiku
slabs appear in two good-vs-bad pairs each, and the numbers are given with and without them. P15 repeats P02
(Riftwater against Cinderreach, same order): it was built twice by mistake. It is reported as a repeat and its
removal moves no headline number by more than a point.

## 4. The judges

**Each judgement is a fresh, isolated `claude -p` process that sees only the six pictures and the question.**

**The judge sees nothing else.** It runs with the Read tool alone, access to the picture folder alone, no project settings, no skills, no MCP
servers and no session history, in an empty working directory — a test call confirmed it was given no
CLAUDE.md, skills or memory. Every pair was judged in both orders by `opus` and `sonnet`: 40 × 2 × 2 = 160 calls,
all of which returned valid answers. Each call answers all five questions, overall first.

The prompt, exactly as sent (the six paths filled in):

```text
You are judging the look of two maps for a Minecraft PvP server (1.8, team game modes such as capture the wool and destroy the monument). Each map is shown in three pictures drawn the same way: picture 1 straight down from above, picture 2 from one corner looking across the map, picture 3 from the opposite corner. The flat light-blue background is empty sky (void), not water.

Map A:
  {A1}
  {A2}
  {A3}
Map B:
  {B1}
  {B2}
  {B3}

Read all six images with the Read tool before answering. Judge only what the pictures show.

Answer five separate questions. For each one, choose A or B (no ties; if they seem equal, pick the one you would lean to and say low confidence), give a confidence (low, medium or high), and one sentence of reason that points at something visible.

1. overall: Which looks more like a finished, harmonious standard map that a community would play?
2. small_world: A map should be a small world a player feels at home in, like a diorama: every place has a reason to be there, and no large area nobody has a reason to enter is left flat and empty. Which map does this better?
3. ground_by_angle: The ground should be finished by its angle, not by its height: hillsides and slopes read differently from flat meadow, and relief is layered (ridges with spurs, ground climbing in steps, hills textured and planted) rather than one smooth surface painted flat from above. Which map does this better?
4. made_meets_grown: Where made ground (terraces, yards, quays, paths, walls) meets grown ground, the boundary is not a straight line, and the outlines of the land read as places rather than as rectangles from a plan. Which map does this better?
5. one_place: A theme is a place and a map has two or three of them; the buildings and ground cover belong to one place, and a building is never the ground it stands on (its walls are not in the same tone family as the ground under it). Which map does this better?

Reply with only this JSON object and nothing else:
{"overall": {"choice": "A", "confidence": "medium", "reason": "..."}, "small_world": {...}, "ground_by_angle": {...}, "made_meets_grown": {...}, "one_place": {...}}
```

The four criteria restate sections of `WHAT-A-BOARD-IS-MADE-OF.md` in its own terms: *A board is a small world*,
*Finish the ground by its angle* with *Relief is layered*, *Where made ground meets grown ground*, and *Themes
and places* with *A building is never the ground it stands on*.

**The prompt was not tuned.** It was written once; one test call on P01 failed only because the judge could not
open the picture folder, and the fix was a permission flag, not a word of the prompt. All numbers below are from
that one prompt, so they are not in-sample in the tuning sense — but there is no held-out set either.

## 5. Results

### Order consistency: the judges barely flip

**Both judges pick the same board in both orders on 90–95% of pairs for the overall question.**

| Question | Opus | Sonnet |
|---|---|---|
| overall | 36/40 (0.90, 95% CI 0.77–0.96) | 38/40 (0.95, 0.83–0.99) |
| small_world | 37/40 (0.93) | 37/40 (0.93) |
| ground_by_angle | 39/40 (0.97) | 36/40 (0.90) |
| made_meets_grown | 32/40 (0.80, 0.65–0.90) | 37/40 (0.93) |
| one_place | 34/40 (0.85) | 36/40 (0.90) |


**Position bias is small.** answer A was chosen 44 of 80 times by Opus and 42 of 80 by Sonnet on the overall
question. On the six good-vs-good pairs the overall choice held across orders in 4 of 6 (Opus) and 5 of 6
(Sonnet); on the four bad-vs-bad pairs in 4 of 4 for both. The flips are where neither board is clearly better:
Stratum against Gypsum Reach, where Opus chose whichever board was shown first, and Sandreach against
Sootcombe, where both judges did.

### Agreement with the record

**On the 30 good-vs-bad pairs the judges choose the board the record calls good in 50 of 60 (Opus) and 51 of 60
(Sonnet) overall judgements.** Counted by pair, 24 (Opus) and 25 (Sonnet) are right in both orders and 4 are
wrong in both.

| Question | Opus, 30 pairs | Sonnet, 30 pairs | Opus, 26 without Haiku slabs | Sonnet, 26 without |
|---|---|---|---|---|
| overall | 50/60 = 0.83 (0.72–0.91) | 51/60 = 0.85 (0.74–0.92) | 42/52 = 0.81 (0.68–0.89) | 43/52 = 0.83 (0.70–0.91) |
| small_world | 50/60 = 0.83 | 48/60 = 0.80 | 42/52 = 0.81 | 40/52 = 0.77 |
| ground_by_angle | 48/60 = 0.80 | 42/60 = 0.70 (0.57–0.80) | 40/52 = 0.77 | 34/52 = 0.65 (0.52–0.77) |
| made_meets_grown | 50/60 = 0.83 | 52/60 = 0.87 | 42/52 = 0.81 | 44/52 = 0.85 |
| one_place | 46/60 = 0.77 | 50/60 = 0.83 | 38/52 = 0.73 | 42/52 = 0.81 |

**The agreement is an easy-pair result.** Split by when the bad board was built (both judges pooled, overall):

| Bad board built | Judgements choosing the good board |
|---|---|
| August 2026 or before (9 bad boards) | 85/92 = 0.92 (0.85–0.96) |
| September–October 2026 (Kilnholt Cut, Mirkholt, Cinderfall) | 16/28 = 0.57 (0.39–0.73) |

Nine of the twelve bad boards never won a single overall judgement; Cinderfall and Kilnholt Cut lost every time,
and Mirkholt won every time (12 of 12). So the later sample is three boards, and the interval spans chance.

### Agreement between the judges

**Opus and Sonnet choose the same board in 78 of 80 overall judgements (0.97, 0.91–0.99).** On the criteria they
agree in 69–72 of 80 (0.86–0.90). Where both judges were order-consistent on a pair, they agreed on the overall
winner in 36 of 36 pairs.

**That is one opinion, not two.** Two judge models agreeing this closely is not two opinions: it is one reading of the
pictures, and errors will be shared.

### The criteria are not separated from the overall answer

**No criterion comes out at chance, but none is judged independently of the overall choice either.**

**The criteria echo the overall answer.** A
criterion's choice equals the same call's overall choice in 70–75 of 80 calls for Opus and 64–77 of 80 for
Sonnet, and all five answers are the same board in 58 of 80 (Opus) and 52 of 80 (Sonnet) calls.

**The weakest is Sonnet's ground-by-angle.** The weakest
criterion is Sonnet's `ground_by_angle` (34 of 52 without the Haiku slabs, interval 0.52–0.77, touching chance);
the strongest is `made_meets_grown` for Sonnet (44 of 52). With overall asked first in the same call, the
criteria mostly echo it, so this pilot cannot say which of the four a judge can see on its own.

### The confident disagreements: four pairs, two boards

**Both judges, in both orders, went against the record on four pairs, and every one involves Mirkholt or Curio
Square.** These are the informative cases.

**Mirkholt beat Sandreach (P17) and Sootcombe (P21), 4 of 4 each, mostly at medium confidence and twice high.**
The author called Mirkholt "not good" and later named "pretty ugly box houses ... diorite", "a little too many
trees" and "uses podzol too much".

**The judges saw a coherent green landscape.** On Sootcombe: "Map A has a calm palette of green
lawns, wooded brown hills and grey stone buildings that reads as a finished map, while Map B's speckled brown,
pink and black ground looks noisy and unfinished" (Opus, high). Against Sandreach: "Map B is a grid
of identical sand-and-grass rectangular slabs set beside two big round grassy islands that look like a separate
build" (Opus, medium).

**The author's faults are at a scale the views do not show.** His objections are at the scale of a house and a block (diorite boxes, podzol
on podzol, tree density); the pictures at this distance show palette and outline, where Mirkholt is calm and
Sootcombe's ash and Sandreach's tiled sand are not. A judge at board scale cannot see the faults the author named,
and the pictures do show real faults in the two "good" boards — so these may be judge blindness, a weak
reference, or both. Sootcombe's verdict is the "good state" one flagged above as weaker.

**Curio Square lost to Cairnmeadow (P29) and Mirkholt (P30), 4 of 4 each.** Curio Square is an arcade
hide-and-seek board; the author's "what I always wanted" was about that. The question asked for "a standard map
that a community would play", and the judges read it as a lobby: "Map A looks like a hub village with a grid of
mismatched plots in the middle of a big empty meadow" (Opus, medium). This is the question and the cross-mode
pairing failing, not the judge: an arcade board should not have been set against standard boards.

## 6. What the pilot says

**It does not support trusting a model look judge yet, and it does support the next step.**

**The judges are a floor, not a calibrated judge.** They are
stable (they rarely flip, and they agree with each other) and they reliably separate an August slab or
plan-shaped board from a finished freeform one. That is a useful floor — a regression check that a new board
does not look like the August ones — but it is not the hard question.

**The hard pairs are where it fails.** On the only hard pairs here, where both
boards are recent, agreement is 16 of 28, and the confident misses are boards whose faults live at a scale the
three views do not show. The reference labels are too few and too uneven to say more; the author's fresh
labels on the same pictures are what a judge has to be calibrated against.

## 7. Ready for rockymine to label

**`pairs.html` is a contact sheet of 48 pairs he can label in a browser, with nothing that names a board or
hints at an answer.** It shows the six pictures of each pair side by side, asks the overall question (and the
four criteria, optionally), keeps his choices in that browser only, and downloads them as
`look-pairs-choices.csv`. It is a local file, not published. `pairs.csv` lists the same 48 pairs with their
picture paths.

**Eight hidden repeats measure his own consistency.** Pairs P01–P40 are the judges' pairs with A and B as in the judges' first order; P41–P48 repeat
eight of them with the sides swapped, shuffled in among the rest, so his own consistency can be measured (and
P15 is a second repeat of P02). Which pair repeats which, and every board's name and recorded verdict, is in
`key.csv` only.

Once his choices exist, the measure is the same script's: agreement of each judge with his labels, per question
and per pair kind, and his own repeat consistency as the ceiling a judge can be expected to reach.

## 8. Limits

- **Sample size.** 30 good-vs-bad pairs on 25 boards, and only three bad boards from after August; every
  interval above is wide, and the late-board result rests on three boards.
- **Verdicts from recollection.** Many verdicts are the author's account of 27 November about boards of
  August and September, or an agent's summary of his notes; several are set- or session-level.
- **Pictures, not play.** Three views at board scale; no eye-level view, no interior, no lighting. Roofed
  boards are invisible to this protocol, and house-scale faults (materials, roofs, block pairs) are too small to
  see. Look was judged; nothing about how a board plays was.
- **The era confound.** Good boards are mostly freeform boards of October and bad boards mostly studio boards
  of August, so "good" and "late" are nearly the same label here.
- **Criteria asked in the same call as overall.** The literature's one-criterion-at-a-time rule was relaxed
  to keep the run at 160 calls, and the criteria echo the overall choice.
- **One judge family.** Opus and Sonnet agree on 97% of overall answers and should be read as one judge.
- **No held-out pairs.** The prompt was not tuned, but nothing was held out either.

## 9. The next, larger step

**Calibrate against the author, on harder pairs, with the camera brought closer.** In order:

1. His labels on these 48 pairs, then 100–200 more with 10–20% repeats, as the literature's rule of thumb asks.
2. Pairs from the same month and mode, so the judge is asked to separate recent boards rather than recognise
   early ones; Mirkholt-like cases (calm palette, faults at house scale) on purpose.
3. A fourth and fifth view at eye level (`render/eye` framing a spawn and a goal), so house- and block-scale
   faults are in the picture; a roof-off or interior view for roofed boards.
4. One criterion per call, in a separate call from overall, to see which criteria a judge can actually separate.
5. A judge from outside this model family, or a judge given the author's own reference boards as anchors, and a
   held-out set the prompt never sees.

## Files

| File | Is |
|---|---|
| `reference-verdicts.csv` | every verdict read: board, verdict, quality, words, speaker, source `file:line`, date, whether the repo is the state judged, whether it was used |
| `pairs.csv` | the 48 pairs for labelling, picture paths only |
| `pairs.html` | the contact sheet with a choice per pair and a CSV download |
| `judgements.csv` | 800 rows: pair, order, judge, question, the two boards as A and B, choice, chosen board, confidence, reason |
| `key.csv` | board id to folder and recorded verdict; pair to boards, kind and expected winner; which pairs repeat |
| `pictures/` | 75 JPEGs, three per board |
| `author-labels.csv` | the author's 43 blind choices: pair, order shown, choice, the interviewer's note and his own words |
| `author-notes-by-picture.csv` | each of his remarks keyed by the neutral picture id and side |
| `author-general-notes.md` | his remarks that are not about one pair |
| `author-labels.md` | his labels against the record and the judges, his consistency, his ranking and his criteria |
| `author-comparison.csv` | per label: his choice, the record's expected winner, the split, and each judge's choice in each order |
| `author-ranking.csv` | per map: wins and losses from his choices, win share and a Bradley–Terry strength, and where it parts from the record |
| `author-notes-by-map.md` | everything he said about each map, in order, with build date, builder and a one-line summary |
| `author-criteria.csv` | the criteria he judges by: pairs decided and mentioned, his words, and what the studio reads of each |

The throwaway scripts — the renderer, the judge runner and the analysis — are in
`/tmp/claude-0/-home-user/5b5a763a-8f02-5e92-a825-a8c273c7b88d/scratchpad/look-pilot/` (`render/render.cs`,
`run_judges.py`, `analyse.py`) and are not committed.
