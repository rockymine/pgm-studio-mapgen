# 26 — Literature on dividing work between a person and a machine

A note for chapter 14 and its figure ("Who decided what"), written 30 November 2026. rockymine pointed out that the
literature on human creativity and on human–AI collaboration also thinks in dimensions. Seven sources were checked by
web search on that day. **What was checked is that each exists as cited, and what its abstract or the catalogues say
it proposes.** Two of them were then read in full the same day, and chapter 14 of `HISTORY.md` and of the story
cites them and Parasuraman, Sheridan and Wickens.

**Two full texts were read on 30 November 2026; Parasuraman, Sheridan and Wickens was not.** Liapis, Smith and Shaker
was read whole, all twenty pages, from `https://www.pcgbook.com/chapter11.pdf`, the authors' online version of the
book chapter; it carries the book's own page numbers, 195–214, so pages are cited below. Yannakakis, Liapis and
Alexopoulos was read whole, all six pages, from
`https://www.antoniosliapis.com/papers/mixed_initiative_co-creativity.pdf`; that copy carries no page numbers, so
sections are cited. Both were downloaded to the session's scratchpad by the coordinating session, since the hosts did
not resolve from this one. For Parasuraman, Sheridan and Wickens only the abstract was read, as quoted in search
results from the IEEE record; neither full text describes that model.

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

## How the matrix differs from all of them

**The sources sort a system or a session; the matrix sorts each part of each map.** Parasuraman, Sheridan and Wickens
give stages and levels for a task; the role lists name what the machine is to the person. The matrix of research `12`
keeps both ideas and adds two things the story needs: a third party, the algorithm that fills in from a seed or
defaults and is neither a person nor a model, and the split of a map into seven decisions, so that one map can be a
person's in its idea and a model's in its terrain.

**Chapter 14 cites two sources in the story and three in `HISTORY.md`.** Parasuraman, Sheridan and Wickens carry
"each stage of a task, deciding and carrying out among them, has its own degree of automation", on the abstract
alone. Liapis, Smith and Shaker carry the sliding scale from a person directing to a computer proposing, and the
finding that every generator they surveyed left the person to decide what to make and how. Yannakakis, Liapis and
Alexopoulos appear in `HISTORY.md` alone, for co-creation in which the two parties need not contribute equally.

**A full text of Parasuraman, Sheridan and Wickens should be read before either text claims more about it.** It needs
a library copy through IEEE Xplore.
