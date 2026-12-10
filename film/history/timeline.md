# Timeline, August 2024 to November 2026

One table, in date order. **Kind** says what a row is: **record** (a commit, file, published map, server record,
recording, message or transcript holds it), **account** (the author recalls it, `author-account-2026-11-27.md`,
instalment given as §N), **inference** (a reading made for this history; its basis is the source named). Where a date
is the author's and the record differs, both rows are given. Times are UTC; German summer time is UTC+2 to 25 October.
`r/NN` is `research/NN`, `s/NN` is `research/sessions/NN`; **API** is
`sources/match-status/api-matches-not-in-match-status.csv` (read in r/16), **log** the `#match-status` CSV (r/13);
**pictures** are `sources/early-experiments/`. Match times are starts. Commit times of the early repositories are given
in the committer's zone where marked (+01:00, +02:00). The thread of 20–24 September and the direct messages with four
people carry role labels instead of names, by the author's decision of 28 November (README).

| Date (UTC) | Event | Source | Kind |
|---|---|---|---|
| 2021-01 to 2023-02 | Annealing, II, III, IV and II Short, rockymine with Ruediger_LP and DerStiv | r/08 | record |
| 2022 | The Annealing maps came from his master's thesis on the travelling salesman problem | account §3 | account |
| 2023-01-22 | ChatGPT asked for a map name ("Elysian Fields Map Name") | r/20 §13; ChatGPT index | record |
| 2023-07-24 21:22–22:08 | ChatGPT (GPT-4 code interpreter), "Minecraft PvP Map Visualization": a CTW `map.xml`'s regions plotted from x and z; the earliest model chat about a map's layout in either account | r/20 §13 | record |
| 2024-07 | Chats about the travelling salesman problem, for his master's thesis, not for maps | account §28 | account |
| 2015-04-26 | Agrostid created (rockymine, Matci0B; XML Ruediger_LP), built away from 0,0 in one region file at x −1024 to −513 | r/19 | record |
| 2024-08-30 17:34–18:32 | Claude chat "Designing Minecraft Levels for Overcast Community Server", 30 messages: a description of capture the wool ("Overcast offers a variety of Gamemodes for which Builders like myself create maps."); Claude's concept "Floating Archipelago" | account §26; r/20 §2, §13; `sources/early-experiments/claude-links-2026-11-28/artifact_8ac3d732.md` | record (the chat's timestamps confirm his date) |
| 2024-08-30 17:58 | "Islands are not that good for gameplay."; then two pictures of his maps, Townside Mini and Outback Mini (two wools a side, spawn in the middle), described and drawn as ASCII | r/20 §13; `sources/early-experiments/claude-links-2026-11-28/2024-08-30-chat-image-*.png`, `artifact_8344cf7b.txt`; account §28 | record; account (the map names) |
| 2024-08-30 18:13–18:32 | "Are you able to create me a web program where I can create layouts with?": the "CTW Layout Designer", a 20×20 canvas with Woolroom, Spawn, Buildable Void, Lane, then drag-to-paint and selection; "Ein Klickbarer prototyp. Sicher einer der ersten!" | r/20 §2, §13; `sources/early-experiments/claude-links-2026-11-28/artifact_cf9533ef.jsx`; `sources/early-experiments/claude-artifacts-rendered/`; account §26 | record (code, built again 28 Nov 2026); account (his note) |
| 2024-10-14 19:07 | Agrostid 2.0.0 (RuedigerLP): the map moved to 0,0, the old region file kept, the later "stowaway" | r/19 | record |
| 2025-02-07 13:57–14:41 | ChatGPT (GPT-4o), "Minecraft PvP Island Layout", 31 messages: "Help me create an algorithm…floating cubic islands"; ChatGPT's Python draws random points joined in a minimum spanning tree (networkx, matplotlib); his steps add void lines and gaps, "Fix Point" and "Lane", distances from the tree's ends, and several non-intersecting trees; "Do not judge your own output." | account §26; r/20 §3, §13 | record (dated in his ChatGPT account; earlier undated) |
| 2025-02-07 14:45 | Claude chat "Generating Non-Intersecting Minimum Spanning Trees" opens with the conversation's last function: "Unfortunately the code is not working" | r/20 §13 | record |
| 2025-02-08 | ChatGPT, "Graph Construction Algorithms": connecting a picture's nodes into a graph | r/20 §13 | record |
| 2025-02-11 | To samschaap: "Potential Algorithm steps" (grid nodes, spanning tree favouring straight edges, extra edges for cycles, dissecting for islands, a grid for wave function collapse) and a "Data survey" of his and Ruediger's CTW maps as 1×1 cells | sources/early-experiments/2025-02-11-message-to-samschaap.md; account §20 | record |
| 2025-02-11 | The first v0 prototype, `v0-occ-mapmaking-tools-b63noa.vercel.app`: grid size and node count, spanning trees, shaded cells; "So the earliest v0 prototype made rsts" | the same; account §20; sources/early-experiments/v0-prototype-2025-02 | record (his description; the page, "Random Spanning Tree Visualization", seen as it runs on 28 Nov 2026) |
| 2025-02-11 | samschaap: "so it will be 'trained'"; he: "an educated, rule-based approach is more likely for me to achieve than actual training"; Townside as grid and as a torch graph with a green-carpet cycle edge | the same | record |
| 2025-02-14 23:09 | Claude chat "Generating Grid Node Coordinates" with `randomspanningtrees3ge872.png`, one spanning tree in blue on a grid, from the v0 page | r/20 §13; `sources/early-experiments/claude-links-2026-11-28/2025-02-14-randomspanningtrees3ge872.png`; account §28 | record (picture); account (the page) |
| 2025-02-17 21:09–23:15 | Claude chat "Custom Graph Drawing in a 10x10 Grid", artifact "Custom Grid Graph Visualization": five black cells, paths with one 90° turn, a minimum spanning tree with its cells in blue | account §26; r/20 §4, §13; `sources/early-experiments/claude-artifacts-rendered/2025-02-17-custom-grid-graph.png` | record (dated chat; code built again 28 Nov 2026) |
| 2025-02-18 | Claude chat "Visualize Regions from XML File": three `map.xml` files' regions drawn | r/20 §13 | record |
| 2025-04-05 | matplotlib figure "Multiple 1-Team PvP Layouts (Improved Graph Connections)": four node-and-edge layouts of one team's half | pictures; account §18 | record (picture); no repository holds it (r/18); drawn by ChatGPT's code (`gpt-4o`) in the conversation of 4 April, 21:22–23:04 UTC, written at 00:53 German time on 5 April (r/20 §14) |
| 2025-05-23 22:28 → 05-24 00:34 | Claude chat "Python Script for Generating Mirrored Game Level Layouts": "a python script with visualization capabilities for level design", whose code (spawn, objective, intersection and void-access nodes; lanes and void connections; 24×12) he kept, "das claude artifact was bislang noch keinen link hatte" | account §26; r/20 §6, §13 | record |
| 2025-05-24 05:43–09:26 | Claude chat "Procedural Level Generator for Team-Based Game": requirements R1–R11 for "an application to randomly generate level designs for a game with two teams"; at 21:49 a capture-the-flag version | r/20 §6, §13; `sources/early-experiments/claude-links-2026-11-28/share_50b3543f.txt` | record |
| 2025-05-24 01:39 (local) | Claude chat artifact "Interactive Level Design Visualizer", v6 of 6 (the script chat's artifact): a "Level Design Generator" with lanes, a void strip, void connections | pictures; account §18; `sources/early-experiments/claude-links-2026-11-28/artifact_45ccee94.txt` | record (picture) |
| 2025-05-24 | "da gab es noch kein Claude Code, soweit ich mich entsinne" | account §18 | account |
| 2025-05-28 20:31 → 05-29 18:50 | Claude chat "3D Coordinate Points" for Pillars' XML: `<point>` tags, team colours, regions, spawns, a random item kit, cylinders | r/20 §13; `sources/early-experiments/claude-links-2026-11-28/share_194f088a.txt` | record |
| 2025-05-29 21:24–22:51 (+02:00) | Pillars (blitz, rockymine; `<created>` 28 May) committed by Ruediger as 1.0.0 to 1.0.2; at 20:40 UTC Ruediger writes a contributor line "chatgpt"; from 22:48 its credits name "Claude Sonnet 4" for "intelligence" | r/20 §10; r/15 §6; account §26 | record |
| 2025-05-29 | Ruediger put in the credits; "chatgpt" a first wrong entry; he commits for the author, a builder who reaches only the builders' Dropbox | account §29 | account |
| 2025 | Tools in turn, by the author: ChatGPT and other models in a single chat; v0, the first to make several files and host a prototype; Gemini as an alternative; then Claude, kept | account §21 | account |
| 2025-08-15 20:26–20:48 | Short chats with ChatGPT and Claude asking for an SVG of one team's half of a CTF map | r/20 §13 | record |
| 2025-08-15 21:02 / 21:03 | The ChatGPT conversation of 7 Feb pasted into a Claude chat ("Capture the Wool Map Algorithm") and a ChatGPT chat ("Rendered CTW layout", GPT-5) | account §26; r/20 §13 | record |
| 2025-08-15 22:11–22:30 | His own 3×3 specification, written to both: wools top- and bottom-left, spawn middle-left, frontlines right, connectors in the middle cells, rectilinear paths, the flip | r/20 §13 | record |
| 2025-08-16 to 11:31 | The ChatGPT version gains frontline gaps (`max_gap_len=2`, `max_total_gaps=3`), mirrored top to bottom; Claude's has none | r/20 §13 | record |
| 2025-08-16 21:31–23:11 | v0 chat, 17 messages: "implement this layout generation…" (one attachment); renamed "Capture the Wool Layout Generator" at 21:54; mirror against rotate, random 3×3 grids, row-independent columns | sources/early-experiments/v0-chat-2025-08-16.md | record |
| 2025-08-16 22:58 | Claude chat debugging the v0 code: "TypeScript port of the Python tactical layout generator", with `maxTotalGaps` | r/20 §13 | record |
| 2025-08-16 | The v0 attachment was the ChatGPT 3×3 script | r/20 §13 | inference (the gaps) |
| 2025-09-24 22:10–22:15 | The v0 chat used again; what was asked is not in the page | sources/early-experiments/v0-chat-2025-08-16.md | record |
| 2025-09-24 22:16 / 23:16 | Claude ("Minecraft tactical grid generation algorithm") and ChatGPT ("CTW map layout generator"): the 3×3 steps as requirements, lanes "between 8 and 16 blocks wide" | r/20 §13 | record |
| 2025-09-25 | AI Studio app "Minecraft CTW Map Generator" first opened: a mirrored 3×3 layout of wools, spawn, frontline entries | `sources/early-experiments/aistudio-apps-2026-11-28/` | record |
| 2025-09-26 | Ruediger, to a screenshot of the Gemini tool (the app of 25 Sep): "ich frag mich ja wann der erste alle maps eincannt und ne ki anhand der daten eine eigene map erstellen lässt" | r/15; account §18 | record |
| 2025-09-28 00:42 | `CTW-Layout-Generator` opens as an AI Studio app; its link (`1hrvcpx…`) shown to the map developer: "it was made using gemini" | r/01, r/17, r/18; `sources/early-experiments/aistudio-apps-2026-11-28/README.md` | record |
| 2025-09-28 → 10-03 | Its generator: 3×3 grid per team, "Standard"/"Row-Independent", "Mirror"/"Rotation"; JSON export; step-wise manual editor; last commit 3 Oct | r/01; the clone's `Documentation.tsx` | record |
| 2025-09-28 | It continues the v0 generator in specification and name; no shared code shown | HISTORY ch. 1 | inference |
| 2025-09-29 | To Ruediger: "vielleicht kommt man damit in richtig ki generierung" | r/15 | record |
| 2025-10-05 → 10-07 | AI Studio: "CTW Map Editor" and "CTW Smart Map Editor" (5 Oct), "Smart Map Editor for Game Designers" (6 Oct), "React Flow Grid Editor" (7 Oct); Claude chat "Graph node and edge manipulation" (6–7 Oct) | `sources/early-experiments/aistudio-apps-2026-11-28/`; r/20 §13 | record |
| 2025-10-06 / 07 | Link `1IAQbOR…` to the map developer (6 Oct) and to Ruediger (7 Oct), "nur manueller editor. klappt auch ganz gut am telefon": the "CTW Smart Map Editor", a graph editor with mirrored nodes, automatic node classes (hub, frontline, scaffold) and an unconnected Gemini analysis he did not know of; migrated with a new id on 28 Nov 2026 | account §18, §24; `sources/early-experiments/aistudio-ctw-smart-map-editor-2025/`; `sources/early-experiments/aistudio-apps-2026-11-28/README.md` | record |
| 2025-10-07 | To the map developer: tool moved to his own repository `ctw-layout-editor`, mostly written with Claude's VS Code extension | r/17 | record (no such repository found, r/18; the author thinks it differs from the next row, account §18) |
| 2025-10-10 14:29 (+02:00) | `MinecraftLayoutEditor` (C#): a `Graph` of typed nodes; "with a friend", no WorldEdit (his message) | r/01, r/17 | record |
| 2025-10-08 20:08 | Claude chat "Hex file schema details": "Can you tell me what this hex file says?" with the NBT specification; a parser (20:15); "a c# class library that can write schematic files" (20:18), the artifact "C# Schematic Writer Library"; the chat runs to 14 Oct (edges to blocks, layers, thick lines, pruning) | r/20 §9, §13; `sources/early-experiments/claude-links-2026-11-28/share_013e84a5.txt` | record (earlier dated 10–12 Oct by inference) |
| 2025-10-08 | Read with a school and university friend, a game developer (not named), after opening the file in HxD | account §26 | account |
| 2025-10-09 15:55 | Claude chat: "Heute möchte ich mit einem Kumpel der super programmieren kann anfangen"; that night a chat already holds `Graph.cs`, `Node.cs`, `Edge.cs` | r/20 §13; Claude index | record |
| 2025-10 | The friend wrote none of the commits; he helped and looked after the author, who later stopped developing and looked after Claude instead | account §28 | account |
| 2025-10-11 | Symmetry, mirror, rotate (`4d132b2`); first screenshots to Ruediger | r/18; account §18 | record; account |
| 2025-10-12 | `.schematic` download (00:13; `d961f6a`, a `SchematicWriter` with the Claude artifact's write methods almost line for line), edges as Bresenham lines of blocks (20:05); Ruediger fascinated that blocks need no hands | r/18; r/20 §13; account §18 | record; account |
| 2025-10-12 | AI Studio: "Schematic Designer" and "Thick Line Grid Preview" (one line with square, diamond and disc brushes on a 20×20 grid) | `sources/early-experiments/aistudio-apps-2026-11-28/` | record |
| 2025-11-04 | First okay layout, drawn in the browser, imported on the mapmaker server | pictures; account §18 | account (no commit names it, r/18) |
| 2025-11-05 | A model fixes the editor's rendering (84,000 blocks in 64 ms instead of 960): "ki hat gerade alle meine probleme gefixt und jetzt muss ich das irgendwie alles nachvollziehen" | r/15 §6; account §30 | record |
| 2025-11-06 03:20 | World import "(claude & grok)": the first models named in a commit; no file names the world imported | r/01, r/18, r/19 | record |
| 2025-11-06 | The first world imported was Agrostid, not Annealing | account §25 (corrects §18) | account (the picture's 184 × 267 fits Agrostid's extent, r/19, inference) |
| 2025-11-06 | World import "showing a few XML regions" | account §18 | account (XML regions arrive 10 Nov, r/18) |
| 2025-11-10 00:17–00:40 | XML import and region rendering in the editor | r/18 | record |
| 2025-12-09 | Claude named to Ruediger for the match-logging plugin, "claude hat gut gearbeitet" | r/15 | record |
| 2025-12-09 | `pgmlogger` first commit, "set up pgmlogger plugin": Parquet output; a listed player's name, else a number; a killer's real name | r/25 §3 | record |
| 2025-12-10 | `pgmlogger`: player and killer written as UUID strings, then the same day the permitted name or an anonymous number | r/25 §3, §5 | record |
| 2025-12-12 | `pgmlogger`: every player id an integer; the permitted list a list of UUIDs | r/25 §3 | record |
| 2025-12-13 | `pgmlogger`: no position samples for dead players; next commit 1 January | r/25 §3 | record |
| 2025-12-20 | Last human commit in `MinecraftLayoutEditor`, "ui improvements (claude)" | r/18 | record |
| 2025-12 → 2026-02 | A small pause, "bis Februar auf jeden Fall" | account §18 | account (no commit in the four repositories of r/18 21 Dec – 30 Jan; chats continue; `pgmlogger` commits 1–25 Jan, r/25 §3) |
| 2025-12-07 → 2026-01-25 | Claude chat on the logging plugin, 185 messages | r/20 §13 | record |
| 2025-12-21 → 12-31 | Four Claude chats read regions, block positions and region files and identify a map's islands | r/20 §13; Claude index | record |
| 2026-01-02 | ChatGPT "Polygon Hull Simplification"; AI Studio "Minecraft Island Hull Visualizer": one island's outline four ways, an internal void detected | r/20 §13; `sources/early-experiments/aistudio-apps-2026-11-28/` | record |
| 2026-01-01 → 01-02 | `pgmlogger`: Applenick's first commits (config, asynchronous writer, `MatchLoggingService`) | r/25 §3 | record |
| 2026-01-18 | `pgmlogger`: thread-safe tracker, configurable output path, optional Discord webhook (Applenick) | r/25 §3 | record |
| 2026-01-18 | First day with a logged match in the author's chart (6 matches, a Sunday) | sources/early-experiments/2026-ctw-match-activity.md; account §21 | record (read off a picture) |
| 2026-01-24 | Match logs exist (file names, a Tumbleweed match) | r/18 | record |
| 2026-01-25 00:43 (+01:00) | `pgmlogger` version 1.1.0, its last commit (`victim_id`, killer's held item) | r/25 §3 | record |
| 2026-01-26 (about) | Islands found and cut into polygons by Claude's scripts | account §18 | account (not shown or contradicted, r/18) |
| 2026-01-26 | To Ruediger: "die idee hatte ich, nicht die dumme ai xd": the bounding box with the void filtered out, for islands with a hole; ChatGPT "Island Polygon Generation" to 4 Feb | r/15 §6; account §30; ChatGPT index | record; account (the context) |
| 2026-01-26 → 02-01 | Mame, I Shrunk the PvPers among the week's longest matches, 1 h 58 min | sources/early-experiments/2026-ctw-match-activity.md | record (read off a picture) |
| 2026-01-31 23:55 (+01:00) | `CTWAnalysis` opens with 67 files: islands, triangulation, skeleton, XML parser, match analysis, "Built with Claude Code" | r/18 | record |
| 2026-02-02 | Inter-island connectivity: the graph returns as a skeleton graph | r/18; account §18 | record |
| 2026-02-02 / 03-08, 03-14 | 689, then 3,000 logged matches; 177 maps "dokumentiert für die ki" | r/15 | record |
| 2026-02-13 | Triangle meshing removed | r/18 | record |
| 2026-03-09 | "Total matches processed 2,452", 177 unique maps | r/18 | record (the author: about 4,000, account §18; the chart's table 2,450, account §21) |
| 2026-03-06 | To Ruediger: "Map layout in meinem Dorf gefunden", a chalk game children drew on a village street | r/15 §6; account §29 | record; account (the context) |
| 2026-03-08 | Last day with a logged match in the chart; the table sums to 2,450 matches on 46 days | sources/early-experiments/2026-ctw-match-activity.md; account §21 | record (read off a picture) |
| 2026-03 | Logging ends | r/17 | record |
| 2026-03-14 04:04 (+01:00) | CTWAnalysis renders every map's layout block by block (`007c157`), after `ctw layout --all` the evening before | r/19 | record |
| 2026-03-14 15:46 / 20:17 | Sam: "Agrostid: remove stowaway", "MIStP: remove stowaway" (Mame, I Shrunk the PvPers) | r/19; #maps-changelog | record |
| 2026-03-14 22:46 (+01:00) | CTWAnalysis: per-map island exclusions, `agrostid` and `mame_i_shrunk_the_pvpers` listed; `exclude_islands`, `playable_bbox` the next day | r/19 | record |
| 2026-03-16 18:26 | Sam: "Wintertime: 1.0.4", "Remove stowaway"; the last of three commits using the word | r/19 | record |
| 2026 (spring) | Sam names the leftover islands "stowaway"; found on very many maps; Mame "practically a complete second copy"; "good opportunity to dev phase that map and forget about it" | account §25 | account (three maps in the record) |
| 2026-03-19 | To Ruediger: "ai maps soon tm" | r/15 | record |
| 2026-03-19 22:05 | CTWAnalysis `a624eb5`: decoration above the build ceiling corrupted terrain heights "for 143 of 177 maps (81%)", the 143 of the next reply | r/19 | record |
| 2026-03-19/20 | Claude Code: "if we simply reverted the pipeline"; Ruediger "just begs for the first ai generated map"; Annealing IV's island a TSP tour; "the 143 contaminated maps" | pictures; r/18 | record (dated by `6cbc9dd`, 20 Mar 00:19 +01:00; "143" in no file) |
| 2026-03-22 | To Ruediger: "Plugin aktuell nicht mehr auf dem Server"; `pgmlogger` off the server; who removed it, and who approved it, not on record | r/15; r/25 §6, §7; account §40 | record; account (approval) |
| 2026-04-26 | The map developer on another person's AI DTM map: "I don't think any version of that ai map would play well" | r/17 | record |
| 2026-05-13 | He asks whether AI maps are accepted in a contest; the award show's organiser: "no AI for creative stuff" | r/17 | record |
| 2026-05-14 → 24 | CTWAnalysis's browser viewer with XML region overlays (14 May), region drawing (15, 22–24 May) | r/18 | record |
| 2026-05 | PGM Studio began as a view of XML files; regions, then polygons | account §18 | account (the steps are CTWAnalysis's, r/18) |
| 2026-05 | The motive for XML in the browser: XML a hurdle many map makers shy away from, Ruediger wrote many of his; draw regions, answer simple questions, defaults for the standard case | account §25 | account |
| 2026-05-29 | `/concept`: island polygons drawn on a blank canvas; to Ruediger: his polygon drawing is being built; to an administrator: the project is "an offspring from the logging experiment" | r/18, r/15, r/17 | record |
| 2026-05-31 18:41–20:53 | CTWAnalysis's old commands removed, "superseded by map viewer" | r/18 | record |
| 2026-05-31 22:01 | `pgm-map-studio` (Python, Sonnet 4.6 and Opus 4.8) opens, reading worlds for islands | r/01, r/18 | record |
| 2026-06-03 | Seven port documents in CTWAnalysis | r/18 | record |
| 2026-06-10 | To the award show's organiser: "opus is scary good"; the same of Fable 5 | r/17 | record |
| 2026-06-12 03:24 | Last Python commit; `pgm-studio` first commit 17:21 | r/01 | record |
| 2026-06-13 | Port to ASP.NET Core + Blazor, 145 files, Opus 4.8; "zum dritten Mal neu geschrieben" | r/01, r/15 | record |
| 2026-06-13 | Pillars 1.2.0: the "Claude Sonnet 4" credit removed | r/20 §10 | record |
| 2026-06-17 → 21 | Claude names "Cobalt Crossing" and writes its XML; it becomes Drastic Change II | r/15 | record |
| 2026-06-19/20 | Ruediger proposes the evenings' method: generate many, test the best ten in one evening | r/15 | record |
| 2026-06-20 | Corpus: "88% of real maps carry a contested middle"; organic spline generator starts | r/01, r/08 | record |
| 2026-06-23 | "habe die erste xml geladen und pgm hat sie angenommen" | r/15 | record |
| 2026-06-24 21:47 | Vauxite, Drastic Change II, Capture the Wool CTW to CommunityMaps, with the studio export's traces | r/11 | record |
| 2026-06-24 21:51–22:15 | The three played on server-2 (36, 32, 33 players); not in the log | API, r/16 | record |
| 2026-06-24 | The first maps whose XML he made in the browser; concepts, terrain, colours human | account §5, §8 | account |
| 2026-06-26 17:11 | Sketch tool shape library planned: "Polyomino primitives ("tetris +")", L/U/T/I/scythe, written as o/x cell grids ("`o` = block, `x` = air"); the word "tetris" first in the studio | r/19, r/22 §1 | record |
| 2026-07-01 20:53 | Vauxite 1.0.1 adds a build ceiling | r/11 | record |
| 2026-07-01 23:21 | The author specifies the 8×8×8 bedrock shell for spawn and wool | r/09 | record |
| 2026-07-02 07:37 | The squared-paper photo, "as a general seed for testing"; misread as a staircase | r/09 | record |
| 2026-07-02 09:09 → 12:08 | Corner coordinates; Base 2-Island right; Base 4-Team 11:13; Base 2-Wool 11:21 | r/09 | record |
| 2026-07-02 | The drawing is the two-team map | account, squared-paper correction | account |
| 2026-07-02 | He had already traced maps into seed files | account, squared-paper correction | account (contradicted, r/09) |
| 2026-07-02 14:31 / 14:54 | Plan-graph design document replaced by areal pieces and interfaces | r/08 | record |
| 2026-07-02 17:10 / 19:26 | To TTtie: "We have a system to auto-generate maps now", "i will not look at them before"; three Base zips sent | r/17 | record |
| 2026-07-02 19:40 | Screen recording begins; the Base maps walked on mapdev by rockymine, Ruediger, TTtie, samschaap | r/16 | record (voices named by the author) |
| 2026-07-02 20:21 | PrivateMaps `711e539` "Irongate Harbor remove dev phase" | r/15, r/16 | record |
| 2026-07-02 20:21 | That commit carried the Base maps; its message is Ruediger's joke about a stalemating map put into the dev phase | account §18 | account (file list unread) |
| 2026-07-02 20:23–20:38 | Base 2-Wool (26), Base 2-Island (28), Base 4-Team (33) on server-2; polls 3 of 4 | API, r/16 | record |
| 2026-07-02 20:34 | Recording minute 54:14, between Base 2-Island and Base 4-Team: Ruediger, "We are witnessing history and it's really boring." | r/16; account §30 | record |
| 2026-07-02 | "Better than Vauxite, because Vauxite had no build height in the first test": the author | r/16; account §30 | record (the speaker by the author) |
| 2026-07-02 21:21 | Fix `7576a6c4`: exported worlds crashed the 1.8 loader ("Claude had to fix it", in the call) | r/09, r/16 | record |
| 2026-07-02 22:47 | Plan model; `FannedGraph` enters, still in the studio | r/09, r/08 | record |
| 2026-07-04 | Composer starts; first real map traced into a seed; "that's the road to ai maps" to TTtie | r/01, r/09, r/17 | record |
| 2026-07-05 12:34 / 18:12 | `tools/seeds/teaching/` opens (build interface, "only to inform `layout-rules.md`"); frontline and middle teaching sets with labelled ids, nine rule amendments | r/19 | record |
| 2026-07 (beginning) | Teaching files in the plan format, middle zones for example; "Sobald das Planformat dann da gewesen ist, hat es einfach sehr geholfen" | account §25 | account |
| 2026-07-08 06:39–17:20 | Deriver names wool lanes I/L/Z/complex; hand-labelled lane examples and five reference lanes "where the id carries the intent" | r/19 | record |
| 2026-07-08 23:43 (stamp) | Two tablet sketches of wool-lane shapes | sources/july-2026-shapes/ | record (zone of the stamp not recorded) |
| 2026-07-08 | Tetris pieces as the generator's root; unsure whether a generator existed | account §25 | account (the composer existed from 07-04, r/19) |
| 2026-07-09 18:26–18:36 | Ruediger: "was sehe ich?"; the author: shapes of wool lanes, to label and give to Claude | sources/july-2026-shapes/ | record |
| 2026-07-09 20:48 / 21:09 | Single-file offline plan editor in the studio (`tools/mobile/plan-editor.html`), made mobile-friendly | r/19 | record |
| 2026-07-09 21:31–22:45 | `pgm-studio-mobile`: three commits, rockymine with Opus 4.8, a PWA plan editor with three example plans | r/19 | record |
| 2026-07-09 22:28 | Link to Ruediger; "aber nur das planning tool oder?" | sources/july-2026-shapes/ | record |
| 2026-07-10 19:08 → 23:05 | Box partition ("typed spawn/hub/frontline/mid boxes"); wool-approach catalogue: donut, scythe, H, plug; emitted as plans | r/01, r/19 | record |
| 2026-07-10 19:08 / 19:33 / 19:54 | The `t/v/w` letter grid (terrain, void, wool) for the wool approaches, "worked out with the author"; H and plug added; a program turns the grids into 17 plans and classifies them | r/22 §1 | record |
| 2026-07-11 07:13 / 07:39 | "Ich verwirre die KI"; "er hat sich ein zu statisches system gebaut" | sources/july-2026-shapes/ | record |
| 2026-07-11 11:54 | The piece vocabulary: entry, entry-bar, leg, room-bar, room-run, room | r/19 | record |
| 2026-07-11 13:27 / 16:25 | "eine Box für Frontline, Hub, Spawn und Wool(s)"; three catalogue pictures (Plug, H, Scythe); Ruediger: "ja gute idee lass am abend reden!" | sources/july-2026-shapes/ | record |
| 2026-07-14 00:27 | Bridgid II to CommunityMaps; played 00:31 and 00:53 | r/11, API | record |
| 2026-07-14 | Bridgid II: layout in the browser in a day, skinned in game in an evening; side columns gave the wall run | account §5 (corrected) | account |
| 2026-07-14 | Ruediger: "bridgid 2 nochmal testen?" | r/15 | record |
| 2026-07-14 | The `t/v/w` grids move into a test; at head it builds 18 of them into plans on every run | r/22 §1 | record |
| 2026-07-15 | Destroy modes; organic generator retired; Bridgid II's first log match | r/01, r/08, r/13 | record |
| 2026-07-17/18 | Capture the Cake designed with Ruediger, loaded the same night | r/15 | record |
| 2026-07-21 | "the box pipeline is THE composer"; TTtie sees a spawn far from its wool | r/01, r/17 | record |
| 2026-07-27 21:33 / 23:10 | Kuusepuu CTC ("CTC conversion: Claude Opus 5"); Hello World Micro, "grey map for concept test" | r/11, r/13 | record |
| 2026-07-27 21:42 → 07-28 00:30 | Kuusepuu CTC three times, Hello World Micro twice (API); Base 4-Team 00:30 (log); "we now have AI maps on occ" | API, r/13, r/17 | record |
| 2026-07-27 | Kuusepuu is not an AI map; Hello World Micro's layout is Hello World's on the grid, drawn by him | account §6, §14 | account |
| 2026-07-28 / 29 | The model document draws its shapes as `t . w` figures; a gate parses and classifies every figure | r/22 §1, §4 | record |
| 2026-07-31 | Kuusepuu CTC 1.0.3 "Reported live"; moving-room timing by Ruediger | r/06, r/15 | record |
| 2026-07-30 | 19 commits by a Claude session on an unmerged `MinecraftLayoutEditor` branch | r/18 | record |
| 2026-08-01 | Terrain painting "walls, rims, plateaus"; wall run | r/05, r/11 | record |
| 2026-08-02 | Grown tree as Catmull-Rom limbs | r/10 | record |
| 2026-08-06 20:11 / 20:15 / 20:17 | `wandering-u.zip` sent; PrivateMaps "Wandering U: added"; played on server-1, 36 players | r/15, API | record |
| 2026-08-06 | Wandering U: layout his in text, XML Claude's; players fell from the moving room; no recording exists | account §8, §2–§3, §35 | account |
| 2026-08-07 18:58 / 19:01 | No Blocks Placed to CommunityMaps; played, 46 players, 15 min 35 s | r/05, API | record |
| 2026-08-09/10 | Three match-flow commits in CTWAnalysis, the data behind the gameplay documents | r/18 | record |
| 2026-08-10 04:00 / 04:04 | Cedar Crossing (arcadeboss, SuperGrok) uploaded and played: the first match on a map no person laid out | r/11, API | record |
| 2026-08-11 | Houses become a parametric system: six roof forms from one formula, storeys, windows, a porch | r/02 | record |
| 2026-08-11/12 | The first fifteen through `tools/mapgen`, 11 Opus 5 and 4 Haiku 4.5; MG1–MG13 | r/03 | record |
| 2026-08-12 21:13 | PrivateMaps deletes the three Base maps and Wandering U | r/15 | record |
| 2026-08-12 21:19 → 21:54 | Thornwake and Viridian on mapdev, to CommunityMaps 21:20, played on server-1 21:43 and 21:54: this project's first composed boards in play | r/15, r/11, API | record |
| 2026-08-13 | Floating-goal claim withdrawn; ask-the-author rule; mapgen repository opens | r/02, r/03 | record |
| 2026-08-13/14 | Trial runs: Haiku's 245-byte shells ("10 lines of xml, no teams" to TTtie); a 27-block obsidian cube | s/04, r/14, r/17 | record |
| 2026-08-14 | His review becomes 48 entries, `B162` obsidian at most three | r/14 | record |
| 2026-08-14 | The quartz board is Quillon Saltworks; Sable Marsh, Cairnmeadow, Cinderreach named as faulty | account §10, §12 | account |
| 2026-08-14 | Ashfall Scar (Sonnet run 2): the flat line-up map, 250 × 190 | r/03; account §12 | record; confirmed by the author |
| 2026-08-15 | One Finding, rules API; "Hab jetzt ein repo für die ganzen slop maps" | r/02, r/15 | record |
| 2026-08-16 | Sunspit by Fable to a specific brief; dead-ground measure | s/05, r/05 | record |
| 2026-08-18 21:49 | The plan printed as characters, a letter a piece, served for "an agent driving the studio"; mapgen's agents already read boards as text through a script of their own, committed at 11:40 | r/22 §3, §4 | record |
| 2026-08-19 | `DC3` enforces the obsidian cap | r/14 | record |
| 2026-08-22 | Hollow Crown (Haiku 4.5): the monument inside the core | r/05; account §12 | record; account |
| 2026-08-22 | To Ruediger: "5 Minuten vs 30 Minuten an einer Map gearbeitet. Dümmstes Modell vs schlaustes Modell": Haiku against Fable, perhaps Fable's first map | r/15 §6; account §30 | record; account (the context) |
| 2026-08-24 18:58 / 19:05 | 6 maps sent; PrivateMaps "Add a few very human maps for testing" | r/15 | record |
| 2026-08-24 19:08–19:50 | First test evening: Hollowbank, Sunspit, Siderite Bowl, Hollowmarch, Cairnmeadow, Elderwold on server-1 | API, r/16 | record |
| 2026-08-24 | To the award show's organiser: "Most of them were just 'Build a map' without any prompting whatsoever"; PrivateMaps commit "reorganize the slop" | r/17, maps-changelog | record |
| 2026-08-24 23:48 | Friend's "Liminal DTM" prompt opens the session of Interchange, Overwall and Aerie | s/06 | record |
| 2026-08-25 20:37 | Tarnfell played | API | record |
| 2026-08-25 | Aerie's XML unplayable | sessions list; account §11, §12 | account (no record; the model reported the gate open) |
| 2026-08-28/29 | Made things named; Slipway's ship and balloons | s/07 | record |
| 2026-08-30 | His basin; Millrace (Opus 5), Cutwater and Fallowmere (Sonnet 4.5) | r/03 | record |
| 2026-08-31 21:00–21:18 | Brackenfold and Millrace (API), then Hollowmarch (log) | API, r/13 | record |
| 2026-08-31 | The Millrace played was the model's, before the hand finish | HISTORY ch. 7 | inference |
| 2026-09-02 00:18 / 00:28 | Millrace 2.0.0 to CommunityMaps; played ten minutes later | r/11, r/13 | record |
| 2026-09-02 | Five hours of hand finishing with Ruediger; Fable 5.1 diffs it; tree world committed 00:53 | r/03, s/02, r/05 | record |
| 2026-09-02 | Fable's tree copying led him to add his tree world | account §1 | account (order contradicted, r/05) |
| 2026-09-02 23:01 | Alderfen Holm from a player's prompt; four cores | s/08 | record |
| 2026-09-02 | Text twins of the picture reads (`?format=text`): section, heightmap, slope grid | r/22 §4 | record |
| 2026-09-04 | "made by" sign left off where nobody is named (69 of 74) | r/07 | record |
| 2026-09-04 22:21–23:51 | Millrace (log); seven event matches 22:36–23:04, Lodestar Yard twice (API); six August boards after (log) | r/13, API | record |
| 2026-09-04 | "Entschuldigung von Claude.pdf": a four-team layout of Ruediger's blown up to 192 × 192 by Claude, the apology a joke | r/15 §6; account §29 | record; account (the context) |
| 2026-09-05 | Sunspit rebuilt, Hollowmarch flattened; slope axis | s/09, r/02 | record |
| 2026-09-09 | "A block is a texture as well as a colour"; three rules stop raising false findings | r/02 | record |
| 2026-09-09/10 | Ten agents paint his drawn layout | s/10 | record |
| 2026-09-11 23:32 | Sonnet run brief asks for underground passages; Kilnholt Cut's hollow causeway | s/11 | record |
| 2026-09-12 | "slop sunday", Ruediger's name; to TTtie "Opus is better at making maps than Fable" | r/15, r/17 | record |
| 2026-09-12 22:03 | The studio reads, stores and writes shops and shopkeepers (PG9, PG10); Mame's item shop in its documentation | r/19 | record (a feature he asked for, by account §25) |
| 2026-09-13 21:39–22:55 | Eleven matches in Ruediger's order, Kilnholt Cut first; Glassmere 15 min 47 s, the longest destroy match of the project | API, r/15 | record |
| 2026-09-13 | Kilnholt Cut's tunnel, a diagonal way between the two sides walkable underground and above ground, found by players in its one match | sessions list; account §35 | account |
| 2026-09-14 | Mirkholt corrected by two messages | s/12 | record |
| 2026-09-15 / 16 | mapgen's adaptation brief: "A composed board is a suggestion, not a plan" | r/23 §5 | record |
| 2026-09-17 / 18 | The composed middle begins to vary: a row of stones, two ranks, rows keyed to the front's legs | r/23 §4 | record |
| 2026-09-18 | TTtie: "those kinda finally start looking like real maps" | r/17 | record |
| 2026-09-19 | `WHAT-A-BOARD-IS-MADE-OF.md`: "None of it is enforced anywhere" | r/03 | record |
| 2026-09-20 21:53–22:45 | Eight matches, Peatgarth twice; Millrace after (log) | API, r/17, r/13 | record |
| 2026-09-20 | Mirkholt: the forest beside a wool room set on fire with flint and steel; the wool room itself cannot burn | sessions list; account §35 | account |
| 2026-09-20 23:48 → 09-24 | Forum thread "stop AI maps from being played at all", 247 messages kept | r/17 | record |
| 2026-09-20 → 24 | In the thread: "10 human hours" with a picture of Millrace (his and Ruediger's work on it); a staff member's "no artistic value", meant ironically | r/17; account §30 | record; account (the context) |
| 2026-09-21 | Haiku 4.5, Sonnet 5, Opus 5 on one brief | r/03 | record |
| 2026-09-22 | First Opus 5.5 commit | r/02 | record |
| 2026-09-23 18:12 | The composer places bedrock walls across each attack's route; before, the author drew them | r/23 §4 | record |
| 2026-09-24 06:44 / 09:20 | The width round ("a wider front, not a bigger hub") lands and is reverted 2 h 36 min later: "The author judged the tiered round worse … Too many things changed at once"; parked "not now" | r/23 §4 | record |
| 2026-09-24 | Scarbutte and three more, terrain only | s/13 | record |
| 2026-09-26 → 28 | Discord sign-in, tokens, queue, pgmstudio.de self-deploys on a small Hetzner machine | r/02, r/17 | record |
| 2026-09-27 20:58 | Ruediger's announcement in the event channel, "Slop Sunday … happening now! testing some ai assisted maps", a minute before the first match; a skull 13 times among the reactions (28 Nov) | sources/slop-sunday-announcement; account §19 | record |
| 2026-09-27 | The map developer: going public "concerning" | r/17 | record |
| 2026-09-27 | The board drawn from a player's eye in the game's own block textures (`render/eye`) | r/02 | record |
| 2026-09-27 20:59–22:36 | Thirteen matches: eleven from `/event add`, then Delverdale and Whitstone Weald; teams "Claude" and "Anti-Slop" win two | API, r/15, r/16 | record |
| 2026-09-27 22:36 | To an administrator: "that was the prompt for the last two" | r/17 | record |
| 2026-09-27 | The last AI-map test | account §2 | account (no later evening in the log or the API to 27 Nov) |
| 2026-09-28 | Map notes pinned to ground; a player from the event reviews the tool | r/05, r/15 | record |
| 2026-09-29 | Gypsum Reach and Sootcombe worked through notes in five rounds | s/14 | record |
| 2026-10-03 | To a developer of the website: "i wanted a layout editor and then claude was just too good at it and Ruediger wanted ai maps" | r/17 | record |
| 2026-10-05 → 08 | Countryside drawn in the studio | r/11 | record |
| 2026-10-07 22:21 / 22:26 | "what if like an agent didn't need to rely on the current way…"; ingredients and mode | s/00 | record |
| 2026-10-07 | He told a session he did not like the layer model; gave nothing to the first board | account §1, §7 | account (differs in form, s/01) |
| 2026-10-07 | The "what if" sentence was the trigger: his prompt, from which freeform arose | account §35 | account (confirms s/00) |
| 2026-10-08 05:42 | "Ok. This is a whole different class of map." | s/01 | record |
| 2026-10-08 | Some twenty freeform boards, among them Lantern Pass, Lantern Drop, Spark, Curio Square, Loomfall; `pgmvox` begins | s/01; mapgen log | record |
| 2026-10-09 | Brittlebush read; `pgmvox.grammar`; Brittlebush III built from his plan | r/05 | record |
| 2026-10-09 | To Ruediger: "4 team ctw layout stammt von mir. Einen Block platzieren musste ich nicht." (Brittlebush III) | r/15 §6; account §30 | record |
| 2026-10-09 | Alphaboy uploads Countryside | account §5 | account (repository: 15 Oct UTC) |
| 2026-10-09/10 | Notes sorted: 30 faults, 9 the studio would catch | r/05, r/06 | record |
| 2026-10-09/10 | Viewing of the new pgmvox boards on mapdev, five present (the author, Ruediger, TTtie, mitchiii, wylt): Hollowcrown, Lantern Karst, Hollow Mesa, Riftwater; not a test | account §13, §15, §18 | account |
| 2026-10-09/10 | Observer chat: "are all these ones unmodified from generated state?"; "its over for m*pdevs."; "again, layout is 100% mine" | sources/staff-chat-october | record (the date is the author's) |
| 2026-10-09/10 | They decide to pause; later: a month of weekly testing, the tool needing care. The pause is of making and playing AI maps; the generator is not named in it | account §13, §14; r/23 §6 | account |
| 2026-10-10 | Studio against pgmvox, Sonnet 5.5: comparable; Ruediger proposes finishing the three best | r/03, r/15 | record |
| 2026-10-10/11 | Contest may list the studio "As long as they can't use the opus function" | r/17 | record |
| 2026-10-11 | The award show's organiser on studio XML: "it shouldn't be 'advertised'"; model-made maps hidden in the studio; "AI maps being banned" (a player) | r/17 | record |
| 2026-10-14 | Last commit that changes what the composer makes (an unread random draw removed; 99 of 120 fingerprinted boards move; 408 of 408 composed with no findings) | r/23 §3 | record |
| 2026-10-15 | `docs/pgmvox-port.md`; fire-and-ice study forms | r/02, r/04 | record |
| 2026-10-16 | Six blind AI entries to a Fire and Ice contest, all DTC; Viridian in the log | r/04, r/13 | record |
| 2026-10-17 (about) | He begins the hand-built fire-and-ice map, in the game and mostly by hand (WorldEdit, Arceon's loft tool), not in the studio | account §14, §35 | account |
| 2026-10-18 | Last commit to the composer's code (the plan retires as a level) | r/23 §3 | record |
| 2026-10-19 | 803 2.0.1 with studio-made XML; "Genug Material haben wir ja." | r/11, r/15 | record |
| 2026-10-22 | Coldstore: "finished and the map.xml a success" | r/03 | record |
| 2026-10-24 → 25 | Modifier stack replaces relief; carves | r/02 | record |
| 2026-10-26 | Minuyo, shown the fire-and-ice map, the author's own, asks first "KI?" | r/15 §6; account §29 | record (message); account (the speaker) |
| 2026-11-02 → 07 | Agents compose his sketch world; every version rejected | r/04 | record |
| 2026-11-02 23:43 | First commit on the fire-and-ice branch: the sketch world composed in wool, with a loft engine ("the stand-in for a loft tool") and a 1.8 region writer | branch `e85cc29a`; r/21 §2 | record |
| 2026-11-05 21:27 / 21:51 | The composition closed (solid ground, entries only), then its mountains drawn as one band | `83c32ed6`, `f22023bb`; r/21 §5 | record |
| 2026-11-07 21:28 | The composition rebuilt from its structures' footprints, the structures carried as their rough form | `92ee7f55`; r/21 §1 | record |
| 2026-11-04 | Port: every phase shipped or parked; grammar has no shipped line | r/02 | record |
| 2026-11-11 | Contest without submissions: "You can't call it a contest if it's me vs you" | r/17 | record |
| 2026-11-11 | That contest is the cancelled fire-and-ice contest | account §18 | account |
| 2026-11-13 22:51 / 23:04 | Layout generator frozen inside a pause of all new capabilities: "nothing changes what the composer makes"; its 21 layout entries to the idea pool; no reason given | r/23 §2 | record |
| 2026-11-13 | Why: not "too good"; it follows the rules and stayed stable, but many of his ideas made it worse, so agents adapt its output | account §38 | account (the record agrees on the revert; "stable" holds only after 10-14, r/23 §7) |
| 2026-11-14 | Last commit on `main` | r/02 | record |
| 2026-11-23 / 26 | The award show's organiser asks him to present "best newcomer" at the Mappys; the "Prompt-a-Map Sketch" sent | r/17 | record |
| 2026-11-25 | To the map developer, of the fire-and-ice map: "Note that it still is not AI. Just having claude follow along." | r/17 | record |
| 2026-11-27 | Study of the hand-built map committed; the API read; "which important big ai fails did i miss?" | r/04, r/16, r/17 | record |
| 2026-11-27 21:46 | Lantern Pass played, 49 players, 1 min 8 s | account §15, §16 | record (match page, API) |
| 2026-11-27 23:53 → 11-28 00:13 | Loomfall, Lantern Drop, Spark, Curio Square: the first freeform boards on the public servers | account §16 | record (API, as given) |
| 2026-11-27/28 | Lantern Pass liked but short; Loomfall "a bit bugged"; Lantern Drop "just worked"; Curio Square "okay" | account §14, §16 | account |
| 2026-11-28 | The five voices of 2 July named; the fire-and-ice map is the one Minuyo took for AI | r/16; account §17 | account |
| 2026-11-28 | Early pictures, the message of 11 February 2025 and the v0 link; answers on the viewing, the contest, `711e539`; names withdrawn from the thread and four conversations | account §18–§20 | account |
| 2026-11-28 | The long message of the earliest chats: Claude in August 2024, the ChatGPT conversation, 17 February, 24 and 29 May 2025, the parser chat | account §26; r/20 | account |
| 2026-11-28 (planned) | Real gameplay to be recorded on a few maps | account §14 | account (plan) |
| 2026-11-28 | He names a comparison he would value: his map, a pgmvox rebuild with new functions, one with the current state | account §35 | account |
| 2026-11-28 (night) | He declines the rebuild and asks for the results to be written up | account §36; r/21 | account |
| 2026-12-03 | Fire and Ice's underground measured as the reference; pgmvox gains large underground spaces; a CTW board with an underground wool lane and a DTM and CTW hybrid half | mapgen `NEXT-FEATURES.md`, `7c714d22`, `bcdfe063` | record |
| 2026-12-03 | The stepwise ground written up: the path first, the places on it, the land lofted outward, each step in its own colour | mapgen `REFLECTION.md` | record |
| 2026-12-03 (15:48-16:57) | He walks seven pgmvox maps: roofs, houses eaten into, boulders; "the studio is one ecosystem" | mapgen `maps-feedback.md` | record |
| 2026-12-03 | He settles the architecture: every rule, game piece and ground step becomes C# in the studio | pgm-studio `docs/pgmvox-port.md`, `4db362d` | record |
| 2026-12-04 | The stepwise ground's frame runs in the studio, the road its first step; every build records which stage wrote which courses | pgm-studio `fafaa30`, `f133ed4` | record |
| 2026-12-05 (01:14) | A polygon stating `enclose` lays an underground section in the studio | pgm-studio `320de8d` | record |
| 2026-12-05 to 06 | The enclosure's forms: flights and cheek walls, void added and held back, openings and pillars, a wool room under a lower roof, a hole in the floor | pgm-studio `8bd1e4c`, `0e314d3`, `498fc47`, `192d319` | record |
| 2026-12-08 (23:26) to 09 (00:46) | He walks eight studio-built worlds: good base shapes, broken by small-scale artefacts | mapgen `walk-2026-12-08-feedback.md` | record |
| 2026-12-09 | The artefacts read, and the ground's fixes written from his hand edits | pgm-studio `20216e0` to `a6ba3b7` | record |
| 2026-12-10 | The ground over a bunker keeps its own paint and its snow; a boulder over it no longer breaks its bedrock | pgm-studio `ba191ff`, `12529b0` | record |
| 2026-12-10 | He says the most critical issues in the terrain are fixed, and asks for the enclosure and the stepwise ground to have their own section | account §41 | account |

## Counts behind the table

These are not events; they are the data a chart of the year would use, kept from research/02, research/03 and
research/16.

- **pgm-studio commits per month** (all commits on the newest branch): June 258, July 513, August 861, September 469,
  October 543, November 52; the busiest week is 10–16 August (377) (r/02).
- **Model trailers per month in pgm-studio**: June Opus 4.8 255; July Opus 4.8 312, Fable 5 121, Opus 5 73; August
  Opus 5 461 (+187 1M), Opus 4.8 67, Sonnet 5 30; September Opus 5 180, Opus 5.5 176; October Opus 5.5 414, Sonnet 5.5
  32; November Opus 5.5 36 (r/02).
- **pgm-studio-mapgen's busiest days**: 8 commits on 13 August, 34 on 25 August, 52 on 19 September, 86 on 8 October,
  92 on 10 October; 5 in total from 24 October to 27 November (r/03).
- **Matches**: the log holds 41,872; the API 388 more on server-1 and server-2 in the same window, and 3,628 on the
  ranked servers (r/16). Players per test evening, by the API: 26–33 (24 Aug), 21–39 (4 Sep), 37–59 (13 Sep), 34–56
  (20 Sep), 44–60 (27 Sep).
