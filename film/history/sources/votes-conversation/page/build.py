#!/usr/bin/env python3
# Builds the vote-book proposal page: existing code beside the proposed code. Writes index.html next to this file.
import html, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
e = html.escape
KW = r'\b(public|private|protected|static|final|class|extends|implements|return|new|if|else|for|try|catch|void|int|long|double|null|this|super|import|package|instanceof)\b'


TOKEN = re.compile(r'(?P<c>//.*$)|(?P<s>&quot;.*?&quot;)|(?P<a>@\w+)|(?P<k>' + KW + r')')


def hl(line):
    def rep(m):
        if m.group('c'): return f'<i class="c">{m.group("c")}</i>'
        if m.group('s'): return f'<i class="s">{m.group("s")}</i>'
        if m.group('a'): return f'<i class="a">{m.group("a")}</i>'
        return f'<b>{m.group("k")}</b>'
    return TOKEN.sub(rep, e(line))


def code(path, tag, text, add=None, note=''):
    """One code block. add = set of 1-based line numbers that are new (diff blocks), or 'all'."""
    lines = text.strip('\n').split('\n')
    out = []
    for i, l in enumerate(lines, 1):
        new = add == 'all' or (add and i in add)
        out.append(f'<span class="ln{" add" if new and add != "all" else ""}">{hl(l) or " "}</span>')
    n = len(lines) if add == 'all' else (len(add) if add else 0)
    count = f'<span class="cnt">+{n} lines</span>' if n else ''
    cls = {'exists': 't-ex', 'new': 't-new', 'changed': 't-ch'}[tag]
    label = {'exists': 'exists today', 'new': 'new file', 'changed': 'changed'}[tag]
    return (f'<figure class="code {cls}"><figcaption><code>{e(path)}</code><span class="tag">{label}</span>{count}</figcaption>'
            f'<div class="scroll"><pre>{''.join(out)}</pre></div>{f"<p class=note>{note}</p>" if note else ""}</figure>')


MAP_MANAGER = '''
public class MapManager extends DewdropManager implements Listener {

  public MapManager(Dewdrop plugin, APIManager api) {
    super(plugin, api);
    plugin.getServer().getPluginManager().registerEvents(this, plugin);
  }

  @EventHandler
  public void onMatchLoad(MatchLoadEvent event) {
    UpsertPGMMapDTO map = MapData.populateMap(event.getMatch().getMap());
    Dewdrop.newSharedChain(event.getMatch().getId())
        .async(() -> apiManager.upsertMap(map))
        .execute();
  }
}
'''
VOTE_MANAGER = '''
public class VoteManager extends DewdropManager implements Listener {

  public VoteManager(Dewdrop plugin, APIManager api) {
    super(plugin, api);
    plugin.getServer().getPluginManager().registerEvents(this, plugin);
  }

  @EventHandler(priority = EventPriority.MONITOR)
  public void onVoteFinish(MatchVoteFinishEvent event) {
    if (event.getVotes().isEmpty()) return; // staff set the next map: no poll ran
    CreateMapVoteDTO vote = VoteData.populateNewVote(event);
    Dewdrop.newSharedChain(event.getMatch().getId())
        .async(() -> apiManager.createVote(vote))
        .execute();
  }
}
'''
MAP_DATA = '''
  public static UpsertPGMMapDTO populateMap(MapInfo pgmMap) {
    UpsertPGMMapDTO map = new UpsertPGMMapDTO();

    map.setName(pgmMap.getName());
    map.setMapSlug(pgmMap.getId());
    map.setTeamCount(pgmMap.getMaxPlayers().size());
    map.setPlayerCount(pgmMap.getMaxPlayers().stream().reduce(0, Integer::sum));
    map.setUniform(new HashSet<>(new ArrayList<>(pgmMap.getMaxPlayers())).size() <= 1);

    map.setMapTags(new ArrayList<>(getMapTagsFromMap(pgmMap)));
    return map;
  }
'''
VOTE_DATA = '''
public class VoteData {

  public static CreateMapVoteDTO populateNewVote(MatchVoteFinishEvent event) {
    Map<MapInfo, Set<UUID>> votes = event.getVotes();
    MapInfo picked = event.getPickedMap();

    CreateMapVoteDTO vote = new CreateMapVoteDTO();
    vote.setCreatedAt(Instant.now().toString());
    vote.setServerName(AppData.getServerName());
    vote.setPoolName(activePoolName());
    vote.setPlayers(event.getMatch().getPlayers().size());
    vote.setVoters((int) votes.values().stream().flatMap(Set::stream).distinct().count());
    vote.setPickedMapSlug(picked == null ? null : picked.getId());
    vote.setOptions(
        votes.entrySet().stream()
            .map(option -> new MapVoteOptionDTO()
                .mapSlug(option.getKey().getId())
                .votes(option.getValue().size()))
            .collect(Collectors.toList()));
    return vote;
  }

  private static String activePoolName() {
    return PGM.get().getMapOrder() instanceof MapPoolManager manager
        ? manager.getActiveMapPool().getName()
        : null;
  }
}
'''
API_EXISTS = '''
  private final MatchesApi matchesApi;
  private final MapsApi mapsApi;
  private final UsersApi usersApi;

  public APIManager(Logger logger) {
    this.logger = logger;
    loadClient(AppData.API.getURL(), AppData.API.getKey());

    this.matchesApi = new MatchesApi(client);
    this.mapsApi = new MapsApi(client);
    this.usersApi = new UsersApi(client);
  }

  public MatchDTO createMatch(CreateMatchDTO match) {
    int retries = 40;

    for (int i = 0; i < retries; ) {
      try {
        return matchesApi.matchesControllerCreateMatch(match);
      } catch (Exception ex) {
        ex.printStackTrace();
      }
      // ... waits i * 5 s and tries again, as written today
    }
    return null;
  }
'''
API_NEW = '''
  private final MatchesApi matchesApi;
  private final MapsApi mapsApi;
  private final UsersApi usersApi;
  private final VotesApi votesApi;

  public APIManager(Logger logger) {
    this.logger = logger;
    loadClient(AppData.API.getURL(), AppData.API.getKey());

    this.matchesApi = new MatchesApi(client);
    this.mapsApi = new MapsApi(client);
    this.usersApi = new UsersApi(client);
    this.votesApi = new VotesApi(client);
  }

  public void createVote(CreateMapVoteDTO vote) {
    try {
      votesApi.votesControllerCreateVote(vote);
    } catch (Exception ex) {
      logger.warning("Failed to report map vote: " + ex.getMessage());
    }
  }
'''
ENABLE = '''
    this.apiManager = new APIManager(getLogger());

    this.mapManager = new MapManager(this, apiManager);
    this.matchManager = new MatchManager(this, apiManager);
    this.playerManager = new PlayerManager(this, apiManager);
    this.voteManager = new VoteManager(this, apiManager);
'''
EVENT = '''
public class MatchVoteFinishEvent extends MatchEvent {

  private final @Nullable MapInfo pickedMap;
  private final Map<MapInfo, Set<UUID>> votes;

  public MatchVoteFinishEvent(
      Match match, @Nullable MapInfo pickedMap, Map<MapInfo, Set<UUID>> votes) {
    super(match);
    this.pickedMap = pickedMap;
    this.votes = votes;
  }

  @Nullable
  public MapInfo getPickedMap() {
    return pickedMap;
  }

  /** The maps that were offered, each with the players who voted for it. */
  public Map<MapInfo, Set<UUID>> getVotes() {
    return votes;
  }
'''
POLL = '''
  public MapInfo finishVote() {
    running = false;
    MapInfo picked = getMostVotedMap();
    Match match = this.match.get();
    if (match != null) {
      match.getPlayers().forEach(player -> announceWinner(player, picked));
      match.callEvent(
          new MatchVoteFinishEvent(match, picked, Collections.unmodifiableMap(votes)));
    }
    return picked;
  }
'''
FALLBACK = '''
  // Until PGM's event carries the votes: the poll is still held by the pool when the event fires,
  // because VotingPool.popNextMap() calls finishVote() before it sets currentPoll = null.
  private static Map<MapInfo, Set<UUID>> currentVotes() {
    if (PGM.get().getMapOrder() instanceof MapPoolManager manager
        && manager.getActiveMapPool() instanceof VotingPool pool
        && pool.getCurrentPoll() != null) {
      return pool.getCurrentPoll().getVotes();
    }
    return Map.of();
  }
'''
JSON = '''
POST /api/v2/votes

{
  "createdAt":     "2026-11-30T21:14:05Z",
  "serverName":    "server-1",
  "poolName":      "default",
  "players":       38,
  "voters":        27,
  "pickedMapSlug": "townside",
  "options": [
    { "mapSlug": "townside",          "votes": 14 },
    { "mapSlug": "annealing_iv",      "votes": 9 },
    { "mapSlug": "golden_drought_vi", "votes": 6 },
    { "mapSlug": "bridgid_ii",        "votes": 4 },
    { "mapSlug": "outback",           "votes": 2 }
  ]
}
'''

ROWS = [
    ('A map', ['MatchLoadEvent', 'MapManager', 'MapData.populateMap', 'APIManager.upsertMap', 'MapsApi', 'a map'], False),
    ('A match', ['MatchFinishEvent', 'MatchManager', 'MatchData.populateNewMatch', 'APIManager.createMatch', 'MatchesApi', 'a match'], False),
    ('A vote', ['MatchVoteFinishEvent', 'VoteManager', 'VoteData.populateNewVote', 'APIManager.createVote', 'VotesApi', 'a vote'], True),
]
HEAD = ['', 'PGM fires', 'Dewdrop listens in', 'which builds the request with', 'and sends it through', 'the generated client\'s', 'and the API stores']
NEWCELL = {1: 'exists, carries only the winner', 2: 'new', 3: 'new', 4: 'new', 5: 'new, generated', 6: 'new'}
path_rows = ''
for name, cells, new in ROWS:
    tds = ''.join(f'<td{" class=nw" if new else ""}><code>{e(c)}</code>{f"<small>{NEWCELL[i]}</small>" if new else ""}</td>' for i, c in enumerate(cells, 1))
    path_rows += f'<tr{" class=newrow" if new else ""}><th scope="row">{e(name)}</th>{tds}</tr>'
path_head = ''.join(f'<th>{e(h)}</th>' for h in HEAD)

nl = lambda t: len(t.strip('\n').split('\n'))
COUNT = [('PGM', 'MatchVoteFinishEvent.java', 'the event carries the votes', 8), ('PGM', 'MapPoll.java', 'the one place that fires it', 2),
         ('Dewdrop', 'managers/VoteManager.java', 'new, the listener', nl(VOTE_MANAGER)), ('Dewdrop', 'utils/VoteData.java', 'new, builds the request', nl(VOTE_DATA)),
         ('Dewdrop', 'api/APIManager.java', 'one field, one line, one method', 9), ('Dewdrop', 'Dewdrop.java', 'registers the manager', 2)]
count_rows = ''.join(f'<tr><td>{e(r)}</td><td><code>{e(f)}</code></td><td>{e(w)}</td><td class="num">{n}</td></tr>' for r, f, w, n in COUNT)
total = sum(c[3] for c in COUNT)

page = open(HERE + '/page.tmpl.html').read()
rep = {
    '{{PATH_HEAD}}': path_head, '{{PATH_ROWS}}': path_rows,
    '{{MAP_MANAGER}}': code('Dewdrop · managers/MapManager.java', 'exists', MAP_MANAGER),
    '{{VOTE_MANAGER}}': code('Dewdrop · managers/VoteManager.java', 'new', VOTE_MANAGER, 'all'),
    '{{MAP_DATA}}': code('Dewdrop · utils/MapData.java', 'exists', MAP_DATA),
    '{{VOTE_DATA}}': code('Dewdrop · utils/VoteData.java', 'new', VOTE_DATA, 'all'),
    '{{API_EXISTS}}': code('Dewdrop · api/APIManager.java', 'exists', API_EXISTS),
    '{{API_NEW}}': code('Dewdrop · api/APIManager.java', 'changed', API_NEW, {4, 13, 16, 17, 18, 19, 20, 21, 22}),
    '{{ENABLE}}': code('Dewdrop · Dewdrop.java, in onEnable()', 'changed', ENABLE, {6}, 'With a field <code>private VoteManager voteManager;</code> beside the other three.'),
    '{{EVENT}}': code('PGM · api/match/event/MatchVoteFinishEvent.java', 'changed', EVENT, {4, 6, 7, 10, 18, 19, 20, 21}),
    '{{POLL}}': code('PGM · rotation/vote/MapPoll.java', 'changed', POLL, {7, 8}),
    '{{FALLBACK}}': code('Dewdrop · utils/VoteData.java, only until the PGM change is in', 'new', FALLBACK, 'all'),
    '{{JSON}}': code('Cobweb · the request Dewdrop would send', 'new', JSON, 'all'),
    '{{COUNT_ROWS}}': count_rows, '{{TOTAL}}': str(total),
}
for k, v in rep.items(): page = page.replace(k, v)
left = re.findall(r'\{\{[A-Z_]+\}\}', page)
open(HERE + '/index.html', 'w').write(page)
print('page', len(page) // 1024, 'KB', 'unfilled', left, 'java lines', total)
