# Following the money

Case study for the course MPMD2.3 Emerging Technologies and AI. The project tracks global liquidity and how six asset classes grow and move relative to each other from 2008 onward. At its heart is a model that predicts the flow of money between the asset classes from real-world conditions such as liquidity and how it is distributed (decision 0026). The case study has two tiers (decision 0042): first, how a codebase is built and a hard problem worked on with AI tools; second, the problem itself, with the model at its heart. The documentation and the presentation report both.

Read `knowledge/project-brief.md` before starting any task. The course rules are in `docs/Assessment.txt`.

## Rules that come from the assessment

- **The author must be able to answer questions about any code (decision 0027).** The Q&A can ask why a function exists, what a parameter does, what happens if it changes. Write clear code with docstrings that say those things; length is not a goal in itself. At the end of the project, write one walkthrough of the whole codebase that guides the author through it. No brief per piece of work.
- **Check work before calling it done (decision 0027).** The machine checks must pass, and anything the author needs to know goes on the attention list. Never report work as verified on your own word: say what was checked, by what, and what was not checked.
- **Every non-obvious choice needs a reason.** When a choice is made between alternatives, write a decision record in `knowledge/decisions/`, using the template in its README, if it meets the bar of decision 0033 (hard to undo, shapes the data, analysis, model or product, or likely to be asked about); otherwise add one line to `knowledge/decisions/minor-decisions.md`. Record who decided. Do not mark a record `accepted` unless the author agreed to it; use `proposed` for your own suggestions. A suggestion of something new to build goes to the author as an idea first (see Roles).
- **Cite everything not made here.** Every data set, pretrained model, borrowed code or quoted figure goes into the knowledge repo with its source and licence before it is used.
- **Honest results.** Report what was found, including failures and nulls. Never adjust a method after seeing its result without recording that in the log.
- **Declare AI usage, and keep the log current.** `knowledge/ai-usage.md` has one row per session: date, tool with model, what it was used for. Add or extend this session's row before each commit and at the end of the session, so the log keeps up with the work.

## Roles (decision 0036)

- **Author**, a person, decides what is built. Every decision starts as an idea at the author's stage of the attention page. The author moves it on: to the Architect, to the Marquee, ahead to be built, or out. Nothing is built without the author's go-ahead.
- **Architect**, **Marquee** and **Pedagogue** are agents in `.claude/agents/`. The attention page's server starts them (`tools/roles.py`, decision 0037); you never start them yourself.
  - The Architect turns an idea into a plan.
  - The Marquee looks for a plan's faults and gives a verdict.
  - The Pedagogue answers the author's questions on the page `/learn`.
- **Builder** is you, the main session. You build what the author has given the go-ahead, and you propose new work as ideas.

## Procedures

Each of these has a skill that holds the steps. Use the skill; do not improvise the procedure.

- A choice was made, accepted or rejected: `decision`. If the new record makes an older one untrue, correct the older record yourself as the skill says; do not ask the author (decision 0033).
- Something external is about to be used (data, model, library, borrowed code): `add-source`, before using it.
- A run whose outcome will be reported as a finding: `experiment`. Write the expectation before running.
- Reviews (decision 0028): before a result the case study will report is recorded, the `analysis-reviewer` subagent checks the code that produced it. The `code-reviewer` subagent runs once at the end, on the whole codebase, together with the walkthrough. The reviewers run on a fixed model and effort (decision 0028); do not pass a model or effort when starting them.
- You want to propose something new to build, or an answer to an open question: add an idea to `author/attention.json` at the author's stage, written by the Builder (format under Commands), and do not build it. The author routes it. Choices you make while building something the author approved are recorded as before, with `decision`.
- An idea reaches the build stage (the answers hook lists it): set its `"picked_up"` to true, build it, then add `{"role": "builder", "at": <time>, "text": <what you did, with the commit>}` to its thread and set `"stage"` to `"done"` and `"done"` to true. If the choice meets the bar for a full record, write one with `decision`:
  - the idea is the context;
  - the Architect's plan is the decision, and its choices are the alternatives;
  - the Marquee's review says how it was checked;
  - the proposer is `architect` when the plan came from the Architect.

  Mark the record `accepted` only if the author also confirmed it in the chat; otherwise mark it `proposed`, so that it appears on the page.
- Something needs the author (a proposed decision, an unfixed finding, an unverified claim, uncommitted work, anything costly or hard to undo): add it as an item to `author/attention.json`, which the author reads on the attention page (decision 0029). Everything the author needs to look at goes there, even when it is also said in the chat. Never remove an item the author has not answered.
- Committing: nothing in `author/` is ever committed (decision 0017). It holds what is written for the author to read: the attention list and, at the end, the walkthrough. The project must run, pass its tests in continuous integration and be ready to hand in without that folder, so anything those depend on lives elsewhere and is committed. Search tools skip `author/` because git ignores it; name the folder explicitly to search it.
- Before each commit, and at the end of a working session: `log-session`.

## Commands

- `uv run pytest -q` runs the tests.
- `uv run ruff check .` and `uv run ruff format .` lint and format. `uv run mypy` checks types in strict mode, so every function needs type annotations. A hook already runs all three on every Python file you edit, and reports back what it could not fix. It fixes formatting and simple lint faults silently. It never deletes an unused import; it reports it, so remove the import yourself if it is not needed.
- `uv add <package>` adds a dependency; register it with `add-source` first.
- `uv run python -m following_money.run` runs the core model's experiment E001 (decision 0035) and writes `results/`; `--experiment E002` runs E002 instead, the same model trained from 2004 (decision 0039), which writes `results/e002_*` and leaves the latest prediction to E001. It downloads the data into `data/raw/` the first time; add `--refresh` to download it again.
- `uv run --group neural python -m following_money.run_e003` runs experiment E003: Chronos-3 base, zero-shot on the CPU, against E001's ridge, on E001's files (27 minutes on 2026-12-07). It needs the optional dependency group `neural` (torch and chronos-forecasting, about 1 GB of packages plus the 947 MB weights, downloaded once); continuous integration does not install it, and the tests use stand-in forecasters. It writes `results/e003_*` and touches nothing of E001's or E002's.
- `uv run python -m following_money.briefing` writes a briefing: it computes the facts from `data/raw/` and `results/`, picks the dated rate decisions, has Claude Opus 5.5 write the text through the installed Claude Code (decision 0043), checks its form and saves everything in `briefings/<month>_<time>/`. `--dry-run` saves only what Claude would be given. It downloads only the rate series it lacks; it needs Claude Code installed and logged in.
- `uv run python -m following_money.report_page` rebuilds `results/e001_report.html`, the page that reports E001 to business readers, from the committed results; it downloads nothing, and refuses to build if the results no longer match what E001 recorded.
- `uv run python tools/attention_app.py` starts the attention pages at http://127.0.0.1:8765 and opens the author's page in the browser. Each role has its own page (decision 0038): `/` the author's, `/architect`, `/marquee`, `/builder` (your items are shown there) and the Pedagogue's `/learn`. It also runs the Architect, the Marquee and the Pedagogue in the background with Claude Code, which it finds by itself or through the variable `CLAUDE_BIN`. The author runs it; you only edit `author/attention.json`.
  - An item under `"items"` looks like `{"id": "short-slug", "kind": "action", "title": "...", "body": "Markdown", "options": ["...", "..."], "done": false}`. The kind is `action` (needed now), `later`, `older-record` or `not-verified`. Options are optional; the author can always write a comment. Proposed decisions appear on the page by themselves; do not add them.
  - An idea of yours looks like `{"id": "idea-short-slug", "kind": "idea", "title": "...", "body": "Markdown", "from": "builder", "stage": "author", "thread": [], "run": null, "done": false}`. Never change an idea's stage yourself, except from build to done as described under Procedures.
  - The author's answers are under `"answers"`, keyed by item id; a decision's id is `decision-NNNN`, an open question's `question-N`. The open questions are shown on the author's page, read from `knowledge/open-questions.md`; an answer that settles one gets a decision record, and the question leaves the file. A hook passes on new ones with each message from the author. After acting on one, set its `"handled"` to true and add a short `"reply"` saying what you did. Set the item's `"done"` to true when nothing more is needed; if something is still open, leave it false and ask in the reply.
- Commit your own work without asking once you are confident it should be committed (decision 0023): it is finished and the machine checks pass, it does not depend on an answer the author has not given yet (a `proposed` record can be committed as a proposal), and the AI usage row is up to date. One commit per piece of work, with a message saying what and why. If you are not confident, leave it uncommitted and say why on the attention list. Never commit `author/`. Do not push, amend or rewrite history unless the author asks for that particular step. A Stop hook reminds you when there are uncommitted changes and the last commit is more than an hour old. It measures time since the last commit, not since the changes, so leftover work is not flagged while other commits keep happening.

## Layout

- `docs/` course material from the lecturer. Edits are blocked.
- `knowledge/` what the project knows: project brief, open questions, decisions, sources, experiment log, AI usage log.
- `author/` not committed, so it may be missing on a fresh copy. `author/attention.json` holds what needs the author; if it is missing, create it as `{"items": [], "answers": {}}`. `author/pedagogue.db` holds the Pedagogue's questions, answers and notes (SQLite); the page creates it.
- `tools/` the attention pages and the roles (decisions 0029, 0036, 0037 and 0038):
  - `attention_app.py` is the server: items, ideas and the author's moves, the roles' points (the Architect's options, the Marquee's objections) and the author's answers to them, background runs of the Architect and the Marquee with their progress, and the request guard;
  - `attention_page.html` with `attention_page.js` draws the four role pages, `learn_page.html` the Pedagogue's; `page_common.js` and `page_common.css` hold the script helpers, the tab bar and the styles they share;
  - `roles.py` runs a role as Claude Code without a chat window;
  - `pedagogue.py` holds the Pedagogue's store and its routes.
- `following_money/` the core model: `sources.py` downloads and reads the data (decision 0034), `dataset.py` builds monthly returns and liquidity, `model.py` holds the inputs, the ridge regression and the month-by-month test, `evaluate.py` the measures, `run.py` runs E001 and E002 (`--experiment`), `report_page.py` writes the E001 page for business readers. The briefing writer (decisions 0041 and 0043): `facts.py` computes the numbers it is given, `evidence.py` reads the dated rate decisions and picks them by date, `briefing.py` writes the message, calls Claude, checks and saves; its system prompt is `prompts/briefing-v<N>.md`, one file per version. Experiment E003: `pretrained.py` builds the contexts and runs a forecaster month by month (Chronos-3, or a stand-in), `run_e003.py` runs and scores it.
- `data/raw/` downloaded data, not committed (third-party terms). `briefings/` the briefings with the facts and message each was written from, not committed (they hold downloaded values; examples are taken from it shortly before the submission). `results/` the model's outputs and measures, and the E001 page (`e001_report.html`), committed; no downloaded values are written there.
- `submission/` what is handed in besides the code. `documentation-of-learnings.md` is the documentation of learnings: its main text may be at most three pages (cover, references and appendix do not count), and every figure in it comes from `knowledge/experiments.md` or the decision records.
- `knowledge/decisions/` one numbered record per decision that meets the bar of decision 0033, each with front matter (status, date, proposer, topic), and `minor-decisions.md` with one line per smaller choice. The README there is the index, the template and the table of removed numbers; `index.base` is the live index the author reads in Obsidian. Link between files with relative Markdown links, never `[[wikilinks]]`.
- `tests/` tests. `test_knowledge.py` checks that the decision index matches the records, that every record's front matter is valid and that every link in `knowledge/` leads to a file. `test_attention_app.py` tests the attention page's server, and checks `author/attention.json` when it exists. `test_hooks.py` runs the hook scripts. `test_roles.py` and `test_pedagogue.py` test the role runner and the Pedagogue with a stand-in for Claude Code. `test_model.py` tests the core model on made-up data, including that a prediction never uses data published after it was made. `test_report_page.py` pins the E001 page's figures to the experiment log and checks that the committed page is current. `test_briefing.py` tests the facts, the evidence, the message, the call and the checks of the briefing writer, with a stand-in for Claude. `test_pretrained.py` tests E003's timing and runner with stand-in forecasters.
- `.claude/` agent tooling: settings with hooks and permissions, skills, subagents. The agents are the two reviewers and the three roles (architect, marquee, pedagogue); the hooks stay silent in a role run (`FM_ROLE`). Decisions 0009, 0010, 0023, 0027, 0028 and 0036 say why each piece is there.
- `.github/workflows/ci.yml` lint, format check, type check and tests on every push and pull request.

## Current state

As of 2026-12-05: the knowledge repo and the agent tooling are in place, and the repository is on GitHub at https://github.com/ef-cor/following-the-money (public; first pushed on 2026-12-05, when continuous integration ran for the first time and passed). The core model is built (`following_money/`, decisions 0034 and 0035, accepted) and experiments E001 and E002 have run; their results are in `knowledge/experiments.md`. E002, the same model trained from 2004, did not strengthen the evidence (decision 0039), and E001 stays the model of record. The four roles of decision 0036 are built, each with its own page (decision 0038): the author routes ideas through the Architect and the Marquee, picks between the Architect's options, argues with the Marquee's objections, and asks the Pedagogue questions on `/learn`. The briefing writer is built (2026-12-07, decision 0043): Claude Opus 5.5 through Claude Code, with the Fed's and the ECB's rate decisions from FRED as its evidence; its prompt is at version 2 after the analysis reviewer's findings. The submission is a few days away.

At the start of a session, read `knowledge/project-brief.md`, `knowledge/open-questions.md` and, if it exists, `author/attention.json`.

Next pieces of work: experiment E003, Chronos-3 used zero-shot (`minor-decisions.md`, 2026-12-06), in progress: its entry and code are committed and its one run is under way; the snapshot and growth figures of the project brief's steps 1 to 3 (decision 0040); and the walkthrough at the end (decision 0027).

Open questions are in `knowledge/open-questions.md`; move a question out of that file and into a decision record when it is settled. Only the author settles them. If a task depends on an open question, propose an answer as an idea on the attention page and ask; do not build on your own answer.
