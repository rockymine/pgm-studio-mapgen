# 22 — How a layout is written down: squared paper, Minecraft, shapes, letters

Research for the history film, for the author's thirty-eighth instalment (29 November 2026, `../author-account-2026-11-27.md`
§38, "layouts as text"). Everything below was checked on 29 November 2026.

**What was read.** `/home/user/pgm-studio` at `5df92a35` (2026-11-14), `git log` complete (2,856 commits on all refs):
`tools/seeds/` and `tools/seeds/teaching/` (all 17 plans, `SHOPPING-LIST.md`, `README.md`), `docs/generator/model.md`,
`vocabulary.md`, `rules.md`, `docs/tools/plan.md`, `docs/world-scan/read-backs.md` and `answer-shapes.md`,
`src/PgmStudio.Pgm/Render/PlanBoardAscii.cs`, `src/PgmStudio.Pgm/Shapes/` (`ShapeEmitter`, `CompoundParts`, `CompoundForm`),
`tests/PgmStudio.Pgm.Tests/Shapes/ShapeCatalogTests.cs`, `tools/deriver/figure-check.cs`, and every commit that touched them.
`/home/user/rockymine/pgm-studio-mobile` (3 commits, `examples/`), and in this repository
`film/history/research/09`, `19`, `20`, the early-experiments sources and `sources/july-2026-shapes/`.
Not searched: the chats themselves (no session transcript of 6-14 July is in any of these folders), so what a model said
to the author on those days is read only from the commits it wrote. `rockymine/MinecraftLayoutEditor` and `ctwanalysis`
were searched for "ascii" in commit messages; the hits (a coordinate-system doc, a Windows print fix) are not layouts.

Times. Commit times are author dates; Claude web sessions commit in `+00:00`, rockymine's own commits in `+02:00`.
Figures that were run for this file were produced locally from the head code (`PlanBoardAscii`, `ShapeEmitter`), and are
marked so.

The four data files for the figures are in `../sources/figures/representations/`: `text-notation.json` (eight grids),
`plan-example.json` (Townside), `shapes.json` (eight wool forms with their boxes), `ways.json` (the four ways).

---

## 0. The four statements, against the record

| rockymine's statement (§38) | Record |
|---|---|
| A textual notation, shapes written as a few letters in a grid, helped the agents recognise shapes and build the system that draws them | **Partly.** The notation exists, in three generations, and a generator that builds plans from the grids exists (`449b46b3`, 10 July). That it was what made the agents recognise shapes is not stated in any commit; the commit says the author and the model worked the catalogue out together. The drawing system (plan editor, 2 July) is older than the `t/v/w` grid (10 July), but younger than the earliest o/x grids (26 June) |
| The do's-and-don'ts in the teaching folder came out of describing shapes and their mutations | **Not supported as stated.** The teaching files are drawn plan JSON, none carries a letter grid, and the first (5 July) is five days older than the `t/v/w` catalogue. What the record does support: a text vocabulary of shapes ("tetris", L, U, Z) in use around them from 26 June, and a "knobs" vocabulary for mutations of a shape written on 10-11 July |
| Later only drawn examples were needed, because the model converted them to text itself | **Not found as a commit.** The plan format "helped a great deal" is his account of it and the dates agree (§3); a tool that converts a drawn plan to characters for the model exists from 18 August (`PlanBoardAscii`); no commit shows a model turning his drawings into letters |
| The layout is, or was, converted into a character representation that helps recognise features | **Supported, and still true.** `PlanBoardAscii` (18 Aug) over HTTP (`plan/ascii`), the `?format=text` twins of the picture reads (2 Sept), the `t . w` figures of `model.md` and the gate that classifies them (29 July), and `t/v/w` grids in a test that runs today |

---

## 1. The letter-grid notation

**Letter grids are older than the studio's plan: the first one in the record is Claude's ASCII schematic of two maps, 30 August 2024.**
*Record:* `film/history/sources/early-experiments/claude-links-2026-11-28/artifact_8344cf7b.txt` (added to this repository in
`68230ef1`, 2026-11-28), a published Claude artifact of type text/plain, "ASCII Schematic of CTW Map Layout". *Account:*
the author gave Claude "a picture of 2 maps", asked it to describe the layout, and "after a while" asked for an ASCII
representation (account §31, research 20 §1; the chat is dated 30 August 2024 by its own header). So the record has what
the author describes in the last bullet of §38 about "the model converting drawings to text itself", but in 2024, a
picture of a map turned into a text diagram by a chat model, not in the studio.

```
    B---+   +---P
    |   |   |   |
    |   |   |   |
    | B |   | P |
    |   |   |   |
    |   |   |   |
    +---+---+---+
    |         |
    |    C    |
    |         |
    +---+---+---+
    |   |   |   |
    |   |   |   |
    | V |   | O |
    |   |   |   |
    |   |   |   |
    V---+   +---O
```

Path above; file legend: B, P = blue team's wool rooms, V, O = the other team's, C = central area, `+--` = lanes, blank = void;
"Spawn points are located between each team's wool rooms (not shown)". A map: two outer lanes a side, one cross lane,
a central area. (Row 1 of `text-notation.json`.)

**The first notation the studio itself used was o/x cell grids for polyomino shapes, on 26 June 2026, and it names "tetris".**
*Record:* `11c6466f` (2026-06-26 17:11 UTC, Claude, "docs(sketch): add shape-library plan (S8)"), `docs/contracts/sketch-tool-improvements.md`
§8b: "**Polyomino primitives** ("tetris +") — rectilinear, axis-aligned, defined on a small integer **cell grid**", with
a catalogue of L, U, T, I, a scythe and a line-with-branch. The scythe and the branch carry grids; "`o` = block, `x` = air,
top row first".

```
Scythe            oxoo
                  ooox
Line-with-branch  xoxx
                  oooo
```

Path `docs/contracts/sketch-tool-improvements.md`, commit `11c6466f`; a 10-vertex ring `(0,0)(1,0)(1,1)(2,1)(2,0)(4,0)(4,1)(3,1)(3,2)(0,2)`
is its second form. `6967c490` (20:43 UTC the same day) shipped it as the sketch tool's shape library, "n-gons ... polyominoes
(L/U/T/I-bar/scythe/cross/line-with-branch)". *Account:* "as a Tetris shape, as formed like a certain letter" (§38).
*Record on the word:* "tetris" first appears in the repository in this commit; later in `rules.md` (HB4, "a **Z-tetris**", via
`45fd3ab2`/`c5d1adbd`, 5 July) and a corpus note (`e62bdde8`, 4 July, "the 'tetris' ...").

**On 8 July the letters moved into ids: the leading letters of a piece id are the intended shape.** *Record:* `9aba8456`
(2026-07-08 17:20 UTC), `tools/deriver/lanes/README.md`: "`group` = `<shape><variant>` — leading **letters** are the intended
shape, trailing **digits** the instance (`i1`, `l1`, `z1`, `z2`, `plaza1`)", with classifier `dbe61ab0` (06:39 UTC)
"classify wool-lane SHAPE (I/L/Z/complex)". Already in research 19 §4; stated here because it is a third written notation
(not a grid).

**The `t/v/w` grid is first written on 10 July 2026, 19:08 UTC, in a Claude web session working with the author.** *Record:*
`9d75d05c` (2026-07-10 19:08:45 +00:00, Claude Opus 4.8; message: "composer direction worked out with the author") adds to
`docs/contracts/layout-generation.md`: "written as a character grid: **`t` terrain (walkable), `v` void (empty; a build zone
may later span it), `w` wool**, rows read top to bottom. These are scale-independent *shapes*, not sizes". The catalogue
that commit holds, verbatim (rows separated by `/` in the doc):

```
isolated            vv / wv / vv
straight (I)        tttw / vvvv
side-tuck (I)       tttt / vvvw
corner (L)          tw / vt / tt     tttv / vvtw
flanked             tt / vw / tt
bay / scythe (U)    tttv / tvtw      tttvv / tvttw     ttttv / ttvtw
hole / donut        ttttv / vtvtv / vtttw     ttttv / ttvtv / vtttw     ttttvv / ttvtvv / vttttw
```

`77cdc57b` (19:33 UTC) adds "H / branch" (`ttv / vtw / ttv`, `ttv / vtv / ttw`, `ttvv / vtvv / tttw`, `ttvw / vtvt / tttt`) and a
"plug" (`ttvw / vttt / tttt`). `449b46b3` (19:54 UTC) adds `tools/deriver/shapes-gen.cs`, which turns each grid into a
`*.plan.json` in `tools/deriver/shapes/` (17 fixtures) and classifies it: **"The t/v/w notation stays doc-only (inline mirror
in the generator; no persisted format)"** — the grids exist to make plans from, and the plans are the stored form. That is the
step the author describes ("to build on it the system that can draw these shapes", §38): the grid is read by a program that
makes drawable plans, the same evening. *Record on "agents recognise":* the same day's classifier commit `80aa8b2f` runs
"the four-way skeleton test" over those plans, 16 of 17 fixtures matching their grid's family; the grid is the test's input.
Tests and docs: shapes-gen's result line "16 OK / 0 MISMATCH / 1 W-ambiguous" (`449b46b3`, `shapes/README.md`).

**How the notation changed.**

| Date | Commit | Change |
|---|---|---|
| 2026-06-26 | `11c6466f` | o/x polyomino grids for the sketch shape library |
| 2026-07-10 | `9d75d05c`, `77cdc57b` | `t/v/w` catalogue; H and plug added |
| 2026-07-10/12 | `a8feaf6b`, `d6b5c06e` | the family called U (the two-bar form `tt / vw / tt`) is renamed Clamp; U now means the flush wool on a crossbar, H the wool on a stub |
| 2026-07-14 | `5b5f9448` | the grids move into `ShapeCatalogTests` (inline `t/v/w` literals) |
| 2026-07-17 | `e1d38c19` | room-free compounds P, G, TwoU, DoubleHole emitted (G91) |
| 2026-07-28 | `ed6c6bcc` | `model.md` section rewritten with ASCII figures, still `t/v/w` |
| 2026-07-29 | `dc6f0e43` | figures change to `t` `.` `w` (the void is `.`) and `tools/deriver/figure-check.cs` is added: it parses every labelled figure out of `model.md` and classifies it |

**It is still used.** *Record at `5df92a35`:* `ShapeCatalogTests.Catalog()` holds 18 `t/v/w` grids (`["tttv","tvtw"]` etc.) built
into plans and classified each run; `model.md` §4.1-4.6 holds the `t . w` figures; `tools/deriver/figure-check.cs` is
still in `tools/`. `model.md` §4.1 states the convention: "`t` is a cell the shape occupies, `.` a cell it does not, and
`w` the wool where a figure has one." The Scythe figure at head:

```
Scythe
  tt.w
  .t.t
  .ttt
```

Path `docs/generator/model.md` §4.6, commit `5df92a35`. (Row 7 of `text-notation.json`; `shapes.json` has all eight figures
beside their boxes.) *Where record and account differ:* he says the textual notation "is to be found there too", in the
teaching folder; the teaching folder holds no letter grid (checked: no row of `t`, `v`, `w`, `o`, `x` in any of its 17 files). The
notation is in `docs/generator/` and the tests.

---

## 2. The teaching folder

**The folder opens on 5 July 2026 with two files, and holds seventeen plans and one list at head.** *Record:*
`git log --name-status -- tools/seeds/teaching` (all rockymine, local commits except where noted; each file is a plan JSON drawn
in the studio's plan editor, none a text file except the list):

| Date | Commit | Adds | What it teaches |
|---|---|---|---|
| 2026-07-05 14:34 | `959ce486` | `SHOPPING-LIST.md`, `build-interface-dos-and-donts.plan.json` | the list: "Curated plans that exist **only to inform `rules.md`** — do's and don'ts"; the plan: build-zone interface, dock vs overlap, connector readability and fit (BZ6-BZ9); rot_180, 24 pieces |
| 2026-07-05 19:11 | `45fd3ab2` | `frontline-dos-and-donts-rot-180-mirror.plan.json` (later `mirror-mid-examples`), `buffer-demo.plan.json` (deleted next commit) | frontlines: wide vs double, grid stepping stones, a single wide frontline the build zone docks to; the buffer piece (an orange hatch marking reserved empty space) |
| 2026-07-05 20:12 | `c5d1adbd` | `rot-90-mid-example-1` to `-8`, rename to `mirror-mid-examples` | four-team mids fanned about the origin: grid with a central hole, window frame, plus, large central void (CT10, CT11); the mirror set (52 pieces, 14 buffers) encodes HB4, FR6, FR7, MD6, CT8-CT11, BZ10 |
| 2026-07-14 | `a4ff7147` | six: `crammed-frontline-single-band`, `crammed-frontline-double-band`, `overstretched-middle-void`, `double-band-middle-void-no-steps`, `double-frontline-pocket-mid-rotation-stone`, `double-frontline-pocket-mid-internal-crossing` | "an escalation the author built (crammed single band -> double band -> over-stretched middle void -> the three resolutions)"; calibrates the rotation term `uncrossed-middle-void` (CT9) |
| 2026-08-01 | `e4675595` | `build-region-examples.plan.json` | five build-zone regions and the redstone outline they export (G155, ST5) |

Later commits only edit them in place (`f7b8cb82`, `e8ba04ec`, `fe769a82`: heights and build ceiling). The rules that cite them
(`rules.md` lines 266-270 HB4, 464-470 CT10, 505 BZ6-9, 731 ST5) name the plan and the example inside it ("mirror-mid `ex-11`").
`README.md` at head: "**`teaching/` demonstrates structures rather than maps.** Seventeen plans built to show one thing each".
Research 19 §4 already states the 5 July opening and the plan-format-before-folder order; new here are the per-file
subjects and the other seven files. *Not found:* the teaching sets as descriptions in words; their subject is stated in their
commit messages and in rules.md, not in text beside the plan.

---

## 3. From text to drawn examples

**Drawn examples are older than the `t/v/w` letters, not later.** *Record:* the plan editor page is `990f13aa` (2026-07-02
23:05 UTC, "G18: plan editor page - canvas, palette, inspector, import/export"; design `860d0c74`, same day). The first plans
that are "author-drawn in the plan editor" are `c6c8575b` (2026-07-03 16:29 UTC, `isolated-spawn`), `3b0c6ad4` (18:29, two
four-team plans "(author)"), `5baac53e` (21:57, four more "author plans"). The teaching folder (5 July) is made of such plans.
The `t/v/w` grid arrives on 10 July, after them. The order the record gives is: o/x grids in the sketch tool (26 June) ->
plan editor and drawn plans (2-5 July) -> `t/v/w` catalogue made into plans by a program (10 July). *Account (§38):* text first,
then the system that draws, then only drawn examples. The dates agree with the middle of that and with "at some point he
worked only with examples he had drawn" (the seeds, teaching sets, tablet sketches of 8 July and the mobile editor of 9 July
are all drawn); they do not show the letters preceding the editor.

**The model reads and writes plan JSON, and the reverse direction (plan to characters) is tooling the studio gave it.**
*Record:* `edb7900e` (2026-08-18 23:49 +02:00, rockymine with Opus 5): "`PlanBoardAscii` draws the board as characters: a plan
is a list of rectangles and most of what goes wrong is a relation between two of them, which a render of the built world
cannot show and a grid shows at a glance." `77f93767` (23:58): "useless to the one reader it was written for: an agent driving
the studio over the API. `GET /api/map/{slug}/plan/ascii` answers it as text/plain". `2388a562` (2026-08-22): "POST /plan/ascii
puts it beside" the other reads, "the only read a caller with no image viewer can act on"; its message says the driver next door carries `tools/board.py`, "a 94-line reimplementation of this renderer", and the test now asserts
the posted grid equals the stored one "so the copy has nothing left to answer"; `pgm-studio-mapgen` first committed `tools/board.py` in `d1df2512` (2026-08-18 11:40 UTC). So by 18 August the agents
in the mapgen repository were already reading boards as text before the studio route existed.
*Record on tracing:* `ced41d86` (2026-08-10 02:29 +02:00, rockymine) "kanto, townside, outback and sanctum_wasser are traced by
hand into `tools/seeds/traced/`": a model-and-author conversion of real maps into plan JSON, whose examples read as boxes.
*Not found:* a commit or document in which a model turns one of his drawn plans into a letter grid. Whether it did so in a chat on
those days is not in the record I could read.

---

## 4. The character representation of a layout today

**Three text forms of a layout exist today: the plan grid, the `?format=text` twins of the world reads, and the figures with their gate.**

- **The plan grid.** `PlanBoardAscii.Render` (`edb7900e`, 2026-08-18), `GET /api/map/{slug}/plan/ascii` (`77f93767`, 18 Aug),
  `GET /api/plans/{id}/ascii`, `POST /plan/ascii` (`2388a562`, 22 Aug, test: the posted grid is character-for-character the stored one).
  A letter per piece, `+` build zone, `~` water lane, `o` enclosed void, markers over terrain; the key sits under the grid.
- **The `?format=text` twins.** `4170546b` (2026-09-02) section text and transects, `8fe4a1e1` (2026-09-02) heightmap as text and
  a slope grid, `a59cfb28` "a text twin a read can declare"; `read-backs.md` (WS6, `8b0c24b3`, 2026-08-22) and `answer-shapes.md`
  (`0df4a373`, 2026-09-02): `render/section`, `render/heightmap`, `slopes`, `transect`, `walk`, `themes/census`, `sketch/dressing`
  answer text on `?format=text`; `column`, `plan/ascii`, `plan/flow` answer only text. `answer-shapes.md`: "A character in a grid is
  compared with the character beside it. A shade in a picture is estimated."
- **The figures and the gate.** `model.md` §4 figures (above), checked by `tools/deriver/figure-check.cs` (`dc6f0e43`, 2026-07-29), which in its own
  header says three figures were wrong when first run and none could be caught by eye.

One real output, produced locally for this file at `5df92a35` by `PlanBoardAscii.Render` over `tools/seeds/traced/townside.plan.json`
(both teams, rot_180; the top half; the full 60 rows are in `text-notation.json`, last example):

```
      |     -1         0         1     |
      | 543210987654321012345678901234 |
  -30 |          WWW                   |
  -29 |          WWW                   |
  -28 |          W¤W                   |
  -27 |          WWW                   |
  -26 |          WWW                   |
  -25 |          KKK                   |
  -24 |          KKK                   |
  -23 |          KKK                   |
  -22 |          NNNHHHHMMFFF          |
  -21 |          NNNHHHHMMFFF          |
  -20 |          NNNHHHHMMFFF          |
  -19 |          NNNooooooFFF          |
  -18 |          NNNooooooFFF          |
  -17 |          GGGooooooFFF          |
  -16 |          GGGJJJJJJFFF          |
  -15 |          GGGJJJJJJFFF      DDD |
  -14 |          GGGJJJJJJFFF      DiD |
  -13 |                EEEEEE      DDD |
  -12 |                EEEEEE      DDD |
  -11 |                EEEEEE      DDD |
  -10 |          AAAAAAAAAAAALLLLLLDDD |
   -9 |          AAAAAAAAAAAALLLLLLDDD |
   -8 |          AAAAAAAAAAAALLLLLLDDD |
   -7 |          BBBooooooCCC      DDD |
   -6 |          BBBooooooCCC      SSS |
   -5 |          +++ooooooCCC      S@S |
   -4 |          +++ooooooCCC      SSS |
   -3 |          +++oooooo+++          |
   -2 |          +++oooooo+++          |
   -1 |          +++oooooo+++          |
    0 |          +++oooooo+++          |
    1 |          +++oooooo+++          |
```

Key lines of the render: `A piece (piece)  B piece-2  C piece-3  D piece-4  E piece-5  F piece-6  G piece-7  H piece-8
J piece-9  K piece-10  L piece-11  M piece-12  N piece-13  S spawn (spawn)  W wool (wool-room)  i iron  ¤ wool`. Spawn `S`
at right (rows -6 to -4); its rot_180 copy is at left in rows 3 to 5, below the excerpt, and the second wool room `W` at rows 25 to 29. The
top wool room is `W` in rows -30 to -26.

---

## 5. The shape catalogue

**At head the wool-approach forms are I, L, Z, Scythe, Clamp, U, H and Donut; Plug, Isolated and the early "flanked" no longer are forms.**
*Record:* `CompoundForm` is `{ I, L, Z, Scythe, Clamp, U, H, Donut, E, P, G, DoubleHole, TwoU }`
(`src/PgmStudio.Pgm/Shapes/CompoundForm.cs`); `ShapeEmitter.Families` lists the eight that end in a room; `model.md` §4.5: the wool menu is
"I · L · Z · U · H · Donut · Clamp" (the Scythe is left off the menu because its bay seals into the forbidden hole, WL8), hub
menu I, L, U, Donut, P, Double-hole, G; spawn I, L; front line I, L, U. "Isolated" is a classification answered `none`, not a form. The names, with
the first commit that wrote them, from `git log -S`:

| Name | First written as a wool shape | Note |
|---|---|---|
| Scythe | 2026-06-26, `11c6466f` (a polyomino of the sketch library); as an approach 2026-07-10, `9d75d05c` ("bay / scythe") | "scythe reads its fold, not a bbox bay" `4fc3db22`, 16 July |
| I, L, Z | 2026-07-08, `dbe61ab0` (lane shape I/L/Z/complex); "Z-tetris" 2026-07-05 in rules | grids 10 July |
| Isolated, Donut | 2026-07-10, `9d75d05c` ("isolated", "hole / donut") | |
| U | 2026-07-10, `a8feaf6b` as the flanked two-bar family; present meaning 2026-07-12, `d6b5c06e` | |
| H | 2026-07-10, `77cdc57b` ("H / branch"); split from U 2026-07-12, `d6b5c06e` | "H/Pinwheel/Trident" in `77b47472` (20 June) is a sketch lane archetype, a different thing |
| Plug | 2026-07-10, `77cdc57b` ("plug / body") | corrected 11 July in `a567b69f` ("the plug is just a room"); no longer in `src/` at head |
| Clamp | 2026-07-12, `d6b5c06e` ("rename the bridge to Clamp") | the same shape had been U |
| P, G, DoubleHole, TwoU | 2026-07-17, `e1d38c19` (G91) | room-free hub forms |
| E | first search hit in `docs/generator`: 2026-07-27, `3686ad38`; one list of forms with E in it: 2026-10-14, `aff234b8` (G298, merges `ShapeFamily` into `CompoundForm`) | spine plus three arms |
| names `Compound`, `CompoundForm`, `ApproachShape` | 2026-10-14, `9127debc` (G294) | before: ShapeBody, Compound, EmittedShape |

(The author wrote the first name "Scythe" on 8 July on the tablet sketches, which research 19 §2 covers; the commit
record shows the name 12 days earlier, in a library of polyominoes, not as a wool lane.)

**The boxes (parts) the forms are built from were named on 11 July 2026, and they are emitted already labelled.**
*Record:* `a567b69f` (2026-07-11 11:54 UTC, "the piece vocabulary — families as templates of role-typed segments") writes
entry, run, bar, leg, room, with `entry-` / `room-` qualified (entry-run, room-run, entry-bar, room-bar); the template table
at head (`model.md` §4.6, `CompoundParts.Template`):

| Form | Template |
|---|---|
| I | entry · room |
| L | entry · run · room |
| Z | entry · bar · room-run · room |
| Scythe | entry · entry-run · bar · room-run · room |
| Clamp | entry · entry · room |
| U | bar · entry · entry · room |
| H | bar · entry · entry · room-run · room |
| Donut | entry-bar · leg · leg · entry · room-bar · room |

Plug's template in `a567b69f` was `room` alone. `CompoundParts.cs` holds the constants (`EntryRun = "entry-run"`, `RoomRun`,
`EntryBar`, `RoomBar`). *Record on the plan boxes:* `boxes` in a plan JSON (spawn, hub, frontline, wool, mid) are a different, older-looking
idea: the typed partition from `9d75d05c` (10 July), carried in plan JSON as annotation only since `40433997` (2026-07-25, G126,
`docs/tools/plan.md` "Boxes"). Its Townside example is `plan-example.json`.

`shapes.json` lays the eight forms out as the emitter draws them at the smallest lane (2 cells), beside the `model.md` figure
rows; the box coordinates are the output of `ShapeEmitter.Emit(family, MinBox, laneWidth 2)` run for this file, not copied from a doc,
and they agree with the figures (for the Scythe: entry 2x2, entry-run 2x4, bar 6x2, room-run 2x2, room 2x2 in an 8x6 box).

---

## 6. What the data files hold, and what was not found

- `text-notation.json`: eight letter-grid examples across 2024-2026 with path, commit, date (Claude ASCII schematic, o/x scythe, o/x
  branch, t/v/w scythe, donut, H, `t . w` Scythe at head, the Townside board as characters).
- `plan-example.json`: Townside, traced by hand (`ced41d86`, 10 August 2026), rot_180, 5 blocks a cell: spawn, frontline, mid and wool boxes
  plus its 17 pieces. It is **not** a teaching or mobile example: of those, no plan states a spawn, a hub, a frontline, a mid and a wool approach
  as boxes (the mobile `isolated-spawn`, `four-team-wool-two-sided`, `mirror-big-board` and the teaching plans have no `boxes`). Townside has four of
  the five (no hub box). Alternative with a hub box and two wools but no mid: `tools/seeds/shifted-frontline-spanning-dock.plan.json` (`e2b48cef`, 25 July).
- `shapes.json`: I, L, Z, Scythe, Clamp, U, H, Donut with emitted boxes.
- `ways.json`: squared paper (2 July 2026, `base-map-squared-paper-drawing.jpg`); Townside Mini built in Minecraft (30 August 2024; its
  picture, not the wool-and-stone mini layouts of the ChatGPT chat, which are not among the files); the plan; the text.
- **Not found:** a commit that shows a model converting a drawn plan to letters; any letter grid in the teaching folder; the wool-and-stone mini-layout
  pictures (Oaken Meadow, Last Overcastian, Columbia); the Claude chat of 30 August 2024 itself (only its artifact and two pictures);
  any `t/v/w` text in a message from the author (all appearances are in commits by Claude sessions, the first "worked out with the author").
