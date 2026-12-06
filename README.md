# Following the money: global liquidity and asset rotation

Case study for the course MPMD2.3 Emerging Technologies and AI.

The project asks how global liquidity and six asset classes have grown since 2008, where that growth came from, and how the asset classes react to one another. At its heart is a model that predicts the flow of money between the asset classes from real-world conditions, such as the amount of liquidity and how it is distributed. A briefing written by an LLM from the computed numbers and the model's predictions explains what happened, why, and what the model expects. The project is built as an AI-first codebase: a coding agent does most of the implementation, steered by the instructions, knowledge and decision records kept in this repository. The case study has two tiers: first that way of building, then the liquidity problem it is tried on (decision 0042).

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
| `following_money/` | The core model: data, inputs, the ridge regression, the month-by-month test and its measures |
| `results/` | The model's outputs: the measures of experiments E001 and E002, the latest prediction, and the page that reports E001 to business readers |
| `tools/` | The role pages, where the author moves ideas through the Architect and the Marquee, picks between the Architect's options, argues with the Marquee and answers the agent; the Pedagogue's page; the runner that starts the roles |
| `.claude/` | Agent tooling: hooks, permissions, skills, two reviewer subagents and the three role agents (Architect, Marquee, Pedagogue) |
| `tests/` | Tests, including checks that the knowledge repo is consistent |
| `docs/` | Course material: the assessment brief and the original project outline |

## Status

Topic, starting date and asset classes are decided, the prediction model is the heart of the project, and the agent tooling is set up. The core model is built, and its experiments E001 and E002 are in `knowledge/experiments.md`.

## Running the model

```
uv run python -m following_money.run
uv run python -m following_money.run --experiment E002
```

The first run downloads the data (decision 0034) into `data/raw/`, which is not committed. The first command runs experiment E001, prints its measures and writes them, with the latest prediction, to `results/`. The second runs E002, the same model trained from 2004 instead of 2008 (decision 0039), and writes its measures and its comparison with E001; only E001's prediction feeds the briefing.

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
