# Extraction note: Hu, Huang, Hu and Liu, "3D Building Generation in Minecraft via Large Language Models" (T2BM)

Page numbers are the PDF's page numbers (the paper has no printed page numbers in the conversion). Quotes are exact.

## Citation as the paper states it
- Authors, in order: Shiying Hu, Zengrong Huang, Chengpeng Hu, Jialin Liu. A footnote says "S. Hu and Z. Huang contributed equally to this work."
- Affiliation: Guangdong Key Laboratory of Brain-inspired Intelligent Computation, Department of Computer Science and Engineering, Southern University of Science and Technology, Shenzhen, China.
- Exact title: "3D Building Generation in Minecraft via Large Language Models".
- Identifier: arXiv:2406.08751v1 [cs.AI], 13 Jun 2024. Only v1 was read (the file is v1).
- Venue/status: "This paper has been accepted by IEEE Conference on Games." (p. 1). The page carries the line "979-8-3503-5067-8/24/$31.00 (c)2024 IEEE" (a proceedings ISBN and copyright line, not a DOI). **No DOI is printed for this paper** (the only "doi" string in the file is in reference [13]). The survey (paper 1) cites it as "in Proceedings of the IEEE Conference on Games, 2024". The version read is the arXiv preprint, and the text does not say whether it matches the published proceedings.
- The model is named in the paper "Text to Building in Minecraft (T2BM)".

## What was read
The whole text file (770 lines; 17 PDF pages) was read, including the supplementary material. Layout: pp. 1-4 are the paper (introduction, method, experiment, conclusion, references); pp. 5-17 are "Supplementary Material" (completeness figure, the full prompts, the interlayer example, the Python repair/decoding code, generated-building figures). Skipped: nothing of substance. The reference list was only scanned (it was skimmed for the cited related work). The figure images were not examined except Fig. 1 (workflow, p. 2), which was viewed and agrees with the text. The building screenshots (Figs. 2-13) were not individually inspected; only their captions were read.

## Paper 2: the pipeline

### What the person supplies
- "T2BM accepts simple prompts from users as input" (p. 1). The example is "A wooden house with windows". The introduction says "the human-crafted prompt is not necessarily detailed" (p. 1).
- The person may also "adjust the interlayer before generating the final building, which simplifies the correction of errors and reduces time cost" (p. 2). This is offered as an option; it is not used or tested in the experiments.
- The paper's claimed benefit for people: "players or designers can construct buildings quickly without repeatedly placing blocks one by one" (p. 1).

### What the model produces, step by step
1. **Refinement (LLM).** The user's text plus "detailed building description examples" go to an LLM, which writes a longer description (p. 2). The refined example gives dimensions ("25 blocks in length, 15 blocks in width, and 10 blocks in height"), materials (spruce_planks, glass_panes) and, in the supplement (p. 6), furniture, a kitchen, a bed, two doors and a garden. The model, not the person, fixes size and materials at this step.
2. **Interlayer generation (LLM).** The refined description is combined with "a format example of interlayer and background context" (p. 2); the model returns a building as JSON. The background asks for a Minecraft edition's identifiers and, in the supplement prompt, "a realistic room, with various shapes, complex squares, not simple cuboids" (p. 6).
3. **Repair (deterministic code).** See below.
4. **Decode and place (deterministic code).** "T2BM feeds this interlayer into Minecraft via generative design python client (GDPC), which facilitates the sequential generation of each section in the interlayer" (p. 3).

### The interlayer
- "The interlayer is designed in JSON to represent buildings in Minecraft" (p. 2); it is a representation between the model's text and the blocks. The paper's stated aim: "an interlayer, which defines the transformation between text and digital content" (p. 1).
- It "decomposes a building into various components, including the roof, doors, and windows, classified as either structural or functional sections" (p. 2). Structural sections (walls, windows) have start and end coordinates, a material and a `hollow` flag. Functional sections (doors, crafting tables) have one coordinate, a material and a `state` (facing, hinge).
- Stated reason for JSON: it "aids LLMs in comprehending and generating precise details of the building, including block locations and type" (p. 2), covers facade and interior at once, and a person can edit it.
- **Schema drift between main text and supplement.** The main text (p. 2) shows keys `location`, `material`, `hollow`, `state`. The supplement's prompt and example (pp. 6-7) use `position`, `material`, `hollow`, a `functional` boolean and `state`. The conversion shows both; the paper does not remark on the difference. Treat the supplement as what was actually run.

### What the deterministic steps do
- The paper says "LLMs sometimes introduce errors when generating interlayers" and that "it is essential to perform thorough checks and validations" (p. 2). Four error types and their handling (p. 3):
  - incomplete name (missing prefix such as colour or material): completed "with a default value such as white or oak";
  - disallowed property (for example `occupied` on a bed): ignored;
  - illegal material (not in that Minecraft edition): "replaced with oak_planks automatically";
  - wrong naming style (for example "Red Bed"): corrected.
- The supplement prints the Python (pp. 7-8, partly garbled by quote characters in the conversion). It maps bare names to defaults (`door` to `oak_door`, `bed` to `white_bed`, `planks` to `oak_planks`, `carpet` to `white_carpet`, `stairs` to `oak_stairs`, `glass_panes` to `glass_pane`, `iron_ingot` to `iron_block`). If a placement raises an exception it retries with `oak_planks`, and if that fails it stops and flags the build as failed. Cuboids are filled with `placeCuboid` and, when `hollow` is true, the inside is cleared with air. In the printed code `material.replace(' ', '_')` is not assigned back, so it appears to have no effect; this is an observation from the conversion, not something the paper discusses.
- The main text does not call the repairer or GDPC "deterministic"; that is read off the described rules and the code.

### Evaluation
- Stated focus: "the primary focus of our experiment is to investigate the ability of LLMs to accurately generate this interlayer" (p. 3). No other part of the pipeline is evaluated.
- Criterion (Algorithm 1, p. 3): "A regular building should be fully sealed except for the door and include all specified blocks in the prompt" (p. 3). Two machine checks run on the placed world, read through the editor, after flood-fill:
  - **C, completeness**: a connected main structure exists (blocks must form corner, edge or plane connections; stray blocks are discarded);
  - **S, "satisfaction"**: every material named in the prompt appears among the blocks. This is a presence check on materials, not a judgement of how well a building matches the request.
- Setup: GPT-3.5 and GPT-4 ("chosen for their superior logical processing and the supportive OpenAI API"); two prompt settings, raw ("A simple raw user input is like 'A wooden house with windows'") and refined; **each evaluated 50 times** (p. 3). The text says the raw input "is like" that sentence; the supplement's examples all use it, so a single prompt seems to be the test, but the paper does not say so outright. It is also unclear whether the refined description was regenerated for each of the 50 runs, and (supplement p. 6) the refinement is shown being done by GPT-4 even though the GPT-3.5 runs are also reported; the main text does not say which model refined for the GPT-3.5 rows. No temperature or other settings are given.
- Whether the repair step was on during these 50-run counts is not stated, and there is no run with repair switched off.
- Results, Table I (p. 3), proportions out of 50 runs:

| Model | Prompt | C | S | not C, not S | C, not S | not C, S | C and S |
|---|---|---|---|---|---|---|---|
| GPT-3.5 | Raw | 0.66 | 0.08 | 0.34 | 0.58 | 0.00 | 0.08 |
| GPT-3.5 | Refined | 0.80 | 0.28 | 0.20 | 0.58 | 0.00 | 0.22 |
| GPT-4 | Raw | 0.80 | 0.12 | 0.20 | 0.68 | 0.00 | 0.12 |
| GPT-4 | Refined | 0.82 | 0.48 | 0.08 | 0.44 | 0.10 | 0.38 |

  The rows are internally consistent (checked: C = C-not-S + C-and-S). The paper's reading: refinement raises C and S for both models; "the ratio of generated buildings that satisfy both constraints increases from 0.08 to 0.22 by GPT-3.5 and from 0.12 to 0.38 by GPT-4" (p. 3); GPT-4 beats GPT-3.5; completeness shows "diminishing returns" (p. 4) because 80 % of GPT-4's raw outputs are already complete. Even the best cell has 38 % of buildings meeting both checks. No significance tests or intervals are given.
- **Did a person judge the buildings? No.** The scores are algorithmic. Screenshots (Figs. 2-13) are shown for each outcome class and for four simple prompts and four Minecraft-wiki prompts (pillbox, snowhouse, nest, tower), with no rating, user study or participant. The wiki-derived prompts were run without refinement (supplement, E) and have no numbers.
- The abstract's phrase "meeting the specified requirements of human users" rests on the material-presence check and on the example screenshots, not on any human assessment.

## Does it separate deciding from carrying out, or name a third party?
- **Not as a stated idea.** The paper does not discuss who decides versus who executes, and does not use words such as "decider", "executor" or "third party".
- **The structure is there, unlabelled:** the model produces a description of what to build and where, in the interlayer; separate code "corrected using a repairer" (p. 2) and "decodes the generated building in Minecraft" (p. 2) through GDPC (p. 3). Quote and place: "discrepancies in this interlayer are corrected using a repairer. Finally, T2BM decodes the generated building in Minecraft." (p. 2; the two sentences are 18 words together.) The repairer and decoder are rule-based code, neither the person nor the model, but the paper presents them as modules of the model ("T2BM is composed of three core modules, namely input refining, interlayer, and repairing", p. 2) and does not discuss them as an actor.
- The person's role is the short prompt, with the optional edit of the interlayer (p. 2). The paper does not frame that as the person deciding any part of the building.
- A history text may say the paper has such a pipeline; it may not say the authors argue for a division of responsibility.

## What it does not claim
- **Scope is a single building**, mainly houses and a few wiki structures. No layouts, terrain, colour schemes, spawns or objectives, no PvP map, no whole-board generation, no playability test in play. The authors position it against GDMC settlement generation (p. 1) but test nothing at that scale.
- "Complete" means a connected main structure was found by flood-fill (the text states the aim as "fully sealed except for the door", but Algorithm 1 as printed tests connectivity), and "satisfaction" means named materials present. Neither means correct, attractive or what the person wanted.
- No comparison with a non-LLM generator, and no ablation of the repairer, so the paper does not show that the repair step or the interlayer causes the results.
- Only GPT-3.5 and GPT-4, 50 runs each, apparently one prompt. Stated limits are few; the future-work line is "we will integrate repairing to prompt guidelines and expand T2BM to other game environments" (p. 4).
- It says LLMs "hold significant potential" (p. 1). It does not say LLMs can replace builders or map makers.
- Related-work claims are the authors' own: that 3D generation with LLMs "is rarely explored" (p. 1) and that Dreamcraft left functional blocks and indoor scenes "not addressed" (p. 1). Do not repeat them as established fact.
- Code and supplementary material are said to be at a GitHub repository (footnote 4, p. 3); not checked.

## Candidate sentences for a history text
1. "In 2024 a language model was asked to write a building as JSON, and a separate rule-based step repaired the block names and placed it in Minecraft." (pp. 2-3; 28 words.)
2. "With GPT-4, expanding the prompt first raised buildings that were complete and used the requested materials from 12 to 38 percent of 50 runs." (Table I, p. 3; 25 words; both are machine checks.)
3. "The authors judged their Minecraft buildings by automated checks for connectedness and requested materials, and reported no human rating." (Sec. III-A, p. 3; 20 words.)
