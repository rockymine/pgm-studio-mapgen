# The history of the AI-made maps: what is here

This folder is the written history of twenty-seven months of AI-assisted PGM map making by rockymine, with Ruediger_LP
and a run of models, from August 2024 to November 2026. It was researched on 27 and 28 November 2026 in many passes while the
author added recollections, partly by an agent on his PC; on 28 November he asked for the film's outline and a
first storyboard, which are now here. Everything in it keeps three voices apart: what the **record**
holds, what the **author recalls**, and what is **inference**.

**`STORY.md` is the text to read.** It is assembled from the chapter files in `story/` (`ch-00.md` to `ch-18.md`,
joined in order; the chapter files are the source, and `story/STYLE.md` holds the rules they are written to).
`HISTORY.md` is the evidence record it is written from, where every claim names its source. A change of fact goes into
`HISTORY.md` first and then into the story.

## Reading order

0. **`STORY.md`** — the history as a text to be read, assembled from `story/`; written from `HISTORY.md` and saying
   nothing it does not carry.
1. **`HISTORY.md`** — the history itself: thirteen chronological chapters from 30 August 2024 to 28 November 2026
   (the first three cover the time before the studio, to June 2026), then what counts as an AI map, the tests match by match, what players and staff said, what the hand-built map shows, and
   what remains open. Start here for the evidence.
2. **`timeline.md`** — one table of dated events, each with its source and its kind (record, account, inference).
3. **`author-account-2026-11-27.md`** — the author's account in thirty-eight instalments of 27 to 29 November, with the
   note-taker's corrections. Later instalments and the corrections supersede earlier ones.
4. **`research/16-the-first-test-recording-and-the-match-api.md`** — the recording of 2 July and the server's match API,
   which documents every test evening; with `sources/match-status/api-matches-not-in-match-status.csv`.
5. **`research/17-the-forum-thread-and-five-conversations.md`** — the forum thread of 20–24 September, the search for
   "ai maps", and the conversations with TTtie and four people named by role (see *Names* below).
6. **`research/18-before-the-studio-ctwanalysis-and-the-early-tools.md`** — the git record of CTWAnalysis,
   MinecraftLayoutEditor, CTW-Layout-Generator and pgm-map-studio, checked against the author's eighteenth instalment:
   where his memory of October 2025 to May 2026 holds and where the commits differ.
7. **`research/19-stowaways-and-julys-shapes.md`** — the twenty-fifth instalment checked: Agrostid as the first
   imported world, Sam's three "remove stowaway" commits, the 143 of `a624eb5`, pgm-studio-mobile, the teaching
   files, the July shapes and boxes, and the first shops.
8. **`research/20-the-earliest-chats-2024-2025.md`** — the twenty-sixth instalment, his long message of the earliest
   chats, read item by item and checked: the Claude canvas of 30 August 2024, the ChatGPT conversation that wrote the
   first spanning trees, 17 February and 24 May 2025 against the v0 page and the tablet screenshot, Pillars and its
   "Claude Sonnet 4" credit of 29 May 2025, and the hex dump decoded against MinecraftLayoutEditor's schematic writer;
   then §13, the nine claude.ai links opened in his browser and the chats behind them, his ChatGPT account and his AI
   Studio apps, which date every step of 2024–2025 and correct the file where it guessed.
9. **`research/12-who-decided-what.md`** — every map split into seven decisions, who decided each and what executed it;
   the categories of "AI map".
10. **`research/13`, `15`** — the `#match-status` log and the zips sent for each evening, the readings the API confirmed.
11. **`research/01`–`11`, `14`, `21`–`23`, `25`** — the topic checks, each against the repositories:

   | File | Subject |
   |---|---|
   | `01-origins.md` | the early repositories and the studio's first two months |
   | `02-studio.md` | the studio from August to November: features, deploy, the pgmvox port, commit counts |
   | `03-maps-and-models.md` | the mapgen repository's eras and the models compared |
   | `04-hand-built.md` | the author's hand-built fire-and-ice map and the agents' study of it |
   | `21-what-modelling-the-hand-built-map-took.md` | what the fire-and-ice branch wrote to represent that map, which of it exists off the branch and what is missing everywhere; the variants by the study's measures; the rebuild the author declined |
   | `22-how-a-layout-is-written-down.md` | the forms a layout was written in, squared paper, a mini layout in Minecraft, the plan's rectangles and text; the letter grids of 26 June, 10 July and the model document, the plan as characters from 18 August and the text twins from 2 September, checked against the thirty-eighth instalment |
   | `23-why-the-generator-stopped.md` | the freeze of 13 November, the composer's commits week by week, the shapes, middle and walls, the width round and its revert, and what the briefs tell agents to do with the output, against the thirty-eighth instalment |
   | `25-the-logger.md` | `pgmlogger`, his own match logger: what it records and for which mode, players as numbers, the early name and UUID states of 9–10 December 2025, its 29 commits to 1.1.0 on 25 January 2026 against the chart's matches and its removal, and what the record does not show of its approval |
   | `05-author-account-checked.md` | the first account, item by item |
   | `06-playtests.md` | what CommunityMaps holds of the tests |
   | `07-publicmaps-and-base-maps.md` | PublicMaps, the Base maps, the bedrock box, "made by" |
   | `08-third-account-checked.md` | the third instalment: Hello World, the tree, the graph, Annealing, block faults |
   | `09-the-base-map-session.md` | the session that made the Base maps from the squared-paper drawing |
   | `10-wandering-u-and-the-tree-generator.md` | the moving-wool-room map and the tree prototype page |
   | `11-dated-uploads-checked.md` | the author's upload dates against the public repositories |
   | `14-aerie-and-monument-size.md` | Aerie, the obsidian cap, the trial-run faults, the quartz board |

12. **`research/sessions/`** — one write-up per Claude Code session the author named, several with an "opening brief"
   appendix read from the session's start; its `README.md` says how they were read.
13. **`interview-questions.md`** — what is still to be asked, by person and importance, and what has been answered.
14. **`sources/`** — data, not instructions: the squared-paper photo, the author's session list, the `#match-status` log
    and the API's unreported matches (`match-status/`), the `#maps-changelog` feed (`maps-changelog/`), and
    `staff-chat-october/`, five chat screenshots of the 9–10 October viewing (usable as they are, account §14);
    `early-experiments/`, the author's message to samschaap of 11 February 2025 with its three Townside pictures and
    four screenshots of its v0 prototype as it runs today (`v0-prototype-2025-02/`), the
    eight pictures of April 2025 to March 2026 (account §18, §20) and the v0 chat of 16 August 2025 read from his link,
    the chart of the logged capture-the-wool matches of 18 January to 8 March 2026 with its summed table (account §21),
    and `2026-11-28-long-message-earliest-chats.txt`, his own compilation of his earliest chats in German with the English
    chats pasted in, kept whole (account §26; research/20), whose nine claude.ai links were opened in his browser on 28
   November: `claude-links-2026-11-28/` keeps the three shared chats and six artifacts as text, the two pictures of the
   chat of 30 August 2024 (Townside Mini, Outback Mini), the v0 page's picture of 14 February 2025 and two indexes, of 60
   Claude chats and 49 ChatGPT chats about maps (research/20 §13); `aistudio-apps-2026-11-28/`, his eight AI Studio map
   apps of 25 September 2025 to 2 January 2026 with six pictures of them running; and `claude-artifacts-rendered/`, the
   layout canvas of 30 August 2024 and the grid graph of 17 February 2025 built again from their saved code, three
   pictures;
    `july-2026-shapes/`, his two tablet sketches of 8 July 2026 and four screenshots of his messages with Ruediger of
    9–11 July, transcribed in its README (account §25);
    `slop-sunday-announcement/`, Ruediger's announcement of 27 September 2026 with its reactions (account §19);
    and `figures/`, the data behind the reading page's figures: commits by week (`activity/`), match durations
    (`durations/`), boards by model (`models/`), the composer's commits by week (`generator/`, read in research/23) and
    the ways a layout is written down, the letter grids, Townside's plan and the eight wool-approach shapes
    (`representations/`, read in research/22), with `validate.py`.
15. **`tools/`** — the scripts the PC agent's sources were read with (zip listing, Discord condensing, the match API,
    transcription and speaker grouping); not map tooling.
16. **`renders/`** — pictures made from committed data: the hand-built half (`hand-built/`) and Wandering U
    (`wandering-u/`).
17. **`OUTLINE.md`** and **`storyboard.json`** — the film's outline and its first storyboard (see *Outline and storyboard*).

## Outline and storyboard

`OUTLINE.md` is the film's outline: logline and thesis, six acts adding to 18 min 40 s with an 8 min 28 s cut, the
through-lines, the narration, what must be produced and the decisions put to the author. `storyboard.json` is the
first storyboard, 62 scenes with timings, pictures, key frames, narration, on-screen quotes with their sources and a
record, author-recalls, inference or staged tag per scene; every quote and number in it is one `HISTORY.md` carries.

## What is settled

- The first test of the summer was on 24 June: Capture the Wool CTW, Vauxite and Drastic Change II, played on server-2
  minutes after their upload (research/16).
- The Base maps were built on 2 July from the squared-paper drawing (Base 2-Island) and played that evening: walked on
  mapdev by rockymine, Ruediger, TTtie and samschaap, then three matches on server-2 from 20:23 UTC; nuttydragon joined
  the call; the evening is recorded on video (research/09, research/16; account §16).
- Every test evening from 24 August to 27 September is documented match by match in the API, in the order played; the
  missing numbers of 4 and 20 September are Lodestar Yard and Peatgarth played twice (research/16).
- The first match on a board of this project is Viridian, 12 August 21:43 UTC; the first on any map no person laid out
  is Cedar Crossing, 10 August 04:04 UTC (research/16).
- No long destroy match exists in either source; the longest on a destroy board of this project is Glassmere's 15 min
  47 s (research/16).
- Bridgid II is its own hand-built map, played on 14 July; Brittlebush III was never player-tested (account §5 and
  correction, §2; research/16).
- Kuusepuu CTC is an ordinary destroy map with a cake objective, played three times on 27–28 July (account §6;
  research/16). Wandering U was played once, on 6 August (research/16). No Blocks Placed was played on 7 August, and was
  drawn by the author with Ruediger (research/16, research/17).
- The graph idea is the oldest algorithm in the record: ChatGPT's spanning trees written to his steps on 7 February
  2025 (research/20 §3, §13), a spanning tree with cycle edges and cut-offs on 11 February 2025, a
  matplotlib graph on 5 April 2025, a skeleton graph in CTWAnalysis from 2 February 2026, and `FannedGraph` in the
  studio from 2 July 2026; it was not dropped in 23 minutes (sources/early-experiments/; research/08, research/18).
  Freeform began on 7 October from the author's "what if" message (sessions/00, sessions/01), which he confirms was the
  trigger: his prompt, from which the freeform approach arose (account §35).
- The first world imported in MinecraftLayoutEditor on 6 November 2025 was Agrostid, by the author's correction; no
  commit names it, and the picture's dimensions fit Agrostid and no Annealing map (account §25; research/19).
- "Stowaway" is Sam's word for a leftover copy of an island away from the map: three commits of his, 14–16 March 2026,
  removed them from Agrostid, Mame, I Shrunk the PvPers and Wintertime (research/19). More maps had them; the ones named
  were the most extreme cases (account §35).
- The "143 contaminated maps" of 20 March 2026 are the 143 of 177 maps whose terrain heights decoration above the build
  ceiling corrupted, by `a624eb5` of the evening before; not the stowaways (research/19).
- A generator existed when he drew the tablet sketches of 8 July 2026: the composer, from 4 July; the box partition and
  the wool-approach shapes (donut, scythe, H, plug) were written by a Claude session on 10–11 July, while he argued
  with it about shapes in the messages to Ruediger (research/19; sources/july-2026-shapes/).
- pgm-studio-mobile is the plan editor as an offline web app, made by Opus 4.8 on 9 July 2026 from 21:31 to 22:45 UTC,
  an hour after a single-file version in the studio; the link went to Ruediger at 22:28 UTC (research/19).
- The teaching files began on 5 July 2026 in `tools/seeds/teaching/`, with build-interface, frontline and middle
  examples (research/19). The studio first wrote shops on 12 September 2026 (research/19).
- The earliest chat about making maps by machine is a Claude chat of 17:34–18:32 UTC on 30 August 2024, by its own
  timestamps: a description of capture the wool, Claude's "Floating Archipelago", his "Islands are not that good for
  gameplay.", two of his maps to read (Townside Mini and Outback Mini, named by the author), an ASCII reading of them and
  a canvas on which to mark Woolroom, Spawn, Buildable Void and Lane, which runs again from its saved code (research/20
  §2, §13; account §28). A ChatGPT chat of 24 July 2023 had plotted a map's regions, for analysis.
- The first algorithms in code were ChatGPT's, from his prompts, in "Minecraft PvP Island Layout" of 7 February 2025,
  13:57–14:41 UTC, which he pasted into Claude on 15 August 2025; the steps are his (research/20 §3, §13).
- The 3 × 3 grid was his own specification, written on 15 August 2025 to ChatGPT and Claude; v0's generator of 16
  August is a "TypeScript port" of the ChatGPT version, whose frontline gaps it carries, so the v0 attachment was most
  probably that script (inference); on 24 September Claude and ChatGPT wrote the grid up as requirements, and on 25
  September the AI Studio app "Minecraft CTW Map Generator" was first opened, three days before `CTW-Layout-Generator`'s
  first commit (research/20 §13).
- His AI Studio map apps run from 25 September 2025 to 2 January 2026: the generator, four editors of 5–7 October, a
  "Schematic Designer" and a "Thick Line Grid Preview" of 12 October, and the "Minecraft Island Hull Visualizer" of 2
  January 2026, the first picture of the island-with-a-hole problem. The links of 28 September (to the map developer)
  and 6–7 October (to the map developer and Ruediger) are the generator and the CTW Smart Map Editor, migrated with new
  ids on 28 November 2026 (`sources/early-experiments/aistudio-apps-2026-11-28/`).
- The first prototype of the algorithm was a v0 page of February 2025 that built spanning trees; its picture of 14 February 2025 survives in a
  Claude chat; a Claude artifact of 17 February 2025 coloured a tree's cells; a Claude chat artifact of the night of 23 to 24 May 2025, first a
  Python script he kept, drew two teams, lanes and a void strip; a v0 chat of 16 August 2025 named the "Capture the Wool Layout Generator",
  whose 3×3 grid, row-independent columns and mirror/rotate modes reappear in `CTW-Layout-Generator` of 28 September
  2025, which shares the specification and no code (sources/early-experiments/; research/01).
- The logging collected 2,450 matches on 46 days from 18 January to 8 March 2026 by the chart's daily table (read off a
  picture), against 2,452 processed in CTWAnalysis; the author remembers more (about 4,000, then 3700, then "maybe 2700")
  and says the repository may be out of date. Three matches on ordinary capture-the-wool maps ran past three hours
  (sources/early-experiments/2026-ctw-match-activity.md; account §21).
- The match logger is his own repository, `pgmlogger`: one Parquet file per capture-the-wool match, positions every five
  seconds, spawns, kills, deaths, wool touches and captures; players stored as integers, with a name on 9 December and
  UUID strings on 10 December 2025 in the code's first days; code from 9 December 2025 to 1.1.0 on 25 January 2026, so
  it was written through the pause; off the server by 22 March 2026 (research/25; research/15).
- On 11 February 2025 he told samschaap that "an educated, rule-based approach" was likelier for him than training
  (sources/early-experiments/).
- MinecraftLayoutEditor's dates hold to the day: screenshots 11 October, blocks without hands 12 October, world import
  6 November 2025; XML regions 10 November (research/18).
- The flat line-up map is Ashfall Scar, 250 × 190; the quartz board is Quillon Saltworks (account §12; research/03).
- Alderfen Holm has four cores (sessions/08, account §11).
- The 9–10 October notes are of a viewing on mapdev, not a test; five were present, the author, Ruediger, TTtie,
  mitchiii and wylt; the boards were Hollowcrown, Lantern Karst, Hollow Mesa and Riftwater, the first freeform board
  shown; the staff's lines may be used as they are; they decided to pause there (account §13–§15, §18).
- `711e539` carried the Base maps into PrivateMaps; its message was Ruediger's joke about a stalemating map put into the
  dev phase (account §18).
- The cancelled fire-and-ice contest is the map developer's, the one without entries (account §18).
- The first two test evenings had their maps set by hand and later ones ran as a rotation, by the author's belief,
  which he calls unimportant (account §18).
- Ruediger announced the last evening at 20:58 UTC on 27 September, a minute before the first match
  (sources/slop-sunday-announcement/).
- The fire-and-ice map, the hand-built ice map and the wool-and-core map players took for AI are one map, begun about 17
  October (research/04, research/17; account §14, §17).
- On 27–28 November five arcade freeform boards were played, the first freeform boards on the public servers: Lantern
  Pass, Loomfall, Lantern Drop, Spark, Curio Square (account §14–§16).
- The forum thread of 20–24 September, "stop AI maps from being played at all", is the one public argument about the
  maps (research/17).
- Claude was used from 30 August 2024, in chat artifacts (research/20 §13); the earliest picture of its work taken at
  the time is of 24 May 2025 (sources/early-experiments/); Claude Code wrote most of CTWAnalysis from February 2026 (research/18).
- His first use of a model for a map XML was Claude on Pillars, in a chat of 28–29 May 2025; Ruediger, who commits for
  him as a builder without GitHub access, first wrote "chatgpt" as contributor, and the map's credits named "Claude
  Sonnet 4" for "intelligence" from 29 May 2025 to 13 June 2026 (research/20 §10, §13; research/15 §6; account §29).
- The schematic code began on 8 October 2025 at 20:08 UTC with a WorldEdit schematic of nine bedrock blocks given to
  Claude with the NBT specification, read in a hex editor with a school and university friend, not named; ten minutes
  later he asked for a C# writer, and the `SchematicWriter` of 12 October 2025 (`d961f6a`) has that artifact's write
  methods almost line for line; the repository never had a schematic reader (research/20 §9, §13).
- The friend wrote none of the editor's commits; he helped and looked after the author, who later stopped developing
  and looked after Claude instead (account §28).
- Quote contexts given by the author: "We are witnessing history and it's really boring." is Ruediger's, at minute 54:14
  between Base 2-Island and Base 4-Team; "Better than Vauxite" is the author's; "10 human hours" went with a picture of
  Millrace and means his and Ruediger's work; the thread's "no artistic value" was ironic; "KI?" was Minuyo's question
  about the author's own fire-and-ice map (account §29, §30; research/16, research/15 §6).
- Kilnholt Cut is the map with the tunnel found in play: a diagonal connection between the two sides, walkable
  underground and above ground (account §35). On Mirkholt the forest near a wool room was set on fire, not the wool
  room, which cannot burn (account §35; sessions list). Wandering U's match has no recording (account §35). Hollowmarch
  is an example of a build zone that does not join the islands well; Cairnmeadow, a destroy-the-monument board, is the
  one he had named where it shows more (account §12, §35).
- The fire-and-ice map was built mostly by hand in the game, with WorldEdit and Arceon's loft tool, not in the studio,
  which cannot make its forms and levels; Claude showed it in 3D and gave ideas, few of them good. His verdict for the
  history and the film: the studio is limited, fine detail is still better done in the game, for large concepts and
  planning it is very strong, agents use it more finely, and this map is unusually many-layered (account §35;
  `HISTORY.md` ch. 12, 17).
- Modelling the fire-and-ice map took twenty-four new pieces on its branch, 2–27 November 2026, some 4,400 lines of
  Python and a 449-line viewer: the author's half was read block for block from his region files and only its wool
  sheets were rebuilt, as lofts; of the twenty-four, ten have an equivalent off the branch today, eight one in part,
  and six none anywhere, the six being the loft between lines of points and the round trip with the game (research/21).
  Fifteen variants were built for the middle and the cover, and he kept five; none was made for the underground
  (research/21 §4). He declined a rebuild as a comparison on 28 November, and asked for the results to be written up
  (account §36; OUTLINE, decision 10).
- The layout generator was frozen on 13 November 2026, inside a pause of all new capabilities, a month after the last
  change to what it makes (14 October). Not because it was "too good", which belongs to the October pause of the AI-map
  tests: it follows the rules and stayed stable, but several of the author's ideas made it worse, the width round of 24
  September being reverted 2 h 36 min after it landed as "judged … worse", so agents adapt its output (account §38;
  research/23). The record's order is shapes (July), the varying middle (17–18 September), composed walls (23
  September); his memory puts the walls before the middle.
- A layout was written down in four forms: squared paper, a mini layout built in Minecraft, rectangles in the browser,
  and text. The letter grids are o/x (26 June 2026), `t/v/w` (10 July, turned into plans by a program that evening and
  still tested, eighteen of them), the model document's `t . w` figures (29 July), the plan printed as characters (18
  August) and text twins of the pictures (2 September); the teaching folder (5 July) is older than `t/v/w` and holds
  drawn plans, not letters (account §38; research/22).
- Reshif, who made Golden Drought VI, and the committer name of its 2023 commits are one person, by the author on 28
  November; only the handle is used here.

## What is open

Which Claude model answered in the chats of 2024 and early 2025 (the field was overwritten for them; research/20 §14); the v0 attachment itself, inferred
and not seen (the v0 account is out of reach); 
whether a repository `ctw-layout-editor` exists (the author thinks it differs from MinecraftLayoutEditor; the record
holds none); whether the author's local data holds more than the
2,452 matches the repository processed; who approved `pgmlogger`, when and in what form, whether players were told, and
who removed it (its repository holds no README or consent text; account §40; research/25 §7); whether Sam's update of Golden Drought VI exists; the zone of the sketches' 23:43 stamp; whether Bridgid II's "nochmal" refers to the matches of 14 July;
which two evenings were set by hand; who opened the forum thread; Aerie's unplayable XML, which the author states and no
record holds; whether the 50-log oak is the generated tree; the briefs of the first fifteen, Heftfold and Whinberry
Ring; which model "Muse Spark" is; who may be quoted beyond the staff chat; which of the ten dropped fire-and-ice variants fell to which
fault, one by one (research/21 §8; the rest of that list is answered in its §9); whether a model ever turned one of his
drawn plans into letters, which no commit shows (research/22 §3); which other ideas for the composer were tried and
dropped without a commit (research/23 §9); and how an adapted board is to be judged, which first needs a definition of
good and bad (account §38). `HISTORY.md` chapter 18 and
`interview-questions.md` carry them.

## Names

By the author's decision of 28 November 2026 (account §18), two groups of sources carry no names anywhere in this
folder: the forum thread of 20–24 September, whose posters, staff and event host included, are quoted as "the thread's
opener", "a staff member", "one player", "a second player" and so on; and the author's direct messages with four people,
who appear as "the map developer", "an administrator", "the award show's organiser" and "a developer of the
website". The author, Ruediger, TTtie's direct messages, the five voices of 2 July, the cleared staff chat of October
(where the administrator and a map developer appear under their names, and nothing from the thread or the messages is
attached to them) and names that are public facts, such as map credits and commit authors, keep their names. The author
confirmed on 28 November that this level is enough, naming the role or "staff", and that the branch history need not be
cleaned; earlier commits on the `mappies-film` branch still hold the names (account §21).

## What was not read

- **Session starts that could not be paged to**: sessions 2, 4, 5, 7, 10 and 12 (their write-ups say so at the end);
  session 14's opening was a parent session's text, known only from a summary; session 1's middle.
- **Assistant text in most sessions**: the write-ups read the author's messages and turn-closing summaries.
- **The private maps repository (PrivateMaps)**: only its commit feed in `#maps-changelog` and the zips; the file list
  of `711e539` was not read.
- **The early repositories beyond their git record**: the
  v0 prototype page of February 2025 was seen as it runs today (`sources/early-experiments/v0-prototype-2025-02/`) and
  in one picture of 14 February 2025; only the v0 chat's previews of 16 August 2025 were read, and the v0 account is out
  of reach.
- **Material the PC agent read but did not commit**: the 2 July recording and its transcript, the forum thread, the
  direct messages (research/15, research/17) and the saved API pages; they are quoted briefly in research/16 and 17.
- **The author's chats themselves**: of his 60 Claude and 49 ChatGPT chats about maps only the titles and dates are
  indexed; the three shared chats and six artifacts behind his links were saved, and a few chats read for research/20
  §13; pictures attached to chats other than the three kept were not downloaded.
- Also not read: PGM's source (so the tab list's "made by" was not checked); the studio's local database and scanned
  corpus output; several artifacts linked from the documents; the match pages' per-player statistics beyond what
  account §15 transcribes.

**The output count.** `sources/output-comparison/` counts the maps people added to the two public repositories and the boards models built in the studio, 1 January 2025 to 28 November 2026 (`maps-2025-2026.csv`, its monthly table, the script and a note on every judgement call). The chart in chapter 7 of the reading page is drawn from it.

## Corrections log

Each place where an earlier version of these documents was wrong, and what replaced it. This is the one place in the
folder that records a change history. Chapter numbers in a row are those of its time: the pass that opened the history in February 2025
turned two chapters into three, so every later chapter moved up by one.

| Earlier claim | Where | Replaced by | Source |
|---|---|---|---|
| The 14 July map was a Brittlebush map ("Bridget") | account 5 | Bridgid II, a map of its own | account, correction; research/11 |
| Brittlebush III's colouring was done entirely in game | account 1; HISTORY; research/05; questions | that was Bridgid II; Brittlebush III was never player-tested and its look is expressible | account, correction and 2 |
| The squared-paper drawing is Base 2-Wool (an H with a centre spine) | account, squared-paper section | Base 2-Island, the two-team map | account, later correction; research/09 |
| The 8×8×8 bedrock shell was specified by Opus 4.8 | research/07 | specified by the author at 23:21 UTC on 1 July | research/09 |
| He had traced maps into seed files before the Base maps, and seeds were the plan model | account | seeds were born as test fixtures that day; the plan model came that evening | research/09 |
| The graph was dropped after 23 minutes | research/01; old timeline | a design document was replaced; `FannedGraph` was committed that evening and stayed | research/08 |
| Kuusepuu CTC was the first AI-map test on the server | earlier HISTORY and research files | Base 4-Team was played three days earlier; the author does not count Kuusepuu as an AI map | research/13; account 6 |
| Cedar Crossing was the first AI map in CommunityMaps | account 5 | Kuusepuu CTC credits a model thirteen days earlier; Cedar is the first by another uploader | research/11 |
| Every AI map was committed by Ruediger | research/06 | true of this project's maps only, not arcadeboss's | research/11 |
| Hello World Micro's wool room moves | account 1 | it recolours; the room that moves is Wandering U's | account 3, 4; research/08, research/10 |
| The moving-wool-room map is not in the record | research/08 | supplied as a zip; PrivateMaps commit of 6 August | research/10, research/15 |
| The 6 August missing match number is a lead for Wandering U | research/13 | it closes before the zip was sent | research/15 (inference) |
| No Blocks Placed's third author is Tttie | account 1 | Flamiix; Tttie did nothing on it | research/05; account 3 |
| Nothing is recorded about Tttie | first interview questions | CommunityMaps committer since 2023, with a pgmstudio.de account | research/05 |
| Fable's copying led to the tree world being added | account 1 | the world was in the studio from 12 August and committed before Fable's work | research/05 |
| The instruction that started freeform is not in the record | research/05; research/12 | dictated at 22:21 and 22:26 UTC on 7 October | sessions/00, sessions/01 |
| He contributed nothing to Riftwater | account 7 | he gave the mode and the ingredients, not the layout | sessions/01 |
| "Slop Sundays" appears nowhere / is his account alone | research/05, research/06; earlier HISTORY | Ruediger's name, in a message of 12 September | research/15 |
| The tests show in CommunityMaps / may be in PublicMaps | account, later additions | CommunityMaps holds them to 2 September; none in PublicMaps; the rest in PrivateMaps | research/06, research/07; account 4 |
| The private uploads of August and September, and Ruediger's 2 July, are unverifiable | research/11 | the PrivateMaps feed holds each, minutes after the zip | research/15 |
| The missing matches were a reader gap, a differently worded message or another server | research/13 | unreported event rotations | account 9; research/15 |
| Alderfen Holm has five cores | research/13 | four | sessions/08; account 11 |
| Tallow Kilnrow holds no quartz | sessions/04 | it does, in its palette | research/14 |
| No 27-block obsidian monument was found in the trial session | sessions/04 | `corvid-hollow`'s `cube-3` of obsidian, and the stored worlds | sessions/04 appendix; research/14 |
| The session of Overwall and Aerie opened with the labyrinth brief | sessions/06 | it opened with a friend's Liminal DTM prompt | sessions/06 appendix |
| The Sonnet run's brief was thin on layout and its places unknown | sessions/11 | the brief was read: rules and method, underground passages asked, places the model's | sessions/11 appendix |
| Thornwake and Viridian may not have reached CommunityMaps | research/03 | both did, on 12 August | research/05 |
| The 500-wide map is most probably Spinebreak | research/03 | Hollow Crown fits better on all but size; still open | research/05 |
| The 500-wide map is Spinebreak or Hollow Crown | research/05; HISTORY; interview questions; OUTLINE | Ashfall Scar, 250 × 190, found by filtering every `map.xml` and confirmed by the author on a render; Hollow Crown is the Haiku board with the monument inside the core, Spinebreak a capture-the-wool layout with cores in the void | account 12; research/03 |
| The quartz board is Quillon Saltworks or Tallow Kilnrow, unsettled | HISTORY; interview questions | Quillon Saltworks, which the author now states definitely | account 12 |
| "AI map" has six categories, the last one model's own script | research/12; earlier HISTORY | the last is split: a model's script inside the author's tool, and a model's own tooling | research/12; research/15 |
| The 9–10 October notes were a playtest on a server that does not report, so the last test is open against 27 September | HISTORY chapter 9 and 14; timeline; research/05, research/13, research/15 (inference) | three people looked at the new pgmvox boards together; the first feedback on them; not a test, and 27 September stands as the last test evening | account 13 |
| Who wrote Hello World Micro's layout was open | HISTORY chapter 4 and 14; timeline; interview questions | he drew it, Hello World's layout abstracted onto the grid | account 14 |
| The date he built his half is not recorded; he built it after the agents' failed compositions | HISTORY chapter 10, 14; timeline; research/04 | begun about 17 October and built over a few weekends; the record dates only the agents' study | account 14 |
| Which boards were shown at the viewing is not recorded | HISTORY chapter 9, 14; interview questions | the new pgmvox boards; three named by description, Hollowcrown inferred, two pairs of candidates | account 14; inference |
| The staff's words need each person's consent before use | HISTORY chapter 9; README | may be used as they are, the author's decision | account 14 |
| The pause was a reaction to the maps being "too good" | HISTORY chapter 9 | that, and a month of weekly testing, the tool needing care, and building in bulk never being the aim | account 14 |
| The author's pause after October is only visible as the 13 November freeze | HISTORY chapter 9, 10 | at the October viewing they decided to pause because the maps were getting "too good"; the link to 13 November is inference | account 13 |
| Capture the Wool CTW was first played on 28 June; Vauxite and Drastic Change II not until 12 October | HISTORY ch. 3; timeline; research/12 §3.2 | all three were played on server-2 on 24 June from 21:51 UTC, minutes after the upload; the log's dates are its own first rows | research/16 |
| Nothing showed the Base maps played, then Base 4-Team's 28 July match was the first; Kuusepuu CTC was played after it | HISTORY ch. 4; README; research/12 §3.6; interview questions | all three were walked on mapdev and played on server-2 on 2 July from 20:23 UTC, with a recording of the evening; Kuusepuu CTC was played on 27 July at 21:42, before Base 4-Team's second match | research/16 |
| Who was at the first test is not recorded | HISTORY ch. 4 (silent) | rockymine, Ruediger, TTtie and samschaap in the call; nuttydragon from about minute 20; voices named by the author | research/16; account §16 |
| Bridgid II's first play is 15 July | HISTORY ch. 5; timeline | 14 July, 00:31 and 00:53 UTC, minutes after the upload | research/16 |
| Wandering U's test is not in the log, and the one missing number of 6 August is not it | HISTORY ch. 5 (inference) | its match is in the API at 20:17 UTC, 36 players; the missing number is Arch, a corpus map | research/16 |
| No Blocks Placed was first played on 11 August; its concept is unknown | HISTORY ch. 5; research/12 §3.4 | played 7 August at 19:01 UTC; he and Ruediger made it together on Discord | research/16, research/17 |
| Thornwake and Viridian were tested on mapdev, which does not report | HISTORY ch. 5 | on mapdev and then on server-1 at 21:43 and 21:54 UTC | research/16 |
| The first match on a map no person laid out is Cedar Crossing at 23:53 on 10 August; this project's first is Hollowmarch on 31 August | HISTORY ch. 6; research/13 (cited) | Cedar Crossing at 04:04 on 10 August; this project's first is Viridian on 12 August; Hollowmarch was first played on 24 August | research/16 |
| Six evenings fit the zips, with "no event seen" on 25 August, a partial fit on 31 August, and one more number than maps on 4 and 20 September (inference) | HISTORY ch. 12; README; interview questions | every evening documented in the API: Tarnfell on 25 August, Brackenfold and Millrace on 31 August, Lodestar Yard and Peatgarth played twice | research/16 |
| The test evenings were event rotations the plugin did not report (stated as settled) | README | the event rotation is the author's account; the API shows the channel also missed many matches that were no tests, and does not record how a match was started | research/16; account §9 |
| Kilnholt Cut was probably played on 13 September (inference) | HISTORY ch. 7 | its one match is the first of 13 September, 21:39 UTC | research/16 |
| No long destroy match; the longest is Brackenfold's 15 min 15 s | HISTORY ch. 12; README; interview questions | still no long one; the longest is Glassmere's 15 min 47 s on 13 September, inside the event | research/16 |
| On 27 November no log or record of the arcade test exists yet | HISTORY ch. 12 | match pages and the API hold Lantern Pass, Loomfall, Lantern Drop, Spark and Curio Square, the first freeform boards on the public servers | account §15, §16 |
| The viewing's boards: Hollowcrown most probable; Lantern Karst or Brassmoor Works; Redwash Mesa or Hollow Mesa | HISTORY ch. 9, 14; README; interview questions | Hollowcrown, Lantern Karst, Hollow Mesa and Riftwater, confirmed | account §15 |
| Claude appears first in December 2025, for the logging plugin | HISTORY ch. 2 | the October 2025 rewrite of the layout tool was mostly written with Claude's VS Code extension, by his message to the map developer | research/17 |
| The community's reception was the staff's surprise at the October boards | HISTORY ch. 9, 11 (by omission) | a public forum thread of 20–24 September opposed the evenings; the maps were framed as an event; a disclosure was proposed; players were divided; map developers set lines in May, September and October | research/17 |
| The hand-built ice map stands alone | HISTORY ch. 10, 13 | it is the fire-and-ice map, and the wool-and-core map players took for a model's work | account §17; research/17 |
| The Base export's crash was fixed by his own commit | research/12 §3.6 | the commit is under rockymine at 21:21 UTC; in the call he said "Claude had to fix it" (both kept) | research/16 |
| The history begins in autumn 2025; "a year" from September 2025 | HISTORY title and ch. 1; README; timeline | it begins on 11 February 2025 with the spanning-tree message to samschaap and a v0 prototype; twenty-one months | sources/early-experiments/; account §18, §20 |
| The first statement of the idea is Ruediger's (26 September 2025) | HISTORY ch. 1 | the layout idea is the author's from February 2025; Ruediger's remark is the first statement of an AI making maps from the data of all maps | sources/early-experiments/; research/15 |
| Claude was in the work from October 2025, earlier than the commits name it | HISTORY ch. 1; README | a Claude chat artifact drew a layout generator on 24 May 2025 | sources/early-experiments/; account §18 |
| `CTW-Layout-Generator` is the first generator | HISTORY ch. 1; research/01 (cited) | preceded by the February 2025 spanning-tree page and the v0 "Capture the Wool Layout Generator" of 16 August 2025, whose algorithm it shares; no shared code shown | sources/early-experiments/; the clone's `Documentation.tsx` |
| Whether `ctw-layout-editor` and `MinecraftLayoutEditor` are one repository is open | HISTORY ch. 17; README; questions | the author thinks not; the record holds no repository of that name | account §18; research/18 |
| Nothing filled the commit gap from December 2025 to June 2026 but messages | HISTORY ch. 2 | CTWAnalysis from 31 January 2026: islands, triangles, skeleton graph, 2,452 matches processed, the May viewer and drawing tools | research/18 |
| The logging held 3,000 matches by March | HISTORY ch. 2 | 689 and 3,000 in his messages; 2,452 processed in the committed summary; 2,450 in the chart's daily table; about 4,000 by his memory, later "maybe 2700" | research/15, research/18; account §18, §21 |
| The match logs begin on 24 January 2026; the plugin's run through the pause is not recorded | HISTORY ch. 2, 3; timeline | the chart's first match is 18 January and its last 8 March, so the logging ran through the pause | account §21; sources/early-experiments/ |
| The 24 May 2025 chat is the earliest Claude in the history | HISTORY ch. 1 | the earliest recorded use of Claude is 24 May 2025; the 5 April 2025 graph experiment was ChatGPT (`gpt-4o`), in a conversation of 4 April found on 28 November | account §21; research/20 §14 |
| No long destroy match exists, which could read as no long match at all | HISTORY ch. 12 | still none on a destroy board of the project; ordinary capture-the-wool matches of over three hours are in the logged data of early 2026 | sources/early-experiments/ |
| The first v0 attachment, the open question | HISTORY ch. 1; questions | not recoverable without much searching; he assumes it was his algorithm idea | account §21 |
| The second attempt began with `pgm-map-studio` on 31 May | HISTORY ch. 2 | the viewer, region drawing and polygon islands were built in CTWAnalysis from 14 May; `pgm-map-studio` opened that evening | research/18 |
| The graph returned in the studio on 2 July after a first life in 2025 | HISTORY ch. 4 (now 5) | its fourth arrival, after February 2025, April 2025 and February 2026 | sources/early-experiments/; research/18 |
| That `711e539` carried the Base folders is inferred from timing | HISTORY ch. 4 (now 5); timeline; README | the author states it did, and that its message is Ruediger's joke about a stalemating map put into the dev phase | account §18 |
| Three people were at the 9–10 October viewing, place not recorded | HISTORY ch. 10 (now 11), ch. 17; account §13; README; questions | five, on mapdev: the author, Ruediger, TTtie, mitchiii and wylt | account §18 |
| The cancelled contest may be the map developer's (inference) | HISTORY ch. 11 (now 12), 17; timeline | it is, by the author | account §18 |
| Whether the evenings were all event rotations is open | HISTORY ch. 14 (now 15); README | the first two set by hand and later ones a rotation, by his belief | account §18 |
| Ruediger's alert of 27 September is a line in the search results | HISTORY ch. 8 (now 9) | the event channel's one announcement, 20:58 UTC, a minute before the first match, with its reactions | sources/slop-sunday-announcement/; account §19 |
| An inference joining a person of the staff chat to a person of the thread and the messages | HISTORY ch. 10, 15 | removed under the naming rule; nothing from the thread or the messages is attached to a staff-chat name | account §18 |
| The 20 September evening was hosted by TTtie, named with his thread posts | HISTORY ch. 8; timeline; research/17 | thread posts carry a role label; the host is not named from the thread | account §18 |
| Whether the AI Studio app changed after the repository's last commit was not known | HISTORY ch. 1 | the author's export of 28 November 2026 is identical to `ec9ca62` of 3 October 2025; the app calls no model (`sources/early-experiments/aistudio-ctw-map-generator-2025/`) |
| The 7 October 2025 AI Studio link was "a second app or a second share; which is not recorded" | HISTORY ch. 2 | a second project exists, "CTW Smart Map Editor", a manual graph editor with mirrored nodes and automatic node classes; the author confirms it is the 7 October link, and did not know of the unconnected Gemini analysis in it (account §24; `sources/early-experiments/aistudio-ctw-smart-map-editor-2025/`) |
| The first map imported in the browser editor on 6 November 2025 was Annealing | HISTORY ch. 2; timeline; research/18 (cited) | Agrostid, by the author's correction; no commit names the world, and the picture's 184 × 267 fits Agrostid's extent and no Annealing map's (inference) | account §25; research/19 §1 |
| "143" and "contaminated" are in no commit or file; what the 143 maps were is open | HISTORY ch. 3, 18; README; questions; research/18 | "contaminated" is in none, but `a624eb5` (19 March 2026) counts 143 of 177 maps whose terrain heights decoration above the build ceiling corrupted; not the stowaways | research/19 §2 |
| (not told) The leftover islands and Sam's word for them | HISTORY ch. 3 | three "remove stowaway" commits by Sam, 14–16 March 2026, on Agrostid, Mame and Wintertime; Golden Drought VI not in the record | account §25; research/19 §2 |
| The composer's concept is the author's, the boxes date from 10 July (nothing on how) | HISTORY ch. 6 | the teaching files of 5 July, the lane labelling and tablet sketches of 8 July, pgm-studio-mobile of 9 July and the messages of 9–11 July, in which he argued shapes with the model as it wrote the boxes | account §25; research/19 §3–§5; sources/july-2026-shapes/ |
| The film runs 17 min 33 s in 53 scenes; the short cut is 7 min 58 s | OUTLINE; README | 17 min 56 s in 55 scenes, with the stowaways (A2-S13) and the tablet sketches (A3-S11) added and five scenes shortened; the short cut's listed scenes add to 8 min 20 s by the storyboard's own durations, unchanged by this pass | storyboard.json |
| The history begins on 11 February 2025; twenty-one months | HISTORY title and ch. 1; README; timeline; OUTLINE; storyboard | it begins on 30 August 2024 with a Claude chat about capture the wool and a canvas of four tags, by the author's date ("Ja echt 2024"); twenty-seven months | account §26; research/20 §2 |
| The idea is first written down on 11 February 2025, and the graph begins there | HISTORY ch. 1, 5; README; OUTLINE | ChatGPT's spanning trees, written to his steps, came first, undated and most probably before 11 February; the message wrote the steps down as a plan | account §26; research/20 §3, §7 |
| Claude is first recorded on 24 May 2025 | HISTORY ch. 1; README; questions; storyboard (then A2-S6) | Claude on 30 August 2024 and 17 February 2025 (year inferred) by his compilation; 24 May 2025 is the earliest picture of Claude's work, and its screenshot is the script he kept made interactive | account §26; research/20 §2, §4, §6 |
| The April 2025 tool is not known, perhaps ChatGPT | HISTORY ch. 1; timeline | ChatGPT (`gpt-4o`), the conversation "Minecraft Pixel Text Build" of 4 April 2025, whose code carries the figure's title and colours | research/20 §5, §14 |
| (not told) Who wrote the first algorithms; "he brought the algorithm and v0, Gemini and Claude wrote the tools" | HISTORY ch. 1; OUTLINE | ChatGPT wrote the first code, from prompts that carry his steps ("Do not judge your own output.") | account §26; research/20 §3 |
| (not told) The first use of a model for a map XML | HISTORY ch. 1 | Claude on Pillars, 29 May 2025; the map credited "Claude Sonnet 4" for "intelligence" from that evening to 13 June 2026 | account §26; research/20 §10 |
| The schematic download of 12 October 2025 was made "with a friend" (nothing on how) | HISTORY ch. 2; timeline | a school and university friend, a game developer, not named; a WorldEdit schematic read in HxD and given to Claude with the NBT specification; a parser in JavaScript, then C#; the committed code is the writer `d961f6a`, and no schematic reader was ever committed | account §26; research/20 §9 |
| Who the friend of 10 October 2025 was is open | HISTORY ch. 18; README; questions | described by the author and not named; which commits he wrote stays open | account §26 |
| Golden Drought VI's 2023 committer, by name, against the author's "Reshif", open | HISTORY ch. 3, 18; README | one person, by the author on 28 November; only the handle is used | the author, 28 November |
| The film runs 17 min 56 s in 55 scenes; it begins "in February 2025, with a graph"; the short cut is 8 min 20 s | OUTLINE; README; storyboard | 18 min 25 s in 58 scenes: act A2 opens on the canvas of August 2024 (A2-S1) and ChatGPT's first spanning trees (A2-S2) and gains the hex dump (A2-S12), so A2's old S1–S14 are now S3–S11 and S13–S17; Pillars' credit joins A2-S8; six scenes shortened; the short cut, now A2-S3 and A2-S5, is 8 min 16 s | storyboard.json; research/20 |
| The ChatGPT conversation is undated, most probably before 11 February 2025 (inference) | HISTORY ch. 1, 18; timeline; README; OUTLINE; storyboard (A2-S2); questions | "Minecraft PvP Island Layout", 7 February 2025, 13:57–14:41 UTC, in his ChatGPT account | research/20 §13 |
| The 30 August 2024 chat rests on his date; its three artifacts could not be opened and have no pictures | HISTORY ch. 1, 18; README; timeline; OUTLINE; storyboard (A2-S1) | the chat's timestamps, 17:34–18:32 UTC, confirm the date; Claude proposed a "Floating Archipelago", he answered "Islands are not that good for gameplay.", gave it Townside Mini and Outback Mini, and got the canvas, which runs again from its saved code | research/20 §13; account §28; sources/early-experiments/claude-artifacts-rendered/ |
| "A picture of two maps" (unnamed) | HISTORY ch. 1 | two pictures, Townside Mini (a wool room at each end) and Outback Mini (two wools a side, the spawn in the middle) | account §28; research/20 §13 |
| 17 February: year inferred | HISTORY ch. 1, 18; timeline | 17 February 2025, the chat's own date | research/20 §13 |
| The R1–R11 chat and the script chat of 24 May, requirements first | HISTORY ch. 1; timeline | the script chat came first, 22:28 UTC on 23 May to 00:34 on 24 May; the requirements chat that morning, 05:43–09:26 | research/20 §13 |
| Claude first helped with Pillars' XML on 29 May | HISTORY ch. 1; timeline | the chat began at 20:31 UTC on 28 May and ended at 18:50 on 29 May; Ruediger wrote "chatgpt" first, a wrong entry, then the commit credited Claude | research/20 §13; research/15 §6; account §29 |
| The v0 attachment could not be the pasted ChatGPT conversation; what it was is unknown | HISTORY ch. 1, 18; timeline; questions | the 3 × 3 grid was his own specification of 15 August 2025, given to ChatGPT and Claude; v0's code is a "TypeScript port" carrying the ChatGPT version's gaps, so the attachment was most probably that script (inference) | research/20 §13 |
| `CTW-Layout-Generator` continues the v0 generator in algorithm and name, no shared code shown | HISTORY ch. 1; timeline | the chain is a specification: requirements written by Claude and ChatGPT on 24 September, the AI Studio app first opened on 25 September, the repository on 28 September | research/20 §13; sources/early-experiments/aistudio-apps-2026-11-28/ |
| The 7 October link is the CTW Smart Map Editor by the author's word; which app the 28 September link was is not stated | HISTORY ch. 2; timeline | the 28 September link is the generator and the 6/7 October link the Smart Map Editor, both missing from the AI Studio list because he migrated them on 28 November 2026; the Smart Map Editor link reached the map developer on 6 October | sources/early-experiments/aistudio-apps-2026-11-28/README.md |
| The parser chat fell between 10 and 12 October 2025 (inference) | HISTORY ch. 2, 18; timeline; README | 8 October 2025, 20:08 UTC; at 20:18 he asked for a C# writer, which the committed `SchematicWriter` of 12 October follows almost line for line | research/20 §13 |
| The editor is mostly his own code, as far as commit text can tell | HISTORY ch. 2, 14 | his commits, shaped in some thirty Claude chats; the schematic writer is Claude's artifact; Gemini apps of 12 October previewed thick lines | research/20 §13; sources/early-experiments/aistudio-apps-2026-11-28/ |
| Which commits the friend wrote, and who `michael` is, are open | HISTORY ch. 2, 18; README; questions | the friend wrote none; he looked after the author; both identities are the author's (inference, the PC commits here as `michael`) | account §28 |
| Nothing ran in the pause of December 2025 to February 2026 but the logging | HISTORY ch. 2 | four Claude chats on islands from 21 December, the ChatGPT chat and the AI Studio "Island Hull Visualizer" of 2 January 2026 | research/20 §13; sources/early-experiments/aistudio-apps-2026-11-28/ |
| "We are witnessing history and it's really boring." is a voice in the call, during Base 2-Island | HISTORY ch. 5; OUTLINE; storyboard (A1-S1) | Ruediger, at minute 54:14, between Base 2-Island and Base 4-Team | account §30; research/16 |
| "Better than Vauxite": somebody in the call, speaker open | HISTORY ch. 4, 18; research/16 | the author | account §30 |
| "10 human hours went into the maps" | HISTORY ch. 16 | posted with a picture of Millrace; his and Ruediger's work on it together | account §30; research/17 |
| The staff member's "no artistic value" taken at face value | HISTORY ch. 16 | meant ironically | account §30 |
| The "KI?" of 26 October was Ruediger's, about a contest map of his | research/15 §6 (first reading) | Minuyo's first reply when the author showed him his own fire-and-ice map | account §29; research/15 §6 |
| The film runs 18 min 25 s in 58 scenes; A2 opens on sketch frames of the canvas and the ChatGPT chat; the short cut is 8 min 16 s | OUTLINE; README; storyboard | 18 min 40 s in 62 scenes: A2 opens on the two pictures of 30 August 2024 (A2-S1) and the rebuilt canvas (A2-S2), the v0 scene uses the picture of 14 February 2025 (A2-S7), and the grid graph (A2-S8), Gemini's thick lines (A2-S15) and the hull visualizer (A2-S18) are added, so old A2-S1–S17 are now S2–S7, S9–S14, S16, S17, S19–S21; the short cut gains A2-S1 and is 8 min 28 s | storyboard.json; research/20 §13 |
| A Mirkholt wool room could be burnt out with flint and steel; the wool room was burnt | HISTORY ch. 15; questions | the forest near the wool room was set on fire; the wool room itself cannot burn | account §35; sessions list |
| Hollowmarch's void "which no transcript holds", cited to account §11 alone | HISTORY ch. 8 | the void is in his session list ("some players just fell into the void"); Hollowmarch is an example of a build zone not joining the islands, Cairnmeadow the destroy-the-monument map where it shows more | sessions list; account §12, §35 |
| (not told) The shape of Kilnholt Cut's tunnel | HISTORY ch. 9, 15; timeline; storyboard (A4-S8) | a diagonal connection between the two sides, walkable underground and above ground, found by players | account §35 |
| Whether Wandering U's match was recorded (implicitly open) | HISTORY ch. 7; storyboard (A4-S1, tagged record); OUTLINE | no recording exists; the scene is tagged staged and asks the author for nothing | account §35 |
| Which other maps had stowaways is open | HISTORY ch. 3, 18; README; questions | more had them; the three named were the most extreme cases | account §35 |
| The freeform instruction: "settled in form, his memory compressed" | HISTORY ch. 10, 18; timeline; questions | the "what if" sentence was the trigger, his prompt, from which freeform arose | account §35 |
| (not told) How and with what the fire-and-ice map was built, and why not in the studio | HISTORY ch. 12; timeline; questions | mostly by hand in the game, WorldEdit and Arceon's loft tool; the studio cannot make its forms and levels; Claude showed it in 3D and gave ideas, few of them good | account §35 |
| "The machines learned to execute almost everything"; the film closes on "what the tools have not taken over" (inference) | OUTLINE thesis, A6; storyboard (A6-S2, A6-S8) | his verdict: the studio is limited in fine detail and very strong for large concepts and planning, finer in agents' hands; the map is unusually many-layered; A6-S8 carries it, A6-S2 says it was built in the game | account §35; HISTORY ch. 17 |
| How far an agent carries the fire-and-ice concept in pgmvox, with new functions or without, "has not been tried" (inference); a three-board comparison is an option to ask the author about | HISTORY ch. 17; OUTLINE, decision 10; README; questions | declined by the author on 28 November; the branch already shows what had to be newly written, and research/21 sets each piece against what exists off it: ten exist, eight in part, six nowhere | account §36; research/21 |
| The studio "cannot make such forms and levels", stated as fact | storyboard (A6-S2); OUTLINE, A6 | his account; the record shows the levels, tunnels and stairwells can be stated off the branch and the lofted sheets cannot, so the line is attributed to him | account §35; research/21 §3 |
| All stairs, walls, fences, iron bars, doors, chests, torches, signs, water and lava are absent from the export, as the exporter's skip list | renders/hand-built/README.md | the skip list (61 ids) holds doors, torches, signs, water and lava among others; stairs, slabs, walls, fences, bars and chests are exported as stone-coloured blocks, which is why they come out as full blocks | research/21 §1 |
| (missing) Why capture the wool came first, a beat the author named | HISTORY ch. 2; STORY ch. 2 | added: the most structured layout, where the void steers player flow; every early tool was CTW-only and the simpler destroy mode came later | film/NEXT-history-film.md; account §3; research/01 |
| (missing) Trees are hard to generate; houses work well | HISTORY ch. 7; STORY ch. 7 | added: houses a parametric system from 11 August, 61 styles by 15 October; trees copied from hand-built ones instead of grown | film/NEXT-history-film.md; account §1; research/02 |
| (missing) Texturing: plain maps, then real block textures as a turning point, then map walls | HISTORY ch. 9; STORY ch. 9 | added: a block a texture as well as a colour on 9 September; the eye view in the game's block textures on 27 September; map walls dated 1 August | film/NEXT-history-film.md; research/02 |
| (missing) Rules and validation: better maps, but which rule causes which gain is not measured | HISTORY ch. 18; STORY ch. 18 | added: 125 rules served from 15 August, about 300 checked per map by his count; false findings removed on 9 September; a cost switch of 10 October with no committed result | film/NEXT-history-film.md; research/02, research/17 |
| "The 13 November freeze may continue the October pause; no record says so" (inference) | HISTORY ch. 11 | the October pause is of making and playing AI maps and names no generator; the freeze is a separate event with its own reason | account §38; research/23 §6 |
| (not told) Why the generator was frozen; "In the studio he froze the layout generator on 13 November" | HISTORY ch. 12 | frozen inside a pause of all new capabilities, a month after it stopped changing; not "too good": his ideas made it worse (the width round, reverted 2 h 36 min after it landed), so agents adapt its output | account §38; research/23 §2–§5 |
| "In October 2026 the maps had become good enough that the work paused. In November rockymine froze the layout generator" | STORY ch. 0 | the testing of AI maps paused; the generator was frozen since changing it had begun to make it worse | account §38; research/23 |
| "On 13 November rockymine froze the studio's layout generator." (no reason) | STORY ch. 12 | the freeze inside a pause of new features, the stop of a month before, the ideas that made it worse and the reverted width round, and agents told to adapt the output | account §38; research/23 |
| "The viewing ended in a pause." (of what, not said) | STORY ch. 11; HISTORY ch. 11 | a pause in making and playing AI maps | research/23 §6 |
| "the decision to pause because the maps were getting 'too good'"; "too good" account alone, without its subject | OUTLINE, A5 and *too thin to film* | a pause of the AI-map tests, not of the generator, frozen in November for a reason of its own | account §38; research/23 |
| (not told) The forms a layout was written in, and the letter grids | HISTORY ch. 1, 6, 18; STORY ch. 6 | squared paper, a mini layout in Minecraft, the plan, text; o/x, `t/v/w`, `t . w`, the plan as characters, the text twins; the teaching folder older than the letters | account §38; research/22 |
| (not told) How an adapted board is judged | HISTORY ch. 18; STORY ch. 18 | future work: validation and self-improvement loops after good and bad are defined; an evaluator and a feedback store exist, no loop | account §38; research/23 §5 |
| Account instalments: thirty-six, of 27 and 28 November | README; interview questions; HISTORY introduction | thirty-eight, of 27 to 29 November | author-account-2026-11-27.md |
| "From 21 December to 30 January no commit fell in any of rockymine's repositories" | STORY ch. 2 | none in the editor or the layout generator; `pgmlogger`, rockymine's own plugin, written through the winter to 25 January | research/25 §3; research/18 |
| "The pause he remembers is in every repository"; "no commit falls … in any of the four repositories" | HISTORY ch. 2; timeline | in the four repositories research/18 read; `pgmlogger` has commits on 9–13 December and 1–25 January | research/25 §3 |
| "the logging ran through the weeks without a commit. The plugin's own repository was not read." | HISTORY ch. 2 | read: 29 commits to 1.1.0 on 25 January 2026, none after; the logging ran through the pause's last weeks | research/25 |
| "a match-logging plugin", "the logger", "this PGM logging plugin" (unnamed) | HISTORY ch. 2, 3, 18; STORY ch. 2, 3, 18 | named `pgmlogger`, his own repository; what it records, players as numbers, and what the record does not show of its approval added | research/25; account §40 |
| "the plugin's repository was not read"; the logger repository not cloned | HISTORY ch. 18; README *What was not read*; research/18 limit | cloned and read; the open question is now its approval and removal | research/25 |
| "Where is the `pgmlogger` repository?" (open) | interview questions | answered: `github.com/rockymine/pgmlogger` | account §40; research/25 |
