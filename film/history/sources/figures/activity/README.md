# Commits per week, seven repositories

**What this is.** `commits-by-week.csv` (`week_start`, `repo`, `commits`; only weeks with a commit) and
`commits-by-week-wide.csv` (one column per repository plus `total`, every week from 22 September 2025 to the week of
23 November 2026, zero weeks included, 62 rows). `commits_by_week.py` writes both; it reads only git history.

**Method.** A week is the ISO week, labelled by its Monday, in UTC. A commit is dated by its **author date** (it does not
move when a commit is rebased or merged), and counted once per repository however many branches hold it. Merge commits are
counted (they are commits); nothing after 28 November 2026 exists in any of the repositories.

**Clone depth.** None of the seven clones was shallow (`git rev-parse --is-shallow-repository` answered `false` for each),
so no deepening was needed. `git fetch origin` was run in all seven before counting and brought nothing new.

| Repository | Refs counted | Commits | First week | Last week |
|---|---|---|---|---|
| `CTW-Layout-Generator` | `--all` | 5 | 2025-09-22 | 2025-09-29 |
| `MinecraftLayoutEditor` | `--all` | 135 | 2025-10-06 | 2026-07-27 |
| `ctwanalysis` | `--all` | 773 | 2026-01-26 | 2026-08-03 |
| `pgm-map-studio` | `--all` | 166 | 2026-05-25 | 2026-06-08 |
| `pgm-studio` | every remote branch (`refs/remotes`) | 2,856 | 2026-06-08 | 2026-11-23 |
| `pgm-studio-mapgen` | every remote branch except `origin/mappies-film` | 1,076 | 2026-08-10 | 2026-11-23 |
| `pgm-studio-mobile` | `--all` | 3 | 2026-07-06 | 2026-07-06 |
| **all** | | **5,014** | | |

**The documentation branch is excluded.** `pgm-studio-mapgen` holds 1,205 commits over all refs; 129 are on
`mappies-film` only and are left out, so a commit that is also on another branch is still counted.

**Judgement calls.** (1) Author date, not committer date. (2) `pgm-studio` was counted over remote branches only, which
here is the same 2,856 commits as `--all`. (3) A commit near midnight falls in the week its UTC time says: `pgm-map-studio`'s first commit is
31 May 2026, 22:01 +02:00, a Sunday, so it is in the week of 25 May.

**What the files show.** Busiest week: **10 August 2026, 440 commits** (380 in `pgm-studio`, 60 in `pgm-studio-mapgen`); then
5 October (371) and 28 September (351). The quietest stretch is **20 December 2025 (19:25 UTC) to 31 January 2026 (22:55 UTC): no commit in any
repository for 42 days**; the wide file shows it as five zero weeks, 22 December to 19 January, and a week of 26 January with
a commit only on the Saturday.
Other zero weeks: 24 Nov, 1 Dec and 8 Dec 2025; 30 Mar, 27 Apr and 4 May 2026; and 16 November 2026, the week after the
generator freeze. The median week has 47 commits.

## Supplement: the logger

`pgmlogger-by-week.csv` adds rockymine's match logger (`rockymine/pgmlogger`, read on 30 November 2026 after the
author named it): every commit on any branch once, by the Monday of its week in UTC, counted by committer date. The
reading page's chart of work by week adds these to the match-analysis group, which makes eight repositories.
