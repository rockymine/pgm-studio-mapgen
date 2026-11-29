# API samples, 29 November 2026

Trimmed responses of `https://api.oc.tc/api/v2/`, read once on 29 November 2026 (23:12 to 23:20 UTC), for research `24`.
Player names, UUIDs and Discord ids are removed; the `user` object of every participation is dropped and `userUuid`
is removed from the stats. Nothing else is changed except the trim marked `_trimmed` and `participations_total`.

| File | Request |
|---|---|
| `maps-page1-size5.json` | `/maps/?page=1&size=5` |
| `map-millrace.json`, `map-viridian.json`, `map-abandoned_zoo.json` | `/maps/{mapSlug}`: two studio boards (both `deleted: true`) and a long-standing map |
| `matches-page1-size3.json` | `/matches/?page=1&size=3` (one live ranked, one cancelled ranked, one ended casual match) |
| `match-detail-casual-2026-11-29.json` | `/matches/8c5a15`, a recent casual match on `server-2` |
| `match-detail-test-evening-2026-07-02.json` | `/matches/8d8d57`, Base 2-Wool at the test evening of 2 July 2026 |
| `match-detail-ranked-bolt-01.json` | `/matches/2ebc40`, a ranked match, where `oldRating`, `newRating` and `party` are filled |

In none of the four match details does the key `pool` appear: the server sends no `pool` key at all.
