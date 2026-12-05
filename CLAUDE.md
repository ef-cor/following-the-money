# Following the money

Case study for the course MPMD2.3 Emerging Technologies and AI. The project tracks global liquidity and how six asset classes grow and move relative to each other from 2008 onward, and its product is an LLM-written briefing that explains what happened and why. The primary thing being demonstrated is this AI-first codebase itself; the analysis is deliberately simple.

Read `knowledge/project-brief.md` before starting any task. The course rules are in `docs/Assessment.txt`.

## Rules that come from the assessment

- **The author reads the code, with the briefs as a guide, and must be able to answer questions about it (decision 0015).** The Q&A can ask about any code: why a function exists, what a parameter does, what happens if it changes. Explain exactly those three things for what you write. Write small, plain code: no clever abstractions, no dependency that does one thing a few lines could do.
- **No work is done until it has passed the verification pipeline (decision 0013):** a brief, an independent review, the machine checks, and the attention list. Never report work as verified on your own word: say what was checked, by what, and what was not checked.
- **Every non-obvious choice needs a reason.** When a choice is made between alternatives, add a decision record in `knowledge/decisions/` using the template in its README. Record who decided. Do not mark a record `accepted` unless the author agreed to it; use `proposed` for your own suggestions.
- **Cite everything not made here.** Every data set, pretrained model, borrowed code or quoted figure goes into the knowledge repo with its source and licence before it is used.
- **Honest results.** Report what was found, including failures and nulls. Never adjust a method after seeing its result without recording that in the log.
- **Declare AI usage.** At the end of each working session, add a row to `knowledge/ai-usage.md`: date, tool, what it was used for.

## Procedures

Each of these has a skill that holds the steps. Use the skill; do not improvise the procedure.

- A choice was made, accepted or rejected: `decision`.
- Something external is about to be used (data, model, library, borrowed code): `add-source`, before using it.
- A run whose outcome will be reported as a finding: `experiment`. Write the expectation before running.
- A piece of work is finished: `brief`. It covers the brief, the review by the `code-reviewer` subagent (and `analysis-reviewer` for analysis code), and the attention list. Do this before proposing a commit.
- Something needs the author (a proposed decision, an unfixed finding, an unverified claim, anything costly or hard to undo): add it to `knowledge/attention.md`. Never remove an item the author has not answered.
- End of a working session: `log-session`.

## Commands

- `uv run pytest -q` runs the tests.
- `uv run ruff check .` and `uv run ruff format .` lint and format. `uv run mypy` checks types in strict mode, so every function needs type annotations. A hook already runs all three on every Python file you edit, and reports back what it could not fix. It fixes formatting and simple lint faults silently. It never deletes an unused import; it reports it, so remove the import yourself if it is not needed.
- `uv add <package>` adds a dependency; register it with `add-source` first.
- A Stop hook tells you when there are uncommitted changes and the last commit is more than an hour old. Then propose commits (which files belong together, a message for each); commit only when the author says so (decision 0014).

## Layout

- `docs/` course material from the lecturer. Edits are blocked.
- `knowledge/` what the project knows: project brief, open questions, decisions, sources, experiment log, AI usage log.
- `knowledge/briefs/` one brief per finished piece of work. `knowledge/attention.md` is the list of what needs the author.
- `knowledge/decisions/` one numbered record per decision. The README there is the index.
- `tests/` tests. `test_knowledge.py` checks that the decision index and the attention list match the records and briefs. `test_hooks.py` runs the two hook scripts.
- `.claude/` agent tooling: settings with hooks and permissions, skills, subagents. Decisions 0011, 0013, 0014 and 0016 say what each piece is for.
- `.github/workflows/ci.yml` lint, format check, type check and tests on every push and pull request.

## Current state

Tooling and the verification pipeline are set up; there is no analysis code yet. Open questions are in `knowledge/open-questions.md`; move a question out of that file and into a decision record when it is settled.
