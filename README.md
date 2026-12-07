# Following the money: global liquidity and asset rotation

Case study for the course MPMD2.3 Emerging Technologies and AI.

The project asks how global liquidity and six asset classes have grown since 2008, where that growth came from, and how the asset classes react to one another. At its heart is a model that predicts the flow of money between the asset classes from real-world conditions, such as the amount of liquidity and how it is distributed. A briefing written by an LLM from the computed numbers and the model's predictions explains what happened, why, and what the model expects. The project is built as an AI-first codebase: a coding agent does most of the implementation, steered by the instructions, knowledge and decision records kept in this repository. The case study has two tiers: first that way of building, then the liquidity problem it is tried on (decision 0042).

## Start here

For a reader new to the project, in this order:

1. `submission/documentation-of-learnings.md`: the documentation of learnings handed in with the code (a draft until the submission).
2. `knowledge/project-brief.md`: the question, the approach and the known limits.
3. `knowledge/experiments.md`: each experiment of the model, with its expectation written before the run, then its result and verdict, including the nulls.
4. `results/e001_report.html`: experiment E001 reported for business readers. GitHub shows it as source; download it and open it in a browser.
5. `knowledge/decisions/README.md`: the index of decision records, each with the alternatives and why they were dropped.
6. `knowledge/ai-usage.md` and `CLAUDE.md`: which AI tool did what, session by session, and the standing instructions that steer the coding agent.

## Where things are

| Path | Contents |
|---|---|
| `knowledge/project-brief.md` | The question, the approach and the known limits |
| `knowledge/open-questions.md` | What is not decided yet |
| `knowledge/decisions/` | One short record per decision, with the alternatives and why they were dropped. Opened in Obsidian, `index.base` is a live index of them |
| `knowledge/ai-usage.md` | Which AI tool was used for what, and when |
| `knowledge/sources.md` | Every external data set, model and library, with its licence |
| `knowledge/experiments.md` | Each experiment, with the expectation written before the run |
| `CLAUDE.md` | Standing instructions for the coding agent |
| `following_money/` | The core model (data, inputs, the ridge regression, the month-by-month test and its measures), the briefing writer (`facts.py`, `evidence.py`, `briefing.py` and its versioned prompts in `prompts/`), and experiment E003's pretrained forecaster (`pretrained.py`, `run_e003.py`) |
| `results/` | The model's outputs: the measures of the experiments, the latest prediction, and the page that reports E001 to business readers. No downloaded data values |
| `submission/` | What is handed in besides the code: the documentation of learnings |
| `tools/` | The role pages, where the author moves ideas through the Architect and the Marquee, picks between the Architect's options, argues with the Marquee and answers the agent; the Pedagogue's page; the runner that starts the roles |
| `.claude/` | Agent tooling: hooks, permissions, skills, two reviewer subagents and the three role agents (Architect, Marquee, Pedagogue) |
| `tests/` | Tests, including checks that the knowledge repo is consistent |
| `docs/` | Course material: the assessment brief and the original project outline |

## Status

- **The core model** is built: a ridge regression per asset class on its own trend and on liquidity, tested month by month from 2013 to 2026 (decision 0035). Experiment E001 is its result; E002 trained it from 2004 and did not strengthen the evidence (decision 0039).
- **The briefing writer** is built (decision 0043): Claude Opus 5.5, through Claude Code, turns the computed numbers and the model's prediction into a short briefing, with the Fed's and the ECB's dated rate decisions as its only evidence for what came before a move.
- **Experiment E003**, Amazon's pretrained forecaster Chronos-3 used zero-shot against the ridge and the simple rule, has run; its result goes into `knowledge/experiments.md` once the analysis reviewer has checked it.
- **Not built:** the snapshot and growth figures of the project brief's steps 1 to 4, beyond what the briefing computes.

## Running the model

```
uv run python -m following_money.run
uv run python -m following_money.run --experiment E002
```

The first run downloads the data (decision 0034) into `data/raw/`, which is not committed. The first command runs experiment E001, prints its measures and writes them, with the latest prediction, to `results/`. The second runs E002, the same model trained from 2004 instead of 2008 (decision 0039), and writes its measures and its comparison with E001; only E001's prediction feeds the briefing.

```
uv run python -m following_money.report_page
```

rebuilds `results/e001_report.html` from the committed results, without downloading anything.

```
uv run --group neural python -m following_money.run_e003
```

runs experiment E003 on the CPU in about half an hour. It needs the optional dependency group `neural` (PyTorch and `chronos-forecasting`, about 1 GB, plus the model's weights, downloaded once). The tests and continuous integration do not need it.

## Writing a briefing

```
uv run python -m following_money.briefing
```

computes the facts from `data/raw/` and `results/`, picks the dated rate decisions for the period, has Claude write the briefing and checks its form. It saves the briefing, the exact message Claude was given and a record of the run in `briefings/`, which is not committed because it holds downloaded values. It needs Claude Code installed and logged in, and costs about $0.20 a briefing. `--dry-run` saves only the message.

## The attention page and the four roles

Work moves through four roles (decision 0036):

- the **author**, a person, decides what is built;
- the **Architect** plans what it is built with;
- the **Marquee** looks for the plan's faults;
- the **Pedagogue** answers the author's questions.

The coding agent, the Builder, builds only what the author has given the go-ahead. Everything happens on local web pages, one per role (decision 0038). Start them with

```
uv run python tools/attention_app.py
```

It opens http://127.0.0.1:8765, the author's page; tabs lead to the others.

- **You** (`/`): what waits for you on every page, new ideas, the open questions only you settle, and where every idea stands. Send an idea to the Architect, to the Marquee, or ahead to be built.
- **Architect** (`/architect`): what it is reading while it plans, then its plan, whose choices come as options to pick. The Architect and the Marquee are Claude Code agents, which the server runs in the background (decision 0037).
- **Marquee** (`/marquee`): its verdict and objections. Agree or disagree with any objection and say why; it answers each reply and gives its verdict again.
- **Builder** (`/builder`): ideas with the go-ahead, and the agent's questions and proposed decisions. Answer by picking an option or writing; the agent sees it with your next message.
- **Pedagogue** (`/learn`): ask about any part of the project.

Each person's list and questions are kept in their own `author/` folder, which is not committed.

## Running the checks

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```
