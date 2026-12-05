# Following the money

Case study for the course MPMD2.3 Emerging Technologies and AI. The project tracks global liquidity and how six asset classes grow and move relative to each other from 2008 onward. At its heart is a model that predicts the flow of money between the asset classes from real-world conditions such as liquidity and how it is distributed (decision 0026). It is built as an AI-first codebase, which the case study also shows.

Read `knowledge/project-brief.md` before starting any task. The course rules are in `docs/Assessment.txt`.

## Rules that come from the assessment

- **The author must be able to answer questions about any code (decision 0027).** The Q&A can ask why a function exists, what a parameter does, what happens if it changes. Write clear code with docstrings that say those things; length is not a goal in itself. At the end of the project, write one walkthrough of the whole codebase that guides the author through it. No brief per piece of work.
- **Check work before calling it done (decision 0027).** The machine checks must pass, and anything the author needs to know goes on the attention list. Never report work as verified on your own word: say what was checked, by what, and what was not checked.
- **Every non-obvious choice needs a reason.** When a choice is made between alternatives, add a decision record in `knowledge/decisions/` using the template in its README. Record who decided. Do not mark a record `accepted` unless the author agreed to it; use `proposed` for your own suggestions.
- **Cite everything not made here.** Every data set, pretrained model, borrowed code or quoted figure goes into the knowledge repo with its source and licence before it is used.
- **Honest results.** Report what was found, including failures and nulls. Never adjust a method after seeing its result without recording that in the log.
- **Declare AI usage, and keep the log current.** `knowledge/ai-usage.md` has one row per session: date, tool with model, what it was used for. Add or extend this session's row before each commit and at the end of the session, so the log keeps up with the work.

## Procedures

Each of these has a skill that holds the steps. Use the skill; do not improvise the procedure.

- A choice was made, accepted or rejected: `decision`. If the new record makes an older one untrue, correct the older record yourself as the skill says; do not ask the author (decision 0030).
- Something external is about to be used (data, model, library, borrowed code): `add-source`, before using it.
- A run whose outcome will be reported as a finding: `experiment`. Write the expectation before running.
- Reviews (decision 0028): before a result the case study will report is recorded, the `analysis-reviewer` subagent checks the code that produced it. The `code-reviewer` subagent runs once at the end, on the whole codebase, together with the walkthrough. The reviewers run on a fixed model and effort (decision 0019); do not pass a model or effort when starting them.
- Something needs the author (a proposed decision, an unfixed finding, an unverified claim, uncommitted work, anything costly or hard to undo): add it as an item to `author/attention.json`, which the author reads on the attention page (decision 0029). Everything the author needs to look at goes there, even when it is also said in the chat. Never remove an item the author has not answered.
- Committing: nothing in `author/` is ever committed (decision 0017). It holds what is written for the author to read: the attention list and, at the end, the walkthrough. The project must run, pass its tests in continuous integration and be ready to hand in without that folder, so anything those depend on lives elsewhere and is committed. Search tools skip `author/` because git ignores it; name the folder explicitly to search it.
- Before each commit, and at the end of a working session: `log-session`.

## Commands

- `uv run pytest -q` runs the tests.
- `uv run ruff check .` and `uv run ruff format .` lint and format. `uv run mypy` checks types in strict mode, so every function needs type annotations. A hook already runs all three on every Python file you edit, and reports back what it could not fix. It fixes formatting and simple lint faults silently. It never deletes an unused import; it reports it, so remove the import yourself if it is not needed.
- `uv add <package>` adds a dependency; register it with `add-source` first.
- `uv run python -m following_money.run` runs the core model's experiment E001 (decision 0035) and writes `results/`. It downloads the data into `data/raw/` the first time; add `--refresh` to download it again.
- `uv run python tools/attention_app.py` starts the attention page at http://127.0.0.1:8765 and opens it in the browser. The author runs it; you only edit `author/attention.json`.
  - An item under `"items"` looks like `{"id": "short-slug", "kind": "action", "title": "...", "body": "Markdown", "options": ["...", "..."], "done": false}`. The kind is `action` (needed now), `later`, `older-record` or `not-verified`. Options are optional; the author can always write a comment. Proposed decisions appear on the page by themselves; do not add them.
  - The author's answers are under `"answers"`, keyed by item id; a decision's id is `decision-NNNN`. A hook passes on new ones with each message from the author. After acting on one, set its `"handled"` to true and add a short `"reply"` saying what you did. Set the item's `"done"` to true when nothing more is needed; if something is still open, leave it false and ask in the reply.
- Commit your own work without asking once you are confident it should be committed (decision 0023): it is finished and the machine checks pass, it does not depend on an answer the author has not given yet (a `proposed` record can be committed as a proposal), and the AI usage row is up to date. One commit per piece of work, with a message saying what and why. If you are not confident, leave it uncommitted and say why on the attention list. Never commit `author/`. Do not push, amend or rewrite history unless the author asks for that particular step. A Stop hook reminds you when there are uncommitted changes and the last commit is more than an hour old. It measures time since the last commit, not since the changes, so leftover work is not flagged while other commits keep happening.

## Layout

- `docs/` course material from the lecturer. Edits are blocked.
- `knowledge/` what the project knows: project brief, open questions, decisions, sources, experiment log, AI usage log.
- `author/` not committed, so it may be missing on a fresh copy. `author/attention.json` holds what needs the author; if it is missing, create it as `{"items": [], "answers": {}}`.
- `tools/attention_app.py` and `tools/attention_page.html` the attention page (decision 0029).
- `following_money/` the core model: `sources.py` downloads and reads the data (decision 0034), `dataset.py` builds monthly returns and liquidity, `model.py` holds the inputs, the ridge regression and the month-by-month test, `evaluate.py` the measures, `run.py` runs E001.
- `data/raw/` downloaded data, not committed (third-party terms). `results/` the model's outputs and measures, committed; no downloaded values are written there.
- `knowledge/decisions/` one numbered record per decision, each with front matter (status, date, proposer, topic). The README there is the index and the template; `index.base` is the live index the author reads in Obsidian (decision 0031). Link between files with relative Markdown links, never `[[wikilinks]]`.
- `tests/` tests. `test_knowledge.py` checks that the decision index matches the records, that every record's front matter is valid and that every link in `knowledge/` leads to a file. `test_attention_app.py` tests the attention page's server, and checks `author/attention.json` when it exists. `test_hooks.py` runs the hook scripts. `test_model.py` tests the core model on made-up data, including that a prediction never uses data published after it was made.
- `.claude/` agent tooling: settings with hooks and permissions, skills, subagents. Decisions 0011, 0016, 0019, 0023 and 0027 say what each piece is for.
- `.github/workflows/ci.yml` lint, format check, type check and tests on every push and pull request.

## Current state

As of 2026-12-05: the knowledge repo and the agent tooling are in place, and the repository is on GitHub at https://github.com/ef-cor/following-the-money (public; first pushed on 2026-12-05, when continuous integration ran for the first time and passed). The core model is built (`following_money/`, decisions 0034 and 0035, both proposed) and experiment E001 has run; its result is in `knowledge/experiments.md`. The submission is a few days away.

At the start of a session, read `knowledge/project-brief.md`, `knowledge/open-questions.md` and, if it exists, `author/attention.json`.

Next pieces of work: the briefing writer, which reads `results/latest_prediction.json` with the computed numbers (decision 0032); the snapshot and growth figures of the project brief's steps 1 to 3; and the walkthrough at the end (decision 0027).

Open questions are in `knowledge/open-questions.md`; move a question out of that file and into a decision record when it is settled. Only the author settles them. If a task depends on an open question, propose an answer as a decision record with status `proposed` and ask; do not build on your own answer.
