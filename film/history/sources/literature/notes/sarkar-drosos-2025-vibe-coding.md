# Sarkar and Drosos, "Vibe coding: programming through conversation with artificial intelligence" (arXiv 2506.23253)

Page numbers below are the paper's own page numbers (1-32), taken from the page-number lines in the text conversion; section numbers are the paper's. Quotes are exact from the text conversion.

## Citation as the paper states it
- Authors, in order: Advait Sarkar (University of Cambridge and University College London) and Ian Drosos (Microsoft Research).
- Title: "Vibe coding: programming through conversation with artificial intelligence"
- Venue as the paper prints it (top of p.1): "Proceedings of the 36th Annual Conference of the Psychology of Programming Interest Group (PPIG 2025)", month Sep, year 2025. The given BibTeX key is `sarkar2025vibecoding`.
- Preprint: arXiv:2506.23253v2 [cs.HC], 3 Oct 2025.
- **No DOI is printed in the paper.** The Huang et al. reference list gives an arXiv-style DOI (10.48550/arXiv.2506.23253), but that is a third-party rendering, not the paper's own.

## What was read
The whole text file (1718 lines), pages 1-32. Read in full: abstract, sections 1-5 (pp.1-25), and the framework in Appendix B (pp.31-32). Skimmed: the reference list (pp.25-27) and Appendix A, the 35-row video sources table (pp.27-30), of which I checked only the rows for the five analysed videos. The two-column abstract and Table 1 on p.1 came through readable. One garbled phrase: section 3.2.2 (p.7) reads "AI contributes to shaping final by filling implementation gaps", where a word such as "intent" appears to have been dropped. I did not view the PDF for it.

## Definitions
- **Vibe coding, abstract (p.1):** "an emerging programming paradigm where developers primarily write code by interacting with code-generating large language models rather than writing code directly". The quote I use is the clause "developers primarily write code by interacting with code-generating large language models rather than writing code directly".
- **Operational criterion for the study (1, p.2):** the only inclusion test is that "the programmer self-describes their activity as vibe coding". The authors expressly decline to apply their own norm of what counts.
- **Origin (1, pp.1-2):** the Karpathy post, which the authors call the "Karpathy canon", quoted as including "I don't read the diffs anymore" and "forget that the code even exists". The authors read its core ideal as "disengagement from directly working with code".
- **Authors' reading of the observed practice (3.9.1, p.18):** "a programming approach characterised by conversational, iterative interaction with AI tools, where the model handles significant portions of the coding work". Then: "it is not entirely hands-off". They say it involves "significant delegation of code creation and modification to AI systems" and sits higher on the AI-reliance spectrum than earlier assistants. They also say the definition is "evolving and personal" (p.19).
- **Agentic (footnote 1, p.2):** "no consensus on the definition of the term "agentic" or "agent" in this context", a "primarily commercial term". They use it for tools that "can typically take a greater range of programmatic actions on the user's content", such as multi-file edits and terminal commands.
- **Material disengagement (1, p.2; 4.3, p.21):** the programmer "deliberately disengages from working in the material substrate" (code) and orchestrates its production through an AI. The authors say this is only a first glimpse "if the Karpathy canon is taken at face value".

## Method and numbers
- **Video-based framework analysis**, not observation of live participants and not a survey. Source: think-aloud vibe coding videos from YouTube and Twitch, searched 17 March to 2 April 2025 with the terms "vibe coding" and "vibe coding session".
- **Funnel (2.3, pp.4-5):** a longlist of 35 videos (35 h 46 min). Four were watched in full to build the framework and inclusion criteria. Only 6 met all four criteria (end-to-end workflow, no heavy edits, rich think-aloud, enough realism or seriousness). One was withdrawn. **Final: 5 videos, 8 h 27 min 19 s** (the "approximately 8.5 hours").
- **Two of the five (YT22a and YT22b) are two parts of one project by one developer**, so the analysis covers **four creators / projects**: YT15 (animated diagram, Cursor), TW1 (Twitch stream adding features to an existing, deployed gaming website; its creator mentions a "150 thousand lines" codebase), YT21 (a chat-with-your-codebase app, Cursor) and YT22 (a web app for international students' job applications, Cursor and plan-generating tools). Videos checked in Appendix A were published 6 Feb to 21 Mar 2025.
- **Analysis:** framework analysis with 9 categories and 20 subcategories (Table 1 and Appendix B). Two researchers split the data and each analysed one half, taking notes and transcript excerpts. There are no inter-rater statistics and no counts of events. Findings are illustrative cases.

## Findings on who decides and who carries out

**Intent starts with the person (3.2.1, p.7).**
- "In most cases, creators formulated objectives before engaging with AI tools". YT15 had the diagram's structure planned, YT21 had decomposed the goal into steps, and YT22 had fixed the stack, authentication method and monetisation before coding.

**Intent keeps changing through the dialogue (3.2.2, pp.7-8).**
- Ideas "expanded beyond their initial vision" in all videos, driven by dissatisfaction with output and new ideas while evaluating it.
- The model's output also steers. They call this "context momentum" (p.8): early model interpretations the user accepted shaped later output, which makes an accepted-but-not-quite-intended output a later cost.
- The person still curates. In YT22 the creator "decides to remove unwanted AI-generated features" that did not fit the intended design (3.7.1, p.15).

**The loop (3.3.1, p.9).** Seven steps: formulate a goal; prompt; review the code; accept or reject; test in the application; identify bugs or improvements; refine the prompt or move to manual work. The person formulates and judges, and the model generates.

**Division of labour, in the authors' words (4.1, p.20).** The authors contrast vibe coding with earlier AI-assisted work: "the human diagnoses and plans, and AI executes the fix". This is the closest sentence in either paper to the chapter's "the person decided, the model carried out". It describes debugging specifically, and the authors add that sometimes raw error messages are simply pasted to the model for repair.

**Review and checking (3.5.1, p.13; 3.8.1, p.17).**
- Code reading is fast and impressionistic: "impressionistic scanning rather than a linear read". Programmers judge diffs by the size and shape of the red and green highlights. In one instance a programmer accepted a large set of diffs within two seconds.
- "Frequent (albeit lightweight) code review was observed across all participants." They connect review to "maintaining agency, authorial ownership, and trust" (p.17).
- YT21: "I like to review the changes because it helps me remain in control to some extent" (p.17). YT22: "AI is just a tool", set "in explicit contrast to delegation of responsibility" (p.18).
- TW1: a viewer objected that "code review is not vibe coding" (p.18).
- The one hands-off creator is YT15, who said they were "not going to try and fix it on his own", citing the Karpathy canon, and deliberately re-prompted rather than debug (3.7.3, p.17). YT15 also said they did not feel they had the skills to make the diagram themselves (3.1.2, p.6).

**Expertise (3.7, pp.15-16; abstract).**
- Abstract: "vibe coding does not eliminate the need for programming expertise but rather redistributes it" toward context management, rapid code evaluation and decisions about when to go manual.
- 3.7.1, p.16: "expertise is not replaced but rather redirected: from writing code directly to evaluating, guiding, and refining AI-generated solutions". Also: "The expert assumes more the role of director, reviewer, and editor than a line-by-line author".
- 3.7.2, p.16: "all the videos we studied featured programmers clearly in possession of expertise in software development". The authors add two further kinds of expertise: AI literacy and product vision.
- TW1 speculated that "the average vibe coder might not be able to fix that" without such expertise (3.8.1, p.18). This is a streamer's speculation, not a finding.
- "Ambient competence" (3.7.2, p.16): the authors "speculate" that programmers come to feel "capable of tackling tasks they wouldn't have considered before". That could shift the locus of agency toward "their perceived ability to prompt and guide a model". It is flagged as speculation and is not tested.

**Where the person takes over (3.7.3, pp.16-17).** The person goes manual for small edits where prompting costs more than doing, for near-miss output that needs polish, and for debugging with browser tools and hypotheses. Examples include editing environment files by hand and making design cuts such as dropping URL upload in favour of text input, which the authors call "a conscious design decision". Individual differences are large.

**Conclusion (5, p.25).** "strategic delegation of code generation to AI while maintaining human oversight through rapid evaluation and targeted intervention". On trust: "granular, dynamic, and contingent, developed through iterative verification, and not blanket acceptance."

## What it does not claim
- **Authors' stated limits (4.5, pp.24-25).**
  - It is "unquestionably quite a small corpus" (about 35 hours, 8.5 analysed), from the first weeks after the Karpathy post.
  - It is "a temporally contingent snapshot" and "preliminary" (1, p.3).
  - The creators performed for an audience, "which is not a property likely to hold for most vibe coding" (3.9.2, p.19). The authors show impression management and narrative shortcuts, for example "I could test this API, but let's just wing it" (p.19), and say creators work to show they are "in control" (4.4, p.24).
  - Selection is by self-label, so it may miss unlabelled practice (1, p.2).
- **No non-programmers.** "none of the selected videos depicted non-expert end-users (in particular, non-programmers)" (4.5, p.25). The authors call expertise "essential for successful vibe coding" but add "we can only claim that this is true insofar as the vibe coder is in possession of said expertise". They propose that what non-experts do might be "an altogether different activity".
- **Who the subjects are.** Self-described vibe coders who stream or publish videos, with real software skill, working on projects ranging from a diagram to a startup MVP. YT15's creator is partly hobbyist-like (a diagram they felt unable to draw themselves) but is still counted as an expert. The paper does not classify participants as professional or hobbyist, gives no employment data, and does not describe long-running solo builds. It cannot be cited for what a single hobbyist author does over a year.
- **Careless-citation traps.**
  - Do not cite it as showing that vibe coders never read code. It shows lightweight but frequent review in all four creators, with one explicit exception in intent (YT15 avoided manual debugging).
  - Do not cite "programmers decide, models execute" as a measured split. It is an interpretive sentence about debugging (p.20), and the paper also stresses that the model shapes intent through "context momentum".
  - There are no counts or proportions of decisions, only illustrative cases from four creators.
  - It is not "agentic coding" research in general. It studies practice labelled "vibe coding" (the paper notes it may include non-agentic tools in principle).
  - The "ambient competence" and "shifting locus of agency" passage is speculation.
  - The ideas in 4.2 (a "gestalt theory of vibe") and 4.3 (material engagement theory) are theory the authors propose, not results.

## Candidate sentences
1. "Sarkar and Drosos, studying about eight and a half hours of streamed sessions from early 2025, found that vibe coding redirects programming expertise rather than removing it." (Abstract, p.1; 3.7.1, p.16)
2. "They describe a division in which the human diagnoses and plans and the AI executes the fix, with programmers reviewing changes to stay in control." (4.1, p.20; 3.8.1, p.17)
3. "The sessions came from four self-described vibe coders with software skills who were performing for an audience, so the authors treat the results as a preliminary snapshot." (2.3, p.5; 3.9.2, p.19; 4.5, pp.24-25)
