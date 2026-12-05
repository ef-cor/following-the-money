# Following the money: global liquidity and asset rotation

Case study for the course MPMD2.3 Emerging Technologies and AI.

The project asks how global liquidity and six asset classes have grown since 2008, where that growth came from, and how the asset classes react to one another. Its product is a briefing, written by an LLM from the computed numbers, that explains what happened and why. It is built as an AI-first codebase: a coding agent does most of the implementation, steered by the instructions, knowledge and decision records kept in this repository. That way of working is the main thing the case study demonstrates.

## Where things are

| Path | Contents |
|---|---|
| `knowledge/project-brief.md` | The question, the approach and the known limits |
| `knowledge/open-questions.md` | What is not decided yet |
| `knowledge/decisions/` | One short record per decision, with the alternatives and why they were dropped |
| `knowledge/ai-usage.md` | Which AI tool was used for what, and when |
| `knowledge/briefs/` | One brief per finished piece of work: what was built, a guide to reading the code, what was verified and what a reviewing agent found |
| `knowledge/attention.md` | Everything that currently needs the author |
| `knowledge/sources.md` | Every external data set, model and library, with its licence |
| `knowledge/experiments.md` | Each experiment, with the expectation written before the run |
| `CLAUDE.md` | Standing instructions for the coding agent |
| `.claude/` | Agent tooling: hooks, permissions, skills and two reviewer subagents |
| `tests/` | Tests, including checks that the knowledge repo is consistent |
| `docs/` | Course material: the assessment brief and the original project outline |

## Status

Topic, starting date, asset classes and the central product are decided, and the agent tooling is set up. No analysis code yet.

## Running the checks

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```
