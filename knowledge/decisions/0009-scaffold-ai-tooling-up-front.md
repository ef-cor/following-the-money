---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0009: Scaffold the AI tooling up front

- Decided by: author

## Context

Decision 0004 (merged into this record, under Alternatives) proposed adding hooks, skills, subagents and automated checks one at a time as the work needed them. The author rejected it.

## Decision

The agent tooling is set up at the start of the project, before the analysis code: hooks, skills, subagents, permissions and continuous integration.

## Alternatives and why they were dropped

- **One piece at a time, each with a decision record (was 0004).** Rejected by the author. The tooling is the main demonstration of the case study (decision 0002, now in [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)), so it should exist and be in use from the first line of analysis code, not arrive piecemeal. The author's words when rejecting it: the project is a study of how AI-first repositories are built, and with all the scaffolding in place and visible from the start, each piece can be examined and judged on whether it makes sense; adding pieces one at a time would hide that comparison. Claude Code had proposed it because configuration that solves no problem yet cannot be explained beyond "it is best practice".
- **Rules in `CLAUDE.md` only, no hooks or skills (was 0011).** Dropped by Claude Code: an instruction can be forgotten in a long session, while a hook always runs; and a long instruction file is read less carefully than a short one whose procedures sit in skills that load only when needed.
- **A hook that runs the full test suite after every edit (was 0011).** Dropped by Claude Code: it slows every edit. The tests run on demand and in continuous integration.
- **Connections to external services (MCP servers) (was 0011).** Not added by Claude Code, because nothing in the project needed one.

## Consequences

- Some tooling will exist before the problem it solves has occurred. Each piece still needs a stated purpose the author can give in the Q&A.
- Tooling that turns out to be unused should be removed, with a decision record saying why.

Updated on 2026-12-06: records 0004 and 0011 were merged into this one ([0033](0033-how-decisions-are-recorded.md)). What each piece of tooling is for is described in `CLAUDE.md`.
