# 26 — Literature on dividing work between a person and a machine

A note for chapter 14 and its figure ("Who decided what"), written 30 November 2026. rockymine pointed out that the
literature on human creativity and on human–AI collaboration also thinks in dimensions. Seven sources were checked by
web search on that day. **What was checked is that each exists as cited, and what its abstract or the catalogues say
it proposes.** Two of them were then read in full the same day, and chapter 14 of `HISTORY.md` and of the story
cites them, Parasuraman, Sheridan and Wickens, and the recent works below.

**Eight recent works, from 2024 and 2025, were read in full the same day.** rockymine asked why nothing from this year
or last was cited, and a new search found them. Each was downloaded from arXiv, read whole by one of four readers, and
written up in an extraction note with pages, quotes and limits; the notes and the list of what was read, with versions,
are in `../sources/literature/`. Every quote below was checked against the paper's text before it was used.

**Two earlier full texts were read on 30 November 2026; Parasuraman, Sheridan and Wickens was not.** Liapis, Smith and
Shaker was read whole, all twenty pages, from `https://www.pcgbook.com/chapter11.pdf`, the authors' online version of
the book chapter; it carries the book's own page numbers, 195–214, so pages are cited below. Yannakakis, Liapis and
Alexopoulos was read whole, all eight pages, §1 to §10 with the references, from
`https://www.antoniosliapis.com/papers/mixed_initiative_co-creativity.pdf`; that copy carries no page numbers, so
sections are cited. Both were downloaded to the session's scratchpad by the coordinating session, since the hosts did
not resolve from this one. For Parasuraman, Sheridan and Wickens only the abstract was read, as quoted in search results
from the IEEE record; neither full text describes that model.

**Parasuraman, Sheridan and Wickens, from the abstract.** Automation can be applied to four types of function, built
on a four-stage model of human information processing (acquisition, analysis, decision, action), and within each type
across a continuum of levels "from fully manual to fully automatic". The stage names are given in paraphrase, since
the search did not return the abstract's exact wording for them.

**Liapis, Smith and Shaker describe a scale, not only a taxonomy.** §11.1 (p. 195): mixed-initiative generators
"require human input in order to be of any use", and "there is a sliding scale on the type and impact of each of
these creators' initiative", from a novelist in a text editor, where the person has most of the initiative, to the
map generator of *Civilization V*, where the user only states desired properties; the chapter deals with the cases
between. §11.1 (p. 196, Fig. 11.1): two types, computer-aided design, where "humans have the idea, the computer
supports their creative process", and interactive evolution, where "the computer creates content, humans guide it".
§11.5 (p. 212) calls these the two ends of the scale: in computer-aided design "the human directs the creative process
and the computer performs tasks when asked to"; in interactive evolution the computer proposes and "the user is purely
reactive".

**Liapis, Smith and Shaker also split initiative into parts, and find the deciding parts always left to the person.**
§11.2.1 (p. 198), after Novick and Sutton: task initiative is deciding what problem is to be solved, speaker
initiative is deciding when each party acts, outcome initiative is deciding how the problem is solved. Most
mixed-initiative generators deal only in speaker initiative, and "all explicitly give the human designer sole
responsibility for determining what the topic of the design conversation will be and how to solve the problem"; all
"have prioritized human control". §11.2.2 (p. 199): "in general, the computer is never allowed to override a decision
made by the human." This is the closest the literature read comes to the matrix: task and outcome initiative are
"who decided", and in this story a model sometimes held them.

**Yannakakis, Liapis and Alexopoulos define co-creation by initiative, and allow it unequal.** §1: mixed-initiative
co-creation is "the task of creating artifacts via the interaction of a human initiative and a computational
initiative", both "proactively making contributions", "although the two initiatives do not need to contribute to the
same degree". The same section lays out the two ends of a scale: level editors, where "human initiative is the sole
driver", and generators that limit the person to choosing parameters before the process starts, where "there is no
actual co-creation".

**What Yannakakis, Liapis and Alexopoulos claim is about creativity, and what they test is small.** The hypothesis
(§1) is that such a tool "fosters" the designer's creativity, read as lateral thinking and diagrammatic reasoning
(§2); the study "focuses on and evaluates the human initiative". The test (§6) gave Sentient Sketchbook, which shows a
designer up to twelve playable variations of their strategy-map sketch (§5), to five game-industry designers known to
the authors for about a week. Suggestions were used in 15 of 24 sessions (§6.1); in seven sessions on 8 × 8 maps, 4 of
the 6 suggestions taken were tagged by two or more other designers as moments that changed the design, out of 28 such
moments on 134 steps (§6.2.3). The claim is that the tool "can foster aspects of diagrammatic lateral thinking" (§1),
on that sample.

**A correction first.** In the chat of 30 November the second source was named from memory as "Yannakakis, Liapis and
Alcorta". The third author is Constantine Alexopoulos.

## The two sources named first

| Source | What it proposes (Parasuraman from the abstract, Yannakakis from the full text) | What it lends the figure |
|---|---|---|
| Parasuraman, R., Sheridan, T. B. and Wickens, C. D. (2000). A model for types and levels of human interaction with automation. *IEEE Transactions on Systems, Man, and Cybernetics, Part A: Systems and Humans*, 30(3), 286–297. doi:10.1109/3468.844354 | Automation is not one dial. A task has four stages (acquisition, analysis, decision, action; the abstract's exact names unconfirmed), and each can be automated to its own level, on a continuum "from fully manual to fully automatic". Abstract only. | The matrix's two axes of a cell: deciding and carrying out are different stages and can sit with different parties. "The studio carries out almost everything and decides nothing" is a statement of this kind. |
| Yannakakis, G. N., Liapis, A. and Alexopoulos, C. (2014). Mixed-initiative co-creativity. *Proceedings of the 9th International Conference on the Foundations of Digital Games (FDG 2014)*. | A person and a computational creator make game content together, each contributing proactively, though not necessarily to the same degree (§1); the paper ties this to theories of lateral thinking and diagrammatic reasoning (§2), proposes measuring a tool by how much and how well its suggestions are used (§4), and evaluates Sentient Sketchbook with five designers, whose sessions used suggestions in 15 of 24 cases (§6.1). | The middle rows of the matrix, where a model proposes and a person rules, or a person draws and an algorithm fills in: neither party works alone. |

## Five more, closer to maps and to roles

| Source | What it proposes | What it lends |
|---|---|---|
| Liapis, A., Smith, G. and Shaker, N. (2016). Mixed-initiative content creation. In Shaker, Togelius and Nelson (eds.), *Procedural Content Generation in Games*, Springer, 195–214. doi:10.1007/978-3-319-42716-4_11 | Generators that "require human input in order to be of any use", on "a sliding scale on the type and impact" of each party's initiative, with computer-aided design (the person directs) and interactive evolution (the computer proposes, the person reacts) at its ends (§11.1, pp. 195–196; §11.5, p. 212); initiative split into task, speaker and outcome parts, with every system so far leaving task and outcome to the person (§11.2.1, p. 198); Tanagra, Sentient Sketchbook and Ropossum as cases (§11.2.4). Full text. | A one-line definition of the ground between "made by hand" and "a model's own tools", and the parts of initiative that the matrix's "who decided" corresponds to. |
| Khaled, R., Nelson, M. J. and Barr, P. (2013). Design metaphors for procedural content generation in games. *CHI 2013*, 1509–1518. | Four ways a designer can relate to a generator: as a tool, a material, a designer, and a domain expert. | Words for the studio's changing part: a tool when rockymine draws in it, a designer when its composer lays out a board. |
| Guzdial, M. and others (2019). Friend, collaborator, student, manager: how design of an AI-driven game level editor affects creators. *CHI 2019*. doi:10.1145/3290605.3300854 | Level designers working turn by turn with an AI in an editor cast it in four roles, and differed in which they wanted. | The closest study to this story's subject: a level editor with a model in it, and the finding that the role is the person's choice. |
| Guzdial, M. and Riedl, M. (2019). An interaction framework for studying co-creative AI. arXiv:1903.09709 (Human-Centered Machine Learning Perspectives workshop, CHI 2019). | Co-creation described as turns between a person and an agent, each turn an action of a named type. | A finer grain than the matrix: its cells "M, then P" are sequences of such turns. |
| Lubart, T. (2005). How can computers be partners in the creative process: classification and commentary on the special issue. *International Journal of Human-Computer Studies*, 63(4), 365–369. | Four parts a computer can play in creative work, later nicknamed nanny, pen-pal, coach and colleague; only the last has the computer contribute ideas. | The oldest of the role lists, and the one later taxonomies extend (for example Lin and others, "An ontology of co-creative AI systems", arXiv:2310.07472, which adds subcontractor, critic and teammate). |

## Eight recent works, 2024 and 2025

**Four of the eight print a peer-reviewed venue and four print none.** He, Houde and Weisz print their
CHI '25 reference with a DOI. Zhang, Wang and Yi print *Proc. ACM Hum.-Comput. Interact.* 9(7), Article CSCW413,
November 2025, with a DOI and "accepted August 2025". Sarkar and Drosos print *Proceedings of the 36th Annual
Conference of the Psychology of Programming Interest Group (PPIG 2025)*. Hu, Huang, Hu and Liu print "This paper has
been accepted by IEEE Conference on Games" on the arXiv copy read.

**The other four print no venue.** Feng, McDonald and Zhang call their paper a "PDF accompaniment to the web
publication by the Knight 1st Amendment Institute": an essay, posted as a preprint. Issak, Rezwana and Harteveld print
no venue, date or DOI. Huang, Reyna, Lerner, Xia and Hempel print none either; their v2 is stamped 18 August 2026.
Gallotta and others print none on their v5 of 9 December 2024.

**Two of them study people at work, and both studied skilled people.** Huang and others observed thirteen developers
with at least three years' professional experience and surveyed ninety-nine, a sample the authors call deliberately
biased towards people positive about AI (§2.4, p. 3). Sarkar and Drosos analysed five videos, about eight and a half
hours from four self-described vibe coders, all "clearly in possession of expertise in software development" (§2.3,
p. 5; §3.7.2, p. 16). Neither describes one hobbyist building a tool over a year.

**He, Houde and Weisz measured opinion, not practice.** Their 155 participants were employees of the authors' company
who use generative AI, rating credit in hypothetical writing scenarios (§3.2, p. 8; §6, p. 22).

| Source | What it proposes (full text) | What it lends the chapter | What it does not say |
|---|---|---|---|
| Zhang, S., Wang, H. and Yi, X. (2025). Exploring Collaboration Patterns and Strategies in Human-AI Co-creation through the Lens of Agency: A Scoping Review of the Top-tier HCI Literature. *Proc. ACM Hum.-Comput. Interact.* 9(7), CSCW413. doi:10.1145/3757594. arXiv:2507.06000v2. | A review of 134 HCI papers. Agency "primarily concerns intentional initiation, while control refers to the operational means of executing those intentions" (§2.2, p. 4). Agency is distributed by locus, "who holds primary decision-making authority", by dynamics, and by granularity, "the level of abstraction or detail at which authority is exercised" (§5.2, pp. 12–13). | The closest published wording to the chapter's deciding against carrying out, and a name, locus, for "who decided". | Its parties are human and AI; "routine automation without creative contribution" is outside its scope (§2.3, p. 5). Granularity is a level of detail, not a part of the work; its unit is a system. Games are not among its domains. |
| Issak, A., Rezwana, J. and Harteveld, C. MOSAAIC. arXiv:2505.11481 (preprint, no venue printed). | Control, "the power to determine, initiate, and direct the process of co-creation", has three dimensions, autonomy, initiative and authority, each from full human to full AI (abstract, p. 1; pp. 3–5). Authority is "the extent of decision-making or directing power" (p. 5). Six systems are coded from their papers (Table 1, p. 7). | Deciding as a dimension of its own, apart from who starts and who chooses an action. | Each system gets one value per dimension; phases of one work are mentioned in passing (p. 6) and not coded. No party between human and AI. |
| Feng, K. J. K., McDonald, D. W. and Zhang, A. X. (2025). Levels of Autonomy for AI Agents. arXiv:2506.12469v2 (essay, preprint). | Five levels of an agent's autonomy, named by the user's role: operator, collaborator, consultant, approver, observer (abstract, p. 1). At the lowest, "User directs and makes decisions, agent acts" (Fig. 1, p. 1); at the highest the agent makes "all decisions on their own" (§3.5, p. 8). Autonomy is "a deliberate design decision, separate from its capability". | The recent counterpart to Parasuraman's levels, with the lowest level stating the chapter's split in five words. | Its unit is an agent in a setting, not the parts of a product. Tools are instruments the agent calls, not deciders (§2, p. 3). Nothing was tested; the levels are argued with a hypothetical agent. |
| Gallotta, R., Todd, G., Zammit, M., Earle, S., Liapis, A., Togelius, J. and Yannakakis, G. N. (2024). Large Language Models and Games: A Survey and Roadmap. arXiv:2402.18659v5 (preprint). | Nine roles for a language model in games, among them "a designer for the game (replacing or assisting a human designer)" (§3, p. 2): the automated designer (§3.8, p. 8) and the design assistant, where "the designer remains in control" (§3.9, p. 9). Hu and others' Minecraft building work is filed under automated designer (p. 8). | The two ends of the chapter's spectrum, named for games, and a Minecraft example placed at the replacing end. | It divides by who holds control, not by part of the content; it surveys no map with objectives. Its account of Hu and others omits their repair step. |
| He, J., Houde, S. and Weisz, J. D. (2025). Which Contributions Deserve Credit? Perceptions of Attribution in Human-AI Co-Creation. *CHI '25*. doi:10.1145/3706598.3713522. arXiv:2502.18357v1. | People assign authorship credit by the type, amount and initiative of a contribution. Content contributions earned more credit than form contributions (§4.2, p. 10), and "AI was assigned less credit for equivalent contributions" than a human partner (abstract, p. 1). | A parallel to the community's line: credit follows who supplied the content, and a machine's share counts for less. | It measured opinions on hypothetical writing, from employees of one company (§6, p. 22); each contribution was judged in isolation, not as a part of one finished piece. It says nothing about maps or about how a community draws a line. |
| Sarkar, A. and Drosos, I. (2025). Vibe coding: programming through conversation with artificial intelligence. *PPIG 2025*. arXiv:2506.23253v2. | Vibe coding "does not eliminate the need for programming expertise but rather redistributes it" (abstract, p. 1). Creators mostly "formulated objectives before engaging with AI tools" (§3.2.1, p. 7); in debugging, "the human diagnoses and plans, and AI executes the fix" (§4.1, p. 20). | A parallel to the tools of 2025, a person deciding and a model executing. | The model also steers intent ("context momentum", §3.2.2, p. 8). Four creators, all skilled, performing for an audience; no counts of decisions. |
| Huang, R. (L.), Reyna, A., Lerner, S., Xia, H. and Hempel, B. Professional Software Developers Don't Vibe, They Control: AI Agent Use for Coding in 2025. arXiv:2512.14012v2 (preprint). | Experienced developers "carefully control the agents through planning and supervision" and "plan before implementing and validate all agentic outputs" (§1, p. 1). Eleven of thirteen observed controlled the design; all controlled the implementation "at some level" (§3.2, p. 4); no survey respondent called agents suitable for "completely autonomous operation" (§3.3, p. 7). | A second parallel to the tools: design kept, routine and well-specified work delegated, the rest supervised. | Professionals in single 45-minute sessions and a survey biased towards AI enthusiasts (§2.4, p. 3); not a hobbyist, not a year. |
| Hu, S., Huang, Z., Hu, C. and Liu, J. (2024). 3D Building Generation in Minecraft via Large Language Models. IEEE Conference on Games 2024 (accepted). arXiv:2406.08751v1. | T2BM: a model refines a short request and writes the building as JSON; a repairer completes block names "with a default value such as white or oak" and replaces illegal materials with oak planks; GDPC places it (pp. 2–3). Judged by machine checks only (Table I, p. 3). | The nearest published pipeline with a deterministic step after the model, in Minecraft. | The paper treats the repairer as a module of T2BM, not as a party, and does not discuss who decides. One building, no layout, terrain or objectives. |

## How the matrix differs from all of them

**The sources sort a system, an agent, a session or a single contribution; the matrix sorts each part of each map.**
Parasuraman, Sheridan and Wickens give stages and levels for a task; the role lists name what the machine is to the
person; Zhang, Wang and Yi, Issak, Rezwana and Harteveld, and Feng, McDonald and Zhang give each system or agent one
place on each of their dimensions. None of the ten works read in full, nor Parasuraman's abstract, divides one
finished piece into its parts and asks who decided each.

**The nearest any comes to parts is a split of stages or kinds of work.** Huang and others ask who controlled the
design and who the implementation of one task (§3.2, p. 4). He, Houde and Weisz separate content from form, but judge
each contribution in isolation (§6, p. 22). Zhang, Wang and Yi's granularity is the level of detail at which authority
is exercised (§5.2, p. 13). None of these is a finished artefact cut into its decisions.

**All of the works read count two parties, a person and a machine.** Parasuraman's automation and Liapis, Smith and
Shaker's generators are algorithms; the recent works' machine is an AI. None treats a model and a deterministic
algorithm as separate parties to one piece of work. T2BM contains both, a model writing the building and rule-based code
filling in defaults and placing it, but the paper counts the code as a module of the model and does not ask who decided
(pp. 2–3). Zhang, Wang and Yi leave "routine automation" out of scope (§2.3, p. 5).

**So the matrix of research `12` keeps the split of deciding from carrying out and adds two things.** A third party,
the algorithm that fills in from a seed or defaults and is neither a person nor a model, and the split of a map into
seven decisions, so that one map can be a person's in its idea and a model's in its terrain.

**Chapter 14 names five works in the story and eleven in `HISTORY.md`.** The story keeps Parasuraman, Sheridan and
Wickens, on the abstract alone, and Liapis, Smith and Shaker, for the sliding scale and the finding that every
generator they surveyed left the person to decide what to make and how. Zhang, Wang and Yi carry the current wording of
deciding against carrying out. He, Houde and Weisz sit beside the community's line, and Sarkar and Drosos beside the
tools of 2025, each as a parallel with its sample in the sentence. `HISTORY.md` adds Yannakakis, Liapis and
Alexopoulos, Issak, Rezwana and Harteveld, Feng, McDonald and Zhang, Gallotta and others, Huang and others, and T2BM.

**The other five sources of this note are not cited in either text.** Khaled, Nelson and Barr, the two Guzdial papers,
Lubart and Lin and others were checked only by search; they stay here as leads.

**A full text of Parasuraman, Sheridan and Wickens should be read before either text claims more about it.** It needs
a library copy through IEEE Xplore.
