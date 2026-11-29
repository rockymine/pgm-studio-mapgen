# A minimal way to get at the vote book

Written 30 November 2026 from the public source: PGM (`PGMDev/PGM`, `d829943` of 28 November 2026), the plugin that
sends matches to the API (`OvercastCommunity/Dewdrop`, `de630a4`) and the pool configuration
(`OvercastCommunity/MapPools`, `501a2ed`). Nothing here was run on a server.

## Where the code is

**The API's server is not public.** Its code is called Cobweb; what can be read is its Java client, which Dewdrop
uses (`tc.oc.occ.cobweb`, the `cobweb-java-client` dependency in Dewdrop's `pom.xml`).

**What fills the API is public.** Dewdrop is a small plugin on the game server. It listens to PGM's
`MatchFinishEvent`, builds a `CreateMatchDTO` from the match (`utils/MatchData.java`) and posts it
(`managers/MatchManager.java`, `api/APIManager.java`). It sends each map on `MatchLoadEvent`
(`managers/MapManager.java`), with `pgmMap.getId()` as the `mapSlug`. It reads nothing about votes.

**The vote is in PGM itself,** under `core/src/main/java/tc/oc/pgm/rotation/`: `pools/VotingPool.java` (the pool, its
scores, `getCurrentPoll()`), `vote/MapPoll.java` (one poll: the maps offered and who voted for each, `getVotes()`),
`vote/MapVotePicker.java` (the weighted draw of the options) and `vote/VoteData.java` (a map's score and cooldown).

## The smallest thing that works

**One listener that writes one line a poll to a file.** No change to PGM, to the API or to its database. PGM already
fires `MatchVoteFinishEvent` when a poll ends, from `MapPoll.finishVote()`, and at that moment the poll is still held by
the pool: `VotingPool.popNextMap()` calls `finishVote()` first and sets `currentPoll = null` afterwards. So a listener
can read the whole poll, the five maps and the set of voters behind each, through two public methods.

```java
// In Dewdrop (it already depends on PGM and knows the server's name), or as a plugin of its own.
public class VoteLogManager implements Listener {
  private final Path file;  // e.g. plugins/Dewdrop/votes.jsonl

  @EventHandler(priority = EventPriority.MONITOR)
  public void onVoteFinish(MatchVoteFinishEvent event) {
    if (!(PGM.get().getMapOrder() instanceof MapPoolManager manager)) return;
    if (!(manager.getActiveMapPool() instanceof VotingPool pool)) return;
    MapPoll poll = pool.getCurrentPoll();
    if (poll == null) return;

    Map<MapInfo, Set<UUID>> votes = poll.getVotes();
    long voters = votes.values().stream().flatMap(Set::stream).distinct().count();

    JsonObject line = new JsonObject();
    line.addProperty("time", Instant.now().toString());
    line.addProperty("server", AppData.getServerName());
    line.addProperty("pool", pool.getName());
    line.addProperty("after_match", event.getMatch().getId());        // the match that just ended
    line.addProperty("after_map", event.getMatch().getMap().getId());
    line.addProperty("players", event.getMatch().getPlayers().size());
    line.addProperty("voters", voters);
    line.addProperty("picked", event.getPickedMap() == null ? null : event.getPickedMap().getId());
    JsonObject options = new JsonObject();                            // map id -> number of players who voted for it
    votes.forEach((map, who) -> options.addProperty(map.getId(), who.size()));
    line.add("options", options);

    Bukkit.getScheduler().runTaskAsynchronously(plugin, () -> append(file, line.toString()));
  }
}
```

**What a line holds.** The time, the server and pool, the match and map it followed, how many players were there, how
many of them voted, the maps offered with the number of players who chose each, and the winner. Map ids are the ones
the API already uses as `mapSlug`, so the file joins to the API's matches by map and time. No player ids are written;
the counts are enough for a ranking.

**What it does not hold, and why that is acceptable at first.** The weighted count that actually decides the winner
(`MapPoll.countVotes` is private; some players' votes count more than once) is not written, only the plain number of
players a map got. For judging what players prefer the plain number is the better one. A poll cancelled by staff
(`setnext`) fires no event and leaves no line, which is the honest record: no vote took place.

## What it costs and what comes after

**It is about forty lines and one file on the server.** Someone with access to the server's plugins has to add it and
fetch the file from time to time. Whether a class name such as `MapPoolManager` or `VotingPool` is visible to a plugin
the way it is to Dewdrop's existing code has to be checked when building; both are public classes in PGM's core.

**Step two, only if the data proves useful:** send the same record to the API instead of a file. That needs a new
field or endpoint in Cobweb, which only its developers can add. The API's match schema already has an unused `pool`
field; whether it was meant for something like this is theirs to say.

**An alternative with no code at all,** weaker but possible for whoever can query the server's database: PGM keeps
each map's score in the table `maps(id, last_played, last_duration, score)`, and after a poll the score of every
offered map is set to its share of the voters (`VotingPool.updateScores`), between 1 and 50 per cent. A copy of that
table after every match would show which maps were offered and how they fared, but it loses the count of voters and
is easy to misread, because scores also drift on their own.

## What to do with the file

**Rank maps from the polls, not from play counts.** Each line is a small contest among the maps offered. A
Bradley–Terry or Plackett–Luce model over those contests gives every map a strength with an uncertainty, and it does
not matter that the draw favours some maps: how often a map is offered changes how sure the estimate is, not where it
lands. Fit it per pool, or with the number of players as a covariate, since a map can be liked by forty and not by
eight.
