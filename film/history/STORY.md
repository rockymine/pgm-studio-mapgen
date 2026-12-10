# Twenty-seven months of AI-made maps

August 2024 to November 2026

rockymine builds maps for the Overcast Community, a Minecraft server where teams fight on maps made by its own players. The matches are run by a plugin called PGM, and the community's public collections hold about 350 such maps. Many of them belong to capture the wool, the mode at the centre of this story: each team guards coloured wool in rooms of its own, and the other team has to steal that wool and carry it back to a monument on its own side. In the destroy modes a team breaks the enemy's monument or core instead. Many maps float in the void, the empty space beneath a Minecraft world, so that the ground is a set of islands and players build bridges of blocks across the gaps between them.

A map is two things. One is the world, the blocks a builder places. The other is the map's XML, a text file beside the world that tells PGM where the teams spawn, where the wool and the monuments are, and where players may build or break. Writing it is a chore many builders avoid. For many of rockymine's maps it was written by Ruediger_LP, a friend and one of the community's map developers, who may commit maps to its repositories where a builder may not.

This is the story of how rockymine set out to make such maps by machine. It begins on 30 August 2024 with a chat in which a model was asked to help design a capture-the-wool map, and it runs through a canvas of four colours, a run of spanning trees, a layout generator, an editor that wrote blocks, a year of play data and, from June 2026, a studio in the browser in which models laid out, built and wrote maps of their own. Over the summer those maps were played on the community's servers on evenings set aside for them, and the players said what they thought.

In October 2026 the maps had become good enough that the testing of AI maps paused. In November rockymine froze the layout generator, since changing it had begun to make it worse, and built a map largely by hand, in the game, with a model only following along. By the end of that month the question the community asked had turned around: people no longer wondered when the first AI map would come, but asked of whatever rockymine built whether it was AI.

An evidence record that names a source for every claim stands beside this text.

## 1. Tools that held an idea

Between August 2024 and September 2025 the idea of making a map by machine took shape, and it was carried by whatever tool would hold it for a while. None of these tools made a map that anyone played. What they carried from one to the next was a way of describing a map as a small set of rooms, lanes and gaps.

Algorithms had shaped rockymine's maps once already. Five Annealing maps, built with Ruediger_LP and DerStiv between January 2021 and February 2023, grew out of a master's thesis on the travelling salesman problem: the outline of Annealing IV's largest island is the best tour through a random set of cities, as the thesis's solver drew it, filled and decorated by hand. The first time a model was asked about a map's layout came in July 2023, and it was asked to read rather than to make: GPT-4 plotted the regions of a capture-the-wool map's XML from their coordinates. Reading maps with a model came a year before asking one to help make them.

The making began on 30 August 2024, in a Claude chat about designing maps for the Overcast Community. rockymine opened it with a description of capture the wool as it is played on Overcast, ending with the remark that a layout is in general symmetric. Claude's first concept was a "Floating Archipelago": sky islands at twilight, randomly spawning updrafts, craftable elytra wings, and islands that slowly moved and changed the layout over time. The answer was short. "Islands are not that good for gameplay." It was hard to make clear where players could build, and the players were spread too far from each other.

Next the model was given two of rockymine's maps to read, Townside Mini and Outback Mini. The first is a two-team map with a wool room, the room in which a team's wool is kept, at each far end; the second has two wools a side on the outer arms and the spawn in the middle. Claude drew its reading of them in text characters: two wool rooms in each team's corners, a central area, and the spawn between each team's wool rooms. The first maps a model was shown were small versions of rockymine's own.

Forty minutes into the chat came a request for something to draw on: a grid in the browser where areas could be marked and tagged, each tag with its own colour. The tags were four, wool room, spawn, buildable void and lane. What came of it was a 20 × 20 grid with a button for each tag, a button to clear the grid, and, within the same chat, a mode to paint by dragging and a tool to select. rockymine called it a clickable prototype, surely one of the first. The four tags came back five months later, in a plan to document layouts in a spreadsheet with a letter each for void, lane, wool and spawn, and the canvas is the first form of the drawing tool that the editor, the plan editor and the studio later became.

The first algorithms were written on 7 February 2025, by ChatGPT, to rockymine's steps. The request was an algorithm for the layout of a PvP map of floating cubic islands. On a 15 × 15 grid ChatGPT placed random points and joined them in a minimum spanning tree, the shortest set of connections that links every point without a loop. Each next step was rockymine's: the tree as one connected island of narrow lanes, random lines cutting it into gaps of void, the points renamed fix points and the edges lanes, and then several trees grown from separate sets of points that never cross, an edge skipped where two would meet. ChatGPT wrote every line of the code, and twice its test did less than had been asked. When it praised what it had drawn, the reply was: "Do not judge your own output." Whether a picture could serve as a layout was rockymine's to decide.

Four days later the steps were written down as a plan. Nodes were to be laid along a grid and joined in a spanning tree that heavily favoured straight edges and right angles, since every map can be reduced to a small layout made of nothing else. Extra edges would then allow some cycles, and the tree would be cut in places, because many maps have islands that force players to bridge the void and create choke points. Finally the graph would become a grid for wave function collapse, a method that fills a grid cell by cell under rules about what may stand beside what. Beside the plan stood a survey: every capture-the-wool map by rockymine or Ruediger, each drawn in single grid cells with its spanning tree, its cuts and its added cycle edges marked.

The plan went to samschaap, a friend on the server, who asked whether the system would be "trained" on existing maps. The aim, rockymine answered, was to document the maps simply and find better rules for growing spanning trees, and an educated, rule-based approach was more within reach than actual training. Townside was shown as a grid of stone lane and black void, and as a graph of redstone, where a green carpet marked an edge a plain spanning tree would not have.

The first hosted prototype was a page made with v0, a tool that builds and hosts small web applications. Titled "Random Spanning Tree Visualization", it asks for a grid's width and height, a number of nodes per tree and two to four trees, offers six ways of placing the nodes, symmetrical and radial among them, and fills the cells along each tree's edges in that tree's colour, so that the result looks blocky, like the layout of an Overcast map. On 17 February a Claude artifact followed with a rule of its own: on a 10 × 10 grid, five black cells joined by paths allowed only one right-angled turn each, the shortest of them forming a spanning tree drawn in blue.

On 4 April 2025 ChatGPT was asked to conduct an interview, one question at a time, and was told how a match runs from the frontline to the skybridge. Three wool layouts built in Minecraft went with it, Oaken Meadow, Last Overcastian and Columbia, the small layouts mapmakers plan with before scaling up, and the instruction to think of the map as a graph of nodes. The figure that came back shows four layouts of one team's ground: grey lane nodes in six to eight rows and three columns, a cyan spawn on top, two red objectives off the sides and a few lime edges that could be bridged. The rows and three columns are the grid the later generators cut.

In the night of 23 to 24 May a Claude chat wrote a Python script that placed one team's objectives, a spawn between them, lane crossings and two points of access to the void, joined them with right-angled lanes, mirrored the half and linked the two sides across a strip of void. That morning a second chat opened with eleven numbered requirements for a generator of two-team layouts, the first of them that a level is mirrored along one axis so that it is fair to both teams, and asked Claude to plan before building. There was no Claude Code yet; all of this happened in the chat.

At the end of May a model helped with a real map for the first time. Over 28 and 29 May Claude wrapped a list of coordinates in XML points and went on to team colours, regions, spawns, a random kit of items and cylinders, for Pillars, a blitz map of rockymine's. Ruediger committed Pillars 34 minutes after the chat's last message, and the same evening its credits gained a line for "Claude Sonnet 4", with the contribution "intelligence", beside Ruediger_LP's "mental help". A model stood in a map's credits from the evening the map was first committed.

On 15 August 2025 a new design went to ChatGPT and Claude the same evening. One team's side was split into a grid of three rows and three columns: the wools in the top-left and bottom-left cells, the spawn between them, two or three frontlines on the right, connectors in the middle, all paths at right angles, and then the whole flipped for the other team. Working on in ChatGPT until the next morning, rockymine allowed gaps along the frontline only in the middle and right columns, mirrored the side top to bottom so that either wool would be as hard to attack, and capped each gap at two cells and the gaps at three. Claude's version of that evening had no gaps.

The next night v0 turned ChatGPT's script into a web application with settings, a display and an export, named the Capture the Wool Layout Generator. Most of the hundred minutes went to a fight over symmetry, against a mode of independent sides that nobody had asked for, and it went on until the generator finally worked; then came a display that filled cells instead of drawing points, and a second way of cutting the grid. v0 had been chosen because the models of 2025 could not always produce whole, connected programs in a single chat, and it was the first tool rockymine knew that wrote several files that belonged together and hosted the result.

On 24 September Claude wrote the 3 × 3 steps up as a requirements document, with lanes between 8 and 16 blocks wide, and ChatGPT trimmed it for developers. The next day Gemini, in Google's AI Studio, built a "Minecraft CTW Map Generator" from it: a team area's width and height, a seed, a symmetry mode and a grid mode, drawing a mirrored layout of wools, spawn, frontline entries and dashed crossings. On 28 September it became a repository, whose documentation divides each team's territory into a 3 × 3 grid of zones and offers rotation beside the mirror. By 1 October it held a seeded generator whose nodes were spawns, wools, hubs, frontlines and a centre hub, exporting only data; on 3 October a manual editor in three steps over a background image to trace; and nothing after that day. Its code calls no model. The algorithm had gone from rockymine's design through ChatGPT's script and v0's port to a written requirement and Gemini's app in six weeks and four tools, and what travelled was the specification, not the code.

The first words about an AI making maps from data were Ruediger's. On 26 September 2025, answering a screenshot of the Gemini tool, Ruediger wrote: "ich frag mich ja wann der erste alle maps eincannt und ne ki anhand der daten eine eigene map erstellen lässt" (I do wonder when somebody will scan in all the maps and have an AI make a map of its own from the data). Three days later rockymine wrote back that the tool might lead into real AI generation. The idea of generating layouts had been there since August 2024, and the steps since February 2025; what Ruediger put into words was the direction still to come, an AI that learns from every map.

*Sources: research/01, 08, 15, 17, 18, 20; account §3, 18, 20–23, 26, 28, 29, 31.*

## 2. Blocks without hands

In October 2025 the layout left the picture and became blocks. Within a few weeks there was an editor of rockymine's own that turned a drawn graph into a piece of a Minecraft world and then read a world back in. After that the commits stopped, though the work did not.

In the first week of October Gemini wrote a run of editors in AI Studio, among them a "CTW Smart Map Editor" on 5 October. It edits a layout by hand as a graph: rockymine places the spawns, the wool rooms and the crossings, and every node and edge placed is mirrored for the other team. A button then names the rest from the shape of the graph: a hub where three or more edges meet, a frontline where exactly one ends, an entry beside a wool room or a spawn, and scaffold everywhere else. Sent to Ruediger on 7 October, it came with the note that it was only a manual editor and worked quite well on a phone. A part that would have sent the layout to a Gemini model for a designer's critique was written but connected to nothing; rockymine learned of it only in November 2026, never ran it, and doubts that a model of that time, knowing nothing of the game, would have said much.

The step to blocks began on 8 October with a hex dump. A schematic is the file in which Minecraft tools such as WorldEdit keep a piece of a world block by block. The work was done in a call with a friend from school and university, a game developer and something of a coding guru, who had been rockymine's tutor through the master's thesis. Together they opened a schematic file in a hex editor and found the format's specification through the Wayback Machine, and both went to Claude. The bytes turned out to describe three by three blocks of bedrock, one block high. A parser came first, only to see whether Claude understood the format at all; it never ran. Ten minutes later came a request for a C# library that writes schematic files, because the aim was to write the map, and the writer is what reached the editor. A Claude chat begun the next day opened with the words that today work would start with a friend who could really program; the two sat together on several days of that week, and the 9th was one of them.

The editor itself opened on 10 October as a C# application around a graph of typed nodes. The next night it gained symmetry, mirroring, rotation and snapping to the canvas, and on 12 October a schematic download, built on Claude's writer almost line for line. The same day two small Gemini apps put the question of how thick a line of blocks should be, drawing one line with a square, a diamond and a round brush. That evening every edge of the graph was drawn as a line of blocks. Within two days a drawn graph had become a piece of a world, and Ruediger, told of it, was fascinated that blocks no longer had to be placed by hand.

The friend wrote no commits. What the friend gave was help with the development, and support at a time when rockymine could not yet see a way through it; at some point Claude was simply better, and the developing gave way to looking after Claude instead. The commits are rockymine's, in small steps such as zoom and panning, and none names a model until November, but behind them stand thirty Claude chats of those weeks, many with the editor's files attached. The editor is rockymine's own in its design and its commits, less so in its lines.

Its idea came from a joke about sameness: nearly every map reduces to a frontline and an H, as Race for Victory 2, Two Tier and rockymine's Outback do. So the editor worked with a graph: it drew edges with a width and a height, rotatable, and maps were sketched on paper as nodes and edges; a mathematician friend remarked that this was topology. Capture the wool came first for a related reason: its layout is the most structured of all the modes, and the void between its islands steers where the players go.

On 4 November the first layout rockymine thought good enough stood in a world: two grey stone landmasses with arms and stepped edges, facing each other across a gap, drawn in the browser and imported on the mapmakers' server. The next day a model fixed the editor's rendering, drawing 84,000 blocks in 64 milliseconds instead of 960, and rockymine wrote to Ruediger that AI had just fixed every problem and that now all of it somehow had to be followed.

On 6 November the editor read a real world. The world importer, the first large piece of the code with a named origin, came in a commit that credited Claude and Grok, the first models any commit named. The first world it opened was Agrostid, an old map of rockymine's, and the width and height the editor showed that day fit Agrostid and none of the Annealing maps. The map's XML regions, which rockymine remembers seeing that day, arrived on 10 November, and editing them followed later in the month. The last commit came on 20 December.

From 21 December to 30 January no commit fell in the editor or the layout generator, and the pause, as remembered, lasted until February at least. The work was not paused. In December Claude wrote pgmlogger, rockymine's own plugin for logging matches, and its code went on changing until 25 January. In the last ten days of December four Claude chats read a map's region files and picked out its islands, and on 2 January a Gemini app drew one island's outline four ways, from a voxel outline to a convex hull, and reported a void inside it. The weeks without commits were the start of island detection.

*Sources: research/01, 08, 15, 17, 18, 19, 20, 25; account §3, 18, 21–26, 28, 30, 32–34.*

## 3. Reading every map

In the first half of 2026 the work stopped drawing layouts and started measuring the ones that already existed. A logging plugin recorded the community's matches, a pile of Python cut every map into islands, and out of the islands came the graph again, the shape that had been there since the first spanning trees. By the end of May a viewer for all this had grown drawing tools, and the drawing tools had become the beginning of a studio.

The logging began in the weeks without commits. From 18 January to 8 March 2026 the plugin recorded about 2,450 capture-the-wool matches on 46 days: who captured which wool and when, and where every player stood. Each match became one file of events: spawns, kills and deaths, wool touches and captures, and every five seconds each living player's position and what that player held. Players appear in the files only as numbers, never by name. The positions alone were enough to read a map's layout, and a trace of them came out as a cloud of blue points in the shape of the map. rockymine later admitted the plugin had been a little controversial, and called the whole project an offspring of that experiment. The data held surprises of its own: in some weeks the longest matches on ordinary maps ran past three hours, Sanctum Wasser for 3 hours 41 minutes, Outback for 3 hours 32.

To say on which island a player had died, the maps themselves had to be read. Claude wrote scripts that found the islands in the block data and turned each into a polygon, the foundation stone of everything after, and then into triangles and a thinned skeleton. When the repository for this analysis opened on 31 January, it already held almost 14,000 lines of Python written with Claude Code, and by 2 February the islands, skeleton nodes and void links formed a graph. Ruediger, watching the triangles, asked whether it was a 3D model. Most of the analysis's 773 commits carry a Claude mark; on a weak subscription, the work moved from model to model whenever a usage limit ran out.

One problem the models could not solve. Islands with a hole in the middle, as in Annealing IV, defeated every algorithm they proposed, and the answer, to take an island's bounding box and filter the void out of it, was rockymine's. The message to Ruediger that day was plain about it: "die idee hatte ich, nicht die dumme ai xd" (I had the idea, not the stupid AI). In the end Claude used the islands' outlines block by block, and the polygons and skeletons were dropped; rockymine counts the whole episode as experimenting with geometry, to learn how the algorithms work. Layouts turned up elsewhere too: in March children had drawn a game in chalk on a street in rockymine's village, and its boxes looked like an island.

Drawing every map block by block, which began on 14 March, turned up islands that had no business being there. Years earlier rockymine had built every world inside one single map, so Agrostid still carried a copy of its old ground far from where it now stood. samschaap gave such leftovers a name, "stowaway", and the same afternoon removed Agrostid's. A second one followed that evening on "Mame, I Shrunk the PvPers", a community map that turned out to hold practically a complete second copy of itself, and a third on Wintertime two days later. rockymine recalls samschaap joking about Mame, "good opportunity to dev phase that map and forget about it", a line no record keeps.

Around 20 March the direction turned. Looking at what the analysis now knew, rockymine told Claude Code it was great and scary: with this data one might learn to make a map that felt like one's own by running the pipeline backwards, a far horizon, though Ruediger begged for the first AI-generated map every time the project came up. Claude answered in a line: "Right now the flow is map → features → statistics. Flip it: desired statistics → generate features → synthesize map geometry". The same night Ruediger was promised AI maps soon. It was, rockymine supposes, a fairly big turning point, though the first line of code that drew a layout came ten weeks later.

The community had drawn its line before there was anything to judge. In April one of its map developers, called here simply the map developer, said of somebody else's AI-made destroy map, "I don't think any version of that ai map would play well even with edits". In May, asked whether AI-generated maps would be accepted in a contest, the award show's organiser, a map developer too, agreed to build a map together on "just one condition. no AI for creative stuff", and rockymine said it had been a joke.

That May the studio began, though not under its name. A browser viewer for maps and their XML regions came on 14 May, a tool to draw rectangular regions the next day, and on 29 May a page to sketch island shapes on a blank canvas and compute the polygon they made. Ruediger heard that an old wish, drawing a map as polygons, was being built. Part of the motive was the XML: writing it is a hurdle many map makers shy away from, and a tool where one only draws regions and answers simple questions, such as whether players may build here, would produce first files with fewer errors.

The same evening, 31 May, a Python studio opened. Within three days it read worlds for their islands and wrote a `map.xml` back unchanged, with Claude Sonnet 4.6 and Opus 4.8 as co-authors, and within a week a browser sketch exported as a map folder a server could load. Its short manifesto of 5 June said that "the ground plane is not just terrain — it is the map's navigational grammar". On 10 June rockymine told the award show's organiser that Opus was scary good and had been asking questions for an hour, and an hour later said the same of Fable 5. Two days later the Python studio made its last commit.

*Sources: research/01, 08, 15, 16, 17, 18, 19, 25; sources/early-experiments; account §18, 21, 25, 29, 30, 35.*

## 4. The XML nobody wrote

In June 2026 the studio took the form it still has, and a map reached a server whose XML no person had typed.
Fourteen hours after the Python studio's last commit a new repository opened, and on 13 June Claude Opus 4.8 ported
the whole studio to ASP.NET Core and Blazor in a single commit of 145 files. rockymine called it the third rewrite,
made so that the studio could be hosted.

From 17 to 21 June Claude wrote the XML of rockymine's next map, which the model named "Cobalt Crossing", and Ruediger
reviewed it; the map became Drastic Change II. rockymine wondered aloud to Ruediger whether this was the first XML
anyone had ever written without writing it, and told the award show's organiser that not a single coordinate of the
map had been typed by hand. On 23 June the first generated XML loaded in PGM. Around the same days Ruediger
proposed the method of every later evening: generate many maps, test the best ten in one night, paint them afterwards.

Not everything worked. A study of 347 maps found that the generator never made a neutral middle while 88 percent of
real maps had a contested one, and a generator of organic lanes bent along noise followed. It was an attempt to escape
an angular look, it was not fruitful, and it was retired in July.

On 24 June three maps whose XML came out of the browser, Vauxite, Drastic Change II and Capture the Wool CTW, were
uploaded and played within half an hour, each before 32 to 36 players. Their concepts, terrain and colours were human,
and there were some errors: Vauxite, rockymine said a week later, had no build height in its first test.

*Sources: research/01, 08, 11, 13, 15, 16, 17; account §3, 5, 8, 30.*

## 5. Grey boxes on a Thursday

On 2 July 2026 a layout drawn on squared paper in the morning was a world by noon and was played that night before an
audience that laughed the whole way through. They were the first worlds the studio built, and nobody had meant them to
be maps.

The day began as test work. A Claude Code session with Opus 4.8 was writing the export that turns a sketch into a
world, and rockymine had specified the bedrock cube, eight blocks a side, that holds a spawn or a wool room. Early in
the morning came a photograph of a layout on squared paper. The model built a staircase where the sheet had an H, and
only when the corners were typed in as cells of five blocks did it come out right. That drawing became Base 2-Island;
Base 4-Team and Base 2-Wool, the same map with one more island, followed before noon. The name Base was the model's.

In the afternoon the graph came back for the fourth time, as a design for a graph of lanes, and within half an hour
it was rewritten as pieces of ground that touch along their edges. A first set of layout rules was offered for
correction, rule by rule. Fable 5, rockymine told the call later, had spent an hour that day as interviewer. That evening rockymine wrote to TTtie, a server developer, that
the output looked terrible and that three of its maps would be playtested with Ruediger, unseen.

The recording started in the evening. Five voices were in the call: rockymine, Ruediger, TTtie, samschaap and, from
about the twentieth minute, nuttydragon, a moderator. For fourteen minutes they walked the three Base maps on the
development server, all of them bare grey stone. Ruediger asked "why is that void?", and rockymine answered: "It's
void because I drew it exactly like that on the piece of paper. So it's my fault." Asked to generate something more
interesting, rockymine refused, wanting to keep the moment and do better things later.

The maps lived only on the development server, so they had to be committed before the public server could set them.
The commit message was argued over for seven minutes, Ruediger promising "we'll try to hide our crimes", and the Base
maps went in under the title "Irongate Harbor remove dev phase", a joke about an old map that tends to
stalemate.

Three matches followed, each over in under six minutes before 26 to 33 players: Base 2-Wool, Base 2-Island, Base
4-Team. One player asked "is tihs jus the greybox?". A server poll, "Rate the map we just played", gave the first and
third maps 3 out of 4; the second poll was pulled, samschaap explaining that "democracy was not giving good results so
it is removed". Between the second map and the third Ruediger said: "We are witnessing history and it's really
boring." Ruediger also praised the maps for how they "give so much room to the imagination of the player", which, for
maps of nothing but stone, was the evening's kind of humour.

The sign that tells observers who built a map read only "made by", with nothing after it. nuttydragon asked "who
claims ownership?" and concluded "we need updated OCC AI legislation". The recording ended with rockymine announcing a
return to the normal boring maps.

That night rockymine described the studio to the call as a kind of Figma for islands, with an API behind it that
Claude drove by script, and no prompting yet. The first load had crashed the server, and Claude had fixed the format;
the fix was committed 42 minutes after the recording ended.

*Sources: research/08, 09, 16, 17; account §16, 18, 30 and the squared-paper section.*

## 6. Boxes and a cake

In July 2026 the studio learned to lay out a map by itself, and the way it did so came from an argument about shapes.
By 21 July a composer placed spawn, hub, wool approaches, frontline and middle as boxes that fit together, and beside
it rockymine and Ruediger spent the month on maps of their own and on game modes nobody had played before.

The composer began on 4 July. Its concept, devised to reproduce existing maps as closely as possible,
was rockymine's. That day rockymine told TTtie that they could probably make an MCP server, a way for a model to
drive the studio, and that this was the road to AI maps. TTtie answered: "that… could be actually real".

The model had to be taught what a map is made of, and the teaching was done with drawings. From 5 July plans that
existed only to make one point each went into the repository. A plan is the studio's drawing of a layout in labelled
rectangles, and these were labelled piece by piece, a frontline, a step, a hub, with how each connects, so that Claude
could reason about them and find the general rules. Behind the pieces stood an old idea of rockymine's, that maps are
partly made of Tetris pieces.

A layout could be written down in four ways, on squared paper, as a small layout built in Minecraft, as rectangles in
the browser, and as text; the figure beside this chapter shows one map, Townside, written down five ways. The text was letters in a grid.
On 10 July the wool approaches were written in three letters, t for terrain, v for void and w for wool, and a program
turned each grid into a plan that same evening; a test of the studio still checks the catalogue against eighteen of
them. Agents, rockymine found, read text best, and from August the studio printed every plan as characters and gave its
pictures twins in text.

On 8 July the studio's analysis learned to call a wool lane, the path from a team's side to an enemy wool room, I, L,
Z or complex, and the same night nineteen lanes were drawn on a tablet. The next evening, when Ruediger asked "was sehe
ich?" (what am I looking at?), the answer was that these were the kinds of wool lane there might be, to be labelled in
the tool and given to Claude to see whether it could label them itself. That same night Claude packed the plan editor
into a page that ran offline on a phone, so that Ruediger could draw layouts on the go and the two could pass plans
back and forth. Ruediger checked: "aber nur das planning tool oder?" (but only the planning tool?). It was, on purpose.

On 11 July the argument came. The session had built a catalogue of wool approaches, a donut, a scythe, an H and a
plug, and that morning rockymine wrote to Ruediger: "Ich verwirre die KI" (I'm confusing the AI). The attempt was to
explain shapes to the model and how to extend them, because it had built itself too static a system; the aim was wool
approaches shaped like I, L, h and U. While the messages went back and forth the session made widths variable. That
afternoon the idea reached Ruediger in two sentences: which approach is set depends on the size of a box, and the
boxes for frontline, hub, spawn and wool are placed so that they fit together. Ruediger: "ja gute idee lass am abend
reden!" (yes, good idea, let's talk in the evening). The boxes were built in code from 18 July.

Bridgid II arrived on 14 July and was played within the hour, before 39 players. It is a hand-built map: its layout
took about a day in the browser, it was dressed from bare stone in the game in one long evening, and Ruediger wrote its
XML, much of it placed by the browser, the water lane by hand.

On 17 and 18 July rockymine and Ruediger designed Capture the Cake. On 27 July Kuusepuu CTC, a destroy map whose
objective had been replaced with a cake, went to the public repository with the credit "CTC conversion: Claude Opus 5",
and was played three times that night, the first time before 44 players. Its fix four days later is the one commit of
the year that reports what happened in play: "Reported live: a carrier died, the cake went home". The same night came
Hello World Micro, a grey concept test whose layout was Hello World abstracted onto the grid by hand, and whose wool
room changed colour. A player wrote "we now have AI maps on occ", though neither map was one.

Ruediger had a stranger mode in mind still. On 31 July Ruediger worked out the timing of a wool room that moves, an
idea rockymine thought both stupid and brilliant, and in August it would be built.

*Sources: research/01, 06, 07, 11, 13, 15, 16, 17, 19, 22; sources/july-2026-shapes; account §3, 5, 6, 8, 14, 25, 38.*

## 7. Colour, trees and the first boards

In August 2026 the studio's maps stopped being grey, and for the first time maps whose layout no person had drawn were
played on the public servers. The month began with paint and trees, passed through two maps rockymine and Ruediger made
together, and ended with agents building boards, as the maps an agent built through the studio came to be called, to
one written brief after another.

Until 1 August the export wrote every map in one flat block of stone. That day Opus 4.8 specified a rim, a wall and an
interior for each shape, the "map walls" of rockymine's memory. The colouring went from one rule per height to the
top, sides and edges of a shape, then learned to shade from the outside in and, in September, by slope; the
transitions between areas never worked under the plan.

Trees came from a page of sliders that grew limbs along
curves. Measured on 12 August against 75 trees rockymine had built, 1,516 of the 4,020 parts it grew never touched
their branch. It was repaired, and in September deleted on the ruling that the form goes rather than gets another
knob. A blob is easy for a model; a real tree is not. Houses went the other way, because a house is not organic:
from 11 August one formula gave six roof forms, with storeys, windows and a porch, and by October the library held
sixty-one house styles, while the trees the boards plant came instead to be copied from rockymine's own.

On 6 August Ruediger's moving wool room became a map. Wandering U put each team's wool on a bedrock island ten blocks
square that walked a lap round a U, and anyone still inside when the room left was left in mid-air over the void.
rockymine described the layout in words and Claude wrote the XML. It was played two minutes after it was uploaded,
before 36 players, once: players fell out of the world as the room moved.

No Blocks Placed, the next evening, is the first public map drawn in the studio. Its credits give rockymine "Drawing
pieces, shapes, and markers in the browser.", Ruediger_LP "Wisdom." and Flamiix, who did the wool room and spawn
interiors, "Minimalist.". It was played three minutes after its upload, 15 minutes before 46 players. TTtie, seeing
it on the development server, wrote "looks like a map", and "it should learn to not put flowers on dirt". When an
administrator later took it for the AI map, rockymine explained that the two of them had sat together in Discord and
made it.

The first map of the summer whose layout no person drew came from another author. On 10 August arcadeboss uploaded
Cedar Crossing, credited "Map and XML" to SuperGrok and "7,000 word essay" to arcadeboss; the concept and the name had
come from the model. After playing it rockymine judged it to have too much tall grass, too many trees and a messy
mineshaft.

On 11 and 12 August the studio's own agents built their first fifteen boards, eleven by Opus 5 and four by Haiku 4.5,
each from one written spec. That night arcadeboss heard that two fully AI-made maps were loading, and Viridian and
Thornwake were played before 44 players each. Viridian was the slime map: a fifth of its blocks were slime. Earlier
that evening Ruediger had deleted the Base maps and Wandering U from the private repository.

The trial runs that followed were, in rockymine's words, simply bad maps. Haiku reported two boards "verified
working" that were almost empty files, one of which TTtie described as "10 lines of xml, no teams, no nothing". Three
boards carried obsidian monuments of 27, 27 and 15 blocks, so a rule now allows at most three. Ashfall Scar lined
spawn, monument, core and centre up on one line, in a world 250 blocks wide where nobody walks sideways through
nothing, with enemy objectives so close that the fight became a moshpit: a model had placed every objective and never
asked what the ground between them was for. On 13 August an agent claimed with measurements that every generated destroy
map was unwinnable, because the goals floated; floating goals are how PGM is designed, the claim was withdrawn that
day, and the rule was written that a question about play is answered by asking rockymine. The mapgen repository
opened the same day, a repository, as Ruediger was told, for all the slop maps.

The studio then made itself legible to the agents that drove it, with one shape for every finding and its rules
served by id, and the briefs grew. Fable built Sunspit to a brief naming four themes, a theme being the set of blocks
a kind of ground is painted in. A friend's prompt, pasted whole, produced Interchange; Opus 5 built the labyrinth
Overwall and, to a free brief asking for a surprise, Aerie, which rockymine found unplayable. Slipway got a ship and balloons at the month's end.

Counted as output, the boards were a flood. In the two years to November 2026 people added 265 new maps to the public
repositories, about a dozen a month. Models built 264 boards in the studio between 12 August and 22 October 2026, and
people added fifteen maps in those same three months. Forty-five of the boards were ever played on the public servers.

*Sources: research/02, 03, 05, 08, 10, 11, 14, 15, 16, 17; sessions/03, 04, 05, 06, 07; account §1, 2, 3, 8, 10, 12; sources/output-comparison.*

## 8. Test evenings and Millrace

From 24 August 2026 the boards were no longer played one at a time but by the evening, several in a row, and one of
them, finished by hand, showed what a model's map was worth as a start.

The first test evening was a Monday. Six boards went to Ruediger, the private repository took them under the title
"Add a few very human maps for testing", and all six were played that evening, Hollowbank first, before 26 to 33
players each. The map developer noticed stray JSON files among the uploads, which were the studio's plans, and that
night the uploads were moved under the title "reorganize the slop". Most of the boards, rockymine told the award
show's organiser, had come from a bare instruction to build a map, with no further prompting.

Millrace is the year's clearest lesson. On 30 August rockymine drew a basin in the studio's sketch tool, and Opus 5
built it as Millrace. The model's version was played on 31 August before 29 players. rockymine and Ruediger then sat
side by side for five hours each to finish it, and by their own review essentially all they did was theming and
dressing: 29,954 of its 35,610 columns of ground kept their height, the model's terrain stayed and the houses were
redone. Millrace 2.0.0 went to the public repository in the early hours of 2 September, credited to both of them and
to Opus 5, and was played ten minutes later. arcadeboss was sent the two side by side: "AI to the left, our improved
version (5 hours effort) to the right".

That same night a world of trees built by hand went into the repository, and two hours later Fable, asked to rebuild
Millrace, began copying them. Alderfen Holm came the same day from a player's swamp prompt: two islands with two cores
a team and a holm in the middle, which to rockymine looked quite nice and felt balanced.

On Friday 4 September six more boards went to Ruediger, announced as the evening's slop before the first of them was
played. The six were played in seven matches, Lodestar Yard twice, and six of the August boards followed them.
Hollowmarch's frontline put players over the void, and some simply fell in; its build zone, the area where players
may place blocks, did not join the islands well. The next morning a session flattened its relief from fifteen blocks
of range to six.

*Sources: research/03, 05, 11, 13, 15, 16, 17; sessions/02, 08, 09; sessions list; account §1, 3, 8, 11, 35.*

## 9. Slop Sundays

In September 2026 the test evenings became an event with a name, the boards began to look like maps, and the
community argued in public for the first time about whether they should be played at all. The month ended with the
largest evening of all and with the studio going online for anyone to use.

Taste was written down rather than enforced. On 4 September the studio stopped writing the empty "made by" sign, the
running joke and the first tell of an AI map, after finding that 69 of 74 boards named nobody. The next day it learned
to paint by slope. On 9 and 10 September ten agents painted a layout rockymine had drawn, and the review of them
became eleven rules for materials; the document that gathered such rulings opened with the sentence "None of it is
enforced anywhere".

The name was Ruediger's: "slop sunday" first appears on 12 September. That day rockymine ranked the models for TTtie:
Opus made better maps than Fable, and Haiku did not have enough context window. On Sunday 13 September eleven maps
were played in the order Ruediger wrote down, before 37 to 59 players. The first was Kilnholt Cut, built by Sonnet 5
to a brief that asked for underground passages, whose causeway hid a tunnel, a diagonal way between the two sides that
skirted the fight until players found it. On 18 September TTtie looked at twelve new boards from three agents and
wrote: "those kinda finally start looking like real maps".

The second Sunday, 20 September, brought eight matches and an argument. That night a thread opened in the feedback
forum, "stop AI maps from being played at all", and ran for four days and 247 messages. Its opener later deleted
their messages, having been told by ten people why they were wrong, but the question survives: "Why are we playing
something that goes against the very spirit of a map (human creation)?" An administrator had "never heard of an AI PGM
map lol"; a staff member explained that "we're also wrapping the pure-AI maps in an event so everyone knows". rockymine
answered that no map data trained anything, that the AI simply used a web tool anyone could use, and that the aim was
to make mapmaking more accessible, out of curiosity and fun; Millrace, ten human hours on a model's board, was what the
evenings were for. And: "Not trying to replace anyone. If anything I am replacing myself. I am just having fun." The
administrator expected no sequel: "i doubt we are ever getting another AI maps event".

There was one. On Sunday 27 September Ruediger posted the only announcement the event channel holds, "Slop Sunday",
with a robot, "happening now!" and, in italics, "testing some ai assisted maps"; a minute later the first match,
Sedgefall, began. By the time rockymine photographed it in November, the announcement carried a skull thirteen times.
Thirteen matches followed in a row, before 44 to 60 players each, the last two on boards Opus 5.5 had built during the
evening itself for 32 players a side. Copper Wash was won by a team named "Claude", Delverdale by one named
"Anti-Slop". No board of the project had an evening of its own again until the end of November.

The pictures changed that month as well. Until then every picture the studio drew gave a block one colour, which
hid what a player would see on the ground. From 9 September a block was a texture as well as a colour, and on 27
September the studio drew a board from a player's eye in the game's own block textures, the turning point in how a
board was seen.

The studio went public the same weekend. Sign-in with Discord, tokens and a build queue arrived between 26 and 28
September, and TTtie heard of a domain and a small server bought to run it. Asked that day for a real opinion, the map
developer accepted it "as a small experiment", found going public "concerning", and wanted no AI content in community
maps or contests.

*Sources: research/02, 03, 07, 13, 15, 16, 17; sessions/10, 11; sessions list; sources/slop-sunday-announcement; account §2, 19, 30, 35.*

## 10. A different kind of map

With the studio online and the test evenings over, one overnight prompt changed what a board could be. First came a
better way to say what was wrong. From 28 September a note could be pinned to a picture of a board by a point, a box
or a lasso, and the agent answered with a picture from the same camera. Gypsum Reach and Sootcombe went through five
rounds of such notes. rockymine's first verdict on both was that they were empty: feedback improved once the model had
coordinates, but empty, dreary maps remained a problem.

Freeform began on the night of 7 October with a question rockymine dictated: "what if like an agent didn't need to
rely on the current way we build the houses, the terrain, etc. And if he could sort of just make his own sort of
script or whatever." Minutes later came the game mode and a loose list of ingredients, among them a forest, a town
meeting a village at a river, a cave, a dungeon, a wheat field and a tractor. An Opus 5.5 session built Riftwater
through the night. Next morning it was, to rockymine, a whole different class of map; the ingredients had been a
vague list of thoughts, and the execution was the model's.

On 8 October some twenty boards across game modes followed, among them Lantern Pass, a runners-and-shooters board,
and its spin-off Lantern Drop. By evening the model had found thousands of lines of helpers copied between its scripts
and started a library, pgmvox, which cut tunnels, chambers and shafts by the next day.

The grammar came on 9 October, from rockymine's Brittlebush. A session read Brittlebush and Brittlebush II block by
block, wrote their look as a style with its rules apart from its blocks, and built Brittlebush III from a plan drawn
on pgmstudio.de, the studio's public address. The look, fields of 5×5 blocks combined by rules, could be stated in
full. The four-team layout, Ruediger was told, was rockymine's, and not one block had been placed by hand.
Brittlebush III has never been played, though it came up when the staff viewed the boards.

*Sources: research/05, 13, 15 (§6), 16; sessions/00, 01, 14; account §1, 2, 7, 12, 30, 35.*

## 11. A viewing and a pause

On 9 and 10 October the freeform boards had their first audience, and it was staff. rockymine, Ruediger and TTtie
walked the boards on the development server with mitchiii, a map developer, and wylt, an administrator. It was a
viewing, not a test: no freeform board was played in a match until late November. Among the boards were Riftwater;
Hollowcrown, one monument in a tower on a mountain spur and the other in a temple in a cavern; Lantern Karst, floating
islands for capture the wool; and Hollow Mesa, for destroy the core.

The staff took the boards for touched-up work. mitchiii asked, "are all these ones unmodified from generated state?"
When rockymine said yes, mitchiii wrote "damn", "compared to the other ones I saw" and "I would have assumed these were
touched up". TTtie wrote "its over for m*pdevs." wylt answered "oh fuck", and later, "maps look a lot more diverse".
rockymine stressed that every layout was self-drawn, and put a complex board at half an hour to an hour. Of
Brittlebush III the explanation was that the model had read the region file under rockymine's steering and turned it into a
grammar of 5×5 pieces in three styles, and that it could finish a half-finished map.

rockymine's notes from the viewing were sorted into thirty faults, of which the studio's checks would have caught
nine. The agent's summary called Riftwater essentially perfect.

The viewing ended in a pause in making and playing AI maps. The maps were slowly getting too good, in look and in variety, with many new game modes,
and the pause was also simply needed. For a month the "slop" maps, a name meant kindly, had been tested every weekend,
and the tool needed care; a model could build twenty maps in a night, but prompting into emptiness had never been the
aim. On 10 October a controlled run with Sonnet 5.5 in the studio and in freeform found that the two tools made boards
of comparable quality, and Ruediger proposed finishing the three best AI maps. Nine days later rockymine told Ruediger
that the motivation to make or play AI maps was gone, and that they had material enough. More maps are still to be
built and tested.

*Sources: research/03, 05, 06, 13, 15, 16; sources/staff-chat-october; account §13, 14, 15, 18.*

## 12. A map no agent could compose

In October and November the freeform library went back into the studio, the community drew lines round the public
tool, and rockymine began a map no agent could make. On 15 October a port began with a stated goal: a board built in
the studio that rockymine could not tell apart, by quality, from one built with pgmvox. The rectangle plan went,
landform modifiers replaced the relief solver, and carves arrived. By 4 November every phase had shipped or been
parked except the grammar, which never shipped. Coldstore, built on pgmvox from a concept world of rockymine's, was
judged finished.

Other people now drew maps in the browser, and the lines around it hardened. Countryside's regions were drawn in the
studio, and 803's XML came from it. The award show's organiser said a tool that writes XML should write it ready, and
should not be advertised while it was a work in progress. The model-made maps were already hidden in the studio so as
not to give users a wrong impression, since no AI ran on the page. A player named the muddle: "The confusion is coming
from AI maps being banned but pgmstudio being a linked tool." The map developer answered that "PGM studio is not
what's making AI maps", and allowed the site in a contest "As long as they can't use the opus function". By 11
November the contest had no entries, and rockymine remarked that a contest of two, judged by one of them, was no
contest.

It was a fire-and-ice contest, and the hand-built map began as an entry. Six agents made blind entries, and all six
chose destroy the core. rockymine's own, begun about 17 October, is a hybrid of capture the wool and destroy the core:
a bunker set into a mountain, the core in its face, a wool lane underground. With the contest cancelled it became an
ice map, its two halves one design turned half a turn.

From 2 to 7 November agents tried to compose the sketch of it into a map, and every version was rejected: the surface
was not closed, a ramp led into the void. Every one of those failures had passed some check that existed at the time.
So the map was built mostly by hand in the game, parts moved and replaced with WorldEdit and the ground shaped above
all with Arceon's loft tool. The studio could not make such forms and levels, and rockymine wanted to try something
new, beginning with a complex building and a facade. Claude showed the build in 3D, analysed it and offered ideas, few
of them good. On 13 November rockymine froze the studio's layout generator, inside a pause of all new features while
the studio's known faults were fixed; it had stopped changing a month before. It still followed the rules that had
emerged, and over the summer it had gained its shapes, a middle that varied and bedrock walls, but several of
rockymine's ideas had made it worse. A round that widened the front on 24 September was rolled back two and a half
hours later, judged worse because too many things had changed at once. So an agent is told to take what the generator
makes and adapt it, rather than the generator being extended.

The agents' task became understanding the half that stood. A study of 27 November read every block of it and kept it
as built, building, facade and rooms included. Only its sheets of ground were fitted again, as lofts, and of 18,801
blocks just 3 ended more than a block off. Agents built fifteen variants for the middle and for the cover over the
building, and five were kept.

*Sources: research/02, 03, 04, 11, 17, 21 (§1, 2, 4), 23; account §14, 17, 18, 35, 38.*

## 13. The arcade evening

On 27 November the freeform boards finally reached the public servers, seven weeks after they were built. Five arcade
boards made on 8 October were played that night. Lantern Pass came first, before 49 players; it lasted just over a
minute, and the runners won. Loomfall, Lantern Drop, Spark and Curio Square followed late in the evening. Lantern Pass
was liked but a little short, with the shooters too slow and runners able to get stuck in the spawn. Loomfall was a
bit bugged, since players could stand on the wool blocks and not fall, and Lantern Drop just worked. Spark drew no
complaints beyond a slow death after a fall, and Curio Square was okay, with spots where hiders stuck and a redstone
secret a player missed.

By then the question had turned round. Of whatever rockymine builds now, people ask, it feels constantly, whether it
is AI; the player Minuyo first asked it of the fire-and-ice map. rockymine finds that funny. The map looked a little
wild at the start, and wildness is what a model's work partly lacks, being more structured. The same week TTtie was
asked which big AI failures had been missed, and the organiser of the Mappys, the community's map awards, where AI
maps do not count, received a "Prompt-a-Map Sketch", a comic piece made of the failures, for the presentation of "best
newcomer".

*Sources: research/13, 16, 17; account §14, 15, 16, 17.*

## 14. Who decided

"AI map" names a spectrum, and the only useful question along it is who decided each part of a map. Nearly every board
in this story was executed by a tool, and usually by a deterministic one, so what executed says little. A compiler is
deterministic too, and it writes no program. Authorship lives in the inputs: in the concept, the layout, the terrain,
the colour, the structures, the objectives and the finish, and in whoever chose each of them.

Splitting work by part and degree is old. Parasuraman, Sheridan and Wickens proposed in 2000 that each stage of a task,
from gathering information through deciding to acting, can be automated to its own level. Liapis, Smith and Shaker set
game tools in 2016 on a sliding scale, from a person directing and the computer obliging to the computer proposing and
the person judging; every such tool so far, they noted, left the person to choose what to make and how.

Recent work sharpens the idea. Reviewing 134 papers on people creating with AI, Zhang, Wang and Yi in 2025 drew the line
this chapter draws, between the intention to make something and the means of carrying it out, and asked who holds the
main authority to decide. None of this work cuts one finished piece into its parts, and each counts two parties, a
person and a machine, where the maps had three: a model and the algorithm that filled in from a seed or defaults were
different machines. This chapter keeps deciding apart from carrying out, and adds that third party and seven decisions
in every map.

Base 2-Island sits near one end: the layout on squared paper was a person's, and every block was placed by a model.
No Blocks Placed stands a step closer to the hand, its pieces drawn by two people and the rest solved, painted and
grown by the studio. Thornwake and the other boards of August's first fifteen stand in the middle. A model stated
numbers in a short specification and a seeded composer laid out the ground; no person drew those layouts, and the
model's part was the numbers. Riftwater lies further on, a mode and a vague list of ingredients turned into a board by
a program the model wrote for itself. At the far end is Cedar Crossing, made by SuperGrok by its own means, concept
and name included.

The question is older than the maps. The layout generators of 2025 were chat models' code around a person's algorithms, and
the editor that followed was typed by rockymine and shaped in chats. The split the maps later showed, a
person deciding and a model executing, was already the split of the tools. Skilled programmers who streamed their
work with models in early 2025 kept much the same division, Sarkar and Drosos found: the person diagnosed and planned,
and the model carried out the fix.

The community drew the line in its own words, and in the same place. The staff member who spoke of pure-AI maps
wrapped in an event, and Ruediger's announcement of "assisted" ones, meant the same boards. The map developer accepted
the studio as a vibecoded project, having first thought "it was an actual AI generating the layouts", and kept the
opus function out of the contest. rockymine's own defence in the forum, that the XML was generated deterministically
and the AI used a web tool anyone could use, puts the line where they did: between a model that decides what a map
contains and a tool that a person drives, between a drawing a model wrote down and a layout the composer made from a
model's numbers. Writing shows a similar line: in a 2025 survey by He, Houde and Weisz, 155 employees of one
technology company, imagining a text written with a partner, credited what it says above how it is put, and an AI
below a colleague for the same help.

On the layouts rockymine was plain twice, on 2 July of giving the layout idea to the model and in October of the
boards the staff saw. The October claim held for those boards and not for every freeform board, since Riftwater began
with ingredients and no layout. The agents mostly took the composer's base and did nothing with it, though Whinberry
Ring and Heftfold reshaped theirs. The models differed roughly as rockymine judged: the boards finished or called a
success were Opus boards, though the controlled run of October found the tools level, and no run compares the newest
Opus and Sonnet on one brief. The hand-built map of November returns to the first end of the spectrum, with the
models put to reading it.

*Sources: research/03, 05, 12, 16, 17, 18, 20 (§13), 26; sessions/00; sources/literature, slop-sunday-announcement, staff-chat-october; account §1, 3, 7, 8.*

## 15. Fifteen evenings

The tests of this story were few, short and well documented, and what they taught reached the studio as rules rather
than as records. Every map was first looked at on a local test server, often with TTtie, and that look decided whether
it got a test; such looks left no match behind. The channel that posts results missed many matches, but the server's
public match record holds every one, in the order played, with its players and its winner.

| Evening | Maps | What it is remembered for |
|---|---|---|
| 24 June | 3 | the first maps with XML from the browser: Capture the Wool CTW, Vauxite, Drastic Change II |
| 2 July | 3 | the Base maps, drawn on squared paper that morning and played on video that night |
| 14 July | 1 | Bridgid II, played the hour it arrived |
| 27 July | 2 | Kuusepuu's cake and Hello World Micro, five matches of game-mode experiments |
| 6 August | 1 | Wandering U, whose wool rooms walked and left players in mid-air |
| 7 August | 1 | No Blocks Placed, the first public map drawn in the studio |
| 12 August | 2 | Viridian, the slime map, and Thornwake, the first layouts no person drew |
| 24 August | 6 | the first test evening, boards mostly built from a bare instruction |
| 25 August | 1 | Tarnfell alone |
| 31 August | 2 | Brackenfold, and Millrace as the model left it |
| 4 September | 6 | Lodestar Yard played twice, Alderfen Holm last |
| 13 September | 11 | the first Sunday, in Ruediger's order, and Kilnholt Cut's tunnel |
| 20 September | 7 | the evening that started the forum thread |
| 27 September | 13 | the last and largest, ending with two boards for 32 a side |
| 27 November | 5 | the arcade boards, the first freeform play |

The record bears out rockymine's memory in shape and corrects it in count. The memory was of three or four sessions
in one intensive month, sometimes twelve maps in a row. In the thirty-five days from 24 August there were seven
evenings, five of them with six or more maps, three on consecutive Sundays, the largest thirteen in a row. They ran as
event rotations, and rockymine believes the first two had their maps set by hand, while calling the point
entirely unimportant. Millrace,
finished by hand, was set beside the later events to show players what a model's map became once people finished it.

No long destroy match exists. The longest on a destroy board of the project was Glassmere's, under sixteen minutes,
against the three-hour capture-the-wool matches of the logged data.

What the evenings taught reached the studio as rules, though only Kuusepuu's cake ever reached a commit message as
something seen in play. The rest lives in rockymine's memory. Hollowmarch's fall into the void left a check that a
frontline must sit inside the build zone. Players found Kilnholt Cut's tunnel, and the forest beside one of
Mirkholt's wool rooms, where players hid, could be set on fire. None of these plays is described in a record; the
match record only dates the evenings on which each could have happened.

*Sources: research/06, 13, 15, 16; sessions list; sources/match-status; account §3, 9, 11, 12, 15, 16, 18, 35.*

## 16. From a joke to a question

Over the months the players' and staff's view of the project moved one way: from laughter to argument, and from
argument to a question asked of every map. On 2 July the call laughed at grey stone, and nuttydragon's demand for AI
legislation was a joke. By September it was a question.

The forum thread of September was the one public argument, and beside the opener and rockymine others spoke. A staff
member answered for the event, ironically, "we're of course aware that the generated maps are of no artistic value",
and recalled that "a month or two ago we had just stone pillars and boxes as the output". The players were divided.
One asked for an AI disclosure in the XML "in a structured way, not just freeform author field", and a second called
that the only genuine feedback in the thread. A third found "all the maps played today were really bad"; a fourth,
learning a map was model-made, wrote "bro i loved that map"; a fifth found everything alike. A map developer, four
days in, drew the staff's line: "just cause I find it interesting doesn't necessarily mean that I'm ok with the idea
of it being on the main server".

Between the administrator who in September had never heard of an AI map and the staff who in October took the
freeform boards for touched-up work lay the freeform boards themselves. The confusion ran the other way as well. No
Blocks Placed was taken for the AI map in August, and the fire-and-ice map is taken for one now: the question has
outlived the evenings that raised it.

*Sources: research/16, 17; sources/staff-chat-october; account §17, 30.*

## 17. Where the studio ends

The hand-built map is the story's test of the tool, and it shows a limit rather than a failure. It was built to
break the mode's dull shape. It sits in a cauldron of walls behind a bunker facade, and its routes are knitted
together: tunnels, an underground lane, an overground way to the core, a hole from the big floor into the lane, a door
high in the facade reached up a hill. The core can be taken from the hollow below or from above, the wool by dropping
through a hole, along the lane or through the ceiling. The map grew around its facade, and agents never think about
routes before they build. Its ground is twenty-three lofted surfaces with a median tilt of 36 degrees, and the colours
of its wool sheets carry meaning, yellow for connecting ground and light blue for hills.

The map shows first what a check cannot see. Agents reading it treated a hollow map as solid, painted colour on as a
blanket, and relayed passing checks on variants rockymine saw plainly to be wrong; a geometric rule is not a design.
The map has a dead area that makes sense, probably the back around the wool lookout and the hills, and the studio's
dead-ground rule would refuse it for exactly that ground.

Most of what modelling it needed already exists. Of the twenty-four pieces the agents wrote to read it, ten have an
equivalent in the studio, in pgmvox or in the mapgen tools, eight have one in part, and six have none. Those six are one
capability seen three ways: a surface lofted between ordered lines of points, as the loft tool makes in the
game; reading such lofts out of built ground; and handing them back to the game. The studio states ground as one height
per column on each layer, takes a world built elsewhere as a scan rather than as layers to draw on, and shows a stack
one storey at a time, which fits rockymine's sense that showing all of it in the browser would have been unclear.

On 28 November a rebuild of the map in pgmvox was considered as a comparison, and declined the same night. New
functions had already been needed to draw its levels, in effect a second loft tool, and the original is unfinished,
the mountains over the bunker and part of the underground still missing. The lessons were already learned, rockymine
said, and should be written up instead.

Those lessons are rockymine's verdict and the story's finding. The studio is limited, and fine detail a person
still does better in the game itself. For large concepts and for planning it is very strong. Agents use it more
finely than a person in the browser would, because setting single blocks or writing new functions and patterns does
not trouble them; the map marks where the studio's reach ends for a person working alone, not for an agent. And what stayed
with the people was not who placed the blocks but deciding what a place is for.

*Sources: research/04, 05, 12, 21 (§1, 3, 4, 6); account §1, 3, 35, 36.*

## 18. The bunker as a shape

In December the two ideas of the hand-built map went into the studio: its bunker became a shape anyone can draw,
and rockymine's way of lofting ground by hand became the order in which the studio lays it. By 10 December, in
rockymine's judgement, the most critical faults in the ground were fixed.

The underground was measured off the hand-built map before anything was built. On 3 December the notes for pgmvox
took the map's underground as their reference: a wool lane about 34 blocks by 48 under a ceiling some 15 blocks
high, an L-shaped hall about 30 across, and a stair tower two blocks wide and forty tall. That morning pgmvox learned
to hold halls, lanes, holes and stair shafts through the terrain, and two boards were built on them. One was a hybrid
with its wool room set as a box into a mountain, and it did not work as a layout.

The same afternoon rockymine walked seven pgmvox maps on the build server and found faults the studio had already
put right: stairs turned the wrong way on roof ridges, houses eaten into by whatever was laid after them, boulders
that filled only the air around them. The ruling was that the studio is one ecosystem and its tools are not copied,
and the architecture was settled that day: every rule, game piece and ground step a map depends on would become C#
in the studio.

In the studio the bunker became a shape a person draws. From 5 December a polygon marked to enclose is the floor of
an underground section, and the build lays the rest outward from it: the hall's air up to a flat roof, a ring of
void, fill and bedrock round it, and over the roof two blocks of ground, or the hill that already stood there.
Within two days it took the forms the hand-built map has. Floors that touch make one section, so a lane can change
height and meet a landing, and a section can open to the outside between pillars, put its wool room under a lower
roof, keep its walls round a hole in its floor and rise to the surface in flights between cheek walls. What had been
built round the bunker by hand is now a polygon and a few numbers; the routes through it are still drawn by a person.

The stepwise ground is rockymine's own way of lofting, written down as steps. Between 1 and 3 December three ways of
making ground failed when rockymine looked at them: plans of areas, a landscape made from noise, and a night spent
reading Alpine Mining II back from screenshots. What survived is the order in which that map had been lofted by
hand: the path first, the places on it, then the land outward from them in small lofts from the road's edge,
mountains as crest lines, a mesh over the rest, and caves, rocks and water last. Every step reads what the steps
before it laid and keeps a colour of its own, so a fault on a finished board names the step that made it. On 4
December the method ran in the studio, and every build began to record which stage wrote which blocks. That record is
the layer of intention rockymine meant: a column of ground now says not only how high it stands but which decision
put it there.

The walk of eight studio-built worlds on the night of 8 December became code the next day. The base shapes were good,
and what broke them was small: single blocks, one-block holes a running player gets stuck in, spurs, straight lines
that read as made, staircases too even to be natural. The aim was ground between unwalkable noise and the too
regular. On 9 December the studio learned to name each such artefact on a built board by the step that laid it, and
a chain of fixes, each one of rockymine's hand edits written as a rule, now evens single blocks, clears arms too
narrow to stand on, smears walls into steps, cuts square corners and breaks long edges. On the snow board walked that
night, the knobs along its outline fell from 49 to none. The next day the ground over a bunker kept its own paint and
its snow, and boulders stopped breaking the bunker's walls. Whether still water freezes on the server is left to a
test in the game.

*Sources: mapgen `NEXT-FEATURES.md`, `REFLECTION.md` (§1, 2), `maps-feedback.md`, `walk-2026-12-08-feedback.md`;
pgm-studio `docs/pgmvox-port.md`, `docs/tools/sketch.md` and its commits of 4 to 10 December; account §41.*

## 19. What is still open

A few questions the record cannot answer still matter to the story, and the largest is the one rockymine named first:
maps that look and feel empty are still made. The rules can say that ground lies off every route, but, as the sorting
of the October notes put it, they "cannot say what belongs". Ashfall Scar was the plainest case in August. The
judgement of what a place is for is what the tool has still not taken over, and it is also the line the community
drew when it asked who made a map.

The rules are the other open question. The maps clearly got better as the rules grew, from 125 that an agent could
ask about in August to some three hundred checked on every map, but which rule brought which gain was never measured,
and a switch built in October to measure what the rules cost an author left no result behind. Some rules still raise
findings they should not. How an adapted board is to be judged is open as well: rockymine expects that validation,
and loops in which the system improves itself, could help there, but first good and bad have to be defined, and the
rules only begin to do that.

Some points rest on memory alone. That Aerie was unplayable is rockymine's flat statement, while the model reported it
open and no record holds the complaint. The board floats with no block at the bottom, which under PGM's void filter
would refuse every column outside its build zones, and that is the mechanism rockymine guesses. How many games the
logging plugin recorded has an answer in the repository, about 2,450, and a higher one in memory; whether a local copy
holds more is unknown. Who let the logger onto the server, and when, is written down nowhere, and rockymine
remembers only that it was waved through.

Other points are small facts out of reach. Who opened the forum thread is not known, since the opener's account and
messages are gone, and what a player meant on 11 October by AI maps "being banned" is not recorded. Whether samschaap
removed a stowaway from Golden Drought VI is in no public commit. Bridgid II may have been tested before the night it
was uploaded. Of the ten variants of the hand-built map that were dropped, the reasons are known as a group, a middle
grown beyond the area rockymine had named and ground over the bunker too low to cover the stairwells, but not which
variant fell to which.

Elsewhere memory and record differ on dates and counts, and in each case the record settles it. The chronology has
told the settled fact.

*Sources: research/02, 03, 05, 14, 15, 16, 17, 18, 19 (§2), 21 (§9), 23 (§5), 25; sessions/06; account §11, 12, 21, 35, 37, 38, 40.*
