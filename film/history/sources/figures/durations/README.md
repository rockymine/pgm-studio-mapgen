# Match durations, by map class and game mode

**Files.** `matches.csv`: all 42,260 matches of the two source files (41,872 from the `#match-status` log, 388 only in the
match API), no match twice (the files share no `match_id`). `summary.csv`: the comparison. `summary-by-source.csv`: the same split
by which file the match came from. `summary-30plus-players.csv`: the comparison again for matches with 30 or more participants.
`matches.py` writes all four.

**Columns of `matches.csv`.** `date` and `start_utc` (the match's start: `posted_utc` in the log, `started_utc` in the API), `match_id`,
`source`, `map`, `gamemode` (`ctw`, `dtm/dtc`, `other`, or `unknown`), `gamemode_basis`, `gamemode_detail`, `duration_seconds`
(the log's `length`; the API's `ended_utc` minus `started_utc`), `participants`, `class`.

**Class.** Joined by map name (case and punctuation ignored) from `../../output-comparison/maps-2025-2026.csv`: 7,149 matches of
`person` maps, 109 `person_with_studio`, 67 `model_other`, 63 `studio_board`. Every other map is `person_older` (34,872 matches),
an older map of people not in the 2025-2026 table. One exception: a "Bastion" of 26 November is `person_older`, because the table
says a later match of that name is not the deleted studio board of that name.

**Game mode.** For a map in the table, from its `gamemode` cell: exactly `ctw` is `ctw`; only `dtm`, `dtc` or `dtcm` is `dtm/dtc`;
anything else, including the 22 boards that carry both objectives (`ctw+dtm`), is `other` with the cell kept in `gamemode_detail`.
For `person_older` maps the table has no row, so the mode is the folder the map sits in in `OvercastCommunity/CommunityMaps` or
`PublicMaps` (`ctw/` is `ctw`, `dtcm/` is `dtm/dtc`, every other folder is `other`), found by the map's `<name>` or folder name;
failing that, a `CTW`, `DTM`, `DTC` or `DTCM` word in the name (111 matches); failing that `unknown` (4,458 matches). `unknown` is
outside the three modes asked for and has its own rows in `summary.csv`.

**Method.** Duration percentiles use linear interpolation between ranks. The comparison is restricted to matches from
1 June 2026 on (UTC), which removes 44 matches of 31 May; the groups are *studio boards* (`studio_board`), *other model maps*
(`model_other`) and *people's maps* (`person` + `person_with_studio` + `person_older`).

**Result** (seconds, median / quartiles, matches, distinct maps):

| Mode | Group | Matches | Maps | Median | Q1 | Q3 | P10 | P90 | Max | Median players |
|---|---|---|---|---|---|---|---|---|---|---|
| ctw | studio boards | 25 | 18 | 299 | 213 | 427 | 183 | 615 | 665 | 44 |
| ctw | people's maps | 14,965 | 274 | 156 | 80 | 301 | 51 | 546 | 23,334 | 8 |
| dtm/dtc | studio boards | 34 | 25 | 356 | 171 | 545 | 115 | 743 | 947 | 39 |
| dtm/dtc | people's maps | 7,317 | 226 | 211 | 103 | 441 | 58 | 861 | 7,473 | 12 |

With 30 or more participants (`summary-30plus-players.csv`) the order reverses: ctw studio 389 s (19 matches) against people's 545 s
(1,372); dtm/dtc studio 411 s (26) against people's 666.5 s (800).

**Why the comparison is not fair.** (1) The studio boards were mostly played at test evenings with a median of 44 players against 8
for an ordinary match; larger lobbies make longer matches, and the 30-plus rows show it. (2) The evenings were staged: "the evenings
were run as a server event, and matches in the event rotation were apparently not counted" (research `15` §2), the author believes
"the first two test evenings had the maps set by hand; at some point they changed to a rotation" (account, 27 November), and on the
first recording "Base 2-Wool is set next, without a vote" (research `16` §1). Nothing in research `15` or `16` states a fixed time
limit or forced early cycles, but a hand-set or rotated map is played without the vote that ends an ordinary map's time, and the
record does not say whether any match was ended early. (3) 25 and 34 matches are few; most studio boards were played once.
(4) `participants` is not one measure: the log's bot count and the API's distinct players differ (research `16` §4: "Compare counts
within one source only"). (5) 4,794 of the 42,086 matches of people's maps from 1 June (11 per cent; 442 of them ten seconds or less) last under a minute, against 1 of
the 63 studio-board matches; those short matches pull people's medians down.
(6) Mode for older maps rests on the folder they sit in, not on a read of each map.
