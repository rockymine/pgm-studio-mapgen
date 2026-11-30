# Huang et al., "Professional Software Developers Don't Vibe, They Control" (arXiv 2512.14012)

Page numbers below are the PDF's own pages (1-15), derived from the running headers in the text conversion; section numbers are the paper's. Quotes are exact from the text conversion, checked against PDF pages 1-2.

## Citation as the paper states it
- Authors, in order: Ruanqianqian (Lisa) Huang (Cornell University; footnote: work done at UC San Diego), Avery Reyna (Independent), Sorin Lerner (Cornell University), Haijun Xia (UC San Diego), Brian Hempel (UC San Diego). Huang and Reyna are marked equal contribution.
- Title: "Professional Software Developers Don't Vibe, They Control: AI Agent Use for Coding in 2025"
- Status: arXiv preprint, arXiv:2512.14012v2 [cs.SE], stamped "18 Aug 2026" on the first page. **No venue, conference or journal is printed anywhere in the text or on PDF page 1**, and no DOI is printed. The running header reads "Huang and Reyna et al." The ACM-style layout is not a venue statement.
- Year: the arXiv id (2512) means a first submission in December 2025. The v2 stamp is August 2026 (as printed; I did not verify it elsewhere). The paper cites works dated 2026 (e.g. refs [10], [11], [16], [44], [52]). Cite it as a preprint with the arXiv id and version, and say 2025 or 2026 only after deciding which version is meant.
- Study materials: https://tinyurl.com/devs-using-agents-2025 (p.2).

## What was read
The whole text file (1000 lines): abstract, all sections 1-6, acknowledgments, the full reference list, and the appendix (A.1 recruitment repositories, A.2 survey questions, A.3 prompting quotes, A.4 the full Table A2 of 59 task codes). The appendix is the tail of the 15 pages; I read it but only skimmed A.3 and the Table A2 quotes, because they repeat Table 5 and the body. Two-column layout interleaves in the conversion, so I checked the Table 1 participant table against the PDF (page 2). PDF page 1 was also viewed. Nothing was garbled enough to change a number. The supplement is a separate document and was not read.

## Definitions
- **Vibe coding** (introduction, p.1): "a particular form of agent use that emphasizes "flow and joy" by trusting the AI instead of carefully reviewing the generated code". The authors cite [28] (Karpathy) and [41] (Pimenova et al.) for it. The paper uses vibe coding as a contrast case, not as the thing it defines.
- **Karpathy's wording** (5.3, p.10): developers "fully give in to the vibes, embrace exponentials, and forget that the code even exists". The paper adds that "Definitions of vibe coding vary [10, 41]" and gives its own reading ("in our interpretation") that vibe coders "often" avoid manual review.
- **Agentic coding / agent** (2, pp.1-2): agents are "AI tools integrated into an IDE or a terminal that can manipulate the code directly", which excludes web-based chat interfaces. Agentic capability (1, p.1): models "can now work agenticly, accessing, modifying, and testing whole codebases in autonomous, step-by-step actions".
- **Experienced developer** (2, p.1): at least three years of professional development experience.

## Method and numbers
Two parts, run between August and October 2025 (2, p.2), with institutional review board approval.
- **Field observations, N=13** (1 female, 12 male), recruited through networks (12) and snowball sampling (1). Each had at least 3 years of verifiable professional experience (range 3-25, median 9, sd 6.5). Each session was a 45-minute observation plus a 30-minute semi-structured interview on Zoom, with think-aloud, on a self-selected task, and a $100 gift card. Eight tasks were work projects (five production, three exploratory R&D). The other five were non-work projects. Tools were mostly Cursor (6) and Claude Code (4).
- **Qualitative survey, N=99 analysed.** Invitations went to 4,141 GitHub users found through AI-related repositories, with 249 responses (6%). 104 qualified and 5 suspected AI-generated responses were dropped. Respondents averaged 12.8 years of professional experience (range 3-41, median 10), 97 male, mostly full-stack developers. Top tools were Claude Code (58), GitHub Copilot (53), Cursor (51). The most common recent task was app building (53, Fig. 1a).
- **Analysis:** thematic analysis of both parts, plus secondary analyses of the observed prompts (Tables 3 and 4) and of 189 survey task mentions coded into 89 task codes (Table 5). Survey ratings (Table 2, p.4): modification of agent code 3.0 on a 1-5 scale; suitability 4.7/6; enjoyment 5.1/6.

## Findings on who decides and who carries out

**Headline.**
- Introduction, p.1: "professional developers do not vibe code. Instead, they carefully control the agents through planning and supervision."
- p.1: "they plan before implementing and validate all agentic outputs (RQ2)".
- Abstract: developers "retain their agency in software design and implementation out of insistence on fundamental software quality attributes".

**What the person keeps: design and planning (3.2, p.4).**
- "When creating new features, 11 participants controlled the design". They did it by writing the plan (8), revising an agent draft (2), or asking the agent to polish their plan (1).
- 50 of 99 survey respondents "mentioned driving the architectural requirements and design".
- Reasons given for keeping design: stakeholder requirements and proprietary information (P2, P12).
- Large plans were run in small chunks (p.4): P1's and P2's plans exceeded 70 steps but were never executed more than 6 steps at once; the median was 1.8 steps per prompt. Table 3 (p.5) shows 3 of 13 used plan files.

**What the person keeps: implementation control (3.2, p.4).**
- "Regardless of tasks, all 13 Observations participants controlled the implementation at some level."
- The mode varied. Three participants, all on tasks outside their expertise (P1, P4, P5), "let the agents drive the implementation, not necessarily reviewing the agent-generated code but closely monitored the agents' decisions and program outputs". They rejected dependencies the agent tried to install, and one used a debugger.

**Reading and checking output.**
- Nine participants, all inside their own domain, "carefully reviewed every agentic change" (3.2, p.4). 5.3 (p.11) restates this as "69% (9/13) of observed developers carefully reviewed every change".
- Verification tactics (Table 3, p.5): UI testing, IDE or git diff reading, CLI tests, debugger. Testing "remained manual for UI interactions", databases and remote applications (p.5).
- Survey: S97 would "read every line of code before accepting" (p.5, one respondent).
- Conclusion (6, p.11): "they may not always read agent-generated code, they are careful not to lose control". Read this sentence with the previous bullet: reading every change was common among the experts on familiar ground, not universal.
- Becker et al. (cited, not this study's data): 75% of those developers said they read every line (5.3, p.11).

**What is delegated.**
- Suitable (Table 5, p.6; 3.3, p.7): small, repetitive, scaffolding work and well-defined plans. Counts are suitable:unsuitable responses: scaffolding or boilerplate 25:0, tedious or repetitive 26:0, following well-defined plans 28:2, writing tests 19:2, documentation 20:0.
- Unsuitable: one-shotting code without verification 5:23, business logic or domain-knowledge tasks 2:15, complex tasks 3:16, replacing human expertise or decision making 0:12.
- Takeaway 3a (p.8): agents suit "accelerating straightforward, repetitive, and scaffolding tasks if prompted with well-defined plans".
- Disputed: high-level plans and architecture design at 13:23 (Takeaway 3c, p.8). So "the person decides design" is the majority position but not unanimous. Some respondents embraced "back-and-forth design with an AI".

**Delegation limit, in respondents' words.**
- 3.3, p.7: "no respondent indicated that agents are suitable for completely autonomous operation".
- S83, same place: "I do everything with *assistance* but never let the agent be completely autonomous—I am always reading the output and steering."
- Accountability: S13 reviews because "I am responsible for all code and deliverables" (p.7).

**Collaboration framing (3.4, p.8).** Takeaway 4: developers "enjoy working with agents as source of collaboration—with the human in the loop—rather than delegating work to the agents completely". They preferred "driving the conversation and thinking themselves" when brainstorming with agents.

**Expertise.**
- 3.2, p.5: participants "cited their existing domain expertise as critical for effective agent use" (11 of 13 observed, 65 of 99 surveyed). It was needed to read and debug code and to turn product specs into implementation plans.
- 4.1, p.8: "domain expertise—when available—supersedes vibes to drive the development of quality software". Four stated reasons for not vibing: software engineering principles are hard to implant in agents; work is production software with real stakeholders, "not throwaway weekend projects"; pre-defined requirements in familiar codebases; failures in unfamiliar domains cost a lot of time.
- Counter-case inside the sample: participants working outside their usual domain (P1, P4, P5) still felt "hopeful that agents would empower them to build software in unfamiliar domains" (3.4, p.8), and controlled by monitoring decisions rather than reading code.

## What it does not claim
- **Authors' stated limits (2.4, p.3).**
  - "The survey involved a deliberate selection bias towards people positive towards AI". It is most suited to RQ2 and RQ3 and "perhaps less appropriate for RQ4".
  - The observation sample is small (13), recruited through networks.
  - Gender skew: 12 of 13 and 97 of 99 male.
  - Email scraping from GitHub gives self-selection toward people active on public and AI repositories (6% response rate).
  - Expertise was self-reported or verified by web presence.
  - Each observation was a single 45-minute session, so there is no longitudinal view and no view of the full development cycle.
- **Not a productivity study.** It does not measure speed or quality. It says it is "an open question" whether its participants use agents "to their full potential" (4.3, p.9), and calls for work to "verify that coding agents are measurably helpful for productivity".
- **Time-bound.** It describes "2025-era agents" and warns that tools "have improved since our study", while anticipating that "core findings will persist" (4.2, p.9). Its conclusion: "for complex, production-grade software, it is not the present" (p.11).
- **Who the subjects are.** All are experienced, mostly professional developers, and most work was work or open-source projects with stakeholders. The paper has no hobbyist or solo-builder sample, no non-programmers, and no year-long single-author project. Five of the 13 observations were non-work projects (open-source or personal side projects, 2.1 p.2), so it is not purely corporate. The tasks lasted one session, and the paper says nothing about one person building a large tool over months.
- **Careless-citation traps.**
  - Do not say it shows professionals "never read the code". Three of 13 observed participants did not necessarily review generated code, and the conclusion says they "may not always read" it.
  - Do not say it shows non-professionals cannot vibe. The sentence "as of 2025, non-professionals will likely struggle to produce complex software with pure vibes" (5.3, p.11) is the authors' inference from other studies (Chou et al., Geng et al.), not their data.
  - A survey respondent (S15) says a roughly 2k-line prototype "can even be vibe coded efficiently" (3.3, p.7). The authors do not dispute vibing for throwaway work.
  - "About half the time" modification is the authors' reading of a 1-5 self-report with mean 3.0 (p.4).
  - The survey frequencies (13x, 65x, 0:12 and so on) count mentions in free text, not measured behaviour.
- **Internal inconsistencies in the text.**
  - Section 2.1 (p.2) lists five participants outside their professional domain (P1, P4, P5, P9, P12). Table 1 marks P9 as within expertise, and 3.2 lists P9 among the nine experts reviewing every change.
  - P12 appears under both open-source collaborations and personal side projects in 2.1.
  - Cite domain-expertise counts with care. The "11 of 13" in the expertise bullet does not match the table cleanly.

## Candidate sentences
1. "A 2025 field and survey study of experienced developers found they kept control of design and implementation, planning first and validating what the agent produced." (Abstract and 1, p.1; 3.2, p.4)
2. "In that study no survey respondent called agents suitable for fully autonomous work, and twelve judged them unsuitable for replacing human expertise or decision making." (3.3, p.7; Table 5, p.6)
3. "The authors studied experienced developers in one-off sessions and a survey of AI enthusiasts, so the paper is silent on a single hobbyist building a large tool over a year." (2.4, p.3; 4.3, p.9)
