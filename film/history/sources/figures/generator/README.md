# Commits to the composer, per week

`composer-commits-by-week.csv` has one row per ISO week (Monday, UTC, author date) from 29 June to 23 November 2026, zero
weeks included; `composer_commits.py` writes it from `/home/user/pgm-studio`, all branches, each commit once, merge commits
left out. The research note `../../../research/23-why-the-generator-stopped.md` uses it.

**Columns.** `composer_code_commits`: commits touching `src/PgmStudio.Pgm/Compose/`, `src/PgmStudio.Pgm/Shapes/` or
`src/PgmStudio.Domain/LayoutRules.cs` (208 in all). `fingerprint_rerecords`: commits that re-record
`tools/compose/composer-fingerprints.json`, the file that holds the boards the composer makes for 120 fixed requests; a commit
there is a commit that changed what the composer makes (24 in all). 
`studio_commits_non_merge`: every non-merge commit in the repository that week (2,384 in the weeks shown; 2,690 since the first commit of 12 June), for scale.

**Limits.** A commit that changes composer behaviour without moving a fingerprint, or touches the composer through a path
outside the three above (the API endpoint, the client's generator page, the docs), is not in `composer_code_commits`. Paths
are the current ones; the composer has lived under `src/PgmStudio.Pgm/Compose/` since its first commit.
