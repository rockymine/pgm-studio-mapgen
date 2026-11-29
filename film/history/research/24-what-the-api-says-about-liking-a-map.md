# 24 — What the server's API says about whether players like a map

Research for the history, written 29 November 2026. Subject: rockymine's question whether the Overcast Community
match API can show that players like a map, given that outside events the server has no fixed rotation: after each
match a vote book opens with four or five maps, every player votes, and the map with the most votes is played next.
Times are UTC.

**What was read.** The OpenAPI description at `https://api.oc.tc/api/v2/openapi.json/` in full (every schema, every
path); twelve live responses on 29 November, one at a time, a second apart: `/maps/?page=1&size=5`,
`/maps/millrace`, `/maps/viridian`, `/maps/abandoned_zoo`, `/matches/?page=1&size=3`, `/matches/?page=1&size=100&status=ENDED`,
and `/matches/{id}` for `8c5a15` (casual, that evening), `8d8d57` (Base 2-Wool, the test evening of 2 July, research `16` §1),
`a43804`, `2ebc40` and `df3175` (ranked, `bolt-01`). Trimmed copies, with the `user` objects removed, are in
`../sources/api-samples/`. The server software: PGM at commit `d829943` (28 November 2026), the rotation code under
`core/src/main/java/tc/oc/pgm/rotation/`, and two public repositories of the server's organisation, `OvercastCommunity/MapPools`
(`501a2ed`, the pool configuration) and `OvercastCommunity/Dewdrop` (the plugin that sends matches to the API). Already
measured here: `../sources/figures/durations/` and `../sources/output-comparison/README.md`.

**The short answer.** The API holds nothing about votes, polls, options offered, pools of a map or map ratings; PGM
does keep, on the server, one number per map that is a vote result, and that number is not on the API. §1 is the
API, §2 the vote in PGM, §3 what can be measured now, §4 what to ask for, §5 what that allows.

## 1. What the API holds

**Of a map the API holds six facts and no opinion.** `PGMMapDTO` has `mapSlug`, `name`, `teamCount`, `playerCount`,
`uniform`, `image`, `deleted` and `mapTags`. `playerCount` is the map's total player capacity; `mapTags` is the gamemode
(`CTW`, `DTM`, `CONQ`, `TDM`, `CTF`, `KOTF` among the five maps read; `millrace` is `["DTM"]`, `viridian` `["CTW"]`);
`deleted` says the map is no longer on the server (both studio boards read, `millrace` and `viridian`, are `true`, and so is
`base_2wool`). The map embedded in a match carries no `mapTags`. `GET /maps/` takes `mapTag`, `page` and `size` (at most 100)
and answers a bare array, so there is no total and no play count; the "how often a map was played" has to be counted from
matches.

**Of a match the API holds who, where, when and who won.** `MatchDTO` has `matchId`, `map`, `serverName`, `series`
(`BasicSeriesDTO`: `seriesId`, `name`, `service` of `CASUAL`, `RANKED`, `TM`, `PUG` or `DRAFT`, `format`, `startedAt`,
`endedAt`), `status` (`CREATED`, `LOADED`, `CANCELLED`, `STARTED`, `ENDED`), `lobbyId`, `createdAt`, `startedAt`, `endedAt`,
`teams`, `winnerTeam`, `winnerUser`, `participations` and `pool`. A team is `teamId`, `name`, `mmr`, `score`, `color` and,
in the detail, its `participations`. The top-level `participations` array was empty in all four details read; the
participations sit inside `teams[]`.

**A participation holds time played and objective statistics, not join and leave times.** `ParticipationDTO`:
`participationId`, `teamId`, `user`, `duration`, `primary`, `oldRating`, `newRating`, `party`, `deafenPenalty`, `stats`.
`duration` is in milliseconds (192,674 for a 193-second match). `StatsDTO` holds `kills`, `deaths`, `assists`, `killstreak`,
`damageDealt`, `damageDealtBow`, `damageReceived`, `damageReceivedBow`, `arrowsHit`, `arrowsShot`, `wools`, `woolsTouched`,
`monuments`, `cores`, `flags`, `flagsPicked`, `score`. Nothing in it says when a player arrived or left, or whether
they left of their own accord.

**There is a field called `pool`, and it is not a map pool in the PGM sense and was empty everywhere it was read.**
`MatchDTO.pool` is a `PoolDTO` of `poolId`, `players`, `startTime`, `endTime` and `maps` (a list of `PGMMapDTO`). The
description gives no meaning. It was absent from all four match details (two casual, two ranked), and `BasicMatchDTO`, which
the match list returns, has no such field. It is the only field that could one day carry "the maps this match was chosen
among", and nothing read shows that it does.

**The "ratings" are ranked-play skill ratings and say nothing about maps.** `GET /users/{…}/ratings/{seriesId}` answers
`ProfileRatingDTO` (`oldRating`, `newRating`, `endedAt`), `RankingDTO` has `seriesId`, `rating`, `rank`, and the ranked
leaderboard rows carry `rank`, `rating`. On a ranked match `oldRating`, `newRating` and `party` of a participation are
filled (1265 to 1244 for one player on `2ebc40`); on a casual match they are `null`. A team's `mmr` is the ranked team rating
(about 2,000 on a ranked match, 0 on the casual ones). The other routes (`battlepass/missions`, `punishments`,
`leaderboards`, `oauth`) have no bearing.

**One more field could say how many players were online: `SessionDTO`.** It has `userUuid`, `serverName`, `startTime`, `endTime`
and comes only inside a user's `ProfileDTO` (`session`), one user at a time. It was not fetched.

**The API's match record is written after the fact by a plugin, which explains what is in it.** `Dewdrop`'s
`MatchManager.onMatchFinish(MatchFinishEvent)` builds a `CreateMatchDTO` in `MatchData.populateNewMatch`, sets `createdAt`
and `endedAt` both to the moment of sending and `startedAt` to that moment minus `pgmMatch.getDuration()` (the records
agree: on `8c5a15`, `createdAt` 23:02:14.939 and `endedAt` 23:02:15). Each participation's `duration` is
`PlayerStats.getTimePlayed().toMillis()`, and `primary` is set where `StatsMatchModule.getPrimaryTeam(uuid, false)` equals
the team. Nothing is sent that Dewdrop does not read from the match, and it never reads the vote: the word `Poll`, `Vote`
or `Rating` appears in none of its classes. The server side of the API (`Cobweb`, the `tc.oc.occ.cobweb` client Dewdrop
imports) is not public (a clone was refused for want of a sign-in), so the database behind it was not read.

## 2. How the vote works in PGM

**The vote lives in `VotingPool`, one per pool of `type: voted`, and the poll is a `MapPoll`.** In `MapPools`'s
`map-pools.yml` 13 pools are `voted` and one (`nostalgia`) is `ordered`; the named ones are `default` (dynamic, the everyday
pool, about 500 map names), `avicus`, `tspvp`, `fun`, `sns`, `funky-friday` and `tnt-tuesday` (event pools), `warwars`, `classic`,
`rage`, `gs`, `micro-battles` and `touchdown`. `VotingPool.matchEnded(Match)` schedules, after `poll-delay` (default 5 s), `new
MapPoll(match, mapPicker.getMaps(match.getMap(), manager.getVoteOptions(), mapScores))`, and does nothing if
`manager.getOverriderMap() != null` (a map was set next by staff) or `RestartManager.isQueued()`. A staff `setnext`
therefore means no poll at all: `VotingPool.setNextMap` also cancels a poll that is running.

**The options are drawn by weighted lottery, five at a time, without repeats.** `MapVotePicker.MAX_VOTE_OPTIONS` is 5 and the
pool's `vote-options` sets the count. `getMaps(prevMap, options, scores)` starts from the maps staff added to the next vote
(`VotePoolOptions`, commands `vote add`, `vote remove`, `vote mode`, permission `Permissions.SETNEXT`: in the mode where
`replace` is false and at least `MIN_CUSTOM_VOTE_OPTIONS` (2) maps were added, `shouldOverride()` makes the staff's maps
the whole vote), then fills the remaining slots one by one with `getMap(previousMaps, mapScores)`, a lottery over
cumulative weights in which the previous map and maps already chosen have weight 0.

**A map's chance of being offered depends on its past votes.** The weight, `MapVotePicker.getWeight`, is 0 if the map is
the previous or an already chosen one, if its score is at or under `score.min-for-vote` (3 per cent in the pool file), or
if `VoteData.isOnCooldown`; otherwise it is the pool's `modifier` formula times the map's configured weight. The formula
reads `score`, `same_gamemode` (others of the same gamemode already in this vote), `mapsize`, `players`, `participants`,
`observers` and `play_minutes`; the code's fallback is `pow(score, 2)`, and the `default` pool's starts
`pow(score, 2) * bound(1 - (0.4 * same_gamemode), 0.4, 1) * …` and then compares `mapsize` with the number of active
players. So an offer is more likely for a map that voters liked and that fits the number of people online.

**The score is the share of voters who voted for the map the last time it was offered.** After a poll,
`VotingPool.updateScores` sets, for each option, `constants.afterVoteScore(votes.size() / voters)`, where `voters` is the
number of distinct players who voted for anything, clamped to `min-after-vote` (1 per cent) and `max-after-vote` (50 per cent
in the pool file). A player may vote for several maps (`MapPoll.toggleVote` adds or removes a `UUID` in each map's set),
so the shares of one poll add up to more than 1. A map that is not voted at all drops to the minimum; a poll with no voter
changes nothing.

**Scores move on their own and are cut when a map is played.** At every match end the pool's `tickScores` moves each map's
score toward `score.default` (35 per cent) by `decay` (1 per cent) from above or `rise` (0.15 per cent) from below
(`VoteConstants.tickScore`; the method is called both in `matchEnded` and in `unloadPool`). When a map has been played,
`VoteData.onMatchEnd` sets its score to `after-playing`, in the `default` pool `bound(play_minutes - 30, 0, 60) * -0.01`,
that is 0 for a match of 30 minutes or less and down to -0.6. At a rise of 0.0015 a tick, a map at 0 needs 20 ticks to pass
the 3 per cent threshold. The `cooldown` block (`min-length` 45, `minutes-per-day` 15 in the `default` pool) additionally keeps a
map that was played for long out of votes for `lastMinutes × 86,400 s / minutes-per-day`, which for a 45-minute match is three
days. A map played often is therefore offered less just after it was played, whatever its votes.

**The winner is the map with the most weighted votes.** `MapPoll.finishVote()` takes `getMostVotedMap()`, a maximum over
`countVotes`, which weights each voter by `calcVoteMultiplier`: 1, or 2 to `Config.getMaxExtraVotes()` for holders of the
permission `pgm.vote.extra` (`Permissions.EXTRA_VOTE`, with a `.N` suffix) when `allowExtraVotes()` is on. `finishVote()`
runs when the pool is asked for its next map (`popNextMap`), announces the winner and fires `MatchVoteFinishEvent(match,
pickedMap)`.

**Events and what is stored.** Two events exist: `MatchPlayerVoteEvent(player, map, add)` on every toggle (package
`tc.oc.pgm.rotation.vote.events`), and `MatchVoteFinishEvent(match, pickedMap)` (package `tc.oc.pgm.api.match.event`). No event
is fired when a poll opens (`new MapPoll` in `VotingPool.matchEnded`), and `MatchVoteFinishEvent` carries the winner but
neither the options nor the counts. `MapPoolAdjustEvent(oldPool, newPool, match, forced, sender, timeLimit, matchLimit)` is
fired when staff or the server change the active pool, which is how a forced event rotation shows. The only stored data is
per map: with `score.persist: true`, `SQLDatastore` keeps a table `maps (id, last_played, last_duration, score)`, written
with `REPLACE INTO maps`, one row per map, the previous value overwritten. There is no table of polls, options or votes, and
`CacheDatastore` keeps nothing after a restart. The `VoteData` comment says of the score map "Eventually should be persisted
elsewhere".

**The "Rate the map we just played" poll is not in PGM or in Dewdrop.** A search of the PGM tree and of Dewdrop for `rate the
map` and `rating` found no such poll, and the scale of 1 to 4 (research `16` §1) is not in `MapPoll`, whose votes are
yes-or-no per map. It is evidently a server-side plugin that was not found among the organisation's public repositories (the
search listed 22, among them `MapPools`, `Dewdrop`, `Idly`, `Database`, `Environment`; a code search for the phrase returned
nothing). Whether its answers are stored, and where, is not known.

## 3. What can be measured now, without the votes

**Plays of a map against the others of its mode and pool.** Count `status == ENDED` matches by `map.mapSlug`, within
`map.mapTags` (from `/maps/{mapSlug}`) and `series.service == CASUAL`, from the paginated `/matches/` (newest first, 100 a page;
research `16` §4 reads all 480 pages that way). Weakness: it counts what was played, not what was offered, and a play is the
product of three things, the chance of being offered (which rises with the last score and with fit to the number of players
online, §2), a vote, and whether staff set it. A map that won a vote and a map that was set next count the same.

**Players at the start and the end of a match.** The number of participations in `teams[].participations` is everyone who was on
a team at some time; those with `primary: true` are distinct players (44 of 45 on the casual match read, 26 of 28 on the Base
2-Wool match). The players present at the end can only be estimated as those whose `duration` is close to `endedAt - startedAt`:
33 of 44 on the casual match and 15 of 26 on Base 2-Wool had 90 per cent or more of the match length. Weakness: `duration` is a
total, with no time stamp, so a late joiner and an early leaver look alike; three participations on each match have a
`duration` of 0. Every match needs one `/matches/{id}` request, and there is no bulk list of participations.

**Whether players leave during a map.** The same field, as a share of match length per participant. Weakness: as above, and for
a match as short as 193 or 226 seconds the share mostly measures who was online when it began.

**Players who stay for the next map.** `participations[].user.userUuid` is the same across matches, so the overlap between a
match and the next one on the same server (ordered by `startedAt`) can be computed on the ids without keeping names. Weakness:
staying says as much about the next vote and the hour as about the map just played, and each match costs a request.

**Match duration against the mode's usual.** `endedAt - startedAt` per match; `../sources/figures/durations/` has the medians
(ctw 299 s for studio boards, 156 s for people's maps; dtm/dtc 356 s against 211 s). Weakness: it follows the number of players
(median 44 against 8) and the way a match ended, not liking; and the studio boards' matches were mostly played at four
evenings (49 of 63).

**Whether a map is replayed.** Consecutive matches of one `mapSlug` on one `serverName`. Weakness: in a voted pool
`prevMap` has weight 0, so a straight repeat in an ordinary rotation can only come from staff or from a second pool; it
records the staff's wish, not the players'.

**Whether a map is still on the server.** `deleted` of `/maps/{mapSlug}`. Weakness: it is a decision by the server's
maintainers (the two studio boards read are deleted), and the reason is not in the record.

**The first measure that comes close to liking is none of these.** The score of §2 is, but it is not on the API.

## 4. What to ask the developers for

**A log of finished polls, one row each,** written when `MapPoll.finishVote()` returns, with these fields.

| Field | Source in PGM |
|---|---|
| time the poll opened and closed | `new MapPoll` in `VotingPool.matchEnded`; `finishVote()` |
| server and pool name | `serverName` as Dewdrop sends it; `MapPool.getName()` of the pool |
| maps offered, in book order | `MapPoll.getVotes().keySet()` (a `LinkedHashMap`), as `MapInfo.getId()` |
| votes each received, both the number of voters and the weighted count | `MapPoll.getVotes()` values (sets of `UUID`); `countVotes` is private and would have to be exposed |
| winner | `MatchVoteFinishEvent.getPickedMap()` |
| number of distinct voters, and of players and observers online | `votes.values()` distinct; `match.getParticipants()`, `match.getObservers()` |
| whether the options were set by staff | `VotePoolOptions.getCustomVoteMaps()` non-empty and `shouldOverride()` |
| whether no poll ran because a map was set next | `manager.getOverriderMap() != null` in `matchEnded` |
| whether the pool was forced | `MapPoolAdjustEvent.forced`, `timeLimit`, `matchLimit` |

**The hook is already there.** A listener on `MatchVoteFinishEvent` runs before `VotingPool.popNextMap` clears the poll
(`currentPoll = null` comes after `finishVote()`), so `VotingPool.getCurrentPoll().getVotes()` is still readable inside it
(read from the order of the code, not run). The opening of a poll has no event; a logger would have to read the options from
`getCurrentPoll()` there, or PGM would need a new event.

**Optionally, per map, a running count of "offered / won", and the stored `score`** with its time, so that the number the server
already keeps (§2) can be read without waiting for a log to accumulate.

**If the "Rate the map we just played" poll is a feature of the server, its result per match** (match id, number of
voters, count per answer of 1 to 4) is the direct measure of liking, which the offer-and-win log is an indirect one.

**On the API this is one new route and two optional fields.** `GET /matches/{matchId}/poll` (the options, votes and winner of
the poll that followed that match) and, in `PGMMapDTO`, `timesOffered` and `timesWon`. The `pool` field of `MatchDTO` already
has `maps` and a time range and could carry the offered maps if its meaning is that. Player ids are not needed in any of it.

## 5. What that would allow

**The simplest fair measure is the win rate when offered.** For a map, the number of polls it won divided by the number it was in,
with a Wilson interval at 95 per cent for small counts (a map offered 6 times and won once is 17 per cent with an interval of
about 3 to 56 per cent, which says nothing yet). Five options make 20 per cent the plain baseline; the number of voters per
option, divided by all voters, is a finer measure, and it is what the server's own score is made of. The win rate depends on the
company a map keeps in the book; a choice model fitted over all polls (each poll a contest among its options) removes that, and
is the second step, not the first.

**Play counts alone mislead for the studio boards in three ways.** A board set by hand at a test evening (research `15` §2,
`16` §1: "Base 2-Wool is set next, without a vote") is played with no poll, so its plays are unrelated to liking. A board
that staff added to a vote with `vote add` is offered with certainty instead of by the lottery. And after a board has been
played its score is set to 0 or lower (§2), so a board that was played at all is kept out of the next votes for at least 20
ticks, which makes a count of later plays smaller the longer the board was played. Of the 63 studio-board matches, 49 fall
on four days and most boards were played once (46 distinct maps): the numbers are too small for any of the measures in §3 to
separate a liked board from an unliked one, and an offer-and-win log, filled by ordinary evenings, is what would.
