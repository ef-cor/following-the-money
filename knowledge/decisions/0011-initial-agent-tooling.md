# 0011: The initial set of agent tooling

- Date: 2026-12-05
- Status: accepted
- Decided by: proposed by Claude Code; accepted by the author on 2026-12-05

## Context

Decision 0009 says the agent tooling is set up at the start. This record says which pieces were set up and what each one is for, so that each has a reason on file.

## Decision

| Piece | Where | Purpose |
|---|---|---|
| Standing instructions | `CLAUDE.md` | Loaded into every session. Carries the rules that come from the assessment so they do not have to be repeated. |
| Format-and-lint hook | `.claude/settings.json`, `.claude/hooks/format_python.py` | Runs ruff on every Python file the agent edits and sends unfixable problems back to it. The agent cannot forget to do it, because the tool runs it, not the agent. |
| Permissions | `.claude/settings.json` | Lets the agent run tests and ruff without asking each time. Blocks edits to `docs/`, which holds the lecturer's material. |
| `decision` skill | `.claude/skills/decision/` | The procedure for writing a decision record, so every record has alternatives, reasons and honest attribution. |
| `log-session` skill | `.claude/skills/log-session/` | The procedure for the AI usage log the course requires. |
| `experiment` skill | `.claude/skills/experiment/` | Makes the agent write down the expected result before a run, so the method is not adjusted to fit the outcome. |
| `add-source` skill | `.claude/skills/add-source/` | The procedure for registering data, models and code with their licences before use. |
| `analysis-reviewer` subagent | `.claude/agents/analysis-reviewer.md` | A second agent with its own instructions and read-only tools that checks analysis code for the statistical mistakes named in the project brief. It has not seen the conversation that produced the code, so it does not share its assumptions. |
| Knowledge tests | `tests/test_knowledge.py` | Check that the decision index and the records agree. The agent trusts the index, so a wrong index would mislead it. |
| Continuous integration | `.github/workflows/ci.yml` | Runs lint and tests on every push once the repository is on GitHub. |

## Alternatives and why they were dropped

- **Rules in `CLAUDE.md` only, no hooks or skills.** Dropped because an instruction can be forgotten in a long session, while a hook always runs, and because a long instruction file is read less carefully than a short one with procedures moved into skills that load only when needed.
- **A hook that runs the full test suite after every edit.** Dropped because it slows every edit; the tests run on demand and in continuous integration.
- **Connections to external services (MCP servers).** Not added because nothing in the project needs one yet.
- **A system prompt and output tests for the briefing writer.** Not added yet because its inputs are not designed (open questions 9 to 11). They belong to the product, not to the coding agent's tooling.

## Consequences

- The continuous integration workflow has not run, because the repository has no GitHub remote.
- Skills and the subagent are untested in real use until the first analysis work.
- Pieces that turn out to be unused should be removed, with a decision record (decision 0009).
