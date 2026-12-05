# Following the money

Case study for the course MPMD2.3 Emerging Technologies and AI. The project tracks global liquidity and how six asset classes grow and move relative to each other from 2008 onward, and its product is an LLM-written briefing that explains what happened and why. The primary thing being demonstrated is this AI-first codebase itself; the analysis is deliberately simple.

Read `knowledge/project-brief.md` before starting any task. The course rules are in `docs/Assessment.txt`.

## Rules that come from the assessment

- **The author reads the code, with the briefs as a guide, and must be able to answer questions about it (decision 0015).** The Q&A can ask about any code: why a function exists, what a parameter does, what happens if it changes. Explain exactly those three things for what you write. Write small, plain code: no clever abstractions, no dependency that does one thing a few lines could do.
- **No work is done until it has passed the verification pipeline (decision 0013):** a brief, an independent review, the machine checks, and the attention list. Never report work as verified on your own word: say what was checked, by what, and what was not checked.
- **Every non-obvious choice needs a reason.** When a choice is made between alternatives, add a decision record in `knowledge/decisions/` using the template in its README. Record who decided. Do not mark a record `accepted` unless the author agreed to it; use `proposed` for your own suggestions.
- **Cite everything not made here.** Every data set, pretrained model, borrowed code or quoted figure goes into the knowledge repo with its source and licence before it is used.
- **Honest results.** Report what was found, including failures and nulls. Never adjust a method after seeing its result without recording that in the log.
- **Declare AI usage, and keep the log current.** `knowledge/ai-usage.md` has one row per session: date, tool with model, what it was used for. Add or extend this session's row before each commit and at the end of the session, so the log keeps up with the work.

## Procedures

Each of these has a skill that holds the steps. Use the skill; do not improvise the procedure.

- A choice was made, accepted or rejected: `decision`. If the new record makes a statement in an older record untrue, leave the older record alone and put the difference on the attention list for the author to decide (decision 0021).
- Something external is about to be used (data, model, library, borrowed code): `add-source`, before using it.
- A run whose outcome will be reported as a finding: `experiment`. Write the expectation before running.
- A piece of work is finished: `brief`. It covers the brief, the review by the `code-reviewer` subagent (and `analysis-reviewer` for analysis code), and the attention list. Do this before committing. The reviewers run on a fixed model and effort (decision 0019); do not pass a model or effort when starting them.
- Something needs the author (a proposed decision, an unfixed finding, an unverified claim, uncommitted work, anything costly or hard to undo): add it to `author/attention.md`. Everything the author needs to look at goes there, even when it is also said in the chat. Never remove an item the author has not answered.
- Committing: nothing in `author/` is ever committed (decision 0017). It holds what is written for the author to read: the briefs and the attention list. The project must run, pass its tests in continuous integration and be ready to hand in without that folder, so anything those depend on lives elsewhere and is committed. Search tools skip `author/` because git ignores it; name the folder explicitly to search it.
- Before each commit, and at the end of a working session: `log-session`.

## Commands

- `uv run pytest -q` runs the tests.
- `uv run ruff check .` and `uv run ruff format .` lint and format. `uv run mypy` checks types in strict mode, so every function needs type annotations. A hook already runs all three on every Python file you edit, and reports back what it could not fix. It fixes formatting and simple lint faults silently. It never deletes an unused import; it reports it, so remove the import yourself if it is not needed.
- `uv add <package>` adds a dependency; register it with `add-source` first.
- Commit your own work without asking once you are confident it should be committed (decision 0023): it has passed the verification pipeline, it does not depend on an answer the author has not given yet (a `proposed` record can be committed as a proposal), and the AI usage row is up to date. One commit per piece of work, with a message saying what and why. If you are not confident, leave it uncommitted and say why on `author/attention.md`. Never commit `author/`. Do not push, amend or rewrite history unless the author asks for that particular step. A Stop hook reminds you when there are uncommitted changes and the last commit is more than an hour old. It measures time since the last commit, not since the changes, so leftover work is not flagged while other commits keep happening.

## Layout

- `docs/` course material from the lecturer. Edits are blocked.
- `knowledge/` what the project knows: project brief, open questions, decisions, sources, experiment log, AI usage log.
- `author/` not committed, so it may be missing on a fresh copy. `author/briefs/` holds one brief per finished piece of work; `author/attention.md` is the list of what needs the author.
- `knowledge/decisions/` one numbered record per decision. The README there is the index.
- `tests/` tests. `test_knowledge.py` checks that the decision index matches the records. `test_author_notes.py` checks the attention list against the records and briefs, and is skipped when `author/` is missing. `test_hooks.py` runs the two hook scripts.
- `.claude/` agent tooling: settings with hooks and permissions, skills, subagents. Decisions 0011, 0013, 0016, 0019 and 0023 say what each piece is for.
- `.github/workflows/ci.yml` lint, format check, type check and tests on every push and pull request.

## Current state

As of 2026-12-05: the knowledge repo, the agent tooling and the verification pipeline are in place and committed. There is no analysis or product code yet.

At the start of a session, read `knowledge/project-brief.md`, `knowledge/open-questions.md` and, if it exists, `author/attention.md`.

Next piece of work: the data dictionary. For liquidity and for each of the six asset classes, find which free data series exist and how far back each goes, and register every one with the `add-source` skill. This prepares open questions 2 and 3.

Open questions are in `knowledge/open-questions.md`; move a question out of that file and into a decision record when it is settled. Only the author settles them. If a task depends on an open question, propose an answer as a decision record with status `proposed` and ask; do not build on your own answer.
