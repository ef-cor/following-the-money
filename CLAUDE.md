# Following the money

Case study for the course MPMD2.3 Emerging Technologies and AI. The project tracks global liquidity and how six asset classes grow and move relative to each other from 2008 onward, and its product is an LLM-written briefing that explains what happened and why. The primary thing being demonstrated is this AI-first codebase itself; the analysis is deliberately simple.

Read `knowledge/project-brief.md` before starting any task. The course rules are in `docs/Assessment.txt`.

## Rules that come from the assessment

- **The author must be able to explain every line.** Code they cannot explain counts as not theirs. Write small, plain code: no clever abstractions, no dependency that does one thing a few lines could do. After writing or changing code, say what each new function does and why it exists.
- **Every non-obvious choice needs a reason.** When a choice is made between alternatives, add a decision record in `knowledge/decisions/` using the template in its README. Record who decided. Do not mark a record `accepted` unless the author agreed to it; use `proposed` for your own suggestions.
- **Cite everything not made here.** Every data set, pretrained model, borrowed code or quoted figure goes into the knowledge repo with its source and licence before it is used.
- **Honest results.** Report what was found, including failures and nulls. Never adjust a method after seeing its result without recording that in the log.
- **Declare AI usage.** At the end of each working session, add a row to `knowledge/ai-usage.md`: date, tool, what it was used for.

## Layout

- `docs/` course material from the lecturer. Do not edit.
- `knowledge/` what the project knows: brief, open questions, decisions, AI usage log.
- `knowledge/decisions/` one numbered record per decision.

## Current state

No code yet and no stack chosen. Open questions are in `knowledge/open-questions.md`; move a question out of that file and into a decision record when it is settled.
