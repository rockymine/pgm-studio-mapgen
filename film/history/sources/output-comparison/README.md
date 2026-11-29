# Maps added to the public Overcast map repositories, and boards made with the studio, 1 January 2025 to 28 November 2026

`maps-2025-2026.csv` has one row per map, `maps-2025-2026-monthly.csv` the monthly counts, and `count.py` produces both
(`python3 count.py`; it reads git history only). Dates are UTC. A map is counted once, at the first commit that added its
`map.xml` in CommunityMaps or PublicMaps, or the first commit that added its world under `maps/` in this repository (all
remote branches), or, for a map that exists only in the private repository, at the date of the fitting commit in the
changelog feed.

## What was counted and how

**History depth.** Both public clones have their full history (not shallow): CommunityMaps 4,253 commits from June 2020 to
27 November 2026, PublicMaps 2,078 from January 2022 to 25 November 2026. They are partial clones, so file contents were
fetched on demand; nothing was missing. This repository's history begins on 13 August 2026, so it adds nothing for 2025.

**Moves and re-uploads.** Renames are followed with git's rename detection, so a folder move is one map. Maps with the same
`<name>` are one map, counted at the earliest appearance anywhere: a map re-added after a deletion, moved between the two
repositories, or copied into a second folder is not new. Seven later appearances were dropped on that rule (Keeper,
Friday Night Lights, Tusho CTW, Ravine, Mexico, MissingNo, and the stray `ctw/map.xml` Segment of 9 Jan 2026), because the
same name was already in the repositories before the window or earlier in it. Stray extra `map.xml` files inside one map's folder
(`vauxite/region/`, `bridgid_ii/bridgid_ii/`, `Early Bird/Early Bird/`) are not maps. The "reorganize the slop" move of 24 August
happened in PrivateMaps and is invisible in the public repositories, so it creates no rows. 803 (2.0.1 on 19 October) is a 2024
map and is not in the table. Strikezone is counted on 31 October 2025 (CommunityMaps, deleted again) and not again when it moved
to PublicMaps on 3 November 2026; Rat Revolution on 14 November 2025 (its `tdm` folder), not again when it came back as `ffa` in June 2026.

**Classes.** `person`: no model in the credits of any revision of the map and no studio trace on record. `person_with_studio`:
a person's map where the studio or a model wrote part, as research/12 classes them (Bridgid II, Vauxite, Drastic Change II,
No Blocks Placed, Countryside, Hello World Micro, Capture the Wool CTW, Kuusepuu CTC, the Base maps, Wandering U), plus
Pillars of 29 May 2025: its credit to Claude Sonnet 4 for "intelligence" (the XML) ran from that evening to 13 June 2026 (research/20 §10),
the author's first try at having Claude write an XML, with no studio involved. `model_other`: a model credited from outside
this project, found by searching every revision of every `map.xml` added in the window for grok, gpt, gemini, copilot, claude,
llm, opus, sonnet, haiku, fable, mapgen, "ai", muse and similar in author and contributor credits, then reading each hit: the
eight arcadeboss maps that credit Grok models (Cedar Crossing, Fire on the Mountain, Alligator Charge, Nether Run, Sanctum Veil,
Blocker, Xavier's Mansion, Hot Potato; Hot Potato's credit was added after its first commit) and Reedmere and Copper Wash
(credited to "Muse Spark"). `studio_board`: every world under `maps/` on any remote branch, and the three boards uploaded to
CommunityMaps (Millrace, Viridian, Thornwake), counted once; Millrace's and Viridian's `also_in` names the world here.

**Played.** From the two match files (matched on map name, ignoring case and punctuation; the 2025 "Hello World" is not
Hello World Micro). The files begin on 31 May 2026, so a map added earlier and not in them is `played = unknown`, not `no`:
123 person maps are unknown. For maps added from June onwards `no` is a real answer within what the files hold. Cumulative
played columns of the monthly file therefore jump in June 2026 for older people's maps; they compare only from June.

## Totals

| class | 2025 | 2026 (to 28 Nov) | window | played (yes) |
|---|---|---|---|---|
| person | 166 | 151 | 317 | 184 of 317 (123 unknown) |
| person_with_studio | 1 | 12 | 13 | 13 |
| model_other | 0 | 10 | 10 | 10 |
| studio_board | 0 | 284 | 284 | 46 |
| all | 167 | 457 | 624 | |

**The stricter figure: person maps whose `<created>` year is the year they were added.** 128 of 166 in 2025 and 53 of 151 in 2026.
Of the rest, 23 (2025) and 77 (2026) were created in an earlier year, and 15 and 21 have no `<created>`. "Added in 2026" is not
"made in 2026": the 24 maps of "Move rockymine's maps to PublicMaps" (21 March) and the 6 of "Move several maps by Obelistics" (17 June)
are old maps with `<created>` as early as 2015. The `note` column says "created YYYY, added YYYY" or names the move. Among the other classes,
5 of 12 `person_with_studio` and 8 of 10 `model_other` of 2026 were created in 2026 (the rest have no `<created>`).

**Studio boards.** 284 rows: 282 worlds from `maps/` plus Thornwake and Viridian (first appearance in CommunityMaps) and the
merged Millrace. Within them, 20 are test or probe worlds (`probe_*`, `biome_test*`, `pattern_test`, `map_experiment`), 12 exist only on a branch
other than `origin/main`, 7 were deleted again, and 4 are "reconstructions" of existing maps; the note column marks each. Boards that
share a name (the same board under an old and a new folder name, 12 cases) are one row. September 2026 has the most (131), then August (100) and
October (53). 46 of them were played; the first matches fall on 24 August (6), 4 September (6), 13 September (11), 20 September (7) and 27 September (11), the rest on 12, 25 and 31 August.

**Month by month** (new maps; the running totals and the played columns are in `maps-2025-2026-monthly.csv`):

| month | person | with studio | model other | studio board |
|---|---|---|---|---|
| 2025-01 | 10 | 0 | 0 | 0 |
| 2025-02 | 5 | 0 | 0 | 0 |
| 2025-03 | 3 | 0 | 0 | 0 |
| 2025-04 | 8 | 0 | 0 | 0 |
| 2025-05 | 34 | 1 | 0 | 0 |
| 2025-06 | 39 | 0 | 0 | 0 |
| 2025-07 | 13 | 0 | 0 | 0 |
| 2025-08 | 16 | 0 | 0 | 0 |
| 2025-09 | 9 | 0 | 0 | 0 |
| 2025-10 | 13 | 0 | 0 | 0 |
| 2025-11 | 6 | 0 | 0 | 0 |
| 2025-12 | 10 | 0 | 0 | 0 |
| 2026-01 | 15 | 0 | 0 | 0 |
| 2026-02 | 9 | 0 | 0 | 0 |
| 2026-03 | 32 | 0 | 0 | 0 |
| 2026-04 | 11 | 0 | 0 | 0 |
| 2026-05 | 40 | 0 | 0 | 0 |
| 2026-06 | 18 | 3 | 0 | 0 |
| 2026-07 | 6 | 6 | 0 | 0 |
| 2026-08 | 9 | 2 | 2 | 100 |
| 2026-09 | 2 | 0 | 4 | 131 |
| 2026-10 | 3 | 1 | 1 | 53 |
| 2026-11 | 6 | 0 | 3 | 0 |

## The private repository (inference)

Many model-made maps were uploaded to PrivateMaps on purpose, which cannot be read. Two sources show what went in: the
`#maps-changelog` feed (`sources/maps-changelog/`), which records RuedigerLP's PrivateMaps commits with date and message, and the
match files, since a played map exists on the server. **51 rows rest on this inference:** 8 rows with `source = PrivateMaps (inferred)` and
43 studio boards whose `also_in` carries `PrivateMaps (inferred; commit ...)` (the board has matches and is in neither public repository; the commit named is the
latest RuedigerLP commit before its first match, within 36 hours, and every one found a fit). The boards' `date_added` stays their first commit
in this repository, which is never later than the private commit. The 8 own rows are Base 2-Island, Base 2-Wool and Base 4-Team
(2 July; the only RuedigerLP commit just before the first match carries another map's message, so the fit is by time alone), Wandering U
(6 August, "Wandering U: added"), Reedmere and Copper Wash (27 September, "Muse Spark" credits, zip of 27 September), and
Come Summertime and Come Halloweentime (21 February, "added" by RuedigerLP, played from 1 June; no model on record, so `person`).
Millrace is in CommunityMaps and was in PrivateMaps until 2 September; it carries no private tag. No model-credited arcadeboss map was found that never reached a public repository.
223 other map names in the match files match no map.xml name in any readable repository (Fier, Kraken, Lilypad and the like: community maps and
variants of them); the changelog does not tie them to model work, so they have no rows. **Maps uploaded privately and never played stay invisible, as do boards never committed.**

## What could not be seen

The private repository itself; boards and worlds never committed (research/12 names the author's own ice map, hand-built and never uploaded; Slipway and other
session boards without a `maps/` folder are not counted); matches before 31 May 2026; ranked-server matches that the match API holds but the two files do not; and the
Fireball Jump question: arcadeboss's Fireball Jump (20 November 2026) credits no model and is classed `person`, though the match-log notes list it with the model-made maps.

## Judgement calls that could change the picture

1. A board counts once even when git holds it under two folder names or on two branches; counting every folder would add 12 rows.
2. Test and probe worlds (20) and reconstructions (4) are in `studio_board`; leave them out and the class is 260.
3. Pillars and Kuusepuu CTC are `person_with_studio`, not `model_other`, because the model was used by the author's circle rather than credited by another author.
4. Fireball Jump as above; moving it to `model_other` makes 11.
5. Reedmere and Copper Wash are `model_other` by their "Muse Spark" credit; if they were made through the studio they would be `studio_board`.
6. `played = no` for studio boards means no match in the two files; many were played only in private tests (research/16 §4 lists the evenings).

## Checks

The class totals above equal the CSV rows, and no name, and no (source, path), appears twice (624 rows). Spot checks made by hand with
`git log` on the repositories: Pillars (first commit 29 May 2025, 21:24 +02:00), Cedar Crossing (first commit 9 Aug 23:00 -05:00 = 10 Aug UTC),
Hello World Micro (27 Jul 23:10 UTC), Countryside (15 Oct 02:13 UTC), Vauxite (24 Jun), Fireball Jump (20 Nov UTC), Drastic Change (21 Mar, created 2015),
Portal Bridge (11 May, created 2025-12-22), Hot Potato (15 Nov), Hollowmarch (23 Aug, the first commit adding `maps/opus5-hollowmarch/map.xml`; `--follow`
instead reaches a similar earlier world on 13 Aug, which is why the script does not use `--follow` for boards), and Spinal Vertigo (30 May 2025, created 2016).
