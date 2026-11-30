# 25 — The logger: `pgmlogger`, what it records, and what the record says of its approval

Research for the history film, written 30 November 2026 to answer the author's fortieth instalment ("the PGM logger is
a repository of his own, and it does not yet appear by name in the text", `../author-account-2026-11-27.md`). Read: the
whole of the clone `/home/user/rockymine/pgmlogger` (`github.com/rockymine/pgmlogger`, 29 commits on one branch, none
shallow, 10 Java files of 1,663 lines, three resource files, no README, no tags, no docs folder), every commit diff
that changes how a player is identified, and, for the comparison, research `15`, `16`, `17`, `18`, the chart
description `../sources/early-experiments/2026-ctw-match-activity.md` and the author's account. Dates are author dates
in the commit's own timezone. The plugin was read, not run: no match file written by it was available, so everything
below about what a file holds is what the code writes, not what a file was seen to hold.

## 1. What the plugin is

**`PGMLogger` is a Bukkit plugin for the SportPaper/PGM server that writes one Parquet file per capture-the-wool match.**
`src/main/resources/plugin.yml`: name `PGMLogger`, `main: com.github.rockymine.pgmlogger.PGMLogger`, `depend: PGM`,
description "Logs player positions and events for CTW map analysis", `author: rockymine`, a command `/pgmlogger
<toggle|status|reload> [feature]` (alias `/plog`) for holders of `pgmlogger.admin` (default: operators).
`build.gradle.kts` compiles against `app.ashcon:sportpaper:1.8.8-R0.1-SNAPSHOT` and `tc.oc.pgm:core:0.16-SNAPSHOT`
(repository `repo.pgm.fyi/snapshots`) and bundles `parquet-floor` and `okhttp`.

**It records only capture-the-wool matches.** `PGMEventListener.onMatchStart` returns unless the match has a
`WoolMatchModule`; a destroy or other match gets no file. Position samples cover only players who are participating
and alive (`PositionTracker.samplePlayer`, with the dead-player rule added by `fe36147`).

## 2. What exactly it records

**Eight event types, one sparse row each.** `model/EventType.java`: `MATCH_START`, `MATCH_END`, `SPAWN`, `KILL`,
`DEATH`, `POSITION`, `WOOL_TOUCH`, `WOOL_CAPTURE`; the ordinal is what the file stores. `model/MatchEvent.java` gives
the schema: `timestamp` (seconds since the match start, int), `event_type` (uint8), and optional `player_id`, `x`, `y`,
`z`, `held_item`, `inventory_count`, `victim_id`, `wool_id`. All are integers.

| Event | Written when | Fields beyond timestamp and type |
|---|---|---|
| `POSITION` | every 100 ticks (5 s; `sampling.interval-ticks` in `config.yml`), per participating living player, only if the block position changed since the last sample | player id, x y z (whole blocks), held item (the item's `Material` ordinal), inventory count (items in inventory plus armour) |
| `SPAWN` | `ParticipantSpawnEvent` | player id, x y z of the spawn |
| `DEATH` | `MatchPlayerDeathEvent` | victim's id, victim's x y z |
| `KILL` | the same event, when a killer exists | killer's id, killer's x y z, killer's held item and inventory count, `victim_id` |
| `WOOL_TOUCH` | `GoalTouchEvent`, first touch in a life, `MonumentWool` goals only | player id, player's x y z, wool colour as `DyeColor` ordinal |
| `WOOL_CAPTURE` | `PlayerWoolPlaceEvent` | player id, the placed block's x y z, wool colour ordinal |
| `MATCH_START`, `MATCH_END` | start (timestamp 0) and finish | none |

**What it does not store, by the code: a name, a UUID, an IP address, chat, or the team.** The map name and the PGM
match id are used to name the file and the Discord message (§5) and are not columns. Which team a player is on is not
a column either.

**Players are identified by an integer, never a name or UUID, in the current code.** `PositionTracker.getPlayerId`
maps the player's UUID, in memory and per match, to an id: a player whose UUID is on the list in
`permitted-players.yml` gets a fixed negative id (`PlayerIds.permittedIdForIndex`: `-1 - index in the list`), anyone
else gets the next number from a counter starting at 0, assigned in order of first appearance in that match. The UUID
is not written. Consequences, from the code: a non-listed player's id is a different number in every match and cannot
be followed from one file to the next; a listed player's id is the same in every file, and the ids are decoded by the
list, which is in the public repository (`src/main/resources/permitted-players.yml`: ten UUIDs with the names as
comments, among them rockymine, Ruediger_LP and eight others). Positions, held items and the sequence of events can
of course identify a person to someone who knows the match; the file does not name them.

**The class comment says the opposite of the code.** `PositionTracker`'s javadoc still reads "Players are identified
by name if they appear in the permitted players list, otherwise they receive an anonymous numeric identifier" and
`PermittedPlayers`' "permission to use their real name in logs", a description that was true of the first versions
(§3) and not of the code since `1a94c6d`. The file header of `permitted-players.yml` says the same ("Players who have
given permission to use their real names ... Players not in this list will be anonymized (shown as numbers)").

## 3. History, commit by commit

29 commits between 9 December 2025 and 25 January 2026, 21 by `michael <michael.g186@live.de>` and 8 by `applenick
<applenick@users.noreply.github.com>` (all 8 carry a `Signed-off-by` line). The first author's address is the `live.de`
identity research `18` treats as the author's, the same-account question left open there; `rockymine` is the
repository's owner and the plugin's `author`. Research `15` records Applenick forking the plugin for a side-server test
on 2 January (§4).

| Date | Commit | What changed |
|---|---|---|
| 9 Dec 2025 | `84e9d2f` | "set up pgmlogger plugin": package `com.example.pgmlogger`, Parquet output, string event types; the player id is the **name** if the UUID is on the permitted list, else an anonymous number; the killer's **real name** is written for a death |
| 9 Dec | `53f8f5e` | `.gitignore` |
| 10 Dec | `2037940` | "update data types": numeric event types (`EventType`), `killer_id` stored as the player's **UUID string**, per-map name |
| 10 Dec | `8d03fbc` | "replace UUID with String for player names": player and killer ids become the permitted name or an anonymous number again |
| 11 Dec | `809f0ad`, `a51333b`, `6ec9511` | killer and map-name tracking removed; unused code removed |
| 12 Dec | `911d6c3` | javadoc |
| 12 Dec | `1a94c6d` | "store all players with integers": `player_id` becomes INT32; the permitted file becomes a list of UUIDs, ids negative by position |
| 12 Dec | `d288b8a`, `84b3d47`, `ad34452`, `f1afd9d` | PGM from a Maven repository; the YAML dependency removed; package renamed to `com.github.rockymine`; integer annotations |
| 13 Dec | `fe36147` | no position samples for dead players |
| 1 Jan 2026 | `30ad71c`, `8022ff4`, `4b69e0f`, `b81377e` | (applenick) formatting, `config.yml` (interval, toggles), packages, asynchronous writer, stop logging after a write failure |
| 2 Jan | `2dcbda7` | (applenick) match logging extracted into `MatchLoggingService` |
| 10 Jan | `34abf7d` | `Pgmlogger` renamed `PGMLogger` |
| 11 Jan | `ee26615` | `KILL` event added |
| 18 Jan | `cc881f9`, `2913534`, `8b61ddc` | (applenick) thread-safe tracker; configurable output path; optional **Discord webhook** that posts a summary and the Parquet file at match end (02:48 UTC-8, 11:48 UTC) |
| 25 Jan | `d4960bc`, `164aacf`, `7f6a371` | killer's held item and inventory count; `victim_id` column; one timestamp per death |
| 25 Jan | `0c91c74`, `ef0ad03` | version 1.0.0 to **1.1.0** (`plugin.yml`, then `build.gradle.kts`; 00:43 CET) |

**The versions are two: 1.0.0 (the first commit's) and 1.1.0 (25 January 2026).** There are no tags or releases in the
clone. The last commit is `ef0ad03`, 25 January 2026 00:43 +01:00; nothing follows it.

## 4. How the data is written and what it needs from PGM

**Files go to `<output.path>/<map slug>/<yyyy-MM-dd_HH-mm-ss>_<match id>.parquet`.** `MatchLoggingService.onMatchStart`:
the map's name lower-cased with spaces turned to underscores, one folder a map, the server's local time and the PGM
match id in the file name; `output.path` defaults to `data` under the plugin's data folder and may be absolute. A
single daemon thread drains a queue into `parquet-floor` (`MatchEventWriter`); on a write error the logger stops and
drops events. The research `18` account of CTWAnalysis shows file names of the same shape (`match_logs/2026-01-24_09-26-48_3.parquet`).

**From PGM it needs:** `MatchStartEvent` and `MatchFinishEvent` (to open and close a file), `WoolMatchModule` (to
recognise a wool match), `ParticipantSpawnEvent`, `MatchPlayerDeathEvent` (victim and killer), `GoalTouchEvent` with
`MonumentWool`, `PlayerWoolPlaceEvent`, and `PGM.get().getMatchManager()` and `MatchPlayer.isParticipating()/isDead()`
for the position sampler. All handlers run at `EventPriority.MONITOR`.

## 5. Consent, approval and privacy in the repository

**The repository has no README, licence, privacy text or note about approval; the only statements on consent are in
the code and the resource file.** The mechanism: `permitted-players.yml` is headed "Players who have given permission
to use their real names", and the code's only use of the list is to fix an id. By the design in the comments, the
anonymisation applies to everyone not on the list, but the logging itself applies to everyone: a player on the server
is recorded whether or not they are on the list, and there is no opt-out, no in-game notice and no command for a
player. The operator command only toggles `positions`, `deaths`, `spawns` and `wool` globally.

**The listed players are the ones the file can name.** The list in the repository holds ten UUIDs at the last commit,
nine of them present in the first commit (with names) and rockymine's added on 10 December (`2037940`). Whether those ten
gave permission in any way beyond being listed is not in the repository.

**Two things the code does that a reader of the privacy comment might not expect.** The first version (9 December,
`84e9d2f`) wrote the real name of a killer, listed or not; `2037940` (10 December) wrote the player and killer as UUID
strings; `8d03fbc`, the same day, put the permitted name or an anonymous number in their place, and `1a94c6d` (12
December) made every id an integer. None of the early states is known to have run on a server (§7). The Discord
webhook (from 18 January) sends the whole Parquet file, plus map name, match id, duration and size, to any URL put in
`webhook.url`; the default is empty.

## 6. Against what is already on record

| Point | Record in the history | The plugin's repository | Reading |
|---|---|---|---|
| Name and place | Research `18`: `github.com/rockymine/pgmlogger` is named in CTWAnalysis' `docs/analysis_overview.md` from 7 March 2026 (`cfbfd53`); the repository was not cloned | exists, public, 29 commits | the 7 March mention is later than every commit: the code was finished on 25 January |
| First logs | Research `18`: file names dated 24 January 2026 in CTWAnalysis' first README | first commit with a working Parquet writer 9 December 2025; the `victim_id` column came on 25 January 00:43 | consistent: the README's column list (research `18`) has no `victim_id` and could describe files written before that commit; not proved |
| First match in the chart | `2026-ctw-match-activity.md`: first day Sunday 18 January 2026, six matches; last 8 March | the webhook and configurable-path commits of that Sunday run 00:11 to 02:48 UTC-8 (08:11 to 11:48 UTC) | the first charted day is the day the applenick commits land; the repository cannot say which build wrote that day's files, or whether logging ran before it |
| Last logged match | the chart's last day 8 March; research `17` §6: "the logging itself ended in March 2026"; research `15`: 22 March 2026, "Plugin aktuell nicht mehr auf dem Server" | no commit after 25 January | the plugin changed no further after the data began to accumulate in earnest, and left the server some two weeks after the chart's last day, by his own message |
| 2,452 matches processed | research `18`: `DATABASE_SUMMARY.md` of 9 March | | not checkable here; the repository holds no data |
| Fork for a side server | research `15`: 2 January, Applenick forks and changes the plugin for a test on a side server | `2dcbda7` of 2 January and seven other commits are by `applenick`, signed off, in this history | the work is in the history of this repository; the repository does not say whether it was on a fork first or a side server |
| "Kind of controversial" | research `16` §3: rockymine, 2 July 2026: "this PGM logging plugin that was kind of controversial a little bit" | nothing | the controversy is not recorded in the repository |
| "Offspring" | research `17` §6: to an administrator, 29 May: the studio is "an offspring from the logging experiment" | | |
| Author's account | eighteenth instalment: a logger plugin was written to track wool captures and movement, about 4,000 games; fortieth: the logger "reached into private data" and "was waved through all the same" | | the repository agrees on the content (positions, wool events, deaths); its numbers do not settle the games count |

## 7. When it ran, and who approved it

**What the record shows.** Code from 9 December 2025; match files dated 24 January 2026 and a chart whose first logged
match is 18 January; 689 logged matches on 2 February and 3,000 on 8 and 14 March by rockymine's own messages (research
`15`); the last charted match 8 March; "Plugin aktuell nicht mehr auf dem Server" on 22 March (research `15`); the
logging ended in March (research `17`); Applenick, in the plugin's own history, from 1 January. That a match logger
ran on the community server in that time is therefore on record, from his own messages, not from the plugin.

**What the record does not show.** On which server or servers it ran; the date it was first installed there; who
approved it, whether anyone did beforehand, and in what form; whether players were told; whether the ten listed
players were asked, and how; who removed it on or before 22 March and why; what exactly was "controversial" and who
objected. The author's own statement in the fortieth instalment is that the logger "reached into private data" and "was
waved through all the same", which is his account of the approval and which no document here corroborates or dates.
A question for the author, if he is asked again: who waved it through, when, and where this is written down.

## 8. Where the text names the logger without its name

For an editor. Line numbers at commit `b6cc8edd`.

| File and line | Wording | Note |
|---|---|---|
| `HISTORY.md:417` | "a match-logging plugin" (9 December, "claude hat gut gearbeitet") | name here |
| `HISTORY.md:426-427` | "the logging ran through the weeks without a commit. The plugin's own repository was not read." | the second sentence is no longer true after this file |
| `HISTORY.md:432` | "the logger recorded who captured a wool when" | name here |
| `HISTORY.md:437` | quote "this PGM logging plugin that was kind of controversial" | a quotation: name beside, not inside |
| `HISTORY.md:1392` | table row "the logging plugin praised on 9 December" | |
| `HISTORY.md:1422-1423` | "The logging: whether the author's local data holds more ... the plugin's repository was not read." | the repository has been read; the data question stays |
| `STORY.md:69` | "Claude wrote a plugin that logged matches" | |
| `STORY.md:75` | "A logging plugin recorded the community's matches" | first mention in chapter 3, the natural place for the name |
| `STORY.md:77` | "the plugin recorded about 2,450 ... the plugin had been a little controversial" | |
| `STORY.md:629` | "How many games the logging plugin recorded" | |

The same wording is in `story/ch-03.md:3`, `story/ch-03.md:5` and `story/ch-18.md:19`, from which `STORY.md` appears to
be assembled, and in `timeline.md:75`, `78`, `93`, `interview-questions.md:13-14`, `README.md` and `research/15`.
`research/18`'s limit ("not cloned", lines 12 and 67-69) is superseded by this file.
