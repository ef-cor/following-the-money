# Following the money: global liquidity and asset rotation

Case study for the course MPMD2.3 Emerging Technologies and AI.

The project asks how global liquidity and six asset classes have grown since 2008, where that growth came from, and how the asset classes react to one another. At its heart is a model that predicts the flow of money between the asset classes from real-world conditions, such as the amount of liquidity and how it is distributed. A briefing written by an LLM from the computed numbers explains what happened and why. The project is built as an AI-first codebase: a coding agent does most of the implementation, steered by the instructions, knowledge and decision records kept in this repository. The case study shows that way of working as well.

## Where things are

| Path | Contents |
|---|---|
| `knowledge/project-brief.md` | The question, the approach and the known limits |
| `knowledge/open-questions.md` | What is not decided yet |
| `knowledge/decisions/` | One short record per decision, with the alternatives and why they were dropped |
| `knowledge/ai-usage.md` | Which AI tool was used for what, and when |
| `knowledge/sources.md` | Every external data set, model and library, with its licence |
| `knowledge/experiments.md` | Each experiment, with the expectation written before the run |
| `CLAUDE.md` | Standing instructions for the coding agent |
| `.claude/` | Agent tooling: hooks, permissions, skills and two reviewer subagents |
| `tests/` | Tests, including checks that the knowledge repo is consistent |
| `docs/` | Course material: the assessment brief and the original project outline |

## Status

Topic, starting date and asset classes are decided, the prediction model is the heart of the project, and the agent tooling is set up. No analysis or model code yet.

## Running the checks

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```
