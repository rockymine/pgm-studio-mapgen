# Extraction note: Gallotta et al., "Large Language Models and Games: A Survey and Roadmap"

Page numbers below are the paper's own printed page numbers (1-14 body, then references and biographies), checked against the PDF for the key passages. "p." = that number. Quotes are exact from the text conversion.

## Citation as the paper states it
- Authors, in order: Roberto Gallotta, Graham Todd, Marvin Zammit, Sam Earle, Antonios Liapis, Julian Togelius, Georgios N. Yannakakis. The first six are listed with IEEE grades (Graduate Student Member / Member / Senior Member), Yannakakis as Fellow, IEEE.
- Affiliations: Institute of Digital Games, University of Malta (Gallotta, Zammit, Liapis, Yannakakis); Tandon School of Engineering, New York University (Todd, Earle, Togelius).
- Exact title: "Large Language Models and Games: A Survey and Roadmap".
- Identifier stamped on page 1: arXiv:2402.18659v5 [cs.CL], dated 9 Dec 2024. This is version 5; the file is the arXiv preprint.
- Venue/status: **none is printed.** No journal name, no "accepted", "submitted" or "to appear", no DOI, no copyright line. The IEEE membership grades and the IEEE-style layout suggest an IEEE journal submission, but the text does not say so. Cite as an arXiv preprint (v5, Dec 2024). The year in the arXiv id and the first version is 2024 (the id 2402 = Feb 2024); the v5 stamp is Dec 2024.
- Cited by paper 2 as: R. Gallotta et al., "Large language models and games: A survey and roadmap," arXiv:2402.18659, 2024 (its ref. [8]).

## What was read
The whole text file (1,415 lines; 19 PDF pages) was paged through. Read in full: abstract, sections 1-7 (introduction, terminology, roles, roadmap, limitations, ethics, conclusions), acknowledgments, pp. 1-14. Skipped: the reference list (about pp. 14-18) and author biographies (end), except targeted lookups of refs [8], [56], [91], [93], [107], [111], [121], [125], [126] and the check that no DOI or venue line appears. Figures 1-6 were seen only through their captions. The two-column conversion interleaves lines, so every quote below was reassembled from one column and checked.

## Paper 1: the roles
The paper's frame (p. 2): earlier typologies of AI in games had three roles, "to play a game, to design a game, or to model the (human) players" (p. 2, citing Yannakakis and Togelius, ref [8]). The survey adds roles for LLMs "within the game or within the game development process" (p. 2). Section 3 has nine subsections.

| Role (section, page) | Definition as given | Short quote |
|---|---|---|
| Player (3.1, p. 2) | LLM acts in place of a human player. Needs a mapping from token output to the game's input; three game classes suit it: compact token states, natural-language games, games with an API. | "replacing a human player while imitating their goals" (p. 2) |
| Non-player character (3.2, p. 4) | Agent in the world not controlled by players; LLM controls dialogue and/or behaviour. | "LLMs are naturally suited for natural language conversation" (p. 4) |
| Player assistant (3.3, p. 5) | Tips, hints, or taking over menial tasks for a human player. Called underexplored. | "an interactive agent intended to enrich or guide the player experience in some way" (p. 5) |
| Commentator / reteller (3.4, p. 5) | Narrates current events (commentator) or past events (reteller). | "an agent that produces and narrates a sequence of events, for the benefit of either human players or spectators" (p. 5). This quote is 19 words. |
| Analyst (3.5, p. 6) | Analyses player experience and behaviour, e.g. clustering logs. | "to primarily analyze player experience and behavior" (p. 6) |
| Game Master (3.6, p. 6) | Tabletop-RPG style referee/storyteller; replaces or assists a human GM. | "the person who creates the plot of a game, its characters, and narrative" (p. 6, the paper's definition of a human GM) |
| Game mechanic (3.7, p. 7) | A game built around an LLM-dependent mechanic; the p. 2 summary calls it "hidden within the games' ruleset". | "Games can also be built around a specific mechanic that relies on LLMs" (p. 7) |
| Automated designer (3.8, p. 8) | LLM generates game content (levels, cards, whole games). | "required to satisfy certain constraints such as playability and aesthetic quality" (p. 8, of PCG content) |
| Design assistant (3.9, p. 9) | LLM helps a human designer, at three levels of control. | see next subsection |

### Designer versus design assistant
- The p. 2 role summary states the split in one phrase: "a designer for the game (replacing or assisting a human designer)" (p. 2). The survey then gives the two halves their own sections: **3.8 Automated Designer** (the "replacing" half) and **3.9 Design Assistant** (the "assisting" half).
- It names autonomy as the dividing line. A design assistant differs from PCG "in that the designer remains in control and can refine their specification or reject a created artifact" (p. 9), "versus an autonomous generator which directly sends content to the player" (p. 9).
- Section 3.9 takes its three levels from the Co-Creative Framework for Interaction Design (ref [111], Rezwana and Maher): "we can explore [them] under the existing Co-Creative Framework". The text does not say whether the three level names are that framework's own words.
  - **Conceptual assistance.** "This implies that the LLM contributes very little in the actual artifact generation, merely providing new suggestions." (p. 9)
  - **Procedural assistance.** "By allowing the LLM to also refine or transform the artifact, we see a procedural assistance by the LLM." (p. 9)
  - **Production assistance.** "if the LLM is allowed to directly create and alter the artifact based on user requirements, we say it provides production assistance" (p. 9). It adds that this is "the closest level to PCG" (p. 9).
- Who decides in the assistant case: "the designer is ultimately responsible for curating and adapting the generated content, as well as deciding when the co-creative process is completed" (p. 9).
- Verdict on the state of the art (p. 10): current assistants "either ask too much of a human designer in terms of creative interpretation and actual development" or "too little, demoting them to content curator" (p. 10). Examples of procedural assistance "are very few" (p. 10).
- The p. 13 copyright discussion ties the role to who counts as author: "the role the LLM takes is very pertinent" (p. 13). Automatic generation is said not to be copyrightable under past US consensus; an "assistive tool" use "likely" is (p. 13, hedged by the authors as untested).

### What it says about level and map generation
- Section 3.8 (p. 8) says PCG that learns from existing content is PCGML, and the challenge that carries over to LLMs is "the reliance on high-quality, machine-readable datasets from human-authored levels" (p. 8).
- It also says tile levels "can be reliably generated with sequence-based prediction models (e.g. LSTMs) from a modest set of examples, by treating such levels as linear sequences of tile types in raster order" (p. 8). That is the closest the paper comes to saying "levels as text grids"; the words "text grid" are not used.
- Examples named, all 2D or abstract except one:
  - Todd et al. fine-tuned GPT-2 on Sokoban levels; GPT-3 coped better with small training sets (p. 8, Fig. 4).
  - MarioGPT: GPT-2 on a small set of Super Mario Bros. levels, inside an evolutionary loop; a BERT-style model corrects the seam between a regenerated section and the rest; "starting from less than 20 levels" it yields "a large and diverse set of playable levels" (p. 8).
  - Natural-language conditioning is done by prefixing levels with characteristics or by embedding the instruction (p. 8).
  - Nasir and Togelius: GPT-3 makes brawler levels "from a prompt that describes the level's features (e.g. width and height) while a human curates and edits the results to ensure playability" (p. 9). Curated output is then used for fine-tuning.
  - Kumaran et al. (Future Worlds): the LLM parses level parameters from a request; candidate levels are made, "evaluated by a RL agent, and the best game is presented to the designer" (p. 10).
  - LLMaker (the authors' own, ref [125]): a chat-only level editor; the model "translates their request into a valid function call, ensuring content consistency and adherence to domain constraints" (p. 10, Fig. 6). Unspecified parameters are filled in by the model itself.
  - CrawLLM: the LLM makes theme, visual style and enemy descriptions; "the game design (code and card details) are pre-authored by the human" while models re-theme the assets (p. 8).
  - GAVEL: a model fine-tuned on Ludii board-game programs is the mutation operator in an evolutionary loop (p. 8). This is code as the representation.
- **Minecraft structures (paper 2).** Under 3.8 the survey describes Hu et al. (ref [56]) in two sentences: they "first 'refine' user requests for the generation of Minecraft structures using an LLM, adding knowledge specific to the domain (such as block palette and building dimensions). Then, a second LLM is employed to generate the description of the structure that can be interpreted and placed in the game." (p. 8, quoted in two parts here; each under 25 words). So the survey files that work under Automated Designer, not Design Assistant.
- Section 4 (p. 11) says LLMs "moving beyond tile-based level generation (which needs carefully crafted corpora)" toward open-ended content such as narratives or design documents.
- No other 3D, terrain, layout or map-with-objectives generation is surveyed. Nothing on PvP, objectives or game balance of a generated map, beyond a generic mention that games have "soft constraints regarding game balance between competing players" (p. 11-12).

### Representations of content given to or produced by models
The survey does not tabulate these. What is actually stated:

| Representation | Where |
|---|---|
| Linear sequences of tile types, raster order (Sokoban, Mario) | p. 8 |
| Natural-language level features in a prompt (width, height) | p. 9 (Nasir and Togelius) |
| Function calls with validated parameters (LLMaker) | p. 10; also p. 12 ("function calling [126]") |
| Game code / game-description-language programs (GAVEL, Voyager) | p. 3, p. 8 |
| Natural-language description "that can be interpreted and placed in the game" (Hu et al.) | p. 8 |
| JSON event logs as model input for player analysis (Player2vec) | p. 6 |
| Game state and moves as compact token strings (chess, PGN) | p. 3 |

JSON as a level or building format is not mentioned for generation. The paper 2 interlayer is not described as JSON in the survey.

### Limits it names
- **Spatial reasoning and planning**: "LLMs struggle with both spatial reasoning and planning by their very nature" (p. 11). Said about games in general (first-person shooters named), not specifically about level generation, and not backed by an experiment in this paper.
- **Hallucination**: LLMs "will output plausible but false statements simply because they are a probable sequence of words" (p. 12); "LLMs always 'act' confidently in their responses, even when wholly mistaken" (p. 12). For design assistants it expects "new challenges in terms of hallucinations, explainability, capturing or modeling designer intent" (p. 10).
- **User intent**: "LLMs sometimes struggle to capture user intent" (p. 12), most relevant "as design assistant, player assistant, or Game Master".
- **Constraints**: some hard constraints can be met by function calling, "but this may not be possible for more complex or more constrained game domains" (p. 12). Soft constraints "would need to be conveyed to the LLM in more nuanced ways" (p. 12).
- **Playability** appears as a requirement of PCG content (p. 8) and as the reason a human curates (p. 9); it is not listed in Section 5 as an LLM limitation.
- Also: context length and continuity, compliance (bad for a Game Master), cost, speed (design "real time" is 30 s to over a minute, p. 13), sustainability, copyright, explainability, replicability on closed models, privacy, bias (pp. 12-14).

## Does it separate deciding from carrying out, or name a third party?
- **As a general principle: not addressed.** The paper's axis is who holds initiative and control (LLM versus human designer), not decision versus execution. The words "decoder", "solver" and "repair step" do not appear as a category.
- **Adjacent passages, each a separate fact, none a framework:**
  - Function calls enforce validity: the model's request becomes "a valid function call, ensuring content consistency and adherence to domain constraints" (p. 10).
  - A non-LLM agent ranks candidates: "evaluated by a RL agent" (p. 10).
  - Plain software does the lookup and the model only phrases it: "Other technologies (as simple as a database search query) could be used instead" (p. 10); and for Infinite Craft "an external database that stores and looks up past combination rules, ensuring consistency" (p. 12).
  - A second model repairs the seam in MarioGPT (p. 8); that is another learned model, not a deterministic step.
  - A human fixes the model's output (Nasir and Togelius, p. 9) or pre-authors the design and lets models re-theme it (CrawLLM, p. 8). These are the clearest examples in the text of splitting which parts a person decided and which a model did.
- The survey's account of Hu et al. omits the repair step and the GDPC placement that paper 2 describes (see "What it does not claim").

## What it does not claim
- It does not define "designer" or "assistant" by the kind of content (map, layout, terrain, colour, objectives). The split is by control, so it does not give a part-by-part "who decided what" scheme; a history chapter that wants that scheme is extending it, not quoting it.
- It does not say LLMs generate good or playable 3D maps; the only Minecraft generation item is a two-sentence description of paper 2 (p. 8) and Voyager as a player (p. 3).
- Its description of paper 2 says "a second LLM"; paper 2 says only "an LLM" for each stage and ran GPT-3.5 and GPT-4. The survey also says nothing of paper 2's repair module or its numbers.
- Section 3.3 (p. 5) cites [56] (paper 2) for "parsing the natural language chat similar to [56]" about minor tasks a player assistant might take on. That does not match paper 2's content; it looks like a mis-citation. Do not rely on it.
- "Survey" scope: the authors say the selection is "from the top down, based on our expertise" and a manual review of major AI-and-games proceedings (p. 1-2), not a systematic search. They set a soft cutoff of GPT-2-size models and up (p. 2). Do not cite it as a complete census.
- No claim about coding agents or agentic workflows; it predates that wave. The tools it discusses are chat models, fine-tuned GPT-2 and function calling.
- The three assistance levels are not an empirical finding; they are the authors' way of reading existing tools.

## Candidate sentences for a history text
1. "A 2024 survey separates a language model that designs a game in place of a person from one that assists a person who stays in control." (Sec. 3, p. 2; 3.8-3.9, pp. 8-9; 26 words.)
2. "The survey grades design assistance from conceptual suggestions, to refining an artifact, to creating it directly, with the designer curating throughout." (Sec. 3.9, p. 9; 22 words.)
3. "Earlier language-model level generators treated levels as sequences of tile types, and the survey names spatial reasoning as a general weakness of such models." (pp. 8, 11; 25 words.)
