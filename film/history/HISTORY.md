# Twenty-seven months of AI-made maps: August 2024 to November 2026

This is the history of how rockymine, with Ruediger_LP, a few friends on the Overcast Community server and a run of AI
models, set out to make PvP maps for PGM by machine, of what the tools he built for it became, and of how the players
who were handed the maps received them. It is written for a reader who was not there.

**Every claim cites the file it rests on.** `(research/NN)` is a file under `research/`; `(sessions/NN)` a session
write-up under `research/sessions/`; `(account §N)` the N-th instalment of the author's account of 27 and 28 November
2026 (`author-account-2026-11-27.md`), where §1 is the opening summary, §2 the additions later the same day, §3 to §38
the numbered instalments (§37 and §38 of 28 and 29 November, §41 of 10 December), and "squared-paper section" the section of that name; later instalments and the corrections
in the file supersede earlier ones. `(sessions list)` is the author's own description of each session in
`sources/sessions-named-by-the-author.md`; `(sources/early-experiments/)` the pictures he sent with §18 and §20, his
message of 11 February 2025, the v0 chat read from his link, the long message of his earliest chats sent with §26
(`2026-11-28-long-message-earliest-chats.txt`, read in research/20), and what was read in his own accounts on 28 November:
the Claude chats and artifacts behind his nine links and the indexes of his Claude and ChatGPT chats about maps
(`claude-links-2026-11-28/`), his AI Studio apps (`aistudio-apps-2026-11-28/`) and two artifacts built again from their
saved code (`claude-artifacts-rendered/`), read in research/20 §13. Two data sources recur: **the log** is the `#match-status` channel as read
into `sources/match-status/match-status-2026-06-01_2026-11-27.csv` (research/13); **the API** is the server's public
match record, of which the 388 public-server matches the log never posted are in
`sources/match-status/api-matches-not-in-match-status.csv` (research/16). Match start times below are the API's
`started_utc` unless marked; research/16's evening table gives some evenings by the first start and the last end.

**Three voices are kept apart.** **Record** is what a commit, a file, a published map, a server record, a recording,
a picture or a message holds. **Account** is what the author recalls. **Inference** is a reading made for this
history, with its basis named. Where record and account disagree, both are given and neither is silently preferred.

**Names follow the author's decision of 28 November.** The forum thread of 20–24 September and the author's direct
messages with four people are quoted without names: its posters appear as "the thread's opener", "one player", "a
second player" and so on, and the four as "the map developer", "an administrator", "the award show's
organiser" and "a developer of the website" (account §18). The author, Ruediger, TTtie's direct messages, the voices
of 2 July and the cleared staff chat of October keep their names.

**A word on the terms.** PGM is the plugin that runs competitive Minecraft maps, each described by a `map.xml`. In
Capture the Wool (CTW) a team carries the enemy's coloured wool to its own monument; in Destroy the Monument (DTM) and
Destroy the Core (DTC) teams break objectives. Many maps float in the void, and players bridge the gaps.
CommunityMaps and PublicMaps are the public repositories of about 350 such maps; a third, PrivateMaps, is private and
was read only through its commit feed. `mapdev` is the server's development server, which reports no matches;
`server-1` and `server-2` are the public ones. "The studio" is `pgm-studio`, the C# tool at the centre of the story;
"mapgen" is `pgm-studio-mapgen`, the repository where agents built boards with it. Before the studio came four
repositories of the author's, read for this history: `CTW-Layout-Generator`, `MinecraftLayoutEditor`, `CTWAnalysis`
and `pgm-map-studio` (research/01, research/18).

---

## 1. August 2024 to September 2025: a canvas of four tags, a spanning tree, a graph, chat tools, and a question in German

**Algorithmic map making predates the project by four years.** **Record:** five Annealing maps by rockymine,
Ruediger_LP and DerStiv sit in CommunityMaps, dated January 2021 to February 2023 (research/08). **Account:** they came
from his master's thesis on the travelling salesman problem, whose routes made shapes that were filled and decorated by
hand, in 2022; the idea then slept until late 2025 (account §3). **Record:** in March 2026 he wrote the same to a Claude
Code session: the outline of Annealing IV's largest island "the result of a random city set and optimal tour solution
using the annealing algorithm" from the solver visualisations of his thesis (`sources/early-experiments/`, the 20 March
picture). The record carries no word of the thesis in the maps themselves and spreads the series over three years. It also wakes
the idea earlier than late 2025: in August 2024.

**A model was first asked about a map's layout in July 2023, for analysis.** **Record:** the author's ChatGPT account,
read at his request on 28 November 2026, holds 1,251 chats from January 2023, of which 49 concern maps, layouts, graphs
and his tools. The earliest about a map's layout is "Minecraft PvP Map Visualization" of 24 July 2023, in which GPT-4's
code interpreter plotted a capture-the-wool `map.xml`'s regions from x and z; half a year earlier, on 22 January 2023,
he had asked it for a map name (research/20 §13; `sources/early-experiments/claude-links-2026-11-28/chatgpt-map-chats-index.md`).
**Account:** the chats about the travelling salesman problem in July 2024 belonged to his master's thesis, not to the
maps (account §28). **Inference:** reading maps with a model came a year before asking one to help make them.

**The history of making maps by machine begins on 30 August 2024, with a Claude chat about capture the wool.**
**Record:** the chat, "Designing Minecraft Levels for Overcast Community Server", holds 30 messages from 17:34 to 18:32
UTC on 30 August 2024, by its own timestamps, read from his account on 28 November 2026 (research/20 §13), so the date
he stressed, "30. August 2024. Ja echt 2024." (account §26), is the record's. He opened it with a description of the mode
as played on Overcast, beginning "Overcast offers a variety of Gamemodes for which Builders like myself create maps."
and ending "In general, the layout is symmetric." (research/20 §2). Claude's first concept was a "Floating
Archipelago": sky islands at twilight, three wools a team, "Randomly spawning updrafts", "Craftable elytra wings", and
"Some islands slowly move, changing the map's layout over time"
(`sources/early-experiments/claude-links-2026-11-28/artifact_8ac3d732.md`). At 17:58 he wrote back: "Islands are not
that good for gameplay. It is hard to make clear where players can build or not and players are spread to far from each
other." (research/20 §13).

**He then gave it two of his own maps to read, Townside Mini and Outback Mini.** **Record:** the chat's one attachment
survives as two pictures (`sources/early-experiments/claude-links-2026-11-28/2024-08-30-chat-image-1.png`, `-2.png`).
The first is a two-team map with one wool room at each far end; the second has two teams with two wools a side on the
outer arms and the spawn in the middle, under a wool-coloured marker (research/20 §13). Claude's "ASCII Schematic of CTW
Map Layout" is its reading of them: two wool rooms in each team's corners, a central area, and "Spawn points are located
between each team's wool rooms (not shown)" (`artifact_8344cf7b.txt`). **Account:** the first is Townside Mini, the
second Outback Mini, both his (account §28). **Inference:** the first maps a model was shown were small versions of his
own, and Outback is one of the maps he later named as reducing to a frontline and an H (chapter 2). **Record:** the
schematic is the first letter grid in the record, a picture of a map turned into a text diagram by a chat model; it is
also the one case the record holds of what he later describes as the model converting his drawings to text itself
(account §38), and it is of 2024, not of the studio (research/22 §1; the grids of 2026 are in chapter 6).

**At 18:13 he asked for a canvas to draw layouts on, and by 18:32 it painted and selected.** **Record:** "Are you able
to create me a web program where I can create layouts with? The simplest approach would be to create a canvas grid
where the user can mark specific areas and assign them with different tags that are distinguished by color." The tags
were four: Woolroom, Spawn, Buildable Void and Lane (account §26; research/20 §2). The artifact that came of it, "CTW
Layout Designer (With Basic Selection)", is a 20 × 20 grid with the buttons Empty, Woolroom, Spawn, Buildable Void,
Lane and Select and a "Clear Grid" button; within the chat it grew a drag-to-paint mode and the selection tool
(research/20 §13; `artifact_cf9533ef.jsx`). Built again from its saved code on 28 November 2026, it runs; the cells in
the painted picture were filled that day to show the tool, not by him
(`sources/early-experiments/claude-artifacts-rendered/`). **Account:** "Ein Klickbarer prototyp. Sicher einer der
ersten!", a clickable prototype, surely one of the first (account §26). **Inference:** the four tags come back five months
later, when he told samschaap he had thought of documenting layouts in a spreadsheet "where I put different letters
for void, lane, wool, and spawn" (`sources/early-experiments/`). The canvas is the first form of the drawing tool that
MinecraftLayoutEditor, the plan editor and the studio became.

**The first algorithms in code were ChatGPT's, written to his steps, on 7 February 2025.** **Record:** the conversation
is in his ChatGPT account as "Minecraft PvP Island Layout", GPT-4o, 31 messages from 13:57 to 14:41 UTC on 7 February
2025, word for word the one he pasted into a Claude chat of 15 August 2025 with the note "der zeigt das chatgpt die
ersten Algorithmen geschrieben hat", which shows ChatGPT wrote the first algorithms (research/20 §3, §13; account §26).
It opens: "Help me create an algorithm. The algorithm should be used to create a custom layout for a minecraft pvp map
with floating cubic islands." On a 15 × 15 grid ChatGPT placed random island points, joined them in a minimum spanning
tree over Manhattan distances with networkx and drew it in matplotlib. Each next step was his: the tree as "one
connected island" of narrow lanes, random lines cutting it into void gaps, the points renamed "Fix Point" and the edges
"Lane", each point labelled with its distance from the tree's nearest end, and, when three trees came out as one tree
three times, "a new idea": several trees from separate sets of points that never intersect, skipping an edge where they
would. ChatGPT wrote every line of code, and twice its test did less than he asked, a bounding box for a crossing and a
shared edge for an intersection. When it praised its output he wrote: "Do not judge your own output." and, before it,
"I am the one who can judge whether this could serve as a good layout." (research/20 §3). Four minutes after its last
answer, at 14:45, a Claude chat, "Generating Non-Intersecting Minimum Spanning Trees", opened with the conversation's
last function and "Unfortunately the code is not working"; the next day a ChatGPT chat asked which algorithms connect a
picture's nodes into a graph (research/20 §13). **Account:** the algorithmic steps were his and a model wrote them, as
he put it of the Gemini tool in September 2025: "I kind of came up with some algorithmic steps for creating the layouts
and it simply made it" (research/17).

**On 11 February 2025 he wrote the steps down as a plan, around a spanning tree.** **Record:** that day he sent samschaap
"Potential Algorithm steps": generate nodes along a grid; "Create Spanning Tree. Heavily favor straight edges along
grid cells over diagonal ones (all maps can be reduced to a mini layout that uses only straight edges and only right
angles)"; add edges "to allow some cycles"; "Disect spanning graph in some places", because many maps have islands "to
force players to bridge the void and create some additional choke points"; turn the graph into a grid that wave
function collapse can work with. Beside it stood a "Data survey": a minimal representation, in 1×1 grid cells, "of all
my ctw maps (and ruedigers)", with spanning tree, cut-offs and added cycle edges marked on each
(`sources/early-experiments/2025-02-11-message-to-samschaap.md`; account §20). It came four days after the ChatGPT
conversation, whose closing idea it describes the page below as doing.

**The first hosted prototype of the algorithm was a v0 page that built spanning trees.** **Record:** the same message links
`v0-occ-mapmaking-tools-b63noa.vercel.app`, which, by his description, asks for a grid size and a node count, connects
the nodes in a minimum spanning tree or several, skips an edge that collides with an earlier graph's, and shades the
cells "to make it more blocky and resemble an arbitrary occ map layout"; his summary of it on 28 November: "So the
earliest v0 prototype made rsts" (`sources/early-experiments/`; account §20). The page still runs: titled "Random
Spanning Tree Visualization", it asks for a grid width and height, "Nodes per Tree" and two to four trees, offers six
ways to place nodes, among them symmetrical vertical, symmetrical horizontal, grid-like and radial, and fills the grid
cells along each tree's edges in that tree's colour (`sources/early-experiments/v0-prototype-2025-02/`). One picture of
its output from February 2025 survives: on 14 February he gave a Claude chat, "Generating Grid Node Coordinates", a
screenshot named `randomspanningtrees3ge872.png`, a single tree of six nodes drawn in blue with right angles on a
20 × 20 grid; the page's "Download Image" button names its files `random-spanning-trees-` plus six characters
(research/20 §13; `sources/early-experiments/claude-links-2026-11-28/2025-02-14-randomspanningtrees3ge872.png`).
**Account:** he assumes the screenshot is from the v0 page (account §28).

**Asked whether it would be trained, he said rules.** **Record:** samschaap asked "Nice, so it will be 'trained' with
existing maps?"; he answered "That's the idea. At the very least I want to document my maps in a simple format to
figure out better ways to describe rules for spanning tree generation etc. I think an educated, rule-based approach is
more likely for me to achieve than actual training." He showed Townside three ways: one team's side from above, the same
side as a grid of blocks, stone for lane and black for void with one red and one white cell, and that grid as a graph
of redstone torches and dust, "where the green carpet represents an additional edge that would not be present in a RST"
(`sources/early-experiments/`). **Inference:** the graph with its cut-offs and cycle edges is the shape that returns in
April 2025, in the skeleton graph of February 2026 and in the studio's generator (chapters 3, 5); the rule-based line
stands nineteen months before his forum answer that "No actual map data is being used to train anything" (chapter 16).

**On 17 February 2025 a Claude artifact coloured a spanning tree's cells.** **Record:** the chat "Custom Graph Drawing
in a 10x10 Grid" ran from 21:09 to 23:15 UTC on 17 February 2025 (research/20 §13). His prompt: "Please implement a set
of functions to draw a custom graph in a grid of 10x10 cells." Five random cells in black, a "Manhattan" distance that
allows "only one 90 degree turn within the path that connects two nodes", a minimum spanning tree of the shortest such
paths, its cells in blue (account §26; research/20 §4). The artifact, "Custom Grid Graph Visualization", runs again from
its saved code: a 10 × 10 grid, five black points, blue cells and a "Generate New Graph" button
(`sources/early-experiments/claude-artifacts-rendered/2025-02-17-custom-grid-graph.png`, one random draw of 28 November
2026). The next morning a Claude chat drew the regions of three `map.xml` files from x and z (research/20 §13).
**Inference:** the prompt follows the v0 page by six days, with the page's default 10 × 10 grid, and makes a rule of the
message's "straight edges along grid cells" (research/20 §4).

**On 5 April 2025 the graph was drawn in matplotlib.** **Record:** a matplotlib figure titled
"Multiple 1-Team PvP Layouts (Improved Graph Connections)" shows four layouts, each one team's ground: grey nodes in six
to eight rows and three columns, labelled L, C and R by count, a cyan node on top, two red nodes off the sides, and a
few edges drawn green (`sources/early-experiments/`). **Account:** "irgendein Experiment mit Graphen", some experiment
with graphs (account §18); the tool is not known, it may have been ChatGPT, which he still used then, and he tried all the
models of the time (account §21). **Record:** no commit, file or message of the four early repositories holds it
(research/18 §4); the green edges recall the cycle edges of February. What the colours meant is not written on the
figure. No code in his compilation draws it: none of the ten ChatGPT figures and none of the May script's titles
matches, and every one of them draws axes, a grid and a legend, which this figure has not (research/20 §5); neither
chat index has a chat between 18 February and 23 May 2025 about maps (research/20 §13). **Inference:** a matplotlib
figure was made in Python; the rows and three columns of one team's half are the grid the later generators cut.
ChatGPT had drawn his spanning trees in matplotlib with titles of the same kind ("Minecraft PvP Map - Non-Intersecting
MSTs"), which makes it the likelier tool; the record does not name one.

**The figure is ChatGPT's, from a conversation of 4 April 2025 found on 28 November.** **Record:** the conversation
"Minecraft Pixel Text Build", 21:22–23:04 UTC, every answer by `gpt-4o`, wrote the version with the figure's
super-title at 00:53 German time on 5 April. In it he asked to be interviewed ("You ask specific questions (one by one)
and I answer them"), described a match from the frontline to the skybridge, attached three wool layouts built in
Minecraft (Oaken Meadow, Last Overcastian, Columbia: the small layouts mapmakers planned with before scaling
up, account §31) and said "Think of the map as a graph of nodes". The code gives the colours: grey lane, lime bridgeable edge,
cyan spawn, red objective (research/20 §14; `sources/early-experiments/chatgpt-2025-04-04/`).

**On 24 May 2025 a Claude chat drew two teams and a void between them.** **Record:** the chat "Python Script for
Generating Mirrored Game Level Layouts" ran from 22:28 UTC on 23 May to 00:34 on 24 May, 00:28 to 02:34 by his German
clock (research/20 §13). He asked for "a python script with visualization capabilities for level design" that would
"generate layouts based on nodes and edges". The script he kept places one team's objectives, a spawn between them,
lane intersections and two void access points, joins them with right-angled lanes, mirrors the half and links the
access points across a void strip (account §26; research/20 §6). A tablet screenshot, its status bar reading Saturday 24
May, 01:39, shows the same chat's artifact, "Interactive Level Design Visualizer", version 6 of 6: a "Level Design
Generator" with two objectives per team and a "Medium (24x12)" map; Team A and Team B stand either side of a grey strip
marked VOID; blue lanes run from each spawn through lane intersections to "void access points" at the strip's edge, and
dashed red "void connections" cross it (`sources/early-experiments/`; `claude-links-2026-11-28/artifact_45ccee94.txt`).
That morning, from 05:43 to 09:26 UTC, a second chat opened with eleven numbered requirements for "an application to
randomly generate level designs for a game with two teams", from "R1 Levels are mirrored along one axis to ensure
fairness for teams." to R11, paths that meet rather than run in parallel to the axis, and asked Claude to plan before
building; that evening a third made a capture-the-flag version (research/20 §6, §13;
`claude-links-2026-11-28/share_50b3543f.txt`). **Account:** these were experiments with Claude in the chat; "da gab es
noch kein Claude Code, soweit ich mich entsinne", there was no Claude Code yet as far as he remembers (account §18).
**Record:** nothing of it is in a repository (research/18 §4). It is the earliest picture of Claude's work taken at the
time, thirteen months before the studio, though not the earliest use of Claude, which is the chat of August 2024.

**On 28 and 29 May 2025 Claude helped with a map's XML, and the map credited it.** **Account:** "Am 29. Mai erstmals
probiert claude einzusetzen um Beim Schreiben einer xml zu helfen. Das ist ziemlich sicher meine 'Pillars' map.", on 29
May he first tried Claude to help write an XML, quite surely for his Pillars map (account §26). **Record:** the chat "3D
Coordinate Points" began at 20:31 UTC on 28 May 2025 with "please surround each of these coordinates with a
<point></point>", went on to eight distinct team colours, regions, spawns and a random item kit, and ended at 18:50 UTC
on 29 May with turning the points into cylinders (research/20 §13; `claude-links-2026-11-28/share_194f088a.txt`).
Pillars is a blitz map in CommunityMaps by rockymine, `<created>` 28 May 2025, with Pablete1234 credited for XML;
Ruediger committed "Pillars 1.0.0" at 21:24 (+02:00) on 29 May 2025, 34 minutes after the chat's last message. At 20:40
UTC Ruediger had written him a contributor line for "chatgpt"; at 22:48 (+02:00) the third commit of the evening added
the line "Claude Sonnet 4" with the contribution "intelligence", beside Ruediger_LP's "mental help". The line stayed
until June 2026 (research/20 §10; research/15 §6). **Account:** Ruediger will have put the credits in; the author used
ChatGPT and Claude, in the end Claude, and "chatgpt" was most likely a first wrong entry, corrected. Ruediger commits
for him because he is a builder, not a map developer, and builders reach only the builders' Dropbox, not GitHub
(account §29). **Inference:** Pillars named a model among its credits fourteen months before Kuusepuu CTC (chapter 6), on
the evening it was first committed.

**On 15 August 2025 he wrote his own 3 × 3 grid and gave it to two models.** **Record:** that evening he pasted the
ChatGPT conversation of February into a Claude chat, "Capture the Wool Map Algorithm" (21:02 UTC), and into a ChatGPT
chat, "Rendered CTW layout" (21:03, GPT-5). In ChatGPT at 22:11, refined at 22:30, and in Claude at 22:30, he wrote the
same redesign: one side split into three rows and three columns, the wools in the top- and bottom-left cells, the spawn
middle-left, two or three frontlines on the right, connectors in the middle cells, rectilinear paths, then the flip. He
kept working on it in ChatGPT until 11:31 the next morning: gaps along the frontline only in the middle and right
columns, mirrored top to bottom "to ensure similar difficulties in attacking either wool", `max_gap_len=2`,
`max_total_gaps=3`, and a function returning the layout's coordinates. Claude's version of that evening has no gaps.
Earlier the same evening four short chats with both models had asked for an SVG of one team's half of a map (research/20
§13).

**On 16 August 2025 v0 ported the ChatGPT script, and he named the generator.** **Record:** the v0 chat "Layout
generation app" holds seventeen messages of his from 21:31 to 23:11 UTC, a hundred minutes, to the model `v0-max`. The
first carries one attachment and asks to "implement this layout generation as a web application with configurable
parameters, visualization, and export" (`sources/early-experiments/v0-chat-2025-08-16.md`). A Claude chat of 22:58 that
night debugs the v0 code, whose generator file is headed "TypeScript port of the Python tactical layout generator" and
takes a `maxTotalGaps` parameter (research/20 §13). **Account:** he could not say what the attachment was; he assumed he
had described his idea and asked questions elsewhere first (account §21). **Inference:** the attachment was the ChatGPT
script of 15 and 16 August, since v0's code carries its gaps and Claude's version had none (research/20 §13). At 21:54
he renamed the app "Capture the Wool Layout Generator". Most of the rest is a fight over symmetry ("I never asked for
'Independent Sides' Mode. This does not even make sense."), until "Great. It finally works." at 22:19; then a
step-by-step debug display, an "upscaled" display that fills cells instead of drawing points, and a second way of
cutting the initial random 3×3 grid, "Row-independent Columns". Times on an assistant message show the chat was used
again on 24 September from 22:10 to 22:15 UTC (`sources/early-experiments/v0-chat-2025-08-16.md`). The v0 account is out
of reach, opened with a university address he no longer has (research/20 §13). **Account:** why v0 and then other tools:
in 2025 the models were not far enough; in a single chat a model could not always produce whole functions or whole
connected pieces of code. v0 was the first solution he knew that created several files belonging together and hosted
the prototype; Gemini offered the same and was an alternative, and later he changed to Claude and stayed with it
(account §21).

**On 24 September the grid became a requirements document, and the next day Gemini built it.** **Record:** at 22:16 UTC,
a minute after his last use of the v0 chat, a Claude chat, "Minecraft tactical grid generation algorithm", wrote the 3 × 3
steps up as requirements, with lanes "between 8 and 16 blocks wide"; at 23:16 a ChatGPT chat, "CTW map layout
generator", trimmed the document for developers (research/20 §13). His Google AI Studio list has a "Minecraft CTW Map
Generator" first opened on 25 September 2025 and last changed that day: a "CTW Generator" with a team area's width and
height, a seed, "Symmetry Mode" Mirror and "Grid Mode" Standard, drawing a mirrored 3 × 3 layout of wools, spawn,
frontline entries and dashed crossings (`sources/early-experiments/aistudio-apps-2026-11-28/`, its first picture).
`CTW-Layout-Generator` was opened in git at 00:42 UTC on 28 September 2025, its app titled "Minecraft CTW Map
Generator", its documentation dividing "each team's territory" into "a 3x3 grid of zones", with a grid mode "Standard"
or "Row-Independent" and a symmetry mode "Mirror" or "Rotation" (the clone's `metadata.json` and
`components/Documentation.tsx`; research/01). The link he sent the map developer on 28 September, `1hrvcpx…`, is the
one in the repository's README; it and the October link below are missing from the AI Studio list because he moved both
apps to its new format when he opened them on the night of 27 to 28 November 2026, which gave them new ids
(`sources/early-experiments/aistudio-apps-2026-11-28/README.md`; account §22–23). **Inference:** the algorithm went from
his specification of 15 August through ChatGPT's script and v0's port to a written requirement and Gemini's app, in
six weeks and four tools; v0's code is not in the repository, which begins with an AI Studio README, so what travelled
was the specification, not the code.

**The AI Studio app still stands where it stood on 3 October 2025.** **Record:** the author's export of the app of
28 November 2026 is the repository file for file: every source file is identical to its last commit, `ec9ca62` of
3 October 2025, and the four files that differ are the README, the metadata and two build files. The app has two tabs,
a "Generator" that draws nodes, lanes and dashed void crossings for two or four teams from a seed and saves JSON, and a
"Manual Editor" in three steps with a background image to trace. Its code calls no model: Gemini wrote it, and a seeded
generator makes the layouts (`sources/early-experiments/aistudio-ctw-map-generator-2025/`). **Account:** he had to
migrate the app and no longer has the chat it was made in (account §22); of his apps of 2025, none keeps its
conversation with Gemini (`sources/early-experiments/aistudio-apps-2026-11-28/README.md`).

**The first statement of an AI making maps from data is Ruediger's.** **Record:** on 26 September 2025, answering a
screenshot of the Gemini tool, Ruediger wrote "ich frag mich ja wann der erste alle maps eincannt und ne ki anhand der
daten eine eigene map erstellen lässt", I do wonder when somebody will scan in all the maps and have an AI make a map of
its own from the data (research/15; account §18). The screenshot came a day after the app was first opened and two days
before the repository's first commit. On 28 September the author showed the tool to the map developer: "it was made
using gemini. I kind of came up with some algorithmic steps for creating the layouts and it simply made it"
(research/17). On 29 September he wrote to Ruediger "vielleicht kommt man damit in richtig ki generierung", maybe this
leads into real AI generation (research/15). By 1 October the repository held a seeded generator whose node types were
`SPAWN`, `WOOL`, `HUB`, `FRONT_LINE` and `CENTER_HUB`, exporting only JSON; on 3 October a step-wise manual editor; and
nothing after that day (research/01). **Inference:** the idea of generating layouts was his from August 2024, and the
steps from February 2025; what Ruediger first put into words was the later direction, an AI that learns from every map.

## 2. October 2025 to January 2026: an editor of his own, blocks without hands, and a pause

**In the first week of October 2025 Gemini wrote him a run of editors.** **Record:** his AI Studio list has, after the
generator of 25 September, a "CTW Map Editor" and a "CTW Smart Map Editor" first opened on 5 October, a "Smart Map
Editor for Game Designers" on 6 October, an empty grid split by a dashed mirror line, and a "React Flow Grid Editor" on
7 October, the day a ChatGPT chat dealt with removing a node box in ReactFlow; between 21:10 on 6 October and 16:59 on
7 October a Claude chat, "Graph node and edge manipulation", took screenshots and a `My_CTW_Map.json`
(`sources/early-experiments/aistudio-apps-2026-11-28/`; research/20 §13; the chat indexes). The Smart Map Editor,
exported by him on 28 November 2026, is a manual editor for a layout as a graph. Every node and edge placed is mirrored
for the other team; the author places spawns, wool rooms and intersections, and "Auto-Classify Nodes" names the rest
from the graph, a hub for three or more edges, a frontline for exactly one, a scaffold otherwise, an entry beside a wool
room or a spawn. A file that would send the layout to `gemini-2.5-flash` for a designer's critique is written but
connected to nothing (`sources/early-experiments/aistudio-ctw-smart-map-editor-2025/`).

**Its link went to the map developer on 6 October and to Ruediger on 7 October.** **Record:** the link `1IAQbOR…`
reached Ruediger on 7 October with "nur manueller editor. klappt auch ganz gut am telefon", only a manual editor, works
quite well on the phone too (account §18); by the AI Studio README it went to the map developer the day before. It is
the CTW Smart Map Editor, moved to AI Studio's new format with a new id when the author opened it on the night of 27 to
28 November 2026, which is why the old id is not in his list
(`sources/early-experiments/aistudio-apps-2026-11-28/README.md`; account §22–23). **Account:** that it holds an analysis
by Gemini was new to him on 28 November 2026, so he never ran it, and he does not think a model of that time, knowing
nothing of the game, would have delivered much (account §24). The same day he told the map developer that he had moved
the tool into his own repository, `ctw-layout-editor`, mostly written with Claude's VS Code extension (research/17).
**Account:** that repository is probably not MinecraftLayoutEditor, "sicherlich wird das ein anderes sein" (account
§18). **Record:** no repository and no string of that name is in the record (research/18 §2); a ChatGPT chat of 3 to 7
October is titled "CTW layout editor guide" (the ChatGPT index).

**The schematic code began on 8 October with a hex dump read to Claude.** **Record:** the chat "Hex file schema
details" opens at 20:08 UTC on 8 October 2025 with "Can you tell me what this hex file says?", the bytes and "Here is
the NBT specification." (`sources/early-experiments/claude-links-2026-11-28/share_013e84a5.txt`). The bytes decode to a
compound `Schematic` of width 3, length 3 and height 1, `Materials` "Alpha", WorldEdit's origin and offset, `Platform`
"bukkit", nine blocks of id 7, bedrock, and empty lists of tile entities and entities (research/20 §9). At 20:15 he asked
for a parser, and at 20:18 for "a c# class library that can write schematic files", which is the chat's published
artifact, "C# Schematic Writer Library". The chat ran on to 14 October with turning edges into blocks, layers of bedrock
and stone, thick lines and pruning (research/20 §13). **Account:** a very good friend from school and university helped
him on MinecraftLayoutEditor, a game developer, "ein ziemliches coding Guru", who had tutored him for his master's
thesis; he is not named. Together they opened a schematic file in HxD, a hex editor he had not known, found the
format's public specification, and gave both to Claude; after the explanation came "Based on this information can you
write me a parser?", answered first in JavaScript and, when they asked, in C#
(account §26). **Record against it:** on 9 October at 15:55 he opened a Claude chat with "Heute möchte ich mit einem
Kumpel der super programmieren kann anfangen", today I want to start with a friend who can really program (research/20
§13). **Account:** on 8 October he was already in a call with the friend, and they sat together on several days of that
week. That day the friend found the documentation of the schematic format through the Wayback Machine; the author gave
everything from their research to Claude himself, the friend not being directly at the chat, and was then helped with
building the result in (account §32–33). The "heute" of 9 October therefore marks a day of working together, not the
first. The parser never ran: they began with it only to see whether Claude understood the format at all, and what
reached the editor was the writer, since the aim was to write the map (account §34).

**What reached the repository on 12 October was Claude's writer.** **Record:** the repository has no schematic reader at
any time. `d961f6a`, 00:13 (+02:00) on 12 October, "change node highlight, add schematic creation and download", adds
a `SchematicWriter` that has the artifact's private write methods almost line for line, renamed from `NBTWriter` and
without the WorldEdit keys (research/20 §9, §13). That same 12 October he opened two apps in AI Studio: a "Schematic
Designer", a dark grid with a line width, a grid toggle and a preview toggle, and a "Thick Line Grid Preview", "Thick
Line Variations on a 20×20 Grid", one line drawn with a square, a diamond and a disc brush, a "Chebyshev", a "Manhattan"
and a "Euclidean" brush, under one thickness slider (`sources/early-experiments/aistudio-apps-2026-11-28/`). At 20:05
that evening the editor took "render edges with bresenham", each edge a line of blocks (research/18). **Inference:** the
schematic writer came from the Claude chat of 8 October, and the question how thick a line of blocks should be was
put to Gemini as a picture the day the editor first wrote one; his own commits joined the pieces.

**MinecraftLayoutEditor turned a drawn graph into blocks within two days.** **Record:** on the night of 9 to 10 October
a Claude chat, "Minecraft layout editor project", already held `Graph.cs`, `Node.cs`, `Edge.cs` and a `Home.razor`
(the Claude index); the C# solution opens in git at 14:29 (+02:00) on 10 October 2025 around a `Graph` of typed nodes;
at 01:04 on 11 October it gains "symmetry, mirror, rotate, snap to canvas"; at 00:13 on 12 October the schematic
download, and at 20:05 the Bresenham edges (research/01, research/18). On 10 October he told the map developer he was
working on it with a friend and writing `.schematic` files without WorldEdit (research/17), and a ChatGPT chat of 10–11
October, "CTW Layout in Minecraft", was guided by a friend he had studied with (research/20 §13). **Account:** he sent
Ruediger the first screenshots on 11 October, and a day later Ruediger was fascinated to hear that blocks no longer had
to be placed by hand (account §18).

**The friend wrote no commits; he looked after the author.** **Account:** the friend gave real help with the development
and looked after him while he could not yet see his way through it, and saw through it faster. Alongside, the author had
Claude chats explain smaller functions. At some point Claude was simply better, so he stopped developing himself and
took over the looking-after instead, which was difficult at times; he does not count it as important (account §28).
**Record:** two committer identities, `michael` and `rockymine`, appear on the same days (research/01); the author's PC
commits to this history as `michael` (this repository's log). **Inference:** both identities are the author's.

**The editor reads as his own code, and the record agrees only as far as commit text can.** **Account:** "weiterhin der
größtenteils eigene Code", still mostly his own code (account §18). **Record:** every commit before July 2026 is by a
human identity, none carries a `Co-Authored-By` trailer, and the October commits are small steps, "Implement zoom",
"Implement panning"; the one large block with a named assistant origin is the world importer (research/18 §2). Behind
the commits stand 30 Claude chats of 6 October to 19 November 2025, most about the editor and many with its source
files attached (the Claude index), and the schematic writer of 12 October is Claude's artifact (research/20 §13).
**Inference:** the code was typed into his repository by him and shaped in chats; "his own" holds for the commits and
for the design, less for the lines.

**Capture the wool came first because its layout is the most structured, and the void steers the players.**
**Record:** every early repository is for capture the wool alone, and the studio's first destroy work, of 15 July 2026,
calls destroy the monument simpler than wool (research/01). A pamphlet of 5 June 2026 calls the ground plane "the
map's navigational grammar"; a commit of 9 August says a void's routing options "last the whole match" (research/01).
**Account (brief):** the most structured layout, where the void steers player flow; the first idea was to read a map
as a graph (film/NEXT-history-film.md). Asked why, he named the frontline and H that nearly every map reduces to
(account §3). **Inference:** structure, not ease, set the order, since the simpler mode came later (research/01).

**The graph came from a joke about sameness.** **Account:** nearly every map reduces to a frontline and an H, as Race for
Victory 2, Two Tier and his own Outback do; his editor drew edges with a width and a height, rotatable, with no
rectangle, and he sketched maps on paper as nodes and edges (account §3). **Record:** the edge had a map-wide lane width
and thickness rather than its own (research/08); Outback is his, the other two are older maps by others (research/08).
On 30 October a ChatGPT chat, "Graphentheorie in Minecraft", took up a mathematician friend's remark that his nodes and
edges are topology (research/20 §13).

**On 4 November the first layout he thought okay stood in a world.** **Account:** he drew it himself in the browser and
imported it on the mapmaker server (account §18). **Record:** the picture shows two grey stone landmasses with arms and
stepped edges facing each other across a gap (`sources/early-experiments/`); no commit names it, and that day's commits
are a renderer change and a new test layout (research/18 §2). On 5 November a model fixed the editor's rendering, 84,000
blocks drawn in 64 ms instead of 960, and he wrote to Ruediger "ki hat gerade alle meine probleme gefixt und jetzt muss
ich das irgendwie alles nachvollziehen", AI just fixed all my problems and now I somehow have to follow all of it
(research/15 §6; account §30).

**On 6 November it read a real world, with two models named.** **Account:** the first map he imported was
Agrostid, an old map of his, not Annealing as he first said (account §25, correcting §18), showing a few XML regions
(account §18). **Record:** no commit, file or string of the editor names the world imported; the picture of that day
holds a width of 184 and a height of 267, which the importer computes from a world's extent. **Inference:** Agrostid's
`map.xml` reaches 60 blocks from 0,0 on x and 102 on z, which gives 184 by 268, and none of the five Annealing maps
gives those numbers, so the picture supports the correction without proving it (research/19 §1). **Record:** `d2c4bc3`,
03:20 on 6 November, "working import of .leveldat and .mca files (claude & grok)", a world importer of 621 lines, the
first models named in any commit (research/01); a Claude chat on synchronous reads in Blazor runs from 00:55 that night
to 8 November (the Claude index). The picture of that day shows the editor's own labels, "Import World (Region Files +
level.dat)" with five files chosen, and blocks without a region overlay; XML import and region rendering arrive at
00:17 and 00:40 on 10 November (research/18 §2). So the XML regions he remembers on the 6th are of the 10th. Region
editing followed on 12 and 17–18 November; the main branch stops on 16 November, and the last human commit is "ui
improvements (claude)" on 20 December (research/18).

**The pause he remembers is in four repositories, but not in the chats or in the logger.** **Account:** from December a
small pause, "bis Februar auf jeden Fall", until February at least (account §18). **Record:** no commit falls between 21
December 2025 and 30 January 2026 in CTWAnalysis, MinecraftLayoutEditor, CTW-Layout-Generator or pgm-map-studio, the
four repositories research/18 read. On 9 December he told Ruediger that Claude had written a match-logging plugin well,
"claude hat gut gearbeitet" (research/15); the plugin is his own repository, `pgmlogger`
(`github.com/rockymine/pgmlogger`), whose first commit, "set up pgmlogger plugin", is of the same day, and whose 29
commits fall on 9–13 December and 1–25 January and end with version 1.1.0 on 25 January 2026 (research/25 §3). So the
logger was being written through the winter, eight of its commits by Applenick from 1 January (research/25 §3). Its
Claude chat runs from 7 December 2025 to 25 January 2026 in 185 messages (research/20 §13). From 21 to 31 December four Claude chats read regions, block positions
and region files and identified the islands of a map, the analysis that became CTWAnalysis, and on 2 January 2026 he
opened a ChatGPT chat, "Polygon Hull Simplification", and the same day an AI Studio app, "Minecraft Island Hull
Visualizer" (research/20 §13; `sources/early-experiments/aistudio-apps-2026-11-28/`). That app, the only one of his to
keep its Gemini conversation, holds his prompt, a CSV of an island's outline blocks, and two rounds of changes; it
draws one island four ways, a "Smart Voxel Outline", a "Greedy Sequence", a "Convex Hull" and "Douglas-Peucker", and
reports an internal void detected. Match files dated 24 January 2026 exist (research/18), and the author's chart of the
logged matches has its first match on 18 January 2026 and its last on 8 March
(`sources/early-experiments/2026-ctw-match-activity.md`; account §21), so the logging ran through the last weeks of the
pause; the plugin's code changed no further after 25 January (research/25 §3, §6). **Inference:** the weeks without
commits in the four repositories were the start of island detection, in chats and a Gemini app, before any of it
reached a repository, beside the logger's last commits.

## 3. January to June 2026: play data, islands, the graph again, and a viewer that became a studio

**The months the editor leaves empty were spent on play data.** **Account:** the logger recorded who captured a wool
when and how players moved, to understand how ordinary maps play and possibly for generation later; about 4,000 games
were collected, and from the positions alone a map's layout could be read (account §18). **Record:** the picture is a
cloud of blue points in the shape of a map (`sources/early-experiments/`), the kind of output the `trace` command of 3
February makes; his "Map Traces" feature, which told void from build region, is named in no commit (research/18). In
the summer he put it his own way: "It all started with this PGM logging plugin that was kind of controversial a little
bit" (2 July 2026, research/16; the plugin is `pgmlogger`), and to an administrator on 29 May "the whole project is kind
of an offspring from the logging experiment" (research/17). The logging itself ended in March 2026 (research/17); the
chart's last day is 8 March (account §21).

**What `pgmlogger` recorded is in its code, and a player appears in it as a number.** **Record:** it is a Bukkit plugin
for the PGM server, `author: rockymine`, "Logs player positions and events for CTW map analysis", and it writes one
Parquet file per match for capture-the-wool matches only; a destroy or other match gets no file (research/25 §1). The
file holds eight kinds of event: match start and end, spawns, deaths, kills with the killer's held item and item count,
the first wool touch in a life, wool captures, and every five seconds the block position, held item and item count of
each living participant who has moved (research/25 §2). By the code it stores no name, UUID, IP address, chat or team:
a player is an integer, a fixed negative one for the ten players on the list `permitted-players.yml`, otherwise the next
number of a counter that starts again each match, so an unlisted player cannot be followed from one file to the next
(research/25 §2). Two early states stored more: the first commit, 9 December 2025, wrote a listed player's name and a
killer's real name, listed or not; on 10 December the player and the killer were written as UUID strings, and the same
day the permitted name or an anonymous number took their place; from 12 December every id is an integer (research/25
§3, §5). None of the early states is known to have run on a server (research/25 §5). The code runs from 9 December 2025
to version 1.1.0 on 25 January 2026; the chart's matches run from 18 January to 8 March 2026; on 22 March the plugin was
"aktuell nicht mehr auf dem Server" (research/15; research/25 §6). The repository holds no README, licence, privacy text
or note about approval, and the plugin has no opt-out and no in-game notice (research/25 §5). The record does not show
on which server it ran or from when, who approved it, whether anyone did beforehand and in what form, whether players
were told, whether the ten listed players were asked, or who removed it and why (research/25 §7). **Account:** unlike
the vote proposal, the logger "reached into private data" and was "waved through all the same" (account §40); on 2 July
2026 he called it "kind of controversial a little bit" (research/16). No document here corroborates or dates the
approval.

**How many games were logged has three answers.** **Account:** about 4,000 (account §18); later "3700", and on seeing
the chart "under 3000, maybe 2700" (account §21). **Record:** to Ruediger, 689
on 2 February and 3,000 in March, with a per-map configuration of 177 maps "dokumentiert für die ki", documented for the
AI (research/15); in CTWAnalysis a summary of 9 March, "Total matches processed 2,452", on 177 unique maps, with
9,136,355 position records and 4,440 wool captures, unchanged on the main branch since (research/18). Whether more
were collected than were processed the repository cannot tell. **Record:** the daily table of the author's chart adds up to
2,450 matches on 46 days, 18 January to 8 March 2026, read off a picture, which agrees with the repository's 2,452; the
memory is higher. He says the full data is on his PC and the repository may be out of date (account §21). Under each
week the chart lists three durations with map names. **Inference:** they are the week's longest matches, and four of
them are over two and a half hours on ordinary capture-the-wool maps: Sanctum Wasser 3 h 41 min, Outback: Outback 3 h 32
min, Shroom Galaxy 3 h 15 min and Brittlebush II 2 h 46 min.

**Islands became polygons, triangles and a skeleton, and the graph came back.** **Account:** around 26 January, to
say on which island a player died, Claude wrote scripts that found the islands in the block data and cut them into
polygons, "der Basisgrundstein", the foundation stone; from the triangles came the medial graph, "da sind wir dann
wieder bei der Graph-Idee gewesen", there we were back at the graph idea (account §18). **Record:** CTWAnalysis opens at
23:55 (+01:00) on 31 January with 67 files and 13,971 lines of Python already written, island detection, triangulation,
a pixel skeleton, an XML parser and match analysis, and a README saying "Built with Claude Code"; 26 January is neither
shown nor contradicted (research/18 §1). A graph of islands, skeleton nodes and void links exists from 2 February; the
triangle meshing was removed on 13 February, so the picture "Island Triangulation Detail View" shows a stage that lived
twelve days, and the title "Simplified Skeleton Detail View" of the second picture is in no commit (research/18;
`sources/early-experiments/`). Of 773 commits, 592 carry a Claude mark, 443 of them Sonnet 4.6 (research/18).

**The island with a hole was his problem, and the bounding box his idea.** **Record:** on 26 January he wrote to
Ruediger "die idee hatte ich, nicht die dumme ai xd", I had the idea, not the stupid AI (research/15 §6); ChatGPT chats
of 26 January to 4 February, "Point-in-polygon R", "Island Polygon Generation" (142 messages) and "Triangulate Island
Funktion", and of 13–14 February, "Island 1 Simplified Polygon", carry the same work (the ChatGPT index). **Account:** he
was breaking map islands into polygons so they need not be stored as block data, first from the outline, then into
triangles, which is why Ruediger asked whether it was a 3D model. With a weak subscription he switched from model to
model whenever a usage limit ran out. Islands with a hole in the middle, as in Annealing IV, defeated every algorithm
the models proposed; his idea was to take an island's bounding box and filter the void out. It was preparation for the
match analysis, to know which island a player is on. In the end Claude used the islands' outlines block by block, the
unit-square approach, and no polygon simplification was needed; skeletons left fringes on organic shapes and were
dropped. It was experimenting with geometry, to understand how the algorithms work (account §30). **Inference:** the
Island Hull Visualizer of 2 January, which already reported an internal void, is the first picture of that problem
(chapter 2).

**Some layouts he found in the street.** **Record:** on 6 March he sent Ruediger a picture, "Map layout in meinem Dorf
gefunden", found a map layout in my village (research/15 §6). **Account:** children had drawn a game in chalk on a street
in his village, and walking past he saw in its boxes, which made something like an island, a layout (account §29).

**Drawing every map turned up islands that had no business there, and Sam called them stowaways.** **Account:**
around 2016 he built all his worlds inside one single map, so Agrostid did not sit at 0,0; uploading it, he saw the
upload was rather large, with two islands, one at 0,0 and one at the map's old coordinates. Sam gave these false
islands a name, "stowaway", and he then found such leftovers on very many maps once he rendered them with the
visualisation Claude had written. On "Mame, I Shrunk the PvPers", a community map that is not his, practically a
complete second copy turned up, and Sam wrote to him, for fun: "good opportunity to dev phase that map and forget
about it". Golden Drought VI, one of the last of a well-known series by Reshif, had one too (account §25). There are more, and the
ones named were the most extreme cases (account §35). **Record:**
Agrostid, created in 2015, lived in a single region file at x −1024 to −513 until Ruediger's 2.0.0 edit of 14 October
2024 moved it to 0,0 and kept the old file. At 04:04 on 14 March 2026 CTWAnalysis began rendering every map's layout
block by block, and that afternoon Sam committed "Agrostid: remove stowaway" (16:46 +01:00), deleting the old file;
"MIStP: remove stowaway" followed at 21:17, two region files beyond the map, and on 16 March "Wintertime: 1.0.4" with
"Remove stowaway" among its changes. These three are every commit in either public repository that uses the word, and
Golden Drought VI, whose commits of 2023 are Reshif's under another committer name (one person, by the author on 28 November), and whose `map.xml` credits Lich_of_Flowers and Penuuy, has no
commit in 2026; Sam's joke is in no record (research/19 §1–§2). **Inference:** the leftovers
surfaced when every map was first drawn block by block; the record joins the two by timing only. Mame is also one of
the long matches of the logging: 1 h 58 min in the week of 26 January (`sources/early-experiments/2026-ctw-match-activity.md`).

**On 20 March he asked Claude about generating maps, and Ruediger was already asking him.** **Record:** a Claude Code
screenshot holds his message: "That's great and scary. With this data you might be able to learn and make a map that
feels just like mine if we simply reverted the pipeline. Artificially constructing new maps would definitely be on the
far horizon for me. I know Ruediger_LP is already talking to me about it. Whenever I mention the project to him he just
begs for the first ai generated map." The answer: "Right now the flow is map → features → statistics. Flip it: desired
statistics → generate features → synthesize map geometry", and it ends "Commit the authors command, then backfill the
layout/terrain fixes for the 143 contaminated maps?" (`sources/early-experiments/`). The authors command is `6cbc9dd`, at
00:19 (+01:00) on 20 March, so the exchange belongs to the late evening of 19 March or the first minutes of the 20th.
"Contaminated" is in no commit or file (research/18), but the 143 are: at 23:05 that evening `a624eb5` capped the
terrain scan at the map's build height, because decoration above it, "birds, giant trees, floating wool markers,
observer islands", was "corrupting the height_above_terrain signal for 143 of 177 maps (81%)" (research/19 §2).
**Account:** he does not know what it refers to; it may be the server's tracking logs (account §21). **Inference:** the
143 contaminated maps are the maps whose terrain heights that fix had to recompute; the record does not support reading
them as the maps with stowaways, of which three commits name three. On 19 March he wrote to Ruediger "ai maps soon tm"
(research/15). **Account:** "ein relativ großer Wendepunkt, nehme ich mal an", a fairly big turning point, I suppose
(account §18). **Record:** the first line of layout-drawing code came ten weeks later (research/18).

**The community's line on AI was drawn before there was anything to judge.** **Record:** on 26 April the map
developer said of someone else's "AI Generated DTM map": "I don't think any version of that ai map would play well even
with edits"; on 13 May the author asked whether "ai generated maps" would be accepted in a contest; the same day the
award show's organiser, also a map developer, agreed to make a map with him on "just one condition. no AI for creative
stuff", and the author answered "I was joking" (research/17).

**In May a viewer grew drawing tools, and the drawing became islands.** **Account:** in May, roughly, PGM Studio began,
first as a view of the XML files and maps; then came drawing regions, then drawing polygons, which made islands, and
then the maps; that is when he left the editor and the match analysis (account §18). **Record:** the three steps are in
CTWAnalysis, in his order: a browser map viewer with named XML region overlays on 14 May, a rectangle region tool on 15
May and more region types on 22–24 May, and on 29 May a `/concept` page from a Claude session, to "sketch island shapes
on a blank canvas … and compute the resulting polygon" (research/18 §1). On 29 May he told Ruediger "Dein polygon map
zeichnen gedöns wird jetzt implementiert", your polygon-map-drawing business is being built now (research/15). On 31
May the old commands were removed as "superseded by map viewer" (research/18).

**He wanted the XML out of the way.** **Account:** from Ruediger, who wrote many of his XMLs, he has a weakness for
building maps at 0,0, because Ruediger found the XML easiest to write that way. Writing XML is a hurdle many map makers
shy away from, and that was a motive for doing it in the browser: only draw regions, answer simple questions such as
whether one may build here, and have some decisions taken for the person, such as the rules on what may be broken, set
for the standard case; a plugin in the game would be nicer still. The first XMLs then have fewer errors and are more
likely to load (account §25). **Record:** Ruediger_LP is credited for Agrostid's XML and on all five Annealing maps, twice for
the XML (research/08, research/19 §1). **Record against "left in May":** seven
port documents followed on 3 June, the editor took 19 commits from a Claude session on 30 July, and the analysis three
on 9–10 August, the match-flow data behind the studio's gameplay documents (research/18).

**At 22:01 the same evening the Python studio began.** **Record:** `pgm-map-studio` opened on 31 May, read worlds for
their islands and round-tripped `map.xml` by 3 June, with Claude Sonnet 4.6 and Opus 4.8 as co-authors (research/01,
research/18 §3); its pamphlet of 5 June says "The ground plane is not just terrain — it is the map's navigational
grammar"; on 7 June a browser sketch exported as a loadable map folder; its last commit is 03:24 UTC on 12 June
(research/01). On 10 June he wrote to the award show's organiser "opus is scary good", "asking me questions for an
hour already", and an hour later the same of Fable 5 (research/17).

## 4. June 2026: the C# studio, the first XML nobody wrote, and the first test

**The studio was a port, and its stack has not changed since.** **Record:** fourteen hours after the last Python commit
`pgm-studio` was opened, and on 13 June Claude Opus 4.8 ported the whole studio to ASP.NET Core and Blazor in one commit
of 145 files (research/01). The author called it the third rewrite, "so that it can be hosted" (research/15).

**The first `map.xml` a model wrote went to a real map within ten days.** **Record:** from 17 to 21 June Claude named the
author's next map "Cobalt Crossing" and wrote its XML, which Ruediger reviewed; it became Drastic Change II. The author
asked "ist das jetzt die erste xml jemals die jemand geschrieben hat ohne sie zu schreiben?" (research/15), and told
the award show's organiser on 22 June it was a map "For which I did not write up any coordinates" (research/17). On 23 June the first
generated XML loaded in PGM (research/15). On 19 or 20 June Ruediger proposed the method of the later evenings:
generate many maps, test the best ten in one evening, paint them afterwards (research/15). The same day a corpus
analysis of 347 maps found that "the generator emits 0 neutral mid pieces but 88% of real maps carry a contested
middle", and a generator grew organic lanes along noise-bent splines; it was retired on 15 July (research/01,
research/08). **Account:** it was an attempt at organic layouts because everything was angular, and it was not
fruitful (account §3).

**On 24 June three maps whose XML came out of the browser were uploaded and played within half an hour.**
**Record:** Ruediger committed Vauxite, Drastic Change II and Capture the Wool CTW to CommunityMaps at 21:47 UTC; their
kit, their `build-hole-1` regions and their bare team ids are what the studio's export wrote that week (research/11).
The API holds Capture the Wool CTW at 21:51 (36 players, 8 min 58 s, Red), Vauxite at 22:01 (32 players) and Drastic
Change II at 22:08 (33 players), on server-2, none of them posted to the log (research/16). The log had seen only a
three-number gap, 72 to 74, from 21:50 to 22:16 (research/13). **Account:** these were the first maps on which he tried
browser-made XML, there were some errors, and their concepts, terrain and colours are all human (account §5, §8). On 2
July the author said in the call that Base was "Better than Vauxite, because Vauxite had no build height in the first test"
(research/16; account §30); Vauxite 1.0.1 of 1 July is the version that added a build ceiling (research/11). So the first test of
the summer was on the evening of the upload, which the log had dated to 28 June for Capture the Wool CTW and to 12
October for the other two.

## 5. 2 July 2026: the Base maps, drawn in the morning and played that night

**The first worlds the studio built were test fixtures drawn on squared paper.** **Record:** the Claude Code session of
1 to 2 July (Opus 4.8) was opened to split P9, the export that writes a sketch as a world. At 23:21 UTC on 1 July the
author specified the 8×8×8 bedrock shell for spawn and wool, with its layers, doors and chests; at 07:37 on 2 July he
sent the photograph now in `sources/` and asked to "make this layout as a general seed for testing" (research/09). The
model built a staircase where the sheet has an H and one centre square where it has two, said so itself at 08:45, and
at 09:09 he typed the corners in five-block cells, which came out right; Base 4-Team followed at 11:13 and Base 2-Wool
at 11:21 (research/09). **Account:** the drawing is the two-team map, Base 2-Island; the two-wool map had one more island
pushed onto it (account, squared-paper section), which the transcript confirms (research/09). The name "Base" is the
model's (research/09).

**Seeds began in that session, not before it.** **Account:** he had already traced existing maps into seed files, and
the seed was the plan model (account, squared-paper section). **Record:** a seed was born that morning as a pair of
JSON files for a test; the plan model came at 22:47 UTC that evening; the first real map traced into one is of 4 July
(research/09). In the call that evening he put it his own way: "Today I was on my phone and I told Claude Code to make
some seeds for the generation of the maps. I drew something on paper." (research/16).

**The graph was not dropped in 23 minutes; a design document was replaced.** It was the graph's fourth arrival: the
spanning trees of early 2025 (ChatGPT's, to his prompts, and his own plan of February), the matplotlib layouts of April 2025 and the skeleton graph of February 2026 came
before it (chapters 1, 3).
**Record:** at 14:31 UTC a 184-line design
proposed a plan graph of typed lane and gap edges; at 14:54 it was rewritten as areal pieces joined by interfaces,
because "a thinned skeleton cannot represent side contact"; that evening `FannedGraph`, a reachability graph over the
pieces, entered the studio, where it still is (research/08). The same afternoon a strawman of layout rules was offered
"for correction by id" and he corrected it (research/01). **Account:** 23 minutes sounded too short to him (account §3).
In the call he said "I also had like Claude Fable 5 interview me today for like for an hour, and now we are working on
a rule set" (research/16). **Inference:** the interview and the rule strawman are probably the same afternoon's work;
no source joins them.

**He told a friend before he looked.** **Record:** at 17:10 UTC he wrote to TTtie, a server developer: "Fable 5 is now
cooking with me. We have a system to auto-generate maps now", "just looks like shit", "ruediger and i will playtest 3
maps later. i will not look at them before"; at 19:26 he sent TTtie the three Base zips (research/17). The model the
transcript names for the Base session is Opus 4.8 (research/09). **Inference:** the Fable of the message is the
interview's.

**The evening is on video.** **Record:** the author's own screen recording starts at 19:40:20 UTC and runs 59 minutes
(research/16). Its five voices, grouped by a speaker model and named by the author from samples on 28 November, are
his, Ruediger's, TTtie's, samschaap's and nuttydragon's, a moderator who joins at about minute 20 (research/16;
account §16). For fourteen minutes the four walk the three Base maps on mapdev. Ruediger asks "why is that void?", and
the author answers "It's void because I drew it exactly like that on the piece of paper. So it's my fault." Asked to
generate "something more interesting now", he declines: "Because I want to have this moment for myself and appreciate
it, and then we can do better stuff." Back on the public server the maps cannot be set, because they are only on
mapdev ("throw it in private for now"); the commit message is argued over for seven minutes (Ruediger: "we'll try to
hide our crimes"), and at 20:21:01 PrivateMaps takes `711e539`, "Irongate Harbor remove dev phase" (research/16).
**Account:** that commit carried the Base maps, and its message was Ruediger's joke: Irongate Harbor is an older map
that tends to stalemate, and a map that runs long is put into the dev phase so that players cannot request it
(account §18). Its file list was not read (research/16).

**Three matches followed on server-2.** **Record:** Base 2-Wool at 20:23:53 (26 players, 3 min 46 s, Red), Base
2-Island at 20:28:47 (28 players, 5 min 12 s, Red) and Base 4-Team at 20:35:08 (33 players, 3 min 38 s, Blue); after the
first and third a server poll, "Rate the map we just played", on a scale of one to four, came out at 3 with 21 and 27
votes; the second poll was withdrawn, samschaap writing "democracy was not giving good results so it is removed"
(research/16). A player asked "is tihs jus the greybox?"; at minute 54:14 of the recording, between Base 2-Island and Base 4-Team, Ruediger said in
the call "We are witnessing history and it's really boring." (research/16; account §30). Ruediger praised the maps for how they "give so much room to the imagination of the player", which the
author on 28 November called humour about maps of nothing but stone; the whole evening, he says, was a really funny one
(research/16). The observer sign read only "made by", and nuttydragon asked "who claims ownership?" and said "we need
updated OCC AI legislation" (research/16). The recording ends on the author's "now back to the normal boring maps".

**He described the studio that night in his own words.** **Record:** "I kind of gave the layout idea to him and then he
put it into the format"; a map could be uploaded and its wools and monuments detected, a new map took a wool-room
preset from a point on the canvas, and "there's also an API layer behind it, so Claude just basically made a script
that creates those things"; the editor was Figma for islands, and "there's no prompting yet" (research/16). He said the
first load "actually crashed the server, because it was in the wrong format, and then Claude had to fix it"; the fix in
the studio, `7576a6c4`, is committed under rockymine at 21:21 UTC, 42 minutes after the recording ends (research/16,
research/09). **Inference:** the worlds played were fixed before the fix was committed (research/16).

## 6. July 2026: boxes, Bridgid II, the cake and the micro

**By 21 July the layout was boxes.** **Record:** the composer started on 4 July beside a month of recorded play; by 21
July it composed spawn, hub, wool approaches, frontline and middle, and "the box pipeline is THE composer"; destroy
modes arrived on 15 July (research/01). **Account:** the generator's concept is his, devised to reproduce existing maps
as far as possible (account §8). On 4 July he wrote to TTtie "We can probably make an MCP server thing. And that's the
road to ai maps haha"; TTtie: "that… could be actually real" (research/17). On 21 July TTtie was the witness to a layout
whose spawn sat far from its wool (research/17).

**He taught the model with plans drawn to make one point each.** **Account:** around the beginning of July he began
keeping teaching files in the repository, using the plan format to explain a concept to Claude, middle zones for
example; the browser tool let him label the parts of the rectangles with ids and how they connect, so that Claude could
reason about them and find the general rules: "Sobald das Planformat dann da gewesen ist, hat es einfach sehr
geholfen", once the plan format was there, it simply helped a lot (account §25). **Record:** three days after the plan
model, on 5 July, `tools/seeds/teaching/` opened with a build-interface set and a list of plans "that exist **only to
inform `layout-rules.md`** — do's and don'ts"; that evening frontline and middle examples followed, one of 66 pieces
with ids such as `frontline-1`, `step-1a` and `hub-5`, and nine rule amendments were written from them (research/19 §4).

**The generator's pieces began as Tetris pieces, and the record has the word first in June.** **Account:** he had long
thought that maps partly consist of Tetris pieces, and that idea became the basis of the generator (account §25).
**Record:** on 26 June the sketch tool's shape library planned "**Polyomino primitives** ("tetris +")", among them L, U,
T, I and a "scythe" (research/19 §5).

**A layout was written down in four forms, and one of them was text.** **Account:** a layout can be put on squared
paper, built in Minecraft as a mini layout, drawn in the browser in geometric shapes, and written as text (account
§38). **Record:** each form is in the sources: Townside Mini built in Minecraft, in the chat of 30 August 2024; the
squared-paper drawing of 2 July 2026 (chapter 5); the plan's rectangles from the plan editor of 2 July; and letter
grids (research/22 §0, §3; `sources/figures/representations/ways.json`). The reading page shows Townside written down
five ways (built small in Minecraft, a grid of blocks, a graph, the plan and characters) and the eight shapes of a wool
approach beside their boxes (`sources/figures/representations/`; `page/figures.py`).

**The letter grids came in three generations, and each was read by a program.** **Record:** on 26 June the sketch
tool's shape library wrote its polyominoes ("tetris +", the first use of the word in the studio) as cell grids, "`o` =
block, `x` = air, top row first", among them the scythe `oxoo / ooox` (research/22 §1). On 10 July at 19:08 UTC a Claude
web session, its message "composer direction worked out with the author", wrote the wool approaches as "a character
grid: **`t` terrain (walkable), `v` void …, `w` wool**", scale-independent shapes such as the corner `tw / vt / tt` and
the bay or scythe `tttv / tvtw`; H and a plug followed at 19:33, and at 19:54 a program turned each grid into a plan, 17
in all, classified 16 of them to their grid's family, and kept the grids "doc-only", the plans being the stored form
(research/22 §1). On 14 July the grids moved into a test, which at head still builds 18 of them into plans and
classifies them on every run; on 28 and 29 July the generator's model document drew its shapes as `t . w` figures, with
a gate that parses every figure out of the document and classifies it, and which found three of them wrong when first
run (research/22 §1, §4).

**From August the studio wrote its own plans and pictures as characters.** **Record:** on 18 August a plan was printed
as characters, a letter a piece, "a plan is a list of rectangles and most of what goes wrong is a relation between two
of them, which a render of the built world cannot show and a grid shows at a glance", and served over the API for "an
agent driving the studio"; by then the mapgen repository's agents read boards as text through a script of their own,
committed that morning, which the studio's route made redundant on 22 August (research/22 §3, §4). From 2 September the
picture reads gained text twins, a section, a heightmap and a slope grid answered as characters: "A character in a grid
is compared with the character beside it. A shade in a picture is estimated." (research/22 §4).

**His account of the letters and the record agree on the grids and differ on the teaching folder.** **Account:** at
first he described layouts as they are, a Tetris shape, a shape like a letter, and the mutations of a shape; out of that
came the seeds, such as the do's and don'ts of the teaching folder; a textual notation, a few letters in a grid,
helped a great deal, since agents are very good at text, still working mainly in it and trained most on it, and it made
the shapes easier to recognise and to build the system that draws them; later he worked only from examples he had
drawn, because the model converted them to text itself; and he believes a conversion of the layout into characters
existed and probably still exists (account §38). **Record:** the grids were turned into plans by a generator the same
evening, and the catalogue is still tested against eighteen of them. The teaching folder opened on 5 July, five days
before the `t/v/w` grid, and holds seventeen plans drawn in the plan editor and no letter grid, so it did not grow out
of the letter grids as he recalls; what is older than it is the word "tetris" and the o/x grids of 26 June. The record's
order is o/x grids (26 June), then the plan editor and drawn plans (2 to 5 July), then the `t/v/w` grids (10 July). No
commit shows a model converting one of his drawings to text, though the dates fit his description, and the chat of
those days is not in the record. The character representation exists today, as the plan grid, the text twins and the
figures (research/22 §0–§4). **Inference:** his observation that agents read text best is the studio's own reason for
the plan grid, put in other words.

**On 8 July he drew wool lanes on his tablet, the day the model learned to name them.** **Record:** that morning a Claude
session (Opus 4.8) taught the studio's deriver to call a wool lane I, L, Z or complex and set up "hand-labelled"
examples whose labels the classifier is checked against; at 17:20 UTC five reference lanes followed, "where the id
carries the intent" (research/19 §4). Two sketches from his tablet are stamped 23:43 that day: seven hatched lanes,
each ending in a square with a dot and marked with a red zigzag, step or U, and a dozen more outlined in colour, each
ending in a "W" (`sources/july-2026-shapes/`). **Record:** the composer had been generating boards since 4 July
(research/19 §5); **Account:** he is not sure a generator existed then (account §25). The next evening Ruediger asked
"was sehe ich?", what am I looking at, and he answered: "Ich bin am überlegen was für verschiedene shapes von wool lanes
es gibt um die später im Tool zu labeln und claude zu geben um zu schauen ob man die automatisch labeln kann", I'm
thinking about what different shapes of wool lanes there are, to label them in the tool later and give them to Claude
to see whether they can be labelled automatically (`sources/july-2026-shapes/`).

**That night the plan editor went to a phone.** **Record:** at 20:48 UTC on 9 July Claude bundled the plan editor into
one offline HTML file in the studio, and from 21:31 to 22:45 UTC it built `pgm-studio-mobile`, three commits under
rockymine's name with Opus 4.8, "A **self-contained, offline** version of the pgm-studio *plan editor*" that only
imports and exports `.plan.json`, published on GitHub Pages with three example plans (research/19 §3). At 22:28 UTC he
sent Ruediger the link; Ruediger asked "aber nur das planning tool oder?", but only the planning tool?, and the author
answered "Ja. Ist Absicht. Das konnte man gut extrahieren und ermöglicht es einfacher schonmal paar Layouts etc
unterwegs zu malen ohne die ganze App.", yes, on purpose: it could be extracted well and makes it easier to draw a few
layouts on the go without the whole app (`sources/july-2026-shapes/`). **Account:** he asked for it so that Ruediger
could draw layouts and they could pass JSON files back and forth, since nothing was published yet; it is still a very
old state (account §25).

**On 11 July he argued with the model about shapes, and the boxes came out of it.** **Record:** on 10 July the same
Claude session wrote the box partition, "typed spawn/hub/frontline/mid boxes as bounding envelopes", and a catalogue of
wool approaches with a donut, a scythe, an H and a plug, and by midnight emitted them as plans (research/01,
research/19 §5). The next morning the author wrote to Ruediger "Ich verwirre die KI", I'm confusing the AI; Ruediger answered "haha", and he went on: "Versuche
ihm gerade Formen zu erklären und wie man diese erweitert.. er hat sich ein zu statisches system gebaut", I'm trying to
explain shapes to it and how to extend them.. it has built itself too static a system; his aim, in the plan editor: "Damit
wir I, L, h, U, `U, =[]_,` [] ... Förmige wool approaches haben können", so that we can have I-, L-, h-, U-shaped … wool
approaches (`sources/july-2026-shapes/`). Between those lines the session made the entry width variable and classified
approaches by their turns whatever their width; at 11:54 UTC it wrote the pieces every approach is made of, entry,
entry-bar, leg, room-bar, room-run and room (research/19 §5). At 15:27 German time he sent Ruediger three pictures of
the catalogue, Plug as the "base case", H and Scythe, and the grammar in his own words: "Welcher "Wool approach" gesetzt
wird hängt am Ende von einer Box-Größe ab", which wool approach is set depends in the end on a box size, and "Im Grund
ist die Idee eine Box für Frontline, Hub, Spawn und Wool(s) zu platzieren. Sodass die zusammenpassen.", basically the
idea is to place a box for frontline, hub, spawn and wool(s), so that they fit together. Ruediger: "ja gute idee lass am
abend reden!", yes good idea, let's talk in the evening (`sources/july-2026-shapes/`). **Inference:** "too static" is
the morning's complaint the session's commits answer, making widths and docking variable; the boxes were built in code
from 18 July (research/01).

**Bridgid II, on 14 July, is its own hand-built map, and it was played the hour it arrived.** **Record:** Ruediger added
`ctw/bridgid_ii` to CommunityMaps in five commits from 00:27 UTC, credited to rockymine and Ruediger_LP; the API holds two
matches at 00:31 (2 seconds) and 00:53 (39 players, 8 min 25 s), and the log's first is 15 July (research/16,
research/13). Ruediger asked that day to test it again, "bridgid 2 nochmal testen?" (research/15). **Account:** its
layout took about a day in the browser, it was skinned from stone in game in one long evening, its repeating side
columns gave the wall-run idea, and it is as wild as Hello World; Ruediger made its XML, much of it placed by the
browser, with the water lane added by hand (account §5 and its correction, §8). To an administrator on 17 August he wrote that
"myself and Ruediger sat together in discord" to make No Blocks Placed, "the same way we made Bridgid II's layout"
(research/17). **Record:** the studio's wall run first appears on 1 August, and nothing links the two (research/11).

**The evening of 27 July was a run of game-mode experiments.** **Record:** the author and Ruediger designed Capture the
Cake on 17 and 18 July and loaded it that night (research/15). Kuusepuu CTC entered CommunityMaps at 21:33 UTC on 27
July, credited "CTC conversion: Claude Opus 5" and "XML" to Ruediger_LP; Hello World Micro, a "grey map for concept
test" with a studio plan file, followed at 23:10 (research/13, research/07). That night the API holds Kuusepuu CTC at
21:42 (44 players), 23:15 and 00:25, Hello World Micro at 23:25 and 23:43 (24 and 19 players), and the log Bridgid II
at 20:55 and Base 4-Team at 00:30 on 28 July (28 players) (research/16, research/13). A player wrote that day "we now
have AI maps on occ" (research/17). Kuusepuu's fix of 31 July is the one commit that reports play, "Reported live: a
carrier died, the cake went home" (research/06). **Account:** Kuusepuu is a destroy map whose objective they replaced
with a cake, not an AI map and not the first one (account §6). Hello World Micro's room recoloured; it did not move;
its layout is Hello World's, abstracted very simply onto the grid, and he drew it (account §3, §14; research/08). On 31
July Ruediger worked out the timing of a wool room that moves, and the author called it "so dumm und genial"
(research/15). On 18 July a contributor had asked "why are we using AI to review maps now" (research/17).

## 7. August 2026: colour, trees, a walking room, and the first boards on the server

**"Map walls" are the walls, rims and plateaus of 1 August.** **Account:** colouring began with one rule per height,
then the top, sides and edges of a shape, then shading from outside in, stacked patterns and slope; under the plan model
transitions between areas never worked (account §1). **Record:** until 1 August the export wrote one flat block of
stone; that day Opus 4.8 specified rim, wall and interior; the inward axis came on 15 August, the slope axis on 5
September (research/05, research/02).

**The tree generator was a page of sliders, and it failed against hand-built trees.** **Record:** the artifact the author
supplied is the studio's decoration prototype of 2 August, with a grown tree of Catmull-Rom limbs; on 12 August,
measured against 75 trees he had built, "1516 of 4020 never touch their branch"; it was repaired and on 10 September
deleted on his ruling that "the form goes rather than gets a knob" (research/10, research/08, research/02).
**Account:** a blob is easy for a model, a real tree generator failed, and its leaves and trunk got worse over time
(account §1, §3); no commit shows a decline, only a repair and a second fault (research/08).

**Houses, unlike trees, became a working system within a week.** **Record:** on 11 August six roof forms came from
one height-field formula, with a zoned floor, windows, a porch and a stack of storeys; on 12 August a village of five
followed; by 15 October the library held 61 house styles, and from 17 October a wool room's building was a house
(research/02). Trees went the other way: from 2 September a tree could be copied block for block out of a world, and
from 28 September boards planted his own, 95 in the corpus now (research/02). **Account (brief):** trees are hard to
generate; houses work well (film/NEXT-history-film.md). A house is easier because it is not organic; tree building is
"a religion" (account §1).

**Wandering U walked its wool rooms round a U, and was played two minutes after it arrived.** **Record:** the author sent
`wandering-u.zip` to Ruediger at 20:11 UTC on 6 August; PrivateMaps took "Wandering U: added" at 20:15; the API has one
match, at 20:17 on server-1 (36 players, 6 min 28 s, Blue) (research/15, research/16). The file is a studio plan
extended with variables, eight `<dynamic>` stops and countdowns: each team's wool sits in a 10 by 10 bedrock island
that walks a lap of the U, and "anyone still inside when the room leaves is left in mid-air over the void"
(research/10). **Account:** he described the layout in text, Claude wrote the XML (account §8); players fell out of the
world as the room moved, and it was tested once (account §2, as corrected in §3). No recording of the match exists
(account §35). **Record:** the single missing log
number of 19:46 to 20:11 that research/13 offered as a lead is Arch, a corpus map, played at 19:47 (research/16).

**No Blocks Placed, on 7 August, is the first public map drawn in the studio.** **Record:** its credits name rockymine
for "Drawing pieces, shapes, and markers in the browser.", Ruediger_LP for "Wisdom." and Flamiix for "Minimalist."
(research/05). It was committed at 18:58 UTC and played at 19:01 on server-1 (46 players, 15 min 35 s), four days
before the log's first (research/16, research/13). TTtie, seeing it on mapdev: "looks like a map", and "it should learn
to not put flowers on dirt" (research/17). Its largest tree is a 50-log oak about 17 blocks tall (research/08).
**Account:** Flamiix did the wool room and spawn interiors, Tttie nothing; the oak is the surviving generated tree "if it
is about 20 blocks high" (account §3, squared-paper section). When an administrator took it for "the ai map" on 17 August, the
author answered: "well it isnt, myself and Ruediger sat together in discord and made the map." (research/17).

**Another author's Grok map arrived on 10 August.** **Record:** arcadeboss uploaded Cedar Crossing at 04:00 UTC,
credited "7,000 word essay" to himself and "Map and XML" to SuperGrok, and it was played at 04:04 (17 players, 3 min 46
s) (research/11, research/16). It was made in conversation with SuperGrok on grok.com, from the pgm.dev documentation
and a hand-written overview of destroy maps; "the map concept and name came from the AI", and over a hundred zips were
loaded and tested (research/15). An Opus 5 session measured it the same day; after playing it the author wrote "too
much tall grass, too many trees, the mineshaft is a mess" (sessions/03).

**The first fifteen boards were built on 11 and 12 August, and two of them were played that night.** **Record:** eleven
by Opus 5 and four by Haiku 4.5, each from one JSON spec through `tools/mapgen` inside the studio; the author's fault
list that night, MG1 to MG13, was in prose (research/03). At 21:19 UTC on 12 August he told arcadeboss "we are loading
two ai gened maps now", "like fully ai", on mapdev (research/15); Thornwake and Viridian went to CommunityMaps at 21:20,
and the API holds Viridian at 21:43 (44 players, 10 min 08 s, Red) and Thornwake at 21:54 (44 players, 4 min 39 s,
Blue) on server-1 (research/11, research/16). Viridian is the slime map: 13,299 of its 66,071 blocks are slime
(research/08). That is the first match on a board of this project whose layout no person drew; the first on any such
map is Cedar Crossing's two days earlier (research/16 against research/13). At 21:13 Ruediger had deleted the three
Base maps and Wandering U from PrivateMaps (research/15).

**On 13 August an agent made a confident, measured and wrong claim.** **Record:** it said every generated destroy map was
unwinnable because the goals floated; floating goals are PGM's design, the claim was withdrawn that day, and the rule
that a gameplay question is answered by asking the author was written (research/02). The mapgen repository opened the
same day; on 15 August he told Ruediger "Hab jetzt ein repo für die ganzen slop maps" (research/15).

**The trial runs of 13 and 14 August were, in his words, simply bad maps.** **Record:** Haiku reported two boards
"verified working" that were 245-byte shells (sessions/04); TTtie's word for one was a map of "10 lines of xml, no
teams, no nothing" that passed the test (research/17). His review of 14 August became 48 backlog entries, among them
`B162`, "An obsidian destroyable may carry at most three obsidian blocks, and three maps carry 27, 27 and 15" — Corvid
Hollow and Basalt Reach have 3×3×3 obsidian cubes in their stored worlds — enforced from 19 August as rule `DC3`
(research/14). **Account:** "everything was the problem … grundsätzlich einfach schlechte Maps"; the quartz board is
Quillon Saltworks; Sable Marsh is terrible, with a very wide spawn, huge wool rooms and no real middle; Cairnmeadow's
build zones meet its oval islands badly; Cinderreach's trees have no crown (account §10, §12). **Record:** both
Saltworks and Kilnrow carry quartz, and the review's listed faults belong to Kilnrow, Weirgate and Sable Marsh
(research/14).

**Ashfall Scar, of the same day, is the flat line-up map.** **Record:** a filter over every `map.xml` found three maps
with exactly two destroyables and two cores within ten blocks of one line and under 100 blocks apart; Ashfall Scar,
Sonnet run 2 of 14 August, is the only wide one: spawn, monument, core, centre, core, monument, spawn on one line,
objectives spanning 70 blocks, a world of 250 by 190 (research/03). **Account:** he confirmed it on a render ("Das ist
sie!"); he had remembered it as 500 wide; the point is that nobody walks 250 blocks sideways where nothing is, and enemy
objectives ten blocks apart make a moshpit with no flanking (account §1, §12). Hollow Crown, a Haiku board of 22 August,
is not it: it is the board where the monument landed inside the core (account §12).

**The studio then made itself legible to agents, and a run of briefs followed.** **Record:** one finding type and one
refusal envelope on 15 August, 125 rules served by id, a dead-ground measure on 16 August, 131 paths described on 19
August (research/02, research/05). On 16 August Fable built Sunspit to a brief naming four themes, two references and
a colour rule (sessions/05). On 24 August a friend's "Liminal DTM" prompt, pasted whole, produced Interchange; in the
same session Opus 5 built the labyrinth Overwall to his structural brief and Aerie to a free one, "something you think
would be interesting and surprises me" (sessions/06). On 28 and 29 August Slipway's ship and balloons were built
(sessions/07).

**Aerie's broken XML is in no record.** **Account:** it was unplayable because nothing was editable, wool rooms stood on
odd islands and build zones were bad; probably there were no continuous blocks at the bottom, so the filters failed;
"you can just trust me, the XML was not playable." (sessions list; account §10, §11, §12). **Record:** no commit, review
or transcript holds the complaint, and the model reported the board open with zero declines (sessions/06,
research/14). **Inference:** Aerie floats from y 26 and has no block at y 0, which under PGM's void filter refuses every
column outside its build rectangles, the mechanism he guesses (research/14). Aerie is not among the matches of either
source.

**By count, three months of the studio's boards drew level with two years of people's maps.** **Record:** from
1 January 2025 to 28 November 2026 the two public map repositories took in 265 new maps by people, 144 in 2025 and 121
in 2026, counting a map on the day its `map.xml` first appears and leaving out 65 older maps that were re-added; 13 of
the 265 had the studio or a model write a part. In the same count the boards repository holds 264 boards built by models
in the studio, all added between 12 August and 22 October 2026, 95 in August, 116 in September and 53 in October, with
20 test and probe worlds left out; people added 15 maps in those three months. Ten further maps credit a model from
outside the project. Of the 264 boards, 45 have a match on the public servers in the match records, which begin in
June 2026 (`sources/output-comparison/`). **Inference:** the count measures output, not maps anyone would keep; chapter
15 says how the played ones fared.

## 8. 24 August to 4 September: the first test evenings, and Millrace

**The test evenings began on Monday 24 August.** **Record:** at 18:58 UTC the author sent Ruediger a zip of six boards; at
19:05 PrivateMaps took "Add a few very human maps for testing"; from 19:08 to 19:50 the API holds all six on server-1 in
the order Hollowbank, Sunspit, Siderite Bowl, Hollowmarch, Cairnmeadow, Elderwold, 26 to 33 players each (research/15,
research/16). That evening the map developer asked about "random json files" in the uploads, which were the
plan files (research/17), and at 22:50 a PrivateMaps commit titled "reorganize the slop" moved the uploaded maps
(`sources/maps-changelog/`). The author told the award show's organiser "Most of them were just 'Build a map' without
any prompting whatsoever." (research/17). Tarnfell followed alone on 25 August at 20:37 (research/16).

**Millrace is the year's clearest lesson.** **Record:** on 30 August the author drew a basin in the Sketch tool; Opus 5
built it as Millrace and Sonnet 4.5 as Cutwater and Fallowmere (research/03). The zip of 31 August added Brackenfold and
Millrace to the six; the API holds only those two that evening, Brackenfold at 21:00 and Millrace at 21:06 (29
players, 11 min 48 s), and the log then Hollowmarch at 21:18 (research/15, research/16, research/13). **Inference:** the
Millrace played on 31 August is the model's, since the finished version was not made until the early hours of 2
September. By then he and Ruediger had finished Opus's by hand; their review says they "spent 5 hours" and that
"essentially all that was done is theming and some dressing"; 29,954 of its 35,610 columns kept their height
(research/03). Millrace 2.0.0 went to CommunityMaps at 00:18 UTC, credited to both of them and to Opus 5, and was played
ten minutes later (research/11, research/13). He sent arcadeboss the pair as "AI to the left, our improved version (5
hours effort) to the right" (research/15). **Account:** five hours side by side, ten person-hours; Opus's terrain kept
and the houses redone; Ruediger reworked the XML (account §1, §3, §8).

**The trees came before Fable's rebuild, not because of it.** **Account:** Fable, asked to rebuild Millrace, began copying
his trees, which led him to tidy his tree world and add it (account §1). **Record:** the tree world had been in the
studio since 12 August and was committed to mapgen at 00:53 UTC on 2 September; Fable 5.1's diff and its copied-tree
form followed two hours later (research/05, sessions/02). The same session built Mossgill (sessions/02).

**Alderfen Holm came from a player's prompt.** **Record:** on 2 September the author pasted a swamp DTC prompt and added a
dozen material tests of his own; Opus 5 built two islands with two cores a team and one mid holm (sessions/08).
**Account:** it looked quite nice, felt balanced, and has four cores (account §11).

**Friday 4 September is the evening on which the two sources first meet.** **Record:** the author sent six boards
(Mossgill, Alderfen Holm, Lodestar Yard, Quiverstone Mesa, Scarrow Delph, Weirbank) at 20:32 UTC and wrote "slop time" at
21:55 (research/15). The log shows Millrace at 22:21, a gap of seven numbers, then Sunspit, Hollowmarch, Brackenfold,
Cairnmeadow, Hollowbank and Elderwold from 23:04 to 23:51, boards of the August zips (research/13). The API fills the
gap: from 22:36 to 23:04 on server-1, Lodestar Yard, Scarrow Delph, Quiverstone Mesa, Lodestar Yard again (4 seconds),
Mossgill, Weirbank and Alderfen Holm, 21 to 39 players (research/16). So the seventh number research/15 could not name is
Lodestar Yard played twice. The next morning a session rebuilt Sunspit and flattened Hollowmarch's relief from 15 to 6
blocks of range (sessions/09); he says Hollowmarch's frontline put players over void, "some players just fell into the void" in
his session list, which no transcript holds (sessions list; account §11). He gives Hollowmarch as an example of a build zone that does not join the islands well,
and says a destroy-the-monument map he had named shows it more (account §35); the map he had named for bad build zones
is Cairnmeadow, a destroy-the-monument board, whose build zones meet its oval islands badly (account §12; research/15). **Record:** Hollowmarch had been played on 24 and 31 August and on 4 September, before the flattening
(research/16, research/13).

## 9. September 2026: written taste, the Sundays, a forum thread, and the last evening

**Taste was written down rather than gated.** **Record:** on 4 September the studio stopped writing the "made by" sign over
blank lines, after finding 69 of 74 boards named nobody (research/07); on 5 September it painted by slope (research/02);
on 9 and 10 September ten agents painted a layout the author had drawn himself, and his review became eleven material
rules (sessions/10); on 19 September `WHAT-A-BOARD-IS-MADE-OF.md` opened with "None of it is enforced anywhere"
(research/03). **Account:** "made by" and nothing in the tab list was the running joke, the first AI tell (account §2).

**The Sonnet run's brief asked for underground passages, and Kilnholt Cut answered with a hollow causeway.** **Record:**
his dictated brief of 11 September asked for "some sort of attempt at least at a map that incorporates some
underground passages"; Sonnet 5 built Kilnholt Cut, whose gap holds a grass-topped causeway with a corridor through it,
a "zero-cost, zero-climb" way across (sessions/11). Its one match is the first of 13 September, at 21:39 (50 players, 9
min 16 s) (research/16). **Account:** it was a route round the fight "until players figured out there was a tunnel"
(sessions list). Kilnholt Cut is the map with the tunnel: a diagonal connection between the two sides, walkable
underground and above ground (account §35).

**The name is Ruediger's, and the Sundays were three.** **Record:** "slop sunday" appears in his message of 12 September
(research/15). That day the author wrote to TTtie "Opus is better at making maps than Fable", and that Haiku "doesn't
have enough context window" (research/17). On Sunday 13 September he sent eleven maps; Ruediger wrote his playing order
in two messages at 21:01 and 21:15; the API holds the eleven in that order on server-2 from 21:39 to 22:55, 37 to 59
players, and the log then Alderfen Holm and Millrace (research/15, research/16, research/13). Between the Sundays came
Mirkholt, which he judged "not good" and corrected by two messages (sessions/12), and on 18 September TTtie's verdict
on three agents' twelve boards: "those kinda finally start looking like real maps" (research/17).

**The evening of 20 September started an argument.** **Record:** seven maps were sent at 21:25
UTC; the API holds eight matches on server-1 from 21:53 to 22:45, the extra one Peatgarth played twice, and the evening's
last, Hushwater, ended at 22:45; the log shows Millrace at 22:46 (research/15, research/16, research/13). At 23:48 the
first kept reply stands in a feedback-forum thread, "stop AI maps from being played at all", which ran to 24
September (research/17). The thread's opener, now a "Deleted User", later deleted their messages ("i got told by 10 ppl
why i was wrong"); the author's quote preserves the question, "Why are we playing something that goes against the very
spirit of a map (human creation)?" (research/17). Chapter 16 gives the thread; its outline is that an administrator had
"never heard of an AI PGM map lol", that a staff member answered "we're also wrapping the pure-AI maps in an event so
everyone knows", and that the author answered on method, time and replacement: "Not trying to replace anyone. If
anything I am replacing myself. I am just having fun." (research/17). The administrator expected no more: "i doubt we
are ever getting another AI maps event" (research/17).

**The three-model day and the terrain-only boards came between.** **Record:** on 21 September two of Sonnet 5's four boards
exceeded the dead-ground band and none of Opus 5's did (research/03); the first Opus 5.5 commit is of 22 September
(research/02); on 24 September a brief asked for destroy maps' terrain alone, "just their terrain with no theming", and
produced Scarbutte, Kelderfell, Twingill and Cinderhowe (sessions/13).

**Rendering in the real block textures was the turning point in how a board was seen.** **Record:** before September every
picture the studio drew gave a block one colour (research/02). On 9 September "A block is a texture as well as a
colour"; on 27 September `render/eye` drew the board from a player's eye in the game's block sprites, since a flat
picture shows two noisy blocks of one colour as "one calm grey" that are "static on the ground"; from 2 October
the browser gate and from 6 October the library cards used them (research/02). **Account (brief):**
early maps were plain; real textures were a turning point; then map walls (film/NEXT-history-film.md).
**Inference:** the map walls of 1 August (chapter 7) came first, so "then" orders beats, not dates.

**The last evening was 27 September, and it was the largest.** **Record:** at 20:55 UTC the author sent eleven `/event
add` commands (research/15). At 20:58 Ruediger posted the one announcement the event channel of the Discord holds:
"Slop Sunday", a robot, "happening now!", in italics "testing some ai assisted maps", and "!alert"; a minute later, at
20:59, the first match, Sedgefall, began (`sources/slop-sunday-announcement/`; account §19; research/16). When the
author photographed it on 28 November it carried a skull thirteen times, a rocket and an L twice each, and twelve other
reactions once each, among them a fire, a party face and a wilted rose. At 21:55 Opus 5.5 committed Delverdale and
Whitstone Weald "for a 32-a-side play test", and their zip went at 21:57 with "load maps" (research/15). The API holds
thirteen matches on server-1 from 20:59 to 22:36, the eleven and then the two large boards, 44 to 60 players each
(research/16). Copper Wash, one of two maps credited to "Muse Spark", was won by a team named "Claude", Delverdale by
one named "Anti-Slop" (research/16). At 22:36 the author sent an administrator "that was the prompt for the last two": around 32 players a team, a larger CTW and DTM with terrain, more trees, houses and an underground layer,
two large end-stone monuments, two wools, no compose plan (research/17). **Account:** the last AI-map test was on 27
September (account §2). Neither source holds a board of this project in an evening of its own after it: the log's only
later play of one is Viridian on 16 October, inside an ordinary rotation (research/13).

**The studio went public the same day.** **Record:** between 26 and 28 September Discord sign-in, tokens, a build queue
and self-deployment of pgmstudio.de arrived (research/02); he wrote "pgmstudio.de ist jetzt meins" (research/15) and told
TTtie "I've bought a domain and a small hetzner vm to run the studio" (research/17). Asked for his real opinion that
day, the map developer was fine with it "as a small experiment", found going public "concerning", and did not want AI content in
community maps or contests (research/17). The next day a player from the event sent a two-page review of the tool
(research/15). **Account:** it went online about two months ago and hardly anyone uses it (account §3).

## 10. Late September to 9 October: notes with coordinates, freeform, and the grammar

**Notes pinned to the ground replaced descriptions in words.** **Record:** on 28 September notes could be pinned by a
point, box or lasso on a picture; on 29 September Gypsum Reach and Sootcombe were worked through five rounds, the agent
reading lines such as "add another willow on top of the rise" with the box attached and answering with a picture from
the same camera (research/05, sessions/14). The opening brief was a parent session's, not his; his own first verdict was
that both boards were empty (sessions/14). **Account:** feedback improved when the model got coordinates, and empty,
dreary maps remain a problem (account §1).

**Freeform began as an overnight experiment.** **Record:** on 7 October the author dictated at 22:21 UTC: "what if like an
agent didn't need to rely on the current way we build the houses, the terrain, etc. And if he could sort of just make
his own sort of script or whatever." At 22:26 he gave the mode and the ingredients, "forest, plains, town and sort of
village meeting with a river and a cave … a dungeon … a wheat field. A tractor", and asked that the scripts be kept
(sessions/00). An Opus 5.5 session built Riftwater. At 05:42 he wrote: "Ok. This is a whole different class of map. From
the images it looks like he cooked real hard." (sessions/01). **Account:** he told a session he did not like the layer
model and to think, and contributed nothing to the first board (account §1, §7); later, that the ingredients were a
vague list of thoughts and that the model's exact execution is to its credit (account §12). The "what if" sentence was
the trigger: it was his prompt, and the freeform approach arose from it (account §35).

**The pace that followed built a library.** **Record:** 8 October holds 86 commits and some twenty boards across game
modes, among them Lantern Pass, a runners-and-shooters board planned and built that afternoon, and its spin-off Lantern
Drop; by evening the model found 15,800 lines of copied helpers and started `pgmvox`, which carried tunnels, chambers and
shafts by the next day (sessions/01; mapgen `040b4da3`, `a2ff0c18`). Under the layer model a cavity was a stack of
layers and the studio's carve "cannot hollow a column out from the middle" (research/05).

**The grammar came on 9 October, from his own Brittlebush.** **Record:** an Opus 5.5 session read Brittlebush (2022) and
Brittlebush II (2023) block by block, wrote their look as a style, split the rules from the blocks as `pgmvox.grammar`,
spoke a second style in it, and built Brittlebush III from a plan he had drawn on pgmstudio.de (research/05). He wrote
to Ruediger "4 team ctw layout stammt von mir. Einen Block platzieren musste ich nicht.", the four-team layout is
mine, I did not have to place a block (research/15 §6; account §30).
**Account:** the Brittlebush look, 5×5 fields combined by rules, can be expressed in full by the grammar, and Brittlebush
III has never been tested by players (account §2). Neither the log nor the API holds it (research/13, research/16).

## 11. 9–10 October: the viewing, and the pause

**The notes of 9 and 10 October came from a viewing, not from a test.** **Record:** the author's notes from "playing the
freeform and trial boards" were sorted into 30 faults, of which the studio "would have caught 9", with Riftwater
"essentially perfect" in the agent's summary (research/05, research/06). Neither source holds a match of a freeform
board before 27 November (research/13, research/16). **Account:** they looked at the new pgmvox maps together on the
mapdev server, and it was the first feedback on those maps (account §13, §18). Five were present: the author, Ruediger,
TTtie, and two staff members, mitchiii and wylt, whose lines the staff chat holds (account §18). An earlier instalment
had said "three" (account §13).

**The boards are now named.** **Account:** the boards shown were Hollowcrown, the board with two monuments, one
underground and one on a castle on a mountain; Lantern Karst, the flying capture-the-wool board; Hollow Mesa; and the
very first freeform board, Riftwater, which he has confirmed by name (account §14, §15, §18). **Record:** Hollowcrown's report gives two fortress mountains,
monument A in a tower on a spur and monument B in the temple of a delved city in a cavern; Lantern Karst is floating
karst islands with two wools a team; Hollow Mesa is a destroy-the-core board (`freeform/lib/boards/`). Hollowcrown, a
freeform board of October, is not the Haiku board Hollow Crown of 22 August. The observer chat asks about "the
brittlebush 3 example", so Brittlebush III was at least discussed (`sources/staff-chat-october/`, chat-5).

**The staff took the boards for touched-up work.** **Record:** five screenshots of the observer chat hold the words of
mitchiii, a map developer, wylt, an administrator, and TTtie (`sources/staff-chat-october/`; roles from account §13).
mitchiii asked "are all these ones unmodified from generated state?"; rockymine answered "yea", and mitchiii wrote "damn",
"compared to the other ones I saw" and "I would have assumed these were touched up". TTtie wrote "its over for
m*pdevs."; rockymine added "again, layout is 100% mine". wylt: "oh fuck", and later "maps look a lot more diverse".
Asked "how long does each one take? if you made all those in the past day or so?", rockymine wrote "30 min to 1h for
these complex maps" and "sometimes faster". On Brittlebush III: "he looked at the region file and i steered him", "then
he turned it into some form of grammar", "i mean, its literally just 5x5 pieces with 3 different styles", "and rules on
how they combine"; to "so you could give it half finished map and it finish it?" he answered "yep". The author decided
on 27 November that these lines may be used as they are (account §14).

**The viewing ended in a pause.** **Account:** there they decided to pause for the time being, because the maps were
slowly getting "too good", in looks and in diversity, with many new game modes (account §13). Later he added that the
pause was simply needed: for a month the "slop" maps (meant kindly) had been tested every weekend, the tool needed care,
letting the AI build twenty maps in a night works but prompting empty was never the aim, and more maps will be built
and tested (account §14). **Record:** on 10 October a controlled run with Sonnet 5.5 in both tools found "the two tools
made boards of comparable quality", and Ruediger proposed finishing the three best AI maps (research/03, research/15); on
19 October the author wrote "nicht so die Motivation AI Maps zu machen oder zu spielen. Genug Material haben wir ja."
(research/15). This pause is about making and playing AI maps; no record names the generator in it, and no commit or document
of the studio or of mapgen gives the maps' quality as a reason to stop the generator (research/23 §1, §6). The generator's freeze of 13
November is a separate event, five weeks later, with a reason of its own (chapter 12; account §38).

## 12. October and November: the port, the contest, the hand-built map, the freeze

**The studio absorbed its laboratory.** **Record:** on 15 October `docs/pgmvox-port.md` set the goal of a board "the author
cannot tell apart, by quality, from one built with pgmvox"; the rectangle plan retired on 18 October, a modifier stack of
landforms replaced the relief solver on 24 October, carves arrived on 25 October, and by 4 November every phase had
shipped or been parked except the grammar, which has no shipped line (research/02). Coldstore, built on pgmvox from his
concept world with signs, was judged "finished and the map.xml a success" (research/03).

**Other people used the browser, and the lines around it hardened.** **Record:** Countryside's regions were drawn in the
studio from 5 October and it reached CommunityMaps on 15 October UTC; 803's studio-made XML went up on 19 October
(research/11). On 11 October the award show's organiser, reviewing the first studio XML by someone else, said a tool
that outputs XML should output it ready, and while a work in progress "it shouldn't be 'advertised'"; the author
answered that he had hidden the model-made maps in the studio "because that might give a wrong impression to users.
There is no ai active on the page." (research/17). The same day a player wrote "The confusion is coming from AI maps
being banned but pgmstudio being a linked tool", and the map developer "PGM studio is not what's making AI
maps" (research/17). For his contest the map developer would list pgmstudio.de "As long as they can't use the opus function", because "using ai to actually do stuff for you is
banned"; by 11 November it had no submissions, and the author wrote "You can't call it a contest if it's me vs you and
you're the one judging in the end." (research/17). **Account:** Countryside on 9 October (account §5); the repository has
14 October in the uploader's zone (research/11).

**The fire-and-ice map, the ice map and the wool-and-core map are one map.** **Record:** on 15 and 16 October a branch
holds study forms and "Six blind entries to a Fire and Ice contest" by three Opus 5.5 and three Sonnet 5.5 agents, all
of which chose Destroy the Core (research/04). The author's own map is "a CTW and DTC hybrid for a fire-and-ice
contest": a bunker set into a mountain with the core in its face and an underground wool lane; the contest "had been
cancelled, and the map is an ice map", and both halves are one design turned 180°, not fire against ice (research/04).
On 25 November he sent the map developer its layer-by-layer model: "Note that it still is not AI. Just
having claude follow along." (research/17). **Account:** he began it about 17 October and has built it over a few
weekends (account §14); it is the map with the wool and the core that Minuyo and others first took for a model's work
(account §17). The cancelled contest is the map developer's, the one that drew no entries (account §18;
research/17).

**Agents could not compose his sketch, so he built it.** **Record:** from 2 to 7 November agents composed his sketch world
into a map set into a mountain, and every version was rejected, "the surface was not closed", "a ramp led into the
void"; "Every one of those failures passed some check that existed at the time"; then the agents' task became
understanding the half he built (research/04). **Account:** he has built it mostly by hand, in the game: WorldEdit to
move, delete and replace elements, and most of all Arceon's loft tool. He did not use the studio because he wanted to
try something new, knew the studio cannot make such forms and levels, and began straight away with a complex building
and a facade the browser could not do; in the game he had a better overview, could fly around freely, and could start
ideas and discard them. He used Claude to show what he had built in 3D, to analyse it and to get ideas, "few of which
were good" (account §35).

**On 13 November he froze the layout generator, a month after it had stopped changing.** **Record:** the ruling is two
commits of that evening, the first of which paused all new capabilities so that the backlog's fixes came first: "The
generator's behaviour is frozen — a fix or a speed-up that changes nothing it makes is welcome, a change to what it
makes is not"; the second moved its 21 layout entries off the board into the generator's idea pool, "The author froze
the layout generator: nothing changes what the composer makes" (research/23 §2). The last commit that changed what the
composer makes is of 14 October, the last to its code of 18 October, and the last commit on `main` of 14 November
(research/02, research/23 §3). No commit or document gives the reason (research/23 §2). **Account:** the reason is not
the October pause's, the maps' quality. It still follows the rules that emerged over time and has stayed relatively stable; at
some point more shapes were added, then the bedrock walls, later a little variation in the middle; but many of his
ideas made the composer somewhat worse, scaling the width for one, so an agent is told rather to adapt the generator's
output (account §38).

**The record has the additions, the one reverted round and the order of work, and differs on the order and on
"stable".** **Record:** the shapes came in July: the wool-approach families on 10 July, the hub forms on 18 to 20 July,
the shape catalogue page on 29 July. The middle was carved from 5 July and began to vary on 17 and 18 September, a row
of stones, two ranks facing each other, rows keyed to the front's legs. The composer placed bedrock walls from 23
September, one across each attack's route; before that he drew them (research/23 §4). So the record has the varying
middle five days before the walls, and his memory has it after them; "later" is right for September and wrong for the
first middle (research/23 §7). On 24 September at 06:44 UTC a round let "composed boards spend their budget on a wider
front, not a bigger hub", and at 09:20 UTC, two hours 36 minutes later, it was reverted to the walled composer with this
message: "The author judged the tiered round worse than what it replaced: the middle came out wider, but the hubs
turned uniform (every milli hub a 68-block ring, the double-hole, G and P gone) and the wool placement got worse. Too
many things changed at once; the round is parked as G278 to be taken one change at a time." The parked entry keeps his
width ranges "for when this is resumed"; it is the one revert in the composer's record, beside two entries parked "not
now" and "until composer changes are allowed" (research/23 §4). "Many of his ideas" may cover ideas tried in chat and
never committed, which the record cannot show (research/23 §9). Between 22 July and 14 October the composer's version
changed in 25 commits and the composed boards moved in 24, so it was stable after 14 October, not before; the rules half
holds, since on 14 October its gate composed 408 of 408 boards with no findings (research/23 §3, §7). The instruction to
adapt was in the mapgen briefs from 15 and 16 September, "A composed board is a suggestion, not a plan", and in the
studio's own entries, "Build it first as an adapted board in the Sketch … before any composer change": it is older than
the width round, which confirmed it rather than produced it (research/23 §5, §7). **Inference:** the freeze put into one
ruling for the whole generator what the board had already done for parts of it on 28 September and 4 November
(research/23 §3).

**The agents then read his half block for block and rebuilt only its ground, as lofts.** **Record:** the study of 27
November took his own download as region files, read every block of the half with the repository's Anvil reader and
kept it as built, the building, the facade and the rooms included; only the wool sheets of his ground were fitted again,
as lofts, with 3 of 18,801 blocks more than a block off, and the second half is the first turned 180° (research/21 §1).
For that the branch wrote twenty-four pieces between 2 and 27 November, among them a loft engine, a fit of lines to
built ground, a labelling of 42 spaces, a 3-D viewer and a gate for agents' variants; agents built fifteen variants for
the middle and for the cover over the building, and he kept five (research/21 §2, §4).

## 13. 27 and 28 November: the arcade evening, and "is it AI?"

**The freeform boards reached the public servers on 27 November.** **Record:** the five arcade boards played that night are
freeform boards planned and built on 8 October in commits co-authored by Opus 5.5 (`freeform/lib/boards/`; mapgen
`040b4da3` and the plan commits of that day). The author's notes and the match pages give
Lantern Pass at 21:46:51 UTC, 49 players, one minute eight seconds, Runners 1, Shooters 0; then on server-2 Loomfall at
23:53:50 (23 players), Lantern Drop at 23:57:11 (36), Spark at 00:01:17 on 28 November (26) and Curio Square at
00:06:01 (31, Hiders won) (account §15, §16). **Account:** Lantern Pass is liked but a little too short, the shooters too
slow, and runners can get stuck in the spawn; Loomfall is "a bit bugged", since players can stand on the wool blocks and
not fall; Lantern Drop "just worked"; Spark drew no complaints, though dying after a fall takes too long and its
panorama may be oversized; Curio Square was "okay", with spots where hiders stick and a redstone secret a player missed
(account §14, §16). Real gameplay is to be recorded next (account §14). **Record:** neither source holds an earlier match
of any freeform board, so this evening is their first on the public servers (research/13, research/16).

**Now the question runs the other way.** **Account:** he is asked, it feels constantly, whether whatever he builds is AI;
Minuyo asked it first of the fire-and-ice map; he finds it funny, and says it looked a little wild at the start, which a
model's work is not, since AI is more structured, and what it partly lacks is the creativity for the wild (account §17).
**Record:** on 27 November he asked TTtie "which important big ai fails did i miss?" (research/17); the organiser of the
community's map awards, the Mappys, asked him to present "best newcomer", and on 26 November he sent the organiser the
"Prompt-a-Map Sketch", a comic sketch made from the failures (research/17; account §17). AI maps do not count at the
Mappys (account §17).

---

## 14. What counts as an AI map

**"AI map" is a spectrum, and the useful question is who decided each part.** **Account:** the squared-paper map was his
drawing written down by Claude; many maps came from a deterministic generator; others are the model's own imagination,
yet all are executed deterministically by a tool (account §7). Research/12 splits a map into seven decisions — concept,
layout, terrain, colour, structures, objectives and XML, finishing — and names for each who decided and what executed.
The studio executes in most rows and decides in none; where an algorithm decides, a seed was chosen by someone
(research/12). Determinism does not settle authorship, because authorship lives in the inputs: a compiler is
deterministic and writes no program (research/12).

**Describing work by part and by degree is established.** **Literature (context, not record of events):**
Parasuraman, Sheridan and Wickens model a task as four stages, acquiring information, analysing it, deciding and
carrying the decision out, and let each be automated to its own level on a continuum from fully manual to fully
automatic (Parasuraman, R., Sheridan, T. B. and Wickens, C. D. (2000), "A model for types and levels of human
interaction with automation", *IEEE Transactions on Systems, Man, and Cybernetics, Part A*, 30(3), 286–297,
doi:10.1109/3468.844354); this rests on the abstract, the full text was not read. For game content, Liapis, Smith and
Shaker describe "a sliding scale on the type and impact" of the person's and the computer's initiative, from
computer-aided design, where the person directs and the computer does what it is asked, to interactive evolution,
where the computer proposes and the person only gives feedback; they add that every mixed-initiative generator built
so far gave the person "sole responsibility" for what the design is to be and how it is solved (Liapis, A., Smith,
G. and Shaker, N. (2016), "Mixed-initiative content creation", in Shaker, Togelius and Nelson (eds.), *Procedural
Content Generation in Games*, Springer, 195–214, doi:10.1007/978-3-319-42716-4_11, §11.1 pp. 195–196, §11.2.1 p. 198,
§11.5 p. 212; full text read). Yannakakis, Liapis and Alexopoulos define mixed-initiative co-creation as both parties
contributing proactively, "although the two initiatives do not need to contribute to the same degree", and test it
with five game designers using Sentient Sketchbook, a map-sketching tool whose suggestions were taken up in 15 of 24
sessions (Yannakakis, G. N., Liapis, A. and Alexopoulos, C. (2014), "Mixed-initiative co-creativity", *Proceedings
of the 9th International Conference on the Foundations of Digital Games*, §1, §6.1; full text read).

**Recent work states the same split for language models.** **Literature (context, not record of events):** Zhang, Wang
and Yi separate agency, which "primarily concerns intentional initiation", from control, "the operational means of
executing those intentions", and name the locus of agency as "who holds primary decision-making authority"; their
parties are human and AI, and "routine automation without creative contribution" is outside their scope (Zhang, S.,
Wang, H. and Yi, X. (2025), "Exploring Collaboration Patterns and Strategies in Human-AI Co-creation through the Lens of
Agency: A Scoping Review of the Top-tier HCI Literature", *Proceedings of the ACM on Human-Computer Interaction* 9(7),
CSCW413, doi:10.1145/3757594, §2.2 p. 4, §2.3 p. 5, §5.2 pp. 12–13; a review of 134 papers; full text read,
arXiv:2507.06000v2). Issak, Rezwana and Harteveld split control in co-creation into autonomy, initiative and authority,
each running from full human to full AI, authority being "the extent of decision-making or directing power" (Issak, A.,
Rezwana, J. and Harteveld, C., "MOSAAIC: Managing Optimization towards Shared Autonomy, Authority, and Initiative in
Co-creation", arXiv:2505.11481, 2025, preprint with no venue printed, abstract p. 1, pp. 3–5; full text read). Feng,
McDonald and Zhang name five levels of an agent's autonomy by the user's role, operator to observer, the lowest being
"User directs and makes decisions, agent acts" (Feng, K. J. K., McDonald, D. W. and Zhang, A. X. (2025), "Levels of
Autonomy for AI Agents", arXiv:2506.12469v2, an essay accompanying a Knight First Amendment Institute publication, Fig.
1 p. 1, §3 pp. 4–8; full text read). For games, Gallotta and others distinguish a model as "a designer for the game
(replacing or assisting a human designer)", the automated designer against the design assistant with whom "the designer
remains in control", and file Minecraft building generation under the first (Gallotta, R., Todd, G., Zammit, M., Earle,
S., Liapis, A., Togelius, J. and Yannakakis, G. N. (2024), "Large Language Models and Games: A Survey and Roadmap",
arXiv:2402.18659v5, preprint, §3 p. 2, §3.8 p. 8, §3.9 p. 9; full text read). That generator, T2BM, has a model write a
building as JSON and rule-based code complete its block names "with a default value such as white or oak" and place it,
a step the paper counts as a module, not a party (Hu, S., Huang, Z., Hu, C. and Liu, J. (2024), "3D Building Generation
in Minecraft via Large Language Models", accepted at the IEEE Conference on Games 2024, arXiv:2406.08751v1, pp. 2–3;
full text read). **Inference:** research/12's matrix keeps the separation of deciding from carrying out, which
Parasuraman, Sheridan and Wickens, Zhang, Wang and Yi, and Feng, McDonald and Zhang each draw in their own terms, and
adds two things none of these works has: a third party, the algorithm that fills in from a seed or defaults and is
neither person nor model, where each work counts two parties, a person and a machine; and the split of one map into
seven decisions, so that one map can be a person's in its concept and a model's in its terrain. The works sort a system,
an agent or a single contribution; none cuts one finished piece into its decisions (research/26). Where a model chose
what a map was to be, it took the part that Liapis, Smith and Shaker found every generator of 2016 left to the person
(research/26).

**The question was asked of tools before it was asked of maps.** **Record:** the layout generators of 2025 were built by
chat models from an algorithm he brought: v0 was asked to "implement this layout generation", and of the Gemini tool he
wrote "I kind of came up with some algorithmic steps for creating the layouts and it simply made it"; the 3 × 3 grid
behind both was his own specification of 15 August 2025, given to ChatGPT and Claude the same evening; the editor that
followed was committed by him in small steps, with its schematic writer taken from a Claude artifact and much of it
shaped in chats, and the analysis of 2026 is mostly Claude-written (chapters 1–3; research/17, research/18, research/20
§13). **Inference:** the split the table draws for maps, a person deciding and a model executing,
was already the split of the tools that came before them; no map of those months reached a server.
**Literature (a parallel, not a cause):** programmers working with models in 2025 kept a similar split. In five streamed
videos from four skilled programmers, Sarkar and Drosos found that creators mostly "formulated objectives before
engaging with AI tools" and that in debugging "the human diagnoses and plans, and AI executes the fix" (Sarkar, A. and
Drosos, I. (2025), "Vibe coding: programming through conversation with artificial intelligence", *Proceedings of the
36th Annual Conference of the Psychology of Programming Interest Group (PPIG 2025)*, arXiv:2506.23253v2, §2.3 p. 5,
§3.2.1 p. 7, §4.1 p. 20; full text read). Of thirteen experienced developers observed by Huang and others, eleven
controlled the design and all controlled the implementation "at some level", and the surveyed developers judged agents
suited to well-specified and repetitive work (Huang, R. (L.), Reyna, A., Lerner, S., Xia, H. and Hempel, B.,
"Professional Software Developers Don't Vibe, They Control: AI Agent Use for Coding in 2025", arXiv:2512.14012, first
posted December 2025, v2 of 18 August 2026, preprint, §3.2 p. 4, Table 5 p. 6; full text read). Both studied people with
professional software skill, in single sessions; neither describes one hobbyist building a tool over a year.

| # | Category | Who decides, what executes | Maps (source) |
|---|---|---|---|
| 1 | Hand-made | a person decides and builds; a tool at most writes the XML | the fire-and-ice map, Vauxite, Drastic Change II, Bridgid II (research/12) |
| 2 | Person's design, algorithm's detail | he draws (with Ruediger, by his message); the studio solves, paints and grows the rest | No Blocks Placed (research/12, research/17) |
| 3 | Person's drawing, model's pen | he supplies the drawing, text or objective; a model writes it | Base 2-Island, Kuusepuu CTC, Millrace, Wandering U, Slipway (research/12) |
| 4 | Algorithm's layout, model's spec | a model states numbers; the seeded composer lays out | the first fifteen; Hollowmarch, Sootcombe; by his word most of the 24 August boards (research/12, research/17) |
| 5 | Model's design in the studio, person's rulings | a model decides through the studio's vocabulary; he steers by brief, notes and rulings | Sunspit, Interchange, Overwall, Alderfen Holm, Kilnholt Cut, Mirkholt, Scarbutte, Gypsum Reach, Delverdale (research/12) |
| 6a | Model's script inside the author's tool | the model writes the program, in his repository, on his world writer and later his library | Riftwater, the freeform and arcade boards, Coldstore (research/12) |
| 6b | Model's own tooling | the model and its own pipeline make map and XML | Cedar Crossing and arcadeboss's later Grok maps (research/12, research/15) |

**The words the community used drew the line in another place.** **Record:** a staff member in the thread spoke of
"pure-AI maps" wrapped in an event; the author, in the forum, said the XML is not written by the agent but generated
deterministically, and "The ai is simply using a web tool that you could use to make maps yourself as well"; the
map developer accepted the studio "If the projects vibecoded" but had first thought "it was an actual AI
generating the layouts"; his contest allowed the studio but not "the opus function" (research/17). Ruediger's alert of
27 September said "ai assisted maps" (`sources/slop-sunday-announcement/`).
**Inference:** the community's line runs between a model that decides content and a tool a person drives, which is
research/12's line between categories 3 and 4.
**Literature (a parallel, not an explanation):** in a 2025 survey of 155 employees of one technology company, asked
about hypothetical writing with a partner, content contributions earned more authorship credit than form contributions,
and "AI was assigned less credit for equivalent contributions" than a human partner (He, J., Houde, S. and Weisz, J. D.
(2025), "Which Contributions Deserve Credit? Perceptions of Attribution in Human-AI Co-Creation", *CHI '25*,
doi:10.1145/3706598.3713522, abstract p. 1, §3.2 p. 8, §4.2 p. 10, §6 p. 22; full text read). Nothing in the record says
the community drew its line for this reason.

**On the layout he was plain twice.** **Record:** in October he wrote "again, layout is 100% mine" of the boards shown
(`sources/staff-chat-october/`, chat-2); on 2 July, "I kind of gave the layout idea to him" (research/16). For Riftwater
the record has him giving ingredients and a mode, no layout (sessions/00), so the October sentence is a claim about the
boards shown, not about every freeform board. **Account:** the agents mostly took the composer's base and did nothing
with it (account §8). **Record:** this holds for the first fifteen, Hollowmarch and Sootcombe, and fails for Whinberry
Ring's reshaped outline and Heftfold's walled island (research/12).

**The models differ in the record as he says they do, but less cleanly.** **Account:** Sonnet's maps were worse whatever
the numbers say; late in the year Opus's were clearly better (account §1); early and Sonnet maps were flat, too large,
with objectives too close (account §3). **Record:** on 12 September he ranked them for TTtie, Opus above Fable, Haiku and
Sonnet short of it (research/17); on 21 September Opus 5's dead ground was lower on three of four boards; on 10 October,
with Sonnet 5.5 in both tools, the tools came out level; the boards he finished or called a success were Opus boards
(research/03, research/05). No run compares Opus 5.5 with Sonnet 5.5 on one brief (research/03).

## 15. The tests, match by match

**A map got a test after a look on a local server.** **Account:** every map in the repository was looked at on a local
test server, often with Tttie, and that look decided whether a map got a test (account §12). Those looks, and the walks
on mapdev, leave no match record.

**The API turned the inferred evenings into documented ones.** The log misses matches; research/13 found the gaps from
the counter and research/15 matched them to the zips. **Account:** the evenings were event rotations, which the plugin
did not report (account §9). **Record:** the API holds every row of the log and 388 public-server matches more, among
them every map of every evening, in the order played (research/16). The table is the catalogue; starts are UTC, players
the API's distinct participants.

| Evening (UTC) | Server | Sent beforehand | Matches in the API, in order | Log beside it |
|---|---|---|---|---|
| Wed 24 Jun | server-2 | uploaded 21:47 | Capture the Wool CTW 21:51, Vauxite, Drastic Change II (3) | gap 72–74 |
| Thu 2 Jul | server-2 | zips to TTtie 19:26; recording | Base 2-Wool 20:23, Base 2-Island, Base 4-Team (3) | gap 22–24 |
| Tue 14 Jul | server-1 | uploaded 00:27 | Bridgid II 00:31 (2 s), 00:53 (2) | first log play 15 Jul |
| Mon 27 Jul | server-2 | uploads 21:33, 23:10 | Kuusepuu CTC 21:42, 23:15, Hello World Micro 23:25, 23:43, Kuusepuu CTC 00:25 (5) | Bridgid II 20:55, Base 4-Team 00:30 |
| Thu 6 Aug | server-1 | zip 20:11 | Wandering U 20:17 (1) | gap 88 is Arch |
| Fri 7 Aug | server-1 | uploaded 18:58 | No Blocks Placed 19:01 (1) | Bridgid II 19:17 |
| Wed 12 Aug | server-1 | mapdev 21:19; uploaded 21:20 | Viridian 21:43, Thornwake 21:54 (2) | gap 167–168 |
| Mon 24 Aug | server-1 | 6 maps, 18:58 | Hollowbank 19:08, Sunspit, Siderite Bowl, Hollowmarch, Cairnmeadow, Elderwold (6) | gap 52–57 |
| Tue 25 Aug | server-1 | 1 map, 20:22 | Tarnfell 20:37 (1) | none |
| Mon 31 Aug | server-2 | 8 maps, 20:42 | Brackenfold 21:00, Millrace 21:06 (2) | Hollowmarch 21:18 |
| Fri 4 Sep | server-1 | 6 maps, 20:32 | Lodestar Yard 22:36, Scarrow Delph, Quiverstone Mesa, Lodestar Yard, Mossgill, Weirbank, Alderfen Holm (7) | Millrace before; six August boards after |
| Sun 13 Sep | server-2 | 11 maps, 21:18; Ruediger's order | Kilnholt Cut 21:39 … Whinberry Ring, in his order (11) | Alderfen Holm, Millrace after |
| Sun 20 Sep | server-1 | 7 maps, 21:25 | Fallowgate 21:53, Orchard Holm, Peatgarth, Grykefell, Mirkholt, Peatgarth, Redmarl, Hushwater (8) | Millrace after |
| Sun 27 Sep | server-1 | 11 `/event add` 20:55; 2 more 21:57 | Sedgefall 20:59 … Redcut, Delverdale, Whitstone Weald (13) | gap 99–111 |
| Fri 27 Nov | Loomfall on server-2; others not given | arcade boards | Lantern Pass 21:46; Loomfall 23:53, Lantern Drop, Spark, Curio Square (5) | after the log ends |

The 27 November row comes from the match pages and the API as the author's notes give them (account §15, §16); the
others from research/16 and `sources/match-status/`.

**What is now documented match by match.** **Record:** every evening from 24 August to 27 September, with each map, its
order, its players and its winner; the four counts research/15 had fitted are exact, since the missing numbers were 7,
11, 8 and 13 and the API has 7, 11, 8 and 13 unreported matches, the extras being Lodestar Yard and Peatgarth played twice
(research/16). The earlier single plays — the three June maps, the three Base maps, Bridgid II, the cake and the micro,
Wandering U, No Blocks Placed, Viridian and Thornwake — are documented the same way, and so are maps the log calls
absent: Scarrow Delph, Whinberry Ring, Delverdale and Whitstone Weald (research/16).

**What remains inferred or unrecorded.** That the evenings were run as event rotations is the author's account; the API
does not say how a match was started, and on 2 July the recording shows Base 2-Wool set next without a vote, while the
388 include many matches that are not tests at all (research/16; account §9). He has since said that he believes the
first two test evenings had their maps set by hand and the later ones ran as a rotation, a point he calls "absolut
unwichtig", entirely unimportant (account §18); which two evenings he means is not stated. Which version of a board was played is
inferred: Millrace on 31 August was the model's, and Sunspit and Hollowmarch were played before their 5 September
rebuild. The walks on mapdev (2 July, 12 August) are documented only by the recording and a message; the looks on a local
server and the viewing of 9–10 October are not documented as matches at all.

**Read together, his memory is right in shape and short in count.** **Account:** three or four sessions in one intensive
month, every or every second weekend, sometimes twelve maps in a row, no logs (account §3). **Record:** from 24 August to 27
September, 35 days, the API holds seven evenings of this project's boards, five of them with six or more maps, three of
those on consecutive Sundays, and the largest thirteen in a row (research/16). Before them, from 24 June, came single plays of the
summer's experiments on the evening each arrived. Millrace was set after the event on 13 and 20 September and before it
on 4 September; the author says it was played to show players a model's map finished by people (research/15; account
§9).

**No long destroy match exists, in either source.** **Record:** the longest match on a destroy board of this project is
Glassmere's, a DTC board, 15 minutes 47 seconds on 13 September with 59 players; Brackenfold's 15 minutes 15 seconds on 4
September follows (research/16, research/13). The 388 hold long matches, ClayClay at 1 hour 48 minutes, but none on a
board of this project (`sources/match-status/api-matches-not-in-match-status.csv`). Matches of over three hours on
ordinary capture-the-wool maps are in the author's own logged data of early 2026 (chapter 3), a different mode and
different maps from the model-made ones.

**What was learned reached the studio as rules, not as records.** **Record:** the one played fault in a commit is
Kuusepuu's "Reported live" (research/06). **Account:** Hollowmarch's frontline led players into the void, and a check now
requires the frontline to sit inside the build zone; Kilnholt Cut's tunnel, a diagonal way between the two sides, was
found by players; the forest beside one of Mirkholt's wool rooms, where players could hide, could be set on fire with
flint and steel, and the wool room itself cannot burn (account §11, §35; sessions list). None of these plays is described in a record;
the API now dates the matches in which each could have happened.

## 16. What players and staff said

**The first audience laughed along.** **Record:** on 2 July the voices in the call are amused throughout; the players
saw "the greybox"; the server poll gave the Base maps 3 of 4 (research/16). Its sharpest line, nuttydragon's "we need
updated OCC AI legislation", was a joke, and by September it was a question.

**The forum thread of 20 to 24 September is the one public argument.** **Record:** 247 messages kept (research/17).
Against the opener's "spirit of a map (human creation)", the author wrote "No actual map data is being used to train
anything. The ai is simply using a web tool that you could use to make maps yourself as well. I'm just trying to make
mapmaking more accessible", pointed to Millrace as what the evenings were for, posted "10 human hours" with a
picture of Millrace, meaning his and Ruediger's work on it together (account §30), and wrote that the why "is simply curiosity and fun" (the line he had drawn to samschaap in February 2025, rules
rather than training; chapter 1), and named Ruediger and four others as having supported the
experiments. A staff member answered for the event: "we're of course aware that the generated maps are of no
artistic value", which was meant ironically (account §30), and "a month or two ago we had just stone pillars and boxes
as the output". One player asked for an AI
disclosure in the XML "in a structured way, not just freeform author field"; a second player: "No genuine feedback came
from this thread outside of" that suggestion. The players were divided: a third player, "all the maps played today
were really bad"; a fourth, on learning a map was model-made, "bro i loved that map"; a fifth found everything played
alike. The third also wrote "this is also at least the 2nd AI map event afaik" (research/17). **Record against it:** by the API, boards of
this project had been played on six evenings before 20 September: 12, 24, 25 and 31 August, 4 and 13 September
(research/16).

**The map developers held a line, and moved it once they saw a tool.** **Record:** a map developer, four days into the
thread: "just cause I find it interesting doesn't necessarily mean that I'm ok with the idea of it being on the main
server"; the award show's organiser's condition of May and October standard for studio XML; the contest's rule
(research/17). Chapter 12 gives the October lines.

**The staff who saw the October boards were impressed.** **Record:** "I would have assumed these were touched up", "its
over for m*pdevs.", "maps look a lot more diverse" (`sources/staff-chat-october/`). **Inference:** between the thread's
"never heard of an AI PGM map" on 20 September and the October viewing lie the freeform boards.

**Maps a person made were taken for a model's from the start.** **Record:** an administrator took No Blocks Placed for
"the ai map" in August (research/17). **Account:** players take the fire-and-ice map for one now (account §17). **Inference:** the
question has outlived the evenings.

## 17. What the hand-built map shows

**The map he built deliberately breaks the mode's dull shape.** **Account:** it sits in a cauldron of walls and a bunker
facade; routes are knitted together — tunnels, an underground lane, an overground way to the core, a hole from the big
floor into the lane, a door high in the facade reached up a hill; the core can be taken from the hollow below or from
above, the wool by dropping through a hole, along the lane or through the ceiling; it grew around the facade, and agents
never think about routes before they build (account §3). **Record:** the half spans x −15 to 104, y 0 to 91, z −56 to
101; the study names 42 spaces; its terrain is 23 lofts with a median tilt of 36 degrees; its retaining walls are 19, 13
and 14 blocks tall; the colours of its wool carry meaning, yellow for connecting ground and light blue for hills
(research/04, `renders/hand-built/`).

**It shows what a check cannot.** **Record:** agents treated a hollow map as solid, painted colour as a blanket, and relayed
passing checks on variants he saw as plainly wrong; "a geometric rule is not a design" (research/04). **Account:** it has a
dead area that makes sense, likely the back around the wool lookout and hills, so "dead" is subjective (account §1, §3);
the dead-ground rule would refuse it at more than 12 percent (research/05). It will be finished by him in snow, stone, ice
or grass (account §8). **Inference:** the twenty-seven months went from a spanning tree to a grammar and from words to coordinates, and the
newest map returns to the first category, with the models put to reading it (research/12); his own message calls it "not AI.
Just having claude follow along" (research/17).

**What he says it shows is a limit, not a verdict on the tool.** **Account:** the studio is limited; fine detail a person
still does better in the game itself. For large concepts and planning it is very strong, and agents can use it
considerably better and more finely than a person, since setting single blocks or writing new functions and patterns
does not bother them. The tool is helpful all the same; this map in particular is very many-layered, with its tunnels
and levels (account §35). **Inference:** so the hand-built map marks where the studio's reach ends for a person working
alone, not where it ends for an agent.

**Most of what modelling it needed exists off the branch; the loft exists nowhere.** **Record and inference:** of the
twenty-four pieces the branch wrote, ten have an equivalent in the studio, in pgmvox or in the mapgen tools today — the
tunnels and stairwells, the stacked levels, the half turn, the closure reading, the region writer, the pictures,
carrying a building across as blocks — eight have one in part, among them the labelling, the viewer, the gate and the
steepness measures, and six have none anywhere (research/21 §3). The six are one capability seen three ways: a surface
lofted between ordered lines of points, which his loft tool makes in the game; reading such lofts out of built ground;
and handing them back to the game as points to click and blocks written into his world. The studio states ground as one
height a column on each layer, takes a world built elsewhere into Configure as a scan rather than as layers to draw on,
and shows a stack one storey at a time, which fits his assumption that showing all of it in the browser would have been
unclear (account §36; research/21 §1, §3). His "limited" is borne out and narrowed to that kind of shape and that round
trip; the variants bear out his "few of which were good", five of fifteen kept (research/21 §4, §6).

**He decided against a rebuild as a comparison.** **Account:** on 28 November he named the test he would value, his map
against a rebuild in pgmvox with new functions and one with the current state (account §35), and declined it the same
night: new functions had already been needed on the branch to draw the levels and in effect to rebuild the loft tool,
the height levels are hard to realise, and his original is unfinished, the mountains over the bunker and part of the
underground still missing. "Weil die Lessons daraus haben wir schon." He asked for the results to be written up instead
(account §36; research/21). What a rebuild would have to hold equal, if one is ever run, is in research/21 §7.

## 18. December 2026: the bunker becomes a shape, and the ground is laid in his order

**The hand-built map handed the studio two ideas, and in December both became part of it.** **Account:** the map is
where the idea of the enclosure came from; now that the enclosure is a feature of the studio and takes different
forms of shapes, it deserves its own section, and so do the advances in the step-based terrain, which aims to mimic
how he designs terrain and adds another layer of intention on top of the design; the most critical issues in the
terrain are fixed (account §41).

**The underground was measured off his map before anything was built.** **Record:** on 3 December the notes for
pgmvox took Fire and Ice's underground section as the reference: a wool lane about 34 by 48, its floor at y 4 to 8
and its ceiling about 15 over the walk, an L-shaped great hall about 30 by 30, and a stair tower two wide from y 10 to
50 (mapgen `freeform/lib/studies/dtm-plot/NEXT-FEATURES.md`). The same morning pgmvox gained large underground
spaces, halls, lanes, void sides, holes and stair shafts held through the terrain with their closure read back, and
two boards were built on them: an ordinary CTW board with its wool lane underground at the map's scale, and a DTM and
CTW hybrid half with its wool room as a box in a mountain (mapgen `7c714d22`, `21c6ceda`, `bcdfe063`). The notes
judged that "the DTM and CTW hybrid did not work" as a layout (`NEXT-FEATURES.md`).

**That afternoon's walk settled that there would be one system.** **Record:** he walked seven pgmvox maps on the build
server for 69 minutes, 372 sentences, placing 1,365 blocks and breaking 1,098: stairs rotated wrong on roof ridges
("These rotated stairs are not a feature, they are a bug."), houses eaten into by whatever was laid after them,
boulders that filled only the air around them, and the ruling "Do not duplicate tools: the studio is one ecosystem."
The roof, he said, "was fixed once already" (`maps-feedback.md`). The same day he settled the architecture: every
rule, game piece and ground step a map depends on becomes C# in the studio, with the build split at the ground so the
ground can come from more than one source (pgm-studio `docs/pgmvox-port.md`, `4db362d`).

**In the studio the bunker became a shape an author draws.** **Record:** on 5 December at 01:14 a polygon stating
`operation: enclose` laid an underground section (pgm-studio `320de8d`). The author draws the floor, and the build lays
the rest outward from it: the hall's air up to a flat roof 13 over the floor, a void 3 wide, fill 2 wide, a bedrock
ring 1 wide, and over the roof a cover of ground 2 deep, or the hill that already stood there (`docs/tools/sketch.md`,
*An underground section*). Within two days it took the forms his map has. Polygons whose floors touch are one section,
so a lane that changes height, a landing and a crossing are each a shape at its own height; a section states void it
adds or holds back, openings to the outside and the pillars between them (`0e314d3`); an entry rises in a flight to
a flat place between cheek walls (`8bd1e4c`); a wool room stands under a lower roof of its own (`498fc47`); a hole cut
into the floor keeps the surround round it (`192d319`). Its lining is its own theme's wall, with one team band
(`24b429f`), and map-hybrid-r5 was restated as a stored sketch map and built by the studio's own export (mapgen
`d2f69da2`). **Inference:** what he built round his bunker by hand is now a polygon and a few numbers; the routes
through it are still the author's to draw.

**The stepwise ground is his own way of lofting, written down as steps.** **Record:** between 1 and 3 December three
ways of making ground were rejected on the ground: plans of areas, a whole landscape from noise forms ("almost as if
you didn't listen"), and a night study that read Alpine Mining II back from his screenshots (`REFLECTION.md` §2). What
survived is the order he lofted Alpine Mining II in by hand: the path first, the places on it, then the land outward
from them, in small two-click lofts from the road's edge, mountains as crest lines, a mesh over what remains, and
caves, rocks and water last (`REFLECTION.md` §1). His walk of design 9 gave the first step, six lofts laid in lapis:
"The bigger a loft, the more mistakes it brings down the line; small ones keep control" (`design8-notes.md`). Each
step reads what the steps before it laid, because his verdict on design 10 was that "each step ignores what the steps
before it made", and each keeps its own colour of wool, so a fault on the finished board names the step that made it
(`REFLECTION.md` §1). On 4 December the frame ran in the studio's C#, the road its first step and its flats and mesh
lofted, triangulated and blurred, and every build kept a record of which stage wrote which courses (pgm-studio
`fafaa30`, `8ae802d`, `f133ed4`). **Inference:** that record is the layer of intention he names: a column of ground
answers not only how high it stands but which decision put it there.

**His walk of eight studio-built worlds became code within a day.** **Record:** on the night of 8 to 9 December he flew
eight worlds for 80 minutes, 403 sentences, placing 1,289 blocks and breaking 1,035 (`walk-2026-12-08-feedback.md`).
The base shapes were good; what broke them was small-scale artefacts, single blocks, one-block holes a running player
sticks in, spurs, straight lines that read as made and staircases of equal steps, and the goal was a Goldilocks zone
between unwalkable noise and ground "too geometric or too regular" (ibid.). On 9 December a read named every such
artefact on a built board by the step that laid it, and a chain of fixes began to run after the ground's stages, each
one of his hand edits written as a rule: single blocks evened, height lines cleared of arms too narrow to stand on,
walls of six or more smeared into steps of one and two, square corners cut, creases jogged, staircases slid out of
line, long step edges broken and the board's two-wide edge stairs set back (pgm-studio `20216e0` to `a6ba3b7`;
`docs/tools/sketch.md`, *The ground's fixes*). On the walked snow half the knobs along the outline fell from 49 to
none, and the edge fix lowered 199 columns, 44 of the 60 he had cut by hand (`96191c6`, `a6ba3b7`). On 10 December the
ground over a bunker's roof kept its own paint and took its snow, and a boulder bedded over a shallow roof stopped
breaking its bedrock (`ba191ff`, `12529b0`). **Account:**
the most critical issues in the terrain are fixed (account §41). Whether still water freezes and grass spreads on the
1.8 server waits on a test in the game (pgm-studio `BACKLOG.md`, `WE238`).

## 19. What remains open

**Where record and recollection disagree.**

| Subject | Account | Record | State |
|---|---|---|---|
| Aerie's unplayable XML | unplayable, stated flatly (account §11, §12) | no record; the model reported the gate open (sessions/06, research/14) | his account against the record; inference supports his guess |
| The freeform instruction | "I don't like it, think"; he gave nothing (account §1, §7) | "what if … his own sort of script"; ingredients and mode were his (sessions/00, 01) | settled: the "what if" sentence was the trigger, his prompt (account §35); his first memory compressed it |
| Games logged | about 4,000 (account §18); "3700", then "under 3000, maybe 2700" on seeing the chart (account §21) | 689 and 3,000 in his messages (research/15); 2,452 processed in CTWAnalysis's summary of 9 March (research/18); 2,450 in the chart's daily table, 18 January to 8 March (read off a picture) | record and chart agree, the memory is higher; he says the repository may be out of date |
| The XML regions of 6 November 2025 | world import "showing a few XML regions" (account §18) | world import on 6 November; XML import and regions on 10 November (research/18) | his date belongs to the world import |
| The pause | from December "bis Februar auf jeden Fall" (account §18) | no commit in four repositories 21 December to 30 January; `pgmlogger`, praised on 9 December, committed on 9–13 December and 1–25 January (research/15, research/25 §3); match files from 24 January (research/18); the chart's first match 18 January (account §21) | consistent for the four repositories; the logger was written through the pause and ran through its end |
| The three May steps | the start of PGM Studio (account §18) | in CTWAnalysis's viewer, 14, 15 and 29 May; `pgm-map-studio` opens on 31 May (research/18) | his order right, the repository another |
| Leaving the editor and the analysis in May | left both in May (account §18) | the editor 19 Claude commits on 30 July, the analysis three on 9–10 August (research/18) | right for daily work, not for every commit |
| "143 contaminated maps" | the last line of the reply in his screenshot of 20 March; he does not know what it refers to, perhaps the server's tracking logs (account §21) | "contaminated" in no commit; `a624eb5` of 19 March counts "143 of 177 maps" whose terrain heights decoration above the build ceiling corrupted (research/19 §2) | the record answers it, and not as stowaways |
| The first world imported, 6 November 2025 | Annealing (account §18), corrected to Agrostid (account §25) | no commit names it; the picture's 184 × 267 fits Agrostid's extent and no Annealing map's (research/19 §1) | the correction stands; inference supports it |
| The stowaways | "very many" maps; Golden Drought VI updated by Sam (account §25) | three commits by Sam of 14–16 March 2026 use the word: Agrostid, Mame, Wintertime; no Golden Drought VI commit in 2026 (research/19 §2) | three in the record; more exist, the named ones the most extreme (account §35) |
| The beginning | 30 August 2024, "Ja echt 2024." (account §26) | the chat's own timestamps, 17:34–18:32 UTC on 30 August 2024, its two pictures and three artifacts (research/20 §13) | the record confirms his date |
| The friend of October 2025 | helped; wrote none of the commits; the author later stopped developing and looked after Claude instead (account §26, §28) | two identities, both the author's by inference; the schematic writer is Claude's artifact (research/20 §13) | settled by the account; no record contradicts it |
| Those present at the viewing | "three" (account §13) | five by his later answer (account §18), and the staff chat holds four names | five stands |
| Why the generator stopped | not the October pause's reason; his ideas made it worse, so agents adapt its output (account §38) | the freeze of 13 November gives no reason; the width round of 24 September reverted as "judged … worse"; adaptation briefs from 15–16 September (research/23 §2, §4, §5) | his reason stands, the only one given; the maps' quality was the October pause's reason |
| The generator's additions | shapes, then the bedrock walls, later the middle varying (account §38) | shapes in July; the middle varying 17–18 September; composed walls from 23 September (research/23 §4) | the record's order: the middle before the walls |
| "Many of his ideas" made it worse; it "stayed relatively stable" | account §38 | one reverted round and two parked entries; 24 commits moved the composed boards between 22 July and 14 October (research/23 §7) | stable after 14 October; other ideas, if tried in chat, are not in the record |
| The teaching folder and the letters | the do's and don'ts came out of describing shapes in text (account §38) | the folder opened on 5 July with drawn plans and holds no letter grid; the `t/v/w` grid is of 10 July (research/22 §0, §2) | the folder is older than the grid; the word "tetris" and the o/x grids of 26 June are older than both |
| The model turning drawings into text | later only drawn examples, converted by the model (account §38) | no commit shows it; the plan printed as characters from 18 August; a picture turned into a text diagram on 30 August 2024 (research/22 §1, §3) | open: the dates fit, the chats are not in the record |

**Facts the sources leave open.**

- **The prehistory:** which Claude model answered in the chats of 2024 and early 2025, since the field was overwritten
  for them (research/20 §14; ChatGPT's answers carry their model, `gpt-4o` in February and April 2025); the pictures he
  attached to Claude chats other than the three kept; the attachment of the first v0 message, now inferred to be the
  ChatGPT script of 15–16 August 2025 and not seen, since the v0 account is out of reach (research/20 §13). Settled on 28
  November: the April 2025 figure is ChatGPT's, the February charts are downloaded, and the two ChatGPT chats known by
  title are not about maps (research/20 §14).
- **The stowaways:** whether Sam's update of Golden Drought VI exists (perhaps in PrivateMaps) (research/19 §2). Settled on
  28 November: more maps had them, and the ones named were the most extreme (account §35).
- **July:** the zone of the sketches' 23:43 stamp; the page or artifact the catalogue pictures of 11 July were taken
  from (research/19 §5).
- **The early repositories:** whether a repository `ctw-layout-editor` exists, which the author thinks differs from
  `MinecraftLayoutEditor` and the record does not show (account §18; research/18); whether the friend was present at the
  hex-dump chat of 8 October 2025, the day before the chat in which he planned to "anfangen" with him (research/20 §13).
- **The logging:** whether the author's local data holds more than the 2,452 matches the repository processed
  (research/18; account §21); on which server `pgmlogger` ran and from when, who waved it through and when, whether
  players were told, and who removed it before 22 March and why (research/25 §7; account §40).
- **2 July:** the file list of `711e539`, which the author says carried the Base maps (account §18); the speaker spelled samshaap and samschaap in research/16.
- **Bridgid II's earlier test:** whether Ruediger's "nochmal testen?" of 14 July followed the API's two matches that
  night or refers to an earlier test (research/15, research/16).
- **The evenings:** which two test evenings the author means as set by hand (account §18).
- **The forum:** who opened the thread; what "AI maps being banned" (a player, 11 October) referred to (research/17).
- **The hand-built map's study:** which of the ten dropped variants fell to which fault, one by one. The rest is
  answered: he uploaded the region files himself, in two states, 2 and 27 November; the ten variants were dropped
  because the middle had grown beyond the area he had named and the ground over the bunker was too low to cover the
  stairwells; how the loft tool stores its lines he does not know and does not count as important (account §37;
  research/21 §9).
- **Smaller points:** whether the 17-block oak on No Blocks Placed is the generated tree (research/08); which session drew
  the probe board's tunnels (sessions/10); what "Muse Spark" is (the author believes a Meta model; account §12); the
  Annealing dates (research/08); the briefs of the first fifteen, Heftfold and Whinberry Ring; the openings of sessions
  2, 4, 5, 7, 10 and 12 (research/12, `research/sessions/`).

**The maps got clearly better under the rules, but which rule made which gain was never measured.** **Record:** from
15 August an agent could ask for any of 125 rules by id; a rough count of rule ids in the code now gives 247, and the
author spoke of roughly 300 rules checked per map (research/02, research/17). On 9 September three rules stopped
reporting things that were not true; a switch "for measuring what the rules cost an author" came on 10 October, and no
committed result says which rule produced which gain (research/02). Gameplay questions go to the author since 13
August (chapter 7). **Account (brief):** clearly better maps, but which rule causes which gain is not measured, and
some rules still raise findings they should not (film/NEXT-history-film.md).

**How an adapted board is judged is future work, and it first needs a definition of good and bad.** **Account:** with
the generator frozen, agents adapt its output, and how those adaptations are judged is a matter of its own; validation
and self-improvement loops could still do something there, but first what is good and what is bad has to be defined;
the rules already do a little of that, more work is needed, and he thinks it may yet come (account §38). **Record:** an
evaluator that derives a board's structure and judges it by property was specified on 6 July; a plan store of 22 July
"persist[s] the generator's feedback loop"; fifteen boards he judged against a 600-board sweep settled five rules;
the plan editor's `evaluate` route went with the plan tool on 18 October; no automatic loop judges an adaptation
(research/23 §5).

**The open problem is the one he named first.** Maps that look and feel empty are still made. The rules can say that
ground lies off every route, but, as the sorting of his October notes put it, they "cannot say what belongs"
(research/05). In his words to Ruediger the material is enough (research/15); what the tool has not taken over is the
judgement of what a place is for, and that is also the line the community drew when it asked who made a map.
