# Following the money: global liquidity and asset rotation

Case study for the course MPMD2.3 Emerging Technologies and AI.

The project asks how global liquidity and six asset classes have grown since 2008, where that growth came from, and how the asset classes react to one another. At its heart is a model that predicts the flow of money between the asset classes from real-world conditions, such as the amount of liquidity and how it is distributed. A briefing written by an LLM from the computed numbers and the model's predictions explains what happened, why, and what the model expects. The project is built as an AI-first codebase: a coding agent does most of the implementation, steered by the instructions, knowledge and decision records kept in this repository. The case study shows that way of working as well.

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
| `results/` | The model's outputs: the measures of experiment E001 and the latest prediction |
| `tools/` | The attention page: a local web page where the author answers the agent's questions and decisions |
| `.claude/` | Agent tooling: hooks, permissions, skills and two reviewer subagents |
| `tests/` | Tests, including checks that the knowledge repo is consistent |
| `docs/` | Course material: the assessment brief and the original project outline |

## Status

Topic, starting date and asset classes are decided, the prediction model is the heart of the project, and the agent tooling is set up. The core model is built and its first experiment (E001) has run; see `knowledge/experiments.md`.

## Running the model

```
uv run python -m following_money.run
```

The first run downloads the data (decision 0034) into `data/raw/`, which is not committed. It prints the measures of experiment E001 and writes them, with the latest prediction, to `results/`.

## The attention page

Everything the coding agent needs from the author (proposed decisions, questions, gaps) is on a local web page. Start it with

```
uv run python tools/attention_app.py
```

It opens http://127.0.0.1:8765. Pick an option or write an answer and press Send; the agent sees it with the next message. Each person's list is kept in their own `author/attention.json`, which is not committed.

## Running the checks

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```
