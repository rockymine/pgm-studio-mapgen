# Which model built each studio board

**What this is.** `boards-by-model.csv`: one row for each of the 284 `studio_board` rows of
`../../output-comparison/maps-2025-2026.csv`, with the model that built it, the source that says so, whether the board was
played on the public servers and its match count (from that table, which counts both match files). `summary.csv` totals them
per model. `boards_by_model.py` produces both from the record; it infers nothing from a board's look.

**Columns.** `name`, `path`, `date_added`, `model` (as the record names it, with "Claude" put in front; a record that says
only "Sonnet" stays "Claude Sonnet (version not stated)"), `basis` (the source, with line or commit), `played`, `matches`;
and four more: `kind` (`board`, `test or probe world` for the 20 probe, biome-test, pattern-test and map-experiment worlds,
`reconstruction` for the four Thunder worlds), `certainty` (`stated`, `stated (trailer)`, `stated (family only)`, `inferred`,
`unknown`), `board_slug` and `note`.

**Order of evidence, first hit wins.** (1) The Author or Model cell of the board's row in a `BOARDS-BUILT.md` table, matched by
world folder, spec slug or source folder through `maps/INDEX.md`. (2) A hand-entered ruling where the record states the model in
prose (the ten pgmvox trial boards, from `analysis/freeform-vs-studio/agent-reports/pgmvox-trial-{opus,sonnet}.md`; Thornwake;
Viridian; Ashen Quarry; ClayClay Redux). (3) The heading of a `BOARDS-BUILT.md` section that names the board and a model.
(4) A model named in the board's own `map.xml` credit. (5) A spec folder named for the model (`opus5-...`, the unwritten slugs of
`BOARDS-BUILT.md`). (6) The `Co-Authored-By` trailer of the earliest commit whose subject names the board. A commit that
adds many boards (the move to `maps/<mode>/<name>/` of 10 October, the checkpoint commits) is never used: its trailer names the
session that committed, not the model that built each board.

**Totals** (284 boards, 46 played, 63 matches): Claude Opus 5 135 boards, 29 played, 44 matches; Claude Opus 5.5 52, 11, 11; Claude
Sonnet (version not stated) 15; Claude Opus (version not stated) 10; Claude Haiku (version not stated) 9; Claude Sonnet 5 9;
Claude Sonnet 5.5 8; Claude Haiku 4.5 6; Claude Fable 5.1 6; Claude Fable (version not stated) 4; Claude Sonnet 4.5 4; Grok 3;
**unknown 23**, of which 20 are test or probe worlds and 3 are boards (`maps/koth/islets`, `maps/dtcm/rimefire`,
`maps/dtcm/rimeglow_rift`). Excluding test, probe and reconstruction worlds the total is 260 boards and 45 played.

**Judgement calls.** (1) "Opus" and "Sonnet" with no version, as `BOARDS-BUILT.md` writes them for the runs of 14 August, are kept
apart from "Opus 5" and "Sonnet 5". (2) The ten pgmvox trial boards are family only: research `03` open question 5 says the commits
carry the orchestrator's Opus 5.5 trailer and the world says "Claude (pgmvox trial)"; the version of the building session is not
recorded. (3) Thornwake is `inferred`: research `03` says eleven of the first fifteen are Opus 5; the fourteen listed in
`BOARDS-BUILT.md` hold ten, so the missing one is the eleventh. (4) `fellmoor_common` and `cutwater`: `BOARDS-BUILT.md` says
Sonnet 4.5, the `map.xml` credit says Sonnet 5; the table is followed and the row's `note` says so. (5) The three Grok boards are
the ones `BOARDS-BUILT.md` names for the blind Grok run. (6) The six "blind entries" of 16 October share one commit whose trailer
is Opus 5.5 while their credits name three different models, so the two with credit "Claude (pgmvox)" stay unknown. (7) Boards
the author finished by hand (for example Millrace, Mossgill) are listed under the model that made the first board; the hand
work is in the credit, not in this column.
