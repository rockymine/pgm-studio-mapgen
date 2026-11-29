# Getting the vote book into the API: the change that fits the existing code

Written 30 November 2026 from the public source: PGM (`PGMDev/PGM`, `d829943` of 28 November 2026), the plugin that
fills the API (`OvercastCommunity/Dewdrop`, `de630a4`) and the pool configuration (`OvercastCommunity/MapPools`,
`501a2ed`). The API's server, Cobweb, lives at `github.com/OvercastCommunity/Cobweb` (linked from Dewdrop's README) and is
private, so its part is described by what the API and its Java client show. Nothing here was built or run.

**The constraint, from rockymine:** no new plugin and no side files. The data travels the way a match already
travels, and each piece is added where its kind already lives.

## How a match reaches the API today

**PGM raises an event, Dewdrop turns it into a request, Cobweb stores it.** PGM fires `MatchFinishEvent`. In Dewdrop,
`MatchManager` (one of three classes extending `DewdropManager`, beside `MapManager` and `PlayerManager`) listens to
it, has `MatchData.populateNewMatch(match)` build a `CreateMatchDTO`, and hands it to `APIManager.createMatch`, which
calls the generated client (`MatchesApi.matchesControllerCreateMatch`) with retries. Maps go the same way on
`MatchLoadEvent`: `MapManager`, `MapData.populateMap`, `APIManager.upsertMap`, `MapsApi`. The client is the
`cobweb-java-client` artifact, generated from the API's OpenAPI description.

**A vote is the third thing of the same kind.** PGM already raises an event for it, `MatchVoteFinishEvent`. It only
needs the same three steps a match has.

## The change, in three parts

### 1. PGM: let the event carry the poll

**`MatchVoteFinishEvent` knows the winner and nothing else.** It is fired from `MapPoll.finishVote()`, which holds the
whole poll in `votes`, a `Map<MapInfo, Set<UUID>>` of the maps offered and who voted for each. A listener can reach
that today only by casting `PGM.get().getMapOrder()` to `MapPoolManager`, its active pool to `VotingPool`, and reading
`getCurrentPoll().getVotes()` before `popNextMap()` clears it. That works, but it leans on the order of two lines in
another class.

**The event should hand over what the vote was.** One field and one getter, set at its single call site:

```java
// tc.oc.pgm.api.match.event.MatchVoteFinishEvent
private final Map<MapInfo, Set<UUID>> votes;   // the maps offered and the voters of each; empty when no poll ran

public MatchVoteFinishEvent(Match match, @Nullable MapInfo pickedMap, Map<MapInfo, Set<UUID>> votes) { … }
public Map<MapInfo, Set<UUID>> getVotes() { return votes; }

// tc.oc.pgm.rotation.vote.MapPoll#finishVote
match.callEvent(new MatchVoteFinishEvent(match, picked, Collections.unmodifiableMap(votes)));
```

This is additive: nothing else in PGM constructs or reads the event. It is the natural home, because the event is
PGM's public statement that a vote ended, and the options and counts are what a vote is.

### 2. Cobweb: a vote as a resource, beside matches and maps

**A vote cannot ride on the match record.** Dewdrop creates the match on `MatchFinishEvent`; the poll opens five
seconds after that (`poll-delay`) and ends later, so the two are separate requests. A vote is its own record that
points back at the match it followed.

```
POST /api/v2/votes                      CreateMapVoteDTO
GET  /api/v2/votes?mapSlug=&page=&size= the polls a map was offered in, newest first, as matches are listed
GET  /api/v2/maps/{mapSlug}             gains timesOffered and timesPicked

CreateMapVoteDTO {
  createdAt, serverName,                as in CreateMatchDTO
  poolName,                             the PGM pool the poll was drawn from
  matchId,                              the API id of the match the poll followed, when known
  players,                              players in that match when the poll ended
  voters,                               distinct players who voted for anything
  pickedMapSlug,                        the winner
  options: [ { mapSlug, votes } ]       each map offered and the number of players who chose it
}
```

`mapSlug` is what maps already use (`MapData` sends `pgmMap.getId()`), so a vote joins to maps and matches without a
new key. Counts are sent, not player ids: a ranking needs no more, and nothing about a person's votes leaves the
server. The client is then regenerated, which gives Dewdrop a `VotesApi` and the DTO.

### 3. Dewdrop: a fourth manager, written like the other three

```java
// managers/VoteManager.java
public class VoteManager extends DewdropManager implements Listener {

  public VoteManager(Dewdrop plugin, APIManager api) {
    super(plugin, api);
    plugin.getServer().getPluginManager().registerEvents(this, plugin);
  }

  @EventHandler(priority = EventPriority.MONITOR)
  public void onVoteFinish(MatchVoteFinishEvent event) {
    if (event.getVotes().isEmpty()) return;                    // staff set the next map: no poll, no record
    CreateMapVoteDTO request = VoteData.populateNewVote(event);
    Dewdrop.newSharedChain(event.getMatch().getId())           // the match's own chain, so it runs after createMatch
        .async(() -> apiManager.createVote(request))
        .execute();
  }
}
```

`utils/VoteData.populateNewVote` sits beside `MatchData` and `MapData` and fills the DTO from the event;
`APIManager.createVote` is `createMatch` again with `votesApi`; `Dewdrop.onEnable` gets one line,
`this.voteManager = new VoteManager(this, apiManager);`. Using the match's shared chain matters: `createMatch` runs on
the same chain, so by the time the vote is sent the match's API id can be known and set as `matchId`.

## Order of work, and what each step is worth alone

| Step | Who | Alone it gives |
|---|---|---|
| Cobweb endpoint and DTO, client regenerated | the API's developers | nothing yet, but everything else waits on it |
| Dewdrop `VoteManager` | whoever maintains Dewdrop | votes in the API; until PGM changes it reads the poll through `VotingPool.getCurrentPoll()` |
| PGM event carries the votes | a pull request to PGM | Dewdrop's listener loses its casts and its dependence on call order |

**The PGM change is the cleanest part and the least urgent.** Dewdrop can read the poll without it. It is worth
proposing anyway, because any other server running PGM gets the same information from the event.

## What is deliberately left out

- **The weighted count.** Some players' votes count more than once (`MapPoll.countVotes`, private). The plain number
  of players a map got is sent; for what players prefer it is the better number, and the winner is sent as well.
- **A poll that never ran.** Staff setting the next map cancels the poll and fires no event, so no record exists. That
  is the true record of a test evening.
- **PGM's stored score.** The table `maps(id, last_played, last_duration, score)` keeps one current value per map for
  the draw. It is the draw's memory, not a history, and it stays as it is.
- **A side file or a separate plugin.** Ruled out by rockymine: the record goes where matches go.

## What the data is for

**Rank maps from the polls, not from play counts.** Each vote is a small contest among the maps offered. A
Bradley–Terry or Plackett–Luce model over those contests gives every map a strength with an uncertainty, and the draw
favouring some maps does not bias it: how often a map is offered changes how sure the estimate is, not where it
lands. Fit it per pool, or with the number of players as a covariate, since a map can be liked by forty players and
not by eight.

## The same proposal as a page

`page/` holds the builder of a page that sets the existing code beside the proposed code (`build.py`,
`page.tmpl.html`); it was published as an artifact on 30 November 2026.
